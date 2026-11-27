from __future__ import annotations

from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from specforge.context.audit import audit_context, restore_context
from specforge.context.common import ContextError, canonical_json, safe_repo_path, sha256_bytes
from specforge.context.handoff import create_handoff, prepare_handoff
from specforge.context.store import (
    ContextStore, PartialPersistenceError, add_handoff_integrity,
    prepare_checkpoint,
)
from specforge.git.inspector import GitInspector
from tests.helpers import checkpoint_seed, commit_all, git, init_repo, read_json, save_checkpoint


def handoff_seed(
    checkpoint_id: str,
    *,
    scope: list[str] | None = None,
    expires_at: str | None = None,
    operations: list[dict] | None = None,
) -> dict:
    return {
        "expires_at": expires_at,
        "source_checkpoint": {"checkpoint_id": checkpoint_id},
        "sender": {"role": "implementer", "logical_id": "session-one"},
        "recipient": {"role": "architect", "logical_id": "independent-review"},
        "task": "Review the persisted checkpoint.",
        "authorized_scope": scope or ["Review the checkpoint"],
        "completed": ["Saved a synthetic checkpoint"],
        "pending": ["Review the result"],
        "evidence": [{"summary": "Synthetic test", "reference": "tests/fixtures/context/checkpoint.valid.json"}],
        "blockers": [],
        "constraints": ["No merge", "No Sprint 003"],
        "allowed_operations": operations or [],
        "next_action": "Review the checkpoint and report findings.",
    }


class CheckpointStoreTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = init_repo(Path(self.temp.name) / "repo")
        self.store = ContextStore(self.root)

    def tearDown(self):
        self.temp.cleanup()

    def test_immutable_history_pointer_and_rendered_markdown(self):
        record, pointer = save_checkpoint(self.root)
        loaded = self.store.load_current()
        self.assertIsNotNone(loaded)
        self.assertEqual(record["checkpoint_id"], loaded[1]["checkpoint_id"])
        history = self.root / ".specforge/context/checkpoints" / f"{record['checkpoint_id']}.json"
        self.assertEqual(pointer["checkpoint_sha256"], sha256_bytes(history.read_bytes()))
        markdown = (self.root / "docs/operations/checkpoint.md").read_text(encoding="utf-8")
        self.assertIn(record["checkpoint_id"], markdown)
        self.assertIn("generated from the structured checkpoint", markdown)
        self.assertNotIn("containing_commit`:", markdown)

    def test_checkpoint_collision_does_not_overwrite_immutable_history(self):
        record, _ = save_checkpoint(self.root)
        history = self.root / ".specforge/context/checkpoints" / f"{record['checkpoint_id']}.json"
        original = history.read_bytes()
        with self.assertRaisesRegex(ContextError, "collision"):
            self.store.save_checkpoint(record)
        self.assertEqual(original, history.read_bytes())

    def test_checkpoint_artifact_omits_credentials_from_remote_url(self):
        git(self.root, "remote", "add", "origin", "https://test-user:synthetic-password@example.invalid/repo.git?token=synthetic-token")
        record, _ = save_checkpoint(self.root)
        serialized = json.dumps(record)
        self.assertIn("https://example.invalid/repo.git", serialized)
        self.assertNotIn("test-user", serialized)
        self.assertNotIn("synthetic-password", serialized)
        self.assertNotIn("synthetic-token", serialized)

    def test_pointer_failure_preserves_previous_current_and_reports_partial_history(self):
        first, old_pointer = save_checkpoint(self.root)
        second = prepare_checkpoint(checkpoint_seed(), GitInspector(self.root).inspect())
        from specforge.context import store as store_module

        original_write = store_module.write_atomic

        def fail_pointer(path, data, **kwargs):
            if path.name == "current.json":
                raise OSError("simulated pointer failure")
            return original_write(path, data, **kwargs)

        with patch.object(store_module, "write_atomic", side_effect=fail_pointer):
            with self.assertRaises(PartialPersistenceError):
                self.store.save_checkpoint(second)
        current = self.store.load_current()
        self.assertEqual(first["checkpoint_id"], current[1]["checkpoint_id"])
        self.assertEqual(old_pointer["checkpoint_sha256"], current[0]["checkpoint_sha256"])
        self.assertTrue((self.root / ".specforge/context/checkpoints" / f"{second['checkpoint_id']}.json").exists())
        report = audit_context(self.root)
        persistence = report["persistence"]
        self.assertEqual([second["checkpoint_id"]], persistence["orphaned_checkpoints"])
        self.assertEqual("history_written_pointer_not_updated", persistence["incomplete_operations"][0]["state"])
        checkpoint_states = {item["id"]: item["state"] for item in persistence["checkpoints"]}
        self.assertEqual("current", checkpoint_states[first["checkpoint_id"]])
        self.assertEqual("incomplete_orphan", checkpoint_states[second["checkpoint_id"]])
        self.assertIn("PERSISTENCE_PARTIAL_ORPHAN", {item["code"] for item in report["issues"]})

    def test_history_write_failure_is_journaled_without_claiming_orphan_artifact(self):
        first, _ = save_checkpoint(self.root)
        second = prepare_checkpoint(checkpoint_seed(), GitInspector(self.root).inspect())
        from specforge.context import store as store_module

        with patch.object(store_module, "write_immutable", side_effect=OSError("simulated history failure")):
            with self.assertRaisesRegex(OSError, "history failure"):
                self.store.save_checkpoint(second)

        pointer, current, _, _ = self.store.load_current()
        self.assertEqual(first["checkpoint_id"], current["checkpoint_id"])
        self.assertEqual(first["checkpoint_id"], pointer["checkpoint_id"])
        report = audit_context(self.root)
        persistence = report["persistence"]
        self.assertEqual([], persistence["orphaned_checkpoints"])
        self.assertEqual("interrupted_before_history", persistence["incomplete_operations"][0]["state"])
        self.assertEqual("current", next(item["state"] for item in persistence["checkpoints"] if item["id"] == first["checkpoint_id"]))

    def test_completed_noncurrent_checkpoint_is_legitimate_history_not_orphaned(self):
        first, _ = save_checkpoint(self.root)
        commit_all(self.root, "test: persist first checkpoint")
        second, _ = save_checkpoint(self.root)
        commit_all(self.root, "test: persist second checkpoint")

        persistence = audit_context(self.root)["persistence"]
        states = {item["id"]: item["state"] for item in persistence["checkpoints"]}
        self.assertEqual("historical", states[first["checkpoint_id"]])
        self.assertEqual("current", states[second["checkpoint_id"]])
        self.assertEqual([], persistence["orphaned_checkpoints"])

    def test_preexisting_context_store_changes_are_captured_but_new_checkpoint_outputs_are_not(self):
        first, _ = save_checkpoint(self.root)
        handoff, _ = create_handoff(handoff_seed(first["checkpoint_id"]), self.root)
        commit_all(self.root, "test: persist initial context store")

        checkpoint_path = self.root / ".specforge/context/checkpoints" / f"{first['checkpoint_id']}.json"
        checkpoint_path.write_bytes(checkpoint_path.read_bytes() + b" ")
        handoff_path = self.root / ".specforge/context/handoffs" / f"{handoff['handoff_id']}.json"
        edited_handoff = read_json(handoff_path)
        edited_handoff["completed"].append("Unpersisted local edit")
        handoff_path.write_bytes(canonical_json(edited_handoff))
        pointer_path = self.root / ".specforge/context/current.json"
        edited_pointer = read_json(pointer_path)
        edited_pointer["updated_at"] = "2026-11-25T00:00:00Z"
        pointer_path.write_bytes(canonical_json(edited_pointer))

        snapshot = GitInspector(self.root).inspect()
        record = prepare_checkpoint(checkpoint_seed(), snapshot)
        self.assertIn(f".specforge/context/checkpoints/{first['checkpoint_id']}.json", record["git"]["unpersisted_paths"])
        self.assertIn(f".specforge/context/handoffs/{handoff['handoff_id']}.json", record["git"]["unpersisted_paths"])
        self.assertIn(".specforge/context/current.json", record["git"]["unpersisted_paths"])
        self.assertNotIn(f".specforge/context/checkpoints/{record['checkpoint_id']}.json", record["git"]["unpersisted_paths"])
        self.assertNotIn(f".specforge/context/operations/{record['checkpoint_id']}.json", record["git"]["unpersisted_paths"])
        self.store.save_checkpoint(record)
        persisted = self.store.load_current()[1]
        self.assertEqual(record["git"]["unpersisted_paths"], persisted["git"]["unpersisted_paths"])

    def test_markdown_failure_is_reported_after_canonical_pointer_update(self):
        first, _ = save_checkpoint(self.root)
        second = prepare_checkpoint(checkpoint_seed(), GitInspector(self.root).inspect())
        from specforge.context import store as store_module
        original_write = store_module.write_atomic

        def fail_markdown(path, data, **kwargs):
            if path.name == "checkpoint.md":
                raise OSError("simulated markdown failure")
            return original_write(path, data, **kwargs)

        with patch.object(store_module, "write_atomic", side_effect=fail_markdown):
            with self.assertRaisesRegex(PartialPersistenceError, "Markdown"):
                self.store.save_checkpoint(second)
        self.assertEqual(second["checkpoint_id"], self.store.load_current()[1]["checkpoint_id"])
        self.assertNotEqual(first["checkpoint_id"], second["checkpoint_id"])
        interrupted = audit_context(self.root)["persistence"]
        self.assertEqual([], interrupted["orphaned_checkpoints"])
        self.assertEqual("current_view_incomplete", interrupted["incomplete_operations"][0]["state"])

        recovered, _ = save_checkpoint(self.root)
        commit_all(self.root, "test: recover generated checkpoint view")
        report = audit_context(self.root)
        persistence = report["persistence"]
        states = {item["id"]: item["state"] for item in persistence["checkpoints"]}
        self.assertEqual("historical", states[second["checkpoint_id"]])
        self.assertEqual("current", states[recovered["checkpoint_id"]])
        self.assertEqual([], persistence["orphaned_checkpoints"])
        self.assertEqual("historical_pointer_written_journal_residue", persistence["incomplete_operations"][0]["state"])

    def test_lock_conflict_does_not_write_history(self):
        seed = checkpoint_seed()
        record = prepare_checkpoint(seed, GitInspector(self.root).inspect())
        lock = self.root / ".specforge/context/.lock"
        lock.parent.mkdir(parents=True)
        lock.write_text("other process\n", encoding="ascii")
        with self.assertRaisesRegex(ContextError, "locked"):
            self.store.save_checkpoint(record)
        self.assertFalse((self.root / ".specforge/context/checkpoints" / f"{record['checkpoint_id']}.json").exists())
        report = audit_context(self.root)
        self.assertIn("STORAGE_LOCK_PRESENT", {item["code"] for item in report["issues"]})

    def test_pointer_digest_detects_corrupted_checkpoint(self):
        record, _ = save_checkpoint(self.root)
        path = self.root / ".specforge/context/checkpoints" / f"{record['checkpoint_id']}.json"
        path.write_text("{corrupt", encoding="utf-8")
        report = audit_context(self.root)
        self.assertEqual("BLOCKED", report["status"])
        self.assertIn("POINTER_OR_CHECKPOINT_INVALID", {item["code"] for item in report["issues"]})

    def test_atomic_pointer_rejects_symlink_without_following_it(self):
        outside = Path(self.temp.name) / "outside.json"
        outside.write_text("{}", encoding="utf-8")
        base = self.root / ".specforge/context"
        base.mkdir(parents=True)
        (base / "current.json").symlink_to(outside)
        record = prepare_checkpoint(checkpoint_seed(), GitInspector(self.root).inspect())
        with self.assertRaises(ContextError):
            self.store.save_checkpoint(record)
        self.assertEqual("{}", outside.read_text(encoding="utf-8"))

    def test_traversal_and_symlink_references_are_rejected(self):
        with self.assertRaises(ContextError):
            safe_repo_path(self.root, "../outside")
        outside = Path(self.temp.name) / "outside.md"
        outside.write_text("private fixture\n", encoding="utf-8")
        (self.root / "docs/operations/escape.md").symlink_to(outside)
        with self.assertRaises(ContextError):
            prepare_checkpoint(checkpoint_seed(references=[{"path": "docs/operations/escape.md", "purpose": "test"}]), GitInspector(self.root).inspect())

    def test_corrupt_and_inconsistent_pointer_are_blocked(self):
        save_checkpoint(self.root)
        pointer_path = self.root / ".specforge/context/current.json"
        pointer = read_json(pointer_path)
        pointer["checkpoint_sha256"] = "f" * 64
        pointer_path.write_text(json.dumps(pointer), encoding="utf-8")
        self.assertEqual("BLOCKED", audit_context(self.root)["status"])

    def test_checkpoint_commit_sha_is_not_embedded_and_container_is_derived(self):
        record, _ = save_checkpoint(self.root)
        self.assertNotIn("containing_commit", record)
        containing = commit_all(self.root)
        report = audit_context(self.root)
        self.assertEqual("READY", report["status"])
        self.assertEqual(containing, report["checkpoint"]["containing_commit"])


class RestoreAuditTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = init_repo(Path(self.temp.name) / "repo")
        self.record, _ = save_checkpoint(self.root)
        commit_all(self.root)

    def tearDown(self):
        self.temp.cleanup()

    def test_restore_in_a_new_process_is_read_only_and_ready(self):
        before = GitInspector(self.root).inspect()
        result = subprocess.run([sys.executable, "-m", "specforge", "restore", "--json"], cwd=self.root, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=False, timeout=20)
        after = GitInspector(self.root).inspect()
        self.assertEqual(0, result.returncode, result.stderr + result.stdout)
        report = json.loads(result.stdout)
        self.assertEqual("READY", report["status"])
        self.assertEqual(self.record["objective"], report["recovered_context"]["objective"])
        self.assertEqual(before.commit, after.commit)
        self.assertEqual(before.changes, after.changes)
        self.assertIn("no git or filesystem rollback", report["recovery_note"].lower())

    def test_unrelated_commit_does_not_invalidate_linked_evidence(self):
        (self.root / "unrelated.txt").write_text("unrelated", encoding="utf-8")
        commit_all(self.root, "test: unrelated change")
        report = audit_context(self.root)
        self.assertEqual("READY", report["status"])

    def test_changed_referenced_document_marks_context_stale(self):
        (self.root / "README.md").write_text("changed relevant document\n", encoding="utf-8")
        commit_all(self.root, "test: change linked artifact")
        report = audit_context(self.root)
        self.assertEqual("STALE", report["status"])
        self.assertIn("REFERENCE_CHANGED", {item["code"] for item in report["issues"]})

    def test_unpersisted_work_requires_review_and_is_not_restored(self):
        (self.root / "unsaved.txt").write_text("local work", encoding="utf-8")
        report = restore_context(self.root)
        self.assertEqual("NEEDS_REVIEW", report["status"])
        self.assertIn("unsaved.txt", " ".join(i["message"] for i in report["issues"]))
        self.assertTrue((self.root / "unsaved.txt").exists())

    def test_branch_change_requires_review(self):
        from tests.helpers import git
        git(self.root, "switch", "-c", "other-context")
        report = audit_context(self.root)
        self.assertEqual("NEEDS_REVIEW", report["status"])
        self.assertIn("BRANCH_CHANGED", {item["code"] for item in report["issues"]})

    def test_missing_commit_is_blocked(self):
        checkpoint_path = self.root / ".specforge/context/checkpoints" / f"{self.record['checkpoint_id']}.json"
        record = read_json(checkpoint_path)
        record["git"]["context_commit"] = "f" * 40
        raw = (json.dumps(record, sort_keys=True, indent=2) + "\n").encode()
        checkpoint_path.write_bytes(raw)
        pointer_path = self.root / ".specforge/context/current.json"
        pointer = read_json(pointer_path)
        pointer["checkpoint_sha256"] = hashlib.sha256(raw).hexdigest()
        pointer_path.write_text(json.dumps(pointer), encoding="utf-8")
        report = audit_context(self.root)
        self.assertEqual("BLOCKED", report["status"])
        self.assertIn("COMMIT_MISSING", {item["code"] for item in report["issues"]})


class HandoffTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = init_repo(Path(self.temp.name) / "repo")
        self.record, self.pointer = save_checkpoint(self.root)

    def tearDown(self):
        self.temp.cleanup()

    def test_agent_neutral_handoff_round_trips_in_an_independent_process(self):
        record, path = create_handoff(handoff_seed(self.record["checkpoint_id"]), self.root)
        self.assertEqual(".specforge/context/handoffs/" + record["handoff_id"] + ".json", path)
        result = subprocess.run([sys.executable, "-m", "specforge", "handoff", "show", record["handoff_id"], "--json"], cwd=self.root, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=False, timeout=20)
        self.assertEqual(0, result.returncode, result.stderr + result.stdout)
        report = json.loads(result.stdout)
        self.assertEqual("VALID", report["status"])
        self.assertFalse(report["permission_grant"])

    def test_handoff_cannot_expand_checkpoint_scope(self):
        with self.assertRaisesRegex(ContextError, "exceeds"):
            create_handoff(handoff_seed(self.record["checkpoint_id"], scope=["push to production"]), self.root)

    def test_operation_must_be_inside_both_checkpoint_and_handoff_scope(self):
        outside_handoff = {
            "operation": "Persist a validated local checkpoint",
            "destination": "repository checkpoint store",
            "authorization_ref": "README.md",
            "valid_until": None,
        }
        with self.assertRaisesRegex(ContextError, "outside the handoff"):
            create_handoff(handoff_seed(self.record["checkpoint_id"], operations=[outside_handoff]), self.root)

        outside_checkpoint = {
            **outside_handoff,
            "operation": "Push to an external repository",
        }
        with self.assertRaisesRegex(ContextError, "outside the source checkpoint"):
            create_handoff(
                handoff_seed(
                    self.record["checkpoint_id"],
                    scope=["Review the checkpoint"],
                    operations=[outside_checkpoint],
                ),
                self.root,
            )

    def test_individual_operation_expiry_is_checked_during_creation_and_read(self):
        expired = (datetime.now(timezone.utc) - timedelta(days=1)).isoformat().replace("+00:00", "Z")
        operation = {
            "operation": "Review the checkpoint",
            "destination": "authorized review",
            "authorization_ref": "README.md",
            "valid_until": expired,
        }
        with self.assertRaisesRegex(ContextError, "expired"):
            create_handoff(handoff_seed(self.record["checkpoint_id"], operations=[operation]), self.root)

        operation["valid_until"] = None
        record, _ = create_handoff(handoff_seed(self.record["checkpoint_id"], operations=[operation]), self.root)
        path = self.root / ".specforge/context/handoffs" / f"{record['handoff_id']}.json"
        saved = read_json(path)
        saved["allowed_operations"][0]["valid_until"] = expired
        path.write_bytes(canonical_json(add_handoff_integrity(saved)))
        with self.assertRaisesRegex(ContextError, "expired"):
            ContextStore(self.root).read_handoff(record["handoff_id"])

    def test_handoff_content_mutation_without_updated_digest_is_detected(self):
        record, _ = create_handoff(handoff_seed(self.record["checkpoint_id"]), self.root)
        path = self.root / ".specforge/context/handoffs" / f"{record['handoff_id']}.json"
        saved = read_json(path)
        saved["task"] = "Tampered after persistence"
        path.write_bytes(canonical_json(saved))

        with self.assertRaisesRegex(ContextError, "integrity"):
            ContextStore(self.root).read_handoff(record["handoff_id"])
        commit_all(self.root, "test: tamper with handoff")
        report = audit_context(self.root)
        self.assertEqual("BLOCKED", report["status"])
        self.assertIn("HANDOFF_INTEGRITY_INVALID", {item["code"] for item in report["issues"]})

    def test_expired_handoff_is_rejected(self):
        past = (datetime.now(timezone.utc) - timedelta(days=1)).isoformat().replace("+00:00", "Z")
        with self.assertRaisesRegex(ContextError, "expired"):
            create_handoff(handoff_seed(self.record["checkpoint_id"], expires_at=past), self.root)

    def test_authorization_reference_must_link_to_checkpoint_document(self):
        seed = handoff_seed(self.record["checkpoint_id"])
        seed["authorized_scope"] = ["Review the checkpoint"]
        seed["allowed_operations"] = [{"operation": "Review the checkpoint", "destination": "authorized review", "authorization_ref": "missing.md", "valid_until": None}]
        with self.assertRaisesRegex(ContextError, "authorization reference"):
            create_handoff(seed, self.root)

    def test_expired_previous_context_handoffs_are_historical_and_do_not_block_current_checkpoint(self):
        future = (datetime.now(timezone.utc) + timedelta(days=1)).isoformat().replace("+00:00", "Z")
        valid_record, _ = create_handoff(handoff_seed(self.record["checkpoint_id"]), self.root)
        expired_record, _ = create_handoff(handoff_seed(self.record["checkpoint_id"], expires_at=future), self.root)
        commit_all(self.root)

        handoff_path = self.root / ".specforge/context/handoffs" / f"{expired_record['handoff_id']}.json"
        saved = read_json(handoff_path)
        saved["expires_at"] = (datetime.now(timezone.utc) - timedelta(days=1)).isoformat().replace("+00:00", "Z")
        handoff_path.write_bytes(canonical_json(add_handoff_integrity(saved)))
        commit_all(self.root, "test: expire historical handoff")

        same_context = audit_context(self.root)
        self.assertEqual("READY", same_context["status"])
        self.assertEqual([valid_record["handoff_id"]], [item["id"] for item in same_context["handoffs"]["active"]])
        self.assertEqual("EXPIRED", next(item["status"] for item in same_context["handoffs"]["historical"] if item["id"] == expired_record["handoff_id"]))

        current_record, _ = save_checkpoint(self.root)
        self.assertNotEqual(self.record["checkpoint_id"], current_record["checkpoint_id"])
        commit_all(self.root, "test: persist newer checkpoint")
        report = audit_context(self.root)
        self.assertEqual("READY", report["status"])
        self.assertEqual([], report["handoffs"]["active"])
        statuses = {item["id"]: item["status"] for item in report["handoffs"]["historical"]}
        self.assertEqual("VALID", statuses[valid_record["handoff_id"]])
        self.assertEqual("EXPIRED", statuses[expired_record["handoff_id"]])

    def test_legacy_handoff_is_readable_but_reported_unverified(self):
        record, _ = create_handoff(handoff_seed(self.record["checkpoint_id"]), self.root)
        legacy = {key: value for key, value in record.items() if key != "integrity"}
        legacy["schema_version"] = "1.0"
        path = self.root / ".specforge/context/handoffs" / f"{record['handoff_id']}.json"
        path.write_bytes(canonical_json(legacy))

        self.assertEqual("1.0", ContextStore(self.root).read_handoff_artifact(record["handoff_id"])[0]["schema_version"])
        result = subprocess.run(
            [sys.executable, "-m", "specforge", "handoff", "show", record["handoff_id"], "--json"],
            cwd=self.root,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            check=False,
            timeout=20,
        )
        self.assertEqual(3, result.returncode, result.stderr + result.stdout)
        report = json.loads(result.stdout)
        self.assertEqual("UNVERIFIED_LEGACY", report["status"])
        self.assertFalse(report["permission_grant"])

    def test_historical_checkpoint_selection_reports_selected_and_current_pointer_separately(self):
        historical_id = self.record["checkpoint_id"]
        handoff, _ = create_handoff(handoff_seed(historical_id), self.root)
        commit_all(self.root, "test: persist first checkpoint and handoff")
        current, _ = save_checkpoint(self.root)
        commit_all(self.root, "test: persist second checkpoint")

        report = audit_context(self.root, historical_id)
        self.assertTrue(report["checkpoint"]["selected_artifact_valid"])
        self.assertFalse(report["checkpoint"]["matches_current_pointer"])
        self.assertFalse(report["checkpoint"]["pointer_digest_verified"])
        self.assertTrue(report["checkpoint"]["pointer_valid"])
        self.assertTrue(report["current_pointer"]["integrity_valid"])
        self.assertEqual(current["checkpoint_id"], report["current_pointer"]["checkpoint_id"])
        self.assertEqual([], report["handoffs"]["active"])
        self.assertEqual([handoff["handoff_id"]], [item["id"] for item in report["handoffs"]["historical"]])

    def test_historical_selection_does_not_hide_invalid_current_pointer(self):
        historical_id = self.record["checkpoint_id"]
        commit_all(self.root, "test: persist first checkpoint")
        save_checkpoint(self.root)
        commit_all(self.root, "test: persist second checkpoint")
        pointer_path = self.root / ".specforge/context/current.json"
        pointer = read_json(pointer_path)
        pointer["checkpoint_sha256"] = "f" * 64
        pointer_path.write_bytes(canonical_json(pointer))

        report = audit_context(self.root, historical_id)
        self.assertTrue(report["checkpoint"]["selected_artifact_valid"])
        self.assertFalse(report["checkpoint"]["matches_current_pointer"])
        self.assertFalse(report["checkpoint"]["pointer_valid"])
        self.assertFalse(report["current_pointer"]["integrity_valid"])
        self.assertEqual("BLOCKED", report["status"])
        self.assertIn("POINTER_OR_CHECKPOINT_INVALID", {item["code"] for item in report["issues"]})

    def test_context_artifacts_contain_no_credential_patterns(self):
        record, _ = create_handoff(handoff_seed(self.record["checkpoint_id"]), self.root)
        files = [
            self.root / ".specforge/context/current.json",
            self.root / ".specforge/context/checkpoints" / f"{self.record['checkpoint_id']}.json",
            self.root / ".specforge/context/handoffs" / f"{record['handoff_id']}.json",
            self.root / "docs/operations/checkpoint.md",
        ]
        content = b"\n".join(path.read_bytes() for path in files)
        for pattern in (b"ghp_", b"github_pat_", b"AKIA[0-9A-Z]{16}", b"-----BEGIN [A-Z ]+PRIVATE KEY-----", b"password="):
            import re
            self.assertIsNone(re.search(pattern, content, re.IGNORECASE))

    def test_wrong_source_digest_is_rejected(self):
        record = prepare_handoff(handoff_seed(self.record["checkpoint_id"]), self.root)
        record["source_checkpoint"]["sha256"] = "f" * 64
        with self.assertRaisesRegex(ContextError, "digest"):
            ContextStore(self.root).save_handoff(record)


if __name__ == "__main__":
    unittest.main()
