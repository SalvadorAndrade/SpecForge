"""Deterministic context audit and read-only restore reporting."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from specforge.context.common import ContextError, is_link, safe_repo_path, sha256_bytes
from specforge.context.store import ContextStore, local_project_id
from specforge.git.inspector import GitInspector


def audit_context(root: Path, checkpoint_id: str | None = None) -> dict[str, Any]:
    inspector = GitInspector(root)
    snapshot = inspector.inspect()
    store = ContextStore(snapshot.root)
    issues: list[dict[str, str]] = []
    checkpoint: dict[str, Any] | None = None
    checkpoint_raw: bytes | None = None
    pointer_valid = True
    if checkpoint_id:
        try:
            checkpoint, checkpoint_raw = store.read_checkpoint(checkpoint_id)
        except ContextError as exc:
            issues.append({"code": "CHECKPOINT_INVALID", "message": str(exc), "severity": "blocked"})
            pointer_valid = False
    else:
        try:
            loaded = store.load_current()
            if loaded is None:
                issues.append({"code": "CHECKPOINT_MISSING", "message": "current checkpoint pointer is absent", "severity": "blocked"})
                pointer_valid = False
            else:
                _, checkpoint, _, checkpoint_raw = loaded
        except ContextError as exc:
            issues.append({"code": "POINTER_OR_CHECKPOINT_INVALID", "message": str(exc), "severity": "blocked"})
            pointer_valid = False

    if checkpoint is not None:
        if checkpoint["project"]["repository_identity"] != snapshot.repository_identity:
            issues.append({"code": "PROJECT_MISMATCH", "message": "checkpoint repository identity differs from this repository", "severity": "blocked"})
        if checkpoint["project"]["id"] != local_project_id(snapshot.root):
            issues.append({"code": "PROJECT_ID_MISMATCH", "message": "checkpoint project ID differs from this repository", "severity": "blocked"})
        context_commit = checkpoint["git"]["context_commit"]
        if not inspector.commit_exists(context_commit):
            issues.append({"code": "COMMIT_MISSING", "message": "checkpoint context commit is not present locally", "severity": "blocked"})
        else:
            relation = inspector.is_ancestor(context_commit, snapshot.commit)
            if relation is False:
                issues.append({"code": "COMMIT_NOT_ANCESTOR", "message": "current HEAD does not descend from checkpoint context commit", "severity": "stale"})
            elif relation is None:
                issues.append({"code": "COMMIT_RELATION_UNKNOWN", "message": "Git could not verify the commit relationship", "severity": "blocked"})
        if checkpoint["git"]["branch"] != snapshot.branch or checkpoint["git"]["detached"] != snapshot.detached:
            issues.append({"code": "BRANCH_CHANGED", "message": "current branch/HEAD mode differs from the checkpoint", "severity": "review"})
        for ref in checkpoint["references"]:
            try:
                target = safe_repo_path(snapshot.root, ref["path"], must_exist=True)
                actual = sha256_bytes(target.read_bytes())
            except ContextError as exc:
                issues.append({"code": "REFERENCE_UNAVAILABLE", "message": f"{ref['path']}: {exc}", "severity": "stale"})
                continue
            if actual != ref["sha256"]:
                issues.append({"code": "REFERENCE_CHANGED", "message": f"linked evidence changed: {ref['path']}", "severity": "stale"})
        if snapshot.changes:
            paths = sorted({path for change in snapshot.changes for path in (change.path, change.original_path) if path})
            issues.append({"code": "WORK_NOT_PERSISTED", "message": "working tree has local changes: " + ", ".join(paths), "severity": "review"})
        if checkpoint["git"]["working_tree"] == "dirty" or checkpoint["git"]["unpersisted_paths"]:
            issues.append({"code": "CAPTURE_INCLUDED_UNPERSISTED_WORK", "message": "checkpoint was captured while work was not fully committed", "severity": "review"})
        if checkpoint["blockers"]:
            issues.append({"code": "ACTIVE_BLOCKER", "message": "checkpoint records active blockers", "severity": "blocked"})
        if checkpoint["non_persisted_information"]:
            issues.append({"code": "INFORMATION_NOT_PERSISTED", "message": "checkpoint declares information that could not be persisted", "severity": "review"})
        if not checkpoint["references"]:
            issues.append({"code": "NO_LINKED_EVIDENCE", "message": "checkpoint has no hashed document references to verify", "severity": "review"})

    try:
        handoff_ids = store.list_handoffs()
    except ContextError as exc:
        handoff_ids = []
        issues.append({"code": "HANDOFF_STORAGE_INVALID", "message": str(exc), "severity": "blocked"})
    for handoff_id in handoff_ids:
        try:
            handoff = store.read_handoff(handoff_id)
        except ContextError as exc:
            message = str(exc).lower()
            expired = "expired" in message
            stale = expired or "stale" in message or "does not descend" in message
            branch_changed = "branch differs" in message
            issues.append({
                "code": "HANDOFF_EXPIRED" if expired else "HANDOFF_BRANCH_CHANGED" if branch_changed else "HANDOFF_STALE" if stale else "HANDOFF_INVALID",
                "message": f"{handoff_id}: {exc}",
                "severity": "stale" if stale else "review" if branch_changed else "blocked",
            })
            continue
        relation = inspector.is_ancestor(handoff["git"]["context_commit"], snapshot.commit)
        if relation is False:
            issues.append({"code": "HANDOFF_COMMIT_STALE", "message": f"{handoff_id}: current HEAD does not descend from handoff commit", "severity": "stale"})
        elif relation is None:
            issues.append({"code": "HANDOFF_COMMIT_UNKNOWN", "message": f"{handoff_id}: Git relation cannot be verified", "severity": "blocked"})

    lock_path = store.paths["lock"]
    if is_link(lock_path) or lock_path.exists():
        issues.append({"code": "STORAGE_LOCK_PRESENT", "message": "context storage has a lock; inspect the owner before retrying", "severity": "blocked"})
    temporary = []
    for directory in (store.paths["base"], store.paths["checkpoints"], store.paths["handoffs"]):
        if directory.exists() and directory.is_dir() and not is_link(directory):
            temporary.extend(path.name for pattern in (".specforge-tmp-*", ".specforge-history-*") for path in directory.glob(pattern))
    if temporary:
        issues.append({"code": "STORAGE_TEMPORARY_FILES", "message": "interrupted storage left temporary files; inspect before cleanup", "severity": "review"})

    status = _classify(issues)
    report: dict[str, Any] = {
        "status": status,
        "repository_identity": snapshot.repository_identity,
        "git": {
            "branch": snapshot.branch,
            "commit": snapshot.commit,
            "detached": snapshot.detached,
            "working_tree": snapshot.working_tree,
            "changes": [change.__dict__ for change in snapshot.changes],
            "locally_known_remote_tracking_refs": snapshot.remote_tracking_refs,
            "remote_state": "local tracking references only; no remote query performed",
        },
        "checkpoint": None,
        "issues": issues,
    }
    if checkpoint is not None and checkpoint_raw is not None:
        artifact = f".specforge/context/checkpoints/{checkpoint['checkpoint_id']}.json"
        report["checkpoint"] = {
            "id": checkpoint["checkpoint_id"],
            "schema_version": checkpoint["schema_version"],
            "context_commit": checkpoint["git"]["context_commit"],
            "artifact_sha256": sha256_bytes(checkpoint_raw),
            "artifact_path": artifact,
            "containing_commit": inspector.commit_containing_artifact(artifact),
            "pointer_valid": pointer_valid,
            "local_persistence": "saved",
        }
        containing = report["checkpoint"]["containing_commit"]
        known_remote = []
        if containing:
            for ref, revision in snapshot.remote_tracking_refs.items():
                if inspector.is_ancestor(containing, revision) is True:
                    known_remote.append(ref)
        report["checkpoint"]["committed"] = containing is not None
        report["checkpoint"]["available_in_locally_known_remote_refs"] = known_remote
        report["checkpoint"]["remote_verified"] = False
    return report


def restore_context(root: Path, checkpoint_id: str | None = None) -> dict[str, Any]:
    report = audit_context(root, checkpoint_id)
    if report["checkpoint"] is None:
        report["recovered_context"] = None
        report["recovery_note"] = "No checkpoint content was recovered. Missing or invalid context is reported without changing files."
        return report
    try:
        record, _ = ContextStore(root).read_checkpoint(report["checkpoint"]["id"])
    except ContextError as exc:
        report["status"] = "BLOCKED"
        report["issues"].append({"code": "RESTORE_READ_FAILED", "message": str(exc), "severity": "blocked"})
        report["recovered_context"] = None
        return report
    report["recovered_context"] = {
        "objective": record["objective"],
        "sprint": record["sprint"],
        "authorized_scope": record["authorized_scope"],
        "decision_refs": record["decision_refs"],
        "acceptance_refs": record["acceptance_refs"],
        "references": record["references"],
        "evidence": record["evidence"],
        "changes": record["changes"],
        "blockers": record["blockers"],
        "pending": record["pending"],
        "constraints": record["constraints"],
        "next_action": record["next_action"],
        "non_persisted_information": record["non_persisted_information"],
    }
    report["recovery_note"] = "Context is read-only. Local modifications are not restored from this checkpoint; no Git or filesystem rollback was performed."
    return report


def _classify(issues: list[dict[str, str]]) -> str:
    severities = {item["severity"] for item in issues}
    if "blocked" in severities:
        return "BLOCKED"
    if "stale" in severities:
        return "STALE"
    if "review" in severities:
        return "NEEDS_REVIEW"
    return "READY"
