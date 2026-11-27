# Context persistence engine contract — Sprint 002

Status: local implementation was delivered on `feature/sprint-002-context-engine`, integrated into `main`, and accepted within Sprint 002's reviewed criteria. This contract covers only the initial local context component; cross-conversation ChatGPT recovery remains unverified. It does not make global implementation readiness `ready` or imply that future readiness gates are accepted.

## Source of truth and versions

The checkpoint contract is [context-checkpoint.schema.json](../../src/specforge/schemas/context-checkpoint.schema.json), Draft 2020-12, schema version `1.0`. New handoffs use [context-handoff-v1.1.schema.json](../../src/specforge/schemas/context-handoff-v1.1.schema.json). The v1.0 handoff schema remains readable for history, but v1.0 artifacts have no content-integrity proof and are reported as `UNVERIFIED_LEGACY` if selected as active context. JSON records under `.specforge/context/` are structured source data; `current.json` points at an immutable checkpoint and includes the SHA-256 digest of its exact bytes. `docs/operations/checkpoint.md` is rendered from the current structured checkpoint. It is not a second editable source of truth. Existing versions remain in Git history.

Three revisions are deliberately distinct:

1. `git.context_commit` identifies the Git tree whose context was inspected when the record was prepared.
2. `persistence.revision` identifies the local schema/record revision; the pointer digest verifies the exact saved checkpoint bytes.
3. The Git commit containing a checkpoint artifact is discovered from local Git history after the file is committed. It is never stored in that same checkpoint, so there is no self-referential SHA.

Local storage does not imply that an artifact is committed or available remotely. The CLI derives local containing-commit state when possible and reports locally known remote tracking references separately. It performs no network query, fetch, pull or push.

## Checkpoint and handoff lifecycle

Checkpoint IDs are collision-checked and immutable. The writer validates the full record and linked document hashes before writing, creates a write-ahead operation journal at `.specforge/context/operations/<checkpoint-id>.json`, installs a same-directory temporary history file using an exclusive link, then atomically replaces the small current pointer where supported. The journal records the last confirmed phase (`started`, `history_written` or `pointer_written`) and prior pointer digest. It holds a cooperative exclusive lock and does not delete stale locks automatically. If history is written but pointer replacement fails, the old pointer remains, the journal remains, and the command reports a partial result. Audit distinguishes a journaled incomplete artifact from ordinary valid history; a journal at `pointer_written` proves that the checkpoint was once current and is not called an orphan if a later checkpoint supersedes it. The Markdown view is rendered after the pointer; if rendering fails, JSON remains canonical and the command reports that the view needs recovery. A later successful checkpoint render can restore the generated view while audit retains any unresolved journal as review evidence. No multi-file atomic transaction is promised.

Handoffs are immutable by unique ID and identify a source checkpoint by ID and byte digest. Version 1.1 includes a SHA-256 digest of canonical handoff JSON with the `integrity` property excluded; edits to content without updating the digest are detected. Version 1.0 is retained as structurally readable history but cannot be treated as verified active handoff context. The receiver verifies schema, content digest, project identity, branch/commit, source digest, both handoff and per-operation expiry, and that each operation fits both the checkpoint scope and the handoff scope. Sender/recipient are logical and provider-neutral. **Integrity** detects content mismatch against the recorded digest; **immutability** is the store's refusal to overwrite an existing ID during normal writes; **authenticity** is not provided by an unsigned digest; **authorization** is not granted by either the record or its references. An operation plus authorization reference, destination and expiry documents claimed scope only; it does not authenticate the actor or bypass effective platform controls.

Audit reports the selected checkpoint's validity, whether it matches `current.json`, and the actual pointer's integrity separately. An invalid actual pointer remains a blocking store issue even when an otherwise valid historical checkpoint is explicitly selected. Active handoffs are those linked to the verified current pointer, even when an older checkpoint is selected for inspection; handoffs tied to older checkpoints or already expired remain in historical audit output and do not change current checkpoint classification. Invalid or unclassifiable handoffs remain visible as issues. A checkpoint captured by `prepare_checkpoint()` includes all preexisting Git changes, including files under `.specforge/context/`; artifacts created by the current save operation cannot appear in that earlier Git snapshot.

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
