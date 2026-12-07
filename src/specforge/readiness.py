"""Deterministic G0-G3 readiness evaluator; READY never grants permission."""

from __future__ import annotations

from datetime import datetime, timezone
import hashlib
from pathlib import Path
import sys
from typing import Any

from specforge.acceptance import validate_acceptance_catalog
from specforge.approvals import validate_approval
from specforge.assurance import development_attempt_eligibility
from specforge.contracts import packaged_schema, validate
from specforge.context.audit import restore_context
from specforge.context.common import ContextError, canonical_json, safe_repo_path, valid_date_time
from specforge.discovery import analyze_discovery
from specforge.git.inspector import GitInspectionError, GitInspector, GitSnapshot
from specforge.manifest import validate_manifest
from specforge.references import validate_references


IMPLEMENTED_GATES = {"G0", "G1", "G2", "G3"}
POLICY_ID = "specforge-core-readiness-minimums"
POLICY_VERSION = "1.0.0"
_DIMENSIONS = {
    "project_type": "type",
    "maturity": "maturity",
    "risk_classification": "risk_classification",
}

_ACTIVITY_MINIMUMS: dict[str, dict[str, Any]] = {
    "discovery": {
        "required_discovery_fields": ["project.id", "project.name", "project.type", "project.risk_classification", "project.problem", "success_criteria"],
        "require_context": False, "require_evidence": False, "require_stack": False,
        "require_deployment": False, "require_starter": False, "require_authorization": False,
        "require_acceptance": False,
    },
    "local_read": {
        "required_discovery_fields": ["project.id", "project.type", "project.risk_classification"],
        "require_context": False, "require_evidence": False, "require_stack": False,
        "require_deployment": False, "require_starter": False, "require_authorization": False,
        "require_acceptance": False,
    },
    "implementation": {
        "required_discovery_fields": ["project.id", "project.objective", "project.type", "project.risk_classification", "requirements.functional", "scope.mvp", "scope.exclusions", "constraints", "success_criteria"],
        "require_context": True, "require_evidence": True, "require_stack": True,
        "require_deployment": False, "require_starter": False, "require_authorization": True,
        "require_acceptance": True,
    },
    "initialize": {
        "required_discovery_fields": ["project.id", "project.name", "project.objective", "project.type", "project.risk_classification", "requirements.functional", "scope.mvp", "scope.exclusions", "constraints", "success_criteria"],
        "require_context": True, "require_evidence": True, "require_stack": True,
        "require_deployment": False, "require_starter": True, "require_authorization": True,
        "require_acceptance": True,
    },
    "deploy": {
        "required_discovery_fields": ["project.id", "project.type", "project.risk_classification", "project.visibility", "success_criteria"],
        "require_context": True, "require_evidence": True, "require_stack": False,
        "require_deployment": True, "require_starter": False, "require_authorization": True,
        "require_acceptance": True,
    },
    "publish": {
        "required_discovery_fields": ["project.id", "project.type", "project.risk_classification", "project.visibility", "success_criteria"],
        "require_context": True, "require_evidence": True, "require_stack": False,
        "require_deployment": False, "require_starter": False, "require_authorization": True,
        "require_acceptance": True,
    },
    "merge": {
        "required_discovery_fields": ["project.id", "project.type", "project.risk_classification", "success_criteria"],
        "require_context": True, "require_evidence": True, "require_stack": False,
        "require_deployment": False, "require_starter": False, "require_authorization": True,
        "require_acceptance": True,
    },
}
_EXTERNAL_ACTIVITIES = {"deploy", "publish", "merge"}
_IMPLEMENTATION_ACTIVITIES = {"implementation", "initialize"}
_SENSITIVE_ACTIVITIES = _EXTERNAL_ACTIVITIES | _IMPLEMENTATION_ACTIVITIES


def _check(
    identifier: str,
    gate: str,
    status: str,
    reason: str,
    *,
    applicable: bool = True,
    evidence: list[str] | None = None,
    owner: str = "implementer",
) -> dict[str, Any]:
    return {
        "id": identifier,
        "gate": gate,
        "applicability": "applicable" if applicable else "not_applicable",
        "severity": "blocking" if status in {"FAIL", "NEEDS_REVIEW", "NOT_IMPLEMENTED"} else "informational",
        "status": status,
        "evidence": evidence or [],
        "reason": reason,
        "owner": owner,
        "recovery": None if status in {"PASS", "NOT_APPLICABLE"} else "Supply or correct the linked evidence, then re-evaluate this gate.",
    }


def _result(gate: str, checks: list[dict[str, Any]], *, details: dict[str, Any] | None = None) -> dict[str, Any]:
    states = {item["status"] for item in checks}
    if "NOT_IMPLEMENTED" in states or "FAIL" in states:
        status = "BLOCKED"
    elif "NEEDS_REVIEW" in states:
        status = "NEEDS_REVIEW"
    else:
        status = "READY"
    return {
        "gate": gate,
        "status": status,
        "checks": checks,
        "authorization_granted": False,
        "effective_permissions": "not_checked",
        **(details or {}),
    }


def _validate_profile(profile: Any) -> list[str]:
    return validate(packaged_schema("readiness-profile.schema.json"), profile)


def _effective_controls(profile: dict[str, Any]) -> dict[str, Any]:
    activity = profile["activity"]
    minimum = _ACTIVITY_MINIMUMS[activity]
    risk_floor = profile["risk_classification"] in {"high", "critical"} and activity != "discovery"
    required_fields = list(dict.fromkeys([*minimum["required_discovery_fields"], *profile["required_discovery_fields"]]))
    non_waivable_fields = list(minimum["required_discovery_fields"])
    conditional_discovery_fields = [field for field in required_fields if field not in non_waivable_fields]
    require_context = bool(minimum["require_context"] or profile["require_context"] or risk_floor)
    require_evidence = bool(minimum["require_evidence"] or profile["require_evidence"] or risk_floor)
    require_stack = bool(minimum["require_stack"] or (profile["require_stack"] and activity not in {"discovery", "local_read"}))
    deployment_applicable = activity == "deploy"
    starter_applicable = activity == "initialize"
    require_deployment = deployment_applicable
    require_starter = starter_applicable
    required_acceptance = bool(minimum["require_acceptance"] or risk_floor or profile.get("required_acceptance_refs"))
    minimum_report = {
        "required_discovery_fields": minimum["required_discovery_fields"],
        "non_waivable_discovery_fields": non_waivable_fields,
        "require_context": bool(minimum["require_context"] or risk_floor),
        "require_evidence": bool(minimum["require_evidence"] or risk_floor),
        "require_stack": bool(minimum["require_stack"]),
        "require_deployment": bool(minimum["require_deployment"]),
        "require_starter": bool(minimum["require_starter"]),
        "require_authorization": bool(minimum["require_authorization"]),
        "require_acceptance": bool(minimum["require_acceptance"] or risk_floor),
    }
    profile_additions = {
        "required_discovery_fields": conditional_discovery_fields,
        "require_context": bool(profile["require_context"] and not minimum_report["require_context"]),
        "require_evidence": bool(profile["require_evidence"] and not minimum_report["require_evidence"]),
        "require_stack": bool(profile["require_stack"] and not minimum_report["require_stack"] and activity not in {"discovery", "local_read"}),
        "required_acceptance_refs": profile.get("required_acceptance_refs", []),
    }
    conditional = {
        "deployment": {"applies_when": ["deploy"], "required": require_deployment},
        "starter": {"applies_when": ["initialize"], "required": require_starter},
        "scope_authorization": {"applies_when": sorted(_SENSITIVE_ACTIVITIES), "required": activity in _SENSITIVE_ACTIVITIES},
        "effective_platform_permission_review": {"applies_when": sorted(_EXTERNAL_ACTIVITIES), "required": activity in _EXTERNAL_ACTIVITIES},
        "high_critical_risk": {"applies_when": ["high", "critical"], "context_and_evidence_required": risk_floor},
    }
    not_applicable = []
    if not deployment_applicable:
        not_applicable.append("deployment")
    if not starter_applicable:
        not_applicable.append("starter")
    if activity in {"discovery", "local_read"}:
        not_applicable.append("approved_stack")
    return {
        "activity": activity,
        "risk_classification": profile["risk_classification"],
        "required_discovery_fields": required_fields,
        "non_waivable_discovery_fields": non_waivable_fields,
        "conditional_discovery_fields": conditional_discovery_fields,
        "require_context": require_context,
        "require_evidence": require_evidence,
        "require_stack": require_stack,
        "require_deployment": require_deployment,
        "require_starter": require_starter,
        "require_authorization": bool(minimum["require_authorization"]),
        "require_acceptance": required_acceptance,
        "required_acceptance_refs": profile.get("required_acceptance_refs", []),
        "minimum_python": max((3, 12), tuple(int(part) for part in profile["minimum_python"].split("."))),
        "policy_categories": {
            "minimum_mandatory": minimum_report,
            "profile_additions": profile_additions,
            "conditional": conditional,
            "not_applicable": sorted(set(not_applicable)),
        },
    }


def _profile_selector_checks(profile: dict[str, Any], project: dict[str, Any] | None, gate: str) -> list[dict[str, Any]]:
    if project is None:
        return [_check(f"{gate}-PROJECT-DIMENSIONS", gate, "FAIL", "project type, maturity and risk are unavailable")]
    result = []
    for profile_key, project_key in _DIMENSIONS.items():
        expected = profile[profile_key]
        actual = project.get(project_key)
        state = "PASS" if actual == expected else ("FAIL" if actual is not None else "NEEDS_REVIEW")
        result.append(_check(f"{gate}-PROFILE-{profile_key.upper()}", gate, state, f"profile expects {expected}; project records {actual!r}", evidence=["readiness profile", "project record"]))
    return result


def _discovery_gate(root: Path, discovery: Any, profile: dict[str, Any], controls: dict[str, Any], as_of: str) -> dict[str, Any]:
    report = analyze_discovery(
        discovery,
        controls["required_discovery_fields"],
        non_waivable_fields=controls["non_waivable_discovery_fields"],
    )
    checks = []
    if report["status"] == "INVALID":
        checks.append(_check("G0-DISCOVERY-SCHEMA", "G0", "FAIL", "Discovery brief does not satisfy Draft 2020-12 schema", evidence=report["errors"]))
        return _result("G0", checks, details={"discovery": report})
    checks.append(_check("G0-DISCOVERY-SCHEMA", "G0", "PASS", "Discovery brief satisfies Draft 2020-12 schema", evidence=["discovery-brief.schema.json"]))
    project = discovery.get("project") if isinstance(discovery, dict) else None
    checks.extend(_profile_selector_checks(profile, project, "G0"))
    for field in report["missing"]:
        checks.append(_check("G0-REQUIRED-" + field.upper().replace(".", "-"), "G0", "FAIL", f"required discovery field {field} is missing or empty", evidence=[field]))
    for exception in report["exceptions_requiring_review"]:
        non_waivable = exception["classification"] == "non_waivable"
        state = "FAIL" if non_waivable else "NEEDS_REVIEW"
        reason = (
            "not-applicable cannot waive a mandatory field for this activity"
            if non_waivable else
            "a profile-added conditional field was marked not applicable; independent review is required"
        )
        checks.append(_check(
            "G0-NOT-APPLICABLE-" + exception["field"].upper().replace(".", "-") + "-" + exception["decision_id"].upper(),
            "G0", state, reason,
            evidence=[exception["field"], exception["decision_id"], exception["evidence_reference"]],
            owner="architect/product_owner",
        ))
    for item in report["questions"]:
        if item["blocking"] and item["field"] not in report["missing"]:
            checks.append(_check("G0-OPEN-QUESTION-" + item["field"].upper().replace(".", "-"), "G0", "FAIL", item["question"], evidence=[item["field"]]))
        elif not item["blocking"]:
            checks.append(_check("G0-OPTIONAL-" + item["field"].upper().replace(".", "-"), "G0", "NOT_APPLICABLE", item["question"], applicable=False, evidence=[item["field"]]))
    for decision in discovery.get("decision_register", []):
        evidence_reference = decision.get("evidence_reference")
        if decision["status"] in {"approved", "not_applicable"}:
            if not evidence_reference:
                checks.append(_check("G0-DECISION-EVIDENCE-" + decision["id"].upper(), "G0", "FAIL", "approved or not-applicable decisions require a resolvable evidence reference", evidence=[decision["id"]]))
                continue
            try:
                safe_repo_path(root, evidence_reference, must_exist=True)
                state, reason = "PASS", "decision evidence reference resolves inside the authorized repository"
            except ContextError as exc:
                state, reason = "FAIL", str(exc)
            checks.append(_check("G0-DECISION-EVIDENCE-" + decision["id"].upper(), "G0", state, reason, evidence=[evidence_reference]))
    budget = discovery.get("budget", {})
    additional_budget = budget.get("additional_usd", 0)
    if additional_budget > 0:
        project_id = discovery.get("project", {}).get("id", "unknown")
        reference = budget.get("approval_reference", "")
        approval = validate_approval(root, reference, expected_action="budget.discovery.additional_usd", project_id=project_id, required_role="product_owner", required_scope=("budget:discovery",), expected_destination=f"project:{project_id}", expected_budget_usd=additional_budget, as_of=as_of)
        state = "NEEDS_REVIEW" if approval["status"] == "DECLARATION_VALID" else "FAIL"
        reason = "budget declaration matches scope and value; authenticity remains unverified" if state == "NEEDS_REVIEW" else approval.get("reason", "Discovery budget approval is invalid")
        checks.append(_check("G0-ADDITIONAL-BUDGET-APPROVAL", "G0", state, reason, evidence=[reference], owner="product_owner/architect"))
    else:
        checks.append(_check("G0-ADDITIONAL-BUDGET", "G0", "PASS", "no additional spend is requested", evidence=["Discovery budget"]))
    for conflict in report["contradictions"]:
        checks.append(_check("G0-CONTRADICTION-" + conflict["id"].upper(), "G0", "FAIL", conflict["description"], evidence=[conflict["id"]]))
    if not report["missing"] and not report["contradictions"] and not report["exceptions_requiring_review"]:
        checks.append(_check("G0-REQUIRED-INPUTS", "G0", "PASS", "activity minimums and profile-required Discovery fields are represented", evidence=[profile["profile_id"]]))
    return _result("G0", checks, details={"discovery": report, "profile_id": profile["profile_id"]})


def _manifest_gate(
    root: Path,
    manifest: Any,
    discovery: Any,
    profile: dict[str, Any],
    controls: dict[str, Any],
    as_of: str,
    inspector: GitInspector,
    snapshot: GitSnapshot,
    trust_policy_path: Path | None = None,
    approval_request: dict[str, Any] | None = None,
) -> dict[str, Any]:
    checks: list[dict[str, Any]] = []
    if manifest is None:
        return _result("G1", [_check("G1-MANIFEST", "G1", "FAIL", "a project manifest is required")])
    report = validate_manifest(root, manifest, as_of=as_of, trust_policy_path=trust_policy_path, approval_request=approval_request)
    if report["status"] != "VALID":
        checks.append(_check("G1-MANIFEST-VALID", "G1", "FAIL", "manifest structural or semantic validation failed", evidence=report.get("errors", []) + report.get("semantic_errors", [])))
        return _result("G1", checks, details={"manifest": report})
    checks.append(_check("G1-MANIFEST-VALID", "G1", "PASS", "trusted SpecForge Project Manifest schema and semantic references are valid", evidence=[report["schema"], report.get("schema_sha256", "")]))
    project = manifest["project"]
    checks.extend(_profile_selector_checks(profile, project, "G1"))
    if project["state"] in {"blocked", "archived"}:
        checks.append(_check("G1-PROJECT-STATE", "G1", "FAIL", f"project state {project['state']} does not permit readiness for this work", evidence=["manifest.project.state"]))
    else:
        checks.append(_check("G1-PROJECT-STATE", "G1", "PASS", f"project state {project['state']} can be evaluated against activity-specific gates", evidence=["manifest.project.state"]))
    if not isinstance(discovery, dict):
        checks.append(_check("G1-DISCOVERY-CONSISTENCY", "G1", "FAIL", "Discovery brief is required to compare project identity and risk"))
    else:
        discovered = discovery.get("project", {})
        keys = (("id", "id"), ("type", "type"), ("maturity", "maturity"), ("risk_classification", "risk_classification"), ("visibility", "visibility"))
        mismatches = [f"{left}={discovered.get(left)!r}, manifest {right}={project.get(right)!r}" for left, right in keys if discovered.get(left) is not None and discovered.get(left) != project.get(right)]
        checks.append(_check("G1-DISCOVERY-CONSISTENCY", "G1", "FAIL" if mismatches else "PASS", "; ".join(mismatches) if mismatches else "shared identity, type, maturity, risk and visibility agree", evidence=["discovery brief", "canonical manifest"]))
        selection_states = {
            "manifest.stack": {"unknown": "undecided", "not_applicable": "undecided", "proposed": "proposed", "approved": "approved"},
            "manifest.deployment": {"unknown": "undecided", "not_applicable": "undecided", "proposed": "proposed", "approved": "approved"},
            "manifest.starter": {"unknown": "undecided", "not_applicable": "undecided", "none": "none", "proposed": "candidate", "approved": "approved"},
        }
        by_subject = {item["subject_ref"]: item["status"] for item in discovery.get("decision_register", [])}
        for subject, states in selection_states.items():
            if subject in by_subject:
                section = subject.split(".")[1]
                observed = manifest[section]["status"]
                expected = states[by_subject[subject]]
                state = "PASS" if observed == expected else "FAIL"
                checks.append(_check("G1-DECISION-" + section.upper(), "G1", state, f"Discovery records {by_subject[subject]} for {subject}; manifest records {observed}", evidence=[subject, "manifest"]))

    profile_state = "PASS" if manifest.get("readiness_profile") == profile["profile_id"] else "FAIL"
    checks.append(_check("G1-PROFILE-REFERENCE", "G1", profile_state, f"manifest readiness_profile is {manifest.get('readiness_profile')!r}; evaluated profile is {profile['profile_id']!r}", evidence=["manifest.readiness_profile", "readiness profile"]))

    stack = manifest["stack"]
    if controls["require_stack"]:
        checks.append(_check("G1-STACK", "G1", "PASS" if stack["status"] == "approved" else "FAIL", f"stack selection status is {stack['status']}; this activity/risk requires an approved technical decision", evidence=["manifest.stack"]))
    else:
        checks.append(_check("G1-STACK", "G1", "NOT_APPLICABLE", "an approved stack is not a minimum for this activity and was not added by its profile", applicable=False, evidence=["readiness policy"]))

    deployment = manifest["deployment"]
    if controls["require_deployment"]:
        destination = profile.get("operation_destination")
        valid_deployment = deployment["status"] == "approved" and bool(deployment.get("target")) and (not destination or deployment.get("target") == destination)
        reason = "deployment decision, target and operation destination are approved" if valid_deployment else "deploy activity requires an approved target matching its declared destination"
        checks.append(_check("G1-DEPLOYMENT", "G1", "PASS" if valid_deployment else "FAIL", reason, evidence=["manifest.deployment", "readiness profile"]))
    else:
        checks.append(_check("G1-DEPLOYMENT", "G1", "NOT_APPLICABLE", "deployment does not apply to this activity", applicable=False, evidence=["readiness policy"]))

    starter = manifest["starter"]
    if controls["require_starter"]:
        if starter["status"] == "approved":
            starter_ok, starter_reason = True, "approved external starter is recorded"
        elif starter["status"] == "none":
            decision = next((item for item in discovery.get("decision_register", []) if item.get("subject_ref") == "manifest.starter" and item.get("status") == "none"), {}) if isinstance(discovery, dict) else {}
            approval = next((item for item in report["approval_evidence"] if item.get("reference") == starter.get("approval_reference")), {})
            approval_status = approval.get("status")
            approval_applicable = approval_status == "VERIFIED_VALID" or (
                approval_status == "DECLARATION_VALID" and approval.get("declarative_scope_eligible") is True
            )
            starter_ok = bool(starter.get("none_reason", "").strip()) and decision.get("evidence_reference") == starter.get("approval_reference") and approval_applicable
            starter_reason = "no external starter is an explicit, scoped Product Owner decision; feature/security requirements still apply" if starter_ok and approval_status == "VERIFIED_VALID" else "no external starter is an explicit declaration, but actor authenticity remains unverified; this does not waive feature/security requirements" if starter_ok else "no-starter choice needs matching Discovery evidence and a valid scoped approval"
        else:
            starter_ok, starter_reason = False, "initialization requires an approved starter or an explicit approved no-external-starter decision"
        checks.append(_check("G1-STARTER", "G1", "PASS" if starter_ok else "FAIL", starter_reason, evidence=["manifest.starter", starter.get("approval_reference", "")]))
    else:
        checks.append(_check("G1-STARTER", "G1", "NOT_APPLICABLE", "starter does not apply to this activity", applicable=False, evidence=["readiness policy"]))

    approved_evidence = report["approval_evidence"]
    if approved_evidence:
        statuses = {item.get("status") for item in approved_evidence}
        all_verified = all(item.get("status") == "VERIFIED_VALID" for item in approved_evidence)
        all_policy_declarations = all(
            item.get("status") == "VERIFIED_VALID"
            or (item.get("status") == "DECLARATION_VALID" and item.get("declarative_scope_eligible") is True)
            for item in approved_evidence
        )
        approval_status = "PASS" if all_verified or all_policy_declarations else "FAIL" if "BLOCKED" in statuses else "NEEDS_REVIEW"
        reason = "all relied-on approvals have valid signatures and trusted scope" if all_verified else "declarative approvals are explicitly scoped under the canonical proportional-assurance policy; authenticity is unverified" if approval_status == "PASS" else "one or more approvals are invalid or outside their signed scope" if approval_status == "FAIL" else "declarations are unauthenticated; authenticity is unverified or they do not opt into the applicable canonical assurance scope"
        checks.append(_check("G1-APPROVAL-DECLARATIONS", "G1", approval_status, reason, evidence=[item.get("reference", "") for item in approved_evidence], owner="architect/product_owner"))
    else:
        checks.append(_check("G1-APPROVAL-DECLARATIONS", "G1", "PASS", "no approval-dependent manifest selection or additional budget is being relied on", evidence=["manifest"]))
    return _result("G1", checks, details={"manifest": report, "project_id": project["id"], "profile_id": profile["profile_id"]})


def _acceptance_check(
    root: Path,
    profile: dict[str, Any],
    controls: dict[str, Any],
    acceptance_catalog: Any,
    snapshot: GitSnapshot,
    inspector: GitInspector,
    project_id: str | None,
) -> tuple[dict[str, Any], dict[str, Any] | None]:
    required_ids = controls["required_acceptance_refs"]
    if not controls["require_acceptance"] and not required_ids:
        return _check("G2-ACCEPTANCE-CRITERIA", "G2", "NOT_APPLICABLE", "no acceptance reference applies to this activity/risk", applicable=False, evidence=["readiness policy"]), None
    if not required_ids:
        return _check("G2-ACCEPTANCE-CRITERIA", "G2", "FAIL", "minimum readiness requires at least one explicit acceptance criterion ID", evidence=["readiness profile"]), None
    if acceptance_catalog is None:
        return _check("G2-ACCEPTANCE-CRITERIA", "G2", "FAIL", "required criterion IDs need a project-owned, identity-bound acceptance catalog", evidence=required_ids), None
    if not project_id:
        return _check("G2-ACCEPTANCE-CRITERIA", "G2", "FAIL", "the evaluated project identity is unavailable"), None
    report = validate_acceptance_catalog(
        root,
        acceptance_catalog,
        required_ids,
        project_id=project_id,
        repository_identity=snapshot.repository_identity,
        inspector=inspector,
        snapshot=snapshot,
    )
    status = {"READY": "PASS", "NEEDS_REVIEW": "NEEDS_REVIEW", "BLOCKED": "FAIL"}.get(report["status"], "FAIL")
    reason = "exact criterion IDs, project identity and digest-bound evidence resolve; applicability and criterion satisfaction are not independently assessed" if status == "PASS" else "acceptance catalog identity, applicability or evidence requires review"
    check = _check("G2-ACCEPTANCE-CRITERIA", "G2", status, reason, evidence=required_ids, owner="implementer/architect")
    return check, report


def _acceptance_evidence_observations(report: dict[str, Any], catalog: Any) -> dict[str, Any]:
    declared_by_criterion = {}
    if isinstance(catalog, dict) and isinstance(catalog.get("criteria"), list):
        declared_by_criterion = {
            item.get("id"): item.get("evidence", [])
            for item in catalog["criteria"] if isinstance(item, dict)
        }
    criteria = []
    for item in report.get("criteria", []):
        observed_evidence = []
        declared_refs = declared_by_criterion.get(item.get("id"), [])
        for ref in item.get("evidence", []):
            declared = next((candidate for candidate in declared_refs if candidate.get("path") == ref.get("path")), {})
            observed_evidence.append({
                "path": ref.get("path"),
                "declared_sha256": declared.get("sha256"),
                "observed_sha256": ref.get("sha256"),
                "source_sha256": ref.get("source_sha256"),
                "source_commit": ref.get("source_commit"),
                "validation_status": ref.get("status", item.get("status")),
            })
        criteria.append({"criterion_id": item.get("id"), "status": item.get("status"), "evidence": observed_evidence})
    return {"status": report.get("status", "BLOCKED"), "criteria": criteria}


def _readiness_gate(
    root: Path,
    manifest: Any,
    discovery: Any,
    profile: dict[str, Any],
    controls: dict[str, Any],
    gate: str,
    evidence: Any,
    acceptance_catalog: Any,
    as_of: str,
    inspector: GitInspector,
    snapshot: GitSnapshot,
    trust_policy_path: Path | None = None,
    approval_request: dict[str, Any] | None = None,
    permission_request: dict[str, Any] | None = None,
) -> dict[str, Any]:
    g0 = _discovery_gate(root, discovery, profile, controls, as_of)
    g1 = _manifest_gate(root, manifest, discovery, profile, controls, as_of, inspector, snapshot, trust_policy_path, approval_request)
    evidence_observations: dict[str, Any] = {
        "context": {"status": "NOT_APPLICABLE", "context_commit": None, "checkpoint_id": None, "references": []},
        "declared_references": {"status": "NOT_PROVIDED", "repository_identity": snapshot.repository_identity, "commit": snapshot.commit, "references": []},
        "acceptance_criteria": {"status": "NOT_APPLICABLE", "criteria": []},
    }
    checks = [
        _check("G2-PREREQUISITE-G0", "G2", "PASS" if g0["status"] == "READY" else "FAIL", f"G0 result is {g0['status']}", evidence=["G0"]),
        _check("G2-PREREQUISITE-G1", "G2", "PASS" if g1["status"] == "READY" else ("NEEDS_REVIEW" if g1["status"] == "NEEDS_REVIEW" else "FAIL"), f"G1 result is {g1['status']}", evidence=["G1"]),
    ]
    minimum = controls["minimum_python"]
    runtime = sys.version_info[:2]
    minimum_text = f"{minimum[0]}.{minimum[1]}"
    checks.append(_check("G2-RUNTIME", "G2", "PASS" if runtime >= minimum else "FAIL", f"Python runtime is {runtime[0]}.{runtime[1]}; effective policy requires {minimum_text}+", evidence=["Python runtime", "readiness policy"]))

    project_id = manifest.get("project", {}).get("id") if isinstance(manifest, dict) else None
    if project_id is None and isinstance(discovery, dict):
        project_id = discovery.get("project", {}).get("id")
    acceptance_check, acceptance_report = _acceptance_check(root, profile, controls, acceptance_catalog, snapshot, inspector, project_id)
    checks.append(acceptance_check)
    if acceptance_report is not None:
        evidence_observations["acceptance_criteria"] = _acceptance_evidence_observations(acceptance_report, acceptance_catalog)

    activity = controls["activity"]
    if activity in _EXTERNAL_ACTIVITIES:
        from specforge.approval_engine import _github_slug, inspect_permission
        development_operation = permission_request.get("operation") if activity == "publish" and isinstance(permission_request, dict) else None
        is_development_attempt = development_operation in {"git.push", "pull_request.create"}
        if activity == "deploy":
            observation = None
            permission_state = "NEEDS_REVIEW"
            permission_reason = "no deployment-provider permission adapter is implemented; GitHub repository access cannot prove deployment permission"
        elif not isinstance(permission_request, dict):
            observation = None
            permission_state = "NEEDS_REVIEW"
            permission_reason = f"a read-only permission request for {activity} was not supplied"
        elif permission_request.get("adapter") != "github" or permission_request.get("project_id") != project_id or permission_request.get("repository_identity") != snapshot.repository_identity:
            observation = None
            permission_state = "FAIL"
            permission_reason = "GitHub permission request is not bound to the evaluated project and repository"
        elif _github_slug(snapshot.repository_identity) is None:
            observation = None
            permission_state = "NEEDS_REVIEW"
            permission_reason = "the repository has no observable GitHub remote to bind the requested resource to"
        elif permission_request.get("resource", "").casefold() != _github_slug(snapshot.repository_identity):
            observation = None
            permission_state = "FAIL"
            permission_reason = "GitHub permission request resource differs from the evaluated repository remote"
        else:
            expected_operation = development_operation if is_development_attempt else {"deploy": "operation.deploy", "publish": "operation.publish", "merge": "operation.merge"}[activity]
            if permission_request.get("operation") != expected_operation:
                observation = None
                permission_state = "FAIL"
                permission_reason = "permission request operation does not match the readiness activity"
            else:
                observation = inspect_permission(root, permission_request)
                if is_development_attempt and permission_request.get("branch") != snapshot.branch:
                    observation = {**observation, "status": "BLOCKED", "effective_permission": "unknown", "limitations": [*observation.get("limitations", []), "development publication target branch differs from the checked-out branch"]}
                pre_execution_github = permission_request.get("adapter") == "github" and observation.get("evidence_stage") == "PRE_EXECUTION"
                exact_observation = observation.get("status") == "OBSERVED" and observation.get("effective_permission") == "allowed"
                if exact_observation and not pre_execution_github:
                    permission_state = "PASS"
                elif observation.get("status") in {"DENIED", "BLOCKED"}:
                    permission_state = "FAIL"
                else:
                    permission_state = "NEEDS_REVIEW"
                permission_reason = f"read-only permission observation reports {observation.get('status')} / {observation.get('effective_permission')} at {observation.get('evidence_stage', 'unspecified')}"
        checks.append(_check("G2-EFFECTIVE-PERMISSION", "G2", permission_state, permission_reason, evidence=["operation-scoped permission observation"], owner="product_owner/platform"))
        if observation is not None:
            evidence_observations["effective_permission"] = observation
        reference = profile.get("authorization_reference")
        if not reference:
            checks.append(_check("G2-OPERATION-AUTHORIZATION", "G2", "FAIL", f"{activity} requires a separately recorded authorization declaration", owner="product_owner"))
        else:
            requested_operation = development_operation if is_development_attempt else f"operation.{activity}"
            required_scope = [f"activity:{activity}"]
            destination = profile.get("operation_destination")
            request_for_approval = approval_request
            if is_development_attempt:
                branch = permission_request.get("branch") if isinstance(permission_request, dict) else None
                draft = permission_request.get("draft") if isinstance(permission_request, dict) else None
                allowed_branch, branch_reason = development_attempt_eligibility(development_operation, branch, draft=draft)
                slug = _github_slug(snapshot.repository_identity) if isinstance(snapshot.repository_identity, str) else None
                login = observation.get("authenticated_identity") if isinstance(observation, dict) else None
                general_permission = observation.get("general_permission") if isinstance(observation, dict) else None
                observed_executor = f"github:{login}" if isinstance(login, str) else None
                destination = f"github:{slug}#refs/heads/{branch}" if slug and isinstance(branch, str) else None
                required_scope.extend([f"operation:{development_operation}", f"repository:{slug}" if slug else "repository:unverified", f"branch:{branch}" if isinstance(branch, str) else "branch:unverified", f"executor:{observed_executor}" if observed_executor else "executor:unverified"])
                if development_operation == "pull_request.create":
                    required_scope.append("pull_request:draft")
                if isinstance(approval_request, dict):
                    request_for_approval = {**approval_request, "operation": development_operation, "branch": branch, "target": destination}
                    if observed_executor is not None and request_for_approval.get("executor") != observed_executor:
                        request_for_approval["executor"] = "mismatch"
            authorization = validate_approval(
                root,
                reference,
                expected_action=requested_operation,
                project_id=project_id or "unknown",
                required_role="product_owner",
                required_scope=tuple(required_scope),
                expected_destination=destination,
                as_of=as_of,
                trust_policy_path=trust_policy_path,
                request=request_for_approval,
            )
            signed_valid = authorization["status"] == "VERIFIED_VALID"
            declared_valid = authorization["status"] == "DECLARATION_VALID" and authorization.get("declarative_scope_eligible") is True
            state = "PASS" if signed_valid or declared_valid else "NEEDS_REVIEW" if authorization["status"] in {"DECLARATION_VALID", "NEEDS_REVIEW"} else "FAIL"
            reason = "verified signature, exact scope and current validity match the operation request" if signed_valid else "explicit declarative authorization is covered by canonical assurance policy; authenticity remains unverified" if declared_valid else authorization.get("reason", "operation authorization declaration is invalid")
            checks.append(_check("G2-OPERATION-AUTHORIZATION", "G2", state, reason, evidence=[reference], owner="product_owner/architect"))
            if is_development_attempt:
                provider_prechecks = (
                    isinstance(observation, dict)
                    and observation.get("status") not in {"DENIED", "BLOCKED", "UNKNOWN"}
                    and observation.get("effective_permission") == "unknown"
                    and observation.get("authenticated_identity") is not None
                    and observation.get("general_permission") in {"admin", "maintain", "push"}
                    and permission_request.get("expected_identity") == observation.get("authenticated_identity")
                )
                destination_matches_profile = profile.get("operation_destination") == destination
                attempt_allowed = bool(allowed_branch and destination_matches_profile and provider_prechecks and (signed_valid or declared_valid))
                attempt_status = "AUTHORIZED_TO_ATTEMPT" if attempt_allowed else "NOT_AUTHORIZED"
                attempt_reason = "explicitly scoped development operation may be attempted; provider remains authoritative and post-attempt evidence is required" if attempt_allowed else branch_reason if not allowed_branch else "profile destination, authorization, authenticated identity or observable repository role is incomplete"
                evidence_observations["operation_attempt"] = {
                    "status": attempt_status,
                    "operation": development_operation,
                    "branch": branch,
                    "draft": draft is True if development_operation == "pull_request.create" else None,
                    "destination": destination,
                    "authorization_basis": authorization.get("authorization_basis", "NONE"),
                    "effective_permission": observation.get("effective_permission", "unknown") if isinstance(observation, dict) else "unknown",
                    "provider_outcome": "NOT_ATTEMPTED",
                    "post_attempt_verification_required": True,
                    "permission_granted": False,
                    "reason": attempt_reason,
                }
                checks.append(_check("G2-DEVELOPMENT-ATTEMPT", "G2", "PASS" if attempt_allowed else "NEEDS_REVIEW", attempt_reason, evidence=[reference, "GitHub identity and repository-role observation", "canonical assurance policy"], owner="product_owner/executor"))
    elif activity in _IMPLEMENTATION_ACTIVITIES:
        reference = profile.get("authorization_reference")
        if not reference:
            checks.append(_check("G2-SCOPE-AUTHORIZATION", "G2", "FAIL", "implementation/initialization requires a scope authorization reference", owner="product_owner"))
        else:
            action = "scope.local_implementation" if activity == "implementation" else "scope.local_initialization"
            authorization = validate_approval(root, reference, expected_action=action, project_id=project_id or "unknown", required_role="product_owner", required_scope=(f"activity:{activity}",), expected_destination="repository-root", as_of=as_of, trust_policy_path=trust_policy_path, request=approval_request)
            signed_valid = authorization["status"] == "VERIFIED_VALID"
            declared_valid = authorization["status"] == "DECLARATION_VALID" and authorization.get("declarative_scope_eligible") is True
            state = "PASS" if signed_valid or declared_valid else "NEEDS_REVIEW" if authorization["status"] in {"DECLARATION_VALID", "NEEDS_REVIEW"} else "FAIL"
            reason = "verified signature and delegated scope match the local activity" if signed_valid else "explicit declarative authorization covers the canonical routine-local operation set; authenticity remains unverified" if declared_valid else authorization.get("reason", "scope authorization declaration is invalid or does not opt into the canonical policy")
            checks.append(_check("G2-SCOPE-AUTHORIZATION", "G2", state, reason, evidence=[reference], owner="architect/product_owner"))
        from specforge.approval_engine import inspect_permission
        expected_operations = {"implementation": {"implementation.write", "filesystem.write"}, "initialization": {"bootstrap.apply", "filesystem.write"}}
        if not isinstance(permission_request, dict):
            observation = None
            permission_state = "NEEDS_REVIEW"
            permission_reason = "a current read-only filesystem permission observation for the local target was not supplied"
        elif permission_request.get("adapter") != "filesystem" or permission_request.get("project_id") != project_id or permission_request.get("repository_identity") != snapshot.repository_identity or permission_request.get("operation") not in expected_operations.get(activity, set()) or permission_request.get("resource") != ".":
            observation = None
            permission_state = "FAIL"
            permission_reason = "filesystem permission request must match the evaluated project, local activity and repository root"
        else:
            observation = inspect_permission(root, permission_request)
            permission_state = "PASS" if observation.get("status") == "OBSERVED" and observation.get("effective_permission") == "allowed" else "FAIL" if observation.get("status") in {"DENIED", "BLOCKED"} else "NEEDS_REVIEW"
            permission_reason = f"read-only filesystem observation reports {observation.get('status')} / {observation.get('effective_permission')} for the requested path"
        checks.append(_check("G2-EFFECTIVE-PERMISSION", "G2", permission_state, permission_reason, evidence=["project-scoped filesystem permission observation"], owner="executor/host"))
        if observation is not None:
            evidence_observations["effective_permission"] = observation
        has_scope = isinstance(discovery, dict) and bool(discovery.get("scope", {}).get("mvp")) and "scope.exclusions" in controls["required_discovery_fields"]
        checks.append(_check("G2-AUTHORIZED-SCOPE", "G2", "PASS" if has_scope else "FAIL", "implementation scope and exclusions are explicitly recorded" if has_scope else "implementation requires explicit MVP scope and exclusions", evidence=["discovery.scope.mvp", "discovery.scope.exclusions"]))
        stack_approved = isinstance(manifest, dict) and manifest.get("stack", {}).get("status") == "approved"
        checks.append(_check("G2-TECHNICAL-DECISIONS", "G2", "PASS" if stack_approved else "FAIL", "an approved stack decision is recorded" if stack_approved else "implementation/initialization requires the applicable technical stack decision", evidence=["manifest.stack"]))
    else:
        checks.append(_check("G2-ACTIVITY-AUTHORIZATION", "G2", "NOT_APPLICABLE", "this local read-only activity performs no sensitive or external operation", applicable=False, evidence=["readiness policy"]))

    if controls["require_context"]:
        try:
            context = restore_context(root)
            context_status = context.get("status")
        except (ContextError, GitInspectionError, OSError, ValueError, TypeError) as exc:
            context = {"status": "BLOCKED", "error": exc.__class__.__name__}
            context_status = "BLOCKED"
        recovered = context.get("recovered_context") if isinstance(context, dict) else None
        checkpoint = context.get("checkpoint") if isinstance(context, dict) else None
        context_refs = []
        if isinstance(recovered, dict):
            for reference in recovered.get("references", []):
                path = reference.get("path")
                observed = None
                ref_status = "UNAVAILABLE"
                try:
                    target = safe_repo_path(root, path, must_exist=True)
                    observed = hashlib.sha256(target.read_bytes()).hexdigest()
                    ref_status = "MATCH" if observed == reference.get("sha256") else "MISMATCH"
                except (ContextError, OSError, TypeError):
                    pass
                context_refs.append({
                    "path": path,
                    "declared_sha256": reference.get("sha256"),
                    "observed_sha256": observed,
                    "purpose": reference.get("purpose"),
                    "validation_status": ref_status,
                })
        evidence_observations["context"] = {
            "status": context_status,
            "repository_identity": context.get("repository_identity") if isinstance(context, dict) else None,
            "context_commit": checkpoint.get("context_commit") if isinstance(checkpoint, dict) else None,
            "checkpoint_id": checkpoint.get("id") if isinstance(checkpoint, dict) else None,
            "references": context_refs,
        }
        map_status = {"READY": "PASS", "NEEDS_REVIEW": "NEEDS_REVIEW", "STALE": "FAIL", "BLOCKED": "FAIL"}
        checks.append(_check("G2-CURRENT-CONTEXT", "G2", map_status.get(context_status, "NEEDS_REVIEW"), f"Context Engine restore reports {context_status}", evidence=[".specforge/context/current.json", ".specforge/context/checkpoints/"]))
    else:
        checks.append(_check("G2-CURRENT-CONTEXT", "G2", "NOT_APPLICABLE", "profile and activity minimums do not require persisted context", applicable=False, evidence=["readiness policy"]))

    if controls["require_evidence"]:
        if not isinstance(evidence, list) or not evidence:
            checks.append(_check("G2-REFERENCED-EVIDENCE", "G2", "FAIL", "activity/risk minimum requires digest-bound evidence references"))
        else:
            evidence_report = validate_references(root, evidence, inspector=inspector, snapshot=snapshot)
            evidence_status = {"READY": "PASS", "NEEDS_REVIEW": "NEEDS_REVIEW", "STALE": "FAIL", "BLOCKED": "FAIL"}.get(evidence_report["status"], "NEEDS_REVIEW")
            refs = [item.get("path", "") for item in evidence if isinstance(item, dict)]
            checks.append(_check("G2-REFERENCED-EVIDENCE", "G2", evidence_status, f"reference audit reports {evidence_report['status']}", evidence=refs))
            evidence_observations["declared_references"] = _observed_reference_report(evidence_report, evidence)
    elif isinstance(evidence, list) and evidence:
        evidence_report = validate_references(root, evidence, inspector=inspector, snapshot=snapshot)
        evidence_status = {"READY": "PASS", "NEEDS_REVIEW": "NEEDS_REVIEW", "STALE": "FAIL", "BLOCKED": "FAIL"}.get(evidence_report["status"], "NEEDS_REVIEW")
        checks.append(_check("G2-OPTIONAL-EVIDENCE", "G2", evidence_status, f"additional profile evidence audit reports {evidence_report['status']}", evidence=[item.get("path", "") for item in evidence if isinstance(item, dict)]))
        evidence_observations["declared_references"] = _observed_reference_report(evidence_report, evidence)
    else:
        checks.append(_check("G2-REFERENCED-EVIDENCE", "G2", "NOT_APPLICABLE", "profile and activity minimums do not require additional evidence references", applicable=False, evidence=["readiness policy"]))

    return _result("G2", checks, details={"prerequisites": {"G0": g0["status"], "G1": g1["status"]}, "profile_id": profile["profile_id"], "activity": activity, "acceptance_catalog": acceptance_report, "evidence_observations": evidence_observations})


def _observed_reference_report(report: dict[str, Any], declarations: list[Any]) -> dict[str, Any]:
    observed = report.get("references", [])
    references = []
    for index, item in enumerate(observed):
        declared = declarations[index] if index < len(declarations) and isinstance(declarations[index], dict) else {}
        references.append({
            "path": item.get("path"),
            "purpose": item.get("purpose"),
            "declared_sha256": declared.get("sha256"),
            "observed_sha256": item.get("sha256"),
            "source_sha256": item.get("source_sha256"),
            "source_commit": item.get("source_commit", declared.get("source_commit")),
            "validation_status": item.get("status"),
            "reason": item.get("reason"),
        })
    return {
        "status": report.get("status", "BLOCKED"),
        "repository_identity": report.get("repository_identity"),
        "commit": report.get("commit"),
        "references": references,
    }


def _g3_close_gate(root: Path, bundle: Any, stage: str, as_of: str) -> dict[str, Any]:
    """Evaluate sprint close readiness without authorizing close or merge."""
    from specforge.progress import calculate_progress
    from specforge.spec_engine import audit_traceability
    from specforge.sprint_engine import validate_sprint_plan

    if stage not in {"pre_close", "final_close"}:
        return _result("G3", [_check("G3-STAGE", "G3", "FAIL", "stage must be pre_close or final_close")], details={"implemented": True, "close_authorized": False, "merge_authorized": False})
    if not isinstance(bundle, dict) or not isinstance(bundle.get("sprint_plan"), dict):
        return _result("G3", [_check("G3-BUNDLE", "G3", "FAIL", "G3 requires an evaluation bundle with an approved sprint plan")], details={"implemented": True, "close_authorized": False, "merge_authorized": False})
    plan = bundle["sprint_plan"]
    plan_report = validate_sprint_plan(root, plan, approval_check=True, as_of=as_of)
    trace = audit_traceability(root, bundle, as_of=as_of)
    progress = calculate_progress(root, bundle, scope_revisions=bundle.get("scope_revisions", []), as_of=as_of)
    checks: list[dict[str, Any]] = []
    plan_ok = plan_report["status"] == "VALID"
    checks.append(_check("G3-APPROVED-SCOPE", "G3", "PASS" if plan_ok else "FAIL", "approved sprint scope, weights and dependencies are valid" if plan_ok else "sprint plan or scope approval is invalid", evidence=[plan.get("approval_reference", "sprint plan")]))
    trace_ok = trace.get("status") == "READY"
    checks.append(_check("G3-TRACEABILITY", "G3", "PASS" if trace_ok else ("NEEDS_REVIEW" if trace.get("status") == "NEEDS_REVIEW" else "FAIL"), f"traceability audit reports {trace.get('status')}", evidence=["REQ→SPEC→AC→TASK→TEST→EVD→REVIEW"]))
    accepted = progress.get("progress", {}).get("accepted", {}) if isinstance(progress, dict) else {}
    accepted_pct = accepted.get("percent")
    task_rows = progress.get("tasks", []) if isinstance(progress, dict) else []
    required_tasks = [row for row in task_rows if row.get("required_for_closure", True)]
    unaccepted = [row.get("task_id") for row in required_tasks if row.get("accepted") is not True]
    acceptance_ok = progress.get("status") == "CALCULATED" and not unaccepted
    checks.append(_check("G3-INDEPENDENT-ACCEPTANCE", "G3", "PASS" if acceptance_ok else "FAIL", f"{len(unaccepted)} closure-required task(s) lack exact current criterion/evidence/review acceptance; displayed effort is {accepted_pct if accepted_pct is not None else 'unknown'}%", evidence=unaccepted or ["exact task, criterion, evidence and review revisions"]))
    history = trace.get("transition_history", {}) if isinstance(trace, dict) else {}
    sprint_state = history.get("states", {}).get(f"sprint:{plan['sprint']['id']}")
    allowed_states = {"active", "review", "accepted"} if stage == "pre_close" else {"accepted"}
    state_ok = trace.get("status") == "READY" and sprint_state in allowed_states
    checks.append(_check("G3-SPRINT-STATE", "G3", "PASS" if state_ok else "FAIL", f"effective sprint state is {sprint_state or 'unknown'}; {stage} requires one of {sorted(allowed_states)}", evidence=["canonical transition history"]))
    scope_ok = trace.get("scope_resolution", {}).get("status") == "VALID" and plan_report.get("status") == "VALID"
    checks.append(_check("G3-EFFECTIVE-SCOPE", "G3", "PASS" if scope_ok else "FAIL", "one approved, ordered effective scope revision is in force" if scope_ok else "effective scope chain is not verified", evidence=[plan.get("scope_revision", "scope revision")]))
    resources = trace.get("resource_results", []) if isinstance(trace, dict) else []
    resources_ok = all(item.get("status") == "VALID" for item in resources if isinstance(item, dict))
    checks.append(_check("G3-RESOURCE-LIMITS", "G3", "PASS" if resources_ok else "NEEDS_REVIEW", "applicable resource records satisfy their linked plans and limits" if resources_ok else "one or more applicable resource limits or consumptions require review", evidence=[item.get("id", "resource") for item in resources if isinstance(item, dict)] or ["no resource execution records declared"]))
    canceled_required = [
        task["task_id"] for task in progress.get("tasks", [])
        if task.get("required_for_closure") and task.get("canceled_in_current_scope")
    ]
    checks.append(_check("G3-CLOSURE-SCOPE", "G3", "PASS" if not canceled_required else "FAIL", "no closure-required task is excluded by an approved scope revision" if not canceled_required else "closure-required tasks were cancelled and remain in the denominator", evidence=canceled_required or [plan["scope_revision"]]))
    try:
        from specforge.context.audit import audit_context
        context = audit_context(root)
        context_status = context.get("status")
    except (ContextError, GitInspectionError, OSError, ValueError, TypeError):
        context_status = "BLOCKED"
    checks.append(_check("G3-CONTEXT-CONTINUITY", "G3", "PASS" if context_status == "READY" else "FAIL", f"Context Engine restore reports {context_status}", evidence=["current checkpoint", "linked references"]))
    if stage == "final_close" and plan.get("integration_policy") in {"pull_request", "squash_merge"}:
        integration = bundle.get("integration")
        verified = False
        evidence_path = None
        if isinstance(integration, dict) and integration.get("status") == "verified" and isinstance(integration.get("evidence_reference"), dict):
            reference = integration["evidence_reference"]
            evidence_path = reference.get("path")
            observed = validate_references(root, [{**reference, "purpose": "post-integration evidence"}])
            try:
                target = safe_repo_path(root, evidence_path, must_exist=True)
                import json
                content = json.loads(target.read_text(encoding="utf-8"))
                verified = bool(integration.get("commit")) and observed.get("status") == "READY" and content.get("project") == bundle.get("project") and content.get("sprint_id") == plan.get("sprint", {}).get("id") and content.get("policy") == plan.get("integration_policy") and content.get("integrated_commit") == integration.get("commit") and GitInspector(root).is_ancestor(integration.get("commit"), GitInspector(root).inspect().commit) is True
            except (ContextError, OSError, ValueError, AttributeError, TypeError):
                verified = False
        checks.append(_check("G3-POST-INTEGRATION", "G3", "PASS" if verified else "FAIL", "post-integration evidence matches project, sprint, policy, integrated commit and current ancestry" if verified else "post-integration evidence must identify this project, sprint, policy and integrated commit with verified hashes", evidence=[evidence_path] if evidence_path else ["integration evidence"], owner="implementer/reviewer"))
    if stage == "final_close":
        handoff_id = bundle.get("context", {}).get("handoff_id") if isinstance(bundle.get("context"), dict) else None
        handoff_status = "BLOCKED"
        if isinstance(handoff_id, str):
            try:
                from specforge.context.store import ContextStore
                audit = audit_context(root)
                active = [item for item in audit.get("handoffs", {}).get("active", []) if item.get("id") == handoff_id and item.get("status") == "VALID"]
                handoff = ContextStore(root).read_handoff(handoff_id)
                no_implicit_grant = "permission_grant" not in handoff or handoff.get("permission_grant") is False
                handoff_status = "VALID" if audit.get("status") == "READY" and active and no_implicit_grant else "STALE"
            except (ContextError, OSError, ValueError):
                pass
        handoff_reason = (
            "full Context Engine audit verifies handoff integrity, active checkpoint relation, branch/commit context and no permission grant"
            if handoff_status == "VALID"
            else "handoff is missing, invalid or does not reference the checkpoint selected by the current pointer"
        )
        checks.append(_check("G3-HANDOFF", "G3", "PASS" if handoff_status == "VALID" else "FAIL", handoff_reason, evidence=[handoff_id] if handoff_id else ["Context Engine handoff"]))
    return _result("G3", checks, details={"implemented": True, "stage": stage, "plan": plan_report, "traceability": trace, "progress": progress, "context_status": context_status, "close_authorized": False, "merge_authorized": False})


def _input_digest(value: Any) -> str | None:
    if value is None:
        return None
    return hashlib.sha256(canonical_json(value)).hexdigest()


def _evaluation_identity(
    snapshot: GitSnapshot,
    gate: str,
    profile: Any,
    discovery: Any,
    manifest: Any,
    evidence: Any,
    acceptance_catalog: Any,
    acceptance_catalog_path: str | None,
    evaluated_at: str,
    controls: dict[str, Any] | None,
    evidence_observations: dict[str, Any] | None,
    evaluation_status: str,
    evaluation_bundle: Any = None,
) -> dict[str, Any]:
    project_id = None
    if isinstance(manifest, dict):
        project_id = manifest.get("project", {}).get("id") if isinstance(manifest.get("project"), dict) else None
    if project_id is None and isinstance(discovery, dict):
        project_id = discovery.get("project", {}).get("id") if isinstance(discovery.get("project"), dict) else None
    if project_id is None and isinstance(evaluation_bundle, dict) and isinstance(evaluation_bundle.get("project"), dict):
        project_id = evaluation_bundle["project"].get("id")
    input_digests = {
        "discovery_brief_sha256": _input_digest(discovery),
        "project_manifest_sha256": _input_digest(manifest),
        "readiness_profile_sha256": _input_digest(profile),
        "acceptance_catalog_sha256": _input_digest(acceptance_catalog),
        "evidence_sha256": _input_digest(evidence),
        "evaluation_bundle_sha256": _input_digest(evaluation_bundle),
    }
    refs = []
    if isinstance(evidence, list):
        refs.extend({"path": item.get("path"), "sha256": item.get("sha256"), "source_commit": item.get("source_commit")} for item in evidence if isinstance(item, dict))
    if isinstance(acceptance_catalog, dict):
        for criterion in acceptance_catalog.get("criteria", []):
            if isinstance(criterion, dict):
                refs.extend({"criterion_id": criterion.get("id"), "path": item.get("path"), "sha256": item.get("sha256"), "source_commit": item.get("source_commit")} for item in criterion.get("evidence", []) if isinstance(item, dict))
    identity_content = {
        "gate": gate,
        "project_id": project_id,
        "repository_identity": snapshot.repository_identity,
        "policy": {"id": POLICY_ID, "version": POLICY_VERSION},
        "inputs": input_digests,
        "evidence_references": refs,
        "input_paths": {"acceptance_catalog": acceptance_catalog_path},
    }
    fingerprint = hashlib.sha256(canonical_json(identity_content)).hexdigest()
    effective_identity_content = {
        "declared_input_fingerprint": fingerprint,
        "context_commit": snapshot.commit,
        "evaluated_at": evaluated_at,
        "evaluation_status": evaluation_status,
        "evidence_observations": evidence_observations or {},
    }
    evaluation_id = hashlib.sha256(canonical_json(effective_identity_content)).hexdigest()
    return {
        "evaluation_id": evaluation_id,
        "effective_evaluation_id": evaluation_id,
        "input_fingerprint": fingerprint,
        "declared_input_fingerprint": fingerprint,
        "gate": gate,
        "project_id": project_id,
        "repository_identity": snapshot.repository_identity,
        "branch": snapshot.branch,
        "context_commit": snapshot.commit,
        "input_digests": input_digests,
        "policy": {"id": POLICY_ID, "version": POLICY_VERSION, "controls": controls["policy_categories"] if controls else None},
        "evidence_references": refs,
        "evidence_observations": evidence_observations or {},
        "evaluation_status": evaluation_status,
        "input_paths": {"acceptance_catalog": acceptance_catalog_path},
        "evaluated_at": evaluated_at,
        "validity": "point_in_time_only; re-evaluate after any relevant input, evidence, policy, or context change",
        "authorization_granted": False,
    }


def evaluate_readiness(
    root: Path,
    gate: str,
    *,
    profile: Any = None,
    discovery: Any = None,
    manifest: Any = None,
    evidence: Any = None,
    acceptance_catalog: Any = None,
    acceptance_catalog_path: str | None = None,
    evaluation_bundle: Any = None,
    stage: str = "pre_close",
    as_of: str | None = None,
    trust_policy_path: Path | None = None,
    approval_request: dict[str, Any] | None = None,
    permission_request: dict[str, Any] | None = None,
) -> dict[str, Any]:
    gate = gate.upper() if isinstance(gate, str) else "INVALID"
    if gate not in {"G0", "G1", "G2", "G3", "G4", "G5"}:
        return {"gate": gate, "status": "BLOCKED", "error": "unknown gate; supported values are G0..G5", "authorization_granted": False, "effective_permissions": "not_checked"}
    profile_errors = [] if gate == "G3" else _validate_profile(profile)
    if profile_errors:
        return {"gate": gate, "status": "BLOCKED", "errors": profile_errors, "authorization_granted": False, "effective_permissions": "not_checked", "policy": {"id": POLICY_ID, "version": POLICY_VERSION}}
    observed_at = as_of or datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    if not valid_date_time(observed_at):
        return {"gate": gate, "status": "BLOCKED", "errors": ["as_of must be a timezone-qualified RFC 3339 timestamp"], "authorization_granted": False, "effective_permissions": "not_checked", "policy": {"id": POLICY_ID, "version": POLICY_VERSION}}
    if evidence is not None and not isinstance(evidence, list):
        return {"gate": gate, "status": "BLOCKED", "errors": ["evidence must be a JSON array"], "authorization_granted": False, "effective_permissions": "not_checked", "policy": {"id": POLICY_ID, "version": POLICY_VERSION}, "evaluated_at": observed_at}
    if acceptance_catalog is not None and not isinstance(acceptance_catalog, dict):
        return {"gate": gate, "status": "BLOCKED", "errors": ["acceptance catalog must be a JSON object"], "authorization_granted": False, "effective_permissions": "not_checked", "policy": {"id": POLICY_ID, "version": POLICY_VERSION}, "evaluated_at": observed_at}
    try:
        root = root.resolve(strict=True)
        inspector = GitInspector(root)
        snapshot = inspector.inspect()
        controls = None if gate == "G3" else _effective_controls(profile)
        if gate not in IMPLEMENTED_GATES:
            check = _check(f"{gate}-NOT-IMPLEMENTED", gate, "NOT_IMPLEMENTED", f"{gate} is outside Sprint 003 and is not implemented", owner="roadmap")
            result = _result(gate, [check], details={"implemented": False})
        elif gate == "G3":
            result = _g3_close_gate(root, evaluation_bundle, stage, observed_at)
        elif gate == "G0":
            result = _discovery_gate(root, discovery, profile, controls, observed_at)
        elif gate == "G1":
            result = _manifest_gate(root, manifest, discovery, profile, controls, observed_at, inspector, snapshot, trust_policy_path, approval_request)
        else:
            result = _readiness_gate(root, manifest, discovery, profile, controls, gate, evidence, acceptance_catalog, observed_at, inspector, snapshot, trust_policy_path, approval_request, permission_request)
        observations = result.get("evidence_observations", {})
        identity = _evaluation_identity(snapshot, gate, profile, discovery, manifest, evidence, acceptance_catalog, acceptance_catalog_path, observed_at, controls, observations, result["status"], evaluation_bundle=evaluation_bundle)
        result["evaluation_identity"] = identity
        result["evaluated_at"] = observed_at
        result["input_fingerprint"] = identity["input_fingerprint"]
        result["declared_input_fingerprint"] = identity["declared_input_fingerprint"]
        if controls:
            result["effective_controls"] = {key: controls[key] for key in ("activity", "risk_classification", "required_discovery_fields", "non_waivable_discovery_fields", "conditional_discovery_fields", "require_context", "require_evidence", "require_stack", "require_deployment", "require_starter", "require_authorization", "require_acceptance", "required_acceptance_refs", "minimum_python")}
        if gate == "G3":
            result["evaluation_bundle_sha256"] = _input_digest(evaluation_bundle)
        result["policy"] = identity["policy"]
        result["authorization_granted"] = False
        result["effective_permissions"] = "not_checked"
        return result
    except (ContextError, GitInspectionError, OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
        return {
            "gate": gate,
            "status": "BLOCKED",
            "error": exc.__class__.__name__ if isinstance(exc, OSError) else str(exc),
            "evaluated_at": observed_at,
            "policy": {"id": POLICY_ID, "version": POLICY_VERSION},
            "authorization_granted": False,
            "effective_permissions": "not_checked",
        }
