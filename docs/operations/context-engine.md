# Context Engine — local operations

This is the initial private, local-only CLI. It requires Python 3.12+ and Git. It makes no network calls and never commits, pushes, switches branches or restores files. Keep `.venv` outside version control and do not publish the package.

## Reproducible isolated install

From the repository root, install only the pinned validator dependency set and the build backend recorded in `requirements-lock.txt`, then install the local package editable without network resolution. Provenance, license and platform evidence is recorded in [dependency evidence](dependencies-sprint-002.md):

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements-lock.txt
.venv/bin/python -m pip install --no-build-isolation --no-deps -e .
.venv/bin/python -m specforge --version
```

On Windows, use `.venv\Scripts\python.exe` and `.venv\Scripts\specforge.exe`. The dependency lock was captured on Python 3.12.13; `rpds-py` includes a platform-compatible wheel where available. No package is uploaded to PyPI.

## Commands and results

```sh
specforge --version
specforge context status --json
specforge checkpoint --input checkpoint-seed.json --json
specforge restore --json
specforge restore --id chk-0123456789ab --json
specforge handoff create --input handoff-seed.json --json
specforge handoff show hof-0123456789ab --json
specforge context-audit --json
specforge discover --input examples/discovery/brief.sufficient.json --json
specforge manifest validate --input examples/manifests/project.valid.json --json
specforge readiness evaluate --gate G0 --profile examples/readiness/profile.automation-local-read.json --discovery examples/discovery/brief.sufficient.json --json
```

`python -m specforge` accepts the same commands. Every command supports human output or `--json`. Exit codes are stable: `0` completed/READY, `3` `NEEDS_REVIEW`, `4` `STALE`, `5` `BLOCKED`, `6` operational or partial-persistence error; argparse uses its standard usage error. A successful checkpoint/handoff command means local persistence only.

Checkpoint seed JSON contains the context the caller has authority to record. Do not include generated fields (`schema_version`, ID, time, project/repository identity, observed Git fields or persistence metadata); the CLI derives those. A reference entry needs a repository-relative `path` and short `purpose`; the CLI captures the current SHA-256. Example:

```json
{
  "session": {"session_id": "sprint-002-work", "actor_role": "implementer"},
  "sprint": {"id": "S002", "task_id": "S002-06"},
  "objective": "Persist a validated local checkpoint.",
  "authorized_scope": ["Implement Sprint 002 checkpoint storage"],
  "decision_refs": ["DC-001", "DC-011", "DC-013", "DC-014"],
  "acceptance_refs": ["AC-002", "AC-008", "AC-009"],
  "references": [{"path": "docs/planning/sprints/sprint-002.md", "purpose": "approved task scope"}],
  "evidence": [],
  "changes": [],
  "blockers": [],
  "pending": [],
  "constraints": ["No merge", "No Sprint 003", "Additional spend USD 0"],
  "next_action": "Run the relevant tests and review the result.",
  "non_persisted_information": []
}
```

Handoff seed JSON names exactly one source checkpoint ID; the engine derives the checkpoint digest, project and Git references. It includes sender/recipient logical roles, task, authorized scope, completed/pending work, evidence, blockers, constraints and next action. `allowed_operations` can be empty; if listed, each must include operation, destination, authorization reference and optional expiry. These references do not grant permission.

## Storage, privacy and recovery

- `.specforge/context/checkpoints/<id>.json`: immutable validated history.
- `.specforge/context/current.json`: current ID, schema version, update time and checkpoint byte digest.
- `.specforge/context/handoffs/<id>.json`: immutable handoff records.
- `.specforge/context/operations/<checkpoint-id>.json`: write-ahead journal retained when checkpoint persistence stops before all per-file outputs are reconciled.
- `docs/operations/checkpoint.md`: generated human-readable view of the current structured checkpoint.

The previous human checkpoint was migrated against the recorded source [commit and blob](checkpoint-migration-s002.md); Git history preserves that exact content. The migration verifies accepted decisions, closed sprints and restrictions, while the structured record holds current work and references instead of copying canonical documents.

Storage is inside the authorized repository. Traversal, absolute paths and controlled symlinks are rejected. Writes validate first, use an exclusive lock and journal, create immutable history, then replace one pointer file atomically where supported. If pointer update fails, the old pointer remains, the operation journal is retained and the newly written artifact is reported as an incomplete orphan. A checkpoint with a durable `pointer_written` journal is recognized as having been current; if later superseded, it remains valid history and is not classified as an orphan. If Markdown rendering fails after pointer update, JSON remains authoritative and audit reports an incomplete generated view. Saving a later valid checkpoint can regenerate the view; inspect and preserve the older journal as evidence. The tool does not silently delete or rewrite history or claim multi-file atomicity.

Audit reports current checkpoint status separately from handoffs. Active handoffs are linked to the verified current pointer, even when a historical checkpoint is explicitly selected. Handoffs that have expired or point to an earlier checkpoint remain under historical audit output and do not block a newer current checkpoint. Handoffs that cannot be parsed or whose source relation cannot be established are unclassified and require review.

New handoffs use schema 1.1 and include a SHA-256 digest of canonical content excluding the `integrity` object. The store detects content edits that do not refresh that digest. Schema 1.0 artifacts remain parseable for history but have no integrity proof and cannot be accepted as active, verified handoffs. A digest is an integrity check only: it does not prove who created the record or authorize its listed operations. For each operation, the engine checks membership in both the checkpoint's scope and the handoff's scope, verifies the authorization reference is linked from the source checkpoint, and enforces its `valid_until` when reading and creating the handoff.

`context-audit` distinguishes the selected artifact's schema/content validity, whether it matches the current pointer and whether that actual pointer digest verifies. Selecting an old checkpoint with `restore --id` does not imply that the current pointer points to it. An invalid or absent current pointer remains visible as a separate issue during historical selection. `pointer_valid` remains a compatibility field for the actual current pointer only.

## Cross-agent continuity

[CACCP](../../context/protocols/continuity.md) is the canonical session recovery and handoff policy. It defines checkpoint timing, evidence labels, active-branch selection, remote verification, provider-neutral handoffs and limits of local/remote recovery. `AGENTS.md`, `CLAUDE.md` and [handoff.md](../../context/protocols/handoff.md) refer to CACCP rather than copying its rules.

Restore and audit are read-only. `READY` means recorded context and linked hashes match at this local observation, not that architectural criteria were accepted. `NEEDS_REVIEW` covers dirty work, branch changes or insufficient evidence. `STALE` means the commit relationship or explicitly linked artifact changed. `BLOCKED` means required context is missing, malformed or unverifiable. Locally known remote-tracking refs can be stale; no live remote verification is attempted. A containing commit is derived only when Git has the exact current artifact clean and committed.

Checkpoints contain hashes/references and concise task information, not canonical document copies, secrets, environment data, conversation transcripts or third-party confidential content. A commit arriving later does not automatically invalidate checkpoint evidence. Changes to referenced files do.

No automatic retry loop is implemented. Diagnose a recoverable write error and retry manually only after checking the pointer, lock and orphan files; the sprint policy allows at most two retries per recoverable failure.

## Recovery without a local checkout

ChatGPT must not assume access to the user's filesystem or terminal. With explicit authorized GitHub access, inspect `SalvadorAndrade/SpecForge`, `main`, active branches and open PRs. The authorized task may be on a feature branch while `main` represents the last closed sprint. Confirm the active branch and PR from the current authorization; if multiple candidates remain, ask the Product Owner rather than guessing.

Read `.specforge/context/current.json` from the selected branch, fetch its checkpoint by ID from that same branch, and verify the checkpoint SHA-256 over exact bytes. Check repository identity, branch, context commit and every linked document digest. Inspect the matching handoff and PR state; a handoff does not authorize operations. When exact-byte hashing or another verification is unavailable, report it as unverified and do not claim `READY`. Report which checks were performed through GitHub and which local restore/audit commands could not run.

## Agent-specific recovery

- **Codex with checkout:** verify remote and authorized branch, preserve worktree changes, run `specforge restore --json`, `specforge context-audit --json` and `specforge handoff show <id> --json`; compare linked hashes before editing.
- **Claude Code with checkout:** follow the same Git and Context Engine checks, after reading `AGENTS.md` and CACCP. `CLAUDE.md` is an adapter; provider parity remains unverified until Sprint 006.
- **ChatGPT with GitHub only:** follow “Recovery without a local checkout”; do not claim it ran the local CLI. The Product Owner reported favorable recovery from a new Codex session, but this is reported evidence. Recovery across distinct ChatGPT conversations is not independently demonstrated.

For actual CLI use, `readiness evaluate --gate G2` accepts `--acceptance-catalog <repository-relative-json>` when the evaluated profile requires criterion references. The report includes canonical input digests, project/repository identity, context commit, policy version, evidence references and evaluation time. A different input fingerprint identifies a different assessment. Criterion reference resolution does not assert criterion satisfaction.
