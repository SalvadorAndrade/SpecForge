"""Deterministic requirement/specification validation and trace auditing."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from specforge.acceptance import validate_acceptance_catalog
from specforge.contracts import packaged_schema, validate
from specforge.context.store import local_project_id
from specforge.evidence import validate_evidence_record, validate_resource_record, validate_review_record
from specforge.git.inspector import GitInspectionError, GitInspector
from specforge.sprint_engine import derive_states, validate_scope_revision, validate_sprint_plan


def _issue(code: str, message: str, severity: str = "blocking", **context: Any) -> dict[str, Any]:
    return {"code": code, "message": message, "severity": severity, **context}


def _unique_index(items: list[dict[str, Any]], kind: str, issues: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}
    for item in items:
        if not isinstance(item, dict):
            issues.append(_issue("MALFORMED_ENTITY", f"{kind} entry must be an object"))
            continue
        identifier = item.get("id")
        if identifier in result:
            issues.append(_issue("DUPLICATE_ID", f"duplicate {kind} ID: {identifier}", entity_id=identifier))
        else:
            result[identifier] = item
    return result


def _same_ref(ref: Any, index: dict[str, dict[str, Any]]) -> tuple[dict[str, Any] | None, str | None]:
    if not isinstance(ref, dict) or not isinstance(ref.get("id"), str):
        return None, "reference is malformed"
    target = index.get(ref["id"])
    if target is None:
        return None, f"referenced ID does not exist: {ref['id']}"
    if target.get("revision") != ref.get("revision"):
        return None, f"referenced revision is incompatible: {ref['id']}"
    return target, None


def validate_spec_records(
    root: Path,
    records: Any,
    *,
    acceptance_catalog: Any = None,
    as_of: str | None = None,
) -> dict[str, Any]:
    """Validate a versioned requirement/specification set against exact IDs."""
    errors = validate(packaged_schema("requirements-specifications.schema.json"), records)
    if errors:
        return {"status": "INVALID", "errors": errors, "issues": [], "implementation_ready": False, "authorization_granted": False}
    try:
        snapshot = GitInspector(root).inspect()
    except (GitInspectionError, OSError) as exc:
        return {"status": "BLOCKED", "errors": [exc.__class__.__name__], "issues": [], "implementation_ready": False, "authorization_granted": False}

    project = records["project"]
    if project["id"] != local_project_id(root) or project["repository_identity"] != snapshot.repository_identity:
        return {"status": "BLOCKED", "errors": ["records do not match the current project/repository identity"], "issues": [], "implementation_ready": False, "authorization_granted": False}

    issues: list[dict[str, Any]] = []
    requirements = _unique_index(records["requirements"], "requirement", issues)
    specifications = _unique_index(records["specifications"], "specification", issues)
    criterion_ids = [criterion_id for spec in records["specifications"] for criterion_id in spec["acceptance_refs"]]
    if len(set(criterion_ids)) != len(criterion_ids):
        # Multiple specifications may legitimately share an AC; resolve once,
        # while still rejecting duplicates in the catalog itself below.
        criterion_ids = list(dict.fromkeys(criterion_ids))

    covered_requirements: set[str] = set()
    for spec in records["specifications"]:
        for ref in spec["requirement_refs"]:
            target, error = _same_ref(ref, requirements)
            if error:
                issues.append(_issue("INVALID_REQUIREMENT_REFERENCE", f"{spec['id']}: {error}", specification_id=spec["id"]))
            else:
                covered_requirements.add(ref["id"])
                if spec["status"] == "approved" and target["status"] != "approved":
                    issues.append(_issue("UNAPPROVED_REQUIREMENT", f"approved specification {spec['id']} references requirement {ref['id']} in state {target['status']}"))
    for req in records["requirements"]:
        if req["status"] == "approved" and req["priority"] == "must" and req["id"] not in covered_requirements:
            issues.append(_issue("REQUIREMENT_WITHOUT_SPEC", f"mandatory approved requirement has no specification: {req['id']}"))

    catalog_result: dict[str, Any] | None = None
    if acceptance_catalog is None:
        issues.append(_issue("ACCEPTANCE_CATALOG_MISSING", "the canonical acceptance catalog is required to resolve specification criteria", "review"))
    else:
        catalog_result = validate_acceptance_catalog(
            root,
            acceptance_catalog,
            criterion_ids,
            project_id=project["id"],
            repository_identity=project["repository_identity"],
            inspector=GitInspector(root),
            snapshot=snapshot,
        )
        if catalog_result["status"] not in {"READY"}:
            issues.append(_issue("ACCEPTANCE_RESOLUTION", "one or more acceptance criteria are unresolved or need independent applicability review", "review" if catalog_result["status"] == "NEEDS_REVIEW" else "blocking", detail=catalog_result))
        criteria, duplicate_errors = _catalog_map(acceptance_catalog)
        for criterion_id, item in criteria.items():
            if criterion_id in criterion_ids and item.get("mandatory", True) and not item.get("validation_methods"):
                issues.append(_issue("CRITERION_METHOD_MISSING", f"mandatory criterion has no explicit validation method: {criterion_id}", "review"))
        for err in duplicate_errors:
            issues.append(_issue("AMBIGUOUS_CRITERION_ID", err))

    has_draft = any(item["status"] == "draft" for item in [*records["requirements"], *records["specifications"]])
    blocking = any(item["severity"] == "blocking" for item in issues)
    needs_review = any(item["severity"] == "review" for item in issues) or has_draft
    status = "BLOCKED" if blocking else "NEEDS_REVIEW" if needs_review else "READY"
    return {
        "status": status,
        "project": project,
        "requirement_count": len(requirements),
        "specification_count": len(specifications),
        "covered_requirement_ids": sorted(covered_requirements),
        "uncovered_requirement_ids": sorted(set(requirements) - covered_requirements),
        "acceptance_resolution": catalog_result,
        "issues": issues,
        "implementation_ready": status == "READY" and all(item["status"] == "approved" for item in records["specifications"]),
        "criteria_satisfaction": "not_assessed",
        "authorization_granted": False,
        "authenticity": "not_verified",
    }


def audit_traceability(root: Path, bundle: Any, *, as_of: str | None = None) -> dict[str, Any]:
    """Audit the declared REQ→SPEC→AC→TASK→TEST→EVD→REVIEW chain."""
    errors = validate(packaged_schema("evaluation-bundle.schema.json"), bundle)
    if errors:
        return {"status": "INVALID", "errors": errors, "issues": [], "criteria_satisfaction": "not_assessed", "authorization_granted": False}
    spec_records_value = bundle.get("spec_records")
    if not isinstance(spec_records_value, dict) or not isinstance(spec_records_value.get("requirements"), list) or not isinstance(spec_records_value.get("specifications"), list):
        return {"status": "INVALID", "errors": ["spec_records must contain requirement and specification arrays"], "issues": [], "criteria_satisfaction": "not_assessed", "authorization_granted": False}
    project = bundle["project"]
    try:
        inspector = GitInspector(root)
        snapshot = inspector.inspect()
    except (GitInspectionError, OSError) as exc:
        return {"status": "BLOCKED", "errors": [exc.__class__.__name__], "issues": [], "criteria_satisfaction": "not_assessed", "authorization_granted": False}
    if project["id"] != local_project_id(root) or project["repository_identity"] != snapshot.repository_identity:
        return {"status": "BLOCKED", "errors": ["workspace project/repository identity mismatch"], "issues": [], "criteria_satisfaction": "not_assessed", "authorization_granted": False}

    issues: list[dict[str, Any]] = []
    spec_report = validate_spec_records(root, spec_records_value, acceptance_catalog=bundle.get("acceptance_catalog"), as_of=as_of)
    if spec_report["status"] == "INVALID":
        return {"status": "INVALID", "errors": spec_report.get("errors", ["spec records are invalid"]), "issues": [], "criteria_satisfaction": "not_assessed", "specification_report": spec_report, "authorization_granted": False}
    if spec_report["status"] in {"INVALID", "BLOCKED"}:
        issues.append(_issue("SPEC_RECORDS", "requirements/specifications are invalid or blocked", detail=spec_report))
    elif spec_report["status"] == "NEEDS_REVIEW":
        issues.append(_issue("SPEC_RECORDS_REVIEW", "specification scope needs review", "review", detail=spec_report))

    plan = bundle.get("sprint_plan")
    plan_report = None
    transition_report = None
    scope_reports: list[dict[str, Any]] = []
    tasks: dict[str, dict[str, Any]] = {}
    if plan is not None:
        plan_report = validate_sprint_plan(root, plan, approval_check=False)
        if plan_report["status"] != "VALID":
            issues.extend(plan_report.get("issues", []))
            issues.append(_issue("SPRINT_PLAN", "sprint plan has invalid structure, weights or dependencies", detail=plan_report))
        effective_plan = {**plan, "tasks": [dict(task) for task in plan.get("tasks", []) if isinstance(task, dict)]}
        for revision in bundle.get("scope_revisions", []):
            scope_report = validate_scope_revision(root, effective_plan, revision, as_of=as_of)
            scope_reports.append(scope_report)
            if scope_report["status"] != "VALID":
                issues.append(_issue("SCOPE_REVISION_INVALID", f"scope revision {revision.get('revision_id')} is {scope_report['status']}", detail=scope_report))
                continue
            revised_tasks = {task["id"]: {**task, "effort_weight": float(scope_report["weights"][task["id"]])} for task in effective_plan["tasks"] if task["id"] in scope_report["weights"]}
            revised_tasks.update({task["id"]: task for task in scope_report.get("added_tasks", [])})
            effective_plan = {**effective_plan, "scope_revision": revision["revision_id"], "tasks": list(revised_tasks.values())}
        tasks = _unique_index(effective_plan.get("tasks", []), "task", issues)
        transitions = bundle.get("transition_events", [])
        if not isinstance(transitions, list):
            issues.append(_issue("TRANSITION_EVENTS_INVALID", "transition_events must be an array"))
        else:
            transition_report = derive_states(effective_plan, transitions, root=root, as_of=as_of)
            if transition_report["status"] != "VALID":
                issues.extend(transition_report["issues"])
    else:
        issues.append(_issue("SPRINT_PLAN_MISSING", "sprint tasks are not available for task/test/evidence trace links", "review"))

    spec_records = spec_records_value
    reqs = _unique_index(spec_records.get("requirements", []), "requirement", issues)
    specs = _unique_index(spec_records.get("specifications", []), "specification", issues)
    catalog, catalog_dupes = _catalog_map(bundle.get("acceptance_catalog"))
    issues.extend(_issue("AMBIGUOUS_CRITERION_ID", err) for err in catalog_dupes)
    tests: dict[str, dict[str, Any]] = {}
    for test in bundle.get("test_definitions", []):
        test_errors = validate(packaged_schema("validation-definition.schema.json"), test)
        if test_errors:
            issues.append(_issue("INVALID_TEST_DEFINITION", f"{test.get('id', 'unknown')}: schema invalid", detail=test_errors))
            continue
        if test["project"] != project:
            issues.append(_issue("CROSS_PROJECT_TEST", f"test belongs to another project: {test['id']}"))
        if test["id"] in tests:
            issues.append(_issue("DUPLICATE_ID", f"duplicate test ID: {test['id']}"))
        tests[test["id"]] = test

    evidence_reports: list[dict[str, Any]] = []
    evidence_by_id: dict[tuple[str, int], dict[str, Any]] = {}
    evidence_records = bundle.get("evidence", [])
    latest_evidence_revision: dict[str, int] = {}
    for item in evidence_records:
        if isinstance(item, dict) and isinstance(item.get("id"), str) and isinstance(item.get("revision"), int):
            latest_evidence_revision[item["id"]] = max(latest_evidence_revision.get(item["id"], 0), item["revision"])
    seen_evidence: set[tuple[Any, Any]] = set()
    for evidence in evidence_records:
        report = validate_evidence_record(root, evidence, acceptance_catalog=bundle.get("acceptance_catalog"), inspector=inspector, snapshot=snapshot, as_of=as_of)
        evidence_reports.append(report)
        evidence_key = (evidence.get("id"), evidence.get("revision"))
        is_latest_evidence = evidence.get("revision") == latest_evidence_revision.get(evidence.get("id"))
        if evidence_key in seen_evidence:
            issues.append(_issue("DUPLICATE_ID", f"duplicate evidence identity/revision: {evidence.get('id')} r{evidence.get('revision')}"))
        seen_evidence.add(evidence_key)
        evidence_by_id[evidence_key] = {**evidence, **report, "superseded": not is_latest_evidence}
        report["superseded"] = not is_latest_evidence
        if not is_latest_evidence:
            continue
        task_ref = evidence.get("task_ref") if isinstance(evidence, dict) else None
        if not isinstance(task_ref, dict) or task_ref.get("id") not in tasks:
            issues.append(_issue("TASK_REFERENCE_MISSING", f"evidence has no task in this sprint: {evidence.get('id')}"))
        elif isinstance(evidence, dict):
            task = tasks[task_ref["id"]]
            if task_ref.get("revision") != task.get("revision"):
                issues.append(_issue("TASK_REVISION_MISMATCH", f"evidence task revision is stale: {evidence.get('id')}"))
            for ref in evidence.get("requirement_refs", []):
                target, error = _same_ref(ref, reqs)
                if error or ref.get("id") not in {item.get("id") for item in task.get("requirement_refs", [])}:
                    issues.append(_issue("EVIDENCE_REQUIREMENT_REFERENCE", f"evidence is not scoped to the task's exact requirement revision: {evidence.get('id')}"))
            for ref in evidence.get("specification_refs", []):
                target, error = _same_ref(ref, specs)
                if error or ref.get("id") not in {item.get("id") for item in task.get("specification_refs", [])}:
                    issues.append(_issue("EVIDENCE_SPECIFICATION_REFERENCE", f"evidence is not scoped to the task's exact specification revision: {evidence.get('id')}"))
            if not {item.get("id") for item in evidence.get("criteria", [])}.issubset(set(task.get("acceptance_refs", []))):
                issues.append(_issue("EVIDENCE_CRITERION_SCOPE", f"evidence criterion is outside the task scope: {evidence.get('id')}"))
            if evidence.get("validation_method") == "automated" and not evidence.get("test_refs"):
                issues.append(_issue("AUTOMATED_EVIDENCE_WITHOUT_TEST", f"automated evidence must identify its test definition: {evidence.get('id')}"))
            for test_ref in evidence.get("test_refs", []):
                target, error = _same_ref(test_ref, tests)
                if error or target is None or target.get("project") != project:
                    issues.append(_issue("EVIDENCE_TEST_REFERENCE", f"evidence references an absent, stale or foreign test: {evidence.get('id')}"))
        if not evidence.get("criteria"):
            issues.append(_issue("EVIDENCE_WITHOUT_CRITERION", f"evidence is not linked to an acceptance criterion: {evidence.get('id')}"))
        if report["status"] not in {"VALID"}:
            issues.append(_issue("EVIDENCE_NOT_CURRENT", f"evidence is {report['status']}: {evidence.get('id')}", "review" if report["status"] == "NEEDS_REVIEW" else "blocking", detail=report))

    reviews: dict[tuple[str, int], dict[str, Any]] = {}
    review_reports: list[dict[str, Any]] = []
    review_records = bundle.get("reviews", [])
    latest_review_revision: dict[str, int] = {}
    for item in review_records:
        if isinstance(item, dict) and isinstance(item.get("id"), str) and isinstance(item.get("revision"), int):
            latest_review_revision[item["id"]] = max(latest_review_revision.get(item["id"], 0), item["revision"])
    seen_reviews: set[tuple[Any, Any]] = set()
    for review in review_records:
        report = validate_review_record(root, review, list(evidence_by_id.values()), project=project, inspector=inspector, snapshot=snapshot, as_of=as_of)
        review_reports.append(report)
        review_key = (review.get("id"), review.get("revision"))
        is_latest_review = review.get("revision") == latest_review_revision.get(review.get("id"))
        if review_key in seen_reviews:
            issues.append(_issue("DUPLICATE_ID", f"duplicate review identity/revision: {review.get('id')} r{review.get('revision')}"))
        seen_reviews.add(review_key)
        reviews[review_key] = {**review, **report, "superseded": not is_latest_review}
        report["superseded"] = not is_latest_review
        if not is_latest_review:
            continue
        if report["status"] != "VALID":
            issues.append(_issue("REVIEW_NOT_CURRENT", f"review is {report['status']}: {review.get('id')}", "review" if report["status"] == "NEEDS_REVIEW" else "blocking", detail=report))

    criterion_tasks: dict[str, set[str]] = {}
    for task in tasks.values():
        for ref in task.get("requirement_refs", []):
            target, error = _same_ref(ref, reqs)
            if error:
                issues.append(_issue("TASK_REQUIREMENT_REFERENCE", f"{task['id']}: {error}"))
        for ref in task.get("specification_refs", []):
            target, error = _same_ref(ref, specs)
            if error:
                issues.append(_issue("TASK_SPEC_REFERENCE", f"{task['id']}: {error}"))
        for criterion_id in task.get("acceptance_refs", []):
            if criterion_id not in catalog:
                issues.append(_issue("TASK_CRITERION_REFERENCE", f"{task['id']} references unknown criterion {criterion_id}"))
            elif catalog[criterion_id].get("mandatory", True) and not set(catalog[criterion_id].get("validation_methods", [])) & set(task.get("validation_methods", [])):
                issues.append(_issue("TASK_VALIDATION_METHOD_MISMATCH", f"{task['id']} has no method compatible with mandatory criterion {criterion_id}"))
            criterion_tasks.setdefault(criterion_id, set()).add(task["id"])
        for test_ref in task.get("test_refs", []):
            target, error = _same_ref(test_ref, tests)
            if error:
                issues.append(_issue("TASK_TEST_REFERENCE", f"{task['id']}: {error}"))
            elif not {ref["id"] for ref in target.get("criterion_refs", [])}.intersection(task.get("acceptance_refs", [])):
                issues.append(_issue("TEST_TASK_CRITERION_MISMATCH", f"test {target['id']} does not validate a criterion assigned to {task['id']}"))

    for spec in spec_records.get("specifications", []):
        for criterion_id in spec.get("acceptance_refs", []):
            if criterion_id not in catalog:
                issues.append(_issue("SPEC_CRITERION_REFERENCE", f"{spec['id']} references unknown criterion {criterion_id}"))
            elif criterion_id not in criterion_tasks and catalog[criterion_id].get("mandatory", True):
                issues.append(_issue("CRITERION_WITHOUT_TASK", f"mandatory criterion has no task: {criterion_id}", "review"))

    for task_id, task in tasks.items():
        for criterion_id in task.get("acceptance_refs", []):
            criterion = catalog.get(criterion_id)
            if not criterion or not criterion.get("mandatory", True) or criterion.get("applicability") != "applicable":
                continue
            current_evidence = [
                evidence for evidence in evidence_by_id.values() if not evidence.get("superseded")
                if evidence.get("status") == "VALID" and evidence.get("outcome") == "passed"
                and evidence.get("evidence_class") in {"structurally_verified", "execution_recorded"}
                and evidence.get("task_ref", {}).get("id") == task_id
                and any(ref.get("id") == criterion_id for ref in evidence.get("criterion_refs", []) if isinstance(ref, dict))
            ]
            if not current_evidence:
                issues.append(_issue("CRITERION_EVIDENCE_MISSING", f"mandatory applicable criterion has no current passing evidence for task {task_id}: {criterion_id}"))

    for test in tests.values():
        for criterion in test.get("criterion_refs", []):
            if criterion["id"] not in catalog:
                issues.append(_issue("TEST_CRITERION_REFERENCE", f"{test['id']} references unknown criterion {criterion['id']}"))
    for review in reviews.values():
        for evidence_ref in review.get("evidence_refs", []):
            if (evidence_ref["id"], evidence_ref["revision"]) not in {(item.get("id"), item.get("revision")) for item in evidence_records}:
                issues.append(_issue("REVIEW_EVIDENCE_REFERENCE", f"{review['id']} references absent evidence {evidence_ref['id']}"))

    if plan is not None:
        known_entity_refs = {
            "evidence": {(item.get("id"), item.get("revision")) for item in evidence_records if isinstance(item, dict)},
            "review": {(item.get("id"), item.get("revision")) for item in bundle.get("reviews", []) if isinstance(item, dict)},
        }
        for transition in bundle.get("transition_events", []):
            if not isinstance(transition, dict):
                continue
            expected_kind = "evidence" if transition.get("entity_type") == "evidence" else "review" if transition.get("entity_type") == "review" else None
            if expected_kind:
                for ref in transition.get("evidence_refs", []):
                    if not isinstance(ref, dict) or (ref.get("id"), ref.get("revision")) not in known_entity_refs[expected_kind]:
                        ref_id = ref.get("id") if isinstance(ref, dict) else "malformed"
                        issues.append(_issue("TRANSITION_EVIDENCE_REFERENCE", f"transition references absent {expected_kind} record {ref_id}"))
            elif transition.get("entity_type") == "task" and transition.get("to_state") in {"review", "accepted"}:
                refs = transition.get("evidence_refs", [])
                available = known_entity_refs["evidence"] | known_entity_refs["review"]
                if not refs or any(not isinstance(ref, dict) or (ref.get("id"), ref.get("revision")) not in available for ref in refs):
                    issues.append(_issue("TASK_TRANSITION_EVIDENCE", f"task transition {transition.get('event_id')} lacks a valid evidence or review record reference"))

    resource_records = bundle.get("resource_records", [])
    resource_reports = [validate_resource_record(root, item) for item in resource_records]
    for record, report in zip(resource_records, resource_reports):
        if report["status"] != "VALID":
            issues.append(_issue("RESOURCE_RECORD", f"resource record needs review: {report.get('id')}", "review", detail=report))
        if isinstance(record, dict) and plan is not None:
            task = tasks.get(record.get("task_id"))
            if record.get("project_id") != project.get("id") or record.get("sprint_id") != plan.get("sprint", {}).get("id") or task is None:
                issues.append(_issue("RESOURCE_SCOPE_MISMATCH", f"resource record is outside the evaluated project, sprint or task: {record.get('id')}"))
            elif not isinstance(record.get("plan_reference"), dict) or record["plan_reference"].get("path") not in task.get("resource_plan_refs", []):
                issues.append(_issue("RESOURCE_PLAN_UNLINKED", f"resource plan is not linked from task {task['id']}: {record.get('id')}"))

    if any(item["severity"] == "blocking" for item in issues):
        status = "BLOCKED"
    elif issues:
        status = "NEEDS_REVIEW"
    else:
        status = "READY"
    accepted_review_ids = {(result["id"], result.get("revision")) for result in review_reports if result.get("status") == "VALID" and result.get("decision") == "accepted" and not result.get("superseded")}
    review_decisions = {
        criterion["id"]: criterion["decision"]
        for review in review_records
        if isinstance(review, dict) and (review.get("id"), review.get("revision")) in accepted_review_ids
        for criterion in review.get("criteria", [])
        if isinstance(criterion, dict) and criterion.get("decision") == "accepted"
    }
    accepted_criteria = sorted(review_decisions)
    return {
        "status": status,
        "project": project,
        "sprint_plan": plan_report,
        "transition_history": transition_report,
        "scope_revisions": scope_reports,
        "chain": ["REQ", "SPEC", "AC", "TASK", "TEST", "EVD", "REVIEW"],
        "counts": {"requirements": len(reqs), "specifications": len(specs), "criteria": len(catalog), "tasks": len(tasks), "tests": len(tests), "evidence": len(evidence_reports), "reviews": len(review_reports)},
        "evidence": evidence_reports,
        "review_results": review_reports,
        "resource_results": resource_reports,
        "structural_coverage": {"specification_criterion_ids": sorted({cid for spec in spec_records.get("specifications", []) for cid in spec.get("acceptance_refs", [])}), "task_criterion_ids": sorted(criterion_tasks), "satisfaction": "not_assessed_by_structural_trace"},
        "accepted_criterion_ids_from_reviews": accepted_criteria,
        "issues": issues,
        "authorization_granted": False,
        "authenticity": "not_verified",
    }


def _catalog_map(catalog: Any) -> tuple[dict[str, dict[str, Any]], list[str]]:
    if not isinstance(catalog, dict) or not isinstance(catalog.get("criteria"), list):
        return {}, []
    result: dict[str, dict[str, Any]] = {}
    errors: list[str] = []
    for criterion in catalog["criteria"]:
        if not isinstance(criterion, dict) or not isinstance(criterion.get("id"), str):
            continue
        if criterion["id"] in result:
            errors.append(f"duplicate acceptance criterion ID across namespaces: {criterion['id']}")
        else:
            result[criterion["id"]] = criterion
    return result, errors
