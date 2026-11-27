"""Temporary repository and seed helpers shared by integration tests."""

from __future__ import annotations

import json
from pathlib import Path
import subprocess

from specforge.context.store import ContextStore, prepare_checkpoint
from specforge.git.inspector import GitInspector


def git(root: Path, *args: str) -> str:
    result = subprocess.run(["git", "-C", str(root), *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=False, timeout=10)
    if result.returncode:
        raise AssertionError(f"git {args[0]} failed: {result.stderr}")
    return result.stdout.strip()


def init_repo(root: Path) -> Path:
    root.mkdir(parents=True, exist_ok=True)
    git(root, "init", "--initial-branch=main")
    git(root, "config", "user.name", "SpecForge Test")
    git(root, "config", "user.email", "specforge-test@example.invalid")
    (root / "README.md").write_text("Synthetic SpecForge repository.\n", encoding="utf-8")
    (root / "docs/operations").mkdir(parents=True)
    (root / "docs/operations/checkpoint.md").write_text("# Legacy checkpoint\n", encoding="utf-8")
    git(root, "add", "README.md", "docs/operations/checkpoint.md")
    git(root, "commit", "-m", "test: initial synthetic repository")
    return root


def checkpoint_seed(*, scope: list[str] | None = None, references: list[dict[str, str]] | None = None) -> dict:
    return {
        "session": {"session_id": "synthetic-session", "actor_role": "implementer"},
        "sprint": {"id": "S002", "task_id": "S002-06"},
        "objective": "Exercise checkpoint persistence in a synthetic repository.",
        "authorized_scope": scope or ["Persist a validated local checkpoint", "Review the checkpoint"],
        "decision_refs": ["DC-001", "DC-011", "DC-013", "DC-014"],
        "acceptance_refs": ["AC-002", "AC-008", "AC-009"],
        "references": references or [{"path": "README.md", "purpose": "synthetic project context"}],
        "evidence": [{"summary": "Synthetic fixture setup", "kind": "test", "result": "passed", "path": None}],
        "changes": [],
        "blockers": [],
        "pending": [{"summary": "Independent review", "owner": "architect", "phase": "review"}],
        "constraints": ["No merge", "No Sprint 003", "Additional spend USD 0"],
        "next_action": "Review the generated checkpoint.",
        "non_persisted_information": [],
    }


def save_checkpoint(root: Path, seed: dict | None = None) -> tuple[dict, dict]:
    snapshot = GitInspector(root).inspect()
    record = prepare_checkpoint(seed or checkpoint_seed(), snapshot)
    pointer = ContextStore(root).save_checkpoint(record)
    return record, pointer


def commit_all(root: Path, message: str = "test: persist context artifacts") -> str:
    git(root, "add", "--all")
    git(root, "commit", "-m", message)
    return git(root, "rev-parse", "HEAD")


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))
