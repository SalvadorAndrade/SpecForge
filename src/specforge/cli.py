"""Minimal deterministic command-line interface."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
from typing import Any

from specforge import __version__
from specforge.context.audit import audit_context, restore_context
from specforge.context.common import ContextError
from specforge.context.handoff import create_handoff
from specforge.context.store import ContextStore, UnverifiedLegacyHandoffError, prepare_checkpoint
from specforge.git.inspector import GitInspectionError, GitInspector


EXIT_OK = 0
EXIT_NEEDS_REVIEW = 3
EXIT_STALE = 4
EXIT_BLOCKED = 5
EXIT_OPERATION_FAILED = 6


def _add_json(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--json", action="store_true", help="emit structured JSON")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="specforge", description="Local, read-only context recovery and explicit persistence")
    parser.add_argument("--version", action="version", version=f"specforge {__version__}")
    commands = parser.add_subparsers(dest="command", required=True)

    context = commands.add_parser("context", help="inspect current context state")
    context_commands = context.add_subparsers(dest="context_command", required=True)
    status = context_commands.add_parser("status", help="show Git and current checkpoint state without changing files")
    _add_json(status)

    checkpoint = commands.add_parser("checkpoint", help="validate and save one immutable checkpoint")
    checkpoint.add_argument("--input", required=True, help="checkpoint seed JSON file, or - for stdin")
    _add_json(checkpoint)

    restore = commands.add_parser("restore", help="recover a checkpoint report without changing files")
    restore.add_argument("--id", help="historical checkpoint ID; defaults to current")
    _add_json(restore)

    handoff = commands.add_parser("handoff", help="create or inspect an explicit agent-neutral handoff")
    handoff_commands = handoff.add_subparsers(dest="handoff_command", required=True)
    handoff_create = handoff_commands.add_parser("create", help="create an immutable handoff from a valid checkpoint")
    handoff_create.add_argument("--input", required=True, help="handoff seed JSON file, or - for stdin")
    _add_json(handoff_create)
    handoff_show = handoff_commands.add_parser("show", help="validate and display a saved handoff")
    handoff_show.add_argument("id", help="handoff identifier")
    _add_json(handoff_show)

    audit = commands.add_parser("context-audit", help="audit pointer, checkpoint, Git and linked evidence")
    audit.add_argument("--id", help="audit a historical checkpoint instead of current")
    _add_json(audit)
    return parser


def _read_json_input(value: str) -> dict[str, Any]:
    try:
        raw = sys.stdin.read() if value == "-" else Path(value).read_text(encoding="utf-8")
        data = json.loads(raw)
    except (OSError, json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise ContextError("input is not readable valid JSON") from exc
    if not isinstance(data, dict):
        raise ContextError("input JSON must contain one object")
    return data


def _emit(value: Any, json_mode: bool) -> None:
    if json_mode:
        print(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2))
        return
    if isinstance(value, dict) and "status" in value:
        print(value["status"])
        for issue in value.get("issues", []):
            print(f"- {issue['severity']}: {issue['message']}")
        if value.get("error"):
            print(f"- {value['error']}")
        if value.get("checkpoint"):
            point = value["checkpoint"]
            print(f"Checkpoint {point['id']} (context {point['context_commit']}; containing commit {point['containing_commit'] or 'not yet derived'})")
        if value.get("recovered_context"):
            context = value["recovered_context"]
            print(f"Next action: {context['next_action']}")
            print("No Git or filesystem rollback was performed.")
        return
    if isinstance(value, dict):
        for key, item in value.items():
            print(f"{key}: {item}")
    else:
        print(value)


def _status_exit(report: dict[str, Any]) -> int:
    return {"READY": EXIT_OK, "NEEDS_REVIEW": EXIT_NEEDS_REVIEW, "STALE": EXIT_STALE, "BLOCKED": EXIT_BLOCKED}.get(report.get("status"), EXIT_OPERATION_FAILED)


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    json_mode = bool(getattr(args, "json", False))
    try:
        root = GitInspector().root
        if args.command == "context" and args.context_command == "status":
            report = audit_context(root)
            _emit(report, json_mode)
            return _status_exit(report)
        if args.command == "checkpoint":
            seed = _read_json_input(args.input)
            snapshot = GitInspector(root).inspect()
            record = prepare_checkpoint(seed, snapshot)
            pointer = ContextStore(root).save_checkpoint(record)
            report = {
                "status": "SAVED_LOCAL",
                "checkpoint_id": record["checkpoint_id"],
                "checkpoint_sha256": pointer["checkpoint_sha256"],
                "context_commit": record["git"]["context_commit"],
                "containing_commit": None,
                "historical_path": f".specforge/context/checkpoints/{record['checkpoint_id']}.json",
                "current_pointer": ".specforge/context/current.json",
                "generated_markdown": "docs/operations/checkpoint.md",
                "commit_push_performed": False,
            }
            _emit(report, json_mode)
            return EXIT_OK
        if args.command == "restore":
            report = restore_context(root, args.id)
            _emit(report, json_mode)
            return _status_exit(report)
        if args.command == "context-audit":
            report = audit_context(root, args.id)
            _emit(report, json_mode)
            return _status_exit(report)
        if args.command == "handoff" and args.handoff_command == "create":
            seed = _read_json_input(args.input)
            handoff_record, path = create_handoff(seed, root)
            report = {
                "status": "SAVED_LOCAL",
                "handoff_id": handoff_record["handoff_id"],
                "source_checkpoint": handoff_record["source_checkpoint"],
                "path": path,
                "permission_grant": False,
            }
            _emit(report, json_mode)
            return EXIT_OK
        if args.command == "handoff" and args.handoff_command == "show":
            store = ContextStore(root)
            try:
                handoff_record = store.read_handoff(args.id)
            except UnverifiedLegacyHandoffError:
                handoff_record, _ = store.read_handoff_artifact(args.id)
                report = {
                    "status": "UNVERIFIED_LEGACY",
                    "handoff": handoff_record,
                    "integrity": "unverified_legacy",
                    "permission_grant": False,
                }
                _emit(report, json_mode)
                return EXIT_NEEDS_REVIEW
            report = {"status": "VALID", "handoff": handoff_record, "permission_grant": False}
            _emit(report, json_mode)
            return EXIT_OK
    except (GitInspectionError, ContextError, OSError, ValueError) as exc:
        # Error details are generated by this program and never echo remote URLs or environment values.
        message = exc.__class__.__name__ if isinstance(exc, OSError) else str(exc)
        report = {"status": "BLOCKED", "error": message}
        _emit(report, json_mode)
        return EXIT_OPERATION_FAILED
    return EXIT_OPERATION_FAILED


if __name__ == "__main__":
    raise SystemExit(main())
