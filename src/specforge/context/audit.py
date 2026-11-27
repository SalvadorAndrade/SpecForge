"""Deterministic context audit and read-only restore reporting."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

from specforge.context.common import ContextError, is_link, safe_repo_path, sha256_bytes
from specforge.context.store import (
    ContextStore, local_project_id, render_checkpoint,
    verify_handoff_integrity,
)
from specforge.git.inspector import GitInspector


def _current_pointer_state(store: ContextStore) -> dict[str, Any]:
    """Inspect the current pointer independently of a selected history record."""
    state: dict[str, Any] = {
        "present": False,
        "integrity_valid": False,
        "checkpoint_id": None,
        "digest_valid": False,
        "error": None,
        "checkpoint": None,
        "checkpoint_raw": None,
    }
    path = store.paths["current"]
    try:
        pointer_pair = store.read_pointer()
    except ContextError as exc:
        state["present"] = path.exists() or is_link(path)
        state["error"] = str(exc)
        return state
    if pointer_pair is None:
        state["error"] = "current pointer is absent"
        return state

    state["present"] = True
    pointer, _ = pointer_pair
    state["checkpoint_id"] = pointer["checkpoint_id"]
    try:
        checkpoint, raw = store.read_checkpoint(pointer["checkpoint_id"])
    except ContextError as exc:
        state["error"] = str(exc)
        return state
    digest_valid = sha256_bytes(raw) == pointer["checkpoint_sha256"]
    state["digest_valid"] = digest_valid
    if not digest_valid:
        state["error"] = "current pointer digest does not match checkpoint content"
        return state
    state["integrity_valid"] = True
    state["checkpoint"] = checkpoint
    state["checkpoint_raw"] = raw
    return state


def _is_expired(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    try:
        expires = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return False
    if expires.tzinfo is None:
        return False
    return expires.timestamp() <= datetime.now().astimezone().timestamp()


def _handoff_failure_status(exc: ContextError, *, expired: bool, integrity: str | None) -> str:
    message = str(exc).lower()
    if expired or "expired" in message:
        return "EXPIRED"
    if integrity == "legacy_unverified":
        return "UNVERIFIED_LEGACY"
    if "integrity" in message or "digest" in message:
        return "INTEGRITY_INVALID"
    if "stale" in message or "does not descend" in message:
        return "STALE"
    if "branch differs" in message:
        return "BRANCH_CHANGED"
    return "INVALID"


def _audit_handoffs(
    store: ContextStore,
    selected_checkpoint_id: str | None,
    issues: list[dict[str, str]],
) -> dict[str, list[dict[str, Any]]]:
    groups: dict[str, list[dict[str, Any]]] = {"active": [], "historical": [], "unclassified": []}
    try:
        handoff_ids = store.list_handoffs()
    except ContextError as exc:
        issues.append({"code": "HANDOFF_STORAGE_INVALID", "message": str(exc), "severity": "blocked"})
        return groups

    for handoff_id in handoff_ids:
        try:
            handoff, _ = store.read_handoff_artifact(handoff_id)
        except ContextError as exc:
            groups["unclassified"].append({"id": handoff_id, "status": "UNCLASSIFIED", "message": str(exc)})
            issues.append({"code": "HANDOFF_UNCLASSIFIED", "message": f"{handoff_id}: context relation cannot be verified: {exc}", "severity": "review"})
            continue

        source_id = handoff["source_checkpoint"]["checkpoint_id"]
        expired = _is_expired(handoff.get("expires_at"))
        historical = selected_checkpoint_id is None or source_id != selected_checkpoint_id or expired
        try:
            integrity_status = verify_handoff_integrity(handoff)
        except ContextError:
            integrity_status = "invalid"
        try:
            store.read_handoff(handoff_id)
            status = "VALID"
            message = None
            if integrity_status == "legacy_unverified":
                status = "UNVERIFIED_LEGACY"
                message = "schema 1.0 contains no handoff-content integrity digest"
        except ContextError as exc:
            status = _handoff_failure_status(exc, expired=expired, integrity=integrity_status)
            message = str(exc)

        entry = {
            "id": handoff_id,
            "status": status,
            "source_checkpoint_id": source_id,
            "expires_at": handoff.get("expires_at"),
            "integrity": integrity_status,
        }
        if message:
            entry["message"] = message
        if historical:
            groups["historical"].append(entry)
            continue

        groups["active"].append(entry)
        if status == "VALID":
            continue
        if status == "BRANCH_CHANGED":
            code, severity = "HANDOFF_BRANCH_CHANGED", "review"
        elif status == "STALE":
            code, severity = "HANDOFF_STALE", "stale"
        elif status == "UNVERIFIED_LEGACY":
            code, severity = "HANDOFF_LEGACY_UNVERIFIED", "review"
        elif status == "EXPIRED":
            code, severity = "HANDOFF_EXPIRED", "stale"
        elif status == "INTEGRITY_INVALID":
            code, severity = "HANDOFF_INTEGRITY_INVALID", "blocked"
        else:
            code, severity = "HANDOFF_INVALID", "blocked"
        issues.append({"code": code, "message": f"{handoff_id}: {message or status}", "severity": severity})
    return groups


def _audit_persistence(
    store: ContextStore,
    pointer_state: dict[str, Any],
    snapshot: Any,
    issues: list[dict[str, str]],
) -> dict[str, Any]:
    history: list[dict[str, Any]] = []
    orphaned: list[str] = []
    incomplete: list[dict[str, Any]] = []
    pointer_id = pointer_state["checkpoint_id"]
    pointer_valid = pointer_state["integrity_valid"]
    try:
        operations = store.list_persistence_operations()
        checkpoints = store.list_checkpoints()
    except ContextError as exc:
        issues.append({"code": "PERSISTENCE_INVENTORY_INVALID", "message": str(exc), "severity": "blocked"})
        return {
            "pointer_consistent": pointer_valid,
            "checkpoints": history,
            "historical_checkpoints": [],
            "orphaned_checkpoints": orphaned,
            "incomplete_operations": incomplete,
            "unpersisted_store_paths": [
                path for change in snapshot.changes for path in (change.path, change.original_path)
                if path and path.startswith(".specforge/context/")
            ],
        }

    operations_by_id = {record["checkpoint_id"]: record for record in operations}
    checkpoint_records: dict[str, dict[str, Any]] = {}
    for checkpoint_id in checkpoints:
        operation = operations_by_id.get(checkpoint_id)
        referenced = checkpoint_id == pointer_id
        try:
            record, raw = store.read_checkpoint(checkpoint_id)
            checkpoint_records[checkpoint_id] = record
            digest = sha256_bytes(raw)
            if referenced and pointer_valid:
                state = "current"
            elif referenced:
                state = "pointer_inconsistent"
            elif operation and operation["phase"] in {"started", "history_written"}:
                state = "incomplete_orphan"
                orphaned.append(checkpoint_id)
            else:
                # A durable pointer_written journal proves that this artifact
                # was once made current. If a later checkpoint superseded it,
                # it is legitimate history even if post-pointer work stopped.
                state = "historical"
            history.append({
                "id": checkpoint_id,
                "state": state,
                "artifact_sha256": digest,
                "pointer_referenced": referenced,
                "operation_pending": operation is not None,
            })
        except ContextError as exc:
            state = "invalid_current" if referenced else "invalid_historical"
            history.append({
                "id": checkpoint_id,
                "state": state,
                "artifact_sha256": None,
                "pointer_referenced": referenced,
                "operation_pending": operation is not None,
                "message": str(exc),
            })

    for operation in operations:
        checkpoint_id = operation["checkpoint_id"]
        phase = operation["phase"]
        record = checkpoint_records.get(checkpoint_id)
        pointer_matches = pointer_valid and pointer_id == checkpoint_id
        if pointer_matches:
            markdown_matches = False
            if record is not None:
                try:
                    markdown_matches = store.paths["markdown"].read_text(encoding="utf-8") == render_checkpoint(record)
                except OSError:
                    markdown_matches = False
            state = "completed_journal_residue" if markdown_matches else "current_view_incomplete"
        elif record is not None and phase == "pointer_written":
            state = "historical_pointer_written_journal_residue"
        elif record is not None:
            state = "history_written_pointer_not_updated"
        else:
            state = "interrupted_before_history"
        entry = {"checkpoint_id": checkpoint_id, "phase": phase, "state": state}
        incomplete.append(entry)
        if state == "history_written_pointer_not_updated":
            issues.append({"code": "PERSISTENCE_PARTIAL_ORPHAN", "message": f"checkpoint {checkpoint_id} was written but is not referenced by the valid current pointer", "severity": "review"})
        elif state == "historical_pointer_written_journal_residue":
            issues.append({"code": "PERSISTENCE_JOURNAL_RESIDUE", "message": f"checkpoint {checkpoint_id} was referenced by a valid pointer, but post-pointer work left an operation journal", "severity": "review"})
        elif state == "interrupted_before_history":
            issues.append({"code": "PERSISTENCE_INTERRUPTED", "message": f"checkpoint save {checkpoint_id} has a journal but no history artifact", "severity": "review"})
        elif state == "current_view_incomplete":
            issues.append({"code": "PERSISTENCE_VIEW_INCOMPLETE", "message": f"checkpoint {checkpoint_id} is current but its generated Markdown does not match", "severity": "review"})
        else:
            issues.append({"code": "PERSISTENCE_JOURNAL_RESIDUE", "message": f"checkpoint {checkpoint_id} is persisted but its operation journal remains", "severity": "review"})

    temporary: list[str] = []
    for directory in (store.paths["base"], store.paths["checkpoints"], store.paths["handoffs"], store.paths["operations"]):
        if directory.exists() and directory.is_dir() and not is_link(directory):
            temporary.extend(path.name for pattern in (".specforge-tmp-*", ".specforge-history-*") for path in directory.glob(pattern))
    if temporary:
        issues.append({"code": "STORAGE_TEMPORARY_FILES", "message": "interrupted storage left temporary files: " + ", ".join(sorted(temporary)), "severity": "review"})

    return {
        "pointer_consistent": pointer_valid,
        "checkpoints": history,
        "historical_checkpoints": [entry["id"] for entry in history if entry["state"] == "historical"],
        "orphaned_checkpoints": orphaned,
        "incomplete_operations": incomplete,
        "unpersisted_store_paths": sorted({
            path for change in snapshot.changes for path in (change.path, change.original_path)
            if path and path.startswith(".specforge/context/")
        }),
    }


def audit_context(root: Path, checkpoint_id: str | None = None) -> dict[str, Any]:
    inspector = GitInspector(root)
    snapshot = inspector.inspect()
    store = ContextStore(snapshot.root)
    issues: list[dict[str, str]] = []
    pointer_state = _current_pointer_state(store)
    checkpoint: dict[str, Any] | None = None
    checkpoint_raw: bytes | None = None

    if checkpoint_id is not None:
        try:
            checkpoint, checkpoint_raw = store.read_checkpoint(checkpoint_id)
        except ContextError as exc:
            issues.append({"code": "CHECKPOINT_INVALID", "message": str(exc), "severity": "blocked"})
        if pointer_state["present"] and not pointer_state["integrity_valid"]:
            issues.append({"code": "POINTER_OR_CHECKPOINT_INVALID", "message": pointer_state["error"] or "current pointer cannot be verified", "severity": "blocked"})
        elif not pointer_state["present"]:
            issues.append({"code": "CHECKPOINT_MISSING", "message": "current checkpoint pointer is absent; only the explicitly selected history artifact can be inspected", "severity": "review"})
    elif pointer_state["integrity_valid"]:
        checkpoint = pointer_state["checkpoint"]
        checkpoint_raw = pointer_state["checkpoint_raw"]
    elif not pointer_state["present"]:
        issues.append({"code": "CHECKPOINT_MISSING", "message": "current checkpoint pointer is absent", "severity": "blocked"})
    else:
        issues.append({"code": "POINTER_OR_CHECKPOINT_INVALID", "message": pointer_state["error"] or "current pointer cannot be verified", "severity": "blocked"})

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

    # Active handoffs are attached to the verified current pointer, not to an
    # explicitly selected historical checkpoint.
    active_checkpoint_id = pointer_state["checkpoint_id"] if pointer_state["integrity_valid"] else None
    handoffs = _audit_handoffs(store, active_checkpoint_id, issues)
    persistence = _audit_persistence(store, pointer_state, snapshot, issues)
    lock_path = store.paths["lock"]
    if is_link(lock_path) or lock_path.exists():
        issues.append({"code": "STORAGE_LOCK_PRESENT", "message": "context storage has a lock; inspect the owner before retrying", "severity": "blocked"})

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
        "current_pointer": {
            "present": pointer_state["present"],
            "integrity_valid": pointer_state["integrity_valid"],
            "digest_valid": pointer_state["digest_valid"],
            "checkpoint_id": pointer_state["checkpoint_id"],
            "error": pointer_state["error"],
        },
        "checkpoint": None,
        "handoffs": handoffs,
        "persistence": persistence,
        "issues": issues,
    }
    if checkpoint is not None and checkpoint_raw is not None:
        artifact = f".specforge/context/checkpoints/{checkpoint['checkpoint_id']}.json"
        pointer_matches = (
            checkpoint["checkpoint_id"] == pointer_state["checkpoint_id"]
            if pointer_state["checkpoint_id"] is not None else None
        )
        report["checkpoint"] = {
            "id": checkpoint["checkpoint_id"],
            "schema_version": checkpoint["schema_version"],
            "context_commit": checkpoint["git"]["context_commit"],
            "artifact_sha256": sha256_bytes(checkpoint_raw),
            "artifact_path": artifact,
            "selected_artifact_valid": True,
            "matches_current_pointer": pointer_matches,
            "pointer_digest_verified": bool(pointer_state["integrity_valid"] and pointer_matches),
            # Kept as a compatibility alias; this describes the actual current pointer,
            # never an inference from the selected historical checkpoint.
            "pointer_valid": pointer_state["integrity_valid"],
            "containing_commit": inspector.commit_containing_artifact(artifact),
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
