"""Small deterministic G0/G1/G2 evaluator; a READY result never grants permission."""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import sys
from typing import Any

from specforge.approvals import validate_approval
from specforge.contracts import packaged_schema, validate
from specforge.context.audit import restore_context
from specforge.context.common import ContextError, safe_repo_path, valid_date_time
from specforge.discovery import analyze_discovery
from specforge.manifest import validate_manifest
from specforge.references import validate_references


IMPLEMENTED_GATES = {"G0", "G1", "G2"}
_DIMENSIONS = {
    "project_type": "type",
    "maturity": "maturity",
    "risk_classification": "risk_classification",
}


def _check(identifier: str, gate: str, status: str, reason: str, *, applicable: bool = True, evidence: list[str] | None = None, owner: str = "implementer") -> dict[str, Any]:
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


def _discovery_gate(root: Path, discovery: Any, profile: dict[str, Any], as_of: str | None = None) -> dict[str, Any]:
    report = analyze_discovery(discovery, profile.get("required_discovery_fields") or None)
    checks = []
    if report["status"] == "INVALID":
        checks.append(_check("G0-DISCOVERY-SCHEMA", "G0", "FAIL", "Discovery brief does not satisfy its schema", evidence=report["errors"]))
        return _result("G0", checks, details={"discovery": report})
    checks.append(_check("G0-DISCOVERY-SCHEMA", "G0", "PASS", "Discovery brief satisfies Draft 2020-12 schema", evidence=["discovery-brief.schema.json"]))
    checks.extend(_profile_selector_checks(profile, discovery.get("project"), "G0"))
    for field in report["missing"]:
        checks.append(_check("G0-REQUIRED-" + field.upper().replace(".", "-"), "G0", "FAIL", f"required discovery field {field} is missing or empty", evidence=[field]))
    for item in report["questions"]:
        if item["blocking"] and item["field"] not in report["missing"]:
            checks.append(_check("G0-OPEN-QUESTION-" + item["field"].upper().replace(".", "-"), "G0", "FAIL", item["question"], evidence=[item["field"]]))
        elif not item["blocking"]:
            checks.append(_check("G0-OPTIONAL-" + item["field"].upper().replace(".", "-"), "G0", "NOT_APPLICABLE", item["question"], applicable=False, evidence=[item["field"]]))
    for decision in discovery.get("decision_register", []):
        evidence_reference = decision.get("evidence_reference")
        if decision["status"] in {"approved", "not_applicable"} and evidence_reference:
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
    if not report["missing"] and not report["contradictions"]:
        checks.append(_check("G0-REQUIRED-INPUTS", "G0", "PASS", "all profile-required discovery fields are represented", evidence=[profile["profile_id"]]))
    return _result("G0", checks, details={"discovery": report, "profile_id": profile["profile_id"]})


def _manifest_gate(root: Path, manifest: Any, discovery: Any, profile: dict[str, Any], as_of: str | None = None) -> dict[str, Any]:
    checks: list[dict[str, Any]] = []
    if manifest is None:
        return _result("G1", [_check("G1-MANIFEST", "G1", "FAIL", "a project manifest is required")])
    report = validate_manifest(root, manifest, as_of=as_of)
    if report["status"] != "VALID":
        checks.append(_check("G1-MANIFEST-VALID", "G1", "FAIL", "manifest structural or semantic validation failed", evidence=report.get("errors", []) + report.get("semantic_errors", [])))
        return _result("G1", checks, details={"manifest": report})
    checks.append(_check("G1-MANIFEST-VALID", "G1", "PASS", "canonical manifest schema and semantic references are valid", evidence=[report["schema"]]))
    project = manifest["project"]
    checks.extend(_profile_selector_checks(profile, project, "G1"))
    if project["state"] in {"blocked", "archived"}:
        checks.append(_check("G1-PROJECT-STATE", "G1", "FAIL", f"project state {project['state']} does not permit readiness for this work", evidence=["manifest.project.state"]))
    else:
        checks.append(_check("G1-PROJECT-STATE", "G1", "PASS", f"project state {project['state']} can be evaluated against activity-specific gates", evidence=["manifest.project.state"]))
    if discovery is None or not isinstance(discovery, dict):
        checks.append(_check("G1-DISCOVERY-CONSISTENCY", "G1", "FAIL", "Discovery brief is required to compare project identity and risk"))
    else:
        discovered = discovery.get("project", {})
        keys = (("id", "id"), ("type", "type"), ("maturity", "maturity"), ("risk_classification", "risk_classification"), ("visibility", "visibility"))
        mismatches = [f"{left}={discovered.get(left)!r}, manifest {right}={project.get(right)!r}" for left, right in keys if discovered.get(left) is not None and discovered.get(left) != project.get(right)]
        checks.append(_check("G1-DISCOVERY-CONSISTENCY", "G1", "FAIL" if mismatches else "PASS", "; ".join(mismatches) if mismatches else "shared identity, type, maturity, risk and visibility agree", evidence=["discovery brief", "canonical manifest"]))
        selection_states = {
            "manifest.stack": {"unknown": "undecided", "not_applicable": "undecided", "proposed": "proposed", "approved": "approved"},
            "manifest.deployment": {"unknown": "undecided", "not_applicable": "undecided", "proposed": "proposed", "approved": "approved"},
            "manifest.starter": {"unknown": "none", "not_applicable": "none", "proposed": "candidate", "approved": "approved"},
        }
        by_subject = {item["subject_ref"]: item["status"] for item in discovery.get("decision_register", [])}
        for subject, states in selection_states.items():
            if subject in by_subject:
                section = subject.split(".")[1]
                observed = manifest[section]["status"]
                expected = states[by_subject[subject]]
                state = "PASS" if observed == expected else "FAIL"
                checks.append(_check("G1-DECISION-" + section.upper(), "G1", state, f"Discovery records {by_subject[subject]} for {subject}; manifest records {observed}", evidence=[subject, "manifest"]))
    readiness_profile = manifest.get("readiness_profile")
    profile_state = "PASS" if readiness_profile == profile["profile_id"] else "FAIL"
    checks.append(_check("G1-PROFILE-REFERENCE", "G1", profile_state, f"manifest readiness_profile is {readiness_profile!r}; evaluated profile is {profile['profile_id']!r}", evidence=["manifest.readiness_profile", "readiness profile"]))

    stack = manifest["stack"]
    if profile["require_stack"]:
        checks.append(_check("G1-STACK", "G1", "PASS" if stack["status"] == "approved" else "FAIL", f"stack selection status is {stack['status']}; approved is required", evidence=["manifest.stack"]))
    else:
        checks.append(_check("G1-STACK", "G1", "NOT_APPLICABLE", "the requested activity profile does not require an approved stack", applicable=False, evidence=["readiness profile"]))
    deployment_required = profile["require_deployment"] or profile["activity"] in {"deploy", "publish"}
    deployment = manifest["deployment"]
    if deployment_required:
        valid_deployment = deployment["status"] == "approved" and bool(deployment.get("target"))
        checks.append(_check("G1-DEPLOYMENT", "G1", "PASS" if valid_deployment else "FAIL", "deployment decision and target are approved" if valid_deployment else "this activity requires an approved deployment target", evidence=["manifest.deployment"]))
    else:
        checks.append(_check("G1-DEPLOYMENT", "G1", "NOT_APPLICABLE", "deployment is not needed for this profile/activity", applicable=False, evidence=["readiness profile"]))
    starter_required = profile["require_starter"] or profile["activity"] == "initialize"
    starter = manifest["starter"]
    if starter_required:
        checks.append(_check("G1-STARTER", "G1", "PASS" if starter["status"] == "approved" else "FAIL", "starter is approved" if starter["status"] == "approved" else "this activity requires an approved starter", evidence=["manifest.starter"]))
    else:
        checks.append(_check("G1-STARTER", "G1", "NOT_APPLICABLE", "no starter is required for this activity", applicable=False, evidence=["readiness profile"]))

    approved_evidence = report["approval_evidence"]
    if approved_evidence:
        checks.append(_check("G1-APPROVAL-DECLARATIONS", "G1", "NEEDS_REVIEW", "approval records are syntactically valid declarations, but actor authenticity is unverified", evidence=[item.get("reference", "") for item in approved_evidence], owner="architect/product_owner"))
    else:
        checks.append(_check("G1-APPROVAL-DECLARATIONS", "G1", "PASS", "no approval-dependent manifest selection or additional budget is being relied on", evidence=["manifest"]))
    return _result("G1", checks, details={"manifest": report, "project_id": project["id"], "profile_id": profile["profile_id"]})


def _readiness_gate(root: Path, manifest: Any, discovery: Any, profile: dict[str, Any], gate: str, evidence: list[dict[str, Any]] | None, as_of: str | None) -> dict[str, Any]:
    g0 = _discovery_gate(root, discovery, profile, as_of)
    g1 = _manifest_gate(root, manifest, discovery, profile, as_of)
    checks = [
        _check("G2-PREREQUISITE-G0", "G2", "PASS" if g0["status"] == "READY" else "FAIL", f"G0 result is {g0['status']}", evidence=["G0"]),
        _check("G2-PREREQUISITE-G1", "G2", "PASS" if g1["status"] == "READY" else ("NEEDS_REVIEW" if g1["status"] == "NEEDS_REVIEW" else "FAIL"), f"G1 result is {g1['status']}", evidence=["G1"]),
    ]
    minimum = tuple(int(part) for part in profile["minimum_python"].split("."))
    runtime = sys.version_info[:2]
    checks.append(_check("G2-RUNTIME", "G2", "PASS" if runtime >= minimum else "FAIL", f"Python runtime is {runtime[0]}.{runtime[1]}; profile requires {profile['minimum_python']}+", evidence=["Python runtime"]))
    required_acceptance = profile.get("required_acceptance_refs", [])
    if required_acceptance:
        try:
            plan_text = (root / "docs/planning/sprints/sprint-003.md").read_text(encoding="utf-8")
            acceptance_text = (root / "docs/specifications/acceptance.md").read_text(encoding="utf-8")
            absent = [reference for reference in required_acceptance if reference not in plan_text and reference not in acceptance_text]
            state = "FAIL" if absent else "PASS"
            reason = "missing acceptance references: " + ", ".join(absent) if absent else "required acceptance references exist in canonical planning/specification documents"
        except OSError:
            state, reason = "FAIL", "canonical acceptance references could not be read"
        checks.append(_check("G2-ACCEPTANCE-CRITERIA", "G2", state, reason, evidence=required_acceptance))
    else:
        checks.append(_check("G2-ACCEPTANCE-CRITERIA", "G2", "NOT_APPLICABLE", "profile does not require linked acceptance IDs", applicable=False, evidence=["readiness profile"]))
    if profile["activity"] in {"deploy", "publish", "merge"}:
        checks.append(_check("G2-EFFECTIVE-PERMISSION", "G2", "NEEDS_REVIEW", f"effective platform permissions for {profile['activity']} are not inspected by this local engine", evidence=["platform ACL required"], owner="product_owner/platform"))
    elif profile["activity"] == "implementation" or profile["activity"] == "initialize":
        reference = profile.get("authorization_reference")
        if not reference:
            checks.append(_check("G2-SCOPE-AUTHORIZATION", "G2", "FAIL", "this activity requires a separately recorded scope authorization reference"))
        else:
            authorization = validate_approval(root, reference, expected_action="scope.local_implementation", project_id=manifest.get("project", {}).get("id", "unknown") if isinstance(manifest, dict) else "unknown", required_role="product_owner", required_scope=(f"activity:{profile['activity']}",), expected_destination="repository-root", as_of=as_of)
            if authorization["status"] == "DECLARATION_VALID":
                auth_status, reason = "NEEDS_REVIEW", "scope and validity declaration match, but actor authenticity and effective OS/platform permission remain unverified"
            else:
                auth_status, reason = "FAIL", authorization.get("reason") or "scope authorization declaration is invalid"
            checks.append(_check("G2-SCOPE-AUTHORIZATION", "G2", auth_status, reason, evidence=[reference], owner="architect/product_owner"))
    else:
        checks.append(_check("G2-ACTIVITY-AUTHORIZATION", "G2", "NOT_APPLICABLE", "local read-only activity does not perform a sensitive or external operation", applicable=False, evidence=["read-only activity profile"]))

    if profile["require_context"]:
        try:
            context = restore_context(root)
            context_status = context.get("status")
        except Exception as exc:
            context = {"status": "BLOCKED", "error": exc.__class__.__name__}
            context_status = "BLOCKED"
        map_status = {"READY": "PASS", "NEEDS_REVIEW": "NEEDS_REVIEW", "STALE": "FAIL", "BLOCKED": "FAIL"}
        checks.append(_check("G2-CURRENT-CONTEXT", "G2", map_status.get(context_status, "NEEDS_REVIEW"), f"Context Engine restore reports {context_status}", evidence=[".specforge/context/current.json", ".specforge/context/checkpoints/"]))
    else:
        checks.append(_check("G2-CURRENT-CONTEXT", "G2", "NOT_APPLICABLE", "profile does not require persisted context for this activity", applicable=False, evidence=["readiness profile"]))

    if profile["require_evidence"]:
        if not evidence:
            checks.append(_check("G2-REFERENCED-EVIDENCE", "G2", "FAIL", "profile requires at least one digest-bound evidence reference"))
        else:
            evidence_report = validate_references(root, evidence)
            evidence_status = {"READY": "PASS", "NEEDS_REVIEW": "NEEDS_REVIEW", "STALE": "FAIL", "BLOCKED": "FAIL"}.get(evidence_report["status"], "NEEDS_REVIEW")
            checks.append(_check("G2-REFERENCED-EVIDENCE", "G2", evidence_status, f"reference audit reports {evidence_report['status']}", evidence=[item.get("path", "") for item in evidence]))
    else:
        checks.append(_check("G2-REFERENCED-EVIDENCE", "G2", "NOT_APPLICABLE", "profile does not require external evidence references", applicable=False, evidence=["readiness profile"]))

    return _result("G2", checks, details={"prerequisites": {"G0": g0["status"], "G1": g1["status"]}, "profile_id": profile["profile_id"], "activity": profile["activity"]})


def evaluate_readiness(
    root: Path,
    gate: str,
    *,
    profile: Any,
    discovery: Any = None,
    manifest: Any = None,
    evidence: list[dict[str, Any]] | None = None,
    as_of: str | None = None,
) -> dict[str, Any]:
    gate = gate.upper()
    if gate not in {"G0", "G1", "G2", "G3", "G4", "G5"}:
        return {"gate": gate, "status": "BLOCKED", "error": "unknown gate; supported values are G0..G5", "authorization_granted": False}
    profile_errors = _validate_profile(profile)
    if profile_errors:
        return {"gate": gate, "status": "BLOCKED", "errors": profile_errors, "authorization_granted": False}
    observed_at = as_of or datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    if not valid_date_time(observed_at):
        return {"gate": gate, "status": "BLOCKED", "errors": ["as_of must be a timezone-qualified RFC 3339 timestamp"], "authorization_granted": False}
    if gate not in IMPLEMENTED_GATES:
        check = _check(f"{gate}-NOT-IMPLEMENTED", gate, "NOT_IMPLEMENTED", f"{gate} is outside Sprint 003 and is not implemented", owner="roadmap")
        return _result(gate, [check], details={"implemented": False})
    root = root.resolve(strict=True)
    if gate == "G0":
        result = _discovery_gate(root, discovery, profile, observed_at)
    elif gate == "G1":
        result = _manifest_gate(root, manifest, discovery, profile, observed_at)
    else:
        result = _readiness_gate(root, manifest, discovery, profile, gate, evidence, observed_at)
    result["evaluated_inputs"] = {"discovery_present": discovery is not None, "manifest_present": manifest is not None, "profile_id": profile["profile_id"]}
    result["authorization_granted"] = False
    result["effective_permissions"] = "not_checked"
    result["as_of"] = observed_at
    return result
