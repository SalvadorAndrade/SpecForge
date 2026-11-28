"""Resolve project acceptance criteria by identity and digest-bound evidence."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from specforge.contracts import packaged_schema, validate
from specforge.git.inspector import GitInspector, GitSnapshot
from specforge.references import validate_references


def _status_for_reference(status: str) -> str:
    return {
        "READY": "PASS",
        "NEEDS_REVIEW": "NEEDS_REVIEW",
        # A stale reference cannot satisfy a criterion, but it is recoverable
        # and should leave progress measurable at zero until fresh evidence is
        # supplied. Reserve FAIL for a currently resolvable, explicitly failed
        # criterion rather than loss of freshness.
        "STALE": "NEEDS_REVIEW",
        "BLOCKED": "FAIL",
    }.get(status, "NEEDS_REVIEW")


def validate_acceptance_catalog(
    root: Path,
    catalog: Any,
    required_ids: list[str],
    *,
    project_id: str,
    repository_identity: str,
    inspector: GitInspector,
    snapshot: GitSnapshot,
) -> dict[str, Any]:
    """Resolve exact IDs; do not search arbitrary project text for matching strings."""
    errors = validate(packaged_schema("acceptance-catalog.schema.json"), catalog)
    if errors:
        return {"status": "BLOCKED", "errors": errors, "criteria": [], "criteria_satisfaction": "not_assessed"}

    declared_project = catalog["project"]
    if declared_project["id"] != project_id or declared_project["repository_identity"] != repository_identity:
        return {
            "status": "BLOCKED",
            "errors": ["acceptance catalog project identity does not match the evaluated project and repository"],
            "criteria": [],
            "criteria_satisfaction": "not_assessed",
        }

    by_id: dict[str, dict[str, Any]] = {}
    duplicate_ids: set[str] = set()
    for criterion in catalog["criteria"]:
        criterion_id = criterion["id"]
        if criterion_id in by_id:
            duplicate_ids.add(criterion_id)
        by_id[criterion_id] = criterion
    if duplicate_ids:
        return {
            "status": "BLOCKED",
            "errors": ["duplicate acceptance criterion IDs: " + ", ".join(sorted(duplicate_ids))],
            "criteria": [],
            "criteria_satisfaction": "not_assessed",
        }

    results: list[dict[str, Any]] = []
    for criterion_id in required_ids:
        criterion = by_id.get(criterion_id)
        if criterion is None:
            results.append({"id": criterion_id, "status": "FAIL", "reason": "exact criterion ID is absent from the project catalog"})
            continue
        refs = [
            {**ref, "purpose": f"acceptance evidence for {criterion_id}"}
            for ref in criterion["evidence"]
        ]
        report = validate_references(root, refs, inspector=inspector, snapshot=snapshot)
        state = _status_for_reference(report["status"])
        if state == "PASS" and criterion["applicability"] == "not_applicable":
            # Applicability is declared by the evaluated project, not decided
            # by this small reference resolver. Keep the criterion visible and
            # require independent review instead of treating self-declared N/A
            # as satisfied.
            state = "NEEDS_REVIEW"
        results.append({
            "id": criterion_id,
            "applicability": criterion["applicability"],
            "statement": criterion["statement"],
            "rationale": criterion.get("rationale"),
            "status": state,
            "reason": "criterion identity and evidence references resolve; applicability and criterion satisfaction are not independently assessed by this evaluator",
            "evidence": report["references"],
        })

    states = {item["status"] for item in results}
    if "FAIL" in states:
        status = "BLOCKED"
    elif "NEEDS_REVIEW" in states:
        status = "NEEDS_REVIEW"
    else:
        status = "READY"
    return {
        "status": status,
        "catalog_schema": "acceptance-catalog.schema.json@1.0.0",
        "catalog_project": declared_project,
        "criteria": results,
        "criteria_satisfaction": "not_assessed",
    }
