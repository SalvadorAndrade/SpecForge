"""Criterion-bound evidence, independent reviews and resource records.

Declarations are validated locally. They are not authentication or proof that a
human, host, test runner or provider actually performed the reported action.
"""

from __future__ import annotations

from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
import hashlib
import json
from pathlib import Path
from typing import Any

from specforge.approvals import validate_approval
from specforge.contracts import packaged_schema, validate
from specforge.context.common import ContextError, safe_repo_path
from specforge.context.store import local_project_id
from specforge.git.inspector import GitInspectionError, GitInspector, GitSnapshot
from specforge.references import validate_references


def _status(states: set[str]) -> str:
    if "BLOCKED" in states:
        return "BLOCKED"
    if "STALE" in states:
        return "STALE"
    if "NEEDS_REVIEW" in states:
        return "NEEDS_REVIEW"
    return "VALID"


def _catalog_index(catalog: Any) -> tuple[dict[str, dict[str, Any]], list[str]]:
    if not isinstance(catalog, dict) or not isinstance(catalog.get("criteria"), list):
        return {}, ["acceptance catalog is unavailable or malformed"]
    index: dict[str, dict[str, Any]] = {}
    errors: list[str] = []
    for item in catalog["criteria"]:
        if not isinstance(item, dict) or not isinstance(item.get("id"), str):
            errors.append("acceptance catalog contains a malformed criterion")
            continue
        if item["id"] in index:
            errors.append(f"ambiguous acceptance criterion ID: {item['id']}")
        else:
            index[item["id"]] = item
    return index, errors


def validate_evidence_record(
    root: Path,
    record: Any,
    *,
    acceptance_catalog: Any = None,
    inspector: GitInspector | None = None,
    snapshot: GitSnapshot | None = None,
    as_of: str | None = None,
) -> dict[str, Any]:
    """Validate exact project, criterion revision and Git-bound artifact bytes."""
    errors = validate(packaged_schema("evidence-record.schema.json"), record)
    if errors:
        return {"id": record.get("id") if isinstance(record, dict) else None, "revision": record.get("revision") if isinstance(record, dict) else None, "status": "INVALID", "errors": errors, "satisfaction": "not_assessed"}
    try:
        inspector = inspector or GitInspector(root)
        snapshot = snapshot or inspector.inspect()
    except (GitInspectionError, OSError) as exc:
        return {"id": record["id"], "revision": record["revision"], "status": "BLOCKED", "errors": [exc.__class__.__name__], "satisfaction": "not_assessed"}

    if record["project"]["repository_identity"] != snapshot.repository_identity:
        return {"id": record["id"], "revision": record["revision"], "status": "BLOCKED", "errors": ["evidence repository identity differs from the inspected repository"], "satisfaction": "not_assessed"}
    if record["project"]["id"] != local_project_id(root):
        return {"id": record["id"], "revision": record["revision"], "status": "BLOCKED", "errors": ["evidence project identity differs from the inspected project"], "satisfaction": "not_assessed"}

    if not inspector.commit_exists(record["source_commit"]):
        return {"id": record["id"], "revision": record["revision"], "status": "BLOCKED", "errors": ["evidence source commit does not exist"], "satisfaction": "not_assessed"}
    relation = inspector.is_ancestor(record["source_commit"], snapshot.commit)
    if relation is False:
        return {"id": record["id"], "revision": record["revision"], "status": "STALE", "errors": ["evidence source commit is not an ancestor of the evaluated context"], "satisfaction": "not_assessed"}
    if relation is None:
        return {"id": record["id"], "revision": record["revision"], "status": "NEEDS_REVIEW", "errors": ["Git could not establish evidence commit ancestry"], "satisfaction": "not_assessed"}

    catalog, catalog_errors = _catalog_index(acceptance_catalog)
    states: set[str] = {"BLOCKED"} if catalog_errors and acceptance_catalog is not None else set()
    errors.extend(catalog_errors if acceptance_catalog is not None else [])
    if acceptance_catalog is None:
        states.add("NEEDS_REVIEW")
        errors.append("criterion revisions cannot be checked without the canonical acceptance catalog")
    else:
        for criterion_ref in record["criteria"]:
            current = catalog.get(criterion_ref["id"])
            if current is None:
                states.add("BLOCKED")
                errors.append(f"evidence references absent criterion {criterion_ref['id']}")
                continue
            revision = current.get("revision", 1)
            if criterion_ref["revision"] != revision:
                states.add("STALE")
                errors.append(f"evidence criterion revision changed: {criterion_ref['id']}")
            if current.get("applicability") == "not_applicable":
                states.add("NEEDS_REVIEW")
                errors.append(f"criterion applicability is not independently resolved: {criterion_ref['id']}")

    refs = []
    for artifact in record["artifacts"]:
        if artifact["source_commit"] != record["source_commit"]:
            states.add("BLOCKED")
            errors.append(f"artifact source commit differs from evidence source: {artifact['path']}")
        refs.append({**artifact, "purpose": artifact["purpose"]})
    reference_report = validate_references(root, refs, inspector=inspector, snapshot=snapshot)
    if reference_report["status"] != "READY":
        states.add(reference_report["status"] if reference_report["status"] in {"BLOCKED", "STALE"} else "NEEDS_REVIEW")
        errors.extend(f"{item.get('path')}: {item.get('reason', item.get('status'))}" for item in reference_report["references"] if item["status"] != "READY")

    observed_at = as_of or datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    try:
        evaluated = datetime.fromisoformat(observed_at.replace("Z", "+00:00"))
        recorded = datetime.fromisoformat(record["recorded_at"].replace("Z", "+00:00"))
        if recorded > evaluated:
            states.add("NEEDS_REVIEW")
            errors.append("evidence timestamp is later than the evaluation time")
    except (ValueError, AttributeError):
        states.add("INVALID")
        errors.append("evidence or evaluation timestamp is invalid")

    if record["outcome"] == "failed":
        states.add("BLOCKED")
        errors.append("failed evidence cannot satisfy an acceptance criterion")
    elif record["outcome"] == "unknown":
        states.add("NEEDS_REVIEW")
        errors.append("unknown outcome cannot satisfy an acceptance criterion")
    if record["evidence_class"] == "reported":
        states.add("NEEDS_REVIEW")
        errors.append("reported evidence is not an independently verified execution result")

    status = "INVALID" if "INVALID" in states else _status(states)
    return {
        "id": record["id"],
        "revision": record["revision"],
        "status": status,
        "satisfaction": "not_assessed",
        "evidence_class": record["evidence_class"],
        "outcome": record["outcome"],
        "artifacts": reference_report["references"],
        "criterion_refs": record["criteria"],
        "source_commit": record["source_commit"],
        "context_commit": snapshot.commit,
        "errors": errors,
        "authenticity": "not_verified",
    }


def validate_review_record(
    root: Path,
    record: Any,
    evidence_records: list[dict[str, Any]],
    *,
    project: dict[str, str],
    sprint_plan: dict[str, Any] | None = None,
    acceptance_catalog: Any = None,
    inspector: GitInspector | None = None,
    snapshot: GitSnapshot | None = None,
    as_of: str | None = None,
    historical_context_commit: str | None = None,
) -> dict[str, Any]:
    errors = validate(packaged_schema("review-record.schema.json"), record)
    if errors:
        return {"id": record.get("id") if isinstance(record, dict) else None, "revision": record.get("revision") if isinstance(record, dict) else None, "status": "INVALID", "errors": errors}
    if record["project"] != project:
        return {"id": record["id"], "revision": record["revision"], "status": "BLOCKED", "errors": ["review project/repository identity mismatch"]}
    if record["reviewer"]["identity"].casefold() == record["implementer"]["identity"].casefold():
        return {"id": record["id"], "revision": record["revision"], "status": "BLOCKED", "errors": ["reviewer and implementer identities must differ"]}
    if record["reviewer"]["role"] not in {"architect", "reviewer"}:
        return {"id": record["id"], "revision": record["revision"], "status": "NEEDS_REVIEW", "errors": ["declared role is not independently designated for criterion review"]}
    try:
        inspector = inspector or GitInspector(root)
        snapshot = snapshot or inspector.inspect()
    except (GitInspectionError, OSError) as exc:
        return {"id": record["id"], "revision": record["revision"], "status": "BLOCKED", "errors": [exc.__class__.__name__]}
    if record["project"]["repository_identity"] != snapshot.repository_identity or record["project"]["id"] != local_project_id(root):
        return {"id": record["id"], "revision": record["revision"], "status": "BLOCKED", "errors": ["review belongs to another project or repository"]}
    if not inspector.commit_exists(record["source_commit"]):
        return {"id": record["id"], "revision": record["revision"], "status": "BLOCKED", "errors": ["review source commit does not exist"]}
    context_commit = historical_context_commit or snapshot.commit
    if not inspector.commit_exists(context_commit):
        return {"id": record["id"], "revision": record["revision"], "status": "BLOCKED", "errors": ["historical review context commit does not exist"]}
    if inspector.is_ancestor(record["source_commit"], context_commit) is not True:
        return {"id": record["id"], "revision": record["revision"], "status": "STALE", "errors": ["review source commit is not a verified ancestor of the evaluated context"]}

    task_ref = record.get("task_ref")
    task = None
    if sprint_plan is None or not isinstance(task_ref, dict):
        errors.append("review must bind an exact task revision in the evaluated sprint plan")
    else:
        task = next((item for item in sprint_plan.get("tasks", []) if isinstance(item, dict) and item.get("id") == task_ref.get("id")), None)
        if task is None or task.get("revision") != task_ref.get("revision"):
            errors.append("review task reference is absent or stale in the evaluated sprint plan")
            task = None
        elif record["implementer"]["identity"].casefold() != str(task.get("assigned_actor", "")).casefold() or record["implementer"]["role"] != task.get("assigned_role"):
            errors.append("review implementer identity/role differs from the task's declared assignee")
        elif record["reviewer"]["identity"].casefold() not in {str(item).casefold() for item in task.get("reviewer_actors", [])}:
            errors.append("reviewer is not explicitly designated for this task scope")

    evidence_index = {(item.get("id"), item.get("revision")): item for item in evidence_records if isinstance(item, dict)}
    catalog_index: dict[str, dict[str, Any]] = {}
    if isinstance(acceptance_catalog, dict):
        catalog_index = {item.get("id"): item for item in acceptance_catalog.get("criteria", []) if isinstance(item, dict)}
    review_criteria = {(item.get("id"), item.get("revision")): item for item in record.get("criteria", []) if isinstance(item, dict)}
    task_criteria = set(task.get("acceptance_refs", [])) if task else set()
    evidence_criteria: set[tuple[str, int]] = set()
    evidence_actor_ids: set[tuple[str, str]] = set()
    for evidence_ref in record["evidence_refs"]:
        evidence = evidence_index.get((evidence_ref["id"], evidence_ref["revision"]))
        if evidence is None:
            errors.append(f"review evidence reference is absent: {evidence_ref['id']}")
            continue
        historically_valid = bool(historical_context_commit) and evidence.get("status") == "STALE" and _historical_evidence_bytes_match(root, evidence, context_commit, inspector)
        if (evidence.get("status") != "VALID" and not historically_valid) or evidence.get("outcome") != "passed" or evidence.get("evidence_class") == "reported" or evidence.get("superseded") or evidence.get("lifecycle_state") in {"rejected", "stale", "invalidated", "withdrawn"}:
            errors.append(f"review evidence is failed, stale, reported or unverified: {evidence_ref['id']}")
            continue
        if task and evidence.get("task_ref") != task_ref:
            errors.append(f"review evidence belongs to a different task/revision: {evidence_ref['id']}")
        try:
            evidence_time = datetime.fromisoformat(str(evidence.get("recorded_at", "")).replace("Z", "+00:00"))
            review_time = datetime.fromisoformat(record["reviewed_at"].replace("Z", "+00:00"))
            if review_time < evidence_time:
                errors.append(f"review predates its exact evidence revision: {evidence_ref['id']}")
        except (ValueError, TypeError):
            errors.append(f"evidence or review timestamp is invalid: {evidence_ref['id']}")
        evidence_commit = evidence.get("source_commit")
        if isinstance(evidence_commit, str) and inspector.is_ancestor(evidence_commit, record["source_commit"]) is not True:
            errors.append(f"review source commit does not descend from its exact evidence revision: {evidence_ref['id']}")
        if historically_valid and not _historical_evidence_bytes_match(root, evidence, record["source_commit"], inspector):
            errors.append(f"historical evidence bytes or ancestry do not match the exact reviewed revision: {evidence_ref['id']}")
        actor = evidence.get("actor") if isinstance(evidence.get("actor"), dict) else {}
        evidence_actor_ids.add((str(actor.get("identity", "")).casefold(), str(actor.get("role", ""))))
        for ref in evidence.get("criteria", []):
            if isinstance(ref, dict) and isinstance(ref.get("revision"), int):
                evidence_criteria.add((ref.get("id"), ref["revision"]))
    if task and evidence_actor_ids and evidence_actor_ids != {(str(task.get("assigned_actor", "")).casefold(), str(task.get("assigned_role", "")))}:
        errors.append("evidence actor differs from the declared task implementer")
    for criterion_key, criterion in review_criteria.items():
        criterion_id, criterion_revision = criterion_key
        catalog_item = catalog_index.get(criterion_id)
        if criterion_id not in task_criteria:
            errors.append(f"review criterion is outside the exact task scope: {criterion_id}")
        if catalog_item is None or catalog_item.get("revision", 1) != criterion_revision:
            errors.append(f"review criterion revision is absent or stale: {criterion_id}")
        if criterion.get("decision") == "accepted" and criterion_key not in evidence_criteria:
            errors.append(f"accepted review criterion is not covered by its exact evidence: {criterion_id}")
    if any(ref.get("id") not in task_criteria for ref in record.get("criteria", []) if isinstance(ref, dict)):
        errors.append("review contains criteria outside the task acceptance references")
    # Every accepted criterion must be supported by an exact evidence revision
    # submitted for this same task; evidence for a shared criterion on another
    # task cannot be transferred implicitly.
    if task and record["decision"] == "accepted" and not review_criteria:
        errors.append("accepted review has no criterion-specific decisions")
    decisions = {item.get("decision") for item in review_criteria.values()}
    if record["decision"] == "accepted" and decisions != {"accepted"}:
        errors.append("overall accepted review must accept every criterion decision in its exact evidence scope")
    if record["decision"] == "rejected" and ("rejected" not in decisions or "accepted" in decisions):
        errors.append("overall rejected review must contain a rejected criterion and cannot simultaneously accept criteria")
    observed_at = as_of or datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    try:
        if datetime.fromisoformat(record["reviewed_at"].replace("Z", "+00:00")) > datetime.fromisoformat(observed_at.replace("Z", "+00:00")):
            errors.append("review timestamp is later than the evaluation time")
    except ValueError:
        errors.append("review timestamp is invalid")
    if errors:
        return {"id": record["id"], "revision": record["revision"], "status": "NEEDS_REVIEW", "errors": errors, "authenticity": "not_verified"}
    return {"id": record["id"], "revision": record["revision"], "status": "VALID", "decision": record["decision"], "criteria": record["criteria"], "evidence_refs": record["evidence_refs"], "authenticity": "not_verified"}


def _historical_evidence_bytes_match(root: Path, evidence: dict[str, Any], context_commit: str, inspector: GitInspector) -> bool:
    """Check exact evidence artifact bytes and ancestry at a historical context."""
    if not isinstance(evidence, dict) or not inspector.commit_exists(context_commit):
        return False
    source_commit = evidence.get("source_commit")
    if not isinstance(source_commit, str) or not inspector.commit_exists(source_commit) or inspector.is_ancestor(source_commit, context_commit) is not True:
        return False
    artifacts = evidence.get("artifacts")
    if not isinstance(artifacts, list) or not artifacts:
        return False
    for artifact in artifacts:
        if not isinstance(artifact, dict):
            return False
        artifact_commit = artifact.get("source_commit")
        if not isinstance(artifact_commit, str) or not inspector.commit_exists(artifact_commit) or inspector.is_ancestor(artifact_commit, source_commit) is not True:
            return False
        try:
            content = inspector.read_blob_at_commit(artifact_commit, artifact["path"])
        except (GitInspectionError, OSError, KeyError):
            return False
        # The audit report overlays the current working-tree digest into
        # ``sha256``; historical replay must bind to the immutable digest that
        # was declared for the artifact's recorded source revision.
        digest = artifact.get("source_sha256") or artifact.get("sha256")
        if hashlib.sha256(content).hexdigest() != digest:
            return False
    return True


def validate_resource_record(
    root: Path, record: Any, *, project_id: str | None = None,
    sprint_plan: dict[str, Any] | None = None, task: dict[str, Any] | None = None,
    as_of: str | None = None,
) -> dict[str, Any]:
    errors = validate(packaged_schema("resource-execution-record.schema.json"), record)
    if errors:
        return {"id": record.get("id") if isinstance(record, dict) else None, "status": "INVALID", "errors": errors, "execution_authorized": False}
    issues: list[str] = []
    blockers: list[str] = []
    if record["retries"] > 2 or record["max_retries"] > 2:
        blockers.append("recoverable retry bound exceeds the project maximum of two")
    if record["retries"] > record["max_retries"] or record["iterations"] > record["max_iterations"]:
        blockers.append("recorded iterations or retries exceed the record's own bound")
    refs = validate_references(root, [{**record["plan_reference"], "purpose": "canonical Sprint 004 AI/CI resource plan"}])
    if refs.get("status") != "READY":
        issues.append("resource plan reference is missing, modified or not verifiable")
    plan: dict[str, Any] | None = None
    try:
        target = safe_repo_path(root, record["plan_reference"]["path"], must_exist=True)
        loaded = json.loads(target.read_text(encoding="utf-8"))
        if not isinstance(loaded, dict):
            raise ValueError("plan root is not an object")
        plan = loaded
    except (ContextError, OSError, ValueError, TypeError):
        issues.append("canonical resource plan cannot be parsed for semantic validation")
    kind = None
    if plan is not None:
        if "model" in plan and "task" in plan:
            kind = "ai"
            from specforge.governance import plan_ai
            report = plan_ai(plan, root=root)
            if report.get("status") not in {"PLANNED", "NEEDS_REVIEW"}:
                blockers.append("linked AI resource plan fails the existing canonical AI Governance validator")
            if plan.get("task", {}).get("id") != record["task_id"]:
                blockers.append("linked AI plan targets a different task")
            consumption = plan.get("consumption", {})
            if consumption.get("project_id") not in {None, record["project_id"]}:
                blockers.append("linked AI plan project differs from the resource record")
            if consumption.get("mode") != record["mode"]:
                blockers.append("recorded resource mode differs from the linked AI plan")
            limits = plan.get("limits", {})
            if record["max_iterations"] > limits.get("maximum_iterations", -1) or record["max_retries"] > limits.get("maximum_retries", -1):
                blockers.append("execution record raises iteration or retry limits beyond the canonical AI plan")
            if record.get("requested_model") != plan.get("model", {}).get("requested_identifier") or record.get("requested_effort") != plan.get("model", {}).get("requested_effort"):
                blockers.append("recorded requested model or effort differs from the canonical AI plan")
            authorized = consumption.get("additional_budget_usd", "0")
            try:
                authorized_amount = Decimal(str(authorized)) if authorized is not None else None
                recorded_amount = Decimal(str(record["budget_usd"])) if record["budget_usd"] is not None else None
                if recorded_amount is None or authorized_amount is None:
                    issues.append("record or plan budget is unknown")
                elif recorded_amount > authorized_amount:
                    blockers.append("recorded budget exceeds the canonical AI plan budget")
            except InvalidOperation:
                blockers.append("record or plan budget is malformed")
            approval_ref = consumption.get("approval_reference")
            if record["budget_usd"] is not None and record["budget_usd"] > 0:
                if not approval_ref or record.get("budget_approval_reference") != approval_ref:
                    blockers.append("positive resource budget lacks the same scoped approval as the canonical plan")
                else:
                    approval = validate_approval(root, approval_ref, expected_action="ai-consumption", project_id=record["project_id"], required_role="product_owner", required_scope=(f"plan:{plan.get('plan_id')}",), expected_destination=consumption.get("destination", plan.get("task", {}).get("destination")), expected_budget_usd=float(record["budget_usd"]), as_of=as_of or record["recorded_at"])
                    if approval.get("status") != "DECLARATION_VALID":
                        blockers.append("declared plan budget approval is expired, revoked, insufficient or out of scope")
            if consumption.get("budget_evidence_state") == "unknown" or record["budget_usd"] is None:
                issues.append("budget evidence or amount remains unknown")
        elif "baseline" in plan and "proposed" in plan and "budget" in plan:
            kind = "cicd"
            from specforge.governance import _validate_cicd, estimate_cicd
            if _validate_cicd(plan):
                blockers.append("linked CI/CD plan fails the existing CI/CD Governance contract")
            if plan.get("context", {}).get("project_id") not in {None, record["project_id"]}:
                blockers.append("linked CI/CD plan project differs from the resource record")
            cost_report = estimate_cicd(plan, root=root)
            if cost_report.get("status") in {"INVALID", "BLOCKED"}:
                blockers.append("linked CI/CD plan is blocked by the existing governance estimate")
            budget = plan.get("budget", {})
            try:
                authorized_amount = Decimal(str(budget.get("additional_usd"))) if budget.get("additional_usd") is not None else None
                recorded_amount = Decimal(str(record["budget_usd"])) if record["budget_usd"] is not None else None
                if authorized_amount is None or recorded_amount is None:
                    issues.append("CI/CD or execution-record budget is unknown")
                elif recorded_amount > authorized_amount:
                    blockers.append("recorded CI/CD spend exceeds the canonical plan budget")
            except InvalidOperation:
                blockers.append("CI/CD or execution-record budget is malformed")
            if budget.get("evidence_state") == "unknown":
                issues.append("CI/CD budget evidence remains unknown")
        else:
            issues.append("resource plan does not match a canonical AI Governance or CI/CD plan contract")
    if sprint_plan is not None:
        expected_project = sprint_plan.get("project", {}).get("id")
        if record["sprint_id"] != sprint_plan.get("sprint", {}).get("id") or record["project_id"] != expected_project:
            blockers.append("resource record project or sprint identity differs from the evaluated sprint")
    if task is not None:
        if record["task_id"] != task.get("id") or record["plan_reference"]["path"] not in task.get("resource_plan_refs", []):
            blockers.append("resource record is not linked from the exact task revision")
        if task.get("resource_plan_refs") and kind is None:
            issues.append("required resource plan semantics are not verified")
    if project_id is not None and record["project_id"] != project_id:
        blockers.append("resource record belongs to a different project")
    if record["host_capability_status"] != "verified":
        issues.append("host capability is not independently verified")
    if record["mode"] == "unknown" or record["consumption_status"] == "unknown":
        issues.append("resource mode or consumption remains unknown")
    if record["budget_usd"] is None:
        issues.append("budget is unknown")
    elif record["budget_usd"] > 0 and plan is None:
        if not record.get("budget_approval_reference"):
            blockers.append("positive resource budget lacks approval evidence")
        else:
            issues.append("positive resource budget approval cannot be scope-checked without its canonical plan")
    recorded_limits = plan.get("limits", {}) if isinstance(plan, dict) else {}
    effective_iterations = min(record["max_iterations"], recorded_limits.get("maximum_iterations", record["max_iterations"]))
    effective_retries = min(record["max_retries"], recorded_limits.get("maximum_retries", record["max_retries"]), 2)
    limit_exceeded = record["iterations"] > effective_iterations or record["retries"] > effective_retries
    limit_reached = record["iterations"] >= effective_iterations or (effective_retries > 0 and record["retries"] >= effective_retries)
    limit_state = "EXCEEDED" if limit_exceeded else "REACHED" if limit_reached else "WITHIN_LIMIT"
    if limit_state == "REACHED":
        issues.append("a recorded iteration or retry ceiling has been reached; stop and review before new work")
    status = "BLOCKED" if blockers else "NEEDS_REVIEW" if issues else "VALID"
    return {"id": record["id"], "status": status, "errors": [*blockers, *issues], "plan_kind": kind, "plan_id": plan.get("plan_id") if plan else None, "task_id": record["task_id"], "iterations": record["iterations"], "retries": record["retries"], "limit_state": limit_state, "execution_authorized": False, "host_capability_status": record["host_capability_status"], "consumption_status": record["consumption_status"], "authenticity": "not_verified", "effective_permissions": "not_checked"}
