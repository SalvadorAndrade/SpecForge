"""Deterministic requirement/specification validation and trace auditing."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from specforge.acceptance import validate_acceptance_catalog
from specforge.contracts import packaged_schema, validate
from specforge.context.store import local_project_id
from specforge.evidence import validate_evidence_record, validate_resource_record, validate_review_record
from specforge.git.inspector import GitInspectionError, GitInspector
from specforge.sprint_engine import derive_states, resolve_effective_scope, validate_scope_revision, validate_sprint_plan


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
    scope_resolution: dict[str, Any] | None = None
    effective_plan: dict[str, Any] | None = None
    if plan is not None:
        plan_report = validate_sprint_plan(root, plan, approval_check=True, as_of=as_of)
        if plan_report["status"] != "VALID":
            issues.extend(plan_report.get("issues", []))
            issues.append(_issue("SPRINT_PLAN", "sprint plan has invalid structure, weights or dependencies", detail=plan_report))
        scope_resolution = resolve_effective_scope(root, plan, bundle.get("scope_revisions", []), as_of=as_of, require_canonical=True)
        scope_reports = scope_resolution.get("reports", [])
        if scope_resolution["status"] != "VALID":
            issues.extend(scope_resolution.get("issues", []))
        effective_plan = scope_resolution.get("effective_plan", {**plan, "tasks": [dict(task) for task in plan.get("tasks", []) if isinstance(task, dict)]})
        tasks = _unique_index(effective_plan.get("tasks", []), "task", issues)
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
            relation_errors: list[str] = []
            if task_ref.get("revision") != task.get("revision"):
                relation_errors.append("evidence task revision is stale")
            for ref in evidence.get("requirement_refs", []):
                target, error = _same_ref(ref, reqs)
                if error or ref not in task.get("requirement_refs", []):
                    relation_errors.append("evidence is not scoped to the task's exact requirement revision")
            for ref in evidence.get("specification_refs", []):
                target, error = _same_ref(ref, specs)
                if error or ref not in task.get("specification_refs", []):
                    relation_errors.append("evidence is not scoped to the task's exact specification revision")
            evidence_criteria: set[tuple[str, int]] = set()
            for ref in evidence.get("criteria", []):
                criterion = catalog.get(ref.get("id")) if isinstance(ref, dict) else None
                if not isinstance(ref, dict) or ref.get("id") not in task.get("acceptance_refs", []) or not criterion or ref.get("revision") != criterion.get("revision", 1):
                    relation_errors.append("evidence criterion is outside task scope or has a stale revision")
                else:
                    evidence_criteria.add((ref["id"], ref["revision"]))
                    allowed_methods = set(criterion.get("validation_methods", [])) & set(task.get("validation_methods", []))
                    if evidence.get("validation_method") not in allowed_methods:
                        relation_errors.append("evidence validation method is not permitted by the task and criterion")
            if not evidence_criteria:
                relation_errors.append("evidence has no criterion in the task's exact acceptance scope")
            actor = evidence.get("actor") if isinstance(evidence.get("actor"), dict) else {}
            if actor.get("identity", "").casefold() != task.get("assigned_actor", "").casefold() or actor.get("role") != task.get("assigned_role"):
                relation_errors.append("evidence actor differs from the task's declared implementer")
            if evidence.get("validation_method") == "automated" and not evidence.get("test_refs"):
                relation_errors.append("automated evidence must identify its test definition")
            covered_criteria: set[tuple[str, int]] = set()
            for test_ref in evidence.get("test_refs", []):
                target, error = _same_ref(test_ref, tests)
                if error or target is None or target.get("project") != project or test_ref not in task.get("test_refs", []):
                    relation_errors.append("evidence references a test absent from the task's exact test scope")
                    continue
                test_criteria = {(ref.get("id"), ref.get("revision")) for ref in target.get("criterion_refs", []) if isinstance(ref, dict)}
                if not evidence_criteria.issubset(test_criteria):
                    relation_errors.append("referenced test definitions do not cover every criterion claimed by evidence")
                if target.get("method") != evidence.get("validation_method"):
                    relation_errors.append("evidence validation method differs from its referenced test definition")
                covered_criteria.update(test_criteria)
            if evidence.get("validation_method") == "automated" and not evidence_criteria.issubset(covered_criteria):
                relation_errors.append("automated evidence criteria are not covered by assigned tests")
            if relation_errors:
                report["relation_status"] = "INVALID"
                report["status"] = "BLOCKED"
                report["satisfaction"] = "not_assessed"
                report.setdefault("errors", []).extend(sorted(set(relation_errors)))
                issues.extend(_issue("EVIDENCE_RELATION_INVALID", f"evidence relations are incoherent: {evidence.get('id')}: {message}") for message in sorted(set(relation_errors)))
            evidence_by_id[evidence_key] = {**evidence, **report, "superseded": not is_latest_evidence}
        if not evidence.get("criteria"):
            issues.append(_issue("EVIDENCE_WITHOUT_CRITERION", f"evidence is not linked to an acceptance criterion: {evidence.get('id')}"))
        if report["status"] not in {"VALID"}:
            severity = "review" if report["status"] in {"NEEDS_REVIEW", "STALE"} else "blocking"
            issues.append(_issue("EVIDENCE_NOT_CURRENT", f"evidence is {report['status']}: {evidence.get('id')}", severity, detail=report))

    reviews: dict[tuple[str, int], dict[str, Any]] = {}
    review_reports: list[dict[str, Any]] = []
    review_records = bundle.get("reviews", [])
    latest_review_revision: dict[str, int] = {}
    for item in review_records:
        if isinstance(item, dict) and isinstance(item.get("id"), str) and isinstance(item.get("revision"), int):
            latest_review_revision[item["id"]] = max(latest_review_revision.get(item["id"], 0), item["revision"])
    seen_reviews: set[tuple[Any, Any]] = set()
    for review in review_records:
        report = validate_review_record(root, review, list(evidence_by_id.values()), project=project, sprint_plan=effective_plan, acceptance_catalog=bundle.get("acceptance_catalog"), inspector=inspector, snapshot=snapshot, as_of=as_of)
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
            issues.append(_issue("REVIEW_NOT_CURRENT", f"review is {report['status']}: {review.get('id')}", "review" if report["status"] in {"NEEDS_REVIEW", "STALE"} else "blocking", detail=report))

    criterion_tasks: dict[str, set[str]] = {}
    for task in tasks.values():
        for ref in task.get("requirement_refs", []):
            target, error = _same_ref(ref, reqs)
            if error:
                issues.append(_issue("TASK_REQUIREMENT_REFERENCE", f"{task['id']}: {error}"))
        linked_specs: list[dict[str, Any]] = []
        for ref in task.get("specification_refs", []):
            target, error = _same_ref(ref, specs)
            if error:
                issues.append(_issue("TASK_SPEC_REFERENCE", f"{task['id']}: {error}"))
            elif target is not None:
                linked_specs.append(target)
        task_requirements = {(ref.get("id"), ref.get("revision")) for ref in task.get("requirement_refs", []) if isinstance(ref, dict)}
        task_criteria = set(task.get("acceptance_refs", []))
        for spec in linked_specs:
            spec_requirements = {(ref.get("id"), ref.get("revision")) for ref in spec.get("requirement_refs", []) if isinstance(ref, dict)}
            if not task_requirements.issubset(spec_requirements):
                issues.append(_issue("TASK_SPEC_REQUIREMENT_MISMATCH", f"task {task['id']} requirements are not covered by its exact specification revisions"))
            if not task_criteria.issubset(set(spec.get("acceptance_refs", []))):
                issues.append(_issue("TASK_SPEC_CRITERION_MISMATCH", f"task {task['id']} criteria are not covered by its exact specification"))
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
            elif not {(ref.get("id"), ref.get("revision")) for ref in target.get("criterion_refs", []) if isinstance(ref, dict)}.intersection((criterion_id, catalog.get(criterion_id, {}).get("revision", 1)) for criterion_id in task.get("acceptance_refs", [])):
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
                issues.append(_issue("CRITERION_EVIDENCE_MISSING", f"mandatory applicable criterion has no current passing evidence for task {task_id}: {criterion_id}", "review"))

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
                refs = transition.get("evidence_refs", [])
                identifier = transition.get("entity_id")
                primary = [
                    ref for ref in refs if isinstance(ref, dict) and ref.get("id") == identifier
                    and (ref.get("id"), ref.get("revision")) in known_entity_refs[expected_kind]
                ]
                if len(primary) != 1:
                    issues.append(_issue("TRANSITION_EVIDENCE_REFERENCE", f"{expected_kind} transition must resolve exactly one immutable {expected_kind} revision for its entity ID"))
                for ref in refs:
                    if not isinstance(ref, dict):
                        issues.append(_issue("TRANSITION_EVIDENCE_REFERENCE", f"transition references a malformed {expected_kind}/evidence record"))
                        continue
                    resolved_kinds = [kind for kind, identities in known_entity_refs.items() if (ref.get("id"), ref.get("revision")) in identities]
                    if len(resolved_kinds) != 1:
                        issues.append(_issue("TRANSITION_EVIDENCE_REFERENCE", f"transition reference does not resolve uniquely to an exact evidence or review revision: {ref.get('id')}"))
            elif transition.get("entity_type") == "task" and transition.get("to_state") in {"review", "accepted"}:
                refs = transition.get("evidence_refs", [])
                available = known_entity_refs["evidence"] | known_entity_refs["review"]
                if not refs or any(not isinstance(ref, dict) or (ref.get("id"), ref.get("revision")) not in available for ref in refs):
                    issues.append(_issue("TASK_TRANSITION_EVIDENCE", f"task transition {transition.get('event_id')} lacks a valid evidence or review record reference"))

    resource_records = bundle.get("resource_records", [])
    resource_reports = [
        validate_resource_record(
            root, item, project_id=project.get("id"), sprint_plan=effective_plan,
            task=tasks.get(item.get("task_id")) if isinstance(item, dict) else None, as_of=as_of,
        ) for item in resource_records
    ]
    for record, report in zip(resource_records, resource_reports):
        if report["status"] != "VALID":
            severity = "blocking" if report["status"] in {"BLOCKED", "INVALID"} else "review"
            issues.append(_issue("RESOURCE_RECORD", f"resource record is {report['status']}: {report.get('id')}", severity, detail=report))
        if isinstance(record, dict) and plan is not None:
            task = tasks.get(record.get("task_id"))
            if record.get("project_id") != project.get("id") or record.get("sprint_id") != plan.get("sprint", {}).get("id") or task is None:
                issues.append(_issue("RESOURCE_SCOPE_MISMATCH", f"resource record is outside the evaluated project, sprint or task: {record.get('id')}"))
            elif not isinstance(record.get("plan_reference"), dict) or record["plan_reference"].get("path") not in task.get("resource_plan_refs", []):
                issues.append(_issue("RESOURCE_PLAN_UNLINKED", f"resource plan is not linked from task {task['id']}: {record.get('id')}"))
    for task_id, task in tasks.items():
        if task.get("resource_plan_refs") and not any(
            isinstance(record, dict) and record.get("task_id") == task_id
            and isinstance(record.get("plan_reference"), dict)
            and record["plan_reference"].get("path") in task.get("resource_plan_refs", [])
            for record in resource_records
        ):
            issues.append(_issue("RESOURCE_RECORD_MISSING", f"task {task_id} declares required resource plans but has no linked execution record", "review"))

    if any(item["severity"] == "blocking" for item in issues):
        status = "BLOCKED"
    elif issues:
        status = "NEEDS_REVIEW"
    else:
        status = "READY"
    review_report_index = {(item.get("id"), item.get("revision")): item for item in review_reports if isinstance(item, dict)}
    decisions_by_evidence: dict[tuple[str, int, str, int, str, int], list[dict[str, Any]]] = {}
    for review in review_records:
        if not isinstance(review, dict):
            continue
        review_report = review_report_index.get((review.get("id"), review.get("revision")), {})
        if review_report.get("status") != "VALID" or review_report.get("superseded"):
            continue
        task_ref = review.get("task_ref") if isinstance(review.get("task_ref"), dict) else {}
        for criterion in review.get("criteria", []):
            if not isinstance(criterion, dict):
                continue
            for evidence_ref in review.get("evidence_refs", []):
                evidence = evidence_by_id.get((evidence_ref.get("id"), evidence_ref.get("revision")), {}) if isinstance(evidence_ref, dict) else {}
                if not any(ref.get("id") == criterion.get("id") and ref.get("revision") == criterion.get("revision") for ref in evidence.get("criteria", []) if isinstance(ref, dict)):
                    continue
                key = (task_ref.get("id"), task_ref.get("revision"), criterion.get("id"), criterion.get("revision"), evidence_ref.get("id"), evidence_ref.get("revision"))
                decisions_by_evidence.setdefault(key, []).append({"decision": criterion.get("decision"), "review_id": review["id"], "review_revision": review["revision"]})
    accepted_matrix: list[dict[str, Any]] = []
    conflicting_reviews: list[tuple[str, int, str, int, str, int]] = []
    for key, decisions in decisions_by_evidence.items():
        decision_set = {item["decision"] for item in decisions}
        if len(decision_set) > 1:
            conflicting_reviews.append(key)
            issues.append(_issue("CONFLICTING_INDEPENDENT_REVIEWS", "current independent reviews disagree for the same task, criterion and evidence revision", task_id=key[0], criterion_id=key[2], evidence_id=key[4]))
            continue
        if decision_set == {"accepted"}:
            accepted_matrix.append({"task_ref": {"id": key[0], "revision": key[1]}, "criterion": {"id": key[2], "revision": key[3]}, "evidence_ref": {"id": key[4], "revision": key[5]}, "review_refs": [{"id": item["review_id"], "revision": item["review_revision"]} for item in decisions]})
    accepted_criteria = sorted({item["criterion"]["id"] for item in accepted_matrix})

    transitions = bundle.get("transition_events", [])
    if plan is not None:
        if not isinstance(transitions, list):
            issues.append(_issue("TRANSITION_EVENTS_INVALID", "transition_events must be an array"))
        elif effective_plan is not None:
            semantic = {
                "evidence_by_id": evidence_by_id,
                "reviews": reviews,
                "accepted_evidence_matrix": accepted_matrix,
                "catalog": catalog,
                "scope_revisions": bundle.get("scope_revisions", []),
                "scope_revision_chain": scope_resolution.get("revision_chain", [effective_plan.get("scope_revision")]),
                "baseline_plan": plan,
                "resource_reports": resource_reports,
                "closure_reports": {},
            }
            closed_events = [item for item in transitions if isinstance(item, dict) and item.get("entity_type") == "sprint" and item.get("to_state") == "closed"]
            if closed_events:
                from specforge.readiness import evaluate_readiness
                closure_reports = {}
                for close_event in closed_events:
                    close_at = close_event.get("occurred_at")
                    try:
                        close_time = datetime.fromisoformat(str(close_at).replace("Z", "+00:00"))
                        if close_time.tzinfo is None:
                            raise ValueError("timezone missing")
                    except (TypeError, ValueError):
                        closure_reports[close_event.get("event_id")] = {"status": "NEEDS_REVIEW", "issues": [_issue("G3_CLOSE_TIME_INVALID", "close event has no unambiguous timezone-aware timestamp")]}
                        continue
                    prior_events = []
                    for candidate in transitions:
                        if not isinstance(candidate, dict):
                            continue
                        try:
                            candidate_time = datetime.fromisoformat(str(candidate.get("occurred_at", "")).replace("Z", "+00:00"))
                            if candidate_time.tzinfo is not None and candidate_time.astimezone(timezone.utc) < close_time.astimezone(timezone.utc):
                                prior_events.append(candidate)
                        except (TypeError, ValueError):
                            continue
                    def prior_records(name: str, time_field: str) -> list[dict[str, Any]]:
                        records = bundle.get(name, [])
                        if not isinstance(records, list):
                            return []
                        kept = []
                        for record in records:
                            try:
                                stamp = datetime.fromisoformat(str(record.get(time_field, "")).replace("Z", "+00:00"))
                                if stamp.tzinfo is not None and stamp.astimezone(timezone.utc) < close_time.astimezone(timezone.utc):
                                    kept.append(record)
                            except (TypeError, ValueError):
                                continue
                        return kept
                    preclose_bundle = {
                        **bundle,
                        "transition_events": prior_events,
                        "evidence": prior_records("evidence", "recorded_at"),
                        "reviews": prior_records("reviews", "reviewed_at"),
                        "scope_revisions": prior_records("scope_revisions", "created_at"),
                        "resource_records": prior_records("resource_records", "recorded_at"),
                    }
                    closure_reports[close_event.get("event_id")] = evaluate_readiness(
                        root, "G3", evaluation_bundle=preclose_bundle, stage="final_close", as_of=close_at,
                    )
                semantic["closure_reports"] = closure_reports
            transition_report = derive_states(effective_plan, transitions, root=root, as_of=as_of, semantic=semantic)
            lifecycle_states = transition_report.get("states", {})
            invalid_lifecycle = {"rejected", "stale", "invalidated", "withdrawn"}
            for key, item in evidence_by_id.items():
                item["lifecycle_state"] = lifecycle_states.get(f"evidence:{item.get('id')}@r{item.get('revision')}", "submitted")
            for key, item in reviews.items():
                item["lifecycle_state"] = lifecycle_states.get(f"review:{item.get('id')}@r{item.get('revision')}", "submitted")
            effective_accepted = []
            for item in accepted_matrix:
                evidence_id = item["evidence_ref"]["id"]
                if evidence_by_id.get((evidence_id, item["evidence_ref"]["revision"]), {}).get("lifecycle_state") in invalid_lifecycle:
                    continue
                if any(lifecycle_states.get(f"review:{ref['id']}@r{ref['revision']}", "submitted") in invalid_lifecycle for ref in item.get("review_refs", [])):
                    continue
                effective_accepted.append(item)
            accepted_matrix = effective_accepted
            accepted_criteria = sorted({item["criterion"]["id"] for item in accepted_matrix})
            if transition_report["status"] != "VALID":
                issues.extend(transition_report["issues"])
    if any(item["severity"] == "blocking" for item in issues):
        status = "BLOCKED"
    elif issues:
        status = "NEEDS_REVIEW"
    else:
        status = "READY"
    return {
        "status": status,
        "project": project,
        "sprint_plan": plan_report,
        "transition_history": transition_report,
        "scope_revisions": scope_reports,
        "scope_resolution": scope_resolution,
        "effective_plan": effective_plan if plan is not None else None,
        "chain": ["REQ", "SPEC", "AC", "TASK", "TEST", "EVD", "REVIEW"],
        "counts": {"requirements": len(reqs), "specifications": len(specs), "criteria": len(catalog), "tasks": len(tasks), "tests": len(tests), "evidence": len(evidence_reports), "reviews": len(review_reports)},
        "evidence": evidence_reports,
        "review_results": review_reports,
        "resource_results": resource_reports,
        "structural_coverage": {"specification_criterion_ids": sorted({cid for spec in spec_records.get("specifications", []) for cid in spec.get("acceptance_refs", [])}), "task_criterion_ids": sorted(criterion_tasks), "satisfaction": "not_assessed_by_structural_trace"},
        "accepted_criterion_ids_from_reviews": accepted_criteria,
        "accepted_evidence_matrix": accepted_matrix,
        "conflicting_review_scopes": [list(item) for item in conflicting_reviews],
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
