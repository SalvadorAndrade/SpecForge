"""Structural and semantic validation for the one canonical Project Manifest schema."""

from __future__ import annotations

from datetime import datetime, timezone
import hashlib
from pathlib import Path
import subprocess
from sysconfig import get_path
from typing import Any

from specforge.approvals import validate_approval
from specforge.contracts import packaged_schema, read_json, validate
from specforge.context.common import ContextError, canonical_json, safe_repo_path, valid_date_time
from specforge.git.inspector import GitInspector


CANONICAL_SCHEMA_PATH = "schemas/project-manifest.schema.json"
INSTALLED_SCHEMA_PATH = "share/specforge/schemas/project-manifest.schema.json"


def _load_manifest_schema(root: Path) -> tuple[dict[str, Any], str]:
    # Trust the schema shipped with this SpecForge distribution, never a
    # same-named file in the project currently being evaluated.
    source_root = Path(__file__).resolve().parents[2]
    repository_schema = source_root / CANONICAL_SCHEMA_PATH
    if repository_schema.exists() or repository_schema.is_symlink():
        safe_path = safe_repo_path(source_root, CANONICAL_SCHEMA_PATH, must_exist=True)
        return read_json(safe_path), "canonical-source-tree"
    installed_schema = Path(get_path("data")) / INSTALLED_SCHEMA_PATH
    if installed_schema.is_symlink() or not installed_schema.is_file():
        raise ContextError("canonical Project Manifest schema is unavailable from the repository and installed package")
    return read_json(installed_schema), "installed-package"


def _is_specforge_repository(root: Path) -> bool:
    return (root / "framework.yaml").is_file() and (root / "src/specforge/cli.py").is_file()


def _approval_checks(root: Path, manifest: dict[str, Any], as_of: str | None, *, trust_policy_path: Path | None = None, approval_request: dict[str, Any] | None = None) -> list[dict[str, Any]]:
    project_id = manifest["project"]["id"]
    checks: list[tuple[str, str, tuple[str, ...], float | None]] = []
    for name in ("cicd", "ai"):
        budget = manifest["budgets"][name]
        amount = budget["additional_monthly_usd"]
        if amount > 0:
            checks.append((budget.get("approval_reference", ""), f"budget.{name}.additional_monthly_usd", (f"budget:{name}",), amount))
    stack = manifest["stack"]
    if stack["status"] == "approved":
        checks.append((stack["approval_reference"], "manifest.stack.approve", ("selection:stack",), None))
    deployment = manifest["deployment"]
    if deployment["status"] == "approved":
        checks.append((deployment["approval_reference"], "manifest.deployment.approve", ("selection:deployment",), None))
    starter = manifest["starter"]
    if starter["status"] == "approved":
        checks.append((starter["approval_reference"], "manifest.starter.approve", (f"component:{starter['id']}",), None))
    elif starter["status"] == "none":
        checks.append((starter["approval_reference"], "manifest.starter.none", ("selection:starter",), None))
    if starter.get("security_review", {}).get("status") == "accepted-risk":
        checks.append((starter["security_review"]["approval_reference"], "manifest.starter.accept-risk", (f"component:{starter['id']}",), None))
    for kind in ("skills", "mcp"):
        for item in manifest[kind]:
            if item.get("approval") == "approved":
                checks.append((item["approval_reference"], f"manifest.{kind[:-1] if kind == 'skills' else 'mcp'}.approve", (f"component:{item['id']}",), None))
            if item.get("security_review", {}).get("status") == "accepted-risk":
                component_kind = kind[:-1] if kind == "skills" else "mcp"
                checks.append((item["security_review"]["approval_reference"], f"manifest.{component_kind}.accept-risk", (f"component:{item['id']}",), None))
    results = []
    for reference, action, scope, amount in checks:
        result = validate_approval(root, reference, expected_action=action, project_id=project_id, required_role="product_owner", required_scope=scope, expected_destination=f"project:{project_id}", expected_budget_usd=amount, as_of=as_of, trust_policy_path=trust_policy_path, request=approval_request)
        results.append(result)
    return results


def validate_manifest(root: Path, manifest: Any, *, as_of: str | None = None, trust_policy_path: Path | None = None, approval_request: dict[str, Any] | None = None) -> dict[str, Any]:
    root = root.resolve(strict=True)
    observed_at = as_of or datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    if not valid_date_time(observed_at):
        return {"status": "BLOCKED", "errors": ["as_of must be a timezone-qualified RFC 3339 timestamp"], "semantic_errors": [], "schema": CANONICAL_SCHEMA_PATH}
    try:
        schema, schema_source = _load_manifest_schema(root)
    except (ContextError, OSError) as exc:
        return {"status": "BLOCKED", "errors": [str(exc)], "schema": CANONICAL_SCHEMA_PATH}
    structural = validate(schema, manifest)
    schema_sha256 = hashlib.sha256(canonical_json(schema)).hexdigest()
    if structural:
        return {"status": "INVALID", "errors": structural, "semantic_errors": [], "schema": CANONICAL_SCHEMA_PATH, "schema_is_canonical": True, "schema_sha256": schema_sha256, "schema_source": schema_source}
    assert isinstance(manifest, dict)
    semantic: list[str] = []
    for collection in ("skills", "mcp"):
        seen: set[str] = set()
        for index, item in enumerate(manifest.get(collection, [])):
            identifier = item["id"].strip().casefold()
            if identifier in seen:
                semantic.append(f"/{collection}/{index}/id: duplicate identifier in {collection}")
            seen.add(identifier)

    for name, relative in manifest["documentation"].items():
        try:
            safe_repo_path(root, relative, must_exist=True)
        except ContextError as exc:
            semantic.append(f"/documentation/{name}: {exc}")
    for path, item in [("starter", manifest["starter"]), *[(f"skills/{i}", x) for i, x in enumerate(manifest["skills"])], *[(f"mcp/{i}", x) for i, x in enumerate(manifest["mcp"])] ]:
        review = item.get("security_review")
        if review:
            try:
                safe_repo_path(root, review["evidence"], must_exist=True)
            except ContextError as exc:
                semantic.append(f"/{path}/security_review/evidence: {exc}")

    approval_results = _approval_checks(root, manifest, observed_at, trust_policy_path=trust_policy_path, approval_request=approval_request)
    for result in approval_results:
        if result["status"] not in {"DECLARATION_VALID", "VERIFIED_VALID", "NEEDS_REVIEW"}:
            semantic.append(f"/approvals/{result.get('reference', '')}: {result.get('reason') or '; '.join(result.get('errors', []))}")

    version = manifest["specforge"]["version"]
    if not version.strip() or any(character.isspace() for character in version.strip()):
        semantic.append("/specforge/version: producer version must be a non-empty token")
    source_commit = manifest["specforge"].get("source_commit")
    producer_commit_check = "format-only"
    if source_commit and _is_specforge_repository(root):
        producer_commit_check = "local-project-history"
        try:
            result = subprocess.run(["git", "-C", str(root), "cat-file", "-e", f"{source_commit}^{{commit}}"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10, check=False)
            known = result.returncode == 0
        except (OSError, subprocess.TimeoutExpired):
            known = False
        if not known:
            semantic.append("/specforge/source_commit: source commit is not present in the local repository")
        else:
            try:
                ancestry = subprocess.run(["git", "-C", str(root), "merge-base", "--is-ancestor", source_commit, "HEAD"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=10, check=False)
            except (OSError, subprocess.TimeoutExpired):
                ancestry = None
            if ancestry is None or ancestry.returncode:
                semantic.append("/specforge/source_commit: source commit is not verifiably in the current project history")

    return {
        "status": "VALID" if not semantic else "INVALID",
        "errors": [],
        "semantic_errors": semantic,
        "schema": CANONICAL_SCHEMA_PATH,
        "schema_is_canonical": True,
        "schema_sha256": schema_sha256,
        "schema_source": schema_source,
        "project_id": manifest["project"]["id"],
        "project_state": manifest["project"]["state"],
        "readiness_granted": False,
        "approval_evidence": approval_results,
        "approval_authenticity": "verified" if approval_results and all(item.get("authenticity") == "verified_signature_and_policy" for item in approval_results) else "not_verified",
        "effective_permissions": "not_verified",
        "as_of": observed_at,
        "producer_source_commit_check": producer_commit_check,
    }


def validate_manifest_file(root: Path, input_path: Path, *, as_of: str | None = None) -> dict[str, Any]:
    try:
        manifest = read_json(input_path)
    except ContextError as exc:
        return {"status": "INVALID", "errors": [str(exc)], "semantic_errors": []}
    return validate_manifest(root, manifest, as_of=as_of)
