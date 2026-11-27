"""Local, confined artifact reference and digest checks."""

from __future__ import annotations

import hashlib
import re
import subprocess
from pathlib import Path
from typing import Any

from specforge.context.common import ContextError, safe_repo_path
from specforge.git.inspector import GitInspector


def validate_references(root: Path, references: list[dict[str, Any]]) -> dict[str, Any]:
    root = root.resolve(strict=True)
    snapshot = GitInspector(root).inspect()
    changed = {item.path for item in snapshot.changes}
    results: list[dict[str, Any]] = []
    for item in references:
        relative = item.get("path") if isinstance(item, dict) else None
        purpose = item.get("purpose", "") if isinstance(item, dict) else ""
        expected = item.get("sha256") if isinstance(item, dict) else None
        source_commit = item.get("source_commit") if isinstance(item, dict) else None
        try:
            path = safe_repo_path(root, relative, must_exist=True)
        except (ContextError, TypeError) as exc:
            results.append({"path": relative, "purpose": purpose, "status": "BLOCKED", "reason": str(exc)})
            continue
        data = path.read_bytes()
        actual = hashlib.sha256(data).hexdigest()
        if relative in changed:
            results.append({"path": relative, "purpose": purpose, "status": "NEEDS_REVIEW", "reason": "referenced file has uncommitted Git changes", "sha256": actual})
            continue
        if not isinstance(expected, str) or not re.fullmatch(r"[0-9a-f]{64}", expected):
            results.append({"path": relative, "purpose": purpose, "status": "NEEDS_REVIEW", "reason": "reference has no valid expected SHA-256", "sha256": actual})
            continue
        if actual != expected:
            results.append({"path": relative, "purpose": purpose, "status": "STALE", "reason": "SHA-256 does not match the recorded evidence", "sha256": actual})
            continue
        if source_commit is not None:
            if not isinstance(source_commit, str) or not re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})", source_commit):
                results.append({"path": relative, "purpose": purpose, "status": "BLOCKED", "reason": "source_commit is not a full Git object ID", "sha256": actual})
                continue
            try:
                probe = subprocess.run(["git", "-C", str(root), "cat-file", "-e", f"{source_commit}:{relative}"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10, check=False)
            except (OSError, subprocess.TimeoutExpired):
                results.append({"path": relative, "purpose": purpose, "status": "NEEDS_REVIEW", "reason": "Git artifact reference could not be checked", "sha256": actual})
                continue
            if probe.returncode:
                results.append({"path": relative, "purpose": purpose, "status": "STALE", "reason": "artifact path is absent at the referenced commit", "sha256": actual})
                continue
            try:
                ancestry = subprocess.run(["git", "-C", str(root), "merge-base", "--is-ancestor", source_commit, snapshot.commit], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10, check=False)
            except (OSError, subprocess.TimeoutExpired):
                results.append({"path": relative, "purpose": purpose, "status": "NEEDS_REVIEW", "reason": "Git ancestry could not be checked", "sha256": actual})
                continue
            if ancestry.returncode == 1:
                results.append({"path": relative, "purpose": purpose, "status": "STALE", "reason": "source commit is not an ancestor of the inspected commit", "sha256": actual})
                continue
            if ancestry.returncode:
                results.append({"path": relative, "purpose": purpose, "status": "NEEDS_REVIEW", "reason": "Git could not determine source commit ancestry", "sha256": actual})
                continue
        results.append({"path": relative, "purpose": purpose, "status": "READY", "sha256": actual, "source_commit": source_commit})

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
