from __future__ import annotations

import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from specforge.approvals import validate_approval
from specforge.contracts import check_schema, packaged_schema, read_json, validate
from specforge.discovery import analyze_discovery
from specforge.manifest import _load_manifest_schema, validate_manifest
from specforge.readiness import evaluate_readiness
from specforge.references import validate_references
from tests.helpers import commit_all, init_repo, save_checkpoint


ROOT = Path(__file__).resolve().parents[1]


def fixture(path: str):
    return read_json(ROOT / path)


class DiscoveryReadinessTests(unittest.TestCase):
    def run_cli(self, *args: str):
        return subprocess.run([sys.executable, "-m", "specforge", *args], cwd=ROOT, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=20, check=False)

    def test_all_new_and_canonical_schemas_pass_meta_schema(self):
        for name in ("discovery-brief.schema.json", "approval-evidence.schema.json", "readiness-profile.schema.json", "context-checkpoint.schema.json", "context-handoff-v1.1.schema.json"):
            with self.subTest(name=name):
                check_schema(packaged_schema(name))
        check_schema(read_json(ROOT / "schemas/project-manifest.schema.json"))

    def test_manifest_schema_falls_back_to_installed_wheel_data(self):
        with tempfile.TemporaryDirectory() as temporary:
            base = Path(temporary)
            target_project = base / "target-project"
            target_project.mkdir()
            installed = base / "share/specforge/schemas/project-manifest.schema.json"
            installed.parent.mkdir(parents=True)
            shutil.copy2(ROOT / "schemas/project-manifest.schema.json", installed)
            with patch("specforge.manifest.get_path", return_value=str(base)):
                schema, source = _load_manifest_schema(target_project)
        self.assertEqual("installed-package", source)
        self.assertEqual("1.0.0", schema["$id"].split(":")[-1])

    def test_discovery_complete_and_incomplete_briefs_are_distinguished(self):
        complete = analyze_discovery(fixture("examples/discovery/brief.sufficient.json"))
        incomplete = analyze_discovery(fixture("examples/discovery/brief.incomplete.json"))
        invalid = analyze_discovery(fixture("examples/discovery/brief.invalid-unknown-field.json"))
        self.assertEqual("COMPLETE", complete["status"])
        self.assertFalse(complete["readiness_granted"])
        self.assertEqual("NEEDS_INPUT", incomplete["status"])
        self.assertEqual("INVALID", invalid["status"])
        self.assertIn("project.problem", incomplete["missing"])
        self.assertTrue(any(item["blocking"] for item in incomplete["questions"]))

    def test_explicit_decision_conflict_is_detected(self):
        result = analyze_discovery(fixture("examples/discovery/brief.contradictory.json"))
        self.assertEqual("NEEDS_INPUT", result["status"])
        self.assertTrue(any("manifest.stack" in item["description"] for item in result["contradictions"]))

    def test_discovery_not_applicable_decision_needs_evidence_reference(self):
        brief = fixture("examples/discovery/brief.sufficient.json")
        brief["scope"].pop("mvp")
        # A non-applicability record without an evidence reference cannot clear a required field.
        brief["decision_register"][0].pop("evidence_reference")
        result = analyze_discovery(brief, ["scope.mvp"])
        self.assertEqual("NEEDS_INPUT", result["status"])

    def test_manifest_structural_and_semantic_cases(self):
        root = ROOT
        valid = validate_manifest(root, fixture("examples/manifests/project.valid.json"))
        approved = validate_manifest(root, fixture("examples/manifests/project.approved-components.json"), as_of="2026-11-26T00:00:00Z")
        duplicate = validate_manifest(root, fixture("examples/manifests/project.semantic-duplicate-skill-ids.json"))
        budget = fixture("examples/manifests/project.valid.json")
        budget["budgets"]["ai"]["additional_monthly_usd"] = 1
        empty = fixture("examples/manifests/project.valid.json")
        empty["project"]["name"] = "   "
        derived = fixture("examples/manifests/project.valid.json")
        derived["readiness"] = {"status": "ready"}
        accepted_risk = fixture("examples/manifests/project.approved-components.json")
        accepted_risk["starter"]["security_review"]["status"] = "accepted-risk"
        accepted_risk["starter"]["security_review"].pop("approval_reference", None)
        self.assertEqual("VALID", valid["status"])
        self.assertEqual("VALID", approved["status"])
        self.assertEqual("not_verified", approved["approval_authenticity"])
        self.assertEqual("INVALID", duplicate["status"])
        self.assertTrue(any("duplicate identifier" in error for error in duplicate["semantic_errors"]))
        self.assertEqual("INVALID", validate_manifest(root, budget)["status"])
        self.assertEqual("INVALID", validate_manifest(root, empty)["status"])
        self.assertEqual("INVALID", validate_manifest(root, derived)["status"])
        self.assertEqual("INVALID", validate_manifest(root, accepted_risk)["status"])

    def test_all_named_invalid_manifest_fixtures_are_rejected(self):
        for path in sorted((ROOT / "examples/manifests").glob("project.invalid*.json")):
            with self.subTest(path=path.name):
                self.assertEqual("INVALID", validate_manifest(ROOT, read_json(path))["status"])

    def test_discovery_positive_budget_requires_matching_declared_approval(self):
        profile = fixture("examples/readiness/profile.automation-local-read.json")
        brief = fixture("examples/discovery/brief.sufficient.json")
        brief["budget"] = {"additional_usd": 10, "approval_reference": "examples/manifests/approvals/discovery-budget.json"}
        result = evaluate_readiness(ROOT, "G0", profile=profile, discovery=brief, as_of="2026-11-26T00:00:00Z")
        budget_check = next(item for item in result["checks"] if item["id"] == "G0-ADDITIONAL-BUDGET-APPROVAL")
        self.assertEqual("NEEDS_REVIEW", result["status"])
        self.assertEqual("NEEDS_REVIEW", budget_check["status"])

    def test_manifest_uri_format_is_asserted_explicitly(self):
        manifest = fixture("examples/manifests/project.valid.json")
        manifest["skills"][0]["source"] = "https://example.org/bad path"
        report = validate_manifest(ROOT, manifest)
        self.assertEqual("INVALID", report["status"])
        self.assertTrue(any("uri" in error.lower() for error in report["errors"]))
        unsupported = {"type": "string", "format": "future-format"}
        with self.assertRaises(Exception):
            validate(unsupported, "anything")

    def test_approval_expiry_revocation_and_scope_are_fail_closed(self):
        common = {"expected_action": "manifest.stack.approve", "project_id": "sample-automation", "required_role": "product_owner", "required_scope": ("selection:stack",), "as_of": "2026-11-26T00:00:00Z"}
        expired = validate_approval(ROOT, "examples/manifests/approvals/expired.json", **common)
        revoked = validate_approval(ROOT, "examples/manifests/approvals/revoked.json", **common)
        scope = validate_approval(ROOT, "examples/manifests/approvals/out-of-scope.json", **common)
        self.assertEqual("BLOCKED", expired["status"])
        self.assertEqual("BLOCKED", revoked["status"])
        self.assertEqual("BLOCKED", scope["status"])

    def test_readiness_local_read_can_be_ready_without_deployment(self):
        profile = fixture("examples/readiness/profile.automation-local-read.json")
        discovery = fixture("examples/discovery/brief.sufficient.json")
        manifest = fixture("examples/manifests/project.valid.json")
        manifest["readiness_profile"] = profile["profile_id"]
        g0 = evaluate_readiness(ROOT, "G0", profile=profile, discovery=discovery)
        g1 = evaluate_readiness(ROOT, "G1", profile=profile, discovery=discovery, manifest=manifest)
        g2 = evaluate_readiness(ROOT, "G2", profile=profile, discovery=discovery, manifest=manifest)
        self.assertEqual("READY", g0["status"])
        self.assertEqual("READY", g1["status"])
        self.assertEqual("READY", g2["status"])
        self.assertFalse(g2["authorization_granted"])
        deployment = next(item for item in g1["checks"] if item["id"] == "G1-DEPLOYMENT")
        self.assertEqual("NOT_APPLICABLE", deployment["status"])

    def test_readiness_rejects_conflicting_manifest_decision(self):
        profile = fixture("examples/readiness/profile.automation-local-read.json")
        discovery = fixture("examples/discovery/brief.sufficient.json")
        discovery["decision_register"][0]["status"] = "approved"
        discovery["decision_register"][0]["evidence_reference"] = "examples/manifests/approvals/deployment.json"
        manifest = fixture("examples/manifests/project.valid.json")
        result = evaluate_readiness(ROOT, "G1", profile=profile, discovery=discovery, manifest=manifest)
        self.assertEqual("BLOCKED", result["status"])
        check = next(item for item in result["checks"] if item["id"] == "G1-DECISION-DEPLOYMENT")
        self.assertEqual("FAIL", check["status"])

    def test_readiness_profiles_consider_type_maturity_risk_and_activity(self):
        profile = fixture("examples/readiness/profile.web-high-risk-deploy.json")
        discovery = fixture("examples/discovery/brief.sufficient.json")
        result = evaluate_readiness(ROOT, "G0", profile=profile, discovery=discovery)
        self.assertEqual("BLOCKED", result["status"])
        failed = {item["id"] for item in result["checks"] if item["status"] == "FAIL"}
        self.assertIn("G0-PROFILE-PROJECT_TYPE", failed)
        self.assertIn("G0-PROFILE-MATURITY", failed)
        self.assertIn("G0-PROFILE-RISK_CLASSIFICATION", failed)

    def test_manifest_approval_declarations_require_independent_review_for_g1(self):
        profile = fixture("examples/readiness/profile.automation-implementation.json")
        manifest = fixture("examples/manifests/project.approved-components.json")
        manifest["readiness_profile"] = profile["profile_id"]
        discovery = fixture("examples/discovery/brief.sufficient.json")
        discovery["decision_register"][0]["status"] = "approved"
        discovery["decision_register"][0]["evidence_reference"] = "examples/manifests/approvals/deployment.json"
        result = evaluate_readiness(ROOT, "G1", profile=profile, discovery=discovery, manifest=manifest, as_of="2026-11-26T00:00:00Z")
        self.assertEqual("NEEDS_REVIEW", result["status"])
        self.assertTrue(any("authenticity is unverified" in item["reason"] for item in result["checks"]))

    def test_g2_unverified_scope_declaration_never_grants_permission(self):
        profile = fixture("examples/readiness/profile.automation-implementation.json")
        manifest = fixture("examples/manifests/project.approved-components.json")
        manifest["readiness_profile"] = profile["profile_id"]
        discovery = fixture("examples/discovery/brief.sufficient.json")
        discovery["decision_register"][0]["status"] = "approved"
        discovery["decision_register"][0]["evidence_reference"] = "examples/manifests/approvals/deployment.json"
        result = evaluate_readiness(ROOT, "G2", profile=profile, discovery=discovery, manifest=manifest, as_of="2026-11-26T00:00:00Z")
        auth_check = next(item for item in result["checks"] if item["id"] == "G2-SCOPE-AUTHORIZATION")
        self.assertEqual("NEEDS_REVIEW", auth_check["status"])
        self.assertFalse(result["authorization_granted"])
        self.assertEqual("not_checked", result["effective_permissions"])

    def test_g2_reuses_context_engine_restore(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = init_repo(Path(temporary) / "repo")
            (root / "schemas").mkdir()
            shutil.copy2(ROOT / "schemas/project-manifest.schema.json", root / "schemas/project-manifest.schema.json")
            for relative in ("docs/product/vision.md", "docs/architecture/overview.md", "docs/architecture/project-manifest.md", "docs/specifications/acceptance.md"):
                destination = root / relative
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(ROOT / relative, destination)
            manifest = fixture("examples/manifests/project.valid.json")
            profile = fixture("examples/readiness/profile.automation-local-read.json")
            profile["require_context"] = True
            manifest["readiness_profile"] = profile["profile_id"]
            sample_path = root / "examples/manifests/project.valid.json"
            sample_path.parent.mkdir(parents=True)
            sample_path.write_text(json.dumps(manifest), encoding="utf-8")
            (root / "docs/product/vision.md").parent.mkdir(parents=True, exist_ok=True)
            commit_all(root, "test: prepare readiness project")
            save_checkpoint(root)
            commit_all(root, "test: persist readiness context")
            discovery = fixture("examples/discovery/brief.sufficient.json")
            result = evaluate_readiness(root, "G2", profile=profile, discovery=discovery, manifest=manifest)
            context_check = next(item for item in result["checks"] if item["id"] == "G2-CURRENT-CONTEXT")
            self.assertEqual("PASS", context_check["status"])
            self.assertEqual("READY", result["status"])

    def test_unimplemented_gates_are_never_ready(self):
        result = evaluate_readiness(ROOT, "G3", profile=fixture("examples/readiness/profile.automation-local-read.json"))
        self.assertEqual("BLOCKED", result["status"])
        self.assertFalse(result["implemented"])

    def test_cli_discovery_manifest_and_readiness_commands(self):
        incomplete = self.run_cli("discover", "--input", "examples/discovery/brief.incomplete.json", "--json")
        manifest = self.run_cli("manifest", "validate", "--input", "examples/manifests/project.valid.json", "--json")
        gate = self.run_cli("readiness", "evaluate", "--gate", "G0", "--profile", "examples/readiness/profile.automation-local-read.json", "--discovery", "examples/discovery/brief.sufficient.json", "--json")
        unimplemented = self.run_cli("readiness", "evaluate", "--gate", "G3", "--profile", "examples/readiness/profile.automation-local-read.json", "--json")
        self.assertEqual(3, incomplete.returncode)
        self.assertEqual("NEEDS_INPUT", json.loads(incomplete.stdout)["status"])
        self.assertEqual(0, manifest.returncode, manifest.stdout + manifest.stderr)
        self.assertEqual("VALID", json.loads(manifest.stdout)["status"])
        self.assertEqual(0, gate.returncode, gate.stdout + gate.stderr)
        self.assertEqual("READY", json.loads(gate.stdout)["status"])
        self.assertEqual(5, unimplemented.returncode)
        self.assertEqual("BLOCKED", json.loads(unimplemented.stdout)["status"])

    def test_reference_hash_and_symlink_escape(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = init_repo(Path(temporary) / "repo")
            evidence = root / "evidence.txt"
            evidence.write_text("known evidence\n", encoding="utf-8")
            evidence_commit = commit_all(root, "test: add evidence")
            digest = hashlib.sha256(evidence.read_bytes()).hexdigest()
            good = validate_references(root, [{"path": "evidence.txt", "purpose": "test", "sha256": digest, "source_commit": evidence_commit}])
            self.assertEqual("READY", good["status"])
            missing_digest = validate_references(root, [{"path": "evidence.txt", "purpose": "test"}])
            self.assertEqual("NEEDS_REVIEW", missing_digest["status"])
            evidence.write_text("changed evidence\n", encoding="utf-8")
            dirty = validate_references(root, [{"path": "evidence.txt", "purpose": "test", "sha256": digest}])
            self.assertEqual("NEEDS_REVIEW", dirty["status"])
            commit_all(root, "test: record changed evidence")
            stale = validate_references(root, [{"path": "evidence.txt", "purpose": "test", "sha256": digest}])
            self.assertEqual("STALE", stale["status"])
            outside = Path(temporary) / "outside.txt"
            outside.write_text("outside\n", encoding="utf-8")
            link = root / "escape.txt"
            try:
                link.symlink_to(outside)
            except (OSError, NotImplementedError):
                self.skipTest("symlink creation is unavailable on this platform")
            escaped = validate_references(root, [{"path": "escape.txt", "purpose": "escape", "sha256": hashlib.sha256(b"outside\n").hexdigest()}])
            self.assertEqual("BLOCKED", escaped["status"])


if __name__ == "__main__":
    unittest.main()
