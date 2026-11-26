# Context persistence engine contract — Sprint 002

Status: local implementation on `feature/sprint-002-context-engine`; independent architecture acceptance pending. This contract covers only the initial local context component. It does not make global implementation readiness `ready` and does not claim the Sprint 003 readiness engine exists.

## Source of truth and versions

The checkpoint contract is [context-checkpoint.schema.json](../../src/specforge/schemas/context-checkpoint.schema.json), Draft 2020-12, schema version `1.0`. The handoff contract is [context-handoff.schema.json](../../src/specforge/schemas/context-handoff.schema.json), also `1.0`. JSON records under `.specforge/context/` are structured source data; `current.json` points at an immutable checkpoint and includes the SHA-256 digest of its exact bytes. `docs/operations/checkpoint.md` is rendered from the current structured checkpoint. It is not a second editable source of truth. Existing versions remain in Git history.

Three revisions are deliberately distinct:

1. `git.context_commit` identifies the Git tree whose context was inspected when the record was prepared.
2. `persistence.revision` identifies the local schema/record revision; the pointer digest verifies the exact saved checkpoint bytes.
3. The Git commit containing a checkpoint artifact is discovered from local Git history after the file is committed. It is never stored in that same checkpoint, so there is no self-referential SHA.

Local storage does not imply that an artifact is committed or available remotely. The CLI derives local containing-commit state when possible and reports locally known remote tracking references separately. It performs no network query, fetch, pull or push.

## Checkpoint and handoff lifecycle

Checkpoint IDs are collision-checked and immutable. The writer validates the full record and linked document hashes before writing, installs a same-directory temporary history file using an exclusive link, then atomically replaces the small current pointer where supported. It holds a cooperative exclusive lock and does not delete stale locks automatically. If history is written but pointer replacement fails, the old pointer remains and the command reports a partial result. The Markdown view is rendered after the pointer; if rendering fails, JSON remains canonical and the command reports that the view needs recovery. No multi-file atomic transaction is promised.

Handoffs are immutable and identify a source checkpoint by ID and byte digest. The receiver verifies schema, project identity, branch/commit, source digest and expiry. Sender/recipient are logical and provider-neutral. An operation plus authorization reference, destination and expiry documents claimed scope only; it does not grant permissions, authenticate the actor or bypass effective platform controls.

Restore reads the current or explicitly selected history record and emits `READY`, `NEEDS_REVIEW`, `STALE` or `BLOCKED`. It does not execute Git mutations or restore source files. Dirty work is reported as not recoverable from the checkpoint. Context audit compares hashes only for documents explicitly linked by the checkpoint. A later unrelated commit does not by itself invalidate evidence; if no relation can be verified, review is required.

## Validation responsibility boundaries

| Layer | Enforced here | Deliberately outside JSON Schema |
|---|---|---|
| JSON Schema 2020-12 | Required fields, closed objects, enum values, IDs, commit/hash shape, nonblank strings, UTC/date-time format checking, minimum list requirements | Schema cannot prove that a commit exists, a hash matches a file, an approval is authentic, or a path is safe on the host |
| Deterministic Python | Repository identity and commit checks, pointer-to-checkpoint digest, referenced-file hashes, branch/ancestry relation, ID collisions, duplicate paths, source-checkpoint integrity and expiry | No claim that an authorization reference itself proves Product Owner authority |
| Filesystem/platform | Reject absolute, drive/UNC, traversal and backslash paths and symlink escapes in controlled paths; reject junctions when the host exposes `Path.is_junction`; exclusive lock/history create; per-file atomic replacement when supported; preserve old pointer on failure | Filesystem semantics vary by OS and mount; no universal cross-file transaction, ACL guarantee or hostile concurrent filesystem protection is claimed. Windows junction behavior has not been empirically tested |

`FormatChecker` is enabled explicitly for `date-time`; `uri` format is checked for schema IDs during contract validation. No optional URI checker dependency is installed. Paths are repository-relative POSIX strings and are also checked semantically before filesystem access.

References, evidence and change paths are not copied as complete documents. The checkpoint must not contain credentials, environment variables, conversation transcripts or private third-party information. It does not contain its own Git commit SHA. A reference to an approval records provenance only and never grants authorization.

## Tests and remaining limits

Fixtures and tests live under `tests/fixtures/context/` and `tests/`. They use synthetic repositories and data. The local implementation is not a general readiness engine, remote memory, semantic code/spec auditor, chat-history reader or multi-agent orchestrator. Codex/Claude empirical parity remains Sprint 006; cross-conversation ChatGPT recovery remains unverified until independently exercised through authorized GitHub access. Platform-specific symlink/junction and crash behavior must be interpreted against the actual filesystem.
