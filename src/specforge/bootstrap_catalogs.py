"""Canonical, packaged Bootstrap registries and bounded semantic checks."""

from __future__ import annotations

import hashlib
import importlib.resources
import json
from pathlib import Path, PurePosixPath
from typing import Any

from specforge.advisors import load_candidate_catalog, validate_candidate_catalog
from specforge.contracts import packaged_schema, validate
from specforge.context.common import ContextError
from specforge.interop import validate_skills


REGISTRIES = {
    "starters": ("catalogs/starter-registry.v1.json", "starter-registry.schema.json"),
    "uiux": ("catalogs/uiux-registry.v1.json", "uiux-registry.schema.json"),
    "features": ("catalogs/feature-registry.v1.json", "feature-registry.schema.json"),
    "generation_profiles": ("catalogs/generation-profiles.v1.json", "generation-profile-registry.schema.json"),
}


def _read_resource(path: str) -> tuple[Any, bytes]:
    try:
        raw = importlib.resources.files("specforge").joinpath(*path.split("/")).read_bytes()
        return json.loads(raw.decode("utf-8")), raw
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ContextError(f"packaged Bootstrap resource is invalid: {path}") from exc


def load_bootstrap_catalogs() -> tuple[dict[str, Any], dict[str, str]]:
    values: dict[str, Any] = {}
    digests: dict[str, str] = {}
    for name, (path, _) in REGISTRIES.items():
        value, raw = _read_resource(path)
        values[name] = value
        digests[name] = hashlib.sha256(raw).hexdigest()
    advisors, advisor_digest = load_candidate_catalog()
    values["advisors"] = advisors
    digests["advisors"] = advisor_digest
    skills, skills_raw = _read_resource("catalogs/skills-registry.v1.json")
    values["skills"] = skills
    digests["skills"] = hashlib.sha256(skills_raw).hexdigest()
    mcp, mcp_raw = _read_resource("catalogs/mcp-registry.v1.json")
    values["mcp"] = mcp
    digests["mcp"] = hashlib.sha256(mcp_raw).hexdigest()
    return values, digests


def validate_bootstrap_catalogs() -> dict[str, Any]:
    try:
        catalogs, digests = load_bootstrap_catalogs()
    except ContextError as exc:
        return {"status": "BLOCKED", "errors": [str(exc)]}
    errors: list[str] = []
    for name, (_, schema_name) in REGISTRIES.items():
        errors.extend(f"{name}: {item}" for item in validate(packaged_schema(schema_name), catalogs[name]))
    errors.extend(f"advisors: {item}" for item in validate_candidate_catalog(catalogs["advisors"]))
    errors.extend(f"skills: {item}" for item in validate(packaged_schema("skill-registry.schema.json"), catalogs["skills"]))
    errors.extend(f"mcp: {item}" for item in validate(packaged_schema("mcp-registry.schema.json"), catalogs["mcp"]))
    skill_report = validate_skills(Path(__file__).resolve().parents[2])
    if skill_report.get("status") not in {"VALID", "READY"}:
        errors.extend(f"skills: {item}" for item in skill_report.get("errors", []))

    starter_ids = [item["id"] for item in catalogs["starters"]["candidates"]]
    if len(starter_ids) != len(set(starter_ids)):
        errors.append("starter registry contains duplicate candidate IDs")
    advisor_ids = {item["id"] for item in catalogs["advisors"]["candidates"]}
    for item in catalogs["starters"]["candidates"]:
        ref = item.get("advisor_candidate_ref")
        if ref and ref not in advisor_ids:
            errors.append(f"starter {item['id']} references unknown advisor candidate {ref}")
        evidence_ids = [entry["id"] for entry in item.get("evidence", [])]
        if len(evidence_ids) != len(set(evidence_ids)):
            errors.append(f"starter {item['id']} contains duplicate evidence IDs")
        license_ref = item.get("license", {}).get("evidence_ref")
        if license_ref and license_ref not in evidence_ids:
            errors.append(f"starter {item['id']} license reference is not present in its evidence list")
        if item.get("status") == "verified" and (item.get("license", {}).get("state") != "verified" or item.get("revision", {}).get("state") != "verified" or item.get("security") != "reviewed" or item.get("maintenance") == "unknown"):
            errors.append(f"starter {item['id']} cannot be VERIFIED with unresolved license, revision, security or maintenance")

    ui_ids = [item["id"] for item in catalogs["uiux"]["resources"]]
    profile_ids = [item["id"] for item in catalogs["uiux"]["profiles"]]
    if len(ui_ids) != len(set(ui_ids)) or len(profile_ids) != len(set(profile_ids)):
        errors.append("UI/UX registry contains duplicate resource or design-profile IDs")
    skill_ids = {item["id"] for item in catalogs["skills"].get("skills", [])}
    skill_ids.update(item["id"] for item in catalogs["skills"].get("candidates", []))
    for item in catalogs["uiux"]["resources"]:
        if item["kind"] == "agent_skill" and item["id"] not in skill_ids:
            errors.append(f"UI/UX skill resource {item['id']} must reuse an existing Skills Registry identity")
        if item.get("status") == "verified" and (item.get("license_state") != "verified" or item.get("evidence_state") != "verified" or not item.get("revision")):
            errors.append(f"UI/UX resource {item['id']} cannot be VERIFIED without a pinned revision and verified evidence and license")

    feature_ids = [item["id"] for item in catalogs["features"]["providers"]]
    category_ids = [item["id"] for item in catalogs["features"]["categories"]]
    if len(feature_ids) != len(set(feature_ids)) or len(category_ids) != len(set(category_ids)):
        errors.append("Feature Registry contains duplicate IDs")
    providers = {item["id"]: item for item in catalogs["features"]["providers"]}
    categories = set(category_ids)
    graph: dict[str, list[str]] = {}
    for provider in providers.values():
        if provider["category"] not in categories:
            errors.append(f"feature provider {provider['id']} refers to an unknown category")
        for ref in [*provider.get("requires", []), *provider.get("conflicts", [])]:
            if ref not in providers:
                errors.append(f"feature provider {provider['id']} refers to unknown provider {ref}")
        if provider["id"] in provider.get("requires", []) or provider["id"] in provider.get("conflicts", []):
            errors.append(f"feature provider {provider['id']} cannot require or conflict with itself")
        graph[provider["id"]] = list(provider.get("requires", []))
    colors: dict[str, int] = {}

    def visit(node: str) -> bool:
        color = colors.get(node, 0)
        if color == 1:
            return False
        if color == 2:
            return True
        colors[node] = 1
        for child in graph.get(node, []):
            if child in graph and not visit(child):
                return False
        colors[node] = 2
        return True

    for identifier in graph:
        if not visit(identifier):
            errors.append("Feature Registry requires graph contains a cycle")
            break

    profile_ids = [item.get("profile_id") for item in catalogs["generation_profiles"].get("profiles", [])]
    if len(profile_ids) != len(set(profile_ids)):
        errors.append("generation profile registry contains duplicate IDs")
    for item in catalogs["generation_profiles"].get("profiles", []):
        errors.extend(f"generation profile {item.get('profile_id')}: {error}" for error in validate(packaged_schema("generation-profile.schema.json"), item))
        if item.get("starter_candidate_ref") not in set(starter_ids):
            errors.append(f"generation profile {item.get('profile_id')} refers to an unknown starter candidate")
        if not any(candidate.get("id") == item.get("advisor_stack_ref") and candidate.get("kind") == "stack" for candidate in catalogs["advisors"].get("candidates", [])):
            errors.append(f"generation profile {item.get('profile_id')} refers to an unknown advisor stack")
        if item.get("profile_id") != "external-starter-passthrough":
            for file_entry in item.get("files", []):
                source = PurePosixPath(item.get("template_root", "")) / PurePosixPath(file_entry.get("source", ""))
                if source.is_absolute() or any(part in {"", ".", ".."} for part in source.parts):
                    errors.append(f"generation profile {item.get('profile_id')} contains an unsafe template source")
                    continue
                try:
                    importlib.resources.files("specforge").joinpath(*source.parts).read_bytes()
                except (OSError, ValueError):
                    errors.append(f"generation profile {item.get('profile_id')} references an absent packaged template")
        elif item.get("files"):
            errors.append("external passthrough profile cannot declare packaged template files")

    return {
        "status": "VALID" if not errors else "INVALID",
        "catalogs": {name: {"catalog_id": value.get("catalog_id"), "schema_version": value.get("schema_version"), "count": len(value.get("candidates", value.get("resources", value.get("providers", value.get("profiles", []))))), "sha256": digests[name]} for name, value in catalogs.items()},
        "errors": errors,
        "source_of_truth": "packaged JSON resources; advisor and skills registries remain canonical for their own records",
        "network_access": False,
    }


def list_bootstrap_catalogs() -> dict[str, Any]:
    result = validate_bootstrap_catalogs()
    if result["status"] != "VALID":
        return result
    catalogs, _ = load_bootstrap_catalogs()
    return {
        "status": "VALID",
        "starter_candidates": [{"id": item["id"], "classification": item["classification"], "status": item["status"], "license": item["license"]["state"], "import_strategy": item["import_strategy"]} for item in catalogs["starters"]["candidates"]],
        "uiux_resources": [{"id": item["id"], "kind": item["kind"], "status": item["status"], "license": item["license_state"]} for item in catalogs["uiux"]["resources"]],
        "design_profiles": [item["id"] for item in catalogs["uiux"]["profiles"]],
        "feature_categories": [item["id"] for item in catalogs["features"]["categories"]],
        "feature_providers": [{"id": item["id"], "category": item["category"], "status": item["status"], "license": item["license_state"]} for item in catalogs["features"]["providers"]],
        "generation_profiles": [item["profile_id"] for item in catalogs["generation_profiles"]["profiles"]],
        "validation": result,
        "selection_authorized": False,
        "installation_performed": False,
    }
