# Checkpoint migration record — Sprint 002

Recorded before replacing the human checkpoint with the first structured checkpoint.

## Source and preservation

- Legacy source path: `docs/operations/checkpoint.md`.
- Source commit: `f284d94f6631d7ac660d4a6b1b9a3be9245a77e6` (`docs: record verified Sprint 001 closure`).
- Source blob: `b2c3bfb1c716a1d41bf7235edbb944adeac2e31b`.
- The source commit remains in the branch history; the historical file content can be retrieved using `git show f284d94f6631d7ac660d4a6b1b9a3be9245a77e6:docs/operations/checkpoint.md`. The generated Markdown path may be replaced because its prior version is preserved in Git.

## Verified information carried forward

- Sprint 000 and Sprint 001 are closed; PR #2 was merged. The previously recorded merge SHA and architecture review remain in Git and the canonical sprint documents.
- DC-001..DC-014 remain approved; CF-001..CF-019 remain the constitutional baseline. AC-001..AC-011 are product criteria, and the new checkpoint will not mark them accepted by implementation alone.
- Python 3.12+, JSON/Markdown, Git/filesystem, private repository, deferred public license and USD 0 additional spend remain in effect.
- Sprint 002 is separately authorized by the current Product Owner brief. The global readiness stays blocked; this one-sprint manual gate does not claim the general readiness engine exists.
- Current task, authorized scope, evidence, blockers, pending review, constraints and next action are represented as concise structured fields and references. Canonical documents are referenced and hashed, not copied into the checkpoint.
- No conversation transcript, credential, environment variable or third-party confidential content is migrated.

## Migration boundary

The first structured checkpoint records the commit used as its context separately from the local revision and the later Git commit containing the checkpoint file. Its containing commit is derived after that file is committed; no self-referential commit SHA is embedded. The previous checkpoint's status is historical input, not a second live source of truth. After the structured checkpoint is created, `docs/operations/checkpoint.md` is generated from that JSON record.
