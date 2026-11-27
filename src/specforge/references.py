"""Local, confined artifact reference and provenance checks."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import Any

from specforge.context.common import ContextError, safe_repo_path
from specforge.git.inspector import GitInspectionError, GitInspector, GitSnapshot


_SHA256 = re.compile(r"[0-9a-f]{64}")
_GIT_ID = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})")


def validate_references(
    root: Path,
    references: Any,
    *,
    inspector: GitInspector | None = None,
    snapshot: GitSnapshot | None = None,
) -> dict[str, Any]:
    """Check current and, when declared, historical bytes against one Git snapshot."""
    try:
        root = root.resolve(strict=True)
        inspector = inspector or GitInspector(root)
        snapshot = snapshot or inspector.inspect()
    except (OSError, GitInspectionError) as exc:
        return {"status": "BLOCKED", "repository_identity": None, "commit": None, "references": [], "error": exc.__class__.__name__}

    if not isinstance(references, list):
        return {"status": "BLOCKED", "repository_identity": snapshot.repository_identity, "commit": snapshot.commit, "references": [], "error": "references must be a JSON array"}

    changed = {path for item in snapshot.changes for path in (item.path, item.original_path) if path}
    results: list[dict[str, Any]] = []
    for item in references:
        relative = item.get("path") if isinstance(item, dict) else None
        purpose = item.get("purpose", "") if isinstance(item, dict) else ""
        expected = item.get("sha256") if isinstance(item, dict) else None
        source_commit = item.get("source_commit") if isinstance(item, dict) else None
        try:
            path = safe_repo_path(root, relative, must_exist=True)
            data = path.read_bytes()
        except (ContextError, OSError, TypeError) as exc:
            results.append({"path": relative, "purpose": purpose, "status": "BLOCKED", "reason": str(exc) or exc.__class__.__name__})
            continue

        actual = hashlib.sha256(data).hexdigest()
        result: dict[str, Any] = {"path": relative, "purpose": purpose, "sha256": actual}
        if not isinstance(expected, str) or not _SHA256.fullmatch(expected):
            results.append({**result, "status": "NEEDS_REVIEW", "reason": "reference has no valid expected SHA-256"})
            continue

        if source_commit is not None:
            if not isinstance(source_commit, str) or not _GIT_ID.fullmatch(source_commit):
                results.append({**result, "status": "BLOCKED", "reason": "source_commit is not a full Git object ID"})
                continue
            if not inspector.commit_exists(source_commit):
                results.append({**result, "status": "BLOCKED", "reason": "source commit does not exist in the local repository"})
                continue
            relation = inspector.is_ancestor(source_commit, snapshot.commit)
            if relation is False:
                results.append({**result, "status": "STALE", "reason": "source commit is not an ancestor of the inspected commit"})
                continue
            if relation is None:
                results.append({**result, "status": "NEEDS_REVIEW", "reason": "Git could not verify source commit ancestry"})
                continue
            try:
                historical = inspector.read_blob_at_commit(source_commit, relative)
            except GitInspectionError:
                results.append({**result, "status": "STALE", "reason": "artifact path is absent or unreadable at the referenced commit"})
                continue
            historical_digest = hashlib.sha256(historical).hexdigest()
            result["source_commit"] = source_commit
            result["source_sha256"] = historical_digest
            if historical_digest != expected:
                results.append({**result, "status": "STALE", "reason": "declared digest does not match artifact bytes at source_commit"})
                continue

        if relative in changed:
            results.append({**result, "status": "NEEDS_REVIEW", "reason": "referenced file has uncommitted Git changes"})
            continue
        if actual != expected:
            results.append({**result, "status": "STALE", "reason": "current artifact bytes do not match the declared SHA-256"})
            continue
        results.append({**result, "status": "READY", "source_commit": source_commit})

    states = {item["status"] for item in results}
    if "BLOCKED" in states:
        status = "BLOCKED"
    elif "STALE" in states:
        status = "STALE"
    elif "NEEDS_REVIEW" in states:
        status = "NEEDS_REVIEW"
    else:
        status = "READY"
    return {"status": status, "repository_identity": snapshot.repository_identity, "commit": snapshot.commit, "references": results}
