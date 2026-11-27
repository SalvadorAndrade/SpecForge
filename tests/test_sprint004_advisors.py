from __future__ import annotations

import json
from pathlib import Path
import unittest

from jsonschema import Draft202012Validator

from specforge.advisors import evaluate_advice, load_candidate_catalog, validate_candidate_catalog
from specforge.contracts import packaged_schema
from specforge.governance import audit_cicd, estimate_cicd, plan_ai

FIXTURES = Path(__file__).parent / "fixtures" / "sprint-004"


def load(name):
    return json.loads((FIXTURES / name).read_text(encoding="utf-8"))


def add_synthetic_component_facts(assessment, component_ids):
    catalog, _ = load_candidate_catalog()
    candidates = {item["id"]: item for item in catalog["candidates"]}
    assessment["evidence"] = [item for item in assessment["evidence"] if not item.get("dimension")]
    for candidate_id in component_ids:
        candidate = candidates[candidate_id]
        for dimension, value in candidate["attributes"].items():
            if value != "UNKNOWN":
                continue
            assessment["evidence"].append({"id": f"fixture-{candidate_id}-dimension-{dimension}", "claim": f"Synthetic-only {dimension} scenario.", "value": "synthetic scoped evaluation", "state": "synthetic", "source": None, "observed_on": "2026-11-27", "revision": "fixture-v1", "validity": "synthetic_fixture", "limitations": ["Synthetic evaluation only."], "confidence": None, "dimension": dimension, "subject_id": candidate_id})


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
            candidate["evidence"] = [item for item in candidate["evidence"] if not item.get("dimension")]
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
            candidate["compatibility"] = [{"reference_id": f"{ids[index]}+stack-typescript-node-web", "status": "compatible" if index == 0 else "incompatible", "rationale": "Synthetic fixture compatibility only.", "evidence_ids": [candidate["evidence"][0]["id"]]}]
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
            cand["compatibility"] = [{"reference_id": "deployment-local+stack-typescript-node-web", "status": "incompatible" if i == 0 else "compatible", "rationale": "Synthetic compatibility fixture.", "evidence_ids": [cand["evidence"][0]["id"]]}]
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
            cand["evidence"] = [item for item in cand["evidence"] if not item.get("dimension")]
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
            candidate["compatibility"] = [{"reference_id": f"stack-typescript-node-web+{starter}", "status": "compatible", "rationale": "Synthetic input only.", "evidence_ids": [candidate["evidence"][0]["id"]]}]
        self.assertEqual("NEEDS_REVIEW", evaluate_advice("architecture", data)["status"])

    def test_no_external_starter_can_be_recommended_as_an_explicit_approach(self):
        data = load("fixture-a-stack.json")
        data["domain"] = "starter"
        data["candidates"] = data["candidates"][:2]
        for index, candidate in enumerate(data["candidates"]):
            candidate["candidate_id"] = "starter-none" if index == 0 else "starter-wasp-open-saas"
            candidate["evidence"] = [item for item in candidate["evidence"] if not item.get("dimension")]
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
        data["shared_usage"].update(included_compute_usd="0", other_repositories_usd="0", project_other_usage_usd="0", evidence_state="verified")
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

    def test_unknown_budget_evidence_does_not_authorize_zero(self):
        data = load("cicd-shared-quota.json")
        data["budget"]["evidence_state"] = "unknown"
        data["budget"]["additional_usd"] = "0"
        data["shared_usage"].update(included_compute_usd="0", other_repositories_usd="0", project_other_usage_usd="0", evidence_state="verified")
        self.assertEqual("NEEDS_REVIEW", estimate_cicd(data)["status"])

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
        data["consumption"].update(mode="metered", additional_budget_usd="0.01", quota_state="verified")
        report = plan_ai(data)
        self.assertEqual("BLOCKED", report["status"])
        self.assertFalse(report["execution_authorized"])

    def test_ai_effort_below_risk_minimum_requires_review_without_switching(self):
        data = load("ai-bounded-plan.json")
        data["task"].update(risk="critical", complexity="very_high")
        data["model"].update(requested_effort="low", capability_state="verified", host_verified_effort_levels=["low", "medium", "high"])
        report = plan_ai(data)
        self.assertEqual("NEEDS_REVIEW", report["status"])
        self.assertEqual("low", report["model"]["requested_effort"])
        self.assertEqual("high", report["model"]["minimum_effort_for_declared_risk"])

    def test_pre_authorized_included_manual_plan_does_not_claim_unknown_balance(self):
        data = load("ai-bounded-plan.json")
        data["model"].update(capability_state="verified", host_verified_effort_levels=["medium"], requested_effort="medium")
        report = plan_ai(data)
        self.assertEqual("PLANNED", report["status"])
        self.assertEqual("unknown", report["consumption"]["quota_state"])
        self.assertFalse(report["execution_authorized"])


if __name__ == "__main__":
    unittest.main()
