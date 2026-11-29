"""Deterministic local planning and explicit safe materialization of projects."""

from __future__ import annotations

from datetime import datetime, timezone
import copy
import hashlib
import html
import importlib.resources
import json
import math
import os
import platform
from pathlib import Path, PurePosixPath, PureWindowsPath
import re
import shutil
import stat
import subprocess
from sysconfig import get_path
import tempfile
import tomllib
from typing import Any
from urllib.parse import parse_qsl, urlsplit

from specforge import __version__
from specforge.approvals import validate_approval
from specforge.bootstrap_catalogs import load_bootstrap_catalogs, validate_bootstrap_catalogs
from specforge.contracts import packaged_schema, read_json, validate
from specforge.context.audit import audit_context, restore_context
from specforge.context.common import ContextError, canonical_json, safe_repo_path, sha256_bytes, utc_now
from specforge.context.handoff import create_handoff
from specforge.context.store import ContextStore, prepare_checkpoint
from specforge.discovery import analyze_discovery
from specforge.git.inspector import GitInspectionError, GitInspector
from specforge.manifest import validate_manifest
from specforge.readiness import evaluate_readiness
from specforge.interop import mcp_plan, validate_skills


MAX_FILES = 2000
MAX_FILE_BYTES = 2 * 1024 * 1024
MAX_TOTAL_BYTES = 32 * 1024 * 1024
_SKIP_COMPONENTS = {".git", "node_modules", "vendor", "dist", "build", "coverage", ".venv", "venv", "__pycache__", ".next"}
_SKIP_PATHS = {".github/workflows", ".agents", ".claude", ".codex"}
_UPSTREAM_POLICY_FILES = {"agents.md", "claude.md", "gemini.md", "copilot-instructions.md", ".cursorrules"}
_SECRET_PATH = re.compile(r"(^|/)(\.env(?:\..*)?|[^/]*\.(?:pem|key|p12|pfx)|id_rsa|id_ed25519|credentials(?:\.json)?|secrets?\.json)$", re.I)
_EXAMPLE_ENV_NAMES = {".env.example", ".env.sample", ".env.template"}
_SENSITIVE_ENV_NAME = re.compile(r"(?i)(?:secret|token|password|passwd|credential|private.?key|database.?url|direct.?url|api.?key|stripe.*secret|cron.?secret)")
_CREDENTIAL_NAME = re.compile(r"(?i)\b(password|passwd|secret|token|api[_-]?key|client[_-]?secret|credential)\b")
_PRIVATE_KEY_CONTENT = re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----", re.I)
_KNOWN_TOKEN_CONTENT = re.compile(
    r"(?:\bAKIA[0-9A-Z]{16}\b|\bgithub_pat_[A-Za-z0-9_]{20,}\b|\bgh[pousr]_[A-Za-z0-9]{20,}\b|"
    r"\bsk_live_[A-Za-z0-9]{12,}\b|\brk_live_[A-Za-z0-9]{12,}\b|\bwhsec_[A-Za-z0-9]{12,}\b|"
    r"\bsk-proj-[A-Za-z0-9_-]{20,}\b|\bsk-[A-Za-z0-9_-]{32,}\b|\bgsk_[A-Za-z0-9_-]{20,}\b|"
    r"\bhf_[A-Za-z0-9]{20,}\b|\bglpat-[A-Za-z0-9_-]{20,}\b|\bnpm_[A-Za-z0-9]{20,}\b|"
    r"\bxox[baprs]-[A-Za-z0-9-]{12,}\b|\bAIza[0-9A-Za-z_-]{30,}\b|"
    r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b)", re.I
)
_ENV_ASSIGNMENT = re.compile(r"(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*?)\s*")
_ENV_REFERENCE = re.compile(r"(?:\$\{[A-Za-z_][A-Za-z0-9_]*\}|\$[A-Za-z_][A-Za-z0-9_]*)")
_PLACEHOLDER_VALUE = re.compile(r"(?i)^(?:your[-_](?:secret[-_]key|api[-_]?key|password|token|credential)|change[-_]?me|replace[-_]?me|placeholder|<(?:your[-_](?:secret[-_]key|api[-_]?key|password|token|credential)|change[-_]?me|replace[-_]?me|placeholder)>|\*{3,})$")
_CODE_SUFFIXES = {".bash", ".c", ".cc", ".cpp", ".cs", ".envrc", ".go", ".java", ".js", ".json", ".jsx", ".mjs", ".php", ".py", ".rb", ".rs", ".sh", ".sql", ".toml", ".ts", ".tsx", ".yaml", ".yml"}
_TEST_PATH_COMPONENTS = {"test", "tests", "e2e", "__tests__", "spec", "specs", "unit", "integration"}
_TEST_FILE_SUFFIX = re.compile(r"(?i)\.(?:test|spec)\.(?:[cm]?[jt]sx?|py|json)$")
_SOURCE_ASSIGNMENT_PREFIX = re.compile(r"(?i)\b([A-Za-z_$][A-Za-z0-9_$]*)[\"']?\s*(?:\?\s*)?(?:=|:)")
_SOURCE_SENSITIVE_WORDS = {"password", "passwd", "secret", "token", "credential"}
_SOURCE_SCHEMA_RHS = re.compile(
    r"(?i)^(?:string|number|boolean|date|timestamp|buffer|(?:string|number|boolean|timestamp)\s*(?:\|\s*(?:null|undefined)\s*)?|"
    r"(?:text|timestamp)\(\s*['\"][A-Za-z0-9_ -]+['\"]\s*\)(?:\.\s*(?:notNull|unique|primaryKey)\(\))*|"
    r"(?:varchar|char)\(\s*['\"][A-Za-z0-9_ -]+['\"](?:\s*,\s*\{[^{}]*\})?\s*\)"
    r"(?:\.\s*(?:notNull|unique|primaryKey)\(\))?|"
    r"z\.string\(\)(?:\.\s*(?:min|max|email|optional|nullable)\([^()]*\))*|"
    r"string\s*\(\s*\))$"
)
_SOURCE_ENV_ACCESSOR = re.compile(
    r"(?i)^(?:process(?:\?\.)?\.env(?:\.[A-Za-z_$][A-Za-z0-9_$]*|\[['\"][A-Za-z_][A-Za-z0-9_]*['\"]\])|"
    r"import\.meta\.env\.[A-Za-z_$][A-Za-z0-9_$]*|"
    r"Deno\.env\.get\(\s*['\"][A-Za-z_][A-Za-z0-9_]*['\"]\s*\)|"
    r"(?:env|getEnv)\(\s*['\"][A-Za-z_][A-Za-z0-9_]*['\"]\s*\))$"
)
_SOURCE_INPUT_ACCESSOR = re.compile(
    r"(?i)^(?:(?:request|req)\.(?:body|headers|query)\.[A-Za-z_$][A-Za-z0-9_$]*|"
    r"(?:input|body|formData|params)\.[A-Za-z_$][A-Za-z0-9_$]*|"
    r"(?:request|formData)\.get\(\s*['\"][A-Za-z_$][A-Za-z0-9_$-]*['\"]\s*\))$"
)
_SOURCE_STRING_LITERAL = re.compile(r"(?:'([^'\\\n]*)'|\"([^\"\\\n]*)\"|`([^`\n]*)`)")
_SOURCE_DIRECT_STRING = re.compile(r"^(?:'([^'\\\n]*)'|\"([^\"\\\n]*)\"|`([^`\n]*)`)$")


def _source_identifier_words(identifier: str) -> list[str]:
    separated = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", identifier)
    return [part.casefold() for part in re.split(r"[^A-Za-z0-9]+", separated) if part]


def _source_sensitive_identifier(identifier: str) -> bool:
    words = _source_identifier_words(identifier)
    return bool(_SOURCE_SENSITIVE_WORDS.intersection(words)) or any(
        pair in {("api", "key"), ("client", "secret"), ("private", "key"), ("database", "url"), ("direct", "url")}
        for pair in zip(words, words[1:])
    )


def _source_has_sensitive_identifier(text: str) -> bool:
    identifiers = re.findall(r"[A-Za-z_$][A-Za-z0-9_$]*", text)
    return any(_source_sensitive_identifier(identifier) for identifier in identifiers)


def _source_env_reference_chain(expression: str) -> bool:
    parts = re.split(r"\s*(?:\?\?|\|\|)\s*", expression)
    return 2 <= len(parts) <= 3 and all(_SOURCE_ENV_ACCESSOR.fullmatch(part) for part in parts)


def _resource(path: str) -> bytes:
    try:
        return importlib.resources.files("specforge").joinpath(*path.split("/")).read_bytes()
    except OSError as exc:
        raise ContextError(f"required packaged resource is missing: {path}") from exc


def _json_resource(path: str) -> Any:
    try:
        return json.loads(_resource(path).decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ContextError(f"required packaged JSON resource is invalid: {path}") from exc


def _digest(value: Any) -> str:
    return sha256_bytes(canonical_json(value))


def _slug(value: str) -> str:
    normalized = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", normalized):
        raise ContextError("project identity must normalize to a non-empty lowercase slug")
    return normalized[:63].rstrip("-")


def _secure_absolute_directory(raw: str, *, allow_missing: bool) -> Path:
    path = Path(raw)
    if not path.is_absolute() or ".." in path.parts or "\x00" in raw:
        raise ContextError("destination/source must be an absolute path without traversal")
    anchor = Path(path.anchor)
    current = anchor
    parts = path.parts[1:]
    for index, part in enumerate(parts):
        current = current / part
        try:
            info = current.lstat()
        except FileNotFoundError:
            if not allow_missing or not current.parent.is_dir():
                raise ContextError("destination parent is missing")
            continue
        if stat.S_ISLNK(info.st_mode) or getattr(current, "is_junction", lambda: False)():
            raise ContextError("symlink/junction component in destination or source is rejected")
        if index < len(parts) - 1 and not stat.S_ISDIR(info.st_mode):
            raise ContextError("destination ancestor is not a directory")
        if index == len(parts) - 1 and not stat.S_ISDIR(info.st_mode) and not allow_missing:
            raise ContextError("source root must be a directory")
    return path


def _bootstrap_code_digest() -> str:
    """Bind plans to the canonical code that enforces their input and safety rules."""
    package_root = Path(__file__).resolve().parent
    relevant = (
        "bootstrap.py", "bootstrap_catalogs.py", "approvals.py", "advisors.py",
        "contracts.py", "discovery.py", "interop.py", "manifest.py", "readiness.py",
        "references.py", "context/audit.py", "context/common.py", "context/handoff.py",
        "context/store.py", "git/inspector.py",
    )
    inventory: list[dict[str, str]] = []
    for relative in relevant:
        source = package_root / relative
        try:
            raw = source.read_bytes()
        except OSError as exc:
            raise ContextError(f"required Bootstrap policy source is unavailable: {relative}") from exc
        inventory.append({"path": relative, "sha256": sha256_bytes(raw)})
    return _digest(inventory)


def _bootstrap_contract_digest() -> str:
    """Bind plans to schemas used by composition, readiness, approvals and resources."""
    names = (
        "bootstrap-profile.schema.json", "bootstrap-plan.schema.json", "readiness-profile.schema.json",
        "discovery-brief.schema.json", "approval-evidence.schema.json",
        "skill-registry.schema.json", "mcp-registry.schema.json", "mcp-evaluation.schema.json", "starter-registry.schema.json",
        "uiux-registry.schema.json", "feature-registry.schema.json", "generation-profile.schema.json",
        "generation-profile-registry.schema.json", "specforge-lock.schema.json",
    )
    schemas = {name: packaged_schema(name) for name in names}
    source_root = Path(__file__).resolve().parents[2]
    source_manifest_schema = source_root / "schemas/project-manifest.schema.json"
    installed_manifest_schema = Path(get_path("data")) / "share/specforge/schemas/project-manifest.schema.json"
    manifest_path = source_manifest_schema if source_manifest_schema.is_file() else installed_manifest_schema
    schemas["project-manifest.schema.json"] = read_json(manifest_path)
    return _digest(schemas)


def _destination_snapshot(destination: Path) -> tuple[dict[str, Any], dict[str, bytes]]:
    if not destination.exists():
        return {"state": "absent", "sha256": _digest({"path": str(destination), "state": "absent"}), "file_count": 0}, {}
    if destination.is_symlink() or getattr(destination, "is_junction", lambda: False)() or not destination.is_dir():
        raise ContextError("destination exists but is not a safe directory")
    records: list[dict[str, Any]] = []
    files: dict[str, bytes] = {}
    total = 0
    for current, dirs, names in os.walk(destination, followlinks=False):
        base = Path(current)
        dirs[:] = sorted(dirs)
        for name in list(dirs):
            target = base / name
            if target.is_symlink() or getattr(target, "is_junction", lambda: False)():
                raise ContextError("destination contains a symlink or junction")
        relative_dir = base.relative_to(destination).as_posix()
        kept: list[str] = []
        for name in dirs:
            if name in _SKIP_COMPONENTS:
                continue
            kept.append(name)
        dirs[:] = kept
        for name in sorted(names):
            target = base / name
            relative = target.relative_to(destination).as_posix()
            info = target.lstat()
            if stat.S_ISLNK(info.st_mode) or not stat.S_ISREG(info.st_mode):
                raise ContextError("destination contains a symlink or unsupported filesystem entry")
            if any(part in _SKIP_COMPONENTS for part in PurePosixPath(relative).parts):
                continue
            if info.st_size > MAX_FILE_BYTES:
                raise ContextError("destination file exceeds the bounded inventory size")
            data = target.read_bytes()
            total += len(data)
            if len(files) >= MAX_FILES or total > MAX_TOTAL_BYTES:
                raise ContextError("destination inventory exceeds configured limits")
            files[relative] = data
            records.append({"path": relative, "size": len(data), "sha256": sha256_bytes(data)})
    return {"state": "present", "sha256": _digest(records), "file_count": len(records)}, files


def _template_values(profile: dict[str, Any]) -> dict[str, str]:
    project = profile["discovery"]["project"]
    package = _slug(project["id"]).replace("-", "_")
    return {
        "{{project.name}}": html.escape(project["name"]),
        "{{project.name_ts}}": json.dumps(project["name"], ensure_ascii=False),
        "{{project.objective}}": html.escape(project["objective"]),
        "{{project.id}}": _slug(project["id"]),
        "{{project.slug}}": _slug(project["id"]),
        "{{project.package}}": package,
        "SPEC_PROJECT_PACKAGE": package,
    }


def _render(data: bytes, profile: dict[str, Any]) -> bytes:
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ContextError("owned templates must be valid UTF-8") from exc
    for key, value in _template_values(profile).items():
        text = text.replace(key, value)
    if "{{project." in text:
        raise ContextError("template contains an unresolved project placeholder")
    return text.encode("utf-8")


def _manifest(profile: dict[str, Any], source_commit: str, skills: list[dict[str, Any]]) -> dict[str, Any]:
    if isinstance(profile.get("manifest"), dict):
        return profile["manifest"]
    project = profile["discovery"]["project"]
    generation_id = profile["generation_profile_id"]
    generation = {item["profile_id"]: item for item in _json_resource("catalogs/generation-profiles.v1.json")["profiles"]}[generation_id]
    stack_selection = profile["selections"]["stack"]
    starter_selection = profile["selections"]["starter"]
    deployment_selection = profile["selections"]["deployment"]
    starter_id = starter_selection.get("candidate_id") or "build-own"
    agents = profile["agents"]
    provider = agents[0] if agents else "manual"
    skill_records = []
    for item in skills:
        skill_records.append({
            "id": item["id"],
            "source": f"urn:specforge:project-skill:{item['id']}",
            "version": item["version"],
            "license": "project-scope copy authorized for this initialization; no public license is implied",
            "commit": source_commit,
            "agent_compatibility": [*agents],
            "approval": "candidate",
            "dependencies": list(item.get("dependencies", [])),
        })
    return {
        "schema_version": "1.0.0",
        "specforge": {"version": __version__, "source_commit": source_commit},
        "project": {
            "id": _slug(project["id"]), "name": project["name"], "slug": _slug(project["id"]),
            "type": project["type"], "maturity": project["maturity"], "objective": project["objective"],
            "state": "discovering", "risk_classification": project["risk_classification"], "visibility": project["visibility"],
        },
        "stack": {"status": "approved" if stack_selection.get("state") == "approved" else "proposed", "language": generation["stack"]["language"], "framework": generation["stack"]["framework"] or "standard-library"},
        "deployment": {"status": "undecided"} if deployment_selection.get("state") in {"undecided", "not_applicable", "deferred"} else {"status": "proposed", "target": "other"},
        "starter": {"status": "candidate", "id": starter_id},
        "agents": {
            "implementer": {"role": "implementer", "provider": provider},
            "architect": {"role": "architect", "provider": "unassigned"},
            "reviewer": {"role": "reviewer", "provider": "unassigned"},
        },
        "budgets": {"cicd": {"additional_monthly_usd": 0}, "ai": {"additional_monthly_usd": 0}},
        "context": {"source": "git", "remote_optional": True},
        "skills": skill_records,
        "mcp": [],
        "readiness_profile": "bootstrap-discovery-v1",
        "documentation": {
            "product": "docs/product/vision.md", "architecture": "docs/architecture/overview.md",
            "acceptance": "docs/specifications/acceptance.md", "operations": "docs/operations/checkpoint.md",
        },
    }


def _resolve_project_manifest(
    profile: dict[str, Any], destination: Path, canonical_schema: dict[str, Any]
) -> tuple[dict[str, Any], list[str]]:
    """Use a validated existing manifest as input without replacing its bytes."""
    resolved = copy.deepcopy(profile)
    errors: list[str] = []
    supplied = resolved.get("manifest")
    if supplied is not None and not isinstance(supplied, dict):
        return resolved, ["supplied Project Manifest must be an object"]
    existing_manifest_path = destination / ".specforge/manifest.json"
    if resolved.get("existing_project"):
        if not destination.is_dir():
            return resolved, ["declared existing project destination does not exist"]
        try:
            info = existing_manifest_path.lstat()
        except FileNotFoundError:
            info = None
        except OSError:
            return resolved, ["existing Project Manifest could not be inspected safely"]
        if info is not None:
            if stat.S_ISLNK(info.st_mode) or not stat.S_ISREG(info.st_mode):
                return resolved, ["existing Project Manifest must be a regular non-symlink file"]
            try:
                raw = existing_manifest_path.read_bytes()
                observed = json.loads(raw.decode("utf-8"))
            except (OSError, UnicodeDecodeError, json.JSONDecodeError):
                return resolved, ["existing Project Manifest is not readable valid JSON"]
            if supplied is not None and supplied != observed:
                return resolved, ["profile Project Manifest differs from the canonical destination manifest"]
            validation = validate_manifest(destination, observed)
            if validation.get("status") != "VALID":
                return resolved, ["existing destination Project Manifest failed canonical semantic validation", *validation.get("errors", []), *validation.get("semantic_errors", [])]
            supplied = observed
            resolved["_existing_manifest_bytes"] = raw
            resolved["_preserve_existing_manifest"] = True
    if supplied is not None:
        structural = validate(canonical_schema, supplied)
        if structural:
            return resolved, ["supplied Project Manifest does not satisfy the canonical schema", *structural]
        project = supplied.get("project", {})
        discovery = resolved["discovery"]["project"]
        for field in ("id", "slug", "type", "maturity", "risk_classification", "visibility", "objective"):
            expected = discovery.get("id") if field == "slug" else discovery.get(field)
            observed = project.get(field)
            if expected is not None and observed != expected:
                errors.append(f"Project Manifest {field} differs from Discovery")
        if errors:
            return resolved, errors
        resolved["manifest"] = supplied
    elif resolved.get("existing_project") and not destination.exists():
        return resolved, ["existing project destination does not exist"]
    return resolved, errors


def _default_readiness_profile(discovery: dict[str, Any]) -> dict[str, Any]:
    project = discovery["project"]
    return {
        "schema_version": "1.0.0", "profile_id": "bootstrap-discovery-v1",
        "project_type": project["type"], "maturity": project["maturity"], "risk_classification": project["risk_classification"],
        "activity": "discovery", "minimum_python": "3.12",
        "required_discovery_fields": ["project.id", "project.name", "project.objective", "project.problem", "project.type", "project.maturity", "project.risk_classification", "project.visibility", "requirements.functional", "scope.mvp", "scope.exclusions", "constraints", "success_criteria"],
        "require_stack": False, "require_deployment": False, "require_starter": False, "require_context": False, "require_evidence": False,
    }


def _selected_skills(root: Path, ids: list[str], agents: list[str]) -> tuple[list[dict[str, Any]], list[str]]:
    report = validate_skills(root)
    if report.get("status") not in {"VALID", "READY"}:
        return [], ["canonical Skills Registry is not valid"]
    registry = _json_resource("catalogs/skills-registry.v1.json")
    records = {item["id"]: item for item in registry.get("skills", [])}
    chosen: list[dict[str, Any]] = []
    errors: list[str] = []
    surfaces = {"codex": "codex-cli", "claude-code": "claude-code-project-skills", "chatgpt": "agent-skills-format"}
    closure: list[str] = []
    colors: dict[str, int] = {}

    def visit(identifier: str) -> None:
        record = records.get(identifier)
        if not record:
            errors.append(f"selected skill dependency is not a canonical owned skill: {identifier}")
            return
        color = colors.get(identifier, 0)
        if color == 1:
            errors.append("selected skill dependencies contain a cycle")
            return
        if color == 2:
            return
        colors[identifier] = 1
        for dependency in record.get("dependencies", []):
            visit(dependency)
        colors[identifier] = 2
        closure.append(identifier)

    for identifier in ids:
        visit(identifier)
    if len(ids) != len(set(ids)):
        errors.append("selected skills contain duplicate IDs")
    for identifier in closure:
        record = records.get(identifier)
        if not record:
            errors.append(f"selected skill is not a canonical owned skill: {identifier}")
            continue
        compatibility = set(record.get("compatibility", []))
        for agent in agents:
            surface = surfaces.get(agent)
            if not surface or surface not in compatibility:
                errors.append(f"selected skill {identifier} has no declared compatibility with agent {agent}")
        if record.get("review_status") != "reviewed":
            errors.append(f"selected skill is not reviewed for inclusion: {identifier}")
        try:
            source = safe_repo_path(root, record["path"], must_exist=True)
            data = source.read_bytes()
        except (ContextError, OSError):
            try:
                parts = Path(record["path"]).parts
                data = importlib.resources.files("specforge").joinpath("assets", *parts).read_bytes()
            except (OSError, ValueError):
                errors.append(f"selected skill source is absent or unsafe: {identifier}")
                continue
        if sha256_bytes(data) != record["sha256"]:
            errors.append(f"selected skill source digest differs from canonical registry: {identifier}")
            continue
        chosen.append({**record, "content": data})
    return chosen, list(dict.fromkeys(errors))


def _screen_external_file(path: str, data: bytes) -> list[dict[str, Any]]:
    """Apply bounded, redacted screening rules to one pinned source artifact."""
    digest = sha256_bytes(data)
    findings: list[dict[str, Any]] = []

    path_parts = tuple(part.casefold() for part in PurePosixPath(path).parts)
    test_context = any(part in _TEST_PATH_COMPONENTS for part in path_parts) or bool(_TEST_FILE_SUFFIX.search(path))
    seed_context = "seed" in PurePosixPath(path).name.casefold()

    def add(rule: str, category: str, disposition: str, explanation: str, follow_up: str) -> None:
        findings.append({
            "path": path,
            "file_sha256": digest,
            "rule_id": rule,
            "category": category,
            "disposition": disposition,
            "explanation": explanation,
            "required_follow_up": follow_up,
            "source_context": "test_path" if test_context else "seed_path" if seed_context else "source_path",
        })

    text = data.decode("utf-8", "replace")
    if _PRIVATE_KEY_CONTENT.search(text):
        add("SOURCE-PRIVATE-KEY", "private_key_material", "BLOCKED", "Private key material was detected; content is redacted.", "Remove the key and rotate it at its issuer before using another source revision.")
    if _KNOWN_TOKEN_CONTENT.search(text):
        add("SOURCE-KNOWN-TOKEN", "recognized_access_token", "BLOCKED", "A recognizable credential format was detected; content is redacted.", "Revoke the credential and select a clean immutable source revision.")

    name = PurePosixPath(path).name.casefold()
    if _SECRET_PATH.search(path.casefold()):
        if name not in _EXAMPLE_ENV_NAMES:
            add("SOURCE-SENSITIVE-PATH", "credential_or_environment_file", "BLOCKED", "A credential-bearing or environment file path is not importable.", "Use a source revision without this file; path names do not establish safety.")
        else:
            try:
                env_text = data.decode("utf-8")
            except UnicodeDecodeError:
                env_text = "\x00"
            seen: set[str] = set()
            line_findings: list[tuple[str, str, str, str]] = []
            for line_number, raw_line in enumerate(env_text.splitlines(), 1):
                line = raw_line.strip()
                if not line:
                    continue
                commented = line.startswith("#")
                if commented:
                    line = line[1:].strip()
                    if not _ENV_ASSIGNMENT.fullmatch(line):
                        continue
                match = _ENV_ASSIGNMENT.fullmatch(line)
                if not match:
                    line_findings.append(("environment_example_syntax", "BLOCKED", "Environment example syntax is unsupported; content is redacted.", "Replace executable or unsupported syntax in a new immutable source revision."))
                    continue
                key, raw_value = match.groups()
                folded_key = key.casefold()
                if folded_key in seen:
                    line_findings.append(("environment_example_duplicate_key", "NEEDS_REVIEW", "An environment variable is assigned more than once.", "Resolve duplicate assignments in a new reviewed source revision."))
                    continue
                seen.add(folded_key)
                value = raw_value.strip()
                if value.startswith(("'", '"')):
                    quote = value[0]
                    if len(value) < 2 or value[-1] != quote:
                        line_findings.append(("environment_example_syntax", "BLOCKED", "A quoted environment value is not a single supported literal; content is redacted.", "Replace unsupported syntax in a new immutable source revision."))
                        continue
                    value = value[1:-1]
                if re.search(r"(?:\$\(|`|\||&&|;|\n|\r|\$\{[^}]*[:?+=-])", value):
                    line_findings.append(("environment_example_syntax", "BLOCKED", "Environment example contains unsupported shell-like syntax; content is redacted.", "Remove executable or ambiguous syntax from a new source revision."))
                    continue
                if any(ch in value for ch in "\x00\n\r"):
                    line_findings.append(("environment_example_syntax", "BLOCKED", "Environment example contains an unsupported control character; content is redacted.", "Replace unsupported syntax in a new immutable source revision."))
                    continue
                sensitive = bool(_SENSITIVE_ENV_NAME.search(key))
                safe_value = not value or bool(_PLACEHOLDER_VALUE.fullmatch(value)) or bool(_ENV_REFERENCE.fullmatch(value))
                if sensitive and not safe_value:
                    try:
                        parsed = urlsplit(value)
                    except ValueError:
                        parsed = None
                    if parsed is None:
                        safe_value = False
                    else:
                        host = (parsed.hostname or "").casefold()
                        example_host = host in {"host", "example", "example.com", "example.org", "example.net", "example.invalid"}
                        local_host = host in {"localhost", "127.0.0.1", "::1"}
                        placeholder_auth = (parsed.username or "").casefold() in {"", "user", "username", "placeholder", "${db_user}", "$db_user"} and (parsed.password or "").casefold() in {"", "password", "placeholder", "your_password", "${db_password}", "$db_password"}
                        query_pairs = parse_qsl(parsed.query, keep_blank_values=True)
                        query_safe = all(
                            not _SENSITIVE_ENV_NAME.search(key) or not item or _PLACEHOLDER_VALUE.fullmatch(item) or _ENV_REFERENCE.fullmatch(item)
                            for key, item in query_pairs
                        )
                        database_url = bool(re.search(r"(?i)(database.?url|direct.?url)", key))
                        safe_value = bool(parsed.scheme and database_url and (example_host or local_host) and placeholder_auth and query_safe and not parsed.fragment)
                elif not sensitive and value and not safe_value:
                    try:
                        parsed = urlsplit(value)
                    except ValueError:
                        parsed = None
                    safe_url = bool(parsed and parsed.scheme in {"http", "https"} and parsed.hostname in {"localhost", "127.0.0.1", "::1", "example.com", "example.org", "example.net", "example.invalid"} and not parsed.username and not parsed.password)
                    email_value = value.rsplit("<", 1)[-1][:-1] if "<" in value and value.endswith(">") else value
                    safe_email = bool(re.fullmatch(r"[^\s@<>]+@[^\s@<>]+\.[A-Za-z]{2,}", email_value, re.I))
                    safe_scalar = value.casefold() in {"true", "false", "0", "1", "development", "production", "test"}
                    safe_value = safe_url or safe_email or safe_scalar
                if _KNOWN_TOKEN_CONTENT.search(value):
                    line_findings.append(("environment_example_credential", "BLOCKED", "A recognizable credential format appears in an environment example; content is redacted.", "Revoke the credential and remove it from a new immutable source revision."))
                elif not safe_value:
                    disposition = "NEEDS_REVIEW" if sensitive else "NEEDS_REVIEW"
                    line_findings.append(("environment_example_value", disposition, "An environment example value is ambiguous under the conservative policy; content is redacted.", "Provide exact, project-scoped review for this file digest or choose a clean source revision."))
                elif sensitive:
                    line_findings.append(("environment_example_placeholder", "SAFE_REVIEWED", "Sensitive variable is empty or uses a recognized placeholder/reference.", "Keep it non-operational; never execute or source this file during screening."))
            if not line_findings:
                line_findings.append(("environment_example_policy", "SAFE_REVIEWED", "Environment example contains only supported non-secret settings and placeholders.", "Keep values non-operational and re-screen any changed file digest."))
            for category, disposition, explanation, follow_up in line_findings:
                add("SOURCE-ENV-EXAMPLE", category, disposition, explanation, follow_up)

    suffix = PurePosixPath(path).suffix.casefold()
    if suffix == ".json":
        try:
            json_value = json.loads(text)
        except json.JSONDecodeError:
            if _CREDENTIAL_NAME.search(text):
                add("SOURCE-JSON-SENSITIVE-FIELD", "malformed_sensitive_json", "NEEDS_REVIEW", "Malformed JSON contains a credential-related field name; content is redacted.", "Review the exact file or use a clean immutable source revision.")
        else:
            seed_file = seed_context
            schema_keys = {"type", "format", "title", "description", "minlength", "maxlength", "pattern", "writeonly", "readonly", "required", "nullable"}

            def inspect_json(value: Any, parents: tuple[str, ...] = ()) -> None:
                if isinstance(value, dict):
                    for key, child in value.items():
                        key_text = str(key)
                        if PurePosixPath(path).name.casefold() == "package.json" and parents and parents[-1].casefold() in {"dependencies", "devdependencies", "optionaldependencies", "peerdependencies"}:
                            continue
                        if _SENSITIVE_ENV_NAME.search(key_text):
                            if isinstance(child, str):
                                if _KNOWN_TOKEN_CONTENT.search(child):
                                    pass  # The file-wide token finding above is already redacted and blocking.
                                elif not child or _PLACEHOLDER_VALUE.fullmatch(child) or _ENV_REFERENCE.fullmatch(child):
                                    add("SOURCE-JSON-CREDENTIAL-PLACEHOLDER", "explicit_placeholder", "SAFE_REVIEWED", "Credential-related JSON value is empty or an explicit placeholder/reference; content is redacted.", "Replace placeholders through a project-specific secret mechanism before use.")
                                elif seed_file:
                                    add("SOURCE-JSON-SEED-CREDENTIAL", "default_seed_credential", "BLOCKED", "A seed JSON file contains a literal credential-like value; content is redacted.", "Remove the default credential or use a clean immutable source revision.")
                                elif test_context:
                                    add("SOURCE-JSON-TEST-CREDENTIAL", "test_path_credential_requires_review", "NEEDS_REVIEW", "A credential-like JSON value appears in a test-context path; path context does not establish that it is synthetic or inactive. Content is redacted.", "Review the exact file digest and value provenance; use an explicit recognized placeholder or a clean immutable source revision.")
                                else:
                                    add("SOURCE-JSON-LITERAL-CREDENTIAL", "literal_credential", "BLOCKED", "A credential-related JSON field contains a literal value; content is redacted.", "Remove or rotate the value and use a clean immutable source revision.")
                            elif isinstance(child, dict) and any(str(item).casefold() in {"default", "const"} for item in child):
                                defaults = [item for key, item in child.items() if str(key).casefold() in {"default", "const"}]
                                unsafe_defaults = [item for item in defaults if not (isinstance(item, str) and (not item or _PLACEHOLDER_VALUE.fullmatch(item) or _ENV_REFERENCE.fullmatch(item)))]
                                if unsafe_defaults and seed_file:
                                    add("SOURCE-JSON-SEED-CREDENTIAL", "default_seed_credential", "BLOCKED", "A seed JSON schema contains a literal credential default; content is redacted.", "Remove the default or choose a clean immutable source revision.")
                                elif unsafe_defaults and test_context:
                                    add("SOURCE-JSON-TEST-CREDENTIAL", "test_path_credential_requires_review", "NEEDS_REVIEW", "A credential-like JSON default appears in test context; path context does not establish that it is synthetic or inactive. Content is redacted.", "Review the exact file digest and default provenance.")
                                elif unsafe_defaults:
                                    add("SOURCE-JSON-CREDENTIAL-DEFAULT", "credential_default_value", "BLOCKED", "A credential-related JSON field has a literal default value; content is redacted.", "Remove the default and use a clean immutable source revision.")
                                else:
                                    add("SOURCE-JSON-CREDENTIAL-PLACEHOLDER", "explicit_placeholder", "SAFE_REVIEWED", "Credential-related JSON default is empty or matches a recognized placeholder/reference; content is redacted.", "Keep it non-operational and re-screen changed file digests.")
                            elif isinstance(child, dict) and {"name", "type"} <= {str(item).casefold() for item in child} and {str(item).casefold() for item in child} <= {"name", "type", "notnull", "primarykey", "default", "unique", "autoincrement"} and child.get("default") in (None, ""):
                                add("SOURCE-JSON-CREDENTIAL-DECLARATION", "schema_or_type_declaration", "SAFE_REVIEWED", "Credential-related field is a recognized database schema column without an active default value.", "Review application handling separately; schema structure does not prove secure processing.")
                            elif isinstance(child, dict) and {str(item).casefold() for item in child} <= {"columns", "name", "nullsnotdistinct"} and isinstance(child.get("columns"), list) and isinstance(child.get("name"), str) and child["name"].casefold().endswith(("_unique", "_index", "_idx")):
                                add("SOURCE-JSON-CREDENTIAL-DECLARATION", "schema_constraint_metadata", "SAFE_REVIEWED", "Credential-related identifier appears only in recognized database constraint metadata.", "This bounded classification does not evaluate database access controls.")
                            elif isinstance(child, dict) and "type" in child and set(map(str.casefold, child.keys())) <= schema_keys and not any(item in child for item in ("default", "const", "examples", "enum")):
                                add("SOURCE-JSON-CREDENTIAL-DECLARATION", "schema_or_type_declaration", "SAFE_REVIEWED", "Credential-related JSON field is a type/schema declaration without a default value.", "Review the surrounding implementation before deployment; this declaration does not prove secure handling.")
                            elif isinstance(child, (dict, list)):
                                add("SOURCE-JSON-SENSITIVE-OBJECT", "ambiguous_sensitive_object", "NEEDS_REVIEW", "Credential-related JSON field has a non-literal structure that is not recognized as a schema declaration.", "Review this exact file and revision or choose a clean immutable source revision.")
                            else:
                                add("SOURCE-JSON-SENSITIVE-VALUE", "ambiguous_sensitive_value", "NEEDS_REVIEW", "Credential-related JSON field has a value whose safety is not established; content is redacted.", "Review this exact file and revision or choose a clean immutable source revision.")
                        inspect_json(child, (*parents, key_text))
                elif isinstance(value, list):
                    for child in value:
                        inspect_json(child, parents)

            inspect_json(json_value)
    elif suffix in _CODE_SUFFIXES:
        source_lines = text.splitlines()
        for line_index, raw_line in enumerate(source_lines):
            stripped = raw_line.strip()
            if not stripped:
                continue
            commented = stripped.startswith(("//", "#", "*", "/*", "--"))
            line = stripped.lstrip("/*#- ") if commented else stripped
            general_assignment = re.search(r"\b(?:const|let|var)\s+[A-Za-z_$][A-Za-z0-9_$]*\s*=\s*(.*)$", line)
            if not commented and general_assignment:
                expression = general_assignment.group(1).strip().rstrip(",;")
                if _source_has_sensitive_identifier(expression) and (_SOURCE_ENV_ACCESSOR.fullmatch(expression) or _source_env_reference_chain(expression)):
                    add("SOURCE-CREDENTIAL-REFERENCE", "environment_reference_chain" if "??" in expression or "||" in expression else "credential_access_expression", "SAFE_REVIEWED", "Credential-related value is derived only from exact environment accessors with no literal values.", "Review runtime configuration separately; this classification does not prove authorization behavior.")
                    continue
            if not commented and re.fullmatch(r"\.\.\.\(\s*(?:process(?:\?\.)?\.env\.[A-Za-z_$][A-Za-z0-9_$]*|import\.meta\.env\.[A-Za-z_$][A-Za-z0-9_$]*)\s*&&\s*\{", line):
                add("SOURCE-CREDENTIAL-GUARD", "conditional_environment_presence_guard", "SAFE_REVIEWED", "A conditional spread tests only whether an exact environment reference is present; the expression contains no embedded credential value.", "Review the guarded object separately; this bounded rule does not validate authorization or downstream use.")
                continue
            assignment = next(
                (match for match in _SOURCE_ASSIGNMENT_PREFIX.finditer(line) if _source_sensitive_identifier(match.group(1))),
                None,
            )
            if assignment:
                identifier = assignment.group(1)
                rhs = line[assignment.end():].strip().rstrip(",;")
                if not rhs:
                    continuation: list[str] = []
                    for next_line in source_lines[line_index + 1:line_index + 4]:
                        next_text = next_line.strip()
                        if not next_text or next_text.startswith(("//", "#", "/*", "*")):
                            break
                        if re.match(r"(?i)^(?:const|let|var|export|return|throw|if|else|})\b", next_text):
                            break
                        continuation.append(next_text)
                        if next_text.endswith((";", ",")):
                            break
                    rhs = " ".join(continuation).rstrip(",;")
                category_base = "test_path_credential_requires_review" if test_context else "ambiguous_credential_expression"
                if commented:
                    if rhs or _SOURCE_STRING_LITERAL.search(line):
                        add("SOURCE-COMMENTED-CREDENTIAL", "commented_credential_material", "NEEDS_REVIEW", "A credential-related comment contains a potential value or assignment; comments are not treated as proof of safety. Content is redacted.", "Review the exact file digest and remove or justify credential-like content.")
                    continue
                if not rhs:
                    add("SOURCE-CREDENTIAL-EXPRESSION", category_base, "NEEDS_REVIEW", "A credential-related assignment is incomplete or multiline and cannot be classified by the bounded scanner.", "Review the exact source expression and revision or use a clean source revision.")
                    continue
                if _SOURCE_SCHEMA_RHS.fullmatch(rhs):
                    add("SOURCE-CREDENTIAL-DECLARATION", "schema_or_type_declaration", "SAFE_REVIEWED", "Credential-related field is a recognized declaration without a default value.", "Review surrounding implementation separately; declaration safety does not establish secure handling.")
                    continue
                if _SOURCE_ENV_ACCESSOR.fullmatch(rhs) or _SOURCE_INPUT_ACCESSOR.fullmatch(rhs):
                    add("SOURCE-CREDENTIAL-REFERENCE", "credential_access_expression", "SAFE_REVIEWED", "Credential-related value is an exact recognized environment or input reference with no fallback expression.", "Review runtime configuration and authorization separately.")
                    continue
                empty_fallback = re.fullmatch(r"(.+?)\s*(?:\?\?|\|\|)\s*(['\"])\2", rhs)
                if empty_fallback and _SOURCE_ENV_ACCESSOR.fullmatch(empty_fallback.group(1).strip()):
                    add("SOURCE-CREDENTIAL-REFERENCE", "empty_environment_fallback", "SAFE_REVIEWED", "Credential expression uses a recognized environment reference with only an empty fallback; no credential literal is embedded.", "Verify runtime configuration separately; this pattern does not grant access or prove authentication behavior.")
                    continue
                if _source_env_reference_chain(rhs):
                    add("SOURCE-CREDENTIAL-REFERENCE", "environment_reference_chain", "SAFE_REVIEWED", "Credential expression is a bounded chain of exact environment references without literal values.", "Review runtime configuration separately; this classification does not prove authorization behavior.")
                    continue
                generated_secret_fallback = re.fullmatch(r"(.+?)\s*\|\|\s*crypto\.randomUUID\(\)\s*\+\s*crypto\.randomUUID\(\)", rhs)
                if generated_secret_fallback and _SOURCE_ENV_ACCESSOR.fullmatch(generated_secret_fallback.group(1).strip()):
                    add("SOURCE-CREDENTIAL-REFERENCE", "generated_runtime_secret_fallback", "SAFE_REVIEWED", "Credential expression uses an environment reference with the exact reviewed runtime-random UUID fallback pattern; no static credential is embedded.", "This bounded rule does not assess runtime secret rotation or session behavior.")
                    continue
                if suffix == ".tsx" and line.lstrip().startswith("<") and re.fullmatch(r"</[A-Za-z][A-Za-z0-9-]*>", rhs):
                    add("SOURCE-CREDENTIAL-EXAMPLE", "empty_ui_environment_label", "SAFE_REVIEWED", "Credential-related environment variable is shown as an empty UI label with no value.", "Keep the label non-operational and do not place secret values in UI examples.")
                    continue
                direct = _SOURCE_DIRECT_STRING.fullmatch(rhs)
                if direct and rhs.startswith("`") and "${" in rhs:
                    direct = None
                if direct:
                    value = next((item for item in direct.groups() if item is not None), "")
                    if not value:
                        if test_context:
                            add("SOURCE-TEST-CREDENTIAL", "empty_test_credential", "SAFE_REVIEWED", "Credential-related test value is empty; test path is recorded as context only.", "Keep the value empty and do not infer safety for other test-path literals.")
                        else:
                            add("SOURCE-CREDENTIAL-EMPTY", "empty_credential_assignment", "NEEDS_REVIEW", "Credential-related assignment is empty; runtime behavior remains uncertain.", "Review the exact file digest or remove the empty assignment.")
                    elif _PLACEHOLDER_VALUE.fullmatch(value):
                        add("SOURCE-CREDENTIAL-PLACEHOLDER", "explicit_placeholder", "SAFE_REVIEWED", "Credential-related value matches a narrowly recognized placeholder; content is redacted.", "Replace the placeholder through an authorized secret mechanism before use.")
                    elif seed_context:
                        add("SOURCE-SEED-CREDENTIAL", "default_seed_credential", "BLOCKED", "A seed file assigns a literal credential that could become usable; content is redacted.", "Remove the default credential or select a safely remediated immutable source revision.")
                    elif test_context:
                        add("SOURCE-TEST-CREDENTIAL", "test_path_credential_requires_review", "NEEDS_REVIEW", "A credential-like literal appears in test context; location alone does not prove it is synthetic or inactive. Content is redacted.", "Review this exact file digest and value provenance.")
                    else:
                        add("SOURCE-LITERAL-CREDENTIAL", "literal_credential", "BLOCKED", "A credential-related field is assigned a literal value; content is redacted.", "Remove or rotate the value and use a clean immutable source revision.")
                    continue
                quoted_values = [value for match in _SOURCE_STRING_LITERAL.finditer(rhs) for value in match.groups() if value is not None]
                if quoted_values:
                    if seed_context:
                        disposition, category = "BLOCKED", "default_seed_credential"
                    elif test_context:
                        disposition, category = "NEEDS_REVIEW", "test_path_credential_requires_review"
                    else:
                        disposition, category = "NEEDS_REVIEW", "ambiguous_credential_expression"
                    add("SOURCE-CREDENTIAL-EXPRESSION", category, disposition, "A credential-related expression contains literal text in a fallback, call, conditional, template or composite expression; content is redacted.", "Review or remove the literal using a new immutable source revision; references elsewhere in the expression do not establish safety.")
                    continue
                add("SOURCE-CREDENTIAL-EXPRESSION", category_base, "NEEDS_REVIEW", "A credential-related expression is outside the bounded set of positively recognized safe patterns.", "Review the exact source expression and revision; unsupported syntax is not assumed safe.")
                continue

            if not _source_has_sensitive_identifier(line):
                continue
            if commented:
                if _SOURCE_STRING_LITERAL.search(line):
                    add("SOURCE-COMMENTED-CREDENTIAL", "commented_credential_material", "NEEDS_REVIEW", "A credential-related comment contains potential literal material; comments are not treated as proof of safety. Content is redacted.", "Review the exact file digest and remove or justify credential-like content.")
                continue
            if re.search(r"(?i)Authorization\s*:\s*[\"'`]Bearer\s+\$\{\s*(?:process(?:\?\.)?\.env|import\.meta\.env)\.[A-Za-z_$][A-Za-z0-9_$]*\s*\}[\"'`]", line):
                add("SOURCE-CREDENTIAL-REFERENCE", "credential_access_expression", "SAFE_REVIEWED", "Authorization header contains only a bounded bearer prefix and an exact environment reference; no token literal is present.", "Review token scope and network behavior separately.")
                continue
            # Bounded property/type declarations with no assignment default.
            declaration = re.search(r"(?i)\b(?:password|passwd|secret|token|api[_-]?key|client[_-]?secret|private[_-]?key|credential)\b\s*(?::\s*([^=;,{]+)|\s+(text|varchar|char)\s*\([^)]*\))\s*[,;]?\s*$", line)
            if declaration:
                rhs = (declaration.group(1) or declaration.group(2) or "").strip()
                if rhs and (rhs.casefold() in {"string", "number", "boolean", "date", "buffer", "string | undefined", "string | null"} or re.fullmatch(r"(?:text|varchar|char)\([^)]*\)", rhs, re.I)):
                    add("SOURCE-CREDENTIAL-DECLARATION", "schema_or_type_declaration", "SAFE_REVIEWED", "Credential-related field is a bounded type/schema declaration without a default value.", "Review surrounding implementation separately; this classification is not a security certification.")
                    continue
            if _source_has_sensitive_identifier(line) and (line.endswith(("=", ":", "||", "??", "+", "?")) or line.count("(") > line.count(")")):
                add("SOURCE-CREDENTIAL-EXPRESSION", "ambiguous_credential_expression", "NEEDS_REVIEW", "A credential-related declaration or expression is incomplete or spans unsupported syntax.", "Review the complete exact expression and source revision.")
    return findings


def _screening_review_subject(repository_identity: str, source_revision: str, finding: dict[str, Any], disposition: str) -> dict[str, str]:
    return {
        "repository_identity": _repository_identity_key(repository_identity),
        "source_revision": source_revision,
        "path": finding["path"],
        "file_sha256": finding["file_sha256"],
        "finding_category": finding["category"],
        "reviewed_disposition": disposition,
    }


def _inventory_external_starter(root: Path, source: dict[str, Any], expected_repository_identity: str, *, project_id: str | None = None) -> tuple[list[dict[str, Any]], dict[str, bytes], str, list[str], list[dict[str, Any]]]:
    errors: list[str] = []
    try:
        source_root = _secure_absolute_directory(source["path"], allow_missing=False).resolve(strict=True)
        inspector = GitInspector(source_root)
        snapshot = inspector.inspect()
    except (ContextError, GitInspectionError, OSError) as exc:
        return [], {}, "", [f"external source is not a safe readable Git repository: {exc.__class__.__name__}"], []
    if snapshot.commit != source["expected_commit"]:
        errors.append("external source HEAD differs from the pinned expected commit")
    if _repository_identity_key(snapshot.repository_identity) != _repository_identity_key(expected_repository_identity):
        errors.append("external source origin does not match the canonical Starter Registry identity")
    if snapshot.changes:
        errors.append("external source worktree is not clean")
    env = os.environ.copy()
    env["GIT_OPTIONAL_LOCKS"] = "0"
    env["GIT_TERMINAL_PROMPT"] = "0"
    try:
        result = subprocess.run(["git", "-C", str(source_root), "ls-tree", "-r", "-z", "--full-tree", snapshot.commit], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, check=False, timeout=20, env=env)
    except (OSError, subprocess.TimeoutExpired):
        return [], {}, "", ["could not read the pinned external source tree"], []
    if result.returncode:
        return [], {}, "", ["could not read the pinned external source tree"], []
    files: dict[str, bytes] = {}
    inventory: list[dict[str, Any]] = []
    total = 0
    has_license = False
    security_findings: list[dict[str, Any]] = []
    declared_reviews = source.get("screening_reviews", [])
    if not isinstance(declared_reviews, list):
        declared_reviews = []
    for raw in result.stdout.split(b"\0"):
        if not raw:
            continue
        try:
            meta, raw_path = raw.split(b"\t", 1)
            mode, object_type, _oid = meta.decode("ascii").split(" ", 2)
            path = raw_path.decode("utf-8")
        except (ValueError, UnicodeDecodeError):
            errors.append("external source tree contains an invalid path record")
            continue
        if mode == "120000":
            errors.append(f"external starter symlink is not importable: {path}")
            continue
        if mode not in {"100644", "100755"} or object_type != "blob":
            errors.append(f"external starter contains an unsupported file type: {path}")
            continue
        pure = PurePosixPath(path)
        folded = path.casefold()
        if pure.is_absolute() or any(part in {"", ".", ".."} for part in path.split("/")):
            errors.append("external starter contains an unsafe path")
            continue
        if any(part in _SKIP_COMPONENTS for part in pure.parts) or any(path.startswith(prefix + "/") for prefix in _SKIP_PATHS):
            continue
        if pure.name.casefold() in _UPSTREAM_POLICY_FILES:
            continue
        try:
            data = inspector.read_blob_at_commit(snapshot.commit, path)
        except GitInspectionError:
            errors.append(f"external starter blob could not be read: {path}")
            continue
        if len(data) > MAX_FILE_BYTES:
            errors.append(f"external starter file exceeds the size limit: {path}")
            continue
        total += len(data)
        if len(inventory) >= MAX_FILES or total > MAX_TOTAL_BYTES:
            errors.append("external starter inventory exceeds configured limits")
            break
        digest = sha256_bytes(data)
        inventory.append({"path": path, "size": len(data), "sha256": digest})
        findings = _screen_external_file(path, data)
        for finding in findings:
            finding.update({
                "source_repository": _repository_identity_key(expected_repository_identity),
                "source_revision": snapshot.commit,
                "effective_disposition": finding["disposition"],
                "review_status": "NOT_REQUIRED" if finding["disposition"] == "SAFE_REVIEWED" else "PENDING",
                "review_reference": None,
            })
            if finding["disposition"] == "NEEDS_REVIEW":
                binding = _screening_review_subject(expected_repository_identity, snapshot.commit, finding, "SAFE_REVIEWED")
                binding_digest = _digest(binding)
                finding["review_binding_sha256"] = binding_digest
                for review in declared_reviews:
                    if not isinstance(review, dict) or review.get("path") != finding["path"] or review.get("file_sha256") != finding["file_sha256"] or review.get("finding_category") != finding["category"]:
                        continue
                    if review.get("disposition") != "SAFE_REVIEWED":
                        continue
                    candidate_id = source.get("candidate_id")
                    if not project_id or not candidate_id or not isinstance(review.get("approval_reference"), str):
                        continue
                    approval = validate_approval(
                        root, review["approval_reference"],
                        expected_action="bootstrap.starter.finding.review",
                        project_id=project_id,
                        required_role="product_owner",
                        required_scope=(
                            f"component:{candidate_id}",
                            f"source-revision:{snapshot.commit}",
                            f"finding-path:{finding['path']}",
                            f"finding-category:{finding['category']}",
                            "finding-disposition:SAFE_REVIEWED",
                        ),
                        expected_destination=f"project:{project_id}",
                        expected_subject_digest=binding_digest,
                        as_of=utc_now(),
                    )
                    if approval["status"] == "DECLARATION_VALID":
                        finding["effective_disposition"] = "SAFE_REVIEWED"
                        finding["review_status"] = "DECLARATION_VALID_AUTHENTICITY_UNVERIFIED"
                        finding["review_reference"] = review["approval_reference"]
                        break
            security_findings.append(finding)
            if finding["disposition"] == "BLOCKED":
                errors.append(f"external starter has blocked sensitive material at {path} ({finding['category']}); content redacted")
            elif finding["disposition"] == "NEEDS_REVIEW" and finding["effective_disposition"] != "SAFE_REVIEWED":
                errors.append(f"external starter requires exact scoped review at {path} ({finding['category']})")
        if pure.name.lower() in {"license", "license.md", "license.txt", "copying"}:
            has_license = True
        if all(finding["effective_disposition"] == "SAFE_REVIEWED" for finding in findings):
            files[path] = data
    if not has_license:
        errors.append("pinned external starter has no license/attribution file in its importable inventory")
    inventory.sort(key=lambda item: item["path"])
    digest = _digest(inventory)
    if source.get("inventory_sha256") is not None and digest != source["inventory_sha256"]:
        errors.append("external source inventory digest differs from the declared inventory digest")
    return inventory, files, digest, errors, security_findings


def _repository_identity_key(value: str) -> str:
    """Normalize only transport decoration, not repository ownership."""
    raw = value.strip().lower()
    raw = re.sub(r"^(?:https?|ssh|git)://", "", raw)
    raw = raw.removesuffix(".git").strip("/")
    return raw


def _stack_value_key(value: str) -> str:
    raw = re.sub(r"[^a-z0-9]+", "", value.casefold())
    for family in ("python", "nodejs", "node", "typescript", "javascript", "php", "go", "dotnet"):
        if raw.startswith(family):
            return family
    return raw


def _path_key(path: str) -> str:
    if not isinstance(path, str) or not path or "\\" in path or "\x00" in path:
        raise ContextError("file inventory path must be a non-empty POSIX relative path")
    pure = PurePosixPath(path)
    windows = PureWindowsPath(path)
    if pure.is_absolute() or windows.is_absolute() or windows.drive or any(part in {"", ".", ".."} for part in path.split("/")):
        raise ContextError("absolute paths, dot segments and traversal are rejected")
    reserved = re.compile(r"^(?:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\..*)?$", re.IGNORECASE)
    for part in pure.parts:
        if part.endswith((".", " ")) or any(character in part for character in '<>:"|?*') or reserved.fullmatch(part):
            raise ContextError("path contains a platform-reserved or non-portable filename")
    if any(part.casefold() == ".git" for part in pure.parts):
        raise ContextError("project file inventory cannot write Git internals")
    return "/".join(pure.parts)


def _governance_files(profile: dict[str, Any], manifest: dict[str, Any]) -> dict[str, bytes]:
    discovery = profile["discovery"]
    project = discovery["project"]
    acceptance = "# Acceptance criteria\n\n" + "\n".join(f"- [ ] {item}" for item in discovery.get("success_criteria", [])) + "\n"
    brief = canonical_json(discovery)
    manifest_bytes = canonical_json(manifest)
    readiness = _default_readiness_profile(discovery)
    agent_names = ", ".join(profile.get("agents", [])) or "none selected"
    skill_names = ", ".join(profile.get("selected_skills", [])) or "none selected"
    standard_ignore = b".venv/\n__pycache__/\nnode_modules/\ndist/\nbuild/\n.env\n.env.*\n!.env.example\n.DS_Store\n"
    return {
        ".specforge/manifest.json": manifest_bytes,
        ".specforge/policies/readiness-profile.json": canonical_json(readiness),
        ".specforge/policies/README.md": b"# Project policies\n\nThis directory contains project-scoped declarative policies. The generated profile is a starting input, not readiness or permission.\n",
        ".specforge/records/README.md": b"# Project records\n\nRequirements, specifications, tasks, evidence and reviews belong to this project's independent record set. None are inferred from the SpecForge master repository.\n",
        "context/protocols/continuity.md": _resource("policies/continuity.md"),
        "context/protocols/handoff.md": _resource("policies/handoff.md"),
        "docs/product/vision.md": f"# Product objective\n\n{project['objective']}\n\nProject: `{project['id']}` ({project['name']}). This is project input, not approval or readiness.\n".encode(),
        "docs/architecture/overview.md": (f"# Initial architecture\n\nThe supplied project profile selects `{profile['generation_profile_id']}`. Review `.specforge/manifest.json` and record project-specific decisions before implementation. No external service or dependency has been installed.\n").encode(),
        "docs/architecture/project-manifest.md": b"# Project Manifest\n\n`.specforge/manifest.json` is the canonical declarative project manifest. This document describes the file's role; it does not approve any proposed selection or grant permission.\n",
        "docs/architecture/module-contracts.md": b"# Project module contracts\n\nThis is an independent project's contract set. Define modules and acceptance relationships from its own requirements; SpecForge does not copy its historical architecture.\n",
        "docs/architecture/state-and-permissions.md": b"# Project state and permissions\n\nDeclared roles and approvals are records, not authentication or effective host permissions. External and destructive operations remain separately authorized.\n",
        "docs/architecture/agent-adapters-and-skills.md": f"# Project agent adapters and skills\n\nSelected agent profiles: {agent_names}. Selected owned skills: {skill_names}. Project skill source is `.specforge/skills/`; native projections, when selected, are copies. Skills and profiles are instructions, not credentials, approvals or effective permissions. Review each operation against this project's scope and host controls.\n".encode(),
        "docs/architecture/bootstrap-engine.md": b"# Bootstrap record\n\nThis independent project was initialized from a reviewed local Bootstrap Plan. Its manifest and lockfile record selected sources and generated-file ownership. SpecForge's master repository, remote, history and approvals are not dependencies of this project.\n",
        "docs/specifications/discovery.json": brief,
        "docs/specifications/acceptance.md": acceptance.encode(),
        "docs/specifications/traceability.md": b"# Traceability\n\nEstablish requirement-to-specification-to-acceptance-to-task-to-test-to-evidence-to-review links as records are approved.\n",
        "docs/planning/roadmap.md": b"# Initial roadmap\n\nNo sprint is approved by this scaffold. Define and authorize project milestones separately.\n",
        "docs/quality/validation-strategy.md": b"# Validation strategy\n\nUse project-specific validation proportional to risk. Generated scaffolding is not a security review or production-readiness claim.\n",
        "docs/operations/checkpoint.md": b"# Checkpoint\n\nThis document is generated by the local Context Engine from `.specforge/context/current.json`.\n",
        "docs/operations/context-engine.md": b"# Local Context Engine\n\nUse the installed SpecForge CLI from this project root. Read operations include `specforge restore --json`, `specforge context-audit --json` and `specforge handoff show <id> --json`. Check `specforge checkpoint --help` before creating a checkpoint. Context artifacts record work; they do not grant permissions. Git remains the source of truth, and remote availability must be verified separately.\n",
        "docs/operations/bootstrap-guide.md": b"# Project initialization guide\n\nThe Bootstrap CLI creates a read-only plan first. Inspect the plan, resolve review items and obtain a separately scoped approval before running `specforge bootstrap apply --input <plan.json> --approval <project-relative-evidence.json> --json`. Planning does not write to the destination, and approval declarations do not authenticate identity or platform permissions.\n",
        "docs/operations/generated-project-guide.md": b"# Generated project guide\n\nReview `AGENTS.md`, `.specforge/manifest.json`, `.specforge/lock.json`, project policies and the local Context Engine artifacts before implementation. Generated React files are scaffolding until dependencies are separately resolved and builds or runtime behavior are verified.\n",
        "THIRD_PARTY_NOTICES.md": b"# Third-party notices\n\nNo third-party starter source was imported by this initialization. Reassess this notice if project dependencies or external source files are later approved.\n",
        ".gitignore": standard_ignore,
    }


def _setup_summary(files: dict[str, bytes]) -> dict[str, Any]:
    """Describe declared package setup without resolving or installing anything."""
    manifests: list[str] = []
    dependencies: dict[str, dict[str, str]] = {}
    if "package.json" in files:
        manifests.append("package.json")
        try:
            package = json.loads(files["package.json"].decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ContextError("generated package.json is not valid JSON") from exc
        for group in ("dependencies", "devDependencies", "optionalDependencies"):
            values = package.get(group, {})
            if not isinstance(values, dict) or any(not isinstance(name, str) or not isinstance(version, str) for name, version in values.items()):
                raise ContextError("generated package dependency declarations are malformed")
            for name, version in values.items():
                dependencies[name] = {"declared_range": version, "group": group}
    if "pyproject.toml" in files:
        manifests.append("pyproject.toml")
        try:
            project = tomllib.loads(files["pyproject.toml"].decode("utf-8")).get("project", {})
        except (UnicodeDecodeError, tomllib.TOMLDecodeError) as exc:
            raise ContextError("generated pyproject.toml is not valid TOML") from exc
        declared = project.get("dependencies", [])
        if not isinstance(declared, list) or any(not isinstance(item, str) for item in declared):
            raise ContextError("generated Python dependency declarations are malformed")
        for item in declared:
            dependencies[item] = {"declared_range": item, "group": "runtime"}
    if "requirements.txt" in files:
        manifests.append("requirements.txt")
        for line in files["requirements.txt"].decode("utf-8", "replace").splitlines():
            requirement = line.strip()
            if requirement and not requirement.startswith("#"):
                dependencies[requirement] = {"declared_range": "unparsed", "group": "runtime"}
    values = [{"name": name, **details} for name, details in sorted(dependencies.items())]
    instructions = ["No package manager, dependency resolver, install command or lifecycle script was executed."]
    if values:
        instructions.append("Review the dependency manifests; installation requires separate project-specific authorization.")
    else:
        instructions.append("No runtime dependencies are declared by the owned template; review build tooling separately if packaging is needed.")
    return {
        "dependency_manifests": manifests,
        "runtime_dependencies": values,
        "runtime_dependency_state": "declared_not_installed" if values else "none_declared",
        "installation_performed": False,
        "external_effects": False,
        "instructions": instructions,
    }


def _external_source_review(files: dict[str, bytes]) -> dict[str, Any]:
    """Record manifest and script evidence without exposing or executing commands."""
    manifests: list[dict[str, Any]] = []
    issues: list[str] = []
    for path, data in sorted(files.items()):
        name = PurePosixPath(path).name.casefold()
        if name == "package.json":
            try:
                value = json.loads(data.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                issues.append(f"invalid package manifest: {path}")
                continue
            scripts = value.get("scripts", {})
            if not isinstance(scripts, dict) or any(not isinstance(key, str) or not isinstance(command, str) for key, command in scripts.items()):
                issues.append(f"malformed package scripts: {path}")
                continue
            deps = {}
            for group in ("dependencies", "devDependencies", "optionalDependencies"):
                entries = value.get(group, {})
                if not isinstance(entries, dict) or any(not isinstance(dep, str) or not isinstance(spec, str) for dep, spec in entries.items()):
                    issues.append(f"malformed {group} declaration: {path}")
                    continue
                deps.update(entries)
            manifests.append({
                "path": path, "sha256": sha256_bytes(data), "dependency_names": sorted(deps),
                "script_names": sorted(scripts),
                "lifecycle_script_names": sorted(set(scripts) & {"preinstall", "install", "postinstall", "prepare"}),
                "script_values_exposed": False, "scripts_executed": False,
            })
        elif name in {"pyproject.toml", "requirements.txt", "composer.json", "gemfile", "go.mod"}:
            manifests.append({"path": path, "sha256": sha256_bytes(data), "dependency_names": [], "script_names": [], "lifecycle_script_names": [], "script_values_exposed": False, "scripts_executed": False, "dependency_parse_state": "recorded_not_resolved"})
    return {"status": "INVALID" if issues else "REVIEW_REQUIRED", "manifests": manifests, "issues": issues, "dependencies_installed": False, "scripts_executed": False}


def _generation_files(root: Path, profile: dict[str, Any], catalogs: dict[str, Any], snapshot: Any) -> tuple[dict[str, bytes], dict[str, Any], list[str]]:
    errors: list[str] = []
    gen_profiles = {item["profile_id"]: item for item in catalogs["generation_profiles"]["profiles"]}
    generation = gen_profiles.get(profile["generation_profile_id"])
    if not generation:
        return {}, {}, ["generation profile is not present in the canonical registry"]
    stack_ref = generation["advisor_stack_ref"]
    advisor = next((item for item in catalogs["advisors"]["candidates"] if item["id"] == stack_ref and item["kind"] == "stack"), None)
    if advisor is None:
        errors.append("generation profile is not linked to a canonical Sprint 004 stack candidate")
    project_type = profile["discovery"]["project"]["type"]
    if project_type not in generation["project_types"]:
        errors.append("generation profile is incompatible with the Discovery project type")
    stack_selection = profile["selections"]["stack"]
    if stack_selection.get("state") not in {"selected", "proposed"} or stack_selection.get("candidate_id") != stack_ref:
        errors.append("selected stack must explicitly match the generation profile's canonical advisor reference")
    files: dict[str, bytes] = {}
    template_root = generation["template_root"]
    for item in generation["files"]:
        source = f"{template_root}/{item['source']}"
        destination = _path_key(item["destination"].replace("{{project.slug}}", _slug(profile["discovery"]["project"]["id"])).replace("{{project.package}}", _slug(profile["discovery"]["project"]["id"]).replace("-", "_")))
        try:
            data = _render(_resource(source), profile)
        except ContextError as exc:
            errors.append(str(exc))
            continue
        if destination in files:
            errors.append(f"generation profile contains duplicate destination path: {destination}")
        files[destination] = data

    skills, skill_errors = _selected_skills(root, profile["selected_skills"], profile["agents"])
    errors.extend(skill_errors)
    manifest = _manifest(profile, snapshot.commit, skills)
    manifest_stack = manifest.get("stack", {}) if isinstance(manifest, dict) else {}
    if isinstance(manifest_stack, dict) and manifest_stack.get("status") in {"approved", "proposed"}:
        for key in ("language", "framework"):
            expected = generation["stack"].get(key)
            observed = manifest_stack.get(key)
            if expected and observed and _stack_value_key(expected) != _stack_value_key(observed):
                errors.append(f"canonical Project Manifest {key} conflicts with the selected generation profile")
    template_gitignore = files.get(".gitignore", b"")
    governance = _governance_files(profile, manifest)
    if isinstance(profile.get("_existing_manifest_bytes"), bytes):
        governance[".specforge/manifest.json"] = profile["_existing_manifest_bytes"]
    files.update(governance)
    ignore_lines = list(dict.fromkeys(
        line for blob in (template_gitignore, governance[".gitignore"])
        for line in blob.decode("utf-8").splitlines() if line.strip()
    ))
    files[".gitignore"] = ("\n".join(ignore_lines) + "\n").encode("utf-8")
    for skill in skills:
        canonical_path = _path_key(f".specforge/skills/{skill['id']}/SKILL.md")
        files[canonical_path] = skill["content"]
        if "codex" in profile["agents"]:
            files[_path_key(f".agents/skills/{skill['id']}/SKILL.md")] = skill["content"]
        if "claude-code" in profile["agents"]:
            files[_path_key(f".claude/skills/{skill['id']}/SKILL.md")] = skill["content"]
    if "claude-code" in profile["agents"]:
        files["CLAUDE.md"] = (
            "# Claude Code project instructions\n\n"
            "Read `AGENTS.md` as the shared project entry point, then follow the project-scoped policies in `context/protocols/continuity.md` and `context/protocols/handoff.md`. "
            "Declared roles, checkpoints, handoffs and readiness results do not grant permissions. Review project records and current Git state before work.\n"
        ).encode("utf-8")

    selected_features: list[dict[str, Any]] = []
    provider_by_id = {item["id"]: item for item in catalogs["features"]["providers"]}
    categories_seen: dict[str, str] = {}
    direct: list[str] = []
    for selection in profile["selections"]["features"]:
        state = selection["state"]
        if state in {"DEFERRED", "NOT_APPLICABLE"}:
            continue
        identifier = selection.get("candidate_id")
        category = selection.get("category")
        if state == "BUILD_PLANNED" and identifier is None:
            if category in categories_seen:
                errors.append(f"multiple providers or build-own plans selected for feature category {category}")
            categories_seen[category] = f"build-own:{category}"
            selected_features.append({"id": None, "category": category, "state": state, "status": "build_own_planned", "code_included": False})
            continue
        provider = provider_by_id.get(identifier or "")
        if not provider or category != provider["category"]:
            errors.append(f"feature selection is missing, unknown, or category-inconsistent: {identifier}")
            continue
        previous = categories_seen.get(category)
        if previous and previous != identifier:
            errors.append(f"multiple providers selected for feature category {category}: {previous}, {identifier}")
        categories_seen[category] = identifier
        direct.append(identifier)
        selected_features.append({"id": identifier, "category": category, "state": state, "status": provider["status"], "code_included": False})
        stack_values = {_stack_value_key(generation["stack"].get(key) or "") for key in ("language", "runtime", "framework")}
        compatible = provider.get("compatible_stacks", [])
        if provider.get("status") in {"blocked", "incompatible", "rejected"}:
            errors.append(f"feature provider is explicitly incompatible or blocked: {identifier}")
        elif compatible and not any(_stack_value_key(value) in stack_values for value in compatible):
            errors.append(f"feature provider is incompatible with the generation stack: {identifier}")
        elif not compatible or provider.get("status") != "verified" or provider.get("license_state") != "verified" or provider.get("evidence_state") != "verified" or provider.get("security_state") != "reviewed":
            errors.append(f"feature provider has unknown or insufficient mandatory provenance/compatibility evidence: {identifier}")

    # O(V+E) dependency closure with a color-marked DFS.
    closure: list[str] = []
    colors: dict[str, int] = {}
    def visit(identifier: str) -> None:
        provider = provider_by_id.get(identifier)
        if provider is None:
            errors.append(f"feature dependency is absent from registry: {identifier}")
            return
        color = colors.get(identifier, 0)
        if color == 1:
            errors.append("selected feature dependencies contain a cycle")
            return
        if color == 2:
            return
        colors[identifier] = 1
        for dependency in provider.get("requires", []):
            visit(dependency)
        colors[identifier] = 2
        closure.append(identifier)
    for identifier in direct:
        visit(identifier)
    closure = list(dict.fromkeys(closure))
    closure_categories: dict[str, str] = {}
    stack_values = {_stack_value_key(generation["stack"].get(key) or "") for key in ("language", "runtime", "framework")}
    for identifier in closure:
        provider = provider_by_id[identifier]
        category = provider["category"]
        previous = closure_categories.get(category)
        if previous and previous != identifier:
            errors.append(f"feature dependency closure selects duplicate providers for category {category}: {previous}, {identifier}")
        closure_categories[category] = identifier
        compatible = provider.get("compatible_stacks", [])
        if provider.get("status") in {"blocked", "incompatible", "rejected"}:
            errors.append(f"feature provider or dependency is explicitly incompatible or blocked: {identifier}")
        elif compatible and not any(_stack_value_key(value) in stack_values for value in compatible):
            errors.append(f"feature provider or dependency is incompatible with the generation stack: {identifier}")
        elif not compatible or provider.get("status") != "verified" or provider.get("license_state") != "verified" or provider.get("evidence_state") != "verified" or provider.get("security_state") != "reviewed":
            errors.append(f"feature provider or dependency has unknown or insufficient mandatory provenance/compatibility evidence: {identifier}")
    for index, identifier in enumerate(closure):
        provider = provider_by_id[identifier]
        for other in closure[index + 1:]:
            other_provider = provider_by_id[other]
            if other in provider.get("conflicts", []) or identifier in other_provider.get("conflicts", []):
                errors.append(f"selected feature providers conflict: {identifier}, {other}")
    for identifier in closure:
        if identifier not in direct:
            selected_features.append({"id": identifier, "category": provider_by_id[identifier]["category"], "state": "dependency_required", "status": provider_by_id[identifier]["status"], "code_included": False})

    starter_selection = profile["selections"]["starter"]
    starter_id = starter_selection.get("candidate_id") or ""
    external_source_review: dict[str, Any] = {"status": "NOT_APPLICABLE", "manifests": [], "issues": [], "dependencies_installed": False, "scripts_executed": False}
    starter = next((item for item in catalogs["starters"]["candidates"] if item["id"] == starter_id), None)
    if starter_selection.get("state") not in {"selected", "build_own"}:
        errors.append("starter selection must be explicit; a proposal or undecided value cannot generate files")
    if starter is not None and starter_id not in {"build-own", generation.get("starter_candidate_ref")} and not (generation.get("profile_id") == "external-starter-passthrough" and starter.get("import_strategy") == "local_source_review_required"):
        errors.append("selected starter does not match the canonical generation profile")
    if profile["selections"]["stack"].get("state") == "approved":
        errors.append("a stack approval must be a project-local canonical decision; profile declarations cannot create one")
    if profile["selections"]["starter"].get("state") == "approved":
        errors.append("a starter approval must be a project-local canonical decision; profile declarations cannot create one")
    if starter is None:
        errors.append("starter selection is not present in the canonical Starter Registry")
    elif starter["import_strategy"] == "owned_template":
        for key in ("language", "runtime"):
            expected = generation["stack"].get(key)
            observed = starter["stack"].get(key)
            if expected and observed and _stack_value_key(expected) != _stack_value_key(observed):
                errors.append(f"selected owned starter {key} does not match the generation profile")
    elif starter["import_strategy"] == "local_source_review_required":
        if generation.get("profile_id") != "external-starter-passthrough":
            errors.append("external starter import requires the explicit source-passthrough generation profile")
        for key in ("language", "runtime"):
            expected = generation["stack"].get(key)
            observed = starter["stack"].get(key)
            if expected and observed and _stack_value_key(expected) != _stack_value_key(observed):
                errors.append(f"selected external starter {key} does not match the generation profile")
        if not profile.get("source_starter"):
            errors.append("selected external starter needs a pinned, locally available source and scoped license approval")
        else:
            source = profile["source_starter"]
            if source.get("candidate_id") != starter_id:
                errors.append("external source candidate does not match the selected Starter Registry identity")
            inventory, external_files, inventory_digest, source_errors, security_findings = _inventory_external_starter(
                root, {**source, "candidate_id": starter_id}, starter["source"]["repository_identity"],
                project_id=profile["discovery"]["project"]["id"],
            )
            errors.extend(source_errors)
            license_path = profile["source_starter"]["license_evidence"]
            try:
                license_evidence_path = safe_repo_path(root, license_path, must_exist=True)
                if sha256_bytes(license_evidence_path.read_bytes()) != source["license_evidence_sha256"]:
                    errors.append("external starter license review evidence digest changed")
            except ContextError:
                errors.append("external starter license review evidence is not a resolvable project reference")
            else:
                approval = validate_approval(root, source["approval_reference"], expected_action="bootstrap.starter.import", project_id=profile["discovery"]["project"]["id"], required_role="product_owner", required_scope=(f"component:{starter_id}", "starter:import"), expected_destination=f"project:{profile['discovery']['project']['id']}", expected_subject_digest=inventory_digest, as_of=utc_now())
                if approval["status"] != "DECLARATION_VALID":
                    errors.append("external starter import approval does not validate for this project, revision and inventory")
            external_source_review = _external_source_review(external_files)
            external_source_review["security_findings"] = security_findings
            external_source_review["screening_policy"] = "bounded_redacted_screening_v1"
            external_source_review["status"] = "BLOCKED" if source_errors or external_source_review["issues"] else "REVIEW_REQUIRED"
            external_source_review["issues"] = [*source_errors, *external_source_review["issues"]]
            if not source_errors and not external_source_review["issues"]:
                for path, data in external_files.items():
                    target = _path_key(f".specforge/upstream/{starter_id}/{path}")
                    if target in files:
                        errors.append(f"external starter collides with generated governance path: {target}")
                    files[target] = data
                profile["_source_inventory"] = inventory
                profile["_source_inventory_digest"] = inventory_digest
                profile["_source_starter_commit"] = source["expected_commit"]
                profile["_source_starter_id"] = starter_id
    elif starter["import_strategy"] == "metadata_only":
        errors.append("selected starter is metadata-only and has no supported local import adapter")
    else:
        errors.append("selected starter is not supported for generation")

    # Cataloged external facts remain visible and never become verified by selection.
    ui_selection = profile["selections"]["ui"]
    selected_ui: dict[str, Any] = {"kind": "none", "id": None, "status": "NOT_APPLICABLE"}
    if ui_selection.get("state") not in {"not_applicable", "NOT_APPLICABLE", "deferred", "DEFERRED", "undecided"}:
        ui_id = ui_selection.get("candidate_id")
        design_profile = next((item for item in catalogs["uiux"]["profiles"] if item["id"] == ui_id), None)
        ui_item = next((item for item in catalogs["uiux"]["resources"] if item["id"] == ui_id), None)
        if design_profile:
            if profile["discovery"]["project"]["type"] in {"automation", "cli"}:
                errors.append("a UI design profile is not applicable to a local automation/CLI project")
            selected_ui = {"kind": "design_profile", "id": ui_id, "status": "DECLARATIVE_ONLY"}
            files[".specforge/policies/visual-profile.json"] = canonical_json({"schema_version": "1.0.0", "source_catalog": "uiux-registry.v1.json", "profile": design_profile, "implementation_status": "declarative_only"})
        elif ui_item:
            selected_ui = {"kind": ui_item["kind"], "id": ui_id, "status": ui_item["status"], "license_state": ui_item["license_state"], "evidence_state": ui_item.get("evidence_state", "unknown"), "dependency_installed": False}
            if ui_item.get("status") == "incompatible":
                errors.append(f"selected UI resource is explicitly incompatible: {ui_id}")
            elif ui_item.get("license_state") != "verified" or ui_item.get("status") != "verified" or ui_item.get("evidence_state") != "verified":
                errors.append(f"selected UI resource has unknown or insufficient license/compatibility evidence: {ui_id}")
        else:
            errors.append("selected UI resource or design profile is not present in the canonical UI/UX Registry")

    duplicate_paths = [path for path in files if path.casefold() != path and path.casefold() in {item.casefold() for item in files if item != path}]
    if duplicate_paths:
        errors.append("generated file inventory contains case-insensitive path collisions")
    for path in files:
        try:
            _path_key(path)
        except ContextError as exc:
            errors.append(str(exc))
    upstream_prefix = f".specforge/upstream/{profile.get('_source_starter_id', '')}/" if profile.get("_source_starter_id") else None
    upstream_paths = {path for path in files if upstream_prefix and path.startswith(upstream_prefix)}
    if upstream_paths:
        files["README.md"] = (
            f"# {html.escape(profile['discovery']['project']['name'])}\n\n"
            f"{html.escape(profile['discovery']['project']['objective'])}\n\n"
            f"A pinned upstream source tree is archived under `.specforge/upstream/{profile['_source_starter_id']}/`. "
            "It has not been integrated into the project root, built, executed or dependency-installed. Review the source, licensing and notices before use.\n"
        ).encode("utf-8")
        files["THIRD_PARTY_NOTICES.md"] = (
            "# Third-party notices\n\n"
            f"A pinned source tree for `{profile['_source_starter_id']}` was copied under `.specforge/upstream/{profile['_source_starter_id']}/`. "
            f"Source commit: `{profile['_source_starter_commit']}`. The caller supplied license review evidence `{profile['source_starter']['license_evidence']}`; "
            f"its recorded digest is `{profile['source_starter']['license_evidence_sha256']}`. This declaration is not an independent legal review. "
            "Upstream agent instructions and CI workflows were excluded from the import. No imported scripts were executed, dependencies installed, or application behavior verified. Reassess notices and redistribution rights before release.\n"
        ).encode("utf-8")
    details = {
        "generation_profile": generation, "manifest": manifest, "skills": skills, "features": selected_features,
        "starter": starter, "stack_advisor_candidate": advisor,
        "source_inventory": profile.get("_source_inventory", []),
        "source_inventory_digest": profile.get("_source_inventory_digest"),
        "external_source_review": external_source_review,
        "ui_selection": selected_ui,
        "upstream_paths": upstream_paths,
        "upstream_source_id": f"starter:{profile.get('_source_starter_id')}@{profile.get('_source_starter_commit')}" if upstream_paths else None,
        "upstream_commit": profile.get("_source_starter_commit"),
        "license_evidence": (profile.get("source_starter") or {}).get("license_evidence") if upstream_paths else None,
    }
    return files, details, errors


def create_bootstrap_plan(root: Path, profile: Any, source_profile_path: str) -> dict[str, Any]:
    """Create a deterministic, read-only plan from a canonical profile file."""
    errors = validate(packaged_schema("bootstrap-profile.schema.json"), profile)
    if errors:
        return {"status": "INVALID", "errors": errors, "write_performed": False}
    assert isinstance(profile, dict)
    if profile["evaluated_on"] > utc_now()[:10]:
        return {"status": "INVALID", "errors": ["evaluated_on cannot be in the future"], "write_performed": False}
    project_id = profile.get("discovery", {}).get("project", {}).get("id") if isinstance(profile.get("discovery"), dict) else None
    try:
        if not isinstance(project_id, str) or _slug(project_id) != project_id or len(project_id) < 2 or len(project_id) > 63:
            return {"status": "INVALID", "errors": ["Discovery project.id must already be a canonical lowercase slug"], "write_performed": False}
    except ContextError:
        return {"status": "INVALID", "errors": ["Discovery project.id must be a canonical lowercase slug"], "write_performed": False}
    amount = profile["budget"].get("additional_usd")
    if amount is not None and (isinstance(amount, bool) or not isinstance(amount, (int, float)) or not math.isfinite(float(amount)) or amount < 0):
        return {"status": "INVALID", "errors": ["project additional budget must be a finite non-negative number or unknown"], "write_performed": False}
    discovery_budget = profile["discovery"].get("budget", {}).get("additional_usd")
    if amount is not None and discovery_budget is not None and float(amount) != float(discovery_budget):
        return {"status": "INVALID", "errors": ["Bootstrap profile budget conflicts with the Discovery budget"], "write_performed": False}
    catalog_report = validate_bootstrap_catalogs()
    if catalog_report["status"] != "VALID":
        return {"status": "BLOCKED", "errors": ["canonical registries are invalid", *catalog_report["errors"]], "write_performed": False}
    try:
        if Path(source_profile_path).is_absolute():
            source_path = Path(source_profile_path).resolve(strict=True)
            source_path.relative_to(root.resolve(strict=True))
            source_rel = source_path.relative_to(root.resolve(strict=True)).as_posix()
        else:
            source_rel = Path(source_profile_path).as_posix()
        source_path = safe_repo_path(root, source_rel, must_exist=True)
        if read_json(source_path) != profile:
            raise ContextError("profile object differs from the canonical source file")
        destination = _secure_absolute_directory(profile["destination"], allow_missing=True)
        snapshot = GitInspector(root).inspect()
        catalogs, catalog_digests = load_bootstrap_catalogs()
        canonical_manifest_schema = read_json(safe_repo_path(root, "schemas/project-manifest.schema.json", must_exist=True))
        profile_for_files, manifest_errors = _resolve_project_manifest(profile, destination, canonical_manifest_schema)
        if manifest_errors:
            return {"status": "BLOCKED", "errors": manifest_errors, "write_performed": False}
    except (ContextError, GitInspectionError, OSError, ValueError) as exc:
        return {"status": "BLOCKED", "errors": [str(exc)], "write_performed": False}

    discovery_report = analyze_discovery(profile["discovery"])
    if discovery_report["status"] not in {"COMPLETE", "NEEDS_REVIEW"}:
        return {"status": "BLOCKED", "errors": ["Discovery profile does not satisfy completeness validation", *discovery_report.get("missing", []), *discovery_report.get("errors", [])], "write_performed": False}
    readiness_profile = profile.get("readiness_profile") or _default_readiness_profile(profile["discovery"])
    if readiness_profile.get("activity") != "discovery":
        return {"status": "INVALID", "errors": ["pre-generation readiness profile must evaluate discovery only; project initialization authorization is separate"], "write_performed": False}

    manifest = _manifest(profile_for_files, snapshot.commit, [])
    try:
        manifest_errors = validate(canonical_manifest_schema, manifest)
    except (ContextError, OSError) as exc:
        return {"status": "BLOCKED", "errors": [f"canonical Project Manifest schema is unavailable: {exc.__class__.__name__}"], "write_performed": False}
    if manifest_errors:
        return {"status": "INVALID", "errors": ["candidate Manifest failed the canonical schema", *manifest_errors], "write_performed": False}

    files, details, composition_errors = _generation_files(root, profile_for_files, catalogs, snapshot)
    if composition_errors:
        return {"status": "NEEDS_REVIEW" if any("unknown" in item.lower() or "review" in item.lower() or "approval" in item.lower() for item in composition_errors) else "BLOCKED", "errors": composition_errors, "readiness": {"candidate_manifest": "VALID_STRUCTURALLY", "post_generation_g1_g2": "PENDING_POST_GENERATION"}, "write_performed": False}
    manifest = details["manifest"]
    manifest_errors = validate(canonical_manifest_schema, manifest)
    if manifest_errors:
        return {"status": "INVALID", "errors": ["candidate Manifest failed the canonical schema", *manifest_errors], "write_performed": False}
    try:
        setup_summary = _setup_summary(files)
    except ContextError as exc:
        return {"status": "INVALID", "errors": [str(exc)], "write_performed": False}

    # Existing readiness evaluates evidence paths relative to its repo argument.
    # Require every Discovery evidence reference to also be present in the target
    # composition so a coincidentally matching file in SpecForge cannot mask an
    # absent artifact in the project being initialized.
    planned_paths = set(files)
    for decision in profile["discovery"].get("decision_register", []):
        reference = decision.get("evidence_reference")
        if reference:
            try:
                normalized_ref = _path_key(reference)
            except ContextError:
                return {"status": "BLOCKED", "errors": ["Discovery decision evidence contains a non-local or unsafe reference"], "write_performed": False}
            if normalized_ref not in planned_paths:
                return {"status": "BLOCKED", "errors": [f"Discovery evidence is not present in the generated project composition: {normalized_ref}"], "write_performed": False}
    g0 = evaluate_readiness(root, "G0", profile=readiness_profile, discovery=profile["discovery"], as_of=profile["evaluated_on"] + "T23:59:59Z")
    if g0.get("status") != "READY":
        return {"status": "BLOCKED", "errors": ["existing G0 readiness did not pass for the supplied Discovery"], "readiness": {"pre_generation_g0": g0}, "write_performed": False}

    destination_state, existing_files = _destination_snapshot(destination)
    file_operations: list[dict[str, Any]] = []
    conflicts: list[dict[str, Any]] = []
    normalized: dict[str, bytes] = {}
    for raw_path, data in sorted(files.items()):
        path = _path_key(raw_path)
        if path in normalized:
            conflicts.append({"path": path, "reason": "duplicate normalized path"})
            continue
        normalized[path] = data
        ownership = "upstream_derived" if path in details.get("upstream_paths", set()) else "framework_generated"
        source_id = details.get("upstream_source_id") if ownership == "upstream_derived" else "bootstrap:generated"
        if path in existing_files:
            existing_digest = sha256_bytes(existing_files[path])
            operation = "preserve" if existing_files[path] == data else "conflict"
            ownership = "user_owned"
            source_id = "existing-project"
            if operation == "conflict":
                conflicts.append({"path": path, "reason": "existing user-owned file differs from planned bytes"})
            file_operations.append({"path": path, "action": operation, "ownership": ownership, "source_id": source_id, "sha256": sha256_bytes(data), "size": len(data)})
        else:
            file_operations.append({"path": path, "action": "create", "ownership": ownership, "source_id": source_id, "sha256": sha256_bytes(data), "size": len(data)})
    if ".specforge/lock.json" not in normalized:
        lock_action = "conflict" if ".specforge/lock.json" in existing_files else "create"
        if lock_action == "conflict":
            conflicts.append({"path": ".specforge/lock.json", "reason": "existing lockfile is not overwritten"})
        file_operations.append({"path": ".specforge/lock.json", "action": lock_action, "ownership": "framework_generated", "source_id": "bootstrap:lock", "sha256": None, "size": 0})
    dest_digest = destination_state["sha256"]
    profile_digest = sha256_bytes(canonical_json(profile))
    try:
        canonical_manifest_bytes = safe_repo_path(root, "schemas/project-manifest.schema.json", must_exist=True).read_bytes()
        engine_digest = _bootstrap_code_digest()
        contract_digest = _bootstrap_contract_digest()
    except (ContextError, OSError) as exc:
        return {"status": "BLOCKED", "errors": [f"canonical Bootstrap source could not be fingerprinted: {exc.__class__.__name__}"], "write_performed": False}
    source_digests = {
        "profile": profile_digest,
        "discovery": sha256_bytes(canonical_json(profile["discovery"])),
        "manifest_candidate": sha256_bytes(canonical_json(manifest)),
        "bootstrap_engine": engine_digest,
        "canonical_manifest_schema": sha256_bytes(canonical_manifest_bytes),
        "bootstrap_contracts": contract_digest,
        "starter_inventory": details.get("source_inventory_digest"),
    }
    catalog_entries = [{"id": name, "version": catalogs[name].get("schema_version", catalogs[name].get("version", "1.0.0")), "sha256": digest} for name, digest in sorted(catalog_digests.items())]
    budget_amount = profile["budget"].get("additional_usd")
    budget_state = "unknown" if profile["budget"].get("state") == "unknown" or budget_amount is None else "known"
    plan: dict[str, Any] = {
        "schema_version": "1.0.0", "status": "BLOCKED" if conflicts else "PLANNED", "plan_digest": "0" * 64,
        "project": {"id": _slug(profile["discovery"]["project"]["id"]), "type": profile["discovery"]["project"]["type"], "maturity": profile["discovery"]["project"]["maturity"], "risk_classification": profile["discovery"]["project"]["risk_classification"]},
        "evaluated_on": profile["evaluated_on"], "source_profile_path": source_rel,
        "source_context": {"repository_identity": snapshot.repository_identity, "commit": snapshot.commit, "branch": snapshot.branch},
        "source_digests": source_digests, "catalogs": catalog_entries,
        "policy_digest": _digest({"policy": "bootstrap-plan-v1", "code_bundle": engine_digest, "contracts": contract_digest, "file_limits": [MAX_FILES, MAX_FILE_BYTES, MAX_TOTAL_BYTES], "global_additional_budget_usd": 0, "python": list(platform.python_version_tuple()[:2])}),
        "destination": str(destination), "destination_state": {**destination_state, "sha256": dest_digest},
        "readiness": {"pre_generation_g0": g0, "candidate_manifest": "VALID_STRUCTURALLY", "post_generation_g1_g2_context": "PENDING_POST_GENERATION", "global_readiness": "blocked"},
        "compatibility": {"status": "COMPATIBLE_FOR_STRUCTURAL_GENERATION", "generation_profile_id": details["generation_profile"]["profile_id"], "stack_advisor_candidate": details["generation_profile"]["advisor_stack_ref"], "features": details["features"], "external_source_review": details["external_source_review"], "unknown_project_readiness": "not inferred", "score": None},
        "selections": {"stack": profile["selections"]["stack"], "starter": profile["selections"]["starter"], "ui": profile["selections"]["ui"], "features": details["features"], "deployment": profile["selections"]["deployment"], "generation_profile_id": profile["generation_profile_id"], "agents": profile["agents"], "skills": [item["id"] for item in details["skills"]]},
        "mcp_proposals": [{**mcp_plan({"schema_version": "1.0.0", "project_id": _slug(profile["discovery"]["project"]["id"]), "needs": [], "required_effects": []}), "purpose": "no MCP need was selected in this Bootstrap profile"}],
        "file_operations": file_operations, "ownership": {item["path"]: item["ownership"] for item in file_operations}, "conflicts": conflicts,
        "setup": setup_summary,
        "required_approvals": [{"action": "bootstrap.apply", "role": "product_owner", "scope": ["bootstrap:apply"], "project_id": _slug(profile["discovery"]["project"]["id"]), "destination": str(destination), "subject_digest": "plan_digest", "validity": "must be current and revalidated at apply"}],
        "budget": {"project_additional_usd": budget_amount, "state": budget_state, "specforge_additional_usd": 0, "execution_authorized": False},
        "effects": ["LOCAL_WRITE"], "apply_authorized": False, "execution_authorized": False, "write_performed": False,
        "simulation": profile["simulation"], "integrity": {"profile_sha256": profile_digest, "destination_sha256": dest_digest, "catalog_digests": catalog_digests},
    }
    plan["plan_digest"] = _digest({key: value for key, value in plan.items() if key != "plan_digest"})
    schema_errors = validate(packaged_schema("bootstrap-plan.schema.json"), plan)
    if schema_errors:
        return {"status": "INVALID", "errors": schema_errors, "write_performed": False}
    return plan


def validate_bootstrap_plan(root: Path, plan: Any) -> dict[str, Any]:
    errors = validate(packaged_schema("bootstrap-plan.schema.json"), plan)
    if errors:
        return {"status": "INVALID", "errors": errors, "apply_authorized": False}
    expected = _digest({key: value for key, value in plan.items() if key != "plan_digest"})
    if expected != plan["plan_digest"]:
        return {"status": "INVALID", "errors": ["plan digest does not match canonical plan content"], "apply_authorized": False}
    try:
        profile_path = safe_repo_path(root, plan["source_profile_path"], must_exist=True)
        profile = read_json(profile_path)
    except (ContextError, OSError) as exc:
        return {"status": "STALE", "errors": ["canonical profile reference is missing or invalid"], "reason": exc.__class__.__name__, "apply_authorized": False}
    current = create_bootstrap_plan(root, profile, plan["source_profile_path"])
    if current.get("status") not in {"PLANNED", "BLOCKED"} or current.get("plan_digest") != plan["plan_digest"]:
        return {"status": "STALE", "errors": ["source, catalog, policy, destination, readiness or file inventory changed since planning"], "apply_authorized": False, "recomputed_status": current.get("status")}
    return {"status": "VALID", "plan_digest": plan["plan_digest"], "destination": plan["destination"], "apply_authorized": False, "execution_authorized": False, "write_performed": False}


def _write_file_at(root_fd: int, relative: str, data: bytes, created_files: list[str], created_dirs: list[str]) -> None:
    if not hasattr(os, "O_NOFOLLOW") or not hasattr(os, "O_DIRECTORY") or os.open not in getattr(os, "supports_dir_fd", set()):
        raise ContextError("platform does not expose safe directory-relative no-follow writes")
    parts = PurePosixPath(relative).parts
    current_fd = os.dup(root_fd)
    prefix: list[str] = []
    try:
        for part in parts[:-1]:
            prefix.append(part)
            try:
                next_fd = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=current_fd)
            except FileNotFoundError:
                try:
                    os.mkdir(part, mode=0o755, dir_fd=current_fd)
                    created_dirs.append("/".join(prefix))
                except FileExistsError:
                    pass
                next_fd = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=current_fd)
            os.close(current_fd)
            current_fd = next_fd
        fd = os.open(parts[-1], os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o644, dir_fd=current_fd)
        try:
            with os.fdopen(fd, "wb") as handle:
                handle.write(data)
                handle.flush()
                os.fsync(handle.fileno())
        except BaseException:
            try:
                os.unlink(parts[-1], dir_fd=current_fd)
            except OSError:
                pass
            raise
        created_files.append(relative)
    finally:
        os.close(current_fd)


def _remove_created_files(destination: Path, files: list[str], dirs: list[str]) -> bool:
    complete = True
    for relative in reversed(files):
        try:
            target = destination.joinpath(*PurePosixPath(relative).parts)
            if target.is_symlink() or not target.is_file():
                complete = False
                continue
            target.unlink()
        except OSError:
            complete = False
    for relative in sorted(dirs, key=lambda item: item.count("/"), reverse=True):
        try:
            target = destination.joinpath(*PurePosixPath(relative).parts)
            if target.is_symlink() or not target.is_dir():
                complete = False
                continue
            target.rmdir()
        except OSError:
            complete = False
    return complete


def _git_run(root: Path, args: list[str], *, author: dict[str, str] | None = None) -> None:
    command = ["git", "-C", str(root)]
    env = os.environ.copy()
    env.update({"GIT_OPTIONAL_LOCKS": "0", "GIT_TERMINAL_PROMPT": "0", "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull})
    if author:
        env.update({"GIT_AUTHOR_NAME": author["name"], "GIT_AUTHOR_EMAIL": author["email"], "GIT_COMMITTER_NAME": author["name"], "GIT_COMMITTER_EMAIL": author["email"]})
    command.extend(args)
    try:
        result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=20, check=False, env=env)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ContextError(f"local Git operation failed: {exc.__class__.__name__}") from exc
    if result.returncode:
        raise ContextError(f"local Git operation failed: {args[0]}")


def _generated_context(destination: Path, profile: dict[str, Any], created_files: list[str], author: dict[str, str]) -> dict[str, Any]:
    # The caller commits the scaffold exactly once before context persistence.
    # This commit is the checkpoint's context_commit and is intentionally
    # distinct from the later commit that contains the checkpoint itself.
    baseline = GitInspector(destination).inspect()
    if baseline.changes:
        raise ContextError("generated scaffold commit did not leave a clean working tree")
    try:
        generated_manifest = read_json(destination / ".specforge/manifest.json")
        generated_discovery = read_json(destination / "docs/specifications/discovery.json")
    except (ContextError, OSError) as exc:
        raise ContextError("generated project identity or Discovery could not be recovered") from exc
    readiness_profile = _default_readiness_profile(generated_discovery)
    g1 = evaluate_readiness(destination, "G1", profile=readiness_profile, discovery=generated_discovery, manifest=generated_manifest)
    g2 = evaluate_readiness(destination, "G2", profile=readiness_profile, discovery=generated_discovery, manifest=generated_manifest)
    if g1.get("status") != "READY" or g2.get("status") != "READY":
        raise ContextError(f"post-generation readiness did not pass: G1={g1.get('status')}, G2={g2.get('status')}")
    references = [
        {"path": "README.md", "purpose": "project entry point"},
        {"path": ".specforge/manifest.json", "purpose": "canonical project manifest"},
        {"path": ".specforge/lock.json", "purpose": "generation provenance"},
        {"path": "docs/specifications/discovery.json", "purpose": "project Discovery"},
        {"path": "docs/specifications/acceptance.md", "purpose": "initial acceptance criteria"},
        {"path": "context/protocols/continuity.md", "purpose": "CACCP policy"},
    ]
    seed = {
        "session": {"session_id": "bootstrap-initialization", "actor_role": "implementer"},
        "sprint": {"id": "S007", "task_id": "S007-09"},
        "objective": "Persist the generated project's initial independent context.",
        "authorized_scope": ["Record the completed local scaffold generation; this checkpoint grants no permission.", "Read generated project context and review the project scaffold."],
        "decision_refs": [],
        "acceptance_refs": [],
        "references": references,
        "evidence": [{"summary": "Local Bootstrap Plan was explicitly applied; no external code or service was executed.", "kind": "artifact", "result": "passed", "path": ".specforge/lock.json"}],
        "changes": [{"summary": f"Generated {len(created_files)} scaffold files and committed the local baseline.", "path": ".specforge/lock.json"}],
        "blockers": [],
        "pending": [{"summary": "Review project decisions and run its applicable readiness gates.", "owner": "product_owner", "phase": "project initialization"}],
        "constraints": ["No network services or package installation", "No remote or deployment was created"],
        "next_action": "Review the generated manifest, confirm decisions and evaluate project-specific readiness.",
        "non_persisted_information": [],
    }
    checkpoint = prepare_checkpoint(seed, baseline)
    pointer = ContextStore(destination).save_checkpoint(checkpoint)
    handoff_seed = {
        "source_checkpoint": {"checkpoint_id": checkpoint["checkpoint_id"]},
        "expires_at": None,
        "sender": {"role": "implementer", "logical_id": "bootstrap-engine"},
        "recipient": {"role": "implementer", "logical_id": "next-independent-session"},
        "task": "Continue project-specific Discovery and review the generated scaffold.",
        "authorized_scope": ["Read generated project context and review the project scaffold."],
        "completed": ["Created project files, local Git baseline, checkpoint and initial governance records."],
        "pending": ["Review project decisions and evaluate project-specific readiness."],
        "evidence": [{"summary": "Generated project context", "reference": f".specforge/context/checkpoints/{checkpoint['checkpoint_id']}.json"}],
        "blockers": [],
        "constraints": ["No implicit project implementation, network, install, deployment or publish permission."],
        "allowed_operations": [],
        "next_action": "Run restore and inspect the project-specific manifest before any additional work.",
    }
    handoff, handoff_path = create_handoff(handoff_seed, destination)
    context_paths = [
        f".specforge/context/checkpoints/{checkpoint['checkpoint_id']}.json",
        ".specforge/context/current.json",
        ".specforge/context/handoffs/" + handoff["handoff_id"] + ".json", "docs/operations/checkpoint.md",
    ]
    _git_run(destination, ["add", "--", *context_paths], author=author)
    _git_run(destination, ["-c", "core.hooksPath=" + os.devnull, "commit", "-m", "docs: persist initial project context"], author=author)
    restored = restore_context(destination)
    audited = audit_context(destination)
    shown = ContextStore(destination).read_handoff(handoff["handoff_id"])
    final_snapshot = GitInspector(destination).inspect()
    return {
        "checkpoint_id": checkpoint["checkpoint_id"], "checkpoint_sha256": pointer["checkpoint_sha256"],
        "handoff_id": handoff["handoff_id"], "handoff_path": handoff_path,
        "handoff_sha256": sha256_bytes(canonical_json(handoff)), "context_commit": baseline.commit,
        "final_head": final_snapshot.commit, "restore_status": restored.get("status"),
        "audit_status": audited.get("status"), "handoff_status": "VALID" if shown else "BLOCKED",
        "post_generation_readiness": {"G1": g1.get("status"), "G2": g2.get("status")},
        "working_tree": final_snapshot.working_tree, "repository_identity": final_snapshot.repository_identity,
    }


def apply_bootstrap_plan(root: Path, plan: Any, approval_reference: str, *, fault_after: int | None = None) -> dict[str, Any]:
    """Revalidate approvals and all inputs, then create files without clobbering."""
    validation = validate_bootstrap_plan(root, plan)
    if validation.get("status") != "VALID":
        return {"status": validation.get("status", "BLOCKED"), "errors": validation.get("errors", []), "write_performed": False, "apply_authorized": False}
    if plan["status"] != "PLANNED" or plan["conflicts"]:
        return {"status": "BLOCKED", "errors": ["only a conflict-free PLANNED plan can be applied"], "write_performed": False, "apply_authorized": False}
    approval = validate_approval(root, approval_reference, expected_action="bootstrap.apply", project_id=plan["project"]["id"], required_role="product_owner", required_scope=("bootstrap:apply",), expected_destination=plan["destination"], expected_subject_digest=plan["plan_digest"], as_of=utc_now())
    if approval.get("status") != "DECLARATION_VALID":
        return {"status": "BLOCKED", "errors": ["apply approval is absent, expired, revoked, out of scope, or not bound to this exact plan and destination"], "approval": approval, "write_performed": False, "apply_authorized": False, "effective_permission": "not_verified"}
    try:
        profile = read_json(safe_repo_path(root, plan["source_profile_path"], must_exist=True))
        catalogs, _ = load_bootstrap_catalogs()
        snapshot = GitInspector(root).inspect()
        canonical_manifest_schema = read_json(safe_repo_path(root, "schemas/project-manifest.schema.json", must_exist=True))
        profile_for_apply, manifest_errors = _resolve_project_manifest(profile, Path(plan["destination"]), canonical_manifest_schema)
        if manifest_errors:
            raise ContextError("Project Manifest is no longer compatible with this plan")
        files, details, errors = _generation_files(root, profile_for_apply, catalogs, snapshot)
        if errors:
            raise ContextError("planned source composition is no longer valid")
        manifest = details["manifest"]
        files.setdefault(".specforge/lock.json", b"")
        locked_files = [{"path": path, "sha256": sha256_bytes(data), "ownership": "framework_generated"} for path, data in sorted(files.items()) if path != ".specforge/lock.json" and not path.startswith(".specforge/context/") and path != "docs/operations/checkpoint.md"]
        preserved_paths = {item["path"] for item in plan["file_operations"] if item["action"] == "preserve"}
        for item in locked_files:
            if item["path"] in details.get("upstream_paths", set()):
                item["ownership"] = "upstream_derived"
            elif item["path"] in preserved_paths:
                item["ownership"] = "user_owned"
        selected_starter = details.get("starter") or {}
        external_starter = bool(details.get("upstream_paths"))
        selected_components = [{
            "id": selected_starter.get("id", plan["selections"]["starter"].get("candidate_id") or "build-own"),
            "version": selected_starter.get("revision", {}).get("value") if selected_starter.get("revision", {}).get("state") == "verified" else None,
            "revision": details.get("upstream_commit") if external_starter else (selected_starter.get("revision", {}).get("value") if selected_starter.get("revision", {}).get("state") == "verified" else None),
            "license_ref": details.get("license_evidence") if external_starter else None,
            "ownership": "upstream_derived" if external_starter else "framework_generated",
        }]
        lock = {
            "schema_version": "1.0.0", "specforge_version": __version__, "project_id": plan["project"]["id"],
            "template_bundle": {"id": plan["selections"]["generation_profile_id"], "sha256": _digest(locked_files)},
            "bootstrap_plan_sha256": plan["plan_digest"],
            "catalogs": plan["catalogs"],
            "selected_components": selected_components,
            "generated_files": locked_files,
            "package_installation": _setup_summary(files),
            "pending_setup": ["Review proposed stack and project decisions", "Resolve external integrations separately", "Do not install or deploy from this lock"],
            "native_lockfiles_external": True,
        }
        errors = validate(packaged_schema("specforge-lock.schema.json"), lock)
        if errors:
            raise ContextError("generated SpecForge lock failed its canonical schema")
        files[".specforge/lock.json"] = canonical_json(lock)
        # Validate the candidate manifest against SpecForge's single canonical source.
        manifest_schema = read_json(safe_repo_path(root, "schemas/project-manifest.schema.json", must_exist=True))
        if validate(manifest_schema, manifest):
            raise ContextError("generated Project Manifest fails the canonical schema")
        dest = _secure_absolute_directory(plan["destination"], allow_missing=True)
        state, existing = _destination_snapshot(dest)
        if state["sha256"] != plan["destination_state"]["sha256"]:
            return {"status": "STALE", "errors": ["destination changed after planning"], "write_performed": False, "apply_authorized": False}
        for item in plan["file_operations"]:
            if item["action"] == "conflict":
                return {"status": "BLOCKED", "errors": [f"destination conflict: {item['path']}"], "write_performed": False, "apply_authorized": False}
        if not profile.get("git_author"):
            return {"status": "NEEDS_REVIEW", "errors": ["an explicit Git author is required for local scaffold and context commits"], "write_performed": False, "apply_authorized": False}
        destination_has_files = bool(existing)
        existing_git = False
        if destination_has_files:
            if not profile.get("existing_project"):
                return {"status": "BLOCKED", "errors": ["non-empty destination is not declared as an existing project"], "write_performed": False, "apply_authorized": False}
            try:
                existing_snapshot = GitInspector(dest).inspect()
            except GitInspectionError:
                return {"status": "NEEDS_REVIEW", "errors": ["non-empty destination without a verifiable Git baseline is preserved; initialize it explicitly before Bootstrap apply"], "write_performed": False, "apply_authorized": False}
            if existing_snapshot.changes:
                return {"status": "BLOCKED", "errors": ["existing project has unpersisted changes; Bootstrap apply will not stage or commit them"], "write_performed": False, "apply_authorized": False}
            existing_git = True
            if profile.get("initial_git_baseline"):
                return {"status": "INVALID", "errors": ["existing Git project already has a baseline; initial_git_baseline must be false"], "write_performed": False, "apply_authorized": False}
        elif not profile["initial_git_baseline"]:
            return {"status": "INVALID", "errors": ["an empty destination requires initial_git_baseline=true"], "write_performed": False, "apply_authorized": False}
        author = profile["git_author"]
        parent = dest.parent
        stage = Path(tempfile.mkdtemp(prefix=".specforge-bootstrap-stage-", dir=parent))
        stage_fd = os.open(stage, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        staged_paths: list[str] = []
        stage_dirs: list[str] = []
        for path, data in sorted(files.items()):
            _write_file_at(stage_fd, path, data, staged_paths, stage_dirs)
            staged = stage.joinpath(*PurePosixPath(path).parts)
            if sha256_bytes(staged.read_bytes()) != sha256_bytes(data):
                raise ContextError("staged file digest mismatch")
        os.close(stage_fd)
    except (ContextError, GitInspectionError, OSError, ValueError) as exc:
        try:
            shutil.rmtree(stage, ignore_errors=True)
        except (UnboundLocalError, OSError):
            pass
        return {"status": "BLOCKED", "errors": [str(exc) if isinstance(exc, ContextError) else exc.__class__.__name__], "write_performed": False, "apply_authorized": False}

    created_files: list[str] = []
    created_dirs: list[str] = []
    created_root = False
    git_initialized = False
    baseline_committed = False
    try:
        if not dest.exists():
            os.mkdir(dest, mode=0o755)
            created_root = True
        elif not dest.is_dir() or dest.is_symlink():
            raise ContextError("destination changed and is no longer a safe directory")
        root_fd = os.open(dest, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            for index, (path, data) in enumerate(sorted(files.items()), start=1):
                target = dest.joinpath(*PurePosixPath(path).parts)
                if target.exists():
                    if target.is_file() and target.read_bytes() == data:
                        continue
                    raise ContextError(f"destination conflict appeared during generation: {path}")
                _write_file_at(root_fd, path, data, created_files, created_dirs)
                if fault_after is not None and index >= fault_after:
                    raise OSError("injected materialization interruption")
        finally:
            os.close(root_fd)
        if not existing_git:
            _git_run(dest, ["init", "--initial-branch=main"], author=author)
            git_initialized = True
        if created_files:
            _git_run(dest, ["add", "--", *created_files], author=author)
            _git_run(dest, ["-c", "core.hooksPath=" + os.devnull, "commit", "-m", "chore: initialize project scaffold"], author=author)
        baseline_committed = True
        context = _generated_context(dest, profile, created_files, author)
        if context["restore_status"] != "READY" or context["audit_status"] != "READY" or context["handoff_status"] != "VALID" or context["working_tree"] != "clean" or context["post_generation_readiness"] != {"G1": "READY", "G2": "READY"}:
            raise ContextError("generated project did not pass Context Engine postconditions")
        return {"status": "APPLIED_LOCAL", "project_id": plan["project"]["id"], "destination": str(dest), "created_files": sorted(created_files), "preserved_files": sorted(item["path"] for item in plan["file_operations"] if item["action"] == "preserve"), "git": context, "authorization_declaration": "valid; authenticity and effective permission not verified", "apply_authorized": False, "execution_authorized": False, "external_operations": False}
    except (ContextError, GitInspectionError, OSError, ValueError) as exc:
        if baseline_committed:
            # The project baseline is already a durable user-visible result.
            # Do not erase it if the separate context transaction needs repair.
            return {
                "status": "PARTIAL_INITIALIZATION",
                "errors": [str(exc) if isinstance(exc, ContextError) else exc.__class__.__name__],
                "destination": str(dest),
                "created_files": sorted(created_files),
                "baseline_commit_preserved": True,
                "context_status": "requires_recovery",
                "write_performed": True,
                "apply_authorized": False,
                "execution_authorized": False,
            }
        if git_initialized:
            try:
                shutil.rmtree(dest / ".git")
            except OSError:
                pass
        complete = _remove_created_files(dest, created_files, created_dirs)
        if created_root:
            try:
                dest.rmdir()
            except OSError:
                complete = False
        return {"status": "ROLLED_BACK" if complete else "PARTIAL_ROLLBACK", "errors": [str(exc) if isinstance(exc, ContextError) else exc.__class__.__name__], "created_files_removed": complete, "write_performed": bool(created_files), "authorization_declaration_valid": True, "effective_permission": "not_verified"}
    finally:
        shutil.rmtree(stage, ignore_errors=True)
