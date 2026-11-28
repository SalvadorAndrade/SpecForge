"""Exact, derived sprint progress; percentages are never persisted as truth."""

from __future__ import annotations

from decimal import Decimal, InvalidOperation
import hashlib
from pathlib import Path
from typing import Any

from specforge.approvals import validate_approval
from specforge.context.common import ContextError, canonical_json, safe_repo_path
from specforge.contracts import packaged_schema, validate as validate_contract
from specforge.record_store import RecordStore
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
    _include_global: bool = True,
) -> dict[str, Any]:
    """Derive implementation, verified and independently accepted effort.

    A task contributes all-or-nothing to each numerator. Canceled tasks remain
    in the approved denominator; global progress requires a separate approved
    work-unit baseline and does not average sprint percentages.
    """
    if not isinstance(bundle, dict) or not isinstance(bundle.get("sprint_plan"), dict):
        return {"status": "INVALID", "error": "an evaluation bundle with sprint_plan is required", "authorization_granted": False}
    evaluation_bundle = bundle
    if scope_revisions is not None:
        embedded = bundle.get("scope_revisions", [])
        if embedded and embedded != scope_revisions:
            return {"status": "INVALID", "error": "scope revisions supplied separately differ from the canonical evaluation bundle", "authorization_granted": False}
        evaluation_bundle = {**bundle, "scope_revisions": scope_revisions}
    plan = evaluation_bundle["sprint_plan"]
    plan_report = validate_sprint_plan(root, plan, approval_check=True, as_of=as_of)
    if plan_report["status"] != "VALID":
        return {"status": "BLOCKED", "plan": plan_report, "authorization_granted": False}
    trace = audit_traceability(root, evaluation_bundle, as_of=as_of)
    if trace.get("status") in {"INVALID", "BLOCKED"}:
        return {"status": trace["status"], "traceability": trace, "authorization_granted": False}
    effective_plan = trace.get("effective_plan")
    scope_resolution = trace.get("scope_resolution")
    if not isinstance(effective_plan, dict) or not isinstance(scope_resolution, dict) or scope_resolution.get("status") != "VALID":
        return {"status": "NEEDS_REVIEW", "traceability": trace, "progress": None, "authorization_granted": False}
    events = evaluation_bundle.get("transition_events", [])
    if not isinstance(events, list):
        return {"status": "INVALID", "error": "transition_events must be an array", "authorization_granted": False}

    current_tasks = {task["id"]: task for task in effective_plan["tasks"]}
    weights = {task_id: _number(task.get("effort_weight")) for task_id, task in current_tasks.items()}
    if any(value is None or value < 0 for value in weights.values()) or sum((value or Decimal(0) for value in weights.values()), Decimal(0)) != Decimal(100):
        return {"status": "INVALID", "error": "effective scope weights must be finite, non-negative and sum exactly to 100", "authorization_granted": False}

    states = trace.get("transition_history") or derive_states(effective_plan, events, root=root, as_of=as_of)
    if states.get("status") not in {"VALID", "NEEDS_REVIEW"}:
        return {"status": "BLOCKED", "traceability": trace, "transition_history": states, "progress": None, "authorization_granted": False}
    implementation_records = states.get("implementation_recorded", {})
    evidence_reports = {(item.get("id"), item.get("revision")): item for item in trace.get("evidence", []) if isinstance(item, dict)}
    evidence_records = {(item.get("id"), item.get("revision")): item for item in evaluation_bundle.get("evidence", []) if isinstance(item, dict)}
    latest_evidence_revision: dict[str, int] = {}
    for evidence_id, revision in evidence_records:
        if isinstance(evidence_id, str) and isinstance(revision, int):
            latest_evidence_revision[evidence_id] = max(latest_evidence_revision.get(evidence_id, 0), revision)
    evidence_by_task: dict[str, list[dict[str, Any]]] = {}
    for key, report in evidence_reports.items():
        if key[1] != latest_evidence_revision.get(key[0]) or report.get("superseded"):
            continue
        raw = evidence_records.get(key, {})
        task_ref = raw.get("task_ref") if isinstance(raw.get("task_ref"), dict) else {}
        evidence_by_task.setdefault(task_ref.get("id"), []).append({**raw, **report})

    accepted_matrix = {
        (item.get("task_ref", {}).get("id"), item.get("task_ref", {}).get("revision"), item.get("criterion", {}).get("id"), item.get("criterion", {}).get("revision"), item.get("evidence_ref", {}).get("id"), item.get("evidence_ref", {}).get("revision"))
        for item in trace.get("accepted_evidence_matrix", []) if isinstance(item, dict)
    }
    catalog = {item.get("id"): item for item in (evaluation_bundle.get("acceptance_catalog") or {}).get("criteria", []) if isinstance(item, dict)}
    implementation = Decimal(0)
    verified = Decimal(0)
    accepted = Decimal(0)
    task_rows = []
    blockers = [item for item in trace.get("issues", []) if item.get("severity") == "blocking"]
    canceled = set(scope_resolution.get("cancelled_task_ids", []))
    for identifier, task in current_tasks.items():
        weight = weights[identifier] or Decimal(0)
        state = states.get("states", {}).get("task:" + identifier, "proposed")
        task_evidence = [item for item in evidence_by_task.get(identifier, []) if item.get("status") == "VALID" and item.get("outcome") == "passed" and item.get("evidence_class") in {"structurally_verified", "execution_recorded"} and item.get("lifecycle_state") not in {"rejected", "stale", "invalidated", "withdrawn"}]
        required = {
            (criterion_id, catalog[criterion_id].get("revision", 1))
            for criterion_id in task.get("acceptance_refs", [])
            if criterion_id in catalog and catalog[criterion_id].get("mandatory", True) and catalog[criterion_id].get("applicability") == "applicable"
        }
        evidence_by_criterion: dict[tuple[str, int], list[dict[str, Any]]] = {key: [] for key in required}
        for evidence in task_evidence:
            for ref in evidence.get("criteria", []):
                key = (ref.get("id"), ref.get("revision")) if isinstance(ref, dict) else (None, None)
                if key in evidence_by_criterion:
                    evidence_by_criterion[key].append(evidence)
        evidenced = {key for key, rows in evidence_by_criterion.items() if rows}
        task_implemented = implementation_records.get(identifier) is True
        task_verified = bool(required) and task_implemented and required.issubset(evidenced)
        accepted_for_task = {
            criterion for criterion in required
            if any((identifier, task["revision"], criterion[0], criterion[1], evidence["id"], evidence["revision"]) in accepted_matrix for evidence in evidence_by_criterion.get(criterion, []))
        }
        task_accepted = task_verified and required.issubset(accepted_for_task) and state == "accepted" and identifier not in canceled
        if task_implemented:
            implementation += weight
        if task_verified:
            verified += weight
        if task_accepted:
            accepted += weight
        task_rows.append({
            "task_id": identifier, "revision": task["revision"], "weight": str(weight), "state": state,
            "implementation_recorded": task_implemented, "verified": task_verified, "accepted": task_accepted,
            "required_for_closure": task.get("required_for_closure", True),
            "implementation_contribution": str(weight if task_implemented else Decimal(0)),
            "verified_contribution": str(weight if task_verified else Decimal(0)),
            "accepted_contribution": str(weight if task_accepted else Decimal(0)),
            "canceled_in_current_scope": identifier in canceled,
            "required_criteria": [f"{cid}@r{rev}" for cid, rev in sorted(required)],
            "evidenced_criteria": [f"{cid}@r{rev}" for cid, rev in sorted(evidenced & required)],
            "accepted_criteria": [f"{cid}@r{rev}" for cid, rev in sorted(accepted_for_task & required)],
            "valid_evidence_refs": [{"id": item["id"], "revision": item["revision"]} for item in task_evidence],
            "reason": "implementation requires a valid submission transition; verification requires current task-scoped evidence; acceptance requires an exact independent review of evidence for every mandatory criterion",
        })

    denominator = sum((weights[task_id] or Decimal(0) for task_id in current_tasks), Decimal(0))
    def pct(numerator: Decimal) -> str | None:
        return str((numerator * Decimal(100) / denominator).quantize(Decimal("0.01"))) if denominator else None

    global_progress = _global_progress(
        root, evaluation_bundle.get("global_scope"), effective_plan, task_rows,
        as_of=as_of or evaluation_bundle.get("evaluated_at"),
        sprint_evaluations=evaluation_bundle.get("sprint_evaluations", []),
    ) if _include_global else {"status": "NOT_EVALUATED", "percent": None, "authorization_granted": False}
    scoped_criteria = {criterion_id for task in current_tasks.values() for criterion_id in task.get("acceptance_refs", [])}
    applicable_criteria = {identifier for identifier in scoped_criteria if identifier in catalog and catalog[identifier].get("applicability") == "applicable" and catalog[identifier].get("mandatory", True)}
    accepted_criterion_ids = {cid for row in task_rows if row["accepted"] for cid in (item.split("@r", 1)[0] for item in row["accepted_criteria"])}
    return {
        "status": "CALCULATED" if trace.get("status") == "READY" else "NEEDS_REVIEW",
        "sprint_id": plan["sprint"]["id"],
        "scope": {"revision": scope_resolution["revision"], "baseline_revision": plan["sprint"]["revision"], "denominator": str(denominator), "canceled_task_ids": sorted(canceled), "canceled_weight_retained": str(sum((weights[item] or Decimal(0) for item in canceled if item in weights), Decimal(0))), "scope_resolution": scope_resolution},
        "progress": {
            "implementation": {"numerator": str(implementation), "denominator": str(denominator), "percent": pct(implementation)},
            "verified": {"numerator": str(verified), "denominator": str(denominator), "percent": pct(verified)},
            "accepted": {"numerator": str(accepted), "denominator": str(denominator), "percent": pct(accepted)},
            "acceptance_coverage": {"satisfied": len(accepted_criterion_ids & applicable_criteria), "applicable": len(applicable_criteria), "criteria_ids": sorted(applicable_criteria), "criteria_satisfaction": "exact task/evidence/review tuples only"},
            "global_mvp_release": global_progress,
        },
        "readiness": "separate gate result; not a percentage",
        "blockers": {"count": len(blockers), "items": blockers, "next_action": "resolve blocking trace, evidence or state issues before G3 evaluation" if blockers else None},
        "tasks": task_rows, "traceability_status": trace.get("status"), "authorization_granted": False,
    }


def _global_progress(
    root: Path,
    scope: Any,
    plan: dict[str, Any],
    task_rows: list[dict[str, Any]],
    *,
    as_of: str | None,
    sprint_evaluations: Any = None,
) -> dict[str, Any]:
    """Calculate global MVP/release effort only from approved scope and task records.

    Approval evidence is checked as a declaration through the existing approval
    validator. It never authenticates a person or grants execution permission.
    A bundle that omits tasks from other sprints cannot claim global completion.
    """
    unknown = {"status": "UNKNOWN", "reason": "no approved global MVP/release work-unit denominator is supplied", "percent": None, "authorization_granted": False}
    reference = plan.get("global_scope_reference")
    if not reference:
        if scope is not None:
            return {"status": "BLOCKED", "reason": "caller-supplied global scope has no canonical reference in the approved sprint plan", "percent": None, "authorization_granted": False}
        return unknown
    if not isinstance(reference, str):
        return {"status": "INVALID", "reason": "global_scope_reference must be a confined canonical record path", "percent": None, "authorization_granted": False}
    try:
        baseline_path = safe_repo_path(root, reference, must_exist=True)
        relative = baseline_path.relative_to(root.resolve(strict=True)).as_posix()
        from specforge.contracts import read_json
        candidate = read_json(baseline_path)
        schema_errors = validate_contract(packaged_schema("global-scope.schema.json"), candidate)
        if schema_errors:
            return {"status": "BLOCKED", "reason": "canonical global scope does not satisfy its schema", "errors": schema_errors, "percent": None, "authorization_granted": False}
        scope_key = f"{candidate.get('scope_id')}-r{candidate.get('revision')}"
        canonical_path = f".specforge/records/global-scopes/{scope_key}.json"
        canonical = RecordStore(root).read("global_scopes", scope_key)
        raw_digest = hashlib.sha256(baseline_path.read_bytes()).hexdigest()
    except (ContextError, OSError, ValueError, TypeError) as exc:
        return {"status": "BLOCKED", "reason": "canonical global scope reference cannot be verified", "error": type(exc).__name__, "percent": None, "authorization_granted": False}
    if relative != canonical_path or canonical_json(candidate) != canonical_json(canonical):
        return {"status": "BLOCKED", "reason": "global scope reference does not resolve to its exact immutable canonical record", "percent": None, "authorization_granted": False}
    if canonical.get("project") != plan.get("project"):
        return {"status": "BLOCKED", "reason": "global scope project/repository differs from the sprint plan", "percent": None, "authorization_granted": False}
    if scope is not None and (not isinstance(scope, dict) or canonical_json(scope) != canonical_json(canonical)):
        return {"status": "BLOCKED", "reason": "evaluation bundle global_scope projection differs from the canonical approved baseline", "percent": None, "authorization_granted": False}
    scope = canonical
    if scope.get("schema_version") != "1.0.0" or not isinstance(scope.get("scope_id"), str) or not scope["scope_id"].strip() or not isinstance(scope.get("revision"), int) or scope["revision"] < 1:
        return {"status": "INVALID", "reason": "global scope identity or schema is invalid", "percent": None, "authorization_granted": False}
    units = scope.get("units")
    if not isinstance(units, list) or not units:
        return {"status": "INVALID", "reason": "global scope must contain approved effort units", "percent": None, "authorization_granted": False}
    unit_ids: set[str] = set()
    mapped_tasks: set[tuple[str, str]] = set()
    total = Decimal(0)
    plan_sprint = plan.get("sprint", {})
    missing_refs: list[dict[str, Any]] = []
    accepted_units: list[str] = []
    done = Decimal(0)
    task_results: dict[tuple[str, str, int], bool] = {
        (plan_sprint.get("id"), row.get("task_id"), row.get("revision")): row.get("accepted") is True
        for row in task_rows
    }
    observed_sprints = {plan_sprint.get("id")}
    if sprint_evaluations is None:
        sprint_evaluations = []
    if not isinstance(sprint_evaluations, list):
        return {"status": "INVALID", "reason": "sprint_evaluations must be an array", "percent": None, "authorization_granted": False}
    for evaluation in sprint_evaluations:
        if not isinstance(evaluation, dict) or not isinstance(evaluation.get("sprint_plan"), dict):
            return {"status": "INVALID", "reason": "each global sprint evaluation must contain a sprint_plan and its canonical evidence bundle", "percent": None, "authorization_granted": False}
        other_sprint_id = evaluation["sprint_plan"].get("sprint", {}).get("id")
        if not isinstance(other_sprint_id, str) or other_sprint_id in observed_sprints:
            return {"status": "INVALID", "reason": "global sprint evaluations must have unique sprint identities", "percent": None, "authorization_granted": False}
        observed_sprints.add(other_sprint_id)
        other = calculate_progress(root, evaluation, as_of=as_of, _include_global=False)
        if other.get("status") != "CALCULATED":
            return {"status": "UNKNOWN", "reason": "one or more sprint records required by the global baseline are not currently verifiable", "sprint_id": other_sprint_id, "detail_status": other.get("status"), "percent": None, "authorization_granted": False}
        for row in other.get("tasks", []):
            task_results[(other_sprint_id, row.get("task_id"), row.get("revision"))] = row.get("accepted") is True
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
            task_identity = (ref["sprint_id"], ref["task_id"])
            if task_identity in mapped_tasks:
                return {"status": "INVALID", "reason": "the same sprint task or a different revision of it contributes more than once to global effort", "percent": None, "authorization_granted": False}
            mapped_tasks.add(task_identity)
            key = (ref["sprint_id"], ref["task_id"], ref["revision"])
            if key not in task_results:
                missing_refs.append({"sprint_id": ref["sprint_id"], "task_id": ref["task_id"], "revision": ref["revision"]})
                unit_accepted = False
            elif not task_results[key]:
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
        required_scope=(f"milestone:{scope['scope_id']}", f"global_scope:{scope['scope_id']}@r{scope['revision']}:sha256:{raw_digest}"),
        expected_destination=f"project:{plan['project']['id']}",
        expected_subject_digest=raw_digest,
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
