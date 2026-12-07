"""Versioned approval verification and read-only permission observations.

Signatures are delegated to OpenSSH. A signature is useful only when its
trust policy has a verified boundary outside the evaluated repository.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import shutil
import stat
import subprocess
from typing import Any
from urllib.parse import quote, urlsplit

from specforge.contracts import packaged_schema, read_json, validate
from specforge.context.common import ContextError, canonical_json, safe_repo_path, valid_date_time
from specforge.git.inspector import GitInspector, GitInspectionError
from specforge.assurance import signed_assurance


NAMESPACE = "specforge-approval-v2"
_L1 = {
    "discovery.read", "documentation.write", "implementation.write", "tests.execute",
    "filesystem.read", "filesystem.write", "docker.local", "filesystem.local",
    "git.commit",
    "activity.implementation", "activity.initialize", "scope.local_implementation",
    "scope.local_initialization", "bootstrap.apply", "manifest.stack.approve",
    "manifest.deployment.approve", "manifest.starter.approve", "manifest.starter.none",
    "manifest.skill.approve", "manifest.mcp.approve", "bootstrap.starter.import",
    "sprint.approve", "sprint.scope.revise",
}
_L2 = {"repository.create", "git.push", "pull_request.create"}
_L3 = {
    "merge", "release", "production", "destructive", "spend", "operation.merge",
    "operation.deploy", "operation.release", "operation.publish", "operation.destroy",
    "operation.destructive", "operation.production", "operation.spend",
    "manifest.cicd.accept-risk", "manifest.ai.accept-risk", "manifest.starter.accept-risk",
    "manifest.skill.accept-risk", "manifest.mcp.accept-risk", "budget.ai.additional_monthly_usd",
    "budget.cicd.additional_monthly_usd", "budget", "budget.discovery.additional_usd",
    "ai-consumption", "deployment", "bootstrap.starter.finding.review",
}
_FS_ACCESS_OPERATIONS = {"discovery.read", "filesystem.read", "filesystem.write", "documentation.write", "implementation.write", "bootstrap.apply"}
_GITHUB_BRANCH_OPERATIONS = {"git.push", "pull_request.create", "operation.publish", "merge", "operation.merge"}
_DOCUMENTARY_RESTRICTION_PREFIX = "note:"
_RESTRICTION_OPERATIONS = {
    "no-merge": {"merge", "operation.merge"},
    "no-release": {"release", "operation.release", "operation.publish"},
    "no-production": {"production", "operation.deploy"},
    "no-destructive": {"destructive", "operation.destroy", "operation.destructive"},
    "no-spend": {"spend", "budget", "budget.authorize", "budget.spend", "operation.spend"},
    "no-push": {"git.push"},
    "no-pull-request": {"pull_request.create"},
    "no-repository-create": {"repository.create"},
    "no-filesystem-write": {"filesystem.write", "documentation.write", "implementation.write", "bootstrap.apply"},
}


def classify_operation(operation: str) -> int | None:
    """Return the approved bounded risk level; unknown operations stay unclassified."""
    if operation in _L1:
        return 1
    if operation in _L2:
        return 2
    if operation in _L3:
        return 3
    if operation in {"budget.authorize", "budget.spend"}:
        return 3
    return None


def _trusted_system_executable(name: str) -> tuple[str | None, str]:
    """Resolve a host tool only when its bytes and parent chain are OS-owned.

    PATH remains a discovery hint, never the trust decision. This bounded POSIX
    check does not defend against root, filesystem/ACL races, or a compromised
    operating system; unsupported layouts stay review-only.
    """
    located = shutil.which(name)
    if not located:
        return None, f"{name} is unavailable"
    candidate = Path(located)
    if not candidate.is_absolute():
        return None, f"{name} did not resolve to an absolute executable"
    try:
        resolved = candidate.resolve(strict=True)
        info = os.stat(resolved, follow_symlinks=False)
        if not stat.S_ISREG(info.st_mode) or not (info.st_mode & 0o111):
            return None, f"{name} is not a regular executable file"
        if info.st_uid != 0 or info.st_mode & (stat.S_IWGRP | stat.S_IWOTH):
            return None, f"{name} is not protected by an OS-owned, non-writable installation"
        for parent in resolved.parents:
            parent_info = os.stat(parent, follow_symlinks=False)
            if not stat.S_ISDIR(parent_info.st_mode) or parent_info.st_uid != 0 or parent_info.st_mode & (stat.S_IWGRP | stat.S_IWOTH):
                return None, f"{name} has a parent directory outside the protected OS-owned path model"
        return str(resolved), "absolute executable resolved and protected by OS-owned path metadata"
    except (OSError, RuntimeError):
        return None, f"{name} executable path could not be verified"


def _evaluate_restrictions(items: Any, operation: str) -> dict[str, Any]:
    """Classify signed restrictions; unknown mandatory language blocks validity."""
    if not isinstance(items, list) or any(not isinstance(item, str) or not item.strip() for item in items):
        return {"status": "NEEDS_REVIEW", "documentary": [], "evaluated": [], "unresolved": ["restriction list is malformed"], "conflicts": []}
    documentary: list[str] = []
    evaluated: list[str] = []
    unresolved: list[str] = []
    conflicts: list[str] = []
    for item in items:
        normalized = item.strip()
        if normalized.casefold().startswith(_DOCUMENTARY_RESTRICTION_PREFIX):
            if normalized[len(_DOCUMENTARY_RESTRICTION_PREFIX):].strip():
                documentary.append(normalized)
            else:
                unresolved.append(normalized)
            continue
        denied_operations = _RESTRICTION_OPERATIONS.get(normalized.casefold())
        if denied_operations is None and normalized.startswith("deny:"):
            denied_operations = {normalized[len("deny:"):].strip()}
            if not next(iter(denied_operations), "") or next(iter(denied_operations)) not in _L1 | _L2 | _L3:
                denied_operations = None
        if denied_operations is None:
            unresolved.append(normalized)
            continue
        evaluated.append(normalized)
        if operation in denied_operations:
            conflicts.append(normalized)
    status = "BLOCKED" if conflicts else "NEEDS_REVIEW" if unresolved else "EVALUATED"
    return {"status": status, "documentary": documentary, "evaluated": evaluated, "unresolved": unresolved, "conflicts": conflicts}


def observed_executor_identity(adapter: str) -> tuple[str | None, str]:
    """Observe a host principal; a caller-supplied label is never the identity source."""
    if adapter == "filesystem":
        uid = os.geteuid() if hasattr(os, "geteuid") else os.getuid()
        return f"uid:{uid}", "current effective operating-system UID; this does not identify a particular agent session"
    if adapter == "github":
        gh, trust_reason = _trusted_system_executable("gh")
        if not gh:
            return None, trust_reason
        try:
            result = subprocess.run([gh, "api", "user"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=12, check=False, shell=False, env={**os.environ, "PATH": os.defpath, "LC_ALL": "C"})
            value = json.loads(result.stdout) if result.stdout else None
            login = value.get("login") if result.returncode == 0 and isinstance(value, dict) else None
            return (f"github:{login}", f"authenticated GitHub login observed through protected gh api user; {trust_reason}; scopes and operation permission are separate") if isinstance(login, str) else (None, "authenticated GitHub identity is unavailable")
        except (OSError, subprocess.SubprocessError, json.JSONDecodeError):
            return None, "authenticated GitHub identity could not be observed"
    return None, "executor surface is unsupported"


def subject_digest(payload: dict[str, Any]) -> str:
    """Digest the reusable material scope, deliberately excluding Git HEAD."""
    content = {
        "project_id": payload.get("project_id"),
        "repository_identity": payload.get("repository_identity"),
        "executor": payload.get("executor"),
        "sprint_ids": payload.get("scope", {}).get("sprint_ids"),
        "task_ids": payload.get("scope", {}).get("task_ids"),
        "labels": payload.get("scope", {}).get("labels"),
        "operations": payload.get("scope", {}).get("operations"),
        "destination": payload.get("destination"),
        "budget": payload.get("budget"),
        "restrictions": payload.get("restrictions"),
    }
    return hashlib.sha256(canonical_json(content)).hexdigest()


def trust_boundary(policy_path: Path, repository_root: Path) -> tuple[bool, str]:
    """Conservatively reject same-user, repository-local or writable trust stores.

    ACLs and remote trust roots are platform-specific; this check deliberately
    does not claim to inspect ACLs. A deployment requiring ACL-based controls
    must keep the result at NEEDS_REVIEW unless its host policy documents them.
    """
    try:
        raw = Path(os.path.abspath(policy_path))
        cursor = Path(raw.anchor)
        for part in raw.parts[1:]:
            cursor = cursor / part
            if cursor.is_symlink():
                return False, "trust path contains a symlink"
        policy = policy_path.resolve(strict=True)
        repo = repository_root.resolve(strict=True)
        if policy == repo or repo in policy.parents:
            return False, "trust policy is inside the evaluated repository"
        if policy.is_symlink() or not policy.is_file():
            return False, "trust policy must be a regular non-symlink file"
        euid = os.geteuid() if hasattr(os, "geteuid") else os.getuid()
        if not (os.supports_effective_ids and os.access in os.supports_effective_ids):
            return False, "host cannot inspect effective write access for the trust boundary"
        chain = [policy, *policy.parents]
        for item in chain:
            info = item.stat(follow_symlinks=False)
            try:
                writable_by_process = os.access(item, os.W_OK, effective_ids=True)
            except (OSError, TypeError, NotImplementedError):
                return False, "effective trust-path access could not be inspected"
            if info.st_uid == euid or writable_by_process or info.st_mode & (stat.S_IWGRP | stat.S_IWOTH):
                return False, "trust policy or a parent is writable by the current principal or group/other"
            if not item.is_file() and not item.is_dir():
                return False, "trust policy path contains an unsupported filesystem entry"
        return True, "trust policy owner and POSIX mode are outside current-user write control; ACLs are not independently inspected"
    except (OSError, RuntimeError):
        return False, "trust policy protection could not be verified"


def _approval_failure(status: str, reference: str, reason: str, **extra: Any) -> dict[str, Any]:
    assurance = signed_assurance()
    return {
        "schema_version": "1.2.0", "status": status, "reference": reference, "approval_id": extra.pop("approval_id", None), "reason": reason,
        "authenticity": "not_verified", "effective_permission": "not_checked",
        "permission_granted": False, **assurance, **extra,
    }


def _approval_restriction_result(
    status: str, reference: str, reason: str, *, approval_id: str, payload: dict[str, Any],
    policy_id: str, boundary_reason: str, restriction_evaluation: dict[str, Any], operation: str,
) -> dict[str, Any]:
    """Report policy disposition without erasing already verified signature facts."""
    assurance = signed_assurance(verified=True)
    return {
        "schema_version": "1.2.0", "status": status, "reference": reference,
        "approval_id": approval_id, "reason": reason,
        "authenticity": "verified_signature_and_policy", "effective_permission": "not_checked",
        "permission_granted": False, "approver": payload["approver"]["principal"],
        "role": payload["approver"]["role"], "operation": operation,
        "reuse_mode": payload["reuse"]["mode"], "scope_digest": payload["scope"]["subject_digest"],
        "trust_policy": policy_id, "trust_boundary": boundary_reason,
        "restriction_evaluation": restriction_evaluation, **assurance,
    }


def _project_binding_status(root: Path, request: dict[str, Any]) -> tuple[str | None, str | None]:
    """Check a supplied project ID against the local canonical manifest."""
    project_id = request.get("project_id")
    if not isinstance(project_id, str):
        return None, None
    try:
        manifest_path = safe_repo_path(root, ".specforge/manifest.json", must_exist=True)
        manifest = read_json(manifest_path)
    except (ContextError, OSError):
        return "NEEDS_REVIEW", "project ID cannot be bound because the canonical project manifest is unavailable"
    actual = manifest.get("project", {}).get("id") if isinstance(manifest, dict) else None
    if actual != project_id:
        return "BLOCKED", "permission request project ID differs from the canonical project manifest"
    return None, None


def _github_slug(repository_identity: str) -> str | None:
    """Return a normalized owner/repository only for a GitHub repository remote."""
    try:
        parsed = urlsplit(repository_identity)
    except ValueError:
        return None
    if (parsed.hostname or "").casefold() != "github.com":
        return None
    parts = [part for part in parsed.path.strip("/").split("/") if part]
    if len(parts) != 2:
        return None
    repo = parts[1][:-4] if parts[1].endswith(".git") else parts[1]
    if not parts[0] or not repo:
        return None
    return f"{parts[0]}/{repo}".casefold()


def verify_approval_v2(
    root: Path,
    reference: str,
    trust_policy_path: Path | None,
    request: dict[str, Any],
    *,
    as_of: str | None = None,
) -> dict[str, Any]:
    """Verify a v2 approval against an external trust policy and exact request."""
    try:
        approval_path = safe_repo_path(root, reference, must_exist=True)
        payload = read_json(approval_path)
    except (ContextError, OSError) as exc:
        return _approval_failure("BLOCKED", reference, str(exc))
    errors = validate(packaged_schema("approval-evidence-v2.schema.json"), payload)
    if errors:
        return _approval_failure("BLOCKED", reference, "approval payload does not satisfy the v2 contract", errors=errors)
    if not math.isfinite(payload["budget"]["amount"]):
        return _approval_failure("BLOCKED", reference, "approval budget must be finite")
    request_errors = validate(packaged_schema("approval-verification-request.schema.json"), request)
    if request_errors:
        return _approval_failure("NEEDS_REVIEW", reference, "exact current request does not satisfy its versioned scope contract", errors=request_errors)
    approval_id = payload["approval_id"]
    if payload["scope"]["subject_digest"] != subject_digest(payload):
        return _approval_failure("BLOCKED", reference, "material scope digest does not match the signed payload", approval_id=approval_id)
    try:
        snapshot = GitInspector(root).inspect()
    except (GitInspectionError, OSError, ValueError):
        return _approval_failure("NEEDS_REVIEW", reference, "repository identity could not be verified", approval_id=approval_id)
    if payload["destination"]["repository_identity"] != payload["repository_identity"]:
        return _approval_failure("BLOCKED", reference, "approval destination repository differs from its project repository", approval_id=approval_id)
    requested_repository = request.get("repository_identity")
    if requested_repository is not None and requested_repository != snapshot.repository_identity:
        return _approval_failure("BLOCKED", reference, "request repository identity differs from the current Git repository", approval_id=approval_id)
    try:
        project_manifest_path = safe_repo_path(root, ".specforge/manifest.json", must_exist=False)
    except ContextError:
        return _approval_failure("BLOCKED", reference, "canonical project manifest path is unsafe", approval_id=approval_id)
    if project_manifest_path.exists():
        try:
            project_manifest = read_json(project_manifest_path)
        except ContextError:
            return _approval_failure("BLOCKED", reference, "canonical project manifest is unreadable", approval_id=approval_id)
        if not isinstance(project_manifest, dict) or project_manifest.get("project", {}).get("id") != request["project_id"]:
            return _approval_failure("BLOCKED", reference, "request project ID differs from the canonical project manifest", approval_id=approval_id)
    current_branch = snapshot.branch
    if request.get("branch") is not None and request.get("branch") != current_branch:
        return _approval_failure("BLOCKED", reference, "requested branch differs from the current repository branch", approval_id=approval_id)
    if not isinstance(current_branch, str) or not current_branch:
        return _approval_failure("NEEDS_REVIEW", reference, "current repository branch could not be verified", approval_id=approval_id)
    expected = {
        "project_id": request.get("project_id"),
        "repository_identity": snapshot.repository_identity,
        "executor": request.get("executor"),
        "branch": current_branch,
        "target": request.get("target"),
    }
    actual = {
        "project_id": payload["project_id"],
        "repository_identity": payload["repository_identity"],
        "executor": payload["executor"],
        "branch": payload["destination"]["branch"],
        "target": payload["destination"]["target"],
    }
    for key, value in expected.items():
        if value is not None and actual[key] != value:
            return _approval_failure("BLOCKED", reference, f"approval {key} does not match the current request", approval_id=approval_id)
    operation = request.get("operation")
    if not isinstance(operation, str) or operation not in payload["scope"]["operations"]:
        return _approval_failure("BLOCKED", reference, "requested operation is outside the approved scope", approval_id=approval_id)
    risk = classify_operation(operation)
    if risk is None:
        return _approval_failure("NEEDS_REVIEW", reference, "operation is not classified by the bounded risk policy", approval_id=approval_id)
    if risk == 3 and payload["reuse"]["mode"] != "single_operation":
        return _approval_failure("BLOCKED", reference, "sensitive operations require a fresh single-operation approval", approval_id=approval_id)
    if payload["reuse"]["mode"] == "single_operation" and payload["reuse"]["operation_id"] != request.get("operation_id"):
        return _approval_failure("BLOCKED", reference, "single-operation approval ID does not match the requested operation", approval_id=approval_id)
    for field in ("sprint_id", "task_id"):
        value = request.get(field)
        if value is not None and value not in payload["scope"]["sprint_ids" if field == "sprint_id" else "task_ids"]:
            return _approval_failure("BLOCKED", reference, f"requested {field.replace('_', ' ')} is outside the approved scope", approval_id=approval_id)
    executor_adapter = request.get("executor_adapter", "filesystem" if risk == 1 else "github")
    required_executor_adapter = "filesystem" if risk == 1 else "github"
    if executor_adapter != required_executor_adapter:
        return _approval_failure("NEEDS_REVIEW", reference, f"operation risk level {risk} requires executor identity from the {required_executor_adapter} surface", approval_id=approval_id)
    observed_executor, executor_limit = observed_executor_identity(executor_adapter)
    declared_executor = request.get("executor")
    if not observed_executor or not isinstance(declared_executor, str) or not declared_executor.strip():
        return _approval_failure("NEEDS_REVIEW", reference, "the current executor identity cannot be independently observed", approval_id=approval_id, executor_limit=executor_limit)
    if declared_executor != observed_executor or payload["executor"] != observed_executor:
        return _approval_failure("BLOCKED", reference, "approval delegation does not match the observed host principal", approval_id=approval_id, observed_executor=observed_executor, executor_limit=executor_limit)
    if payload["approver"]["role"] != request["required_role"]:
        return _approval_failure("BLOCKED", reference, "approver role does not match the requested decision", approval_id=approval_id)
    required_labels = request.get("required_labels", [])
    if not isinstance(required_labels, list) or not set(required_labels).issubset(set(payload["scope"]["labels"])):
        return _approval_failure("BLOCKED", reference, "approval labels do not cover the requested manifest scope", approval_id=approval_id)
    budget = request.get("budget_usd", 0)
    approved_budget = payload["budget"]["amount"]
    if isinstance(budget, bool) or not isinstance(budget, (int, float)) or not math.isfinite(budget) or not math.isfinite(approved_budget) or budget < 0 or approved_budget < budget:
        return _approval_failure("BLOCKED", reference, "requested budget exceeds the approved amount or is invalid", approval_id=approval_id)
    timestamp = as_of or datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")
    if not valid_date_time(timestamp):
        return _approval_failure("BLOCKED", reference, "evaluation time is not a timezone-qualified RFC 3339 date-time", approval_id=approval_id)
    try:
        now = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
        start = datetime.fromisoformat(payload["validity"]["valid_from"].replace("Z", "+00:00"))
        end = datetime.fromisoformat(payload["validity"]["expires_at"].replace("Z", "+00:00"))
    except ValueError:
        return _approval_failure("BLOCKED", reference, "approval validity is malformed", approval_id=approval_id)
    if start > now or end <= now:
        return _approval_failure("BLOCKED", reference, "approval is not currently valid", approval_id=approval_id)
    if trust_policy_path is None:
        return _approval_failure("NEEDS_REVIEW", reference, "no external trust policy was supplied", approval_id=approval_id)
    trusted, boundary_reason = trust_boundary(trust_policy_path, root)
    if not trusted:
        return _approval_failure("NEEDS_REVIEW", reference, boundary_reason, approval_id=approval_id)
    try:
        policy = read_json(trust_policy_path)
        policy_errors = validate(packaged_schema("approval-trust-policy.schema.json"), policy)
    except (ContextError, OSError):
        return _approval_failure("NEEDS_REVIEW", reference, "external trust policy could not be read", approval_id=approval_id)
    if policy_errors:
        return _approval_failure("NEEDS_REVIEW", reference, "external trust policy is invalid", approval_id=approval_id)
    principal = payload["approver"]["principal"]
    role = payload["approver"]["role"]
    if principal in policy["revoked_principals"] or approval_id in policy["revoked_approval_ids"]:
        return _approval_failure("BLOCKED", reference, "approval or signing principal is revoked", approval_id=approval_id)
    signer = next((entry for entry in policy["signers"] if entry["principal"] == principal), None)
    if not signer or signer["role"] != role or payload["project_id"] not in signer["project_ids"] or payload["repository_identity"] not in signer["repository_identities"]:
        return _approval_failure("BLOCKED", reference, "signing principal is not trusted for this role, project and repository", approval_id=approval_id)
    try:
        signer_path = Path(policy["allowed_signers"])
        if not signer_path.is_absolute():
            signer_path = trust_policy_path.parent / signer_path
        if signer_path.is_symlink() or not signer_path.is_file():
            return _approval_failure("NEEDS_REVIEW", reference, "OpenSSH allowed-signers file is unavailable or unsafe", approval_id=approval_id)
        if not trust_boundary(signer_path, root)[0]:
            return _approval_failure("NEEDS_REVIEW", reference, "OpenSSH allowed-signers file is not protected", approval_id=approval_id)
        revoked_path = None
        if policy.get("revoked_keys"):
            revoked_path = Path(policy["revoked_keys"])
            if not revoked_path.is_absolute():
                revoked_path = trust_policy_path.parent / revoked_path
            if revoked_path.is_symlink() or not revoked_path.is_file() or not trust_boundary(revoked_path, root)[0]:
                return _approval_failure("NEEDS_REVIEW", reference, "OpenSSH revoked-key list is unavailable or not protected", approval_id=approval_id)
        signature_path = safe_repo_path(root, reference + ".sig", must_exist=True)
        if signature_path.is_symlink():
            return _approval_failure("BLOCKED", reference, "detached signature is a symlink", approval_id=approval_id)
        ssh_keygen, tool_reason = _trusted_system_executable("ssh-keygen")
        if not ssh_keygen:
            return _approval_failure("NEEDS_REVIEW", reference, tool_reason, approval_id=approval_id)
        command = [ssh_keygen, "-Y", "verify", "-f", str(signer_path), "-I", principal, "-n", policy["namespace"], "-s", str(signature_path)]
        if revoked_path is not None:
            command.extend(["-r", str(revoked_path)])
        process = subprocess.run(
            command,
            input=canonical_json(payload), stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            timeout=10, check=False, shell=False, env={**os.environ, "PATH": os.defpath, "LC_ALL": "C"},
        )
        if process.returncode != 0:
            return _approval_failure("BLOCKED", reference, "OpenSSH signature verification failed", approval_id=approval_id)
    except (OSError, subprocess.SubprocessError, ContextError):
        return _approval_failure("NEEDS_REVIEW", reference, "signature verification could not be completed", approval_id=approval_id)
    restriction_evaluation = _evaluate_restrictions(payload["restrictions"]["items"], operation)
    if restriction_evaluation["status"] == "BLOCKED":
        return _approval_restriction_result("BLOCKED", reference, "a signed restriction prohibits the requested operation", approval_id=approval_id, payload=payload, policy_id=policy["policy_id"], boundary_reason=boundary_reason, restriction_evaluation=restriction_evaluation, operation=operation)
    if restriction_evaluation["status"] != "EVALUATED":
        return _approval_restriction_result("NEEDS_REVIEW", reference, "one or more signed restrictions require interpretation", approval_id=approval_id, payload=payload, policy_id=policy["policy_id"], boundary_reason=boundary_reason, restriction_evaluation=restriction_evaluation, operation=operation)
    return {
        "schema_version": "1.2.0", "status": "VERIFIED_VALID", "reference": reference, "approval_id": approval_id, "reason": None,
        "approver": principal, "role": role, "operation": operation,
        "reuse_mode": payload["reuse"]["mode"], "scope_digest": payload["scope"]["subject_digest"],
        "trust_policy": policy["policy_id"], "trust_boundary": boundary_reason,
        "authenticity": "verified_signature_and_policy", "effective_permission": "not_checked",
        "permission_granted": False, **signed_assurance(verified=True),
        "restriction_evaluation": restriction_evaluation,
    }


def inspect_permission(root: Path, request: dict[str, Any]) -> dict[str, Any]:
    """Read-only observation for the two approved adapters; never grants access."""
    now = datetime.now(timezone.utc)
    observed = now.isoformat(timespec="seconds").replace("+00:00", "Z")
    fresh = (now + timedelta(seconds=30)).isoformat(timespec="seconds").replace("+00:00", "Z")
    adapter = request.get("adapter")
    operation = request.get("operation")
    resource = request.get("resource")
    try:
        current_repository_identity = GitInspector(root).inspect().repository_identity
    except (GitInspectionError, OSError, ValueError):
        current_repository_identity = None
    common = {
        "schema_version": "1.1.0", "adapter": adapter if adapter in {"filesystem", "github"} else "filesystem",
        "project_id": request.get("project_id") if isinstance(request.get("project_id"), str) else None,
        "repository_identity": current_repository_identity,
        "authenticated_identity": None, "general_permission": None,
        "operation": operation if isinstance(operation, str) else "unknown",
        "resource": resource if isinstance(resource, str) else "unknown",
        "observed_at": observed, "fresh_until": fresh, "source": [], "limitations": [], "permission_granted": False,
        "evidence_stage": "PRE_EXECUTION", "operation_outcome": "NOT_ATTEMPTED",
    }
    requested_repository_identity = request.get("repository_identity")
    if requested_repository_identity is not None and requested_repository_identity != current_repository_identity:
        return {**common, "status": "BLOCKED", "effective_permission": "unknown", "limitations": ["permission request repository identity differs from the current repository"]}
    binding_status, binding_reason = _project_binding_status(root, request)
    if binding_status:
        return {**common, "status": binding_status, "effective_permission": "unknown", "limitations": [binding_reason or "project identity could not be verified"]}
    if adapter == "filesystem":
        if not isinstance(resource, str):
            return {**common, "status": "BLOCKED", "effective_permission": "unknown", "limitations": ["a confined repository-relative path is required"]}
        if operation not in _FS_ACCESS_OPERATIONS:
            return {**common, "status": "NEEDS_REVIEW", "effective_permission": "unknown", "limitations": ["filesystem access alone cannot establish permission for this compound host operation"]}
        try:
            target = root.resolve(strict=True) if resource == "." else safe_repo_path(root, resource, must_exist=False)
            if operation in {"discovery.read", "filesystem.read"} and not target.exists():
                return {**common, "status": "BLOCKED", "effective_permission": "unknown", "limitations": ["read target does not exist"]}
            parent = target if target.is_dir() else target.parent
            uid = os.geteuid() if hasattr(os, "geteuid") else os.getuid()
            target_for_check = target if target.exists() else parent
            if operation in {"discovery.read", "filesystem.read"}:
                permission_mode = os.R_OK | os.X_OK if target_for_check.is_dir() else os.R_OK
            elif target_for_check.is_dir():
                permission_mode = os.W_OK | os.X_OK
            else:
                permission_mode = os.W_OK
            try:
                observable = os.supports_effective_ids and os.access in os.supports_effective_ids
                permitted = os.access(target_for_check, permission_mode, effective_ids=True) if observable else False
            except (OSError, TypeError, NotImplementedError):
                observable, permitted = False, False
            if not observable:
                state, effective = "NEEDS_REVIEW", "unknown"
            else:
                state, effective = ("OBSERVED", "allowed") if permitted else ("DENIED", "denied")
            identity = f"uid:{uid}"
            limitations = ["point-in-time effective access is observed without performing a write", "mandatory access controls and subsequent races may change the result"]
            return {**common, "status": state, "authenticated_identity": identity, "general_permission": "filesystem access observed for current effective identity", "effective_permission": effective, "source": ["os.stat", "os.access(effective_ids=True)"], "limitations": limitations}
        except (ContextError, OSError):
            return {**common, "status": "BLOCKED", "effective_permission": "unknown", "limitations": ["resource path is missing, unsafe or unobservable"]}
    if adapter == "github":
        repository = resource
        if not isinstance(repository, str) or repository.count("/") != 1 or any(part in {"", ".", ".."} for part in repository.split("/")):
            return {**common, "status": "BLOCKED", "effective_permission": "unknown", "limitations": ["GitHub resource must be an owner/repository slug"]}
        current_slug = _github_slug(current_repository_identity) if isinstance(current_repository_identity, str) else None
        if current_slug is None or current_slug.casefold() != repository.casefold():
            return {**common, "status": "BLOCKED", "effective_permission": "unknown", "limitations": ["GitHub resource does not match the current repository remote"]}
        if operation in _GITHUB_BRANCH_OPERATIONS and not (isinstance(request.get("branch"), str) and request["branch"]):
            return {**common, "status": "NEEDS_REVIEW", "effective_permission": "unknown", "limitations": ["an exact target branch is required for this GitHub operation"]}
        gh, gh_trust_reason = _trusted_system_executable("gh")
        if not gh:
            return {**common, "status": "UNKNOWN", "effective_permission": "unknown", "limitations": [gh_trust_reason + "; no external identity or permissions were inferred"]}

        def api(path: str) -> tuple[int, Any]:
            try:
                response = subprocess.run([gh, "api", path], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=12, check=False, shell=False, env={**os.environ, "PATH": os.defpath, "LC_ALL": "C"})
                parsed = json.loads(response.stdout) if response.stdout else None
                if response.returncode and b"HTTP 404" in response.stderr:
                    return 404, None
                return response.returncode, parsed
            except (OSError, subprocess.SubprocessError, json.JSONDecodeError):
                return 99, None

        identity_code, identity_data = api("user")
        if identity_code or not isinstance(identity_data, dict) or not isinstance(identity_data.get("login"), str):
            return {**common, "status": "UNKNOWN", "effective_permission": "unknown", "source": ["gh api user"], "limitations": ["authenticated GitHub identity is unavailable; credentials were not inspected"]}
        identity = identity_data["login"]
        repo_path = "repos/" + quote(repository, safe="/")
        repo_code, repo_data = api(repo_path)
        if repo_code == 404:
            return {**common, "status": "UNKNOWN", "authenticated_identity": identity, "effective_permission": "unknown", "source": ["gh api user", "gh api repository"], "limitations": ["repository may be empty/uncreated or inaccessible; create permission cannot be inferred"]}
        if repo_code or not isinstance(repo_data, dict):
            return {**common, "status": "UNKNOWN", "authenticated_identity": identity, "effective_permission": "unknown", "source": ["gh api user"], "limitations": ["repository permission evidence is unavailable"]}
        permissions = repo_data.get("permissions")
        role = next((name for name in ("admin", "maintain", "push", "triage", "pull") if isinstance(permissions, dict) and permissions.get(name) is True), None)
        branch = request.get("branch")
        rule_state = "not_requested"
        sources = ["gh api user", "gh api " + repo_path]
        if isinstance(branch, str) and branch:
            branch_path = repo_path + "/rules/branches/" + quote(branch, safe="")
            rule_code, _rules = api(branch_path)
            protection_code, _protection = api(repo_path + "/branches/" + quote(branch, safe="") + "/protection")
            sources.extend(["GitHub branch rules API", "GitHub branch protection API"])
            rule_state = "observed" if rule_code == 0 or protection_code == 0 else "unavailable_or_absent"
        expected_identity = request.get("expected_identity")
        write_operation = operation in {"git.push", "pull_request.create", "repository.create"}
        if expected_identity and expected_identity.casefold() != identity.casefold():
            status, effective = "DENIED", "denied"
        elif write_operation and role in {"pull", "triage"}:
            status, effective = "DENIED", "denied"
        else:
            status, effective = "NEEDS_REVIEW", "unknown"
        limitations = [
            "repository role is an observation, not proof of token scopes for the requested write",
            "branch rules may be unavailable or may change after this point-in-time observation",
            "GitHub remains the authority at operation time; no action was attempted",
        ]
        if operation == "repository.create":
            limitations.append("empty-repository creation depends on owner/organization policy and cannot be inferred from an existing repository role")
        return {
            **common, "status": status, "authenticated_identity": identity,
            "general_permission": role or "not exposed", "effective_permission": effective,
            "source": sources, "limitations": limitations,
            "repository_state": "empty" if isinstance(repo_data.get("size"), int) and repo_data.get("size") == 0 else "existing",
            "branch_rules_observation": rule_state,
        }
    return {**common, "status": "BLOCKED", "effective_permission": "unknown", "limitations": ["only filesystem and GitHub adapters are in scope"]}
