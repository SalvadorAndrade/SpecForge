"""Exact, derived sprint progress; percentages are never persisted as truth."""

from __future__ import annotations

from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

from specforge.approvals import validate_approval
from specforge.spec_engine import audit_traceability
from specforge.sprint_engine import derive_states, validate_scope_revision, validate_sprint_plan


def _number(value: Any) -> Decimal | None:
    if isinstance(value, bool):
        return None
    try:
        number = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        return None
    return number if number.is_finite() and number >= 0 else None


def calculate_progress(
    root: Path,
    bundle: Any,
    *,
    scope_revisions: list[dict[str, Any]] | None = None,
    as_of: str | None = None,
) -> dict[str, Any]:
    """Derive implementation, verified and independently accepted effort.

    A task contributes all-or-nothing to each numerator. Canceled tasks remain
    in the approved denominator; global progress requires a separate approved
    work-unit baseline and does not average sprint percentages.
    """
    if not isinstance(bundle, dict) or not isinstance(bundle.get("sprint_plan"), dict):
        return {"status": "INVALID", "error": "an evaluation bundle with sprint_plan is required", "authorization_granted": False}
    plan = bundle["sprint_plan"]
    plan_report = validate_sprint_plan(root, plan, approval_check=True, as_of=as_of)
    if plan_report["status"] != "VALID":
        return {"status": "BLOCKED", "plan": plan_report, "authorization_granted": False}
    trace = audit_traceability(root, bundle, as_of=as_of)
    if trace.get("status") == "INVALID":
        return {"status": "INVALID", "traceability": trace, "authorization_granted": False}
    events = bundle.get("transition_events", [])
    if not isinstance(events, list):
        return {"status": "INVALID", "error": "transition_events must be an array", "authorization_granted": False}

    weights = {task["id"]: _number(task.get("effort_weight")) for task in plan["tasks"]}
    if any(value is None for value in weights.values()) or sum((value or Decimal(0) for value in weights.values()), Decimal(0)) != Decimal(100):
        return {"status": "INVALID", "error": "weights must be finite, non-negative and sum exactly to 100", "authorization_granted": False}

    scope_report = None
    canceled: set[str] = set()
    current_weights = dict(weights)
    current_tasks = {task["id"]: task for task in plan["tasks"]}
    effective_plan = {**plan, "tasks": list(current_tasks.values())}
    for revision in scope_revisions or []:
        scope_report = validate_scope_revision(root, effective_plan, revision, as_of=as_of)
        if scope_report["status"] != "VALID":
            return {"status": "BLOCKED", "scope_revision": scope_report, "authorization_granted": False}
        current_weights = {identifier: Decimal(value) for identifier, value in scope_report["weights"].items()}
        canceled.update(scope_report["cancelled_task_ids"])
        current_tasks.update({task["id"]: task for task in scope_report.get("added_tasks", [])})
        current_tasks = {identifier: {**task, "effort_weight": float(current_weights[identifier])} for identifier, task in current_tasks.items() if identifier in current_weights}
        effective_plan = {**effective_plan, "scope_revision": revision["revision_id"], "tasks": list(current_tasks.values())}

    # Derive states against the same expanded scope used by traceability. A task
    # added by an approved scope revision must be able to receive its own events.
    states = derive_states(effective_plan, events, root=root, as_of=as_of)
    if states["status"] not in {"VALID", "NEEDS_REVIEW"} or (states["status"] == "NEEDS_REVIEW" and any(item["code"] != "TRANSITION_CONTEXT_STALE" for item in states["issues"])):
        return {"status": "BLOCKED", "traceability": trace, "transition_history": states, "authorization_granted": False}

    evidence_reports = {(item.get("id"), item.get("revision")): item for item in trace.get("evidence", []) if isinstance(item, dict)}
    evidence_records = {(item.get("id"), item.get("revision")): item for item in bundle.get("evidence", []) if isinstance(item, dict)}
    latest_evidence_revision: dict[str, int] = {}
    for evidence_id, revision in evidence_records:
        if isinstance(evidence_id, str) and isinstance(revision, int):
            latest_evidence_revision[evidence_id] = max(latest_evidence_revision.get(evidence_id, 0), revision)
    evidence_by_task: dict[str, list[dict[str, Any]]] = {}
    for key, report in evidence_reports.items():
        evidence_id, revision = key
        if revision != latest_evidence_revision.get(evidence_id):
            continue
        raw = evidence_records.get(key, {})
        task_ref = raw.get("task_ref") if isinstance(raw.get("task_ref"), dict) else {}
        evidence_by_task.setdefault(task_ref.get("id"), []).append({**raw, **report})

    accepted_criteria = set(trace.get("accepted_criterion_ids_from_reviews", []))
    catalog = {item.get("id"): item for item in (bundle.get("acceptance_catalog") or {}).get("criteria", []) if isinstance(item, dict)}
    implementation = Decimal(0)
    verified = Decimal(0)
    accepted = Decimal(0)
    task_rows = []
    blockers = [item for item in trace.get("issues", []) if item.get("severity") == "blocking"]
    for task in current_tasks.values():
        identifier = task["id"]
        weight = current_weights.get(identifier, Decimal(0))
        state = states["states"].get("task:" + identifier, "proposed")
        task_evidence = evidence_by_task.get(identifier, [])
        criteria = [catalog.get(criterion_id) for criterion_id in task.get("acceptance_refs", [])]
        required = {item["id"] for item in criteria if item and item.get("mandatory", True)}
        evidenced = {
            ref["id"]
            for evidence in task_evidence
            if evidence.get("status") == "VALID" and evidence.get("outcome") == "passed" and evidence.get("evidence_class") in {"structurally_verified", "execution_recorded"}
            for ref in evidence.get("criterion_refs", []) if isinstance(ref, dict)
        }
        task_verified = bool(required) and required.issubset(evidenced)
        task_accepted = task_verified and required.issubset(accepted_criteria) and state == "accepted"
        task_implemented = state in {"in_progress", "review", "accepted", "blocked", "rejected"}
        if identifier in canceled:
            task_accepted = False
            task_verified = False
        if task_implemented:
            implementation += weight
        if task_verified:
            verified += weight
        if task_accepted:
            accepted += weight
        task_rows.append({
            "task_id": identifier, "revision": task["revision"], "weight": str(weight), "state": state,
            "accepted": task_accepted,
            "required_for_closure": task.get("required_for_closure", True),
            "implementation_contribution": str(weight if task_implemented else Decimal(0)),
            "verified_contribution": str(weight if task_verified else Decimal(0)),
            "accepted_contribution": str(weight if task_accepted else Decimal(0)),
            "canceled_in_current_scope": identifier in canceled,
            "required_criteria": sorted(required), "evidenced_criteria": sorted(evidenced & required),
            "accepted_criteria": sorted(accepted_criteria & required),
            "reason": "whole task weight is reported once work enters in_progress; only current evidence and independent review contribute to verified/accepted metrics",
        })

    denominator = sum(current_weights.values(), Decimal(0))
    def pct(numerator: Decimal) -> str | None:
        return str((numerator * Decimal(100) / denominator).quantize(Decimal("0.01"))) if denominator else None

    global_progress = _global_progress(
        root,
        bundle.get("global_scope"),
        effective_plan,
        task_rows,
        as_of=as_of or bundle.get("evaluated_at"),
    )

    scoped_criteria = {criterion_id for task in current_tasks.values() for criterion_id in task.get("acceptance_refs", [])}
    applicable_criteria = {identifier for identifier in scoped_criteria if identifier in catalog and catalog[identifier].get("applicability") == "applicable"}
    return {
        "status": "CALCULATED" if trace.get("status") in {"READY", "NEEDS_REVIEW"} else "NEEDS_REVIEW",
        "sprint_id": plan["sprint"]["id"],
        "scope": {"revision": effective_plan["scope_revision"], "baseline_revision": plan["sprint"]["revision"], "denominator": str(denominator), "canceled_task_ids": sorted(canceled), "canceled_weight_retained": str(sum((current_weights[item] for item in canceled if item in current_weights), Decimal(0))), "scope_revision": scope_report},
        "progress": {
            "implementation": {"numerator": str(implementation), "denominator": str(denominator), "percent": pct(implementation)},
            "verified": {"numerator": str(verified), "denominator": str(denominator), "percent": pct(verified)},
            "accepted": {"numerator": str(accepted), "denominator": str(denominator), "percent": pct(accepted)},
            "acceptance_coverage": {"satisfied": len(applicable_criteria & accepted_criteria), "applicable": len(applicable_criteria), "criteria_ids": sorted(applicable_criteria), "criteria_satisfaction": "independent review records only"},
            "global_mvp_release": global_progress,
        },
        "readiness": "separate gate result; not a percentage",
        "blockers": {"count": len(blockers), "items": blockers, "next_action": "resolve blocking trace, evidence or state issues before G3 evaluation" if blockers else None},
        "tasks": task_rows,
        "traceability_status": trace.get("status"),
        "authorization_granted": False,
    }


def _global_progress(
    root: Path,
    scope: Any,
    plan: dict[str, Any],
    task_rows: list[dict[str, Any]],
    *,
    as_of: str | None,
) -> dict[str, Any]:
    """Calculate global MVP/release effort only from approved scope and task records.

    Approval evidence is checked as a declaration through the existing approval
    validator. It never authenticates a person or grants execution permission.
    A bundle that omits tasks from other sprints cannot claim global completion.
    """
    unknown = {"status": "UNKNOWN", "reason": "no approved global MVP/release work-unit denominator is supplied", "percent": None, "authorization_granted": False}
    if scope is None:
        return unknown
    if not isinstance(scope, dict):
        return {"status": "INVALID", "reason": "global scope must be an object or null", "percent": None, "authorization_granted": False}
    required = {"schema_version", "scope_id", "revision", "approval_reference", "units"}
    if set(scope) != required or scope.get("schema_version") != "1.0.0" or not isinstance(scope.get("scope_id"), str) or not scope["scope_id"].strip() or not isinstance(scope.get("revision"), int) or scope["revision"] < 1:
        return {"status": "INVALID", "reason": "global scope identity or schema is invalid", "percent": None, "authorization_granted": False}
    units = scope.get("units")
    if not isinstance(units, list) or not units:
        return {"status": "INVALID", "reason": "global scope must contain approved effort units", "percent": None, "authorization_granted": False}
    unit_ids: set[str] = set()
    mapped_tasks: set[tuple[str, str, int]] = set()
    total = Decimal(0)
    accepted_by_task = {row["task_id"]: row.get("accepted") is True for row in task_rows}
    revision_by_task = {task["id"]: task["revision"] for task in plan.get("tasks", [])}
    plan_sprint = plan.get("sprint", {})
    missing_refs: list[dict[str, Any]] = []
    accepted_units: list[str] = []
    done = Decimal(0)
    for unit in units:
        if not isinstance(unit, dict) or set(unit) != {"id", "effort_weight", "task_refs"}:
            return {"status": "INVALID", "reason": "global work unit has invalid fields", "percent": None, "authorization_granted": False}
        identifier, weight = unit.get("id"), _number(unit.get("effort_weight"))
        refs = unit.get("task_refs")
        if not isinstance(identifier, str) or not identifier.strip() or identifier in unit_ids or weight is None or weight <= 0 or not isinstance(refs, list) or not refs:
            return {"status": "INVALID", "reason": "global work units must have unique IDs, positive finite effort and task references", "percent": None, "authorization_granted": False}
        unit_ids.add(identifier)
        total += weight
        unit_accepted = True
        for ref in refs:
            if not isinstance(ref, dict) or set(ref) != {"sprint_id", "task_id", "revision"} or not isinstance(ref.get("sprint_id"), str) or not isinstance(ref.get("task_id"), str) or not isinstance(ref.get("revision"), int):
                return {"status": "INVALID", "reason": f"global work unit {identifier} has an invalid task reference", "percent": None, "authorization_granted": False}
            key = (ref["sprint_id"], ref["task_id"], ref["revision"])
            if key in mapped_tasks:
                return {"status": "INVALID", "reason": "a sprint task contributes more than once to global effort", "percent": None, "authorization_granted": False}
            mapped_tasks.add(key)
            if ref["sprint_id"] != plan_sprint.get("id") or ref["revision"] != revision_by_task.get(ref["task_id"]) or ref["task_id"] not in accepted_by_task:
                missing_refs.append({"sprint_id": ref["sprint_id"], "task_id": ref["task_id"], "revision": ref["revision"]})
                unit_accepted = False
            elif not accepted_by_task[ref["task_id"]]:
                unit_accepted = False
        if unit_accepted:
            accepted_units.append(identifier)
            done += weight
    if total <= 0:
        return {"status": "INVALID", "reason": "global approved effort denominator must be positive", "percent": None, "authorization_granted": False}
    approval = validate_approval(
        root,
        scope["approval_reference"],
        expected_action="global.progress.baseline.approve",
        project_id=plan["project"]["id"],
        required_role="product_owner",
        required_scope=(f"milestone:{scope['scope_id']}",),
        expected_destination=f"project:{plan['project']['id']}",
        as_of=as_of,
    )
    if approval.get("status") != "DECLARATION_VALID":
        return {"status": "BLOCKED", "reason": "global scope approval declaration is absent, invalid, expired or out of scope", "approval": approval, "authorization_granted": False}
    if missing_refs:
        return {"status": "UNKNOWN", "reason": "global scope references sprint tasks not represented in this evaluation bundle", "missing_task_refs": missing_refs, "numerator": None, "denominator": str(total), "percent": None, "approval_status": approval["status"], "authorization_granted": False}
    return {
        "status": "CALCULATED",
        "scope_id": scope["scope_id"],
        "revision": scope["revision"],
        "approval_status": approval["status"],
        "approval_authenticity": approval["authenticity"],
        "effective_permission": approval["effective_permission"],
        "authorization_granted": False,
        "numerator": str(done),
        "denominator": str(total),
        "percent": str((done * Decimal(100) / total).quantize(Decimal("0.01"))),
        "unit_ids": [unit["id"] for unit in units],
        "accepted_unit_ids_derived_from_task_records": accepted_units,
    }
