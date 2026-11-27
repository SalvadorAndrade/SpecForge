# Sprint 002 — Context Persistence Engine

Status: closed after the Product Owner-authorized squash merge of PR #3 at `5d2100105e3fff935790dcfd3863bad411372e87` and successful post-merge continuity validation on `main`. The second independent architecture review accepted H-01..H-06 and CA-002-01..CA-002-09 with 95% weighted acceptance against audited commit `56f4830be7d546c842f8487aaf86eaaeaca91605`; CA-002-10's post-merge continuity condition is satisfied by the evidence in [sprint-002-delivery-evidence.md](../../operations/sprint-002-delivery-evidence.md). At Sprint 002 closure, Sprint 003 had not started and still required separate planning and authorization; its later activation is tracked in its own plan. Global `framework.yaml` readiness remains `implementation: blocked`.

## Goal and boundaries

Implement the first local, deterministic, versioned, agent-neutral context engine for SpecForge itself: inspect Git, save immutable checkpoints, restore verified context, audit staleness and transfer work through handoffs. Git and filesystem remain authoritative; no chat history, remote memory service, database, embeddings, MCP, provider API, server, Docker requirement or infrastructure.

Structured contracts use JSON; narrative documentation uses Markdown. Keep the initial package in one cohesive `specforge` package with small `context` and `git` modules. Use Python 3.12+, standard library first, `argparse`, `unittest`, `pyproject.toml` and the existing approved `jsonschema` candidate only where formal schema validation requires it. Any build backend is build-only and justified by local package installation. Additional spend is USD 0.

All reads are non-destructive. The Git inspector never fetches, pulls, commits, pushes or changes branches. Restore recovers a report; it never rolls back files. Checkpoint and handoff writes are explicit, confined to the repository, immutable by ID, and never commit or push implicitly. Report local, committed and locally-known remote-reference state separately.

## Weights and work plan

Weights are fixed before implementation and total 100%.

| ID | Task / weight | Dependencies | Required evidence and completion result |
|---|---|---|---|
| S002-01 | Minimal Python package — 5% | Manual readiness | `src/specforge` package, `pyproject.toml`, Python minimum, version, entry point, local isolated install and `python -m specforge`; no public publication. |
| S002-02 | Minimal CLI — 5% | S002-01 | Stable help/version/commands, human and JSON output, documented argument/error behavior, and tests for valid/invalid invocations. |
| S002-03 | Checkpoint contract — 10% | None; implementation uses S002-01 | Versioned JSON Schema, docs, valid/invalid fixtures; explicit IDs/references, source context commit, saved artifact revision and no containing-commit self-reference. |
| S002-04 | Handoff contract — 10% | S002-03 | Versioned JSON Schema, docs and fixtures; neutral sender/recipient, scope/authorization references and verified source checkpoint. |
| S002-05 | Git Inspector — 15% | S002-01 | Safe argv-only subprocess calls, timeouts, NUL-safe status parsing, sanitized repository identity and tests for clean/dirty/staged/untracked/branch/detached/invalid refs. Read-only. |
| S002-06 | Checkpoint persistence — 15% | S002-01, 03, 05 | Immutable history and current pointer, validated inputs, confinement, collision and concurrent-write handling, atomic single-file writes where supported, interruption/recovery tests. No implicit Git commit/push. |
| S002-07 | Restore Engine — 15% | S002-03, 05, 06 | New-process restore of current/historical checkpoint; schema/project/Git/doc/evidence/dirty-state checks; `READY`, `NEEDS_REVIEW`, `STALE` or `BLOCKED`; no rollback. |
| S002-08 | Context Audit — 10% | S002-03, 05, 06, 07 | Deterministic checks for missing/corrupt/mismatched/stale/incomplete context; relevant changed artifacts invalidate only linked evidence; unrelated commits do not. |
| S002-09 | Handoff Engine — 10% | S002-04, 05, 06, 07 | Explicit create/read handoff, valid source checkpoint, project/branch/commit/scope/expiry checks, rejection of incompatible context, no implicit agent launch or permission grant. |
| S002-10 | Integration, tests and dogfooding — 5% | S002-01..09 | Local `unittest` suite with synthetic temporary repositories, new-process restore, adversarial filesystem tests, secret scan, first real SpecForge checkpoint, handoff example, generated Markdown parity, user docs and final validation evidence. |

### Acceptance criteria

| Criterion | Acceptance condition | Evidence |
|---|---|---|
| CA-002-01 | Package imports and runs on Python 3.12+ from a reproducible local isolated install. | Python/package versions; isolated install and import evidence. |
| CA-002-02 | CLI help/version/all required commands work; invalid inputs and failures have stable exit codes; JSON and human outputs are available. | `unittest` CLI tests and command examples. |
| CA-002-03 | Checkpoint contract/fixtures validate; context commit, saved artifact revision and containing commit are distinct; no circular SHA field. | Schema/meta-schema and fixture results; contract explanation. |
| CA-002-04 | Handoff contract validates and is agent-neutral; content integrity, source digest, operation scope and expiry are checkable; it cannot grant permissions. | v1.1 schema and fixtures, tamper, scope and expiry regression tests; v1.0 stays readable as unverified legacy. |
| CA-002-05 | Git Inspector correctly reports repository/branch/commit/status including detached HEAD and relevant refs; it never mutates Git or exposes remote credentials. | Synthetic repo tests, subprocess policy review and output redaction cases. |
| CA-002-06 | Store validates, confines writes, preserves immutable history, journals persistence phases, distinguishes valid history from incomplete artifacts and preserves the current pointer on pre-pointer partial failure. | Temporary-root tests for traversal, symlink escape, collision, lock conflict, history/pointer/Markdown failures, recovery, pointer inconsistency and orphan classification. |
| CA-002-07 | A separate process can restore a valid checkpoint from Git/filesystem and explicitly reports unpersisted work; no destructive Git action occurs. | Subprocess/new-process integration test and restore evidence. |
| CA-002-08 | Audit detects corrupt, stale, incomplete and mismatched context; separates current from historical handoffs and distinguishes selected checkpoint validity from current-pointer integrity. Unrelated commits do not stale linked evidence. | Synthetic scenarios for expired/old handoffs, historical checkpoint selection, actual pointer integrity and expected status/reasons. |
| CA-002-09 | A second independent process can validate/consume a handoff; wrong project/ref/scope or stale source is rejected; no other agent is launched. | Handoff create/read/rejection tests and example. |
| CA-002-10 | The implementation passes a proportionate local suite and dogfoods the engine for SpecForge without replacing prior information silently. | Test counts, first real checkpoint, rendered Markdown comparison, links, secret/path scan and `git diff --check`. |

## Progress and acceptance state

Implementation artifacts/evidence are tracked separately from validation and independent acceptance. The original 45 tests remain in the suite; nine additional regression tests address review findings H-01..H-06. The post-remediation suite has 54 passing tests (0 failed, 0 skipped), including new-process restore and independent-process handoff cases. The remediation checkpoint and v1.1 handoff are persisted as the final structured context for this branch; post-commit restore/audit evidence is recorded in that context. No criterion requiring the architect or Product Owner is self-approved.

| Task | Weight | Implementation evidence | Validation evidence | Independent acceptance |
|---|---:|---|---|---|
| S002-01 | 5% | `src/specforge`, `pyproject.toml`, pinned environment and entry point | Python 3.12.13 editable install, import and module invocation | Accepted by architecture |
| S002-02 | 5% | CLI, human/JSON output and documented exit codes | Help/version, commands, valid/invalid inputs in unittest | Accepted by architecture |
| S002-03 | 10% | Versioned checkpoint JSON Schema, docs and positive/negative fixtures | Meta-schema and fixture validation; non-self-referential commit model | Accepted by architecture |
| S002-04 | 10% | Versioned neutral handoff schema v1.1 plus v1.0 legacy support, integrity docs and fixtures | Schema/meta-schema, digest tampering, operation scope and expiry regressions | Accepted by architecture |
| S002-05 | 15% | Read-only Git Inspector, porcelain v2 `-z`, remote redaction | Synthetic branch/staged/unstaged/untracked/rename/detached/ancestry cases | Accepted by architecture |
| S002-06 | 15% | Immutable history, digest pointer, operation journal, lock, path confinement and generated Markdown | History, pointer and Markdown failure; recovery; current/history/orphan and dirty context-store regressions | Accepted by architecture |
| S002-07 | 15% | Read-only restore and four status classifications | Separate-process restore, commit/branch/dirty/reference checks | Accepted by architecture |
| S002-08 | 10% | Deterministic context/handoff audit | Historical/expired handoffs, historical checkpoint selection, selected artifact vs actual pointer state, changed/unrelated evidence and incomplete operations | Accepted by architecture |
| S002-09 | 10% | Explicit immutable handoff create/read; v1.1 integrity and expiry enforcement; no agent launch or permission grant | Separate-process consume, stale/expired/scope/source/content-digest rejection | Accepted by architecture |
| S002-10 | 5% | Synthetic integration evidence plus first live SpecForge checkpoint and sample handoff; six review findings remediated | 54 passed, 0 failed, 0 skipped; post-merge main checkpoint, pointer, restore, audit and history checks passed | Closure condition satisfied by post-merge evidence |

| Criterion | Current evidence state | Independent acceptance |
|---|---|---|
| CA-002-01 | Local Python 3.12.13 install/import and `python -m specforge` pass | Accepted by architecture |
| CA-002-02 | CLI help/version/errors and structured outputs tested | Accepted by architecture |
| CA-002-03 | Schema/fixtures and three distinct Git/persistence revisions documented | Accepted by architecture |
| CA-002-04 | v1.1 schema/fixture, content digest, source digest, dual-scope and operation-expiry checks tested; v1.0 is explicitly unverified | Accepted by architecture |
| CA-002-05 | Synthetic Git states, unusual paths, detached head and credential redaction tested | Accepted by architecture |
| CA-002-06 | Storage collision, journaled history/pointer/Markdown failures, recovery, pointer consistency, valid history/orphan classification, dirty context files, traversal and symlink tested | Accepted by architecture |
| CA-002-07 | New-process restore passes and does not mutate Git/files | Accepted by architecture |
| CA-002-08 | Historical/expired handoffs do not block a newer checkpoint; historic selection reports selected artifact and actual current pointer separately | Accepted by architecture |
| CA-002-09 | Second-process handoff validation, content mutation, dual-scope and expiry rejection cases pass | Accepted by architecture |
| CA-002-10 | 54 tests pass; synthetic squash test passed; on real main, checkpoint `chk-f166d888d6db` has a valid pointer digest, restore `READY`, context audit `READY`, no issues and a clean tree | Post-merge continuity condition satisfied; final closure evidence recorded |

Architectural acceptance was 95% for H-01..H-06 and CA-002-01..CA-002-09 on the audited feature commit. The synthetic squash continuity scenario passed before the real merge. After PR #3 merged, the prior feature checkpoint correctly classified `STALE` (`COMMIT_NOT_ANCESTOR`); no ancestry rule was relaxed. A new main checkpoint `chk-f166d888d6db` returned restore `READY` and context audit `READY`, with a verified pointer digest, no issues and clean working tree. Its future-validation work is recorded under `pending`, not `non_persisted_information`. Cross-conversation ChatGPT recovery and Codex/Claude empirical parity remain independent validations for later phases and are not claimed complete.

## Data and persistence decisions

- `.specforge/context/checkpoints/<checkpoint-id>.json` stores immutable checkpoint records; `.specforge/context/current.json` is a small validated pointer; `.specforge/context/handoffs/<handoff-id>.json` stores immutable handoffs; `.specforge/context/operations/` records interrupted checkpoint-save phases for audit.
- The structured checkpoint is authoritative. `docs/operations/checkpoint.md` is generated from the current structured checkpoint; do not edit it independently after migration.
- A checkpoint stores the context/source commit and its own generated ID/revision. It never stores the Git commit ID that contains itself. The CLI derives the containing commit by looking up the artifact path in local Git history after a commit. It separately reports the checkpoint artifact's working-tree state and locally-known remote tracking refs; it does not claim a fresh remote verification without a network query.
- Migration records the existing Markdown checkpoint's source commit/blob ID and summarizes its current accepted decisions, restrictions, pending work and next activity through references. Git history preserves the original document. Do not copy canonical documents or conversation transcripts into the JSON record.
- Pointer update follows an immutable checkpoint write. If pointer update fails, retain the previous pointer and report the newly written history file as an unreferenced partial result. Never claim success for both steps.
- Atomicity is promised per file only where the platform supports same-filesystem replace. No universal atomic multi-file transaction is claimed. A lock conflict or uncertain filesystem state returns a recoverable error; no automatic cleanup of user files.

## Dependency and test policy

Prefer standard library for CLI, JSON, UTC timestamps, hashing, filesystem and subprocess. Use `jsonschema==4.26.0` only if required for Draft 2020-12 validation; use no format extras unless a schema format requires them. Pin and record the complete environment actually installed. The selected build backend is a build-time tool only and must be minimal and justified by PEP 517/660 local installation. Never add test frameworks, runtime services or unneeded extras. All tests use synthetic temporary repositories/files and cost USD 0. No Actions workflow is created.

The first real checkpoint is created through the CLI only after synthetic tests pass. Before generating the Markdown replacement, compare the structured migration summary with the current committed Sprint 001 checkpoint and preserve the source blob reference. The working checkpoint may truthfully say its file is saved locally; Git Inspector derives whether it is committed and which commit contains it after the commit. Do not amend this self-referential SHA into the checkpoint.

## Risks and mitigations

| Risk | Mitigation / evidence |
|---|---|
| Git porcelain output parsed incorrectly across filenames | Use NUL-delimited porcelain v2; tests include spaces, tabs/newlines and non-ASCII paths. Do not parse diffs for status. |
| Remote URL contains credentials | Normalize/redact username, password, query and fragment before returning repository identity; test secret-like remotes. |
| Symlink/traversal or concurrent filesystem changes escape root | Resolve and validate root/parents, reject absolute/drive/UNC/traversal paths and symlinks in controlled paths, use exclusive lock and same-directory temp/replace, recheck before pointer update; test POSIX symlink and document platform limits. |
| Current pointer changes mid-write or storage is interrupted | Compare expected pointer digest under lock; write immutable checkpoint first and atomically replace pointer; preserve prior pointer on failure. |
| Markdown and JSON become divergent sources | JSON is canonical and Markdown is rendered; tests compare rendered output and the migration records source blob. |
| Checkpoint embeds its own commit SHA | Store source/context commit only; derive containing commit through Git history after commit. |
| Restore mistakes dirty files for saved context | Report dirty paths/status and mark unresolved work as not recoverable from checkpoint; never mutate working tree. |
| New-session/agent portability is overclaimed | Generic sender/recipient fields; test process isolation locally; claim no empirical Codex/Claude parity until Sprint 006. |

Budget: additional spend USD 0. Exclusions: Sprint 003 readiness engine, discovery, remote memory, embeddings, MCP, server/database, Docker, workflow, hooks, autonomous orchestration, dashboard, public distribution and Numera MX development.
