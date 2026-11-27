"""Versioned sprint scope, dependencies, transitions and deterministic selection."""

from __future__ import annotations

from collections import defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

from specforge.approvals import validate_approval
from specforge.contracts import packaged_schema, validate
from specforge.context.common import ContextError, StoreLock, canonical_json, ensure_directory, safe_repo_path, write_immutable
from specforge.context.store import local_project_id
from specforge.git.inspector import GitInspectionError, GitInspector


SPRINT_STATES = {"proposed", "planned", "approved", "active", "blocked", "review", "rejected", "accepted", "closed", "cancelled"}
TASK_STATES = {"proposed", "ready", "in_progress", "blocked", "review", "rejected", "accepted", "cancelled", "stale"}
TRANSITIONS = {
    "sprint": {
        "proposed": {"planned", "cancelled"}, "planned": {"approved", "cancelled"},
        "approved": {"active", "cancelled"}, "active": {"blocked", "review", "cancelled"},
        "blocked": {"active", "review", "cancelled"}, "review": {"accepted", "rejected", "blocked"},
        "rejected": {"active", "cancelled"}, "accepted": {"closed", "review"},
        "closed": set(), "cancelled": {"planned"},
    },
    "task": {
        "proposed": {"ready", "cancelled"}, "ready": {"in_progress", "cancelled"},
        "in_progress": {"blocked", "review", "cancelled"}, "blocked": {"in_progress", "review", "cancelled"},
        "review": {"accepted", "rejected", "blocked", "stale"}, "rejected": {"in_progress", "cancelled"},
        "accepted": {"review", "stale"}, "cancelled": {"proposed"}, "stale": {"review", "in_progress", "cancelled"},
    },
    "evidence": {"draft": {"submitted", "withdrawn"}, "submitted": {"accepted", "rejected", "stale", "invalidated", "withdrawn"}, "accepted": {"stale", "invalidated"}, "rejected": {"draft"}, "stale": {"submitted"}, "invalidated": {"submitted"}, "withdrawn": {"draft"}},
    "review": {"draft": {"submitted", "withdrawn"}, "submitted": {"accepted", "rejected", "stale", "invalidated"}, "accepted": {"stale", "invalidated"}, "rejected": {"draft"}, "stale": {"submitted"}, "invalidated": {"submitted"}, "withdrawn": {"draft"}},
    "scope_revision": {"proposed": {"approved", "rejected"}, "approved": set(), "rejected": {"proposed"}},
}


def _issue(code: str, message: str, severity: str = "blocking", **context: Any) -> dict[str, Any]:
    return {"code": code, "message": message, "severity": severity, **context}


def _decimal(value: Any) -> Decimal | None:
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        return None
    try:
        result = Decimal(str(value))
    except InvalidOperation:
        return None
    return result if result.is_finite() else None


def _approval_request(plan: dict[str, Any], event: dict[str, Any]) -> dict[str, Any] | None:
    """Return the narrow approval declaration required for this transition."""
    if event.get("entity_type") == "task" and event.get("from_state") == "cancelled" and event.get("to_state") == "proposed":
        task_id = event.get("entity_id")
        return {
            "action": "sprint.scope.reopen", "role": "product_owner",
            "scope": (f"sprint:{plan['sprint']['id']}", f"task:{task_id}"),
            "destination": f"task:{task_id}",
        }
    if event.get("entity_type") == "sprint" and event.get("from_state") == "cancelled" and event.get("to_state") == "planned":
        sprint_id = plan["sprint"]["id"]
        return {
            "action": "sprint.scope.reopen", "role": "product_owner",
            "scope": (f"sprint:{sprint_id}",), "destination": f"sprint:{sprint_id}",
        }
    if event.get("to_state") in {"approved", "closed", "cancelled", "ready"}:
        return {
            "action": "sprint.approve", "role": "product_owner",
            "scope": (f"sprint:{plan['sprint']['id']}",), "destination": None,
        }
    return None


def validate_sprint_plan(root: Path, plan: Any, *, approval_check: bool = True, as_of: str | None = None) -> dict[str, Any]:
    """Validate structure, project scope, unique tasks, exact weights and DAG."""
    errors = validate(packaged_schema("sprint-plan.schema.json"), plan)
    if errors:
        return {"status": "INVALID", "errors": errors, "issues": [], "authorization_granted": False}
    issues: list[dict[str, Any]] = []
    try:
        inspector = GitInspector(root)
        snapshot = inspector.inspect()
    except (GitInspectionError, OSError) as exc:
        return {"status": "BLOCKED", "errors": [exc.__class__.__name__], "issues": [], "authorization_granted": False}
    if plan["project"]["id"] != local_project_id(root) or plan["project"]["repository_identity"] != snapshot.repository_identity:
        issues.append(_issue("PROJECT_IDENTITY_MISMATCH", "sprint plan belongs to another project or repository"))
    by_id: dict[str, dict[str, Any]] = {}
    weights: list[Decimal] = []
    for task in plan["tasks"]:
        if task["id"] in by_id:
            issues.append(_issue("DUPLICATE_TASK", f"duplicate task ID: {task['id']}"))
        else:
            by_id[task["id"]] = task
        weight = _decimal(task["effort_weight"])
        if weight is None or weight < 0:
            issues.append(_issue("INVALID_WEIGHT", f"task has a negative or non-finite weight: {task['id']}"))
        else:
            weights.append(weight)
        if len(set(task["dependencies"])) != len(task["dependencies"]):
            issues.append(_issue("DUPLICATE_DEPENDENCY", f"duplicate task dependency: {task['id']}"))
    if sum(weights, Decimal("0")) != Decimal("100"):
        issues.append(_issue("WEIGHTS_NOT_100", "task effort weights must sum exactly to 100", total=str(sum(weights, Decimal("0")))))
    for task in plan["tasks"]:
        for dependency in task["dependencies"]:
            if dependency == task["id"]:
                issues.append(_issue("DEPENDENCY_CYCLE", f"task depends on itself: {task['id']}"))
            elif dependency not in by_id:
                issues.append(_issue("DEPENDENCY_MISSING", f"dependency does not exist: {dependency}", task_id=task["id"]))

    # Iterative DFS is O(V+E) and avoids recursion limits on user supplied graphs.
    colors: dict[str, int] = {identifier: 0 for identifier in by_id}
    for start in by_id:
        if colors[start]:
            continue
        stack: list[tuple[str, int]] = [(start, 0)]
        colors[start] = 1
        while stack:
            node, offset = stack[-1]
            deps = by_id[node]["dependencies"]
            if offset >= len(deps):
                colors[node] = 2
                stack.pop()
                continue
            dep = deps[offset]
            stack[-1] = (node, offset + 1)
            if dep not in by_id:
                continue
            if colors[dep] == 1:
                issues.append(_issue("DEPENDENCY_CYCLE", f"dependency graph contains a cycle through {dep}", task_id=node))
            elif colors[dep] == 0:
                colors[dep] = 1
                stack.append((dep, 0))

    approval_report = None
    if approval_check:
        approval_report = validate_approval(
            root, plan["approval_reference"], expected_action="sprint.approve",
            project_id=plan["project"]["id"], required_role="product_owner",
            required_scope=(f"sprint:{plan['sprint']['id']}",), as_of=as_of,
        )
        if approval_report["status"] != "DECLARATION_VALID":
            issues.append(_issue("SCOPE_APPROVAL_INVALID", "sprint scope approval is absent, expired, revoked or out of scope", detail=approval_report))
    status = "INVALID" if any(item["code"] in {"DEPENDENCY_CYCLE", "WEIGHTS_NOT_100", "DUPLICATE_TASK", "INVALID_WEIGHT", "DEPENDENCY_MISSING", "DUPLICATE_DEPENDENCY"} for item in issues) else "BLOCKED" if issues else "VALID"
    return {
        "status": status, "project": plan["project"], "sprint": plan["sprint"],
        "scope_revision": plan["scope_revision"], "task_count": len(by_id),
        "weight_total": str(sum(weights, Decimal("0"))), "dependencies": {key: sorted(value["dependencies"]) for key, value in sorted(by_id.items())},
        "approval": approval_report, "issues": issues, "errors": [],
        "authorization_granted": False, "effective_permissions": "not_checked",
    }


def derive_states(plan: dict[str, Any], events: list[dict[str, Any]], *, root: Path | None = None, as_of: str | None = None) -> dict[str, Any]:
    """Derive effective states from an append-only, sequence-checked event list."""
    states = {"sprint:" + plan["sprint"]["id"]: "proposed"}
    states.update({"task:" + task["id"]: "proposed" for task in plan["tasks"]})
    issues: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    last_sequence: dict[str, int] = defaultdict(int)
    stale_history: set[str] = set()
    recovered_history: set[str] = set()
    stale_event_ids: list[str] = []
    inspector = GitInspector(root) if root is not None else None
    snapshot = inspector.inspect() if inspector is not None else None
    for event in sorted(events, key=lambda item: (item.get("entity_type", ""), item.get("entity_id", ""), item.get("sequence", 0))):
        errs = validate(packaged_schema("transition-event.schema.json"), event)
        if errs:
            issues.append(_issue("INVALID_TRANSITION_EVENT", "transition event schema is invalid", detail=errs))
            continue
        key = f"{event['entity_type']}:{event['entity_id']}"
        if event["event_id"] in seen_ids:
            issues.append(_issue("DUPLICATE_EVENT", f"duplicate transition event ID: {event['event_id']}"))
            continue
        seen_ids.add(event["event_id"])
        expected_sequence = last_sequence[key] + 1
        current = states.get(key, "proposed" if event["entity_type"] != "sprint" else None)
        source_current = True
        if inspector is not None and snapshot is not None:
            source_current = inspector.commit_exists(event["source_commit"]) and inspector.is_ancestor(event["source_commit"], snapshot.commit) is True
        if not source_current:
            stale_history.add(key)
            stale_event_ids.append(event["event_id"])
        elif key in stale_history and event["from_state"] == "stale":
            # A fresh, versioned event can revalidate a stale effective state
            # without rewriting the original historical transition chain.
            current = "stale"
            states[key] = "stale"
            recovered_history.add(key)
        if event["sequence"] != expected_sequence or current is None or event["from_state"] != current:
            issues.append(_issue("TRANSITION_CHAIN_MISMATCH", f"transition sequence or prior state mismatch for {key}"))
            continue
        if event["to_state"] not in TRANSITIONS.get(event["entity_type"], {}).get(current, set()):
            issues.append(_issue("TRANSITION_NOT_ALLOWED", f"transition {current} -> {event['to_state']} is not authorized for {event['entity_type']}"))
            continue
        target = event["to_state"]
        approval_request = _approval_request(plan, event)
        required_roles = {"product_owner"} if approval_request else {"architect", "reviewer"} if target in {"accepted", "rejected"} else {"implementer", "product_owner"} if target == "active" else {"implementer"} if target in {"in_progress", "review"} else set()
        if required_roles and event["actor"]["role"] not in required_roles:
            issues.append(_issue("TRANSITION_ROLE_MISMATCH", f"{target} requires a declared role in {sorted(required_roles)}", event_id=event["event_id"]))
            continue
        if event["entity_type"] == "task" and target in {"in_progress", "review"}:
            assigned = next((item.get("assigned_actor") for item in plan.get("tasks", []) if item.get("id") == event["entity_id"]), None)
            if assigned and event["actor"]["identity"].casefold() != assigned.casefold():
                issues.append(_issue("TRANSITION_ACTOR_MISMATCH", "declared task actor differs from the task assignment", event_id=event["event_id"]))
                continue
        if target == "accepted" and event["actor"]["identity"].casefold() == event["recorded_by"]["identity"].casefold():
            issues.append(_issue("SELF_ACCEPTANCE", "recorded_by identity cannot independently accept the same transition", event_id=event["event_id"]))
            continue
        if approval_request:
            if not event.get("approval_reference"):
                issues.append(_issue("TRANSITION_APPROVAL_MISSING", f"{target} requires an approval reference", event_id=event["event_id"]))
                continue
            if root is not None:
                approval = validate_approval(root, event["approval_reference"], expected_action=approval_request["action"], project_id=plan["project"]["id"], required_role=approval_request["role"], required_scope=approval_request["scope"], expected_destination=approval_request["destination"], as_of=as_of or event["occurred_at"])
                if approval["status"] != "DECLARATION_VALID":
                    issues.append(_issue("TRANSITION_APPROVAL_INVALID", "declared approval is invalid, expired, revoked or out of scope", event_id=event["event_id"]))
                    continue
        states[key] = event["to_state"]
        last_sequence[key] = event["sequence"]
    for key in stale_history - recovered_history:
        states[key] = "stale"
        issues.append(_issue("TRANSITION_CONTEXT_STALE", f"latest transition context for {key} is not an ancestor of the evaluated commit; append a current revalidation transition", "review", entity=key))
    blocking = any(item["severity"] == "blocking" for item in issues)
    status = "BLOCKED" if blocking else "NEEDS_REVIEW" if issues else "VALID"
    return {"states": states, "issues": issues, "status": status, "stale_event_ids": sorted(stale_event_ids), "recovered_entities": sorted(recovered_history)}


def preview_transition(root: Path, plan: dict[str, Any], event: Any, events: list[dict[str, Any]], *, apply: bool = False, as_of: str | None = None) -> dict[str, Any]:
    """Validate a proposed transition; write an immutable event only on explicit apply."""
    errors = validate(packaged_schema("transition-event.schema.json"), event)
    if errors:
        return {"status": "INVALID", "errors": errors, "authorization_granted": False, "event_written": False}
    plan_report = validate_sprint_plan(root, plan, approval_check=True, as_of=as_of)
    if plan_report["status"] != "VALID":
        return {"status": "BLOCKED", "errors": ["sprint plan or scope approval is not valid"], "plan": plan_report, "authorization_granted": False, "event_written": False}
    snapshot = GitInspector(root).inspect()
    if event["project"] if "project" in event else False:
        pass
    if event["plan_revision"] != plan["sprint"]["revision"] or event["scope_revision"] != plan["scope_revision"]:
        return {"status": "STALE", "errors": ["event targets a different plan or scope revision"], "authorization_granted": False, "event_written": False}
    if event["source_commit"] != snapshot.commit:
        return {"status": "STALE", "errors": ["event source commit differs from the current context commit"], "authorization_granted": False, "event_written": False}
    derived = derive_states(plan, events, root=root, as_of=as_of)
    if derived["status"] not in {"VALID", "NEEDS_REVIEW"} or (derived["status"] == "NEEDS_REVIEW" and any(item["code"] != "TRANSITION_CONTEXT_STALE" for item in derived["issues"])):
        return {"status": "BLOCKED", "errors": ["canonical transition history is inconsistent"], "history": derived, "authorization_granted": False, "event_written": False}
    key = f"{event['entity_type']}:{event['entity_id']}"
    current = derived["states"].get(key, "proposed" if event["entity_type"] != "sprint" else None)
    if current != event["from_state"]:
        return {"status": "STALE", "errors": ["expected prior state changed since preview"], "current_state": current, "authorization_granted": False, "event_written": False}
    expected_sequence = max((item.get("sequence", 0) for item in events if item.get("entity_type") == event["entity_type"] and item.get("entity_id") == event["entity_id"]), default=0) + 1
    if event["sequence"] != expected_sequence:
        return {"status": "STALE", "errors": ["event sequence changed since preview"], "expected_sequence": expected_sequence, "authorization_granted": False, "event_written": False}
    allowed = TRANSITIONS.get(event["entity_type"], {}).get(current, set())
    if event["to_state"] not in allowed:
        return {"status": "INVALID", "errors": ["state transition is not in the authorized transition table"], "authorization_granted": False, "event_written": False}
    if event["entity_type"] == "task" and event["entity_id"] not in {task["id"] for task in plan["tasks"]}:
        return {"status": "BLOCKED", "errors": ["task is not part of the approved sprint scope"], "authorization_granted": False, "event_written": False}
    approval_request = _approval_request(plan, event)
    required_roles = {"product_owner"} if approval_request else {"architect", "reviewer"} if event["to_state"] in {"accepted", "rejected"} else {"implementer"} if event["to_state"] in {"in_progress", "review", "active"} else set()
    if event["to_state"] == "planned":
        required_roles = {"implementer"} if event["from_state"] == "proposed" else {"product_owner"}
    if required_roles and event["actor"]["role"] not in required_roles:
        return {"status": "BLOCKED", "errors": [f"transition requires declared role in {sorted(required_roles)}"], "authorization_granted": False, "event_written": False}
    if event["entity_type"] == "task":
        task = next(item for item in plan["tasks"] if item["id"] == event["entity_id"])
        if event["to_state"] in {"in_progress", "review"} and event["actor"]["identity"].casefold() != task["assigned_actor"].casefold():
            return {"status": "BLOCKED", "errors": ["declared task actor does not match the assigned actor"], "authorization_granted": False, "event_written": False}
        if event["to_state"] == "in_progress":
            unmet = [dependency for dependency in task["dependencies"] if derived["states"].get("task:" + dependency, "proposed") != "accepted"]
            if unmet:
                return {"status": "BLOCKED", "errors": ["task dependencies are not effectively accepted"], "unmet_dependencies": unmet, "authorization_granted": False, "event_written": False}
        if event["to_state"] in {"review", "accepted"} and not event["evidence_refs"]:
            return {"status": "BLOCKED", "errors": ["review/acceptance transition must identify evidence records"], "authorization_granted": False, "event_written": False}
        if event["to_state"] in {"review", "accepted"}:
            from specforge.record_store import RecordStore
            store = RecordStore(root)
            resolved_refs = []
            for ref in event["evidence_refs"]:
                found = False
                for kind, prefix in (("evidence", "EVD-"), ("reviews", "REV-")):
                    if ref["id"].startswith(prefix):
                        try:
                            store.read(kind, f"{ref['id']}-r{ref['revision']}")
                            found = True
                        except ContextError:
                            pass
                resolved_refs.append(found)
            if not all(resolved_refs):
                return {"status": "BLOCKED", "errors": ["transition evidence records are absent, malformed or not stored at their canonical paths"], "authorization_granted": False, "event_written": False}
    if event["to_state"] == "accepted":
        if event["actor"]["role"] not in {"architect", "reviewer"} or event["actor"]["identity"].casefold() == event["recorded_by"]["identity"].casefold():
            return {"status": "BLOCKED", "errors": ["acceptance requires a distinct declared independent reviewer"], "authorization_granted": False, "event_written": False}
    if approval_request and event["actor"]["role"] != approval_request["role"]:
        return {"status": "BLOCKED", "errors": [f"transition requires declared {approval_request['role']} role"], "authorization_granted": False, "event_written": False}
    approval_report = None
    if approval_request:
        if not event.get("approval_reference"):
            return {"status": "BLOCKED", "errors": ["transition requires explicit approval evidence"], "authorization_granted": False, "event_written": False}
        approval_report = validate_approval(root, event["approval_reference"], expected_action=approval_request["action"], project_id=plan["project"]["id"], required_role=approval_request["role"], required_scope=approval_request["scope"], expected_destination=approval_request["destination"], as_of=as_of or event["occurred_at"])
        if approval_report["status"] != "DECLARATION_VALID":
            return {"status": "BLOCKED", "errors": ["transition approval declaration is invalid or out of scope"], "approval": approval_report, "authorization_granted": False, "event_written": False}
    if not apply:
        return {"status": "PREVIEW_VALID", "event": event, "current_state": current, "approval": approval_report, "authorization_granted": False, "effective_permissions": "not_checked", "event_written": False}

    # Re-read canonical history before writing to detect stale preview input.
    try:
        directory = ensure_directory(root.resolve(strict=True), ".specforge/records/transitions")
        with StoreLock(directory / ".lock"):
            canonical_events: list[dict[str, Any]] = []
            for path in sorted(directory.glob("*.json")):
                try:
                    import json
                    canonical_events.append(json.loads(path.read_text(encoding="utf-8")))
                except (OSError, ValueError):
                    return {"status": "BLOCKED", "errors": ["canonical transition history is unreadable"], "authorization_granted": False, "event_written": False}
            canonical_by_id = {item.get("event_id"): item for item in canonical_events}
            proposed_by_id = {item.get("event_id"): item for item in events}
            if canonical_by_id != proposed_by_id:
                return {"status": "STALE", "errors": ["canonical transition history changed since preview"], "authorization_granted": False, "event_written": False}
            target = directory / f"{event['event_id']}.json"
            write_immutable(target, canonical_json(event))
    except (ContextError, OSError) as exc:
        return {"status": "BLOCKED", "errors": [str(exc)], "authorization_granted": False, "event_written": False}
    return {"status": "APPLIED_LOCAL", "event_id": event["event_id"], "event_written": True, "authorization_granted": False, "effective_permissions": "not_checked", "approval": approval_report}


def next_available(plan: dict[str, Any], events: list[dict[str, Any]], *, approved_scope: bool, readiness_status: str | None = None, blockers: list[str] | None = None, root: Path | None = None) -> dict[str, Any]:
    derived = derive_states(plan, events, root=root)
    if derived["status"] != "VALID":
        return {"status": "BLOCKED", "issues": derived["issues"], "next_task": None, "execution_authorized": False}
    if not approved_scope:
        return {"status": "BLOCKED", "issues": [_issue("SCOPE_NOT_APPROVED", "approved scope is required before selecting an available task")], "next_task": None, "execution_authorized": False}
    if readiness_status != "READY":
        return {"status": "BLOCKED", "issues": [_issue("READINESS_NOT_READY", "a current applicable readiness result of READY is required before selecting a task", observed_status=readiness_status)], "next_task": None, "execution_authorized": False}
    if blockers:
        return {"status": "BLOCKED", "issues": [_issue("ACTIVE_BLOCKER", item) for item in blockers], "next_task": None, "execution_authorized": False}
    by_id = {task["id"]: task for task in plan["tasks"]}
    candidates = []
    for task in plan["tasks"]:
        state = derived["states"].get("task:" + task["id"], "proposed")
        deps_ready = all(derived["states"].get("task:" + dep, "proposed") == "accepted" for dep in task["dependencies"])
        role_ok = task["assigned_role"] in {"implementer", "product_owner"} and bool(task["assigned_actor"].strip())
        if state == "ready" and deps_ready and role_ok:
            candidates.append(task)
    candidates.sort(key=lambda item: (-Decimal(str(item["effort_weight"])), item["id"]))
    return {"status": "AVAILABLE" if candidates else "NO_AVAILABLE_TASK", "next_task": candidates[0] if candidates else None, "candidates": [item["id"] for item in candidates], "execution_authorized": False}


def validate_scope_revision(root: Path, plan: dict[str, Any], revision: Any, *, as_of: str | None = None) -> dict[str, Any]:
    errors = validate(packaged_schema("scope-revision.schema.json"), revision)
    if errors:
        return {"status": "INVALID", "errors": errors, "authorization_granted": False}
    if revision["sprint_id"] != plan["sprint"]["id"] or revision["base_plan_revision"] != plan["sprint"]["revision"]:
        return {"status": "STALE", "errors": ["scope revision does not target the current sprint plan revision"], "authorization_granted": False}
    approval = validate_approval(root, revision["approval_reference"], expected_action="sprint.scope.revise", project_id=plan["project"]["id"], required_role="product_owner", required_scope=(f"sprint:{plan['sprint']['id']}", f"scope:{revision['revision_id']}"), as_of=as_of or revision["created_at"])
    if approval["status"] != "DECLARATION_VALID":
        return {"status": "BLOCKED", "errors": ["scope revision approval is invalid, expired or out of scope"], "approval": approval, "authorization_granted": False}
    weights = {task["id"]: Decimal(str(task["effort_weight"])) for task in plan["tasks"]}
    cancelled: set[str] = set()
    added_tasks: dict[str, dict[str, Any]] = {}
    seen_changes: set[str] = set()
    task_schema = packaged_schema("sprint-plan.schema.json")
    wrapped_task_schema = {"$schema": task_schema["$schema"], "$defs": task_schema["$defs"], "$ref": "#/$defs/task"}
    for change in revision["changes"]:
        task_id, action = change["task_id"], change["action"]
        if task_id in seen_changes:
            return {"status": "INVALID", "errors": [f"scope revision repeats task {task_id}"], "authorization_granted": False}
        seen_changes.add(task_id)
        if action == "add":
            if task_id in weights or change.get("new_weight") is None:
                return {"status": "INVALID", "errors": ["added task already exists or has no weight"], "authorization_granted": False}
            new_task = change.get("new_task")
            new_task_errors = validate(wrapped_task_schema, new_task)
            if new_task_errors or new_task.get("id") != task_id or _decimal(new_task.get("effort_weight")) != _decimal(change["new_weight"]):
                return {"status": "INVALID", "errors": ["added task definition is invalid or its identity/weight differs from the scope change", *new_task_errors], "authorization_granted": False}
            if new_task.get("dependencies") and any(dependency == task_id or dependency not in {*weights, *added_tasks} for dependency in new_task["dependencies"]):
                return {"status": "INVALID", "errors": ["added task has an unknown dependency"], "authorization_granted": False}
            added_tasks[task_id] = new_task
            weights[task_id] = Decimal(str(change["new_weight"]))
        elif action == "cancel":
            if task_id not in weights or change.get("previous_weight") != float(weights[task_id]):
                return {"status": "STALE", "errors": ["cancelled task/weight does not match the approved baseline"], "authorization_granted": False}
            cancelled.add(task_id)  # Retained in the denominator.
        else:
            if task_id not in weights or change.get("previous_weight") != float(weights[task_id]) or change.get("new_weight") is None:
                return {"status": "STALE", "errors": ["reweighted task/weight does not match the approved baseline"], "authorization_granted": False}
            weights[task_id] = Decimal(str(change["new_weight"]))
    if sum(weights.values(), Decimal("0")) != Decimal("100"):
        return {"status": "INVALID", "errors": ["revised scope weights must sum exactly to 100"], "authorization_granted": False}
    revised_tasks = []
    for task in plan["tasks"]:
        revised_tasks.append({**task, "effort_weight": float(weights[task["id"]])})
    revised_tasks.extend(added_tasks.values())
    revised_plan = {**plan, "scope_revision": revision["revision_id"], "tasks": revised_tasks}
    graph_check = validate_sprint_plan(root, revised_plan, approval_check=False)
    if graph_check["status"] != "VALID":
        return {"status": "INVALID", "errors": ["revised task graph or weights are invalid"], "graph": graph_check, "authorization_granted": False}
    return {"status": "VALID", "weights": {key: str(value) for key, value in sorted(weights.items())}, "cancelled_task_ids": sorted(cancelled), "added_tasks": list(added_tasks.values()), "denominator_retained": True, "approval": approval, "authorization_granted": False}
