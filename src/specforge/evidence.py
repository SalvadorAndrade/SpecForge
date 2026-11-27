"""Criterion-bound evidence, independent reviews and resource records.

Declarations are validated locally. They are not authentication or proof that a
human, host, test runner or provider actually performed the reported action.
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from specforge.approvals import validate_approval
from specforge.contracts import packaged_schema, validate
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
        return {"id": record.get("id") if isinstance(record, dict) else None, "status": "INVALID", "errors": errors, "satisfaction": "not_assessed"}
    try:
        inspector = inspector or GitInspector(root)
        snapshot = snapshot or inspector.inspect()
    except (GitInspectionError, OSError) as exc:
        return {"id": record["id"], "status": "BLOCKED", "errors": [exc.__class__.__name__], "satisfaction": "not_assessed"}

    if record["project"]["repository_identity"] != snapshot.repository_identity:
        return {"id": record["id"], "status": "BLOCKED", "errors": ["evidence repository identity differs from the inspected repository"], "satisfaction": "not_assessed"}
    if record["project"]["id"] != local_project_id(root):
        return {"id": record["id"], "status": "BLOCKED", "errors": ["evidence project identity differs from the inspected project"], "satisfaction": "not_assessed"}

    if not inspector.commit_exists(record["source_commit"]):
        return {"id": record["id"], "status": "BLOCKED", "errors": ["evidence source commit does not exist"], "satisfaction": "not_assessed"}
    relation = inspector.is_ancestor(record["source_commit"], snapshot.commit)
    if relation is False:
        return {"id": record["id"], "status": "STALE", "errors": ["evidence source commit is not an ancestor of the evaluated context"], "satisfaction": "not_assessed"}
    if relation is None:
        return {"id": record["id"], "status": "NEEDS_REVIEW", "errors": ["Git could not establish evidence commit ancestry"], "satisfaction": "not_assessed"}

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
    inspector: GitInspector | None = None,
    snapshot: GitSnapshot | None = None,
    as_of: str | None = None,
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
    if inspector.is_ancestor(record["source_commit"], snapshot.commit) is not True:
        return {"id": record["id"], "revision": record["revision"], "status": "STALE", "errors": ["review source commit is not a verified ancestor of the evaluated context"]}

    evidence_index = {(item.get("id"), item.get("revision")): item for item in evidence_records if isinstance(item, dict)}
    for evidence_ref in record["evidence_refs"]:
        evidence = evidence_index.get((evidence_ref["id"], evidence_ref["revision"]))
        if evidence is None:
            errors.append(f"review evidence reference is absent: {evidence_ref['id']}")
            continue
        if evidence.get("status") != "VALID" or evidence.get("outcome") != "passed" or evidence.get("evidence_class") == "reported":
            errors.append(f"review evidence is failed, stale, reported or unverified: {evidence_ref['id']}")
    evidence_criteria: set[tuple[str, int]] = set()
    for evidence_ref in record["evidence_refs"]:
        evidence = evidence_index.get((evidence_ref["id"], evidence_ref["revision"]))
        if not evidence or evidence.get("status") != "VALID":
            continue
        evidence_criteria.update((ref["id"], ref["revision"]) for ref in evidence.get("criterion_refs", []) if isinstance(ref, dict))
    for criterion in record["criteria"]:
        if (criterion["id"], criterion["revision"]) not in evidence_criteria:
            errors.append(f"review criterion has no linked current evidence: {criterion['id']}")
    observed_at = as_of or datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    try:
        if datetime.fromisoformat(record["reviewed_at"].replace("Z", "+00:00")) > datetime.fromisoformat(observed_at.replace("Z", "+00:00")):
            errors.append("review timestamp is later than the evaluation time")
    except ValueError:
        errors.append("review timestamp is invalid")
    if errors:
        return {"id": record["id"], "revision": record["revision"], "status": "NEEDS_REVIEW", "errors": errors, "authenticity": "not_verified"}
    return {"id": record["id"], "revision": record["revision"], "status": "VALID", "decision": record["decision"], "criteria": record["criteria"], "evidence_refs": record["evidence_refs"], "authenticity": "not_verified"}


def validate_resource_record(root: Path, record: Any) -> dict[str, Any]:
    errors = validate(packaged_schema("resource-execution-record.schema.json"), record)
    if errors:
        return {"id": record.get("id") if isinstance(record, dict) else None, "status": "INVALID", "errors": errors, "execution_authorized": False}
    issues: list[str] = []
    if record["retries"] > 2 or record["retries"] > record["max_retries"]:
        issues.append("recoverable retries exceed the authorized maximum of two")
    if record["iterations"] > record["max_iterations"] or record["retries"] > record["iterations"]:
        issues.append("iteration or retry count exceeds the recorded bound")
    report = validate_references(root, [{**record["plan_reference"], "purpose": "existing AI/CI resource plan"}])
    if report["status"] != "READY":
        issues.append("resource plan reference is missing, modified or not verifiable")
    if record["host_capability_status"] != "verified":
        issues.append("host capability is not independently verified")
    if record["mode"] == "unknown" or record["consumption_status"] == "unknown":
        issues.append("resource mode or consumption remains unknown")
    if record["budget_usd"] is None:
        issues.append("budget is unknown")
    elif record["budget_usd"] > 0:
        approval_ref = record.get("budget_approval_reference")
        if not approval_ref:
            issues.append("positive budget has no approval evidence")
        else:
            approval = validate_approval(root, approval_ref, expected_action="ai.cost.approve", project_id=record["project_id"], required_scope=(f"sprint:{record['sprint_id']}", f"task:{record['task_id']}"), expected_budget_usd=record["budget_usd"], as_of=record["recorded_at"])
            if approval["status"] != "DECLARATION_VALID":
                issues.append("declared resource budget approval is invalid or insufficient")
    return {"id": record["id"], "status": "NEEDS_REVIEW" if issues else "VALID", "errors": issues, "execution_authorized": False, "host_capability_status": record["host_capability_status"], "consumption_status": record["consumption_status"]}
