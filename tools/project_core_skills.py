"""Preview or explicitly materialize repository-owned agent skill projections."""
from __future__ import annotations
import argparse
import hashlib
import json
from specforge.context.common import ContextError, ensure_directory, safe_repo_path, write_immutable
from specforge.git.inspector import GitInspector
from specforge.interop import adapter_plan

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--agent", action="append", choices=["codex", "claude-code"], required=True)
    parser.add_argument("--apply", action="store_true", help="create missing skill copies; never overwrite existing files")
    args = parser.parse_args()
    root = GitInspector().root
    plans = [adapter_plan(root, agent) for agent in args.agent]
    conflicts = [entry for plan in plans for entry in plan["files"] if entry["state"] in {"CUSTOM", "CONFLICT", "UNSAFE"}]
    if conflicts:
        print(json.dumps({"status": "CONFLICT", "conflicts": conflicts, "write_performed": False}, indent=2))
        return 3
    if not args.apply:
        print(json.dumps({"status": "PREVIEW", "plans": plans, "write_performed": False}, indent=2))
        return 0
    created: list[str] = []
    try:
        for plan in plans:
            for entry in plan["files"]:
                if entry["state"] == "MATCH":
                    continue
                target = safe_repo_path(root, entry["destination"])
                parent = ensure_directory(root, target.parent.relative_to(root).as_posix())
                source = safe_repo_path(root, entry["source"], must_exist=True)
                data = source.read_bytes()
                if hashlib.sha256(data).hexdigest() != entry["sha256"]:
                    raise ContextError("canonical skill changed after projection preview")
                write_immutable(parent / target.name, data)
                created.append(entry["destination"])
    except (ContextError, OSError) as exc:
        print(json.dumps({"status": "PARTIAL_OR_BLOCKED", "created": created, "error": exc.__class__.__name__, "write_performed": bool(created)}, indent=2))
        return 4
    print(json.dumps({"status": "MATERIALIZED", "created": created, "write_performed": bool(created), "global_configuration_changed": False}, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
