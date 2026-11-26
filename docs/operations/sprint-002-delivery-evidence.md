# Sprint 002 — Delivery evidence addendum

Status: implementation evidence is complete and prepared for independent architecture review. Sprint 002 remains active, is not closed, and Sprint 003 has not started. This addendum records final delivery checks after the implementation progress snapshot in the [Sprint 002 plan](../planning/sprints/sprint-002.md); it does not change the approved task weights or claim independent acceptance.

## Readiness and scope

- Manual Sprint 002 readiness passed before implementation in [readiness-sprint-002.md](readiness-sprint-002.md). Global `framework.yaml` readiness remains `implementation: blocked`.
- DC-001..DC-014 and CF-001..CF-019 remain the recovered approved baseline. The implementation applies DC-011..DC-014; it does not alter DC-001..DC-010.
- Additional spend: USD 0. No merge, Sprint 003, public distribution, workflows, services, infrastructure, MCP, remote memory or provider-specific integration.
- The authorized branch is `feature/sprint-002-context-engine`. The initial published Draft PR is [#3](https://github.com/SalvadorAndrade/SpecForge/pull/3), targeting `main`. It was verified open, draft and unmerged; GitHub reported `mergeable: true` after recalculation. Subsequent evidence commits update the PR head. Mergeability is a platform snapshot, not merge authorization.

## Task and acceptance evidence

“Implementation evidence” below records local implementation and validation only. All independent acceptance remains pending the architect; the Product Owner retains Sprint 002 closure authority.

| Task | Weight | Local implementation evidence | Independent acceptance |
|---|---:|---|---|
| S002-01 | 5% | Python 3.12.13 package, editable isolated installation, import and module entry point verified. | Pending |
| S002-02 | 5% | Required CLI commands, help/version, JSON/human output and stable error cases implemented and tested. | Pending |
| S002-03 | 10% | Versioned checkpoint schema, fixtures, format checking and non-self-referential commit model verified. | Pending |
| S002-04 | 10% | Agent-neutral handoff schema/fixtures; integrity, source and scope checks; no permission grant. | Pending |
| S002-05 | 15% | Read-only Git Inspector uses explicit argument vectors, timeouts, NUL-delimited status and sanitized repository identity. | Pending |
| S002-06 | 15% | Immutable checkpoint history, digest pointer, confined writes, lock/collision handling and per-file atomic replacement where supported. | Pending |
| S002-07 | 15% | Read-only restore verified in a separate process; it distinguishes unsaved work and never rolls back files. | Pending |
| S002-08 | 10% | Deterministic audit covers invalid/stale/incomplete evidence; relevant and unrelated change scenarios tested. | Pending |
| S002-09 | 10% | Handoff create/read and separate-process validation implemented; scope and authorization are not expanded. | Pending |
| S002-10 | 5% | 45 local tests pass; real SpecForge checkpoint and handoff were created, committed and read; generated Markdown is canonical-view output. | Pending |

| Criterion | Local evidence | Independent acceptance |
|---|---|---|
| CA-002-01 | Python 3.12.13 isolated editable install and `python -m specforge` verified. | Pending |
| CA-002-02 | CLI valid/invalid cases and structured output covered by tests. | Pending |
| CA-002-03 | Schema/meta-schema, valid/invalid fixtures and distinct context/persisted/container revisions verified. | Pending |
| CA-002-04 | Schema/fixtures and digest/scope non-expansion verified. | Pending |
| CA-002-05 | Synthetic Git branch, staged/unstaged/untracked, rename, detached, ancestry and credential-redaction tests pass. | Pending |
| CA-002-06 | Collision, traversal, symlink, pointer failure, lock conflict, corruption and partial-write behavior tested. | Pending |
| CA-002-07 | New-process restore passes; final current checkpoint restore returned `READY` with a clean tree. | Pending |
| CA-002-08 | Corrupt/stale/incomplete and unrelated-change scenarios covered by tests; current audit returned `READY`. | Pending |
| CA-002-09 | Real handoff read in a separate CLI process returned `VALID`, with `permission_grant: false`; independent-process test passes. | Pending |
| CA-002-10 | 45 passed, 0 failed, 0 skipped; real checkpoint/handoff, migration, generated Markdown, link scan, secret/path scan and `git diff --check` evidence recorded. | Pending |

The first live checkpoint is `chk-b94e2ae17373`; the current checkpoint before this addendum was `chk-149b7927e885`, context commit `8cb37929a3f884ad7ad8825c36ac966b303bd548`. The current handoff at the same point was `hof-5a408cd43007`. The current pointer and rendered Markdown are committed; `specforge restore --json` and `specforge context-audit --json` returned `READY`, and Git was clean. The checkpoint containing commit is derived from Git rather than embedded into the checkpoint.

## Validation and dependencies

- `python -m unittest discover -s tests -v`: 45 passed, 0 failed, 0 skipped.
- `python -m compileall -q src/specforge`: passed.
- Checkpoint and handoff schemas validated against Draft 2020-12 meta-schema; valid and invalid fixtures and explicit format checking passed.
- Editable install was isolated; direct validator: `jsonschema==4.26.0`. Recorded transitive versions: `attrs==26.1.0`, `jsonschema-specifications==2025.9.1`, `referencing==0.37.0`, `rpds-py==2026.9.1`, `typing_extensions==4.16.0`; build backend: `setuptools==84.2.1`. The complete pin set and provenance notes are in [dependencies-sprint-002.md](dependencies-sprint-002.md) and [requirements-lock.txt](../../requirements-lock.txt).
- Relative Markdown links resolve. Repository scan found no credential-pattern matches or personal absolute paths. `git diff --check` passes.
- Restore and audit after committing the checkpoint artifacts reported status `READY`, clean working tree, valid pointer, no issues, and a locally derived containing commit. `remote_verified` is false because the inspector does not query the network.

## Limits and pending work

- Cross-conversation ChatGPT recovery has not been demonstrated; no conversation history is persisted.
- Codex/Claude empirical parity remains for Sprint 006.
- Windows junction behavior and crash guarantees of other filesystems were not tested. Atomicity is per file only; there is no universal multi-file transaction.
- The architect must independently review the Draft PR and return findings. The Product Owner may then decide whether to authorize a later closure action. Do not merge or start Sprint 003.
