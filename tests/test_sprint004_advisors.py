from __future__ import annotations

import json
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from jsonschema import Draft202012Validator

from specforge.advisors import _result_evidence_errors, _score_candidate, evaluate_advice, load_candidate_catalog, validate_candidate_catalog
from specforge.contracts import packaged_schema
from specforge.governance import audit_cicd, estimate_cicd, plan_ai

FIXTURES = Path(__file__).parent / "fixtures" / "sprint-004"


def load(name):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def add_synthetic_component_facts(assessment, component_ids):
    catalog, _ = load_candidate_catalog()
    candidates = {item["id"]: item for item in catalog["candidates"]}
    assessment["evidence"] = [item for item in assessment["evidence"] if item.get("id", "").endswith("-assessment") or not item.get("dimension")]
    for item in assessment["evidence"]:
        if item.get("state") == "synthetic":
            item["subject_id"] = assessment["candidate_id"]
    for candidate_id in component_ids:
        candidate = candidates[candidate_id]
        for dimension in ("compatibility", "license", "security", "cost", "version", "maintenance", "dependencies"):
            value = candidate["attributes"].get(dimension)
            if value != "UNKNOWN":
                continue
            values = {"license": "MIT", "security": "no_known_findings", "cost": {"amount": "0", "currency": "USD"}, "compatibility": "compatible", "version": "1.0.0", "maintenance": "active", "dependencies": []}
            assessment["evidence"].append({"id": f"fixture-{candidate_id}-dimension-{dimension}", "claim": f"Synthetic-only {dimension} scenario.", "value": values[dimension], "state": "synthetic", "source": None, "observed_on": "2026-11-27", "revision": "fixture-v1", "validity": "synthetic_fixture", "limitations": ["Synthetic evaluation only."], "confidence": None, "dimension": dimension, "subject_id": candidate_id, "supports": [f"dimension:{dimension}"]})


def synthetic_pair_evidence(candidate, pair):
    item = next(item for item in candidate["evidence"] if item.get("dimension") == "compatibility" and item.get("subject_id") in pair)
    support = "compatibility:" + "+".join(sorted(pair))
    if support not in item["supports"]:
        item["supports"].append(support)
    return item["id"]


def write_discovery_projection(root, data, *, canonical_risk="moderate", projected_risk=None, reference_exists=True):
    project_dir = root / "project"
    project_dir.mkdir(exist_ok=True)
    discovery_ref = "project/discovery.json"
    discovery = {"schema_version": "1.0.0", "project": {"id": "synthetic-cicd-fixture", "type": "automation", "maturity": "mvp", "risk_classification": canonical_risk}}
    discovery_raw = json.dumps(discovery, ensure_ascii=False, indent=2).encode()
    if reference_exists:
        (project_dir / "discovery.json").write_bytes(discovery_raw)
    data["context"].update(simulation=False, project_id="synthetic-cicd-fixture", project_type="automation", maturity="mvp", risk="moderate", activity="implementation", sensitive_activities=["payments"], discovery_reference=discovery_ref, projection_reference="project/projection.json")
    source_digest = hashlib.sha256(discovery_raw).hexdigest()
    projection = {
        "schema_version": "1.0.0",
        "project": {"id": "synthetic-cicd-fixture", "type": "automation", "maturity": "mvp", "risk": projected_risk or data["context"]["risk"]},
        "activity": data["context"]["activity"],
        "sensitive_activities": list(data["context"]["sensitive_activities"]),
        "sources": {"discovery": {"reference": discovery_ref, "sha256": source_digest}},
        "sensitive_activities_source": {"reference": discovery_ref, "sha256": source_digest, "reviewed_on": data["evaluated_on"]},
    }
    projection_raw = json.dumps(projection, ensure_ascii=False, indent=2).encode()
    (project_dir / "projection.json").write_bytes(projection_raw)
    data["context"]["projection_sha256"] = hashlib.sha256(projection_raw).hexdigest()
    return discovery_ref


class Sprint004AdvisorTests(unittest.TestCase):
    def test_new_schemas_are_valid_draft_2020_12(self):
        for name in ("advisor-candidate-catalog.schema.json", "advisor-evaluation.schema.json", "cicd-plan.schema.json", "ai-resource-plan.schema.json", "cicd-rate-catalog.schema.json"):
            schema = packaged_schema(name)
            Draft202012Validator.check_schema(schema)

    def test_catalog_has_unique_ids_and_provenance_for_unknown_feature_rows(self):
        catalog, _ = load_candidate_catalog()
        self.assertEqual([], validate_candidate_catalog(catalog))
        for candidate in catalog["candidates"]:
            if candidate["kind"] == "starter":
                for feature in candidate["features"].values():
                    if feature["status"] == "unknown":
                        self.assertTrue(feature["evidence_ids"])

    def test_catalog_does_not_treat_absent_critical_attribute_as_known(self):
        catalog, _ = load_candidate_catalog()
        candidate = next(item for item in catalog["candidates"] if item["id"] == "stack-typescript-node-web")
        candidate["attributes"].pop("security")
        errors = validate_candidate_catalog(catalog)
        self.assertTrue(any("explicitly mark applicable security metadata" in error for error in errors))

    def test_three_synthetic_projects_recommend_different_stacks(self):
        expected = {
            "fixture-a-stack.json": "stack-typescript-node-web",
            "fixture-b-stack.json": "stack-mobile-client",
            "fixture-c-stack.json": "stack-python-local-automation",
        }
        recommendations = []
        for filename, candidate_id in expected.items():
            report = evaluate_advice("stack", load(filename))
            self.assertEqual("RECOMMENDED", report["status"], report)
            self.assertEqual(candidate_id, report["recommendation"])
            self.assertFalse(report["approval_granted"])
            self.assertFalse(report["execution_authorized"])
            self.assertEqual("recommendation_only", report["proposal"]["state"])
            self.assertFalse(report["proposal"]["readiness_evaluated"])
            self.assertFalse(report["proposal"]["manifest_mutation_performed"])
            recommended = next(row for row in report["candidates"] if row["candidate_id"] == candidate_id)
            self.assertTrue(recommended["evidence"])
            self.assertIn("unknown", {record["state"] for record in recommended["evidence"]})
            recommendations.append(report["recommendation"])
        self.assertEqual(3, len(set(recommendations)))

    def test_advisor_does_not_mutate_its_input_or_issue_permission(self):
        data = load("fixture-a-stack.json")
        original = json.loads(json.dumps(data))
        report = evaluate_advice("stack", data)
        self.assertEqual(original, data)
        self.assertFalse(report["approval_granted"])
        self.assertFalse(report["readiness_granted"])
        self.assertFalse(report["execution_authorized"])

    def test_synthetic_evidence_cannot_be_relabelled_as_a_real_project(self):
        data = load("fixture-a-stack.json")
        data["project"]["id"] = "real-project"
        report = evaluate_advice("stack", data)
        self.assertEqual("INVALID", report["status"])
        self.assertTrue(any("synthetic evidence" in error for error in report["errors"]))

    def test_missing_component_metadata_keeps_candidates_in_needs_review(self):
        data = load("fixture-a-stack.json")
        for candidate in data["candidates"]:
            candidate["evidence"] = [item for item in candidate["evidence"] if item.get("id", "").endswith("-assessment") or not item.get("dimension")]
        report = evaluate_advice("stack", data)
        self.assertEqual("NEEDS_REVIEW", report["status"])
        self.assertIsNone(report["recommendation"])
        self.assertTrue(any("component metadata" in reason for candidate in report["candidates"] for reason in candidate["reasons"]))

    def test_deployment_can_be_not_applicable(self):
        report = evaluate_advice("deployment", load("deployment-not-applicable.json"))
        self.assertEqual("NOT_APPLICABLE", report["status"])
        self.assertIsNone(report["recommendation"])

    def test_deployment_advisor_requires_and_applies_stack_compatibility(self):
        data = load("fixture-a-stack.json")
        data["domain"] = "deployment"
        ids = ("deployment-paas", "deployment-local")
        for index, candidate in enumerate(data["candidates"]):
            candidate["candidate_id"] = ids[index]
            candidate["components"] = {"stack_id": "stack-typescript-node-web", "deployment_id": None, "starter_id": None}
            add_synthetic_component_facts(candidate, [ids[index], "stack-typescript-node-web"])
            pair = {ids[index], "stack-typescript-node-web"}
            candidate["compatibility"] = [{"reference_id": f"{ids[index]}+stack-typescript-node-web", "status": "compatible" if index == 0 else "incompatible", "rationale": "Synthetic fixture compatibility only.", "evidence_ids": [synthetic_pair_evidence(candidate, pair)]}]
        report = evaluate_advice("deployment", data)
        self.assertEqual("RECOMMENDED", report["status"])
        self.assertEqual("deployment-paas", report["recommendation"])
        self.assertEqual("EXCLUDED", next(row["status"] for row in report["candidates"] if row["candidate_id"] == "deployment-local"))

    def test_invalid_weights_and_malformed_data_are_structured(self):
        data = load("fixture-a-stack.json")
        data["criteria"][0]["weight"] = -1
        self.assertEqual("INVALID", evaluate_advice("stack", data)["status"])
        malformed = load("fixture-a-stack.json")
        malformed["candidates"] = [None]
        self.assertEqual("INVALID", evaluate_advice("stack", malformed)["status"])

    def test_unknown_mandatory_requirement_prevents_confirmed_recommendation(self):
        data = load("fixture-a-stack.json")
        data["candidates"][0]["requirements"][0].update(status="unknown", evidence_ids=[])
        report = evaluate_advice("stack", data)
        self.assertEqual("NEEDS_REVIEW", report["status"])
        self.assertIsNone(report["recommendation"])

    def test_advisor_rejects_unknown_evidence_used_to_satisfy_mandatory_requirement(self):
        data = load("fixture-a-stack.json")
        evidence_id = data["candidates"][0]["requirements"][0]["evidence_ids"][0]
        evidence = next(item for item in data["candidates"][0]["evidence"] if item["id"] == evidence_id)
        evidence.update(state="unknown", value="UNKNOWN", confidence=None)
        report = evaluate_advice("stack", data)
        self.assertEqual("INVALID", report["status"])
        self.assertTrue(any("UNKNOWN evidence" in error for error in report["errors"]))

    def test_advisor_rejects_negative_evidence_for_positive_requirement(self):
        data = load("fixture-a-stack.json")
        evidence_id = data["candidates"][0]["requirements"][0]["evidence_ids"][0]
        evidence = next(item for item in data["candidates"][0]["evidence"] if item["id"] == evidence_id)
        evidence["value"] = False
        report = evaluate_advice("stack", data)
        self.assertEqual("INVALID", report["status"])
        self.assertTrue(any("negative evidence" in error for error in report["errors"]))

    def test_advisor_rejects_future_evidence_and_unscoped_claims(self):
        future = load("fixture-a-stack.json")
        evidence_id = future["candidates"][0]["requirements"][0]["evidence_ids"][0]
        evidence = next(item for item in future["candidates"][0]["evidence"] if item["id"] == evidence_id)
        evidence["observed_on"] = "2026-12-01"
        self.assertEqual("INVALID", evaluate_advice("stack", future)["status"])
        unscoped = load("fixture-a-stack.json")
        evidence_id = unscoped["candidates"][0]["requirements"][0]["evidence_ids"][0]
        evidence = next(item for item in unscoped["candidates"][0]["evidence"] if item["id"] == evidence_id)
        evidence["supports"] = []
        report = evaluate_advice("stack", unscoped)
        self.assertEqual("INVALID", report["status"])
        self.assertTrue(any("not scoped" in error for error in report["errors"]))

    def test_verified_score_cannot_upgrade_lower_or_synthetic_evidence(self):
        data = load("fixture-a-stack.json")
        data["candidates"][0]["scores"][0]["state"] = "verified"
        report = evaluate_advice("stack", data)
        self.assertEqual("INVALID", report["status"])
        self.assertTrue(any("cannot elevate synthetic evidence" in error for error in report["errors"]))

    def test_reported_evidence_cannot_confirm_positive_requirement_or_compatibility(self):
        requirement = load("fixture-a-stack.json")
        evidence_id = requirement["candidates"][0]["requirements"][0]["evidence_ids"][0]
        evidence = next(item for item in requirement["candidates"][0]["evidence"] if item["id"] == evidence_id)
        evidence.update(state="reported", source="declared report", validity="project_input")
        self.assertEqual("INVALID", evaluate_advice("stack", requirement)["status"])
        compatibility = load("fixture-a-stack.json")
        compatibility["domain"] = "deployment"
        for index, candidate in enumerate(compatibility["candidates"]):
            candidate["candidate_id"] = ("deployment-paas", "deployment-local")[index]
            candidate["components"] = {"stack_id":"stack-typescript-node-web","deployment_id":None,"starter_id":None}
            add_synthetic_component_facts(candidate, [candidate["candidate_id"], "stack-typescript-node-web"])
            reference = f"{candidate['candidate_id']}+stack-typescript-node-web"
            pair = set(reference.split("+"))
            candidate["compatibility"] = [{"reference_id":reference,"status":"compatible","rationale":"fixture","evidence_ids":[synthetic_pair_evidence(candidate, pair)]}]
        evidence_id = compatibility["candidates"][0]["compatibility"][0]["evidence_ids"][0]
        evidence = next(item for item in compatibility["candidates"][0]["evidence"] if item["id"] == evidence_id)
        evidence["value"] = False
        self.assertEqual("INVALID", evaluate_advice("deployment", compatibility)["status"])

    def test_partial_compatibility_evidence_cannot_confirm_a_positive_result(self):
        evidence = {"id": "partial", "state": "verified", "value": "partial", "dimension": "compatibility", "subject_id": "stack-a", "supports": ["compatibility:stack-a+deployment-a"], "observed_on": "2026-11-27", "validity": "current_on_evaluation_date"}
        errors = _result_evidence_errors(candidate_id="architecture-a", result={"status": "compatible", "reference_id": "stack-a+deployment-a", "evidence_ids": ["partial"]}, evidence={"partial": evidence}, result_type="compatibility", evaluated_on="2026-11-27", synthetic_project=False, selected_subjects={"stack-a", "deployment-a"}, expected_dimension="compatibility")
        self.assertTrue(any("insufficient" in item for item in errors))

    def test_known_negative_critical_attribute_excludes_candidate(self):
        catalog, _ = load_candidate_catalog()
        candidate = next(item for item in catalog["candidates"] if item["id"] == "starter-wasp-open-saas")
        candidate["attributes"]["maintenance"] = "archived"
        fact = {"id": "wasp-maintenance", "dimension": "maintenance", "subject_id": candidate["id"], "supports": ["dimension:maintenance"], "value": "archived", "state": "verified", "source": "synthetic test record", "observed_on": "2026-11-27", "revision": candidate["revision"], "validity": "revision_pinned", "limitations": ["Test only."], "confidence": 1.0}
        candidate["evidence_ids"].append(fact["id"])
        catalog["evidence"].append(fact)
        assessment = {"requirements": [], "compatibility": [], "scores": [], "components": {}, "evidence": []}
        result = _score_candidate(assessment, {}, {}, domain="starter", catalog_candidate=candidate, evidence_records=catalog["evidence"], evaluated_on="2026-11-27")
        self.assertEqual("EXCLUDED", result["status"])
        self.assertTrue(any("unfavorable" in reason for reason in result["reasons"]))

    def test_contradictory_critical_evidence_requires_review(self):
        assessment = {"requirements": [], "compatibility": [], "scores": [], "components": {}, "evidence": [
            {"id": "security-positive", "dimension": "security", "subject_id": "stack-a", "supports": ["dimension:security"], "value": "no_known_findings", "state": "verified", "observed_on": "2026-11-27", "validity": "current_on_evaluation_date"},
            {"id": "security-negative", "dimension": "security", "subject_id": "stack-a", "supports": ["dimension:security"], "value": "findings", "state": "verified", "observed_on": "2026-11-27", "validity": "current_on_evaluation_date"},
        ]}
        candidate = {"id": "stack-a", "kind": "stack", "label": "Stack A", "attributes": {"security": "UNKNOWN"}, "features": {}, "evidence_ids": []}
        result = _score_candidate(assessment, {}, {}, domain="stack", catalog_candidate=candidate, synthetic_project=False, evaluated_on="2026-11-27")
        self.assertEqual("NEEDS_REVIEW", result["status"])
        self.assertTrue(any("conflicting_evidence" in reason for reason in result["reasons"]))

    def test_obsolete_critical_catalog_attribute_requires_review(self):
        catalog, _ = load_candidate_catalog()
        candidate = next(item for item in catalog["candidates"] if item["id"] == "starter-wasp-open-saas")
        fact = next(item for item in catalog["evidence"] if item["id"] == "wasp-license")
        fact["observed_on"] = "2026-11-26"
        assessment = {"requirements": [], "compatibility": [], "scores": [], "components": {}, "evidence": []}
        result = _score_candidate(assessment, {}, {}, domain="starter", catalog_candidate=candidate, evidence_records=catalog["evidence"], evaluated_on="2026-11-27")
        self.assertEqual("NEEDS_REVIEW", result["status"])
        self.assertTrue(any("license" in reason for reason in result["reasons"]))

    def test_stale_catalog_snapshot_prevents_current_recommendation(self):
        data = load("fixture-a-stack.json")
        data["evaluated_on"] = "2026-12-01"
        report = evaluate_advice("stack", data)
        self.assertEqual("NEEDS_REVIEW", report["status"])
        self.assertIsNone(report["recommendation"])

    def test_ci_incremental_cost_compares_account_overage_with_shared_conditions(self):
        data = load("cicd-shared-quota.json")
        usage = data["shared_usage"]
        usage.update(included_compute_usd="0", other_repositories_usd="1", project_other_usage_usd="0", evidence_state="synthetic", evidence=["synthetic-shared-account-scenario"], observed_on="2026-11-27", validity="current_on_evaluation_date")
        data["budget"].update(additional_usd="1", evidence_state="reported", evidence=["synthetic-budget-scenario"])
        data["baseline"]["storage"].update(artifact_gb_month=0, cache_gb_month=0, custom_image_gb_month=0)
        data["proposed"]["storage"].update(artifact_gb_month=0, cache_gb_month=0, custom_image_gb_month=0)
        report = estimate_cicd(data)
        base = report["scenarios"]["baseline"]["base"]
        proposed = report["scenarios"]["proposed"]["base"]
        self.assertGreater(float(base["account_compute_overage_usd"]), 0)
        self.assertEqual("0.06", report["comparison"]["base"]["incremental_additional_usd"])
        self.assertEqual(base["compute_gross_usd"], base["account_cost"]["pipeline_compute_gross_usd"])
        self.assertEqual("1", base["account_cost"]["other_repositories_consumption_usd"])
        self.assertGreater(float(proposed["account_compute_overage_usd"]), float(base["account_compute_overage_usd"]))

    def test_ci_preexisting_overage_and_zero_or_negative_change_are_visible(self):
        data = load("cicd-shared-quota.json")
        usage = data["shared_usage"]
        usage.update(included_compute_usd="0", other_repositories_usd="2", project_other_usage_usd="0", evidence_state="synthetic", evidence=["synthetic-shared-account-scenario"], observed_on="2026-11-27", validity="current_on_evaluation_date")
        data["baseline"] = json.loads(json.dumps(data["proposed"]))
        data["budget"].update(additional_usd="1", evidence_state="reported", evidence=["synthetic-budget-scenario"])
        for pipeline in (data["baseline"], data["proposed"]):
            pipeline["storage"].update(artifact_gb_month=0, cache_gb_month=0, custom_image_gb_month=0)
        report = estimate_cicd(data)
        row = report["comparison"]["base"]
        self.assertGreater(float(row["proposed_account_overage_usd"]), 0)
        self.assertEqual("0", row["incremental_additional_usd"])
        reduced = json.loads(json.dumps(data))
        reduced["proposed"]["jobs"] = []
        self.assertLess(float(estimate_cicd(reduced)["comparison"]["base"]["incremental_additional_usd"]), 0)

    def test_ci_empty_baseline_is_valid_and_cost_delta_can_reduce(self):
        data = load("cicd-shared-quota.json")
        data["baseline"]["jobs"] = []
        data["baseline"]["storage"].update(artifact_gb_month=0, cache_gb_month=0, custom_image_gb_month=0)
        data["proposed"]["storage"].update(artifact_gb_month=0, cache_gb_month=0, custom_image_gb_month=0)
        data["shared_usage"].update(included_compute_usd="0", other_repositories_usd="0", project_other_usage_usd="0", evidence_state="synthetic", evidence=["synthetic-shared-account-scenario"], observed_on="2026-11-27", validity="current_on_evaluation_date")
        data["budget"].update(additional_usd="0", evidence_state="reported", evidence=["synthetic-budget-scenario"])
        report = estimate_cicd(data)
        self.assertEqual("0", report["scenarios"]["baseline"]["base"]["compute_gross_usd"])
        self.assertGreater(float(report["comparison"]["base"]["incremental_additional_usd"]), 0)

    def test_ci_positive_budget_without_scoped_approval_blocks_and_audit_keeps_changes(self):
        data = load("cicd-shared-quota.json")
        data["context"]["simulation"] = False
        data["context"].update(discovery_reference="docs/project/discovery.json", projection_sha256="a" * 64)
        data["budget"].update(additional_usd="5", evidence_state="reported", evidence=["budget-claim"])
        data["proposed"]["jobs"][0]["minutes_per_run"] = 9
        report = audit_cicd(data)
        self.assertEqual("BLOCKED", report["status"])
        self.assertFalse(report["authorization_granted"])
        self.assertTrue(report["changes"])
        self.assertIn("positive", report["budget"]["approval"].get("reason", ""))

    def test_ci_project_projection_must_match_confined_digest(self):
        data = load("cicd-shared-quota.json")
        data["context"].update(simulation=False, discovery_reference="project/discovery.json", projection_reference="project/projection.json", projection_sha256="0" * 64)
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "project").mkdir()
            (root / "project/projection.json").write_text('{"risk":"moderate"}', encoding="utf-8")
            report = audit_cicd(data, root=root)
        row = next(item for item in report["policy_requirements"] if item["requirement"] == "project-context-projection")
        self.assertEqual("BLOCKED", row["state"])

    def test_ci_projection_hash_cannot_hide_contradictory_project_values(self):
        data = load("cicd-shared-quota.json")
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            write_discovery_projection(root, data, projected_risk="low")
            report = audit_cicd(data, root=root)
        row = next(item for item in report["policy_requirements"] if item["requirement"] == "project-context-projection")
        self.assertEqual("BLOCKED", row["state"])
        self.assertIn("contradict", row["evidence"]["validation_error"])

    def test_ci_simulation_flag_cannot_bypass_context_for_a_real_project_id(self):
        data = load("cicd-shared-quota.json")
        data["context"]["project_id"] = "real-project"
        report = audit_cicd(data)
        row = next(item for item in report["policy_requirements"] if item["requirement"] == "project-context-projection")
        self.assertEqual("BLOCKED", row["state"])
        self.assertEqual("BLOCKED", report["status"])

    def test_ci_projection_rejects_missing_reference_and_reduced_canonical_risk(self):
        for reference_exists, canonical_risk in ((False, "moderate"), (True, "critical")):
            data = load("cicd-shared-quota.json")
            if canonical_risk == "critical":
                data["context"]["risk"] = "low"
            with TemporaryDirectory() as temporary:
                root = Path(temporary)
                write_discovery_projection(root, data, canonical_risk=canonical_risk, reference_exists=reference_exists)
                if canonical_risk == "critical":
                    data["context"]["risk"] = "low"
                    projection_path = root / data["context"]["projection_reference"]
                    projection = json.loads(projection_path.read_text())
                    projection["project"]["risk"] = "low"
                    raw = json.dumps(projection, ensure_ascii=False, indent=2).encode()
                    projection_path.write_bytes(raw)
                    data["context"]["projection_sha256"] = hashlib.sha256(raw).hexdigest()
                report = audit_cicd(data, root=root)
            row = next(item for item in report["policy_requirements"] if item["requirement"] == "project-context-projection")
            self.assertEqual("BLOCKED", row["state"])
            expected_error = "missing" if not reference_exists else "canonical"
            self.assertIn(expected_error, row["evidence"]["validation_error"])

    def test_ci_valid_deployment_declaration_still_requires_independent_review(self):
        data = load("cicd-shared-quota.json")
        data["proposed"]["jobs"][0]["deployment_scope"] = "production"
        data["context"]["deployment_approval_reference"] = "approval.json"
        data["shared_usage"].update(included_compute_usd="10", other_repositories_usd="0", project_other_usage_usd="0", evidence_state="synthetic", evidence=["synthetic-shared"], observed_on="2026-11-27", validity="current_on_evaluation_date")
        for pipe in (data["baseline"], data["proposed"]):
            pipe["storage"].update(artifact_gb_month=0, cache_gb_month=0, custom_image_gb_month=0)
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "approval-source.txt").write_text("synthetic declaration source")
            approval = {"schema_version":"1.0.0","approval_id":"deployment-fixture","declared_by":{"actor":"PO fixture","role":"product_owner"},"action":"deployment","scope":["project:synthetic-cicd-fixture","deployment:production"],"destination":"production","source_reference":"approval-source.txt","valid_from":"2026-11-01T00:00:00Z","expires_at":"2026-12-01T00:00:00Z","authenticity":"not_verified","effective_permission":"not_verified"}
            (root / "approval.json").write_text(json.dumps(approval))
            report = audit_cicd(data, root=root)
        row = next(item for item in report["policy_requirements"] if item["requirement"] == "deployment-scope-expansion")
        self.assertEqual("NEEDS_REVIEW", row["state"])
        self.assertEqual("not_verified", row["evidence"]["authenticity"])
        self.assertEqual("NEEDS_REVIEW", report["status"])

    def test_ci_risk_policy_is_proportional_and_reports_local_vs_remote(self):
        data = load("cicd-shared-quota.json")
        data["context"].update(risk="moderate", sensitive_activities=["payments"], baseline_local_controls=[], proposed_local_controls=["unit-test", "integration-test", "security-scan"])
        report = audit_cicd(data)
        by_requirement = {item["requirement"]: item for item in report["policy_requirements"]}
        self.assertEqual("SATISFIED", by_requirement["integration-test"]["state"])
        self.assertIn("local", by_requirement["integration-test"]["satisfied_by"])
        self.assertEqual("MISSING", by_requirement["integration-test"]["baseline_state"])

    def test_ci_mvp_does_not_waive_risk_controls_and_unknown_impact_needs_review(self):
        data = load("cicd-shared-quota.json")
        data["context"].update(maturity="mvp", risk="critical", sensitive_activities=["authentication"], proposed_local_controls=["unit-test"] ,impact_state="unknown")
        for job in data["proposed"]["jobs"]:
            job["security_gates"] = [gate for gate in job["security_gates"] if gate not in {"security-scan", "security"}]
        report = audit_cicd(data)
        states = {item["requirement"]: item["state"] for item in report["policy_requirements"]}
        self.assertEqual("BLOCKED", states["security-scan"])
        self.assertEqual("NEEDS_REVIEW", states["change-impact"])
        self.assertEqual("BLOCKED", report["status"])

    def test_ci_local_project_does_not_require_remote_ci(self):
        data = load("cicd-shared-quota.json")
        data["context"].update(project_type="local automation", maturity="prototype", risk="low", activity="planning", sensitive_activities=[], baseline_local_controls=[], proposed_local_controls=[], impact_state="known")
        data["baseline"]["jobs"] = []
        data["proposed"]["jobs"] = []
        report = audit_cicd(data)
        self.assertFalse(any(row["requirement"] == "remote-ci-required" for row in report["policy_requirements"]))
        self.assertNotEqual("BLOCKED", report["status"])

    def test_ci_production_deployment_requires_security_control_by_maturity(self):
        data = load("cicd-shared-quota.json")
        data["context"].update(maturity="production", risk="low", activity="deployment", sensitive_activities=[], proposed_local_controls=[])
        for job in data["proposed"]["jobs"]:
            job["security_gates"] = []
        report = audit_cicd(data)
        row = next(item for item in report["policy_requirements"] if item["requirement"] == "security-scan")
        self.assertEqual("BLOCKED", row["state"])

    def test_ci_deployment_expansion_without_approval_is_blocked(self):
        data = load("cicd-shared-quota.json")
        data["proposed"]["jobs"][0]["deployment_scope"] = "production"
        report = audit_cicd(data)
        row = next(item for item in report["policy_requirements"] if item["requirement"] == "deployment-scope-expansion")
        self.assertEqual("BLOCKED", row["state"])
        self.assertEqual("BLOCKED", report["status"])

    def test_ci_empty_budget_evidence_cannot_claim_verified(self):
        data = load("cicd-shared-quota.json")
        data["budget"]["evidence"] = []
        self.assertEqual("INVALID", estimate_cicd(data)["status"])

    def test_ci_rate_snapshot_is_stale_for_a_later_evaluation_date(self):
        data = load("cicd-shared-quota.json")
        data["evaluated_on"] = "2026-12-01"
        report = estimate_cicd(data)
        self.assertFalse(report["rate_catalog"]["fresh_for_evaluated_on"])
        self.assertEqual("NEEDS_REVIEW", report["status"])
        self.assertRegex(report["rate_catalog"]["sha256"], r"^[a-f0-9]{64}$")

    def test_ai_metered_estimate_uses_distinct_units_and_decimal_rates(self):
        data = load("ai-bounded-plan.json")
        data["model"].update(capability_state="verified", capability_evidence=["synthetic-host-capability"], capability_observations=[{"reference":"synthetic-host-capability","source":"synthetic host capability fixture","observed_on":"2026-11-27","state":"synthetic","validity":"current_on_evaluation_date","effort_levels":["medium"],"sha256":None}], host_verified_effort_levels=["medium"], requested_effort="medium")
        data["consumption"].update(mode="metered", additional_budget_usd="1", requested_additional_usd="0.007", budget_evidence_state="reported", budget_evidence=["synthetic-budget"], simulation=True, metered_charges=[
            {"unit":"input_tokens","quantity":"1000","rate":"0.000002","currency":"USD","observed_on":"2026-11-27","source":"synthetic tariff fixture","evidence_state":"synthetic","scenario":"base","validity":"current_on_evaluation_date","evidence_reference":None,"evidence_sha256":None},
            {"unit":"output_tokens","quantity":"500","rate":"0.00001","currency":"USD","observed_on":"2026-11-27","source":"synthetic tariff fixture","evidence_state":"synthetic","scenario":"base","validity":"current_on_evaluation_date","evidence_reference":None,"evidence_sha256":None}
        ])
        report = plan_ai(data)
        self.assertEqual("0.007", report["metered_estimate"]["total_by_currency"]["USD"])
        self.assertEqual("PLANNED", report["status"])
        self.assertFalse(report["execution_authorized"])

    def test_ai_verified_tariff_requires_and_checks_local_digest_bound_evidence(self):
        data = load("ai-bounded-plan.json")
        data["consumption"].update(mode="metered", simulation=True, metered_charges=[{"unit":"cached_input_tokens","quantity":"1000","rate":"0.000001","currency":"USD","observed_on":"2026-11-27","source":"fixture evidence record","evidence_state":"verified","scenario":"base","validity":"current_on_evaluation_date","evidence_reference":"tariff.json","evidence_sha256":None}])
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            evidence = root / "tariff.json"
            evidence.write_text('{"source":"synthetic test tariff record"}', encoding="utf-8")
            data["consumption"]["metered_charges"][0]["evidence_sha256"] = hashlib.sha256(evidence.read_bytes()).hexdigest()
            report = plan_ai(data, root=root)
            self.assertEqual("0.001", report["metered_estimate"]["total_by_currency"]["USD"])
            self.assertTrue(report["metered_estimate"]["charges"][0]["evidence_integrity_verified"])

    def test_ai_unknown_or_future_tariff_is_not_priced_as_zero(self):
        data = load("ai-bounded-plan.json")
        data["consumption"].update(mode="metered", metered_charges=[{"unit":"input_tokens","quantity":"1000","rate":"0.000002","currency":"USD","observed_on":"2026-12-01","source":"future price", "evidence_state":"verified","scenario":"base","validity":"current_on_evaluation_date","evidence_reference":None,"evidence_sha256":None}])
        report = plan_ai(data)
        self.assertEqual("unknown", report["metered_estimate"]["state"])
        self.assertIsNone(report["metered_estimate"]["total_by_currency"])
        self.assertEqual("NEEDS_REVIEW", report["status"])

    def test_ai_host_capability_without_evidence_is_not_available(self):
        data = load("ai-bounded-plan.json")
        data["model"].update(capability_state="unknown", host_verified_effort_levels=["medium"], requested_effort="medium")
        report = plan_ai(data)
        self.assertEqual("NEEDS_REVIEW", report["status"])
        self.assertEqual([], report["model"]["available_effort_levels"])
        self.assertIsNone(report["model"]["recommended_effort"])

    def test_ai_future_host_capability_observation_is_not_available(self):
        data = load("ai-bounded-plan.json")
        data["model"].update(capability_state="verified", capability_evidence=["host-capability"], capability_observations=[{"reference":"host-capability","source":"declared host record","observed_on":"2026-12-01","state":"synthetic","validity":"current_on_evaluation_date","effort_levels":["medium"],"sha256":None}], host_verified_effort_levels=["medium"], requested_effort="medium")
        report = plan_ai(data)
        self.assertEqual("NEEDS_REVIEW", report["status"])
        self.assertEqual([], report["model"]["available_effort_levels"])

    def test_ai_verified_quota_without_evidence_is_invalid(self):
        data = load("ai-bounded-plan.json")
        data["consumption"].update(quota_state="verified", quota_evidence=[])
        self.assertEqual("INVALID", plan_ai(data)["status"])

    def test_ai_metered_estimate_blocks_budget_below_decimal_total(self):
        data = load("ai-bounded-plan.json")
        data["model"].update(capability_state="verified", capability_evidence=["synthetic-host-capability"], capability_observations=[{"reference":"synthetic-host-capability","source":"synthetic host capability fixture","observed_on":"2026-11-27","state":"synthetic","validity":"current_on_evaluation_date","effort_levels":["medium"],"sha256":None}], host_verified_effort_levels=["medium"], requested_effort="medium")
        data["consumption"].update(mode="metered", additional_budget_usd="0.005", requested_additional_usd="0.005", budget_evidence_state="reported", budget_evidence=["synthetic-budget"], simulation=True, metered_charges=[{"unit":"output_tokens","quantity":"1000","rate":"0.00001","currency":"USD","observed_on":"2026-11-27","source":"synthetic tariff fixture","evidence_state":"synthetic","scenario":"base","validity":"current_on_evaluation_date","evidence_reference":None,"evidence_sha256":None}])
        report = plan_ai(data)
        self.assertEqual("BLOCKED", report["status"])
        self.assertEqual("0.01", report["metered_estimate"]["total_by_currency"]["USD"])
        self.assertFalse(report["execution_authorized"])

    def test_ai_mixed_currency_known_positive_spend_blocks_zero_budget_without_fx(self):
        data = load("ai-bounded-plan.json")
        data["consumption"].update(mode="metered", additional_budget_usd="0", budget_evidence_state="verified", budget_evidence=["declared-zero"], simulation=True, metered_charges=[
            {"unit":"input_tokens","quantity":"1000","rate":"0.000001","currency":"EUR","observed_on":"2026-11-27","source":"synthetic rate","evidence_state":"synthetic","scenario":"base","validity":"current_on_evaluation_date","evidence_reference":None,"evidence_sha256":None}
        ])
        report = plan_ai(data)
        self.assertEqual("BLOCKED", report["status"])
        self.assertEqual({"EUR": "0.001"}, report["budget_result"]["scenario_assessments"]["base"]["known_non_usd_subtotals"])
        self.assertEqual("not_performed", report["budget_result"]["scenario_assessments"]["base"]["currency_conversion"])

    def test_ai_unknown_budget_is_not_verified_zero(self):
        data = load("ai-bounded-plan.json")
        data["consumption"].update(mode="metered", additional_budget_usd=None, budget_evidence_state="unknown", budget_evidence=[], metered_charges=[])
        report = plan_ai(data)
        self.assertEqual("NEEDS_REVIEW", report["status"])
        self.assertEqual("unknown", report["budget_result"]["budget_effective_state"])
        self.assertIsNone(report["budget_result"]["declared_authorized_additional_usd"])

    def test_ai_high_scenario_over_budget_blocks_even_when_base_is_below_limit(self):
        data = load("ai-bounded-plan.json")
        data["consumption"].update(mode="metered", additional_budget_usd="0.005", requested_additional_usd="0", budget_evidence_state="reported", budget_evidence=["synthetic-budget"], simulation=True, metered_charges=[
            {"unit":"input_tokens","quantity":"1000","rate":"0.000001","currency":"USD","observed_on":"2026-11-27","source":"synthetic rate","evidence_state":"synthetic","scenario":"base","validity":"current_on_evaluation_date","evidence_reference":None,"evidence_sha256":None},
            {"unit":"output_tokens","quantity":"1000","rate":"0.00001","currency":"USD","observed_on":"2026-11-27","source":"synthetic rate","evidence_state":"synthetic","scenario":"high","validity":"current_on_evaluation_date","evidence_reference":None,"evidence_sha256":None}
        ])
        report = plan_ai(data)
        self.assertEqual("BLOCKED", report["status"])
        self.assertEqual("WITHIN_DECLARED_BUDGET", report["budget_result"]["scenario_assessments"]["base"]["state"])
        self.assertEqual("BLOCKED", report["budget_result"]["scenario_assessments"]["high"]["state"])

    def test_ai_foreign_currency_without_conversion_requires_review_for_positive_budget(self):
        data = load("ai-bounded-plan.json")
        data["consumption"].update(mode="metered", additional_budget_usd="1", requested_additional_usd="0", budget_evidence_state="reported", budget_evidence=["synthetic-budget"], simulation=True, metered_charges=[
            {"unit":"input_tokens","quantity":"1000","rate":"0.000001","currency":"EUR","observed_on":"2026-11-27","source":"synthetic rate","evidence_state":"synthetic","scenario":"base","validity":"current_on_evaluation_date","evidence_reference":None,"evidence_sha256":None}
        ])
        report = plan_ai(data)
        self.assertEqual("NEEDS_REVIEW", report["budget_result"]["state"])
        self.assertEqual("NEEDS_REVIEW", report["budget_result"]["scenario_assessments"]["base"]["state"])
        self.assertFalse(report["execution_authorized"])

    def test_ai_missing_selected_scenario_requires_review_even_when_high_is_priced(self):
        data = load("ai-bounded-plan.json")
        data["consumption"].update(mode="metered", additional_budget_usd="1", requested_additional_usd="0", budget_evidence_state="reported", budget_evidence=["synthetic-budget"], simulation=True, metered_charges=[
            {"unit":"output_tokens","quantity":"1000","rate":"0.00001","currency":"USD","observed_on":"2026-11-27","source":"synthetic rate","evidence_state":"synthetic","scenario":"high","validity":"current_on_evaluation_date","evidence_reference":None,"evidence_sha256":None}
        ])
        report = plan_ai(data)
        self.assertEqual("unknown", report["metered_estimate"]["state"])
        self.assertEqual("NEEDS_REVIEW", report["budget_result"]["state"])

    def test_ai_positive_project_budget_requires_scoped_approval(self):
        data = load("ai-bounded-plan.json")
        data["consumption"].update(additional_budget_usd="2", requested_additional_usd="1", budget_evidence_state="reported", budget_evidence=["budget-claim"], simulation=False, project_id="project-a", destination="local-model")
        report = plan_ai(data)
        self.assertEqual("BLOCKED", report["status"])
        self.assertEqual("BLOCKED", report["budget_result"]["approval"]["status"])
        self.assertFalse(report["budget_result"]["authorization_granted"])

    def test_ai_budget_uses_shared_approval_contract_without_authorizing_execution(self):
        data = load("ai-bounded-plan.json")
        data["consumption"].update(additional_budget_usd="2", requested_additional_usd="1", budget_evidence_state="reported", budget_evidence=["budget-claim"], project_id="ai-approval-fixture", destination="local model", approval_reference="approval.json", included_manual_work_authorized=True)
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            (root / "approval-source.txt").write_text("synthetic AI approval source", encoding="utf-8")
            record = {"schema_version":"1.0.0","approval_id":"ai-approval-fixture","declared_by":{"actor":"Product Owner fixture","role":"product_owner"},"action":"ai-consumption","scope":["project:ai-approval-fixture","plan:fixture-ai-bounded-review"],"destination":"local model","budget":{"currency":"USD","amount":2},"source_reference":"approval-source.txt","valid_from":"2026-11-01T00:00:00Z","expires_at":"2026-12-01T00:00:00Z","authenticity":"not_verified","effective_permission":"not_verified"}
            (root / "approval.json").write_text(json.dumps(record), encoding="utf-8")
            report = plan_ai(data, root=root)
        self.assertEqual("DECLARATION_VALID", report["budget_result"]["approval"]["status"])
        self.assertFalse(report["execution_authorized"])

    def test_tie_and_unequal_score_coverage_require_review(self):
        tied = load("fixture-a-stack.json")
        for score in tied["candidates"][1]["scores"]:
            score["value"] = tied["candidates"][0]["scores"][0]["value"]
        self.assertEqual("NEEDS_REVIEW", evaluate_advice("stack", tied)["status"])
        incomplete = load("fixture-a-stack.json")
        incomplete["candidates"][0]["scores"][0].update(state="unknown", value=None, evidence_ids=[])
        report = evaluate_advice("stack", incomplete)
        self.assertEqual("NEEDS_REVIEW", report["status"])
        self.assertIsNone(report["recommendation"])

    def test_incompatible_architecture_is_excluded_before_scoring(self):
        data = load("fixture-a-stack.json")
        data["domain"] = "architecture"
        for i, cand in enumerate(data["candidates"]):
            cand["candidate_id"] = f"arch-{i}"
            cand["label"] = f"Stack with deployment {i}"
            cand["components"] = {"stack_id": "stack-typescript-node-web", "deployment_id": "deployment-local", "starter_id": None}
            add_synthetic_component_facts(cand, ["stack-typescript-node-web", "deployment-local"])
            pair = {"deployment-local", "stack-typescript-node-web"}
            cand["compatibility"] = [{"reference_id": "deployment-local+stack-typescript-node-web", "status": "incompatible" if i == 0 else "compatible", "rationale": "Synthetic compatibility fixture.", "evidence_ids": [synthetic_pair_evidence(cand, pair)]}]
        report = evaluate_advice("architecture", data)
        self.assertEqual("RECOMMENDED", report["status"])
        self.assertEqual("arch-1", report["recommendation"])
        self.assertEqual("EXCLUDED", next(c["status"] for c in report["candidates"] if c["candidate_id"] == "arch-0"))

    def test_starter_unknown_security_and_license_need_review(self):
        data = load("fixture-a-stack.json")
        data["domain"] = "starter"
        data["candidates"] = data["candidates"][:2]
        data["candidates"][0]["candidate_id"] = "starter-wasp-open-saas"
        data["candidates"][1]["candidate_id"] = "starter-laravel-react"
        for cand in data["candidates"]:
            cand["evidence"] = [item for item in cand["evidence"] if item.get("id", "").endswith("-assessment") or not item.get("dimension")]
            for item in cand["evidence"]:
                if item.get("state") == "synthetic":
                    item["subject_id"] = cand["candidate_id"]
            cand["compatibility"] = []
        report = evaluate_advice("starter", data)
        self.assertEqual("NEEDS_REVIEW", report["status"])
        self.assertIsNone(report["recommendation"])

    def test_architecture_with_external_starter_inherits_unverified_metadata(self):
        data = load("fixture-a-stack.json")
        data["domain"] = "architecture"
        for i, candidate in enumerate(data["candidates"]):
            candidate["candidate_id"] = f"arch-starter-{i}"
            candidate["label"] = f"Architecture {i}"
            starter = "starter-wasp-open-saas" if i == 0 else "starter-nextjs-saas"
            candidate["components"] = {"stack_id": "stack-typescript-node-web", "deployment_id": None, "starter_id": starter}
            add_synthetic_component_facts(candidate, ["stack-typescript-node-web"])
            pair = {"stack-typescript-node-web", starter}
            candidate["compatibility"] = [{"reference_id": f"stack-typescript-node-web+{starter}", "status": "compatible", "rationale": "Synthetic input only.", "evidence_ids": [synthetic_pair_evidence(candidate, pair)]}]
        self.assertEqual("NEEDS_REVIEW", evaluate_advice("architecture", data)["status"])

    def test_no_external_starter_can_be_recommended_as_an_explicit_approach(self):
        data = load("fixture-a-stack.json")
        data["domain"] = "starter"
        data["candidates"] = data["candidates"][:2]
        for index, candidate in enumerate(data["candidates"]):
            candidate["candidate_id"] = "starter-none" if index == 0 else "starter-wasp-open-saas"
            candidate["evidence"] = [item for item in candidate["evidence"] if item.get("id", "").endswith("-assessment") or not item.get("dimension")]
            for item in candidate["evidence"]:
                if item.get("state") == "synthetic":
                    item["subject_id"] = candidate["candidate_id"]
            candidate["compatibility"] = []
            if index == 1:
                candidate["requirements"][0]["status"] = "not_satisfied"
        report = evaluate_advice("starter", data)
        self.assertEqual("RECOMMENDED", report["status"])
        self.assertEqual("starter-none", report["recommendation"])
        self.assertTrue(any("synthetic fixture" in warning for warning in report["warnings"]))

    def test_cicd_estimate_uses_runner_specific_rates_and_unknown_shared_account(self):
        report = estimate_cicd(load("cicd-shared-quota.json"))
        self.assertEqual("NEEDS_REVIEW", report["status"])
        self.assertFalse(report["remote_execution_authorized"])
        self.assertGreater(float(report["scenarios"]["proposed"]["base"]["gross_total_usd"]), 0)
        self.assertIsNone(report["scenarios"]["proposed"]["base"]["incremental_additional_usd"])

    def test_cicd_known_cost_exceeding_zero_budget_blocks(self):
        data = load("cicd-shared-quota.json")
        data["shared_usage"].update(included_compute_usd="0", other_repositories_usd="0", project_other_usage_usd="0", evidence_state="synthetic", evidence=["synthetic-account-usage-input"], observed_on="2026-11-27", validity="current_on_evaluation_date")
        report = estimate_cicd(data)
        self.assertEqual("BLOCKED", report["status"])
        self.assertTrue(report["scenarios"]["proposed"]["base"]["budget_exceeded"])

    def test_cicd_audit_detects_security_gate_removal(self):
        data = load("cicd-shared-quota.json")
        data["proposed"]["jobs"][0]["security_gates"] = []
        report = audit_cicd(data)
        self.assertEqual("BLOCKED", report["status"])
        self.assertFalse(report["remote_execution_authorized"])
        self.assertTrue(any(row.get("security_gate_change") == "removed" for row in report["changes"]))

    def test_cicd_rates_are_runner_specific_and_storage_is_separate(self):
        data = load("cicd-shared-quota.json")
        data["proposed"]["jobs"][0]["runner_sku"] = "actions_windows"
        data["proposed"]["storage"]["artifact_gb_month"] = 1
        report = estimate_cicd(data)
        base = report["scenarios"]["proposed"]["base"]
        self.assertEqual("0.25", base["storage_gross_usd"])
        self.assertIsNone(base["incremental_additional_usd"])
        self.assertTrue(base["storage_positive_usage"])
        self.assertGreater(base["jobs"][0]["compute_usd"], "0.02")

    def test_unknown_storage_is_not_reported_as_zero_cost(self):
        data = load("cicd-shared-quota.json")
        data["proposed"]["storage"]["evidence_state"] = "unknown"
        report = estimate_cicd(data)
        self.assertIsNone(report["scenarios"]["proposed"]["base"]["storage_gross_usd"])
        self.assertIn("artifact_gb_month", report["scenarios"]["proposed"]["base"]["unknown_storage"])

    def test_null_storage_preserves_compute_but_propagates_unknown_total_and_delta(self):
        data = load("cicd-shared-quota.json")
        data["shared_usage"].update(included_compute_usd="0", other_repositories_usd="0", project_other_usage_usd="0", evidence_state="synthetic", evidence=["synthetic-shared"], observed_on="2026-11-27", validity="current_on_evaluation_date")
        data["baseline"]["storage"].update(artifact_gb_month=0, cache_gb_month=0, custom_image_gb_month=0)
        data["proposed"]["storage"]["artifact_gb_month"] = None
        report = estimate_cicd(data)
        proposed = report["scenarios"]["proposed"]["base"]
        self.assertEqual("unknown", proposed["storage_usage_state"])
        self.assertIsNotNone(proposed["compute_gross_usd"])
        self.assertIsNone(proposed["gross_total_usd"])
        self.assertIsNotNone(report["comparison"]["base"]["incremental_compute_overage_usd"])
        self.assertIsNone(report["comparison"]["base"]["incremental_additional_usd"])

    def test_unknown_storage_evidence_is_not_treated_as_known_zero(self):
        data = load("cicd-shared-quota.json")
        data["shared_usage"].update(included_compute_usd="0", other_repositories_usd="0", project_other_usage_usd="0", evidence_state="synthetic", evidence=["synthetic-shared"], observed_on="2026-11-27", validity="current_on_evaluation_date")
        for pipe in (data["baseline"], data["proposed"]):
            pipe["storage"].update(artifact_gb_month=0, cache_gb_month=0, custom_image_gb_month=0)
        data["proposed"]["storage"]["evidence_state"] = "unknown"
        report = estimate_cicd(data)
        self.assertEqual("known_zero", report["scenarios"]["baseline"]["base"]["storage_usage_state"])
        self.assertEqual("unknown", report["scenarios"]["proposed"]["base"]["storage_usage_state"])
        self.assertIsNone(report["scenarios"]["proposed"]["base"]["account_total_overage_usd"])
        self.assertIsNone(report["comparison"]["base"]["incremental_additional_usd"])

    def test_unknown_budget_evidence_does_not_authorize_zero(self):
        data = load("cicd-shared-quota.json")
        data["budget"]["evidence_state"] = "unknown"
        data["budget"]["additional_usd"] = "0"
        data["shared_usage"].update(included_compute_usd="0", other_repositories_usd="0", project_other_usage_usd="0", evidence_state="verified", evidence=["synthetic-account-usage-input"], observed_on="2026-11-27", validity="current_on_evaluation_date")
        self.assertEqual("NEEDS_REVIEW", estimate_cicd(data)["status"])

    def test_ci_verified_account_usage_requires_current_digest_bound_local_evidence(self):
        data = load("cicd-shared-quota.json")
        data["context"]["simulation"] = False
        data["shared_usage"].update(included_compute_usd="12", other_repositories_usd="0", project_other_usage_usd="0", evidence_state="verified", evidence=["account-observation"], observed_on="2026-11-27", validity="current_on_evaluation_date", account_evidence_reference="account-usage.json", account_evidence_sha256=None)
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            evidence = root / "account-usage.json"
            evidence.write_text('{"observed_on":"2026-11-27","included_compute_usd":"12"}', encoding="utf-8")
            data["shared_usage"]["account_evidence_sha256"] = hashlib.sha256(evidence.read_bytes()).hexdigest()
            report = estimate_cicd(data, root=root)
        self.assertEqual("integrity_checked_declaration", report["shared_usage"]["evidence_validation"]["effective_state"])
        self.assertFalse(report["shared_usage"]["evidence_validation"]["authenticity"] == "verified")
        self.assertEqual("ESTIMATED", report["status"])

    def test_ci_positive_budget_reuses_scoped_approval_without_granting_permission(self):
        data = load("cicd-shared-quota.json")
        data["context"].update(simulation=False, project_id="approval-fixture")
        data["budget"].update(additional_usd="2", requested_additional_usd="1", evidence_state="reported", evidence=["budget-claim"], approval_reference="approval.json", destination="CI/CD")
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            source = root / "approval-source.txt"
            source.write_text("synthetic approval source record", encoding="utf-8")
            approval = {"schema_version":"1.0.0","approval_id":"approval-fixture","declared_by":{"actor":"Product Owner fixture","role":"product_owner"},"action":"budget","scope":["project:approval-fixture","plan:fixture-cicd-zero-budget"],"destination":"CI/CD","budget":{"currency":"USD","amount":2},"source_reference":"approval-source.txt","valid_from":"2026-11-01T00:00:00Z","expires_at":"2026-12-01T00:00:00Z","authenticity":"not_verified","effective_permission":"not_verified"}
            (root / "approval.json").write_text(json.dumps(approval), encoding="utf-8")
            valid = estimate_cicd(data, root=root)
            self.assertEqual("DECLARATION_VALID", valid["budget"]["approval"]["status"])
            self.assertFalse(valid["authorization_granted"])
            for case in ("expired", "revoked", "amount", "scope"):
                record = json.loads(json.dumps(approval))
                if case == "expired": record["expires_at"] = "2026-11-27T12:00:00Z"
                if case == "revoked": record["revocation"] = {"revoked_at":"2026-11-27T12:00:00Z","reason":"synthetic test revocation"}
                if case == "amount": record["budget"]["amount"] = 0.5
                if case == "scope": record["scope"] = ["project:approval-fixture"]
                (root / "approval.json").write_text(json.dumps(record), encoding="utf-8")
                blocked = estimate_cicd(data, root=root)
                self.assertEqual("BLOCKED", blocked["budget"]["approval"]["status"], case)

    def test_ci_missing_budget_defaults_to_zero_without_mutating_input(self):
        data = load("cicd-shared-quota.json")
        data["budget"].pop("additional_usd")
        original = json.loads(json.dumps(data))
        report = estimate_cicd(data)
        self.assertTrue(report["budget"]["budget_defaulted_to_zero"])
        self.assertEqual("0", report["budget"]["declared_authorized_additional_usd"])
        self.assertEqual(original, data)

    def test_ai_plan_does_not_infer_quota_or_authorize_execution(self):
        report = plan_ai(load("ai-bounded-plan.json"))
        self.assertEqual("NEEDS_REVIEW", report["status"])
        self.assertFalse(report["execution_authorized"])
        self.assertEqual("medium", report["model"]["minimum_effort_for_declared_risk"])

    def test_ai_plan_rejects_retry_count_outside_iteration_budget(self):
        data = load("ai-bounded-plan.json")
        data["limits"]["maximum_retries"] = data["limits"]["maximum_iterations"]
        self.assertEqual("INVALID", plan_ai(data)["status"])
        data["limits"]["maximum_retries"] = 3
        data["limits"]["maximum_iterations"] = 5
        self.assertEqual("INVALID", plan_ai(data)["status"])

    def test_ai_plan_blocks_positive_additional_spend(self):
        data = load("ai-bounded-plan.json")
        data["consumption"].update(mode="metered", additional_budget_usd="0.01", quota_state="verified", quota_evidence=["synthetic-quota-declaration"])
        report = plan_ai(data)
        self.assertEqual("BLOCKED", report["status"])
        self.assertFalse(report["execution_authorized"])

    def test_ai_effort_below_risk_minimum_requires_review_without_switching(self):
        data = load("ai-bounded-plan.json")
        data["task"].update(risk="critical", complexity="very_high")
        data["consumption"]["simulation"] = True
        data["model"].update(requested_effort="low", capability_state="verified", capability_evidence=["synthetic-host-capability-declaration"], capability_observations=[{"reference":"synthetic-host-capability-declaration","source":"synthetic host capability fixture","observed_on":"2026-11-27","state":"synthetic","validity":"current_on_evaluation_date","effort_levels":["low","medium","high"],"sha256":None}], host_verified_effort_levels=["low", "medium", "high"])
        report = plan_ai(data)
        self.assertEqual("NEEDS_REVIEW", report["status"])
        self.assertEqual("low", report["model"]["requested_effort"])
        self.assertEqual("high", report["model"]["minimum_effort_for_declared_risk"])

    def test_pre_authorized_included_manual_plan_does_not_claim_unknown_balance(self):
        data = load("ai-bounded-plan.json")
        data["consumption"]["simulation"] = True
        data["model"].update(capability_state="verified", capability_evidence=["synthetic-host-capability-declaration"], capability_observations=[{"reference":"synthetic-host-capability-declaration","source":"synthetic host capability fixture","observed_on":"2026-11-27","state":"synthetic","validity":"current_on_evaluation_date","effort_levels":["medium"],"sha256":None}], host_verified_effort_levels=["medium"], requested_effort="medium")
        report = plan_ai(data)
        self.assertEqual("PLANNED", report["status"])
        self.assertEqual("unknown", report["consumption"]["quota_state"])
        self.assertFalse(report["execution_authorized"])

    def test_ai_missing_budget_defaults_to_zero_without_mutating_input(self):
        data = load("ai-bounded-plan.json")
        data["consumption"].pop("additional_budget_usd")
        original = json.loads(json.dumps(data))
        report = plan_ai(data)
        self.assertTrue(report["budget_result"]["budget_defaulted_to_zero"])
        self.assertEqual("0", report["budget_result"]["declared_authorized_additional_usd"])
        self.assertEqual(original, data)


if __name__ == "__main__":
    unittest.main()
