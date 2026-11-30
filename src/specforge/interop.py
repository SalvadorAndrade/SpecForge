"""Local, conservative agent/skill/MCP interoperability helpers for Sprint 006."""
from __future__ import annotations

import hashlib
import json
import math
import os
import re
import shutil
import subprocess
from importlib.resources import files
from pathlib import Path
from typing import Any

from specforge.contracts import packaged_schema, validate
from specforge.context.audit import audit_context, restore_context
from specforge.context.common import ContextError, safe_repo_path
from specforge.git.inspector import GitInspector

SKILL_SCHEMA = "skill-registry.schema.json"
AGENT_SCHEMA = "agent-capabilities.schema.json"
MCP_SCHEMA = "mcp-registry.schema.json"
_ID = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
_SECRET_VALUE = re.compile(r"(?:gh[pousr]_[A-Za-z0-9_]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9_-]{24,}|Bearer\s+[A-Za-z0-9._~-]{16,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)", re.IGNORECASE)


def _catalog(name: str) -> Any:
    try:
        return json.loads(files("specforge").joinpath("catalogs", name).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise ContextError(f"invalid packaged registry: {name}") from exc


def _validate_contract(schema_name: str, value: Any) -> list[str]:
    try:
        return validate(packaged_schema(schema_name), value)
    except Exception as exc:
        raise ContextError(f"invalid interop contract: {schema_name}") from exc


def _non_finite_paths(value: Any, path: str = "$") -> list[str]:
    problems: list[str] = []
    if isinstance(value, float) and not math.isfinite(value):
        problems.append(path)
    elif isinstance(value, dict):
        for key, child in value.items():
            problems.extend(_non_finite_paths(child, f"{path}.{key}"))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            problems.extend(_non_finite_paths(child, f"{path}[{index}]"))
    return problems


def _frontmatter(path: Path) -> tuple[str, str, list[str]]:
    """Parse only the Agent Skills metadata subset used by this repository."""
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return "", "", ["skill file is unreadable"]
    return _frontmatter_text(text)


def _frontmatter_text(text: str) -> tuple[str, str, list[str]]:
    lines = text.splitlines()
    if not lines or lines[0] != "---":
        return "", "", ["frontmatter opening delimiter is missing"]
    try:
        end = lines.index("---", 1)
    except ValueError:
        return "", "", ["frontmatter closing delimiter is missing"]
    values: dict[str, str] = {}
    errors: list[str] = []
    for line in lines[1:end]:
        if not line or line.lstrip().startswith("#"):
            continue
        if "\t" in line or ":" not in line:
            errors.append("unsupported frontmatter syntax")
            continue
        key, raw = line.split(":", 1)
        key, raw = key.strip(), raw.strip()
        if key not in {"name", "description"}:
            errors.append("unsupported frontmatter key")
            continue
        if key in values:
            errors.append("duplicate frontmatter key")
            continue
        if key == "description":
            if len(raw) < 2 or raw[0] != '"' or raw[-1] != '"':
                errors.append("description must use a quoted single-line scalar")
                continue
            try:
                decoded = json.loads(raw)
            except json.JSONDecodeError:
                errors.append("description has invalid quoted scalar")
                continue
        else:
            decoded = raw
        if not isinstance(decoded, str) or not decoded.strip():
            errors.append("frontmatter value is empty")
            continue
        if "\n" in decoded or "\r" in decoded:
            errors.append("frontmatter values must remain single-line")
            continue
        values[key] = decoded
    body = "\n".join(lines[end + 1:]).strip()
    if not body:
        errors.append("skill body is empty")
    name, desc = values.get("name", ""), values.get("description", "")
    if not _ID.fullmatch(name) or len(name) > 64:
        errors.append("skill name violates the supported Agent Skills name rules")
    if len(desc) > 1024:
        errors.append("skill description exceeds 1024 characters")
    return name, desc, errors


def _registry_semantic_errors(root: Path, registry: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if not isinstance(registry, dict) or not isinstance(registry.get("skills"), list) or not isinstance(registry.get("candidates"), list):
        return ["skills registry must contain object, skills array and candidates array"]
    skills = registry["skills"]
    by_id: dict[str, dict[str, Any]] = {}
    by_name: dict[str, str] = {}
    for item in skills:
        if not isinstance(item, dict):
            errors.append("skill entry must be an object")
            continue
        sid = item.get("id", "")
        name = item.get("name", "")
        if not isinstance(sid, str) or not isinstance(name, str):
            errors.append("skill id and name must be strings")
            continue
        if sid in by_id:
            errors.append(f"duplicate skill id: {sid}")
        by_id[sid] = item
        if name in by_name:
            errors.append(f"duplicate skill name: {name}")
        by_name[name] = sid
        if item.get("id") != item.get("name"):
            errors.append(f"skill id/name mismatch: {sid}")
        if Path(item.get("path", "")).parent.name != name:
            errors.append(f"skill directory name does not match metadata: {sid}")
        dependencies = item.get("dependencies", [])
        tags = item.get("tags", [])
        if not isinstance(dependencies, list) or not all(isinstance(value, str) for value in dependencies):
            errors.append(f"skill dependencies must be a string array: {sid}")
            dependencies = []
        if not isinstance(tags, list) or not all(isinstance(value, str) for value in tags):
            errors.append(f"skill tags must be a string array: {sid}")
            tags = []
        if len(set(dependencies)) != len(dependencies):
            errors.append(f"duplicate skill dependency: {sid}")
        if len(set(tags)) != len(tags):
            errors.append(f"duplicate skill tag: {sid}")
        if not item.get("path", "").startswith("skills/core/"):
            errors.append(f"non-canonical skill source path: {sid}")
        try:
            target = safe_repo_path(root, item.get("path", ""), must_exist=True)
            content = target.read_bytes()
        except ContextError:
            try:
                content = files("specforge").joinpath("assets", *Path(item.get("path", "")).parts).read_bytes()
            except (OSError, ValueError):
                errors.append(f"unsafe or missing skill path: {sid}")
                continue
        digest = hashlib.sha256(content).hexdigest()
        if digest != item.get("sha256"):
            errors.append(f"skill source digest mismatch: {sid}")
        parsed_name, parsed_desc, fm_errors = _frontmatter_text(content.decode("utf-8", "replace"))
        if parsed_name != name or parsed_desc != item.get("description"):
            errors.append(f"skill frontmatter does not match registry: {sid}")
        errors.extend(f"{sid}: {message}" for message in fm_errors)
    for item in skills:
        if not isinstance(item, dict) or not isinstance(item.get("id"), str):
            continue
        for dependency in item.get("dependencies", []):
            if dependency not in by_id:
                errors.append(f"missing skill dependency: {item.get('id')} -> {dependency}")
    # Iterative three-color DFS avoids recursion limits for untrusted catalogs.
    state: dict[str, int] = {}
    for start in by_id:
        if state.get(start, 0):
            continue
        stack: list[tuple[str, bool]] = [(start, False)]
        while stack:
            node, exiting = stack.pop()
            if exiting:
                state[node] = 2
                continue
            color = state.get(node, 0)
            if color == 1:
                errors.append(f"cyclic skill dependency involving: {node}")
                continue
            if color == 2:
                continue
            state[node] = 1
            stack.append((node, True))
            for child in by_id[node].get("dependencies", []):
                if child in by_id:
                    if state.get(child) == 1:
                        errors.append(f"cyclic skill dependency: {node} -> {child}")
                    elif state.get(child, 0) == 0:
                        stack.append((child, False))
    candidate_ids: set[str] = set()
    for candidate in registry["candidates"]:
        if not isinstance(candidate, dict):
            errors.append("skill candidate entry must be an object")
            continue
        cid = candidate.get("id", "")
        if not isinstance(cid, str):
            errors.append("skill candidate id must be a string")
            continue
        if cid in candidate_ids or cid in by_id:
            errors.append(f"duplicate skill candidate id: {cid}")
        candidate_ids.add(cid)
        if candidate.get("source") is None and candidate.get("status") != "NEEDS_REVIEW":
            errors.append(f"unidentified candidate must remain NEEDS_REVIEW: {cid}")
    return errors


def validate_skills(root: Path) -> dict[str, Any]:
    registry = _catalog("skills-registry.v1.json")
    contract = _validate_contract(SKILL_SCHEMA, registry)
    issues = contract if contract else _registry_semantic_errors(root, registry)
    skills = registry.get("skills", []) if isinstance(registry, dict) else []
    candidates = registry.get("candidates", []) if isinstance(registry, dict) else []
    return {"status": "VALID" if not issues else "INVALID", "count": len(skills) if isinstance(skills, list) else 0, "candidate_count": len(candidates) if isinstance(candidates, list) else 0, "issues": issues, "write_performed": False}


def list_skills(root: Path) -> dict[str, Any]:
    registry = _catalog("skills-registry.v1.json")
    validation = validate_skills(root)
    if validation["status"] != "VALID" or not isinstance(registry, dict):
        return {"status": "INVALID", "skills": [], "issues": validation["issues"], "write_performed": False}
    return {"status": validation["status"], "skills": registry["skills"], "issues": validation["issues"], "write_performed": False}


def recommend_skills(root: Path, request: Any) -> dict[str, Any]:
    errors = _validate_contract("skill-selection.schema.json", request) + [f"non-finite number at {path}" for path in _non_finite_paths(request)]
    if errors:
        return {"schema_version": "1.0.0", "status": "INVALID", "issues": errors, "recommendations": [], "external_candidates": [], "authorization_granted": False, "installation_performed": False}
    validation = validate_skills(root)
    if validation["status"] != "VALID":
        return {"schema_version": "1.0.0", "status": "BLOCKED", "issues": validation["issues"], "recommendations": [], "blocked_recommendations": [], "external_candidates": [], "authorization_granted": False, "installation_performed": False}
    wanted = {str(value).casefold() for value in request["needs"]}
    if request.get("project_type"):
        wanted.add(request["project_type"].casefold())
    if request.get("phase"):
        wanted.add(request["phase"].casefold())
    if request.get("risk"):
        wanted.add(request["risk"].casefold())
    if request.get("maturity"):
        wanted.add(request["maturity"].casefold())
    wanted.update(str(value).casefold() for value in request.get("stack", []))
    registry = _catalog("skills-registry.v1.json")
    requested_agent = request.get("agent")
    agent_compatibility = {"codex": "codex-cli", "claude-code": "claude-code-project-skills"}.get(requested_agent)
    skills = registry["skills"]
    by_id = {skill["id"]: skill for skill in skills}
    direct: dict[str, list[str]] = {}
    for skill in registry["skills"]:
        tags = {value.casefold() for value in skill["tags"]}
        overlap = sorted(wanted & tags)
        if overlap:
            direct[skill["id"]] = overlap

    # validate_skills has already rejected missing references and cycles. Build one
    # dependency-first order and resolve the union of direct selections in O(V+E).
    dependents: dict[str, list[str]] = {skill["id"]: [] for skill in skills}
    remaining = {skill["id"]: len(skill["dependencies"]) for skill in skills}
    for skill in skills:
        for dependency in skill["dependencies"]:
            dependents[dependency].append(skill["id"])
    ready = [skill["id"] for skill in skills if remaining[skill["id"]] == 0]
    topological: list[str] = []
    cursor = 0
    while cursor < len(ready):
        skill_id = ready[cursor]
        cursor += 1
        topological.append(skill_id)
        for dependent in dependents[skill_id]:
            remaining[dependent] -= 1
            if remaining[dependent] == 0:
                ready.append(dependent)

    eligible: dict[str, bool] = {}
    surface_compatible: dict[str, bool] = {}
    for skill_id in topological:
        skill = by_id[skill_id]
        surface_compatible[skill_id] = not requested_agent or agent_compatibility in skill["compatibility"]
        eligible[skill_id] = surface_compatible[skill_id] and all(eligible[dependency] for dependency in skill["dependencies"])

    blocked_recommendations = []
    for skill_id, matched in direct.items():
        skill = by_id[skill_id]
        blocking_dependencies = [dependency for dependency in skill["dependencies"] if not eligible[dependency]]
        incompatible_dependencies = [dependency for dependency in skill["dependencies"] if not surface_compatible[dependency]]
        if not eligible[skill_id]:
            blocked_recommendations.append({
                "id": skill_id,
                "matched_needs": matched,
                "reason": "skill or a required dependency closure is incompatible with the requested agent surface",
                "surface_compatible": surface_compatible[skill_id],
                "blocking_dependency_ids": blocking_dependencies,
                "incompatible_dependencies": incompatible_dependencies,
            })

    included: set[str] = set()
    stack = [skill_id for skill_id in direct if eligible.get(skill_id, False)]
    while stack:
        skill_id = stack.pop()
        if skill_id in included:
            continue
        included.add(skill_id)
        stack.extend(by_id[skill_id]["dependencies"])

    selected = []
    for skill_id in topological:
        if skill_id not in included:
            continue
        skill = by_id[skill_id]
        selected.append({
            "id": skill_id,
            "path": skill["path"],
            "matched_needs": direct.get(skill_id, []),
            "selection_reason": "DIRECT_NEED" if skill_id in direct else "TRANSITIVE_DEPENDENCY",
            "status": "CANDIDATE",
            "activation": skill["activation"],
            "permissions": skill["permissions"],
        })
    external = []
    candidate_triggers = {
        "impeccable": {"ui", "ux", "ui/ux", "visual-interface", "visual", "design"},
        "spec-kit": {"spec-kit", "speckit", "specification-toolkit"},
        "claude-mem": {"memory-tool", "agent-memory"},
        "goal-spec": {"goalspec", "goal-spec"},
    }
    for candidate in registry["candidates"]:
        if wanted & candidate_triggers.get(candidate["id"], set()):
            external.append({"id": candidate["id"], "status": "NEEDS_REVIEW", "kind": candidate["kind"], "source": candidate["source"], "license": candidate["license"], "version": candidate["version"], "compatibility": candidate["compatibility"], "cost": candidate["cost"], "budget_state": (request.get("budget") or {}).get("evidence_state", "unknown"), "reason": "Need match only; provenance, compatibility, license, effects, cost and duplication require project-specific review", "limitations": candidate["limitations"], "installation_performed": False})
    budget = request.get("budget")
    budget_status = "NOT_PROVIDED" if budget is None else "DECLARED_NOT_AUTHENTICATED"
    if blocked_recommendations and not selected:
        status = "BLOCKED"
    elif blocked_recommendations:
        status = "NEEDS_REVIEW"
    else:
        status = "RECOMMENDED" if selected or external else "NOT_NEEDED"
    return {"schema_version": "1.0.0", "status": status, "project_id": request["project_id"], "context": {"project_type": request.get("project_type"), "stack": request.get("stack", []), "phase": request.get("phase"), "risk": request.get("risk"), "maturity": request.get("maturity"), "agent": requested_agent, "budget_status": budget_status}, "recommendations": selected, "blocked_recommendations": blocked_recommendations, "external_candidates": external, "authorization_granted": False, "installation_performed": False}


def _host_version(agent: str) -> dict[str, Any]:
    if not isinstance(agent, str):
        return {"executable": None, "available": "UNKNOWN", "version": None, "probe": "invalid agent identifier"}
    executable = {"codex": "codex", "claude-code": "claude"}.get(agent)
    if not executable:
        return {"executable": None, "available": "UNKNOWN", "version": None, "probe": "not applicable"}
    located = shutil.which(executable)
    if not located:
        return {"executable": executable, "available": False, "version": None, "probe": "command not found"}
    try:
        result = subprocess.run([located, "--version"], capture_output=True, text=True, timeout=3, check=False, shell=False, env={"PATH": os.environ.get("PATH", ""), "NO_COLOR": "1"})
    except (OSError, subprocess.TimeoutExpired):
        return {"executable": executable, "available": True, "version": None, "probe": "version probe failed"}
    output = (result.stdout or result.stderr).strip().splitlines()
    # Version output is intentionally the only command output included.
    version = output[0][:120] if result.returncode == 0 and output else None
    return {"executable": executable, "available": True, "version": version, "probe": "version only"}


def _adapter_availability(agent: str) -> str:
    if agent in {"codex", "claude-code"}:
        return "AVAILABLE"
    if agent == "chatgpt":
        return "MANUAL"
    return "UNAVAILABLE"


def _doctor_agent(root: Path, selected: dict[str, Any], profiles: list[dict[str, Any]], host: dict[str, Any]) -> dict[str, Any]:
    agent = selected["id"]
    adapter = _adapter_availability(agent)
    surface = next((item for item in selected["surfaces"] if item["id"] == "cli"), None)
    documented = [] if surface is None else [
        {"id": item["id"], "status": item["status"], "method": item["method"]}
        for item in surface["capabilities"]
    ]
    result: dict[str, Any] = {
        "schema_version": "1.0.0",
        "status": "NEEDS_REVIEW",
        "agent": agent,
        "agent_status": selected["status"],
        "surface": {"id": surface["id"], "status": surface["status"], "version": surface["version"]} if surface else {"id": "cli", "status": "UNKNOWN", "version": None},
        "profiles": [profile for profile in profiles if profile["agent_id"] == agent],
        "context_readiness": {"status": "NOT_APPLICABLE", "restore": "NOT_APPLICABLE", "context_audit": "NOT_APPLICABLE"},
        "executable": {"name": host.get("executable"), "available": host.get("available", "UNKNOWN"), "version": host.get("version") or "UNKNOWN", "probe": host.get("probe", "UNKNOWN")},
        "adapter_availability": adapter,
        "documented_capabilities": documented,
        "observed_capabilities": {},
        "authorization": "UNKNOWN",
        "effective_permissions": "UNKNOWN",
        "account_or_quota": "UNKNOWN",
        "inference_started": False,
        "global_configuration_read": False,
    }
    if agent == "chatgpt":
        result["observed_capabilities"] = {"local_diagnostic": "NOT_APPLICABLE", "remote_repository_access": "UNKNOWN"}
        result["limitations"] = ["A local checkout cannot verify a separate ChatGPT conversation or its authorized GitHub connector"]
        return result

    instructions = {"AGENTS.md": (root / "AGENTS.md").is_file(), "CLAUDE.md": (root / "CLAUDE.md").is_file()}
    try:
        restore = restore_context(root)
        audit = audit_context(root)
    except Exception:
        restore = {"status": "BLOCKED"}
        audit = {"status": "BLOCKED"}
    context_statuses = (restore.get("status", "UNKNOWN"), audit.get("status", "UNKNOWN"))
    if all(value == "READY" for value in context_statuses):
        context_status = "READY"
    elif "BLOCKED" in context_statuses or "INVALID" in context_statuses:
        context_status = "BLOCKED"
    elif "STALE" in context_statuses:
        context_status = "STALE"
    else:
        context_status = "NEEDS_REVIEW"
    projection = adapter_audit(root, agent)
    projection_status = projection.get("status", "INVALID")
    result["context_readiness"] = {"status": context_status, "restore": context_statuses[0], "context_audit": context_statuses[1]}
    result["observed_capabilities"] = {
        "instructions": {name: "PRESENT" if present else "MISSING" for name, present in instructions.items()},
        "skill_projection_audit": projection_status,
        "project_skill_paths": {".agents/skills": (root / ".agents/skills").is_dir(), ".claude/skills": (root / ".claude/skills").is_dir()},
    }
    result["projection"] = {"status": projection_status, "missing_count": projection.get("missing_count", 0), "conflict_count": projection.get("conflict_count", 0)}
    available = host.get("available")
    if context_status == "BLOCKED" or available is False or adapter == "UNAVAILABLE":
        status = "BLOCKED"
    elif context_status == "STALE":
        status = "STALE"
    elif projection_status == "INVALID":
        status = "INVALID"
    elif context_status == "READY" and available is True and bool(host.get("version")) and adapter == "AVAILABLE" and projection_status == "MATCH":
        status = "READY"
    else:
        status = "NEEDS_REVIEW"
    result["status"] = status
    result["limitations"] = ["READY describes local context, executable and adapter checks only; it does not establish account access, authorization or effective host permissions"]
    return result


def describe_agent(root: Path, agent: str, doctor: bool = False) -> dict[str, Any]:
    registry = _catalog("agent-capabilities.v1.json")
    errors = _validate_contract(AGENT_SCHEMA, registry)
    if errors or not isinstance(registry, dict):
        return {"status": "INVALID", "schema_issues": errors, "inference_started": False, "global_configuration_read": False}
    agent_ids = {item["id"] for item in registry["agents"]}
    profiles = registry.get("profiles", [])
    profile_ids: set[str] = set()
    for profile in profiles:
        errors.extend(_validate_contract("agent-profile.schema.json", profile))
        if profile.get("profile_id") in profile_ids:
            errors.append("duplicate agent profile id")
        profile_ids.add(profile.get("profile_id"))
        owner = next((item for item in registry["agents"] if item["id"] == profile.get("agent_id")), None)
        surface = next((item for item in owner["surfaces"] if item["id"] == profile.get("surface_id")), None) if owner else None
        if surface is None:
            errors.append(f"agent profile references an unknown surface: {profile.get('profile_id')}")
        else:
            known_capabilities = {item["id"] for item in surface["capabilities"]}
            if set(profile.get("capability_ids", [])) - known_capabilities:
                errors.append(f"agent profile references an unknown capability: {profile.get('profile_id')}")
    for record in registry["agents"]:
        evidence_ids = [item["id"] for item in record["evidence"]]
        if len(evidence_ids) != len(set(evidence_ids)):
            errors.append(f"duplicate capability evidence id: {record['id']}")
        known_evidence = set(evidence_ids)
        for surface in record["surfaces"]:
            for capability in surface["capabilities"]:
                if set(capability["evidence_refs"]) - known_evidence:
                    errors.append(f"capability references missing evidence: {record['id']}/{surface['id']}/{capability['id']}")
    if errors or agent not in agent_ids:
        return {"status": "INVALID" if errors else "UNKNOWN", "schema_issues": errors, "inference_started": False, "global_configuration_read": False}
    selected = next((item for item in registry["agents"] if item["id"] == agent), None)
    if selected is None:
        return {"status": "INVALID", "error": "unknown agent identifier"}
    host = _host_version(agent)
    result: dict[str, Any] = {"status": selected["status"], "agent_status": selected["status"], "profiles": [profile for profile in profiles if profile["agent_id"] == agent], "agent": selected, "host": host, "schema_issues": errors, "account_or_quota": "UNKNOWN", "inference_started": False, "global_configuration_read": False}
    if doctor:
        return _doctor_agent(root, selected, profiles, host)
    return result


def _projection_files(root: Path, agent: str) -> list[dict[str, Any]]:
    if agent not in {"codex", "claude-code"}:
        return []
    registry = _catalog("skills-registry.v1.json")
    prefix = ".agents/skills" if agent == "codex" else ".claude/skills"
    files_out = []
    for skill in registry["skills"]:
        dest = f"{prefix}/{skill['name']}/SKILL.md"
        try:
            source = safe_repo_path(root, skill["path"], must_exist=True)
            target = safe_repo_path(root, dest)
            if target.exists():
                if target.is_dir():
                    state = "CONFLICT"
                    digest = None
                else:
                    digest = hashlib.sha256(target.read_bytes()).hexdigest()
                    state = "MATCH" if digest == skill["sha256"] else "CUSTOM"
            else:
                state, digest = "MISSING", None
            if target.is_symlink():
                state, digest = "UNSAFE", None
        except ContextError:
            source = None
            digest = None
            state = "UNSAFE"
        files_out.append({"source": skill["path"], "destination": dest, "sha256": skill["sha256"], "state": state, "existing_sha256": digest, "effect": "LOCAL_WRITE"})
    return files_out


def adapter_plan(root: Path, agent: str) -> dict[str, Any]:
    if not isinstance(agent, str) or agent not in {"codex", "claude-code", "chatgpt"}:
        return {"schema_version": "1.0.0", "agent": agent, "status": "INVALID", "files": [], "write_performed": False, "authorization_granted": False}
    validation = validate_skills(root)
    if validation["status"] != "VALID":
        return {"schema_version": "1.0.0", "agent": agent, "status": "INVALID", "files": [], "write_performed": False, "authorization_granted": False, "issues": validation["issues"]}
    files_out = _projection_files(root, agent)
    conflicts = any(item["state"] in {"CUSTOM", "CONFLICT", "UNSAFE"} for item in files_out)
    status = "CONFLICT" if conflicts else "PLANNED"
    return {"schema_version": "1.0.0", "agent": agent, "status": status, "files": files_out, "write_performed": False, "authorization_granted": False, "target": ".agents/skills" if agent == "codex" else ".claude/skills" if agent == "claude-code" else None, "limitation": "ChatGPT has no local skill projection in this adapter" if agent == "chatgpt" else None}


def adapter_audit(root: Path, agent: str) -> dict[str, Any]:
    plan = adapter_plan(root, agent)
    if plan.get("status") == "INVALID":
        return {"schema_version": "1.0.0", "status": "INVALID", "agent": agent, "applicability": "UNKNOWN", "files": [], "missing_count": 0, "conflict_count": 0, "issues": plan.get("issues", []), "write_performed": False, "authorization_granted": False}
    if agent == "chatgpt":
        return {"schema_version": "1.0.0", "status": "NOT_APPLICABLE", "agent": agent, "applicability": "NOT_APPLICABLE", "files": [], "missing_count": 0, "conflict_count": 0, "reason": "ChatGPT has no local skill projection surface", "write_performed": False, "authorization_granted": False}
    missing = sum(item["state"] == "MISSING" for item in plan["files"])
    mismatches = sum(item["state"] in {"CUSTOM", "CONFLICT", "UNSAFE"} for item in plan["files"])
    status = "MATCH" if not missing and not mismatches else "NEEDS_REVIEW" if not mismatches else "CONFLICT"
    return {"schema_version": "1.0.0", "status": status, "agent": agent, "applicability": "APPLICABLE", "files": plan["files"], "missing_count": missing, "conflict_count": mismatches, "issues": [], "write_performed": False, "authorization_granted": False}


def _reject_secret_values(value: Any, path: str = "$") -> list[str]:
    issues: list[str] = []
    sensitive_fragments = ("token", "password", "secret", "credential", "api_key", "authorization", "private_key")
    if isinstance(value, dict):
        for key, child in value.items():
            lowered = str(key).casefold().replace("-", "_")
            if any(fragment in lowered for fragment in sensitive_fragments) and child not in (None, ""):
                issues.append(f"credential-like field is not allowed at {path}.{key}")
            issues.extend(_reject_secret_values(child, f"{path}.{key}"))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            issues.extend(_reject_secret_values(child, f"{path}[{index}]"))
    elif isinstance(value, str) and _SECRET_VALUE.search(value):
        issues.append(f"credential-like string is not allowed at {path}")
    return issues


def list_mcp() -> dict[str, Any]:
    registry = _catalog("mcp-registry.v1.json")
    errors = _validate_contract(MCP_SCHEMA, registry)
    if errors or not isinstance(registry, dict):
        return {"status": "INVALID", "default_active": False, "servers": [], "issues": errors, "authorization_granted": False, "execution_authorized": False}
    ids = [server.get("id") for server in registry.get("servers", [])]
    if len(ids) != len(set(ids)):
        errors.append("duplicate MCP server id")
    if registry.get("default_active") is not False:
        errors.append("MCP catalog must remain inactive by default")
    for server in registry.get("servers", []):
        if server.get("cost", "UNKNOWN") == "0" and server.get("status") in {"CANDIDATE", "NEEDS_REVIEW"}:
            errors.append(f"unverified MCP candidate cannot claim zero cost: {server.get('id')}")
    return {"status": "VALID" if not errors else "INVALID", "default_active": False, "servers": registry.get("servers", []), "issues": errors, "authorization_granted": False, "execution_authorized": False}


def evaluate_mcp(request: Any) -> dict[str, Any]:
    errors = _validate_contract("mcp-evaluation.schema.json", request) + _reject_secret_values(request) + [f"non-finite number at {path}" for path in _non_finite_paths(request)]
    if errors:
        return {"schema_version": "1.0.0", "status": "INVALID", "issues": errors, "active": False, "authorization_granted": False, "execution_authorized": False}
    if not request["needs"]:
        return {"schema_version": "1.0.0", "status": "NOT_NEEDED", "project_id": request["project_id"], "candidates": [], "active": False, "authorization_granted": False, "execution_authorized": False}
    catalog_validation = list_mcp()
    if catalog_validation["status"] != "VALID":
        return {"schema_version": "1.0.0", "status": "INVALID", "issues": catalog_validation["issues"], "active": False, "authorization_granted": False, "execution_authorized": False}
    registry = _catalog("mcp-registry.v1.json")
    allowed = set(request.get("server_ids", []))
    if allowed - {server["id"] for server in registry["servers"]}:
        return {"schema_version": "1.0.0", "status": "INVALID", "issues": ["requested MCP server id is not in the canonical catalog"], "active": False, "authorization_granted": False, "execution_authorized": False}
    stop_words = {"the", "and", "for", "with", "from", "that", "this", "into", "when", "need", "use", "using", "external"}
    need_words = {word.casefold() for need in request["needs"] for word in re.findall(r"[a-z0-9]+", need.casefold()) if len(word) > 2 and word.casefold() not in stop_words}
    candidates = []
    for server in registry["servers"]:
        if allowed and server["id"] not in allowed:
            continue
        capability_words = {word.casefold() for value in server["capabilities"] for word in re.findall(r"[a-z0-9]+", value.casefold()) if word.casefold() not in stop_words}
        matched = sorted(need_words & capability_words)
        if matched:
            required = set(request["required_effects"])
            declared = set(server["effects"])
            compatibility = "MATCHES_DECLARED_EFFECTS" if required <= declared else "REQUIRED_EFFECT_NOT_DOCUMENTED"
            candidates.append({"id": server["id"], "status": "NEEDS_REVIEW", "scope_compatibility": compatibility, "matched_capability_terms": matched, "capabilities": server["capabilities"], "requested_effects": sorted(required), "declared_effects": sorted(declared), "additional_declared_effects": sorted(declared - required), "effects": server["effects"], "cost": server["cost"], "permissions": server["permissions"], "alternatives": server["alternatives"], "limitations": server["limitations"]})
    high_impact = bool(request.get("sensitive_activities")) or str(request.get("risk", "")).casefold() in {"high", "critical", "very_high"}
    budget = request.get("budget")
    review_reasons = (["sensitive or high-risk activity requires separate scope review"] if high_impact else [])
    if candidates:
        review_reasons.append("candidate service costs, authentication and account entitlement are UNKNOWN")
    elif request["needs"]:
        review_reasons.append("no catalog candidate matches; assess a local alternative or record the missing candidate")
    status = "NOT_NEEDED" if not request["needs"] else "NEEDS_REVIEW"
    return {"schema_version": "1.0.0", "status": status, "project_id": request["project_id"], "context": {"project_type": request.get("project_type"), "maturity": request.get("maturity"), "risk": request.get("risk"), "sensitive_activities": request.get("sensitive_activities", []), "budget_status": "NOT_PROVIDED" if budget is None else "DECLARED_NOT_AUTHENTICATED"}, "needs": request["needs"], "candidates": candidates, "review_reasons": review_reasons, "active": False, "authorization_granted": False, "execution_authorized": False, "cost": "UNKNOWN unless verified for this project and account"}


def mcp_plan(request: Any) -> dict[str, Any]:
    report = evaluate_mcp(request)
    candidates = report.get("candidates", [])
    compatible = [item for item in candidates if item.get("scope_compatibility") == "MATCHES_DECLARED_EFFECTS"]
    incompatible = [item for item in candidates if item.get("scope_compatibility") == "REQUIRED_EFFECT_NOT_DOCUMENTED"]
    report["candidate_resolution"] = {
        "identified_candidate_ids": [item["id"] for item in candidates],
        "incompatible_candidates": [{"id": item["id"], "reason": "required effects are not documented by this candidate", "scope_compatibility": item["scope_compatibility"]} for item in incompatible],
        "pending_review_candidate_ids": [item["id"] for item in compatible],
        "compatible_proposal_ids": [item["id"] for item in compatible],
    }
    report["configuration"] = {
        "server_ids": [item["id"] for item in compatible],
        "server_scope": [
            {"id": item["id"], "requested_effects": item["requested_effects"], "scope_compatibility": item["scope_compatibility"], "permissions": item["permissions"], "additional_declared_effects": item["additional_declared_effects"], "additional_effects_review": "REQUIRED" if item["additional_declared_effects"] else "NOT_REQUIRED", "cost": item["cost"]}
            for item in compatible
        ],
        "active": False,
        "credentials": "No values supplied; symbolic references only if separately needed",
        "write_performed": False,
        "authorization_granted": False,
        "execution_authorized": False,
    }
    report["write_performed"] = False
    return report
