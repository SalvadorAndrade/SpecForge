from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
import unittest
from unittest.mock import patch

from specforge.approval_engine import NAMESPACE, _evaluate_restrictions, _github_slug, _trusted_system_executable, inspect_permission, observed_executor_identity, subject_digest, verify_approval_v2
from specforge import assurance as assurance_module
from specforge.assurance import declaration_assurance, load_assurance_policy
from specforge.context.common import ContextError, canonical_json
from specforge.contracts import check_schema, packaged_schema, validate
from specforge.git.inspector import GitInspector
from specforge.readiness import _effective_controls, _manifest_gate, _readiness_gate
from tests.helpers import init_repo


ROOT = Path(__file__).resolve().parents[1]


class ApprovalEngineTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.base = Path(self.temporary.name)
        self.root = init_repo(self.base / "project")
        self.signing_dir = self.base / "signing"
        self.signing_dir.mkdir()
        self.private_key = self.signing_dir / "approver"
        self.public_key = self.signing_dir / "approver.pub"
        self.available = bool(shutil.which("ssh-keygen"))
        if self.available:
            result = subprocess.run([shutil.which("ssh-keygen"), "-q", "-t", "ed25519", "-N", "", "-f", str(self.private_key)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=10, check=False)
            self.available = result.returncode == 0
        self.principal = "po-fixture@example.invalid"
        self.repository = GitInspector(self.root).inspect().repository_identity
        self.reference = ".specforge/approvals/sprint.json"
        self.path = self.root / self.reference
        self.path.parent.mkdir(parents=True)
        self.payload = self.make_payload()
        self.write_and_sign()
        self.allowed_signers = self.signing_dir / "allowed_signers"
        if self.available:
            key = self.public_key.read_text(encoding="utf-8").strip().split()
            self.allowed_signers.write_text(f'{self.principal} namespaces="{NAMESPACE}" {key[0]} {key[1]}\n', encoding="utf-8")
        self.policy = self.signing_dir / "trust.json"
        self.write_policy()

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def make_payload(self) -> dict:
        payload = {
            "schema_version": "2.0.0",
            "approval_id": "approval-fixture-001",
            "project_id": "synthetic-project",
            "repository_identity": self.repository,
            "approver": {"principal": self.principal, "role": "product_owner"},
            "executor": f"uid:{os.geteuid() if hasattr(os, 'geteuid') else os.getuid()}",
            "scope": {"sprint_ids": ["S008"], "task_ids": ["S008-01", "S008-02"], "labels": ["activity:implementation"], "operations": ["scope.local_implementation"], "subject_digest": "0" * 64},
            "destination": {"repository_identity": self.repository, "branch": "main", "target": "repository-root"},
            "budget": {"currency": "USD", "amount": 0},
            "validity": {"valid_from": "2026-12-01T00:00:00Z", "expires_at": "2027-01-01T00:00:00Z"},
            "restrictions": {"items": ["no-merge", "no-release"]},
            "reuse": {"mode": "reusable_scope", "operation_id": None},
        }
        payload["scope"]["subject_digest"] = subject_digest(payload)
        return payload

    def write_and_sign(self) -> None:
        self.write_approval(self.reference, self.payload)

    def write_approval(self, reference: str, payload: dict) -> None:
        target = self.root / reference
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(canonical_json(payload))
        if not self.available:
            return
        message = self.signing_dir / "message.json"
        message.write_bytes(canonical_json(payload))
        message.with_suffix(".json.sig").unlink(missing_ok=True)
        signed = subprocess.run([shutil.which("ssh-keygen"), "-Y", "sign", "-f", str(self.private_key), "-n", NAMESPACE, str(message)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=10, check=False)
        self.assertEqual(0, signed.returncode, signed.stderr.decode("utf-8", "replace"))
        (self.root / (reference + ".sig")).write_bytes(message.with_suffix(".json.sig").read_bytes())

    def write_v1_approval(self, reference: str, action: str, scope: list[str], destination: str = "repository-root") -> dict:
        payload = {
            "schema_version": "1.0.0", "approval_id": "declaration-" + action.replace(".", "-"),
            "declared_by": {"actor": "Product Owner synthetic", "role": "product_owner"},
            "action": action, "scope": sorted(set(["project:synthetic-project", *scope])),
            "destination": destination, "source_reference": "README.md",
            "valid_from": "2026-12-01T00:00:00Z", "expires_at": "2027-01-01T00:00:00Z",
            "authenticity": "not_verified", "effective_permission": "not_verified",
        }
        target = self.root / reference
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(canonical_json(payload))
        (self.root / (reference + ".sig")).unlink(missing_ok=True)
        return payload

    def scoped_payload(self, approval_id: str, operation: str, labels: list[str], target: str) -> dict:
        payload = json.loads(json.dumps(self.payload))
        payload["approval_id"] = approval_id
        payload["scope"]["operations"] = [operation]
        payload["scope"]["labels"] = labels
        payload["destination"]["target"] = target
        payload["scope"]["subject_digest"] = subject_digest(payload)
        return payload

    def write_policy(self, *, signer: bool = True, revoked: list[str] | None = None, revoked_key_path: Path | None = None) -> None:
        policy = {
            "schema_version": "1.0.0", "policy_id": "synthetic-trust-policy", "namespace": NAMESPACE,
            "allowed_signers": str(self.allowed_signers), "revoked_approval_ids": [], "revoked_principals": revoked or [],
            "signers": [{"principal": self.principal, "role": "product_owner", "project_ids": ["synthetic-project"], "repository_identities": [self.repository]}] if signer else [],
        }
        if revoked_key_path is not None:
            policy["revoked_keys"] = str(revoked_key_path)
        self.policy.write_bytes(canonical_json(policy))

    def request(self, **changes: object) -> dict:
        request = {
            "schema_version": "1.0.0", "project_id": "synthetic-project", "repository_identity": self.repository,
            "executor": f"uid:{os.geteuid() if hasattr(os, 'geteuid') else os.getuid()}", "operation": "scope.local_implementation",
            "branch": "main", "target": "repository-root", "sprint_id": "S008",
            "task_id": "S008-01", "budget_usd": 0, "required_role": "product_owner",
            "required_labels": ["activity:implementation"],
        }
        request.update(changes)
        return request

    @unittest.skipUnless(shutil.which("ssh-keygen"), "OpenSSH ssh-keygen is unavailable")
    def test_valid_openssh_signature_reuses_scope_across_routine_commits_without_permission_grant(self) -> None:
        self.payload["scope"]["operations"] = ["sprint.approve", "scope.local_implementation"]
        self.payload["scope"]["subject_digest"] = subject_digest(self.payload)
        self.write_and_sign()
        readme = self.root / "README.md"
        readme.write_text(readme.read_text(encoding="utf-8") + "routine commit within approved sprint scope\n", encoding="utf-8")
        staged = subprocess.run(["git", "-C", str(self.root), "add", "README.md"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=10, check=False)
        self.assertEqual(0, staged.returncode, staged.stderr.decode("utf-8", "replace"))
        committed = subprocess.run(["git", "-C", str(self.root), "-c", "user.name=Synthetic", "-c", "user.email=synthetic@example.invalid", "commit", "-m", "docs: routine scoped work"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=10, check=False)
        self.assertEqual(0, committed.returncode, committed.stderr.decode("utf-8", "replace"))
        with patch("specforge.approval_engine.trust_boundary", return_value=(True, "synthetic host boundary reviewed")):
            result = verify_approval_v2(self.root, self.reference, self.policy, self.request(), as_of="2026-12-04T12:00:00Z")
        self.assertEqual("VERIFIED_VALID", result["status"])
        self.assertEqual("reusable_scope", result["reuse_mode"])
        self.assertFalse(result["permission_granted"])
        self.assertEqual("not_checked", result["effective_permission"])
        self.assertEqual("EVALUATED", result["restriction_evaluation"]["status"])
        self.assertEqual([], validate(packaged_schema("approval-verification-result.schema.json"), result))
        with patch("specforge.approval_engine.trust_boundary", return_value=(True, "synthetic host boundary reviewed")):
            scope_approval = verify_approval_v2(self.root, self.reference, self.policy, self.request(operation="sprint.approve"), as_of="2026-12-04T12:00:00Z")
            covered_activity = verify_approval_v2(self.root, self.reference, self.policy, self.request(operation="scope.local_implementation"), as_of="2026-12-04T12:00:00Z")
        self.assertEqual("VERIFIED_VALID", scope_approval["status"])
        self.assertEqual("VERIFIED_VALID", covered_activity["status"])

    @unittest.skipUnless(shutil.which("ssh-keygen"), "OpenSSH ssh-keygen is unavailable")
    def test_unknown_and_revoked_signing_principals_are_blocked(self) -> None:
        message = self.signing_dir / "wrong-namespace.json"
        message.write_bytes(canonical_json(self.payload))
        wrong_namespace = subprocess.run([shutil.which("ssh-keygen"), "-Y", "sign", "-f", str(self.private_key), "-n", "other-purpose", str(message)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=10, check=False)
        self.assertEqual(0, wrong_namespace.returncode, wrong_namespace.stderr.decode("utf-8", "replace"))
        (self.root / (self.reference + ".sig")).write_bytes(message.with_suffix(".json.sig").read_bytes())
        with patch("specforge.approval_engine.trust_boundary", return_value=(True, "synthetic")):
            wrong_domain = verify_approval_v2(self.root, self.reference, self.policy, self.request(), as_of="2026-12-04T12:00:00Z")
        self.assertEqual("BLOCKED", wrong_domain["status"])
        self.assertIn("signature", wrong_domain["reason"])
        self.write_and_sign()
        self.write_policy(signer=False)
        with patch("specforge.approval_engine.trust_boundary", return_value=(True, "synthetic")):
            unknown = verify_approval_v2(self.root, self.reference, self.policy, self.request(), as_of="2026-12-04T12:00:00Z")
        self.assertEqual("BLOCKED", unknown["status"])
        self.write_policy(revoked=[self.principal])
        with patch("specforge.approval_engine.trust_boundary", return_value=(True, "synthetic")):
            revoked = verify_approval_v2(self.root, self.reference, self.policy, self.request(), as_of="2026-12-04T12:00:00Z")
        self.assertEqual("BLOCKED", revoked["status"])
        self.assertIn("revoked", revoked["reason"])
        self.write_policy()
        krl = self.signing_dir / "revoked.krl"
        revoked_key = subprocess.run([shutil.which("ssh-keygen"), "-k", "-f", str(krl), "-z", "1", str(self.public_key)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=10, check=False)
        self.assertEqual(0, revoked_key.returncode, revoked_key.stderr.decode("utf-8", "replace"))
        self.write_policy(revoked_key_path=krl)
        with patch("specforge.approval_engine.trust_boundary", return_value=(True, "synthetic")):
            key_revoked = verify_approval_v2(self.root, self.reference, self.policy, self.request(), as_of="2026-12-04T12:00:00Z")
        self.assertEqual("BLOCKED", key_revoked["status"])
        self.assertIn("signature", key_revoked["reason"])

    @unittest.skipUnless(shutil.which("ssh-keygen"), "OpenSSH ssh-keygen is unavailable")
    def test_changed_signed_bytes_fail_signature_even_when_digest_is_recomputed(self) -> None:
        self.payload["budget"]["amount"] = 10
        self.payload["scope"]["subject_digest"] = subject_digest(self.payload)
        self.path.write_bytes(canonical_json(self.payload))
        with patch("specforge.approval_engine.trust_boundary", return_value=(True, "synthetic")):
            result = verify_approval_v2(self.root, self.reference, self.policy, self.request(budget_usd=1), as_of="2026-12-04T12:00:00Z")
        self.assertEqual("BLOCKED", result["status"])
        self.assertIn("signature", result["reason"])

    @unittest.skipUnless(shutil.which("ssh-keygen"), "OpenSSH ssh-keygen is unavailable")
    def test_expiry_project_repository_operation_budget_and_delegation_are_exact(self) -> None:
        with patch("specforge.approval_engine.trust_boundary", return_value=(True, "synthetic")):
            cases = [
                (self.request(), "2027-01-01T00:00:00Z", "BLOCKED"),
                (self.request(project_id="other"), "2026-12-04T12:00:00Z", "BLOCKED"),
                (self.request(repository_identity="other/repo"), "2026-12-04T12:00:00Z", "BLOCKED"),
                (self.request(branch="feature/unexpected"), "2026-12-04T12:00:00Z", "BLOCKED"),
                (self.request(operation="git.push"), "2026-12-04T12:00:00Z", "BLOCKED"),
                (self.request(budget_usd=1), "2026-12-04T12:00:00Z", "BLOCKED"),
                (self.request(executor="different-agent"), "2026-12-04T12:00:00Z", "BLOCKED"),
                (self.request(task_id="S008-99"), "2026-12-04T12:00:00Z", "BLOCKED"),
            ]
            for request, as_of, expected in cases:
                with self.subTest(request=request, as_of=as_of):
                    result = verify_approval_v2(self.root, self.reference, self.policy, request, as_of=as_of)
                    self.assertEqual(expected, result["status"])

    def test_unprotected_or_absent_trust_remains_needs_review(self) -> None:
        absent = verify_approval_v2(self.root, self.reference, None, self.request(), as_of="2026-12-04T12:00:00Z")
        self.assertEqual("NEEDS_REVIEW", absent["status"])
        self.assertFalse(absent["permission_granted"])
        if self.available:
            protected = verify_approval_v2(self.root, self.reference, self.policy, self.request(), as_of="2026-12-04T12:00:00Z")
            self.assertEqual("NEEDS_REVIEW", protected["status"], "same-UID temporary trust fixtures are not production trust anchors")

    def test_risk_levels_are_bounded_and_unknown_operations_are_not_authorized(self) -> None:
        from specforge.approval_engine import classify_operation
        self.assertEqual(1, classify_operation("scope.local_implementation"))
        self.assertEqual(1, classify_operation("manifest.mcp.approve"))
        self.assertEqual(2, classify_operation("git.push"))
        self.assertEqual(3, classify_operation("operation.merge"))
        self.assertEqual(1, classify_operation("sprint.approve"))
        self.assertEqual(1, classify_operation("sprint.scope.revise"))
        self.assertEqual(3, classify_operation("bootstrap.starter.finding.review"))
        self.assertEqual(3, classify_operation("budget.ai.additional_monthly_usd"))
        self.assertEqual(1, classify_operation("git.commit"), "a local commit is a local repository write, not a GitHub operation")
        self.assertIsNone(classify_operation("manifest.destroy"))
        self.assertIsNone(classify_operation("provider.custom-write"))

    def test_canonical_assurance_policy_is_versioned_and_not_caller_selectable(self) -> None:
        policy, digest = load_assurance_policy()
        self.assertEqual("specforge-core-proportional-assurance", policy["policy_id"])
        self.assertEqual("1.0.0", policy["schema_version"])
        self.assertEqual(64, len(digest))
        self.assertEqual(assurance_module.EXPECTED_POLICY_SHA256, digest)
        self.assertTrue(all(entry["risk_level"] not in policy["signature_required_risk_levels"] for entry in policy["declarative_actions"].values()))
        payload = self.write_v1_approval(".specforge/approvals/local.json", "operation.merge", ["assurance:core-proportional-v1"])
        merge = declaration_assurance(payload["action"], payload["scope"])
        self.assertFalse(merge["declarative_scope_eligible"], "sensitive operations remain signature-gated")
        self.assertEqual("DECLARATIVE", merge["authorization_basis"])
        self.assertEqual("NOT_EVALUATED", merge["readiness"])
        draft_labels = ["assurance:core-proportional-v1", "activity:publish", "operation:pull_request.create", "pull_request:draft"]
        self.assertTrue(declaration_assurance("pull_request.create", draft_labels)["declarative_scope_eligible"])
        self.assertFalse(declaration_assurance("pull_request.create", draft_labels[:-1])["declarative_scope_eligible"])
        self.assertTrue(assurance_module.development_attempt_eligibility("pull_request.create", "feature/review", draft=True)[0])
        self.assertFalse(assurance_module.development_attempt_eligibility("pull_request.create", "feature/review", draft=False)[0])
        self.assertFalse(assurance_module.development_attempt_eligibility("pull_request.create", "feature/review")[0])
        self.assertFalse(assurance_module.development_attempt_eligibility("git.push", "main")[0])
        request = self.request()
        request["assurance_policy"] = {"policy_id": "attacker-selected-less-restrictive"}
        result = verify_approval_v2(self.root, self.reference, self.policy, request, as_of="2026-12-04T12:00:00Z")
        self.assertEqual("NEEDS_REVIEW", result["status"])
        self.assertFalse(result["permission_granted"])

    def test_modified_canonical_assurance_policy_fails_closed(self) -> None:
        policy, _digest = load_assurance_policy()
        policy["permission_attempt_operations"].append("operation.merge")
        modified = self.base / "modified-assurance-policy.json"
        modified.write_bytes(canonical_json(policy))
        with patch.object(assurance_module, "POLICY_PATH", modified):
            with self.assertRaisesRegex(ContextError, "canonical assurance policy"):
                load_assurance_policy()

    def test_verification_requires_a_current_sprint_or_task_and_expected_role(self) -> None:
        incomplete = self.request()
        incomplete.pop("sprint_id")
        incomplete.pop("task_id")
        missing_context = verify_approval_v2(self.root, self.reference, self.policy, incomplete, as_of="2026-12-04T12:00:00Z")
        self.assertEqual("NEEDS_REVIEW", missing_context["status"])
        incomplete = self.request()
        incomplete.pop("required_role")
        missing_role = verify_approval_v2(self.root, self.reference, self.policy, incomplete, as_of="2026-12-04T12:00:00Z")
        self.assertEqual("NEEDS_REVIEW", missing_role["status"])

    def test_readiness_scope_cannot_be_overridden_by_caller_request(self) -> None:
        from specforge.approvals import validate_approval
        observed = {}

        def capture(_root, _reference, _trust, request, **_kwargs):
            observed.update(request)
            return {"status": "NEEDS_REVIEW", "permission_granted": False}

        with patch("specforge.approval_engine.verify_approval_v2", side_effect=capture):
            validate_approval(
                self.root, self.reference, expected_action="scope.local_implementation", project_id="canonical-project",
                required_role="product_owner", required_scope=("activity:implementation",),
                expected_destination="repository-root", expected_budget_usd=0,
                request={"project_id": "attacker-project", "target": "other-target", "required_role": "reviewer", "required_labels": ["other"]},
            )
        self.assertEqual("canonical-project", observed["project_id"])
        self.assertEqual("repository-root", observed["target"])
        self.assertEqual("product_owner", observed["required_role"])
        self.assertEqual(["activity:implementation"], observed["required_labels"])


    def test_permission_observation_is_read_only_conservative_and_schema_valid(self) -> None:
        request = {"schema_version": "1.0.0", "adapter": "filesystem", "operation": "git.commit", "resource": "README.md"}
        report = inspect_permission(self.root, request)
        self.assertIn(report["status"], {"OBSERVED", "NEEDS_REVIEW", "DENIED"})
        self.assertFalse(report["permission_granted"])
        self.assertFalse((self.root / "README.md").read_text().endswith("modified"))
        self.assertEqual([], validate(packaged_schema("permission-observation.schema.json"), report))
        self.assertEqual("PRE_EXECUTION", report["evidence_stage"])
        self.assertEqual("NOT_ATTEMPTED", report["operation_outcome"])
        unsafe = inspect_permission(self.root, {**request, "operation": "documentation.write", "resource": "../outside"})
        self.assertEqual("BLOCKED", unsafe["status"])

    def test_permission_denial_is_explicit_and_does_not_grant(self) -> None:
        request = {"schema_version": "1.0.0", "adapter": "filesystem", "operation": "documentation.write", "resource": "README.md"}
        with patch("specforge.approval_engine.os.access") as access, patch("specforge.approval_engine.os.supports_effective_ids") as supported:
            supported.__contains__.return_value = True
            access.return_value = False
            report = inspect_permission(self.root, request)
        self.assertEqual("DENIED", report["status"])
        self.assertEqual("denied", report["effective_permission"])
        self.assertEqual(os.W_OK, access.call_args.args[1])
        self.assertFalse(report["permission_granted"])
        self.assertEqual([], validate(packaged_schema("permission-observation.schema.json"), report))

    def test_filesystem_read_uses_read_access_mode(self) -> None:
        request = {"schema_version": "1.0.0", "adapter": "filesystem", "operation": "filesystem.read", "resource": "README.md"}
        with patch("specforge.approval_engine.os.access", return_value=True) as access, patch("specforge.approval_engine.os.supports_effective_ids") as supported:
            supported.__contains__.return_value = True
            report = inspect_permission(self.root, request)
        self.assertEqual("OBSERVED", report["status"])
        self.assertEqual(os.R_OK, access.call_args.args[1])
        self.assertFalse(report["permission_granted"])
        with patch("specforge.approval_engine.os.access", return_value=True) as access, patch("specforge.approval_engine.os.supports_effective_ids") as supported:
            supported.__contains__.return_value = True
            inspect_permission(self.root, {**request, "resource": "."})
        self.assertEqual(os.R_OK | os.X_OK, access.call_args.args[1])
        with patch("specforge.approval_engine.os.access", return_value=True) as access, patch("specforge.approval_engine.os.supports_effective_ids") as supported:
            supported.__contains__.return_value = True
            inspect_permission(self.root, {**request, "operation": "filesystem.write", "resource": "new.txt"})
        self.assertEqual(os.W_OK | os.X_OK, access.call_args.args[1])
        missing = inspect_permission(self.root, {**request, "resource": "missing.txt"})
        self.assertEqual("BLOCKED", missing["status"])
        self.assertEqual("unknown", missing["effective_permission"])

    def test_github_permission_inspection_without_cli_stays_unknown(self) -> None:
        subprocess.run(["git", "-C", str(self.root), "remote", "add", "origin", "https://github.com/owner/repo.git"], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        with patch("specforge.approval_engine.shutil.which", return_value=None):
            report = inspect_permission(self.root, {"schema_version": "1.0.0", "adapter": "github", "operation": "git.push", "resource": "owner/repo", "branch": "feature/test"})
        self.assertEqual("UNKNOWN", report["status"])
        self.assertEqual("unknown", report["effective_permission"])
        self.assertFalse(report["permission_granted"])

    def test_github_admin_role_does_not_prove_push_and_empty_repo_stays_unknown(self) -> None:
        request = {"schema_version": "1.0.0", "adapter": "github", "operation": "git.push", "resource": "owner/repo", "branch": "feature/new"}

        def api_response(command, **_kwargs):
            route = command[-1]
            if route == "user":
                return subprocess.CompletedProcess(command, 0, b'{"login":"synthetic-user"}', b"")
            if route == "repos/owner/repo":
                return subprocess.CompletedProcess(command, 0, b'{"permissions":{"admin":true},"size":5}', b"")
            return subprocess.CompletedProcess(command, 1, b"", b"not observable")

        snapshot = type("Snapshot", (), {"repository_identity": "https://github.com/owner/repo.git"})()
        with patch("specforge.approval_engine.GitInspector.inspect", return_value=snapshot), patch("specforge.approval_engine._trusted_system_executable", return_value=("/trusted/gh", "synthetic protected executable")), patch("specforge.approval_engine.subprocess.run", side_effect=api_response):
            report = inspect_permission(self.root, request)
        self.assertEqual("NEEDS_REVIEW", report["status"])
        self.assertEqual("unknown", report["effective_permission"])
        self.assertFalse(report["permission_granted"])
        self.assertEqual("PRE_EXECUTION", report["evidence_stage"])
        self.assertEqual("NOT_ATTEMPTED", report["operation_outcome"])

        def empty_response(command, **_kwargs):
            if command[-1] == "user":
                return subprocess.CompletedProcess(command, 0, b'{"login":"synthetic-user"}', b"")
            return subprocess.CompletedProcess(command, 1, b"", b"HTTP 404: Not Found")

        with patch("specforge.approval_engine.GitInspector.inspect", return_value=snapshot), patch("specforge.approval_engine._trusted_system_executable", return_value=("/trusted/gh", "synthetic protected executable")), patch("specforge.approval_engine.subprocess.run", side_effect=empty_response):
            empty = inspect_permission(self.root, request)
        self.assertEqual("UNKNOWN", empty["status"])
        self.assertIn("empty/uncreated", empty["limitations"][0])
        self.assertEqual("PRE_EXECUTION", empty["evidence_stage"])
        self.assertEqual("NOT_ATTEMPTED", empty["operation_outcome"])

    def test_existing_empty_github_repository_stays_pre_execution_needs_review(self) -> None:
        request = {"schema_version": "1.0.0", "adapter": "github", "operation": "git.push", "resource": "owner/repo", "branch": "feature/new"}
        snapshot = type("Snapshot", (), {"repository_identity": "https://github.com/owner/repo.git"})()

        def response(command, **_kwargs):
            route = command[-1]
            if route == "user":
                return subprocess.CompletedProcess(command, 0, b'{"login":"synthetic-user"}', b"")
            if route == "repos/owner/repo":
                return subprocess.CompletedProcess(command, 0, b'{"permissions":{"push":true},"size":0}', b"")
            return subprocess.CompletedProcess(command, 1, b"", b"HTTP 404: Not Found")

        with patch("specforge.approval_engine.GitInspector.inspect", return_value=snapshot), patch("specforge.approval_engine._trusted_system_executable", return_value=("/trusted/gh", "synthetic protected executable")), patch("specforge.approval_engine.subprocess.run", side_effect=response):
            result = inspect_permission(self.root, request)
        self.assertEqual("NEEDS_REVIEW", result["status"])
        self.assertEqual("unknown", result["effective_permission"])
        self.assertEqual("empty", result["repository_state"])
        self.assertEqual("NOT_ATTEMPTED", result["operation_outcome"])
        self.assertFalse(result["permission_granted"])
        self.assertEqual([], validate(packaged_schema("permission-observation.schema.json"), result))

    def test_untrusted_path_executables_cannot_supply_verification_or_permission_evidence(self) -> None:
        fake = self.base / "fake-gh"
        fake.write_text("#!/bin/sh\nprintf '{\\\"login\\\":\\\"spoofed\\\"}'\n", encoding="utf-8")
        fake.chmod(0o755)
        with patch("specforge.approval_engine.shutil.which", return_value=str(fake)), patch("specforge.approval_engine.subprocess.run") as run:
            resolved, reason = _trusted_system_executable("gh")
        self.assertIsNone(resolved)
        self.assertIn("OS-owned", reason)
        self.assertFalse(run.called)
        with patch("specforge.approval_engine.shutil.which", return_value=str(fake)), patch("specforge.approval_engine.subprocess.run") as run:
            identity, detail = observed_executor_identity("github")
        self.assertIsNone(identity)
        self.assertIn("OS-owned", detail)
        self.assertFalse(run.called)
        if self.available:
            snapshot = GitInspector(self.root).inspect()
            with patch("specforge.approval_engine.GitInspector.inspect", return_value=snapshot), patch("specforge.approval_engine.shutil.which", return_value=str(fake)), patch("specforge.approval_engine.trust_boundary", return_value=(True, "synthetic protected trust root")), patch("specforge.approval_engine.subprocess.run") as run:
                verification = verify_approval_v2(self.root, self.reference, self.policy, self.request(), as_of="2026-12-04T12:00:00Z")
            self.assertEqual("NEEDS_REVIEW", verification["status"])
            self.assertIn("OS-owned", verification["reason"])
            self.assertFalse(run.called)

    def test_github_permission_observation_is_bound_to_current_remote(self) -> None:
        request = {"schema_version": "1.0.0", "adapter": "github", "operation": "git.push", "resource": "attacker/repo", "branch": "feature/new"}
        result = inspect_permission(self.root, request)
        self.assertEqual("BLOCKED", result["status"])
        self.assertEqual("unknown", result["effective_permission"])
        self.assertEqual("PRE_EXECUTION", result["evidence_stage"])

    def test_g1_resolves_signed_approval_evidence_without_weakening_v1(self) -> None:
        from specforge.readiness import _effective_controls
        from tests.test_discovery_readiness import fixture
        profile = fixture("examples/readiness/profile.automation-implementation.json")
        manifest = fixture("examples/manifests/project.valid.json")
        manifest["project"]["id"] = "synthetic-project"
        manifest["project"]["slug"] = "synthetic-project"
        manifest["stack"] = {"status": "approved", "language": "Python", "approval_reference": ".specforge/approvals/stack.json"}
        manifest["deployment"] = {"status": "undecided"}
        manifest["starter"] = {"status": "undecided"}
        manifest["budgets"]["ai"] = {"additional_monthly_usd": 0}
        manifest["budgets"]["cicd"] = {"additional_monthly_usd": 0}
        manifest["skills"] = []
        manifest["mcp"] = []
        manifest["readiness_profile"] = profile["profile_id"]
        manifest["documentation"] = {name: "README.md" for name in ("product", "architecture", "acceptance", "operations")}
        discovery = fixture("examples/discovery/brief.sufficient.json")
        discovery["project"]["id"] = "synthetic-project"
        manifest["project"]["type"] = discovery["project"]["type"]
        manifest["project"]["maturity"] = discovery["project"]["maturity"]
        manifest["project"]["risk_classification"] = discovery["project"]["risk_classification"]
        manifest["project"]["visibility"] = discovery["project"]["visibility"]
        stack_payload = self.scoped_payload("approval-stack-001", "manifest.stack.approve", ["selection:stack"], "project:synthetic-project")
        self.write_approval(".specforge/approvals/stack.json", stack_payload)
        request = self.request()
        snapshot = GitInspector(self.root).inspect()
        with patch("specforge.approval_engine.trust_boundary", return_value=(True, "synthetic host policy boundary reviewed")):
            result = _manifest_gate(self.root, manifest, discovery, profile, _effective_controls(profile), "2026-12-04T12:00:00Z", GitInspector(self.root), snapshot, self.policy, request)
        approval_check = next((item for item in result["checks"] if item["id"] == "G1-APPROVAL-DECLARATIONS"), None)
        self.assertIsNotNone(approval_check, result)
        self.assertEqual("PASS", approval_check["status"])
        self.assertEqual("READY", result["status"], result)
        self.assertEqual("VERIFIED_VALID", result["manifest"]["approval_evidence"][0]["status"])
        self.assertFalse(result["authorization_granted"])

    def test_g1_accepts_only_explicit_policy_scoped_local_declarations(self) -> None:
        from specforge.readiness import _effective_controls
        from tests.test_discovery_readiness import fixture
        profile = fixture("examples/readiness/profile.automation-implementation.json")
        manifest = fixture("examples/manifests/project.valid.json")
        manifest["project"].update(id="synthetic-project", slug="synthetic-project")
        manifest["stack"] = {"status": "approved", "language": "Python", "approval_reference": ".specforge/approvals/stack-v1.json"}
        manifest["deployment"] = {"status": "undecided"}
        manifest["starter"] = {"status": "undecided"}
        manifest["budgets"]["ai"] = {"additional_monthly_usd": 0}
        manifest["budgets"]["cicd"] = {"additional_monthly_usd": 0}
        manifest["skills"] = []
        manifest["mcp"] = []
        manifest["readiness_profile"] = profile["profile_id"]
        manifest["documentation"] = {name: "README.md" for name in ("product", "architecture", "acceptance", "operations")}
        discovery = fixture("examples/discovery/brief.sufficient.json")
        discovery["project"]["id"] = "synthetic-project"
        for key in ("type", "maturity", "risk_classification", "visibility"):
            manifest["project"][key] = discovery["project"][key]
        self.write_v1_approval(".specforge/approvals/stack-v1.json", "manifest.stack.approve", ["selection:stack", "assurance:core-proportional-v1"], "project:synthetic-project")
        snapshot = GitInspector(self.root).inspect()
        result = _manifest_gate(self.root, manifest, discovery, profile, _effective_controls(profile), "2026-12-04T12:00:00Z", GitInspector(self.root), snapshot)
        checks = {item["id"]: item for item in result["checks"]}
        self.assertIn("G1-APPROVAL-DECLARATIONS", checks, result)
        self.assertEqual("PASS", checks["G1-APPROVAL-DECLARATIONS"]["status"])
        self.assertEqual("READY", result["status"], result)
        approval = result["manifest"]["approval_evidence"][0]
        self.assertEqual("DECLARATION_VALID", approval["status"])
        self.assertTrue(approval["declarative_scope_eligible"])
        self.assertEqual("not_verified", approval["authenticity"])

        self.write_v1_approval(".specforge/approvals/stack-v1.json", "manifest.stack.approve", ["selection:stack"], "project:synthetic-project")
        missing_opt_in = _manifest_gate(self.root, manifest, discovery, profile, _effective_controls(profile), "2026-12-04T12:00:00Z", GitInspector(self.root), snapshot)
        missing_check = next(item for item in missing_opt_in["checks"] if item["id"] == "G1-APPROVAL-DECLARATIONS")
        self.assertEqual("NEEDS_REVIEW", missing_check["status"])

    @unittest.skipUnless(shutil.which("ssh-keygen"), "OpenSSH ssh-keygen is unavailable")
    def test_g1_resolves_signed_explicit_no_starter_choice(self) -> None:
        from specforge.readiness import _effective_controls
        from tests.test_discovery_readiness import fixture
        profile = fixture("examples/readiness/profile.automation-implementation.json")
        profile["activity"] = "initialize"
        profile["require_starter"] = True
        manifest = fixture("examples/manifests/project.valid.json")
        manifest["project"]["id"] = "synthetic-project"
        manifest["project"]["slug"] = "synthetic-project"
        manifest["readiness_profile"] = profile["profile_id"]
        manifest["starter"] = {"status": "none", "approval_reference": ".specforge/approvals/starter-none.json", "none_reason": "Synthetic bounded project does not need an external starter."}
        manifest["deployment"] = {"status": "undecided"}
        manifest["budgets"]["ai"] = {"additional_monthly_usd": 0}
        manifest["budgets"]["cicd"] = {"additional_monthly_usd": 0}
        manifest["skills"] = []
        manifest["mcp"] = []
        manifest["documentation"] = {name: "README.md" for name in ("product", "architecture", "acceptance", "operations")}
        discovery = fixture("examples/discovery/brief.sufficient.json")
        discovery["project"]["id"] = "synthetic-project"
        discovery["decision_register"] = [{"id": "starter-choice", "subject_ref": "manifest.starter", "status": "none", "evidence_reference": ".specforge/approvals/starter-none.json", "rationale": manifest["starter"]["none_reason"]}]
        signed_none = self.scoped_payload("approval-starter-none-001", "manifest.starter.none", ["selection:starter"], "project:synthetic-project")
        self.write_approval(".specforge/approvals/starter-none.json", signed_none)
        snapshot = GitInspector(self.root).inspect()
        with patch("specforge.approval_engine.trust_boundary", return_value=(True, "synthetic host policy boundary reviewed")):
            result = _manifest_gate(self.root, manifest, discovery, profile, _effective_controls(profile), "2026-12-04T12:00:00Z", GitInspector(self.root), snapshot, self.policy, self.request())
        checks = {item["id"]: item for item in result["checks"]}
        self.assertEqual("PASS", checks["G1-STARTER"]["status"])
        self.assertEqual("PASS", checks["G1-APPROVAL-DECLARATIONS"]["status"])
        self.assertEqual("VERIFIED_VALID", result["manifest"]["approval_evidence"][0]["status"])

    @unittest.skipUnless(shutil.which("ssh-keygen"), "OpenSSH ssh-keygen is unavailable")
    def test_readiness_cli_accepts_v2_inputs_and_keeps_unprotected_trust_at_review(self) -> None:
        from tests.test_discovery_readiness import fixture
        profile = fixture("examples/readiness/profile.automation-implementation.json")
        manifest = fixture("examples/manifests/project.valid.json")
        manifest["project"]["id"] = "synthetic-project"
        manifest["project"]["slug"] = "synthetic-project"
        manifest["stack"] = {"status": "approved", "language": "Python", "approval_reference": ".specforge/approvals/stack.json"}
        manifest["deployment"] = {"status": "undecided"}
        manifest["starter"] = {"status": "undecided"}
        manifest["budgets"]["ai"] = {"additional_monthly_usd": 0}
        manifest["budgets"]["cicd"] = {"additional_monthly_usd": 0}
        manifest["skills"] = []
        manifest["mcp"] = []
        manifest["readiness_profile"] = profile["profile_id"]
        discovery = fixture("examples/discovery/brief.sufficient.json")
        discovery["project"]["id"] = "synthetic-project"
        for key in ("type", "maturity", "risk_classification", "visibility"):
            manifest["project"][key] = discovery["project"][key]
        stack_payload = self.scoped_payload("approval-stack-cli-001", "manifest.stack.approve", ["selection:stack"], "project:synthetic-project")
        self.write_approval(".specforge/approvals/stack.json", stack_payload)
        request_path = self.signing_dir / "request.json"
        request_path.write_bytes(canonical_json(self.request()))
        for relative in ("docs/specifications/acceptance.md", "docs/architecture/overview.md", "docs/product/vision.md"):
            target = self.root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text("Synthetic G1 documentation evidence.\n", encoding="utf-8")
        for name, value in (("profile.json", profile), ("manifest.json", manifest), ("discovery.json", discovery)):
            (self.root / name).write_bytes(canonical_json(value))
        unavailable_policy = self.base.resolve() / "missing-trust-policy.json"
        env = {**os.environ, "PYTHONPATH": str(ROOT / "src")}
        result = subprocess.run(
            [sys.executable, "-m", "specforge", "readiness", "evaluate", "--gate", "G1", "--profile", "profile.json", "--manifest", "manifest.json", "--discovery", "discovery.json", "--trust-policy", str(unavailable_policy), "--approval-request", str(request_path), "--json"],
            cwd=self.root, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30, check=False,
        )
        self.assertEqual(3, result.returncode, result.stdout + result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual("NEEDS_REVIEW", report["status"])
        approval_check = next(item for item in report["checks"] if item["id"] == "G1-APPROVAL-DECLARATIONS")
        self.assertEqual("NEEDS_REVIEW", approval_check["status"])
        self.assertFalse(report["authorization_granted"])

    @unittest.skipUnless(shutil.which("ssh-keygen"), "OpenSSH ssh-keygen is unavailable")
    def test_g2_can_resolve_local_implementation_with_verified_scope_and_no_permission_grant(self) -> None:
        from specforge import readiness as readiness_module
        from specforge.readiness import _check
        from tests.test_discovery_readiness import fixture
        profile = json.loads((ROOT / "examples/readiness/profile.automation-implementation.json").read_text(encoding="utf-8"))
        profile["authorization_reference"] = self.reference
        manifest = fixture("examples/manifests/project.valid.json")
        manifest["project"]["id"] = "synthetic-project"
        manifest["project"]["slug"] = "synthetic-project"
        manifest["stack"] = {"status": "approved", "language": "Python", "approval_reference": ".specforge/approvals/stack.json"}
        manifest["deployment"] = {"status": "undecided"}
        manifest["starter"] = {"status": "undecided"}
        manifest["budgets"]["ai"] = {"additional_monthly_usd": 0}
        manifest["budgets"]["cicd"] = {"additional_monthly_usd": 0}
        manifest["skills"] = []
        manifest["mcp"] = []
        manifest["readiness_profile"] = profile["profile_id"]
        manifest["documentation"] = {name: "README.md" for name in ("product", "architecture", "acceptance", "operations")}
        discovery = fixture("examples/discovery/brief.sufficient.json")
        discovery["project"]["id"] = "synthetic-project"
        for key in ("type", "maturity", "risk_classification", "visibility"):
            manifest["project"][key] = discovery["project"][key]
        stack_payload = self.scoped_payload("approval-stack-002", "manifest.stack.approve", ["selection:stack"], "project:synthetic-project")
        self.write_approval(".specforge/approvals/stack.json", stack_payload)
        evidence = [{"path": "README.md", "sha256": hashlib.sha256((self.root / "README.md").read_bytes()).hexdigest(), "purpose": "synthetic"}]
        controls = _effective_controls(profile)
        snapshot = GitInspector(self.root).inspect()
        permission_request = {"schema_version": "1.0.0", "adapter": "filesystem", "project_id": "synthetic-project", "repository_identity": self.repository, "operation": "implementation.write", "resource": "."}
        allowed_observation = {"schema_version": "1.0.0", "status": "OBSERVED", "adapter": "filesystem", "project_id": "synthetic-project", "repository_identity": self.repository, "authenticated_identity": "uid:synthetic", "general_permission": "observed", "operation": "implementation.write", "resource": ".", "effective_permission": "allowed", "observed_at": "2026-12-04T12:00:00Z", "fresh_until": "2026-12-04T12:00:30Z", "source": ["synthetic"], "limitations": [], "permission_granted": False}
        with patch.object(readiness_module, "_discovery_gate", return_value={"status": "READY", "checks": []}), \
             patch.object(readiness_module, "_acceptance_check", return_value=(_check("G2-ACCEPTANCE-CRITERIA", "G2", "PASS", "synthetic exact acceptance evidence"), {"status": "READY", "criteria": []})), \
             patch.object(readiness_module, "restore_context", return_value={"status": "READY", "repository_identity": self.repository, "checkpoint": {"id": "chk-synthetic"}, "recovered_context": {"references": []}}), \
             patch.object(readiness_module, "validate_references", return_value={"status": "READY", "references": []}), \
             patch("specforge.approval_engine.inspect_permission", return_value=allowed_observation), \
             patch("specforge.approval_engine.trust_boundary", return_value=(True, "synthetic host policy boundary reviewed")):
            result = _readiness_gate(self.root, manifest, discovery, profile, controls, "G2", evidence, {}, "2026-12-04T12:00:00Z", GitInspector(self.root), snapshot, self.policy, self.request(), permission_request)
            missing_permission = _readiness_gate(self.root, manifest, discovery, profile, controls, "G2", evidence, {}, "2026-12-04T12:00:00Z", GitInspector(self.root), snapshot, self.policy, self.request(), None)
            other_path = _readiness_gate(self.root, manifest, discovery, profile, controls, "G2", evidence, {}, "2026-12-04T12:00:00Z", GitInspector(self.root), snapshot, self.policy, self.request(), {**permission_request, "resource": "README.md"})
        self.assertEqual("READY", result["status"], result)
        self.assertFalse(result["authorization_granted"])
        checks = {item["id"]: item for item in result["checks"]}
        self.assertEqual("PASS", checks["G2-SCOPE-AUTHORIZATION"]["status"])
        self.assertEqual("PASS", checks["G2-PREREQUISITE-G1"]["status"])
        self.assertEqual("PASS", checks["G2-EFFECTIVE-PERMISSION"]["status"])
        self.assertFalse(result["evidence_observations"]["effective_permission"]["permission_granted"])
        missing_checks = {item["id"]: item for item in missing_permission["checks"]}
        self.assertEqual("NEEDS_REVIEW", missing_checks["G2-EFFECTIVE-PERMISSION"]["status"])
        self.assertEqual("NEEDS_REVIEW", missing_permission["status"])
        other_path_checks = {item["id"]: item for item in other_path["checks"]}
        self.assertEqual("FAIL", other_path_checks["G2-EFFECTIVE-PERMISSION"]["status"])

    def test_g2_reuses_explicit_consolidated_declarative_local_scope_without_granting_permission(self) -> None:
        from specforge import readiness as readiness_module
        from specforge.readiness import _check
        from tests.test_discovery_readiness import fixture
        profile = fixture("examples/readiness/profile.automation-implementation.json")
        profile["authorization_reference"] = self.reference
        manifest = fixture("examples/manifests/project.valid.json")
        manifest["project"].update(id="synthetic-project", slug="synthetic-project")
        manifest["stack"] = {"status": "approved", "language": "Python", "approval_reference": ".specforge/approvals/stack.json"}
        manifest["deployment"] = {"status": "undecided"}
        manifest["starter"] = {"status": "undecided"}
        manifest["budgets"]["ai"] = {"additional_monthly_usd": 0}
        manifest["budgets"]["cicd"] = {"additional_monthly_usd": 0}
        manifest["skills"] = []
        manifest["mcp"] = []
        manifest["readiness_profile"] = profile["profile_id"]
        manifest["documentation"] = {name: "README.md" for name in ("product", "architecture", "acceptance", "operations")}
        discovery = fixture("examples/discovery/brief.sufficient.json")
        discovery["project"]["id"] = "synthetic-project"
        for key in ("type", "maturity", "risk_classification", "visibility"):
            manifest["project"][key] = discovery["project"][key]
        stack_payload = self.scoped_payload("approval-stack-local-g2", "manifest.stack.approve", ["selection:stack"], "project:synthetic-project")
        self.write_approval(".specforge/approvals/stack.json", stack_payload)
        policy, _digest = load_assurance_policy()
        local_labels = policy["declarative_actions"]["scope.local_implementation"]["required_scope_labels"]
        self.write_v1_approval(self.reference, "scope.local_implementation", local_labels)
        evidence = [{"path": "README.md", "sha256": hashlib.sha256((self.root / "README.md").read_bytes()).hexdigest(), "purpose": "synthetic"}]
        controls = _effective_controls(profile)
        snapshot = GitInspector(self.root).inspect()
        permission_request = {"schema_version": "1.0.0", "adapter": "filesystem", "project_id": "synthetic-project", "repository_identity": self.repository, "operation": "implementation.write", "resource": "."}
        allowed_observation = {"schema_version": "1.0.0", "status": "OBSERVED", "adapter": "filesystem", "project_id": "synthetic-project", "repository_identity": self.repository, "authenticated_identity": "uid:synthetic", "general_permission": "observed", "operation": "implementation.write", "resource": ".", "effective_permission": "allowed", "observed_at": "2026-12-04T12:00:00Z", "fresh_until": "2026-12-04T12:00:30Z", "source": ["synthetic"], "limitations": [], "permission_granted": False}
        with patch.object(readiness_module, "_discovery_gate", return_value={"status": "READY", "checks": []}), \
             patch.object(readiness_module, "_acceptance_check", return_value=(_check("G2-ACCEPTANCE-CRITERIA", "G2", "PASS", "synthetic"), {"status": "READY", "criteria": []})), \
             patch.object(readiness_module, "restore_context", return_value={"status": "READY", "repository_identity": self.repository, "checkpoint": {"id": "chk-synthetic"}, "recovered_context": {"references": []}}), \
             patch.object(readiness_module, "validate_references", return_value={"status": "READY", "references": []}), \
             patch("specforge.approval_engine.inspect_permission", return_value=allowed_observation), \
             patch("specforge.approval_engine.trust_boundary", return_value=(True, "synthetic host boundary")):
            result = _readiness_gate(self.root, manifest, discovery, profile, controls, "G2", evidence, {}, "2026-12-04T12:00:00Z", GitInspector(self.root), snapshot, self.policy, self.request(), permission_request)
        checks = {item["id"]: item for item in result["checks"]}
        self.assertEqual("PASS", checks["G2-SCOPE-AUTHORIZATION"]["status"])
        self.assertEqual("PASS", checks["G2-EFFECTIVE-PERMISSION"]["status"])
        self.assertEqual("READY", result["status"], result)
        self.assertFalse(result["authorization_granted"])

        labels = [label for label in local_labels if label != "operation:git.commit"]
        self.write_v1_approval(self.reference, "scope.local_implementation", labels)
        with patch.object(readiness_module, "_discovery_gate", return_value={"status": "READY", "checks": []}), \
             patch.object(readiness_module, "_acceptance_check", return_value=(_check("G2-ACCEPTANCE-CRITERIA", "G2", "PASS", "synthetic"), {"status": "READY", "criteria": []})), \
             patch.object(readiness_module, "restore_context", return_value={"status": "READY", "repository_identity": self.repository, "checkpoint": {"id": "chk-synthetic"}, "recovered_context": {"references": []}}), \
             patch.object(readiness_module, "validate_references", return_value={"status": "READY", "references": []}), \
             patch("specforge.approval_engine.inspect_permission", return_value=allowed_observation), \
             patch("specforge.approval_engine.trust_boundary", return_value=(True, "synthetic host boundary")):
            incomplete = _readiness_gate(self.root, manifest, discovery, profile, controls, "G2", evidence, {}, "2026-12-04T12:00:00Z", GitInspector(self.root), snapshot, self.policy, self.request(), permission_request)
        incomplete_check = next(item for item in incomplete["checks"] if item["id"] == "G2-SCOPE-AUTHORIZATION")
        self.assertEqual("NEEDS_REVIEW", incomplete_check["status"])

    def test_g2_keeps_unknown_github_permission_at_needs_review(self) -> None:
        from specforge import readiness as readiness_module
        from specforge.readiness import _check
        profile = json.loads((ROOT / "examples/readiness/profile.web-high-risk-deploy.json").read_text(encoding="utf-8"))
        profile["activity"] = "publish"
        manifest = {"project": {"id": "synthetic-project"}, "stack": {"status": "approved"}}
        discovery = {"scope": {"mvp": ["bounded deploy evaluation"], "exclusions": ["production credentials"]}}
        controls = _effective_controls(profile)
        subprocess.run(["git", "-C", str(self.root), "remote", "add", "origin", "https://github.com/owner/repo.git"], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        snapshot = GitInspector(self.root).inspect()
        permission_request = {"schema_version": "1.0.0", "adapter": "github", "project_id": "synthetic-project", "repository_identity": snapshot.repository_identity, "operation": "operation.publish", "resource": "other/repo", "branch": "main"}
        unknown_observation = {"status": "UNKNOWN", "effective_permission": "unknown", "permission_granted": False}
        with patch.object(readiness_module, "_discovery_gate", return_value={"status": "READY", "checks": []}), \
             patch.object(readiness_module, "_manifest_gate", return_value={"status": "READY", "checks": []}), \
             patch.object(readiness_module, "_acceptance_check", return_value=(_check("G2-ACCEPTANCE-CRITERIA", "G2", "PASS", "synthetic exact acceptance evidence"), {"status": "READY", "criteria": []})), \
             patch.object(readiness_module, "restore_context", return_value={"status": "READY", "repository_identity": self.repository, "checkpoint": {"id": "chk-synthetic"}, "recovered_context": {"references": []}}), \
             patch.object(readiness_module, "validate_references", return_value={"status": "READY", "references": []}), \
             patch("specforge.approval_engine.inspect_permission", return_value=unknown_observation):
            result = _readiness_gate(self.root, manifest, discovery, profile, controls, "G2", [{"path": "README.md", "sha256": "0" * 64}], {}, "2026-12-04T12:00:00Z", GitInspector(self.root), snapshot, None, None, permission_request)
        check = next(item for item in result["checks"] if item["id"] == "G2-EFFECTIVE-PERMISSION")
        self.assertEqual("FAIL", check["status"])
        permission_request["resource"] = "owner/repo"
        with patch.object(readiness_module, "_discovery_gate", return_value={"status": "READY", "checks": []}), \
             patch.object(readiness_module, "_manifest_gate", return_value={"status": "READY", "checks": []}), \
             patch.object(readiness_module, "_acceptance_check", return_value=(_check("G2-ACCEPTANCE-CRITERIA", "G2", "PASS", "synthetic exact acceptance evidence"), {"status": "READY", "criteria": []})), \
             patch.object(readiness_module, "restore_context", return_value={"status": "READY", "repository_identity": snapshot.repository_identity, "checkpoint": {"id": "chk-synthetic"}, "recovered_context": {"references": []}}), \
             patch.object(readiness_module, "validate_references", return_value={"status": "READY", "references": []}), \
             patch("specforge.approval_engine.inspect_permission", return_value=unknown_observation):
            matching_repo_unknown = _readiness_gate(self.root, manifest, discovery, profile, controls, "G2", [{"path": "README.md", "sha256": "0" * 64}], {}, "2026-12-04T12:00:00Z", GitInspector(self.root), snapshot, None, None, permission_request)
        matching_check = next(item for item in matching_repo_unknown["checks"] if item["id"] == "G2-EFFECTIVE-PERMISSION")
        self.assertEqual("NEEDS_REVIEW", matching_check["status"])
        preflight_positive = {"status": "OBSERVED", "effective_permission": "allowed", "permission_granted": False, "adapter": "github", "evidence_stage": "PRE_EXECUTION", "operation_outcome": "NOT_ATTEMPTED"}
        with patch.object(readiness_module, "_discovery_gate", return_value={"status": "READY", "checks": []}), \
             patch.object(readiness_module, "_manifest_gate", return_value={"status": "READY", "checks": []}), \
             patch.object(readiness_module, "_acceptance_check", return_value=(_check("G2-ACCEPTANCE-CRITERIA", "G2", "PASS", "synthetic exact acceptance evidence"), {"status": "READY", "criteria": []})), \
             patch.object(readiness_module, "restore_context", return_value={"status": "READY", "repository_identity": self.repository, "checkpoint": {"id": "chk-synthetic"}, "recovered_context": {"references": []}}), \
             patch.object(readiness_module, "validate_references", return_value={"status": "READY", "references": []}), \
             patch("specforge.approval_engine.inspect_permission", return_value=preflight_positive):
            preflight = _readiness_gate(self.root, manifest, discovery, profile, controls, "G2", [{"path": "README.md", "sha256": "0" * 64}], {}, "2026-12-04T12:00:00Z", GitInspector(self.root), snapshot, None, None, permission_request)
        preflight_check = next(item for item in preflight["checks"] if item["id"] == "G2-EFFECTIVE-PERMISSION")
        self.assertEqual("NEEDS_REVIEW", preflight_check["status"])
        self.assertIn("PRE_EXECUTION", preflight_check["reason"])
        self.assertFalse(result["authorization_granted"])
        deploy_profile = {**profile, "activity": "deploy"}
        deploy_controls = _effective_controls(deploy_profile)
        deploy_request = {**permission_request, "operation": "operation.deploy"}
        with patch.object(readiness_module, "_discovery_gate", return_value={"status": "READY", "checks": []}), \
             patch.object(readiness_module, "_manifest_gate", return_value={"status": "READY", "checks": []}), \
             patch.object(readiness_module, "_acceptance_check", return_value=(_check("G2-ACCEPTANCE-CRITERIA", "G2", "PASS", "synthetic exact acceptance evidence"), {"status": "READY", "criteria": []})), \
             patch.object(readiness_module, "restore_context", return_value={"status": "READY", "repository_identity": self.repository, "checkpoint": {"id": "chk-synthetic"}, "recovered_context": {"references": []}}), \
             patch.object(readiness_module, "validate_references", return_value={"status": "READY", "references": []}), \
             patch("specforge.approval_engine.inspect_permission", return_value={"status": "OBSERVED", "effective_permission": "allowed", "permission_granted": False}):
            allowed_but_non_deploy_observation = _readiness_gate(self.root, manifest, discovery, deploy_profile, deploy_controls, "G2", [{"path": "README.md", "sha256": "0" * 64}], {}, "2026-12-04T12:00:00Z", GitInspector(self.root), snapshot, None, None, deploy_request)
        deploy_check = next(item for item in allowed_but_non_deploy_observation["checks"] if item["id"] == "G2-EFFECTIVE-PERMISSION")
        self.assertEqual("NEEDS_REVIEW", deploy_check["status"])

    def test_g2_development_publication_authorizes_attempt_without_granting_unknown_permission(self) -> None:
        from specforge import readiness as readiness_module
        from specforge.readiness import _check
        from tests.test_discovery_readiness import fixture
        subprocess.run(["git", "-C", str(self.root), "remote", "add", "origin", "https://github.com/owner/repo.git"], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        subprocess.run(["git", "-C", str(self.root), "switch", "-c", "feature/allowed"], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        snapshot = GitInspector(self.root).inspect()
        destination = "github:owner/repo#refs/heads/feature/allowed"
        profile = fixture("examples/readiness/profile.web-high-risk-deploy.json")
        profile.update(activity="publish", authorization_reference=".specforge/approvals/git-push.json", operation_destination=destination)
        controls = _effective_controls(profile)
        manifest = {"project": {"id": "synthetic-project"}, "stack": {"status": "approved"}}
        discovery = {"scope": {"mvp": ["publish a synthetic development branch"], "exclusions": ["release", "production"]}}
        permission_request = {
            "schema_version": "1.0.0", "adapter": "github", "project_id": "synthetic-project",
            "repository_identity": snapshot.repository_identity, "operation": "git.push", "resource": "owner/repo",
            "branch": "feature/allowed", "expected_identity": "synthetic-user",
        }
        labels = [
            "assurance:core-proportional-v1", "activity:publish", "operation:git.push",
            "repository:owner/repo", "branch:feature/allowed", "executor:github:synthetic-user",
        ]
        self.write_v1_approval(".specforge/approvals/git-push.json", "git.push", labels, destination)
        provider_observation = {
            "schema_version": "1.1.0", "status": "NEEDS_REVIEW", "adapter": "github", "project_id": "synthetic-project",
            "repository_identity": snapshot.repository_identity, "authenticated_identity": "synthetic-user", "general_permission": "push",
            "operation": "git.push", "resource": "owner/repo", "effective_permission": "unknown",
            "observed_at": "2026-12-04T12:00:00Z", "fresh_until": "2026-12-04T12:00:30Z", "source": ["synthetic GitHub observation"],
            "limitations": ["token scopes and branch rules do not prove this exact push"], "permission_granted": False,
            "evidence_stage": "PRE_EXECUTION", "operation_outcome": "NOT_ATTEMPTED", "repository_state": "existing", "branch_rules_observation": "observed",
        }
        with patch.object(readiness_module, "_discovery_gate", return_value={"status": "READY", "checks": []}), \
             patch.object(readiness_module, "_manifest_gate", return_value={"status": "READY", "checks": []}), \
             patch.object(readiness_module, "_acceptance_check", return_value=(_check("G2-ACCEPTANCE-CRITERIA", "G2", "PASS", "synthetic"), {"status": "READY", "criteria": []})), \
             patch.object(readiness_module, "restore_context", return_value={"status": "READY", "repository_identity": snapshot.repository_identity, "checkpoint": {"id": "chk-synthetic"}, "recovered_context": {"references": []}}), \
             patch.object(readiness_module, "validate_references", return_value={"status": "READY", "references": []}), \
             patch("specforge.approval_engine.inspect_permission", return_value=provider_observation):
            result = _readiness_gate(self.root, manifest, discovery, profile, controls, "G2", [{"path": "README.md", "sha256": "0" * 64}], {}, "2026-12-04T12:00:00Z", GitInspector(self.root), snapshot, None, {"schema_version": "1.0.0", "project_id": "synthetic-project", "executor": "github:synthetic-user", "operation": "git.push", "target": destination, "budget_usd": 0, "required_role": "product_owner", "sprint_id": "S008"}, permission_request)
        checks = {item["id"]: item for item in result["checks"]}
        self.assertEqual("PASS", checks["G2-OPERATION-AUTHORIZATION"]["status"])
        self.assertEqual("PASS", checks["G2-DEVELOPMENT-ATTEMPT"]["status"])
        self.assertEqual("NEEDS_REVIEW", checks["G2-EFFECTIVE-PERMISSION"]["status"])
        self.assertEqual("NEEDS_REVIEW", result["status"], "the effective permission remains unresolved before provider execution")
        attempt = result["evidence_observations"]["operation_attempt"]
        self.assertEqual("AUTHORIZED_TO_ATTEMPT", attempt["status"])
        self.assertEqual("unknown", attempt["effective_permission"])
        self.assertEqual("NOT_ATTEMPTED", attempt["provider_outcome"])
        self.assertFalse(attempt["permission_granted"])
        self.assertFalse(result["authorization_granted"])

        denied_observation = {**provider_observation, "status": "DENIED", "effective_permission": "denied", "general_permission": "pull"}
        with patch.object(readiness_module, "_discovery_gate", return_value={"status": "READY", "checks": []}), \
             patch.object(readiness_module, "_manifest_gate", return_value={"status": "READY", "checks": []}), \
             patch.object(readiness_module, "_acceptance_check", return_value=(_check("G2-ACCEPTANCE-CRITERIA", "G2", "PASS", "synthetic"), {"status": "READY", "criteria": []})), \
             patch.object(readiness_module, "restore_context", return_value={"status": "READY", "repository_identity": snapshot.repository_identity, "checkpoint": {"id": "chk-synthetic"}, "recovered_context": {"references": []}}), \
             patch.object(readiness_module, "validate_references", return_value={"status": "READY", "references": []}), \
             patch("specforge.approval_engine.inspect_permission", return_value=denied_observation):
            denied = _readiness_gate(self.root, manifest, discovery, profile, controls, "G2", [{"path": "README.md", "sha256": "0" * 64}], {}, "2026-12-04T12:00:00Z", GitInspector(self.root), snapshot, None, {"schema_version": "1.0.0", "project_id": "synthetic-project", "executor": "github:synthetic-user", "operation": "git.push", "target": destination, "budget_usd": 0, "required_role": "product_owner", "sprint_id": "S008"}, permission_request)
        self.assertEqual("NOT_AUTHORIZED", denied["evidence_observations"]["operation_attempt"]["status"])

    @unittest.skipUnless(shutil.which("ssh-keygen"), "OpenSSH ssh-keygen is unavailable")
    def test_cli_verify_returns_parseable_needs_review_without_external_trust(self) -> None:
        request = self.signing_dir / "request.json"
        request.write_bytes(canonical_json(self.request()))
        env = {**os.environ, "PYTHONPATH": str(ROOT / "src")}
        result = subprocess.run([sys.executable, "-m", "specforge", "approval", "verify", "--input", self.reference, "--request", str(request), "--json"], cwd=self.root, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=20, check=False)
        self.assertEqual(3, result.returncode, result.stderr)
        parsed = json.loads(result.stdout)
        self.assertEqual("NEEDS_REVIEW", parsed["status"])
        self.assertFalse(parsed["permission_granted"])

    def test_cli_approval_digest_emits_canonical_payload_without_writing_project_files(self) -> None:
        draft = json.loads(json.dumps(self.payload))
        draft["scope"]["subject_digest"] = "0" * 64
        input_path = self.signing_dir / "draft.json"
        input_path.write_bytes(canonical_json(draft))
        env = {**os.environ, "PYTHONPATH": str(ROOT / "src")}
        result = subprocess.run([sys.executable, "-m", "specforge", "approval", "digest", "--input", str(input_path), "--json"], cwd=self.root, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=20, check=False)
        self.assertEqual(0, result.returncode, result.stderr)
        parsed = json.loads(result.stdout)
        self.assertEqual("PREPARED", parsed["status"])
        self.assertEqual(subject_digest(parsed["canonical_payload"]), parsed["scope_digest"])
        self.assertEqual([], validate(packaged_schema("approval-digest-result.schema.json"), parsed))
        self.assertFalse((self.root / "approval.json").exists())

    def test_permission_cli_contract_is_read_only_and_outputs_json(self) -> None:
        request = self.signing_dir / "permission.json"
        request.write_bytes(canonical_json({"schema_version": "1.0.0", "adapter": "filesystem", "operation": "documentation.write", "resource": "README.md"}))
        env = {**os.environ, "PYTHONPATH": str(ROOT / "src")}
        result = subprocess.run([sys.executable, "-m", "specforge", "permission", "inspect", "--input", str(request), "--json"], cwd=self.root, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=20, check=False)
        self.assertIn(result.returncode, {0, 3, 5}, result.stderr)
        parsed = json.loads(result.stdout)
        self.assertEqual("1.1.0", parsed["schema_version"])
        self.assertFalse(parsed["permission_granted"])

    def test_github_resource_must_match_the_current_repository_remote(self) -> None:
        subprocess.run(["git", "-C", str(self.root), "remote", "add", "origin", "https://github.com/owner/repo.git"], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.assertEqual("owner/repo", _github_slug(GitInspector(self.root).inspect().repository_identity))
        self.assertIsNone(_github_slug("git-local:" + "0" * 64))

    def test_new_sprint_schemas_pass_meta_validation(self) -> None:
        for name in ("assurance-policy.schema.json", "approval-evidence-v2.schema.json", "approval-trust-policy.schema.json", "approval-digest-result.schema.json", "approval-verification-request.schema.json", "approval-verification-result.schema.json", "permission-observation.schema.json", "permission-request.schema.json"):
            with self.subTest(name=name):
                check_schema(packaged_schema(name))

    def test_signed_restrictions_require_positive_interpretation(self) -> None:
        documentary = _evaluate_restrictions(["note: portfolio example"], "scope.local_implementation")
        self.assertEqual("EVALUATED", documentary["status"])
        self.assertEqual(["note: portfolio example"], documentary["documentary"])
        applicable = _evaluate_restrictions(["no-merge"], "operation.merge")
        self.assertEqual("BLOCKED", applicable["status"])
        self.assertEqual(["no-merge"], applicable["conflicts"])
        irrelevant = _evaluate_restrictions(["no-merge"], "scope.local_implementation")
        self.assertEqual("EVALUATED", irrelevant["status"])
        unknown = _evaluate_restrictions(["avoid risky changes"], "scope.local_implementation")
        self.assertEqual("NEEDS_REVIEW", unknown["status"])
        self.assertEqual(["avoid risky changes"], unknown["unresolved"])
        unsupported = _evaluate_restrictions(["deny:unrecognized.operation"], "scope.local_implementation")
        self.assertEqual("NEEDS_REVIEW", unsupported["status"])

    @unittest.skipUnless(shutil.which("ssh-keygen"), "OpenSSH ssh-keygen is unavailable")
    def test_uninterpreted_signed_restriction_prevents_effective_approval(self) -> None:
        self.payload["restrictions"]["items"] = ["avoid risky changes"]
        self.payload["scope"]["subject_digest"] = subject_digest(self.payload)
        self.write_and_sign()
        with patch("specforge.approval_engine.trust_boundary", return_value=(True, "synthetic host boundary reviewed")):
            result = verify_approval_v2(self.root, self.reference, self.policy, self.request(), as_of="2026-12-04T12:00:00Z")
        self.assertEqual("NEEDS_REVIEW", result["status"])
        self.assertEqual("verified_signature_and_policy", result["authenticity"])
        self.assertEqual(["avoid risky changes"], result["restriction_evaluation"]["unresolved"])
        self.assertEqual([], validate(packaged_schema("approval-verification-result.schema.json"), result))

    @unittest.skipUnless(shutil.which("ssh-keygen"), "OpenSSH ssh-keygen is unavailable")
    def test_matching_signed_restriction_blocks_approval_operation(self) -> None:
        self.payload["restrictions"]["items"] = ["deny:scope.local_implementation"]
        self.payload["scope"]["subject_digest"] = subject_digest(self.payload)
        self.write_and_sign()
        with patch("specforge.approval_engine.trust_boundary", return_value=(True, "synthetic host boundary reviewed")):
            result = verify_approval_v2(self.root, self.reference, self.policy, self.request(), as_of="2026-12-04T12:00:00Z")
        self.assertEqual("BLOCKED", result["status"])
        self.assertEqual("verified_signature_and_policy", result["authenticity"])
        self.assertFalse(result["permission_granted"])
        self.assertEqual([], validate(packaged_schema("approval-verification-result.schema.json"), result))


if __name__ == "__main__":
    unittest.main()
