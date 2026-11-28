"""Versioned sprint scope, dependencies, transitions and deterministic selection."""

from __future__ import annotations

from collections import defaultdict
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
import hashlib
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


def _git_context_signature(snapshot: Any) -> tuple[Any, ...]:
    """Capture repository, branch, commit, refs and user changes for apply rechecks."""
    lock_path = ".specforge/records/transitions/.lock"
    changes = tuple(sorted(
        (item.path, item.original_path, item.staged, item.unstaged, item.untracked, item.conflicted)
        for item in snapshot.changes
        if item.path != lock_path and item.original_path != lock_path
    ))
    return (
        str(snapshot.root), snapshot.repository_identity, snapshot.branch, snapshot.commit,
        snapshot.detached, tuple(sorted(snapshot.remote_tracking_refs.items())), changes,
    )


def _historical_artifact_bytes_match(root: Path | None, evidence: dict[str, Any], at_commit: str) -> bool:
    """Check the immutable evidence bytes at their recorded Git revisions."""
    if root is None or not isinstance(evidence, dict):
        return False
    inspector = GitInspector(root)
    source_commit = evidence.get("source_commit")
    if not isinstance(source_commit, str) or not inspector.commit_exists(source_commit) or inspector.is_ancestor(source_commit, at_commit) is not True:
        return False
    artifacts = evidence.get("artifacts")
    if not isinstance(artifacts, list) or not artifacts:
        return False
    for artifact in artifacts:
        if not isinstance(artifact, dict):
            return False
        artifact_commit = artifact.get("source_commit") or source_commit
        if not inspector.commit_exists(artifact_commit) or inspector.is_ancestor(artifact_commit, source_commit) is not True:
            return False
        # The current observation may expose its live digest as ``sha256``;
        # historical replay must compare the immutable digest declared for
        # the source revision when that value is available.
        digest = artifact.get("source_sha256") or artifact.get("sha256")
        if not isinstance(digest, str):
            return False
        try:
            content = inspector.read_blob_at_commit(artifact_commit, artifact["path"])
        except (GitInspectionError, KeyError, OSError):
            return False
        if hashlib.sha256(content).hexdigest() != digest:
            return False
    return True


def _decimal(value: Any) -> Decimal | None:
    if isinstance(value, bool) or not isinstance(value, (int, float, str)):
        return None
    try:
        result = Decimal(str(value))
    except InvalidOperation:
        return None
    return result if result.is_finite() else None


def _event_time(value: Any) -> datetime | None:
    """Parse an RFC 3339 event time as one comparable UTC instant."""
    if not isinstance(value, str):
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        return None
    return parsed.astimezone(timezone.utc)


def _lifecycle_reference(event: dict[str, Any], kind: str) -> tuple[str, int] | None:
    """Resolve evidence/review events only through one exact referenced revision."""
    identifier = event.get("entity_id")
    matches = {
        (item.get("id"), item.get("revision"))
        for item in event.get("evidence_refs", [])
        if isinstance(item, dict) and item.get("id") == identifier and isinstance(item.get("revision"), int)
    }
    if len(matches) != 1:
        return None
    return next(iter(matches))


def _state_key(event: dict[str, Any]) -> str:
    kind, identifier = event.get("entity_type"), event.get("entity_id")
    if kind in {"evidence", "review"}:
        exact = _lifecycle_reference(event, kind)
        return f"{kind}:{exact[0]}@r{exact[1]}" if exact else f"{kind}:{identifier}@ambiguous"
    return f"{kind}:{identifier}"


def _semantic_at_event(semantic: dict[str, Any] | None, event: dict[str, Any]) -> dict[str, Any]:
    """Limit declared records and derived matrices to facts recorded by an event."""
    context = dict(semantic or {})
    cutoff = _event_time(event.get("occurred_at"))
    if cutoff is None:
        return context

    def existed(record: Any, field: str) -> bool:
        recorded = _event_time(record.get(field)) if isinstance(record, dict) else None
        return recorded is not None and recorded <= cutoff

    evidence = {
        key: value for key, value in context.get("evidence_by_id", {}).items()
        if existed(value, "recorded_at")
    }
    reviews = {
        key: value for key, value in context.get("reviews", {}).items()
        if existed(value, "reviewed_at")
    }
    # ``superseded`` is derived against the currently supplied bundle. Recompute
    # it from records that existed at this event's time so a later revision does
    # not retroactively invalidate a historically valid review.
    latest_evidence: dict[str, int] = {}
    for identifier, revision in evidence:
        latest_evidence[identifier] = max(latest_evidence.get(identifier, 0), revision)
    evidence = {
        key: {**value, "superseded": key[1] != latest_evidence.get(key[0])}
        for key, value in evidence.items()
    }
    latest_reviews: dict[str, int] = {}
    for identifier, revision in reviews:
        latest_reviews[identifier] = max(latest_reviews.get(identifier, 0), revision)
    reviews = {
        key: {**value, "superseded": key[1] != latest_reviews.get(key[0])}
        for key, value in reviews.items()
    }
    evidence_keys = set(evidence)
    review_keys = set(reviews)
    matrix = []
    for item in context.get("accepted_evidence_matrix", []):
        evidence_ref = item.get("evidence_ref", {}) if isinstance(item, dict) else {}
        evidence_key = (evidence_ref.get("id"), evidence_ref.get("revision"))
        review_refs = {(ref.get("id"), ref.get("revision")) for ref in item.get("review_refs", []) if isinstance(ref, dict)} if isinstance(item, dict) else set()
        if evidence_key in evidence_keys and review_refs and review_refs.issubset(review_keys):
            matrix.append(item)
    context["evidence_by_id"] = evidence
    context["reviews"] = reviews
    context["accepted_evidence_matrix"] = matrix
    context["scope_revisions"] = [
        item for item in context.get("scope_revisions", [])
        if existed(item, "created_at")
    ]
    revision_ids = {item.get("revision_id") for item in context["scope_revisions"] if isinstance(item, dict)}
    baseline_plan = context.get("baseline_plan")
    baseline_scope = baseline_plan.get("scope_revision") if isinstance(baseline_plan, dict) else None
    if not context.get("scope_revision_chain") and baseline_scope:
        context["scope_revision_chain"] = [baseline_scope]
    context["scope_revision_chain"] = [
        revision for revision in context.get("scope_revision_chain", [])
        if revision == baseline_scope or revision in revision_ids
    ]
    raw_resources = context.get("resource_records_by_id", {})
    allowed_resource_ids = {
        key for key, record in raw_resources.items() if existed(record, "recorded_at")
    }
    if raw_resources:
        context["resource_reports"] = [
            report for report in context.get("resource_reports", [])
            if report.get("id") in allowed_resource_ids
        ]
    return context


def _ambiguous_causal_tie(event: dict[str, Any], tied: list[dict[str, Any]], plan: dict[str, Any]) -> bool:
    """Reject favorable events whose causal prerequisites share an unordered instant."""
    others = [item for item in tied if item is not event]
    if not others:
        return False
    kind, identifier, target = event.get("entity_type"), event.get("entity_id"), event.get("to_state")
    if kind == "sprint" and target == "closed":
        return any(item.get("entity_type") != "sprint" or item.get("entity_id") != identifier for item in others)
    if kind == "task" and target == "in_progress":
        task_record = next((row for row in plan.get("tasks", []) if row.get("id") == identifier), None)
        dependencies = set(task_record.get("dependencies", [])) if isinstance(task_record, dict) else set()
        return any(item.get("entity_type") == "task" and item.get("entity_id") in dependencies and item.get("to_state") == "accepted" for item in others)
    if target == "accepted":
        refs = {(item.get("id"), item.get("revision")) for item in event.get("evidence_refs", []) if isinstance(item, dict)}
        return any(
            item.get("entity_type") in {"evidence", "review"}
            and _lifecycle_reference(item, item.get("entity_type")) in refs
            for item in others
        )
    return False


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
    if event.get("entity_type") == "sprint" and event.get("to_state") == "closed":
        sprint_id = plan["sprint"]["id"]
        return {"action": "sprint.close", "role": "product_owner", "scope": (f"sprint:{sprint_id}",), "destination": f"sprint:{sprint_id}"}
    if event.get("to_state") in {"approved", "closed", "cancelled", "ready"}:
        return {
            "action": "sprint.approve", "role": "product_owner",
            "scope": (f"sprint:{plan['sprint']['id']}",), "destination": None,
        }
    return None


def _transition_semantic_context(
    bundle: dict[str, Any], plan: dict[str, Any], trace: dict[str, Any],
) -> dict[str, Any]:
    """Build replay inputs only from the current traceability evaluation."""
    evidence_reports = {(item.get("id"), item.get("revision")): item for item in trace.get("evidence", []) if isinstance(item, dict)}
    evidence_by_id = {
        (item.get("id"), item.get("revision")): {**item, **evidence_reports.get((item.get("id"), item.get("revision")), {})}
        for item in bundle.get("evidence", []) if isinstance(item, dict)
    }
    review_reports = {(item.get("id"), item.get("revision")): item for item in trace.get("review_results", []) if isinstance(item, dict)}
    review_index = {
        (item.get("id"), item.get("revision")): {**item, **review_reports.get((item.get("id"), item.get("revision")), {})}
        for item in bundle.get("reviews", []) if isinstance(item, dict)
    }
    return {
        "evidence_by_id": evidence_by_id,
        "reviews": review_index,
        "accepted_evidence_matrix": trace.get("accepted_evidence_matrix", []),
        "catalog": {item.get("id"): item for item in (bundle.get("acceptance_catalog") or {}).get("criteria", []) if isinstance(item, dict)},
        "resource_reports": trace.get("resource_results", []),
        "scope_revisions": bundle.get("scope_revisions", []),
        "scope_revision_chain": trace.get("scope_resolution", {}).get("revision_chain", [plan.get("scope_revision")]),
        "baseline_plan": plan,
    }


def _evaluation_bundle_fingerprint(bundle: dict[str, Any]) -> str:
    """Fingerprint all declared evaluation inputs except transition list ordering."""
    relevant = {key: value for key, value in bundle.items() if key != "transition_events"}
    return hashlib.sha256(canonical_json(relevant)).hexdigest()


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


def _canonical_plan_check(root: Path, plan: Any) -> dict[str, Any]:
    """Require a caller's plan projection to equal the immutable canonical plan."""
    if not isinstance(plan, dict) or not isinstance(plan.get("sprint"), dict):
        return {"status": "INVALID", "errors": ["sprint plan is malformed"]}
    try:
        from specforge.record_store import RecordStore
        identifier = f"{plan['sprint']['id']}-r{plan['sprint']['revision']}"
        canonical = RecordStore(root).read("sprints", identifier)
    except (ContextError, OSError, KeyError, TypeError) as exc:
        return {"status": "BLOCKED", "errors": ["canonical approved sprint plan is unavailable", type(exc).__name__]}
    if canonical_json(canonical) != canonical_json(plan):
        return {"status": "BLOCKED", "errors": ["caller plan differs from the immutable canonical sprint plan"]}
    return {"status": "VALID", "plan": canonical}


def resolve_effective_scope(
    root: Path,
    plan: Any,
    revisions: Any,
    *,
    as_of: str | None = None,
    require_canonical: bool = True,
) -> dict[str, Any]:
    """Resolve one ordered, approved scope chain for all Sprint 005 consumers."""
    if not isinstance(revisions, list):
        return {"status": "INVALID", "issues": [_issue("SCOPE_REVISIONS_INVALID", "scope revisions must be an ordered array")], "authorization_granted": False}
    plan_report = validate_sprint_plan(root, plan, approval_check=True, as_of=as_of)
    if plan_report["status"] != "VALID":
        return {"status": "BLOCKED", "issues": [_issue("SCOPE_BASELINE_INVALID", "approved sprint baseline is invalid", detail=plan_report)], "authorization_granted": False}
    canonical_check = _canonical_plan_check(root, plan) if require_canonical else {"status": "VALID", "plan": plan}
    if canonical_check["status"] != "VALID":
        return {"status": "BLOCKED", "issues": [_issue("SCOPE_BASELINE_NOT_CANONICAL", "scope must derive from the immutable canonical sprint plan", detail=canonical_check)], "authorization_granted": False}

    current_plan = {**plan, "tasks": [dict(item) for item in plan["tasks"]]}
    current_scope = plan["scope_revision"]
    try:
        current_number = int(current_scope.rsplit("-r", 1)[1])
    except (AttributeError, ValueError, IndexError):
        return {"status": "INVALID", "issues": [_issue("SCOPE_BASELINE_REVISION_INVALID", "baseline scope revision is malformed")], "authorization_granted": False}
    seen: set[str] = set()
    canceled: set[str] = set()
    reports: list[dict[str, Any]] = []
    from specforge.record_store import RecordStore
    store = RecordStore(root)
    canonical_revisions = [
        item for item in store.list("scope_revisions")
        if isinstance(item, dict) and item.get("sprint_id") == plan.get("sprint", {}).get("id")
    ]
    canonical_revisions.sort(key=lambda item: int(item["revision_id"].rsplit("-r", 1)[1]) if isinstance(item.get("revision_id"), str) and item["revision_id"].rsplit("-r", 1)[-1].isdigit() else -1)
    revisions_at_cutoff = canonical_revisions
    if as_of is not None:
        cutoff = _event_time(as_of)
        if cutoff is None:
            return {"status": "INVALID", "issues": [_issue("SCOPE_EVALUATION_TIME_INVALID", "scope evaluation requires an unambiguous timezone-aware cutoff")], "authorization_granted": False}
        revisions_at_cutoff = []
        for item in canonical_revisions:
            created_at = _event_time(item.get("created_at"))
            # Keep malformed timestamps in the selected set so normal schema and
            # semantic validation reports the corrupt canonical record.
            if created_at is None or created_at <= cutoff:
                revisions_at_cutoff.append(item)
    if canonical_json(canonical_revisions) != canonical_json(revisions) and canonical_json(revisions_at_cutoff) != canonical_json(revisions):
        return {"status": "BLOCKED", "issues": [_issue("SCOPE_REVISION_SET_MISMATCH", "caller scope revisions must equal the complete immutable revision chain for this sprint")], "authorization_granted": False}
    # An as-of evaluation uses only revisions that already existed at its
    # cutoff, even when the caller supplied the complete current chain.
    revisions = revisions_at_cutoff
    for revision in revisions:
        if not isinstance(revision, dict):
            return {"status": "INVALID", "issues": [_issue("SCOPE_REVISION_MALFORMED", "scope revision must be an object")], "authorization_granted": False}
        revision_id = revision.get("revision_id")
        expected_id = f"SCOPE-r{current_number + 1}"
        if revision_id in seen or revision_id != expected_id or revision.get("previous_revision") != current_scope:
            return {"status": "INVALID", "issues": [_issue("SCOPE_REVISION_CHAIN_INVALID", "scope revisions must be unique, sequential and name the exact preceding revision", revision_id=revision_id, expected_revision=expected_id, expected_previous=current_scope)], "authorization_granted": False}
        if revision.get("base_plan_revision") != plan["sprint"]["revision"]:
            return {"status": "STALE", "issues": [_issue("SCOPE_REVISION_BASELINE_STALE", "scope revision targets a different sprint plan baseline", revision_id=revision_id)], "authorization_granted": False}
        try:
            canonical_revision = store.read("scope_revisions", revision_id)
        except (ContextError, OSError):
            return {"status": "BLOCKED", "issues": [_issue("SCOPE_REVISION_NOT_CANONICAL", "approved scope revision is absent from immutable record storage", revision_id=revision_id)], "authorization_granted": False}
        if canonical_json(canonical_revision) != canonical_json(revision):
            return {"status": "BLOCKED", "issues": [_issue("SCOPE_REVISION_CANONICAL_MISMATCH", "caller revision differs from the immutable scope revision", revision_id=revision_id)], "authorization_granted": False}
        report = validate_scope_revision(root, current_plan, revision, as_of=as_of)
        reports.append(report)
        if report["status"] != "VALID":
            return {"status": report["status"], "issues": [_issue("SCOPE_REVISION_REJECTED", f"scope revision {revision_id} is not applicable", detail=report)], "reports": reports, "authorization_granted": False}
        tasks = {item["id"]: {**item, "effort_weight": float(report["weights"][item["id"]])} for item in current_plan["tasks"] if item["id"] in report["weights"]}
        tasks.update({item["id"]: item for item in report.get("added_tasks", [])})
        if canceled & {change.get("task_id") for change in revision.get("changes", [])}:
            return {"status": "INVALID", "issues": [_issue("CANCELLED_TASK_REVISED", "a cancelled task cannot be silently reweighted, re-added or cancelled again")], "reports": reports, "authorization_granted": False}
        canceled.update(report["cancelled_task_ids"])
        current_plan = {**current_plan, "scope_revision": revision_id, "tasks": list(tasks.values())}
        current_scope = revision_id
        current_number += 1
        seen.add(revision_id)
    return {
        "status": "VALID", "baseline_revision": plan["scope_revision"], "revision": current_scope,
        "revision_chain": [plan["scope_revision"], *[item.get("revision_id") for item in revisions]],
        "effective_plan": current_plan, "cancelled_task_ids": sorted(canceled),
        "denominator": str(sum((_decimal(item.get("effort_weight")) or Decimal(0) for item in current_plan["tasks"]), Decimal(0))),
        "reports": reports, "authorization_granted": False,
    }


def _transition_semantic_errors(
    plan: dict[str, Any], event: dict[str, Any], states: dict[str, str], *, root: Path | None,
    semantic: dict[str, Any] | None, evaluated_at: str, preview: bool = False,
) -> list[dict[str, Any]]:
    """Shared transition preconditions used by replay and prospective preview."""
    errors: list[dict[str, Any]] = []
    event_id = event.get("event_id")
    def reject(code: str, message: str) -> None:
        errors.append(_issue(code, message, event_id=event_id))

    allowed_scope_revisions = set((semantic or {}).get("scope_revision_chain", [plan.get("scope_revision")]))
    scope_matches = event.get("scope_revision") == plan.get("scope_revision") if preview else event.get("scope_revision") in allowed_scope_revisions
    if event.get("plan_revision") != plan.get("sprint", {}).get("revision") or not scope_matches:
        reject("TRANSITION_SCOPE_MISMATCH", "transition does not target the evaluated plan and effective scope revision")
    project = event.get("project")
    if project is not None and project != plan.get("project"):
        reject("TRANSITION_PROJECT_MISMATCH", "transition project/repository identity differs from the canonical sprint plan")
    if preview and project != plan.get("project"):
        reject("TRANSITION_PROJECT_REQUIRED", "new transitions must bind the project and repository identity")
    if preview and event.get("sprint_id") != plan.get("sprint", {}).get("id"):
        reject("TRANSITION_SPRINT_REQUIRED", "new transitions must bind the canonical sprint identity")
    kind, identifier = event.get("entity_type"), event.get("entity_id")
    if kind == "sprint" and identifier != plan.get("sprint", {}).get("id"):
        reject("TRANSITION_ENTITY_UNKNOWN", "sprint transition targets an entity outside the approved plan")
    elif kind == "task" and identifier not in {item.get("id") for item in plan.get("tasks", []) if isinstance(item, dict)}:
        reject("TRANSITION_ENTITY_UNKNOWN", "task transition targets an entity outside the effective approved scope")
    elif kind in {"evidence", "review"}:
        records = (semantic or {}).get("evidence_by_id" if kind == "evidence" else "reviews", {})
        if not any(key[0] == identifier for key in records if isinstance(key, tuple) and len(key) == 2):
            reject("TRANSITION_ENTITY_UNKNOWN", f"{kind} transition has no exact record in the evaluated project")
    elif kind == "scope_revision":
        revisions = (semantic or {}).get("scope_revisions", [])
        if not any(item.get("revision_id") == identifier for item in revisions if isinstance(item, dict)):
            reject("TRANSITION_ENTITY_UNKNOWN", "scope transition has no revision in the evaluated canonical scope chain")

    try:
        occurred = datetime.fromisoformat(event["occurred_at"].replace("Z", "+00:00"))
        evaluated = datetime.fromisoformat(evaluated_at.replace("Z", "+00:00"))
        if occurred > evaluated:
            reject("TRANSITION_FROM_FUTURE", "event timestamp is later than the evaluation time")
    except (KeyError, ValueError, TypeError):
        reject("TRANSITION_TIME_INVALID", "event or evaluation timestamp is invalid")

    event_type = kind
    target = event.get("to_state")
    approval_request = _approval_request(plan, event)
    task_for_event = next((item for item in plan.get("tasks", []) if item.get("id") == identifier), None) if event_type == "task" else None
    required_roles = {"product_owner"} if approval_request else {"architect", "reviewer"} if target in {"accepted", "rejected"} else {"implementer", "product_owner"} if target == "active" else {task_for_event.get("assigned_role")} if task_for_event is not None and target in {"in_progress", "review"} else set()
    if required_roles and event.get("actor", {}).get("role") not in required_roles:
        reject("TRANSITION_ROLE_MISMATCH", f"{target} requires a declared role in {sorted(required_roles)}")
    if target in {"accepted", "rejected"} and event.get("actor", {}).get("identity", "").casefold() == event.get("recorded_by", {}).get("identity", "").casefold():
        reject("SELF_ACCEPTANCE", "recorded_by identity cannot independently accept or reject the same transition")
    if task_for_event is not None and target in {"accepted", "rejected"}:
        reviewer_identity = event.get("actor", {}).get("identity", "").casefold()
        if reviewer_identity == task_for_event.get("assigned_actor", "").casefold():
            reject("SELF_REVIEW", "the task implementer cannot accept or reject their own task")
        if reviewer_identity not in {str(item).casefold() for item in task_for_event.get("reviewer_actors", [])}:
            reject("TASK_REVIEWER_UNASSIGNED", "the reviewer must be explicitly designated for this task scope")
    if event_type == "task":
        task = next((item for item in plan.get("tasks", []) if item.get("id") == identifier), None)
        if task is not None:
            if target in {"in_progress", "review"} and (event.get("actor", {}).get("identity", "").casefold() != task.get("assigned_actor", "").casefold() or event.get("actor", {}).get("role") != task.get("assigned_role")):
                reject("TRANSITION_ACTOR_MISMATCH", "task execution transition actor/role differs from the assigned actor")
            if target == "in_progress":
                unmet = [dep for dep in task.get("dependencies", []) if states.get(f"task:{dep}") != "accepted"]
                if unmet:
                    reject("DEPENDENCIES_UNSATISFIED", f"task dependencies are not effectively accepted: {', '.join(unmet)}")
                if task.get("resource_plan_refs"):
                    reports = (semantic or {}).get("resource_reports", [])
                    if not any(item.get("status") == "VALID" and item.get("task_id") == identifier for item in reports if isinstance(item, dict)):
                        reject("RESOURCE_PLAN_UNVERIFIED", "task requires a current valid resource execution/plan record")
            if target == "review":
                ctx = semantic or {}
                evidence = ctx.get("evidence_by_id", {})
                catalog = ctx.get("catalog", {})
                refs = {(item.get("id"), item.get("revision")) for item in event.get("evidence_refs", []) if isinstance(item, dict)}
                required = {(cid, catalog[cid].get("revision", 1)) for cid in task.get("acceptance_refs", []) if cid in catalog and catalog[cid].get("mandatory", True) and catalog[cid].get("applicability") == "applicable"}
                covered: set[tuple[str, int]] = set()
                for key in refs:
                    row = evidence.get(key)
                    valid_status = row and row.get("status") == "VALID"
                    historical_status = row and (semantic or {}).get("historical_event") and row.get("status") == "STALE" and _historical_artifact_bytes_match(root, row, event.get("source_commit", ""))
                    if (valid_status or historical_status) and row.get("outcome") == "passed" and row.get("evidence_class") in {"structurally_verified", "execution_recorded"} and row.get("task_ref") == {"id": identifier, "revision": task.get("revision")}:
                        covered.update((ref.get("id"), ref.get("revision")) for ref in row.get("criteria", []) if isinstance(ref, dict))
                if not required or not required.issubset(covered):
                    reject("TASK_REVIEW_EVIDENCE_INSUFFICIENT", "review transition lacks current passing evidence for every required task criterion")
            if target == "accepted":
                refs = {(item.get("id"), item.get("revision")) for item in event.get("evidence_refs", []) if isinstance(item, dict)}
                matrix = (semantic or {}).get("accepted_evidence_matrix", [])
                catalog = (semantic or {}).get("catalog", {})
                required_criteria = {
                    (criterion_id, catalog[criterion_id].get("revision", 1))
                    for criterion_id in task.get("acceptance_refs", [])
                    if criterion_id in catalog and catalog[criterion_id].get("mandatory", True) and catalog[criterion_id].get("applicability") == "applicable"
                }
                invalid_lifecycle = {"rejected", "stale", "invalidated", "withdrawn"}
                matches = [
                    item for item in matrix
                    if item.get("task_ref") == {"id": identifier, "revision": task.get("revision")}
                    and (item.get("evidence_ref", {}).get("id"), item.get("evidence_ref", {}).get("revision")) in refs
                    and states.get(f"evidence:{item.get('evidence_ref', {}).get('id')}@r{item.get('evidence_ref', {}).get('revision')}", "submitted") not in invalid_lifecycle
                    and all(states.get(f"review:{ref.get('id')}@r{ref.get('revision')}", "submitted") not in invalid_lifecycle for ref in item.get("review_refs", []))
                ]
                if not matches and (semantic or {}).get("historical_event"):
                    review_index = (semantic or {}).get("reviews", {})
                    for ref in refs:
                        if not ref[0].startswith("REV-"):
                            continue
                        review = review_index.get(ref, {})
                        if not review:
                            continue
                        raw_review = {key: value for key, value in review.items() if key not in {"status", "errors", "superseded", "authenticity", "context_commit", "lifecycle_state"}}
                        evidence_index = (semantic or {}).get("evidence_by_id", {})
                        evidence_records = [
                            value for key, value in evidence_index.items()
                            if isinstance(key, tuple) and isinstance(value, dict)
                        ]
                        from specforge.evidence import validate_review_record
                        review_check = validate_review_record(
                            root, raw_review, evidence_records, project=plan["project"],
                            sprint_plan=plan, acceptance_catalog={"criteria": list((semantic or {}).get("catalog", {}).values())},
                            as_of=event.get("occurred_at"), historical_context_commit=event.get("source_commit"),
                        )
                        if review_check.get("status") != "VALID" or review.get("decision") != "accepted":
                            continue
                        review_evidence_keys = {(item.get("id"), item.get("revision")) for item in review.get("evidence_refs", []) if isinstance(item, dict)}
                        if not review_evidence_keys or not review_evidence_keys.issubset(refs):
                            continue
                        for criterion in review.get("criteria", []):
                            if criterion.get("decision") == "accepted":
                                for evidence_ref in review.get("evidence_refs", []):
                                    evidence_key = (evidence_ref.get("id"), evidence_ref.get("revision"))
                                    evidence_record = (semantic or {}).get("evidence_by_id", {}).get(evidence_key, {})
                                    evidence_covers = any(item.get("id") == criterion.get("id") and item.get("revision") == criterion.get("revision") for item in evidence_record.get("criteria", []) if isinstance(item, dict))
                                    if evidence_covers:
                                        matches.append({"task_ref": {"id": identifier, "revision": task.get("revision")}, "criterion": {"id": criterion.get("id"), "revision": criterion.get("revision")}, "evidence_ref": {"id": evidence_key[0], "revision": evidence_key[1]}, "review_refs": [{"id": ref[0], "revision": ref[1]}]})
                review_refs = {ref for item in matches for ref in ((row.get("id"), row.get("revision")) for row in item.get("review_refs", []))}
                matched_criteria = {
                    (item.get("criterion", {}).get("id"), item.get("criterion", {}).get("revision"))
                    for item in matches if isinstance(item.get("criterion"), dict)
                }
                if not required_criteria.issubset(matched_criteria):
                    reject("TASK_ACCEPTANCE_CRITERIA_INCOMPLETE", "acceptance transition does not include exact independent reviews for every mandatory applicable criterion")
                if not matches or not review_refs.issubset(refs):
                    reject("TASK_ACCEPTANCE_REVIEW_INSUFFICIENT", "acceptance transition lacks exact current independent reviews and evidence for this task")
                review_index = (semantic or {}).get("reviews", {})
                reviewers = {review_index.get(ref, {}).get("reviewer", {}).get("identity", "").casefold() for ref in review_refs}
                if not reviewers or event.get("actor", {}).get("identity", "").casefold() not in reviewers:
                    reject("TASK_REVIEWER_MISMATCH", "accepting actor must be the reviewer recorded for the exact accepted evidence")
    elif event_type in {"evidence", "review"}:
        records = (semantic or {}).get("evidence_by_id" if event_type == "evidence" else "reviews", {})
        exact = _lifecycle_reference(event, event_type)
        record = records.get(exact) if exact is not None else None
        refs = {(item.get("id"), item.get("revision")) for item in event.get("evidence_refs", []) if isinstance(item, dict)}
        if record is None or exact not in refs or sum(1 for item in event.get("evidence_refs", []) if isinstance(item, dict) and item.get("id") == identifier) != 1:
            reject("TRANSITION_RECORD_REFERENCE", f"{event_type} lifecycle event must reference its exact immutable record revision")
        elif event_type == "evidence":
            if target == "accepted" and (record.get("status") != "VALID" or record.get("outcome") != "passed" or record.get("evidence_class") == "reported"):
                reject("EVIDENCE_LIFECYCLE_INVALID", "only current passing non-reported evidence may enter accepted lifecycle state")
        else:
            if target == "accepted" and (record.get("decision") != "accepted" or record.get("status") not in {"VALID", "STALE"}):
                reject("REVIEW_LIFECYCLE_INVALID", "only an accepted review record with valid structure may enter accepted lifecycle state")
            if target == "accepted" and record.get("reviewer", {}).get("identity", "").casefold() != event.get("actor", {}).get("identity", "").casefold():
                reject("REVIEW_ACTOR_MISMATCH", "review lifecycle event actor differs from the declared reviewer")
    if event_type == "sprint" and target == "closed":
        close_report = (semantic or {}).get("closure_reports", {}).get(event_id)
        if not isinstance(close_report, dict) or close_report.get("status") != "READY":
            reject("G3_FINAL_CLOSE_NOT_READY", "sprint closure requires a current satisfactory G3 final-close evaluation")

    if approval_request:
        approval_ref = event.get("approval_reference")
        if not approval_ref:
            reject("TRANSITION_APPROVAL_MISSING", f"{target} requires a separate approval reference")
        elif root is not None:
            # Historical validity is evaluated at event time; a later expiry does
            # not rewrite the validity of a transition already performed.
            approval = validate_approval(root, approval_ref, expected_action=approval_request["action"], project_id=plan["project"]["id"], required_role=approval_request["role"], required_scope=approval_request["scope"], expected_destination=approval_request["destination"], as_of=event["occurred_at"])
            if approval.get("status") != "DECLARATION_VALID":
                reject("TRANSITION_APPROVAL_INVALID", "approval was not applicable to this transition at its recorded event time")
    return errors


def derive_states(plan: dict[str, Any], events: list[dict[str, Any]], *, root: Path | None = None, as_of: str | None = None, semantic: dict[str, Any] | None = None) -> dict[str, Any]:
    """Replay history through the same semantic preconditions used by preview."""
    if root is not None:
        baseline_plan = (semantic or {}).get("baseline_plan", plan)
        canonical = _canonical_plan_check(root, baseline_plan)
        baseline_validation = validate_sprint_plan(root, baseline_plan, approval_check=False, as_of=as_of) if canonical.get("status") == "VALID" else {"status": "BLOCKED"}
        if canonical.get("status") != "VALID" or baseline_validation.get("status") != "VALID":
            return {"states": {}, "implementation_recorded": {}, "issues": [_issue("TRANSITION_PLAN_NOT_CANONICAL", "state replay requires the immutable canonical sprint plan and a structurally valid baseline", detail=canonical)], "status": "BLOCKED", "stale_event_ids": [], "recovered_entities": []}
    semantic = dict(semantic or {})
    semantic.setdefault("baseline_plan", plan)
    semantic.setdefault("scope_revision_chain", [plan.get("scope_revision")])
    evaluated_at = as_of or datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    all_scope_revisions = semantic.get("scope_revisions", [])
    if root is not None and isinstance(semantic.get("scope_revisions"), list):
        scope_at_cutoff = resolve_effective_scope(
            root, semantic["baseline_plan"], all_scope_revisions, as_of=evaluated_at,
        )
        if scope_at_cutoff.get("status") != "VALID":
            return {"states": {}, "implementation_recorded": {}, "issues": scope_at_cutoff.get("issues", []), "status": "BLOCKED", "stale_event_ids": [], "recovered_entities": []}
        plan = scope_at_cutoff["effective_plan"]
        semantic["scope_revision_chain"] = scope_at_cutoff["revision_chain"]
    state_semantic = _semantic_at_event(semantic, {"occurred_at": evaluated_at})
    states = {"sprint:" + plan["sprint"]["id"]: "proposed"}
    states.update({"task:" + task["id"]: "proposed" for task in plan["tasks"]})
    for key in state_semantic.get("evidence_by_id", {}):
        states.setdefault(f"evidence:{key[0]}@r{key[1]}", "submitted")
    for key in state_semantic.get("reviews", {}):
        states.setdefault(f"review:{key[0]}@r{key[1]}", "submitted")
    for revision in state_semantic.get("scope_revisions", []):
        if isinstance(revision, dict) and isinstance(revision.get("revision_id"), str):
            states.setdefault(f"scope_revision:{revision['revision_id']}", "proposed")
    issues: list[dict[str, Any]] = []
    if root is None:
        issues.append(_issue("TRANSITION_GIT_CONTEXT_UNAVAILABLE", "replay without a repository root cannot verify canonical plan, approvals or commit provenance", "review"))
    seen_ids: set[str] = set()
    last_sequence: dict[str, int] = defaultdict(int)
    stale_history: set[str] = set()
    recovered_history: set[str] = set()
    stale_event_ids: list[str] = []
    implementation_recorded = {task["id"]: False for task in plan.get("tasks", [])}
    inspector = GitInspector(root) if root is not None else None
    snapshot = inspector.inspect() if inspector is not None else None
    evaluation_cutoff = _event_time(evaluated_at)
    valid_times: dict[int, datetime] = {}
    for index, event in enumerate(events):
        if isinstance(event, dict):
            moment = _event_time(event.get("occurred_at"))
            if moment is not None:
                valid_times[index] = moment
    tie_groups: dict[datetime, list[dict[str, Any]]] = defaultdict(list)
    for index, event in enumerate(events):
        if index in valid_times and isinstance(event, dict) and (evaluation_cutoff is None or valid_times[index] <= evaluation_cutoff):
            tie_groups[valid_times[index]].append(event)
    ordered = [
        (valid_times[index], index, event)
        for index, event in enumerate(events)
        if index in valid_times and isinstance(event, dict) and (evaluation_cutoff is None or valid_times[index] <= evaluation_cutoff)
    ]
    ordered.sort(key=lambda row: (row[0], row[2].get("entity_type", ""), row[2].get("entity_id", ""), row[2].get("sequence", 0), row[1]))
    invalid_times = len(events) - len(valid_times)
    if invalid_times:
        issues.append(_issue("TRANSITION_TIME_INVALID", "one or more events lack an unambiguous timezone-aware occurred_at and were excluded from replay"))
    for moment, _index, event in ordered:
        errs = validate(packaged_schema("transition-event.schema.json"), event)
        if errs:
            issues.append(_issue("INVALID_TRANSITION_EVENT", "transition event schema is invalid", detail=errs))
            continue
        key = _state_key(event)
        if event["event_id"] in seen_ids:
            issues.append(_issue("DUPLICATE_EVENT", f"duplicate transition event ID: {event['event_id']}"))
            continue
        seen_ids.add(event["event_id"])
        event_plan = plan
        if root is not None and isinstance(semantic.get("scope_revisions"), list):
            scope_at_event = resolve_effective_scope(
                root, semantic["baseline_plan"], all_scope_revisions, as_of=event["occurred_at"],
            )
            if scope_at_event.get("status") != "VALID":
                issues.extend(scope_at_event.get("issues", []))
                continue
            event_plan = scope_at_event["effective_plan"]
        entity_exists = key in states
        if event["entity_type"] == "task":
            entity_exists = any(item.get("id") == event.get("entity_id") for item in event_plan.get("tasks", []) if isinstance(item, dict))
        elif event["entity_type"] == "evidence" or event["entity_type"] == "review":
            records = (semantic or {}).get("evidence_by_id" if event["entity_type"] == "evidence" else "reviews", {})
            exact_ref = _lifecycle_reference(event, event["entity_type"])
            records_at_event = _semantic_at_event(semantic, event).get("evidence_by_id" if event["entity_type"] == "evidence" else "reviews", {})
            entity_exists = exact_ref in records_at_event if exact_ref else False
        if event["entity_type"] == "scope_revision":
            records_at_event = _semantic_at_event(semantic, event).get("scope_revisions", [])
            entity_exists = any(item.get("revision_id") == event["entity_id"] for item in records_at_event if isinstance(item, dict))
        if not entity_exists:
            issues.append(_issue("TRANSITION_ENTITY_UNKNOWN", f"transition entity does not exist in evaluated project/scope: {key}"))
            continue
        expected_sequence = last_sequence[key] + 1
        current = states[key]
        source_current = True
        if inspector is not None and snapshot is not None:
            source_current = inspector.commit_exists(event["source_commit"]) and inspector.is_ancestor(event["source_commit"], snapshot.commit) is True
            if not inspector.commit_exists(event["source_commit"]):
                issues.append(_issue("TRANSITION_SOURCE_MISSING", "transition source commit does not exist", event_id=event["event_id"]))
                continue
        if not source_current:
            stale_history.add(key)
            stale_event_ids.append(event["event_id"])
        elif key in stale_history and event["from_state"] == "stale":
            current = "stale"
            states[key] = "stale"
            recovered_history.add(key)
        if event["sequence"] != expected_sequence or event["from_state"] != current:
            issues.append(_issue("TRANSITION_CHAIN_MISMATCH", f"transition sequence or prior state mismatch for {key}"))
            continue
        if _ambiguous_causal_tie(event, tie_groups[moment], event_plan):
            issues.append(_issue("TRANSITION_CAUSAL_TIMESTAMP_AMBIGUOUS", "a favorable transition shares its timestamp with an event needed to establish causal order", event_id=event["event_id"]))
            continue
        if event["to_state"] not in TRANSITIONS.get(event["entity_type"], {}).get(current, set()):
            issues.append(_issue("TRANSITION_NOT_ALLOWED", f"transition {current} -> {event['to_state']} is not authorized for {event['entity_type']}"))
            continue
        # Replay asks whether the event was valid at its source commit. Preview
        # separately applies current eligibility rules before offering a write.
        event_semantic = {**_semantic_at_event(semantic, event), "historical_event": True}
        # Lifecycle state is also time-dependent. A squash may make an old
        # transition stale in today's context, but that must not rewrite the
        # state against which the original event was recorded.
        event_semantic["evidence_by_id"] = {
            key: {**value, "lifecycle_state": states.get(f"evidence:{key[0]}@r{key[1]}", "submitted")}
            for key, value in event_semantic.get("evidence_by_id", {}).items()
        }
        event_semantic["reviews"] = {
            key: {**value, "lifecycle_state": states.get(f"review:{key[0]}@r{key[1]}", "submitted")}
            for key, value in event_semantic.get("reviews", {}).items()
        }
        semantic_errors = _transition_semantic_errors(event_plan, event, states, root=root, semantic=event_semantic, evaluated_at=event["occurred_at"])
        if semantic_errors:
            issues.extend(semantic_errors)
            continue
        states[key] = event["to_state"]
        last_sequence[key] = event["sequence"]
        if event["entity_type"] == "task":
            if event["to_state"] == "review":
                implementation_recorded[event["entity_id"]] = True
            elif event["to_state"] in {"in_progress", "proposed", "ready"}:
                implementation_recorded[event["entity_id"]] = False
    for key in stale_history - recovered_history:
        states[key] = "stale"
        issues.append(_issue("TRANSITION_CONTEXT_STALE", f"latest transition context for {key} is not an ancestor of the evaluated commit; append a current revalidation transition", "review", entity=key))
    blocking = any(item["severity"] == "blocking" for item in issues)
    status = "BLOCKED" if blocking else "NEEDS_REVIEW" if issues else "VALID"
    return {"states": states, "implementation_recorded": implementation_recorded, "issues": issues, "status": status, "stale_event_ids": sorted(stale_event_ids), "recovered_entities": sorted(recovered_history)}


def preview_transition(
    root: Path, plan: dict[str, Any], event: Any, events: list[dict[str, Any]], *, apply: bool = False,
    as_of: str | None = None, evaluation_bundle: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Replay and preview share semantic rules; applying rechecks under StoreLock."""
    errors = validate(packaged_schema("transition-event.schema.json"), event)
    if errors:
        return {"status": "INVALID", "errors": errors, "authorization_granted": False, "event_written": False}
    plan_report = validate_sprint_plan(root, plan, approval_check=True, as_of=as_of)
    canonical_plan = _canonical_plan_check(root, plan)
    if plan_report["status"] != "VALID" or canonical_plan["status"] != "VALID":
        return {"status": "BLOCKED", "errors": ["sprint plan or scope is not the immutable approved canonical plan"], "plan": plan_report, "canonical_plan": canonical_plan, "authorization_granted": False, "event_written": False}
    baseline_plan = canonical_plan["plan"]
    effective_plan = baseline_plan
    inspector = GitInspector(root)
    snapshot = inspector.inspect()
    if event.get("project") != baseline_plan.get("project"):
        return {"status": "BLOCKED", "errors": ["new transition must identify the canonical project and repository"], "authorization_granted": False, "event_written": False}
    if event["source_commit"] != snapshot.commit:
        return {"status": "STALE", "errors": ["event source commit differs from the current context commit"], "authorization_granted": False, "event_written": False}
    if not isinstance(events, list):
        return {"status": "INVALID", "errors": ["transition history must be an array"], "authorization_granted": False, "event_written": False}
    now = as_of or datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    semantic: dict[str, Any] = {"scope_revisions": (evaluation_bundle or {}).get("scope_revisions", []), "scope_revision_chain": [baseline_plan.get("scope_revision")], "baseline_plan": baseline_plan}
    bundle_fingerprint = None
    event_fingerprint = hashlib.sha256(canonical_json(event)).hexdigest()
    if evaluation_bundle is not None:
        from specforge.spec_engine import audit_traceability
        evaluation_bundle = {**evaluation_bundle, "sprint_plan": baseline_plan, "transition_events": events}
        bundle_fingerprint = _evaluation_bundle_fingerprint(evaluation_bundle)
        trace = audit_traceability(root, evaluation_bundle, as_of=as_of)
        semantic = _transition_semantic_context(evaluation_bundle, baseline_plan, trace)
        recovery_preview = event.get("entity_type") == "task" and event.get("from_state") == "stale" and event.get("to_state") == "review"
        incremental_task_transition = event.get("entity_type") == "task" and event.get("to_state") in {"ready", "in_progress", "blocked"}
        review_only_trace = trace.get("status") == "NEEDS_REVIEW" and not any(item.get("severity") == "blocking" for item in trace.get("issues", []))
        if trace.get("status") != "READY" and not (review_only_trace and (recovery_preview or incremental_task_transition)):
            return {"status": "BLOCKED", "errors": ["evaluation bundle is not semantically valid for transition preview"], "traceability": trace, "authorization_granted": False, "event_written": False}
        if isinstance(trace.get("effective_plan"), dict):
            effective_plan = trace["effective_plan"]
            plan = effective_plan
    if event.get("entity_type") == "sprint" and event.get("to_state") == "closed":
        if evaluation_bundle is None:
            return {"status": "BLOCKED", "errors": ["G3 final-close requires the complete evaluation bundle"], "authorization_granted": False, "event_written": False}
        from specforge.readiness import evaluate_readiness
        cutoff = _event_time(event.get("occurred_at"))
        prior_events = [item for item in events if isinstance(item, dict) and cutoff is not None and _event_time(item.get("occurred_at")) is not None and _event_time(item.get("occurred_at")) < cutoff]
        preclose_bundle = {**evaluation_bundle, "transition_events": prior_events}
        close_report = evaluate_readiness(root, "G3", evaluation_bundle=preclose_bundle, stage="final_close", as_of=event.get("occurred_at"))
        semantic["closure_reports"] = {event.get("event_id"): close_report}
    history = derive_states(plan, events, root=root, as_of=now, semantic=semantic)
    recovering_stale_task = event.get("entity_type") == "task" and event.get("from_state") == "stale" and event.get("to_state") == "review"
    history_recoverable = history.get("status") == "NEEDS_REVIEW" and recovering_stale_task and all(item.get("code") == "TRANSITION_CONTEXT_STALE" for item in history.get("issues", []))
    if history["status"] != "VALID" and not history_recoverable:
        return {"status": "BLOCKED", "errors": ["transition history does not satisfy the shared semantic preconditions"], "history": history, "authorization_granted": False, "event_written": False}
    key = _state_key(event)
    current = history["states"].get(key)
    if current != event["from_state"]:
        return {"status": "STALE", "errors": ["expected prior state changed since preview"], "current_state": current, "authorization_granted": False, "event_written": False}
    expected_sequence = max((item.get("sequence", 0) for item in events if isinstance(item, dict) and _state_key(item) == key), default=0) + 1
    if event["sequence"] != expected_sequence:
        return {"status": "STALE", "errors": ["event sequence changed since preview"], "expected_sequence": expected_sequence, "authorization_granted": False, "event_written": False}
    if event["to_state"] not in TRANSITIONS.get(event["entity_type"], {}).get(current, set()):
        return {"status": "INVALID", "errors": ["state transition is not in the authorized transition table"], "authorization_granted": False, "event_written": False}
    current_preconditions = _transition_semantic_errors(plan, event, history["states"], root=root, semantic=semantic, evaluated_at=now, preview=True)
    if current_preconditions:
        return {"status": "BLOCKED", "errors": current_preconditions, "authorization_granted": False, "event_written": False}
    approval_request = _approval_request(plan, event)
    approval = None
    if approval_request:
        approval = validate_approval(root, event["approval_reference"], expected_action=approval_request["action"], project_id=plan["project"]["id"], required_role=approval_request["role"], required_scope=approval_request["scope"], expected_destination=approval_request["destination"], as_of=now)
        if approval.get("status") != "DECLARATION_VALID":
            return {"status": "BLOCKED", "errors": ["approval is not applicable at the time of this new operation"], "approval": approval, "authorization_granted": False, "event_written": False}
    candidate = derive_states(plan, [*events, event], root=root, as_of=now, semantic=semantic)
    if candidate["status"] != "VALID" or candidate["states"].get(key) != event["to_state"]:
        return {"status": "BLOCKED", "errors": ["replay rejected this event under the same transition rules"], "history": candidate, "authorization_granted": False, "event_written": False}
    if not apply:
        return {"status": "PREVIEW_VALID", "event": event, "current_state": current, "effective_plan": effective_plan, "approval": approval, "authorization_granted": False, "effective_permissions": "not_checked", "event_written": False}

    try:
        directory = ensure_directory(root.resolve(strict=True), ".specforge/records/transitions")
        with StoreLock(directory / ".lock"):
            canonical_plan = _canonical_plan_check(root, baseline_plan)
            current_snapshot = GitInspector(root).inspect()
            if canonical_plan["status"] != "VALID" or _git_context_signature(current_snapshot) != _git_context_signature(snapshot):
                return {"status": "STALE", "errors": ["canonical plan or Git context changed while applying the transition"], "authorization_granted": False, "event_written": False}
            canonical_events: list[dict[str, Any]] = []
            for path in sorted(directory.glob("*.json")):
                try:
                    import json
                    canonical_events.append(json.loads(path.read_text(encoding="utf-8")))
                except (OSError, ValueError):
                    return {"status": "BLOCKED", "errors": ["canonical transition history is unreadable"], "authorization_granted": False, "event_written": False}
            if {item.get("event_id"): item for item in canonical_events} != {item.get("event_id"): item for item in events}:
                return {"status": "STALE", "errors": ["canonical transition history changed since preview"], "authorization_granted": False, "event_written": False}
            current_bundle = None if evaluation_bundle is None else {
                **evaluation_bundle,
                "sprint_plan": canonical_plan["plan"],
                "transition_events": canonical_events,
            }
            if hashlib.sha256(canonical_json(event)).hexdigest() != event_fingerprint:
                return {"status": "STALE", "errors": ["transition event changed while applying"], "authorization_granted": False, "event_written": False}
            if current_bundle is not None and _evaluation_bundle_fingerprint(current_bundle) != bundle_fingerprint:
                return {"status": "STALE", "errors": ["evaluation bundle changed while applying"], "authorization_granted": False, "event_written": False}
            if current_bundle is not None:
                from specforge.spec_engine import audit_traceability
                current_trace = audit_traceability(root, current_bundle, as_of=now)
                recovery_preview = event.get("entity_type") == "task" and event.get("from_state") == "stale" and event.get("to_state") == "review"
                incremental_task_transition = event.get("entity_type") == "task" and event.get("to_state") in {"ready", "in_progress", "blocked"}
                review_only_trace = current_trace.get("status") == "NEEDS_REVIEW" and not any(item.get("severity") == "blocking" for item in current_trace.get("issues", []))
                if current_trace.get("status") != "READY" and not (review_only_trace and (recovery_preview or incremental_task_transition)):
                    return {"status": "STALE", "errors": ["evaluation inputs changed or are no longer semantically valid"], "traceability": current_trace, "authorization_granted": False, "event_written": False}
                latest_plan = current_trace.get("effective_plan", canonical_plan["plan"])
                latest_semantic = _transition_semantic_context(current_bundle, canonical_plan["plan"], current_trace)
                # The G3 report was evaluated before lock acquisition. Reuse it
                # only after the repository signature, canonical plan, event
                # history, and bundle inputs have all been rechecked unchanged.
                latest_semantic["closure_reports"] = semantic.get("closure_reports", {})
            else:
                latest_plan = canonical_plan["plan"]
                latest_semantic = semantic
            latest = derive_states(latest_plan, canonical_events, root=root, as_of=now, semantic=latest_semantic)
            latest_recoverable = latest.get("status") == "NEEDS_REVIEW" and recovering_stale_task and all(item.get("code") == "TRANSITION_CONTEXT_STALE" for item in latest.get("issues", []))
            if (latest["status"] != "VALID" and not latest_recoverable) or latest["states"].get(key) != event["from_state"]:
                return {"status": "STALE", "errors": ["canonical effective state changed while applying the transition"], "history": latest, "authorization_granted": False, "event_written": False}
            application_errors = _transition_semantic_errors(latest_plan, event, latest["states"], root=root, semantic=latest_semantic, evaluated_at=now, preview=True)
            if application_errors:
                return {"status": "STALE", "errors": ["transition preconditions changed before the write", *application_errors], "authorization_granted": False, "event_written": False}
            if approval_request:
                approval = validate_approval(root, event["approval_reference"], expected_action=approval_request["action"], project_id=plan["project"]["id"], required_role=approval_request["role"], required_scope=approval_request["scope"], expected_destination=approval_request["destination"], as_of=now)
                if approval.get("status") != "DECLARATION_VALID":
                    return {"status": "STALE", "errors": ["approval expired or changed before write"], "approval": approval, "authorization_granted": False, "event_written": False}
            write_immutable(directory / f"{event['event_id']}.json", canonical_json(event))
    except (ContextError, OSError) as exc:
        return {"status": "BLOCKED", "errors": [str(exc)], "authorization_granted": False, "event_written": False}
    return {"status": "APPLIED_LOCAL", "event_id": event["event_id"], "event_written": True, "authorization_granted": False, "effective_permissions": "not_checked", "approval": approval}


def next_available(
    plan: dict[str, Any], events: list[dict[str, Any]], *, approved_scope: bool,
    readiness_result: Any = None, readiness_inputs: dict[str, Any] | None = None,
    readiness_status: str | None = None, blockers: list[str] | None = None,
    root: Path | None = None, evaluation_bundle: dict[str, Any] | None = None,
    as_of: str | None = None,
) -> dict[str, Any]:
    """Select deterministically from current canonical scope and recomputed readiness."""
    def blocked(code: str, message: str, **extra: Any) -> dict[str, Any]:
        return {"status": "BLOCKED", "issues": [_issue(code, message, **extra)], "next_task": None, "execution_authorized": False}
    if root is None:
        return blocked("REPOSITORY_REQUIRED", "task selection requires a repository root")
    canonical = _canonical_plan_check(root, plan)
    validation = validate_sprint_plan(root, plan, approval_check=True, as_of=as_of)
    if canonical["status"] != "VALID" or validation["status"] != "VALID":
        return blocked("SCOPE_NOT_CANONICAL", "approved sprint scope and its current approval must be verified")
    if not approved_scope:
        return blocked("SCOPE_NOT_APPROVED", "approved scope is required before selecting an available task")
    if readiness_status is not None:
        return blocked("READINESS_UNVERIFIED", "a bare readiness status string is not acceptable evidence")
    if not isinstance(readiness_inputs, dict) or not isinstance(readiness_result, dict):
        return blocked("READINESS_EVIDENCE_MISSING", "selection requires a readiness result and its inputs for current re-evaluation")
    from specforge.readiness import evaluate_readiness
    try:
        current_readiness = evaluate_readiness(
            root, "G2", profile=readiness_inputs.get("profile"),
            discovery=readiness_inputs.get("discovery"), manifest=readiness_inputs.get("manifest"),
            evidence=readiness_inputs.get("evidence"), acceptance_catalog=readiness_inputs.get("acceptance_catalog"),
            acceptance_catalog_path=readiness_inputs.get("acceptance_catalog_path"), as_of=as_of,
        )
    except (ContextError, GitInspectionError, OSError, ValueError, TypeError) as exc:
        return blocked("READINESS_REEVALUATION_FAILED", "readiness inputs could not be re-evaluated", error=type(exc).__name__)
    expected_identity = current_readiness.get("evaluation_identity", {})
    observed_identity = readiness_result.get("evaluation_identity", {})
    if current_readiness.get("status") != "READY" or readiness_result.get("status") != "READY" or observed_identity != expected_identity:
        return blocked("READINESS_NOT_CURRENT", "readiness is not READY for the exact current inputs, project, context and activity", current_status=current_readiness.get("status"))
    if expected_identity.get("gate") != "G2" or expected_identity.get("context_commit") != GitInspector(root).inspect().commit:
        return blocked("READINESS_CONTEXT_MISMATCH", "readiness gate or context commit does not match the current repository")
    if blockers:
        return {"status": "BLOCKED", "issues": [_issue("ACTIVE_BLOCKER", item) for item in blockers], "next_task": None, "execution_authorized": False}
    if not isinstance(evaluation_bundle, dict) or evaluation_bundle.get("sprint_plan") != plan:
        return blocked("EVALUATION_BUNDLE_MISSING", "selection requires the complete current evaluation bundle for dependencies, evidence and resources")
    from specforge.spec_engine import audit_traceability
    trace = audit_traceability(root, evaluation_bundle, as_of=as_of)
    if trace.get("status") != "READY":
        return blocked("TRACEABILITY_NOT_READY", "dependency evidence or resource limits are not currently verifiable", traceability_status=trace.get("status"))
    try:
        from specforge.context.audit import restore_context
        recovered_context = restore_context(root)
    except (ContextError, GitInspectionError, OSError, ValueError, TypeError) as exc:
        return blocked("CONTEXT_UNVERIFIED", "task selection requires a current recoverable checkpoint", error=type(exc).__name__)
    if recovered_context.get("status") != "READY" or recovered_context.get("recovered_context") is None:
        return blocked("CONTEXT_UNVERIFIED", "Context Engine could not verify a current checkpoint and its references", context_status=recovered_context.get("status"))
    recorded_blockers = recovered_context["recovered_context"].get("blockers", [])
    if recorded_blockers:
        return {"status": "BLOCKED", "issues": [_issue("CONTEXT_BLOCKER", str(item)) for item in recorded_blockers], "next_task": None, "execution_authorized": False}
    derived = trace.get("transition_history", {})
    if derived.get("status") != "VALID" or derived.get("states", {}).get(f"sprint:{plan['sprint']['id']}") != "active":
        return blocked("SPRINT_NOT_ACTIVE", "the sprint must be effectively active before selecting a task")
    from specforge.progress import calculate_progress
    effective_progress = calculate_progress(root, evaluation_bundle, as_of=as_of)
    if effective_progress.get("status") != "CALCULATED":
        return blocked("DEPENDENCY_ACCEPTANCE_UNVERIFIED", "task dependencies must have exact current acceptance records", progress_status=effective_progress.get("status"))
    accepted_tasks = {item.get("task_id") for item in effective_progress.get("tasks", []) if item.get("accepted") is True}
    canceled = set(trace.get("scope_resolution", {}).get("cancelled_task_ids", []))
    candidates = []
    for task in trace.get("effective_plan", {}).get("tasks", []):
        state = derived.get("states", {}).get("task:" + task["id"])
        deps_ready = all(dep in accepted_tasks and dep not in canceled for dep in task["dependencies"])
        role_ok = task["assigned_role"] in {"implementer", "product_owner"} and bool(task["assigned_actor"].strip())
        if task["id"] not in canceled and state == "ready" and deps_ready and role_ok:
            candidates.append(task)
    candidates.sort(key=lambda item: (-Decimal(str(item["effort_weight"])), item["id"]))
    return {"status": "AVAILABLE" if candidates else "NO_AVAILABLE_TASK", "next_task": candidates[0] if candidates else None, "candidates": [item["id"] for item in candidates], "readiness_evaluation_id": expected_identity.get("evaluation_id"), "execution_authorized": False}


def validate_scope_revision(root: Path, plan: dict[str, Any], revision: Any, *, as_of: str | None = None) -> dict[str, Any]:
    errors = validate(packaged_schema("scope-revision.schema.json"), revision)
    if errors:
        return {"status": "INVALID", "errors": errors, "authorization_granted": False}
    if revision["sprint_id"] != plan["sprint"]["id"] or revision["base_plan_revision"] != plan["sprint"]["revision"] or revision.get("previous_revision") != plan.get("scope_revision"):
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
