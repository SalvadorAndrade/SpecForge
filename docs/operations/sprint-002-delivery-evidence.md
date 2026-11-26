# Sprint 002 — Delivery evidence addendum

Status: the initial implementation remains under independent review; remediation for H-01..H-06 has been implemented and validated locally. Sprint 002 remains active, is not closed, and Sprint 003 has not started. This addendum records delivery checks after the implementation progress snapshot in the [Sprint 002 plan](../planning/sprints/sprint-002.md); it does not change the approved task weights or claim independent acceptance.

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
| S002-04 | 10% | Agent-neutral handoff schema v1.1 and fixtures; canonical-content digest, source and dual-scope checks, expiry enforcement; v1.0 identified as unverified legacy; no permission grant. | Pending |
| S002-05 | 15% | Read-only Git Inspector uses explicit argument vectors, timeouts, NUL-delimited status and sanitized repository identity. | Pending |
| S002-06 | 15% | Immutable checkpoint history, digest pointer, write-ahead operation journal, confined writes, lock/collision handling and per-file atomic replacement where supported. | Pending |
| S002-07 | 15% | Read-only restore verified in a separate process; it distinguishes unsaved work and never rolls back files. | Pending |
| S002-08 | 10% | Deterministic audit separates current checkpoint, active handoffs, historical handoffs, selected artifact validity, actual pointer validity, valid checkpoint history and incomplete persistence. | Pending |
| S002-09 | 10% | Handoff create/read and separate-process validation implemented; content digest, both scope levels, operation expiry and authorization-reference provenance are checked; no permissions are expanded. | Pending |
| S002-10 | 5% | 54 local tests pass, including the original 45 plus nine new review regressions; real SpecForge checkpoint/handoff and generated Markdown evidence retained. | Pending |

| Criterion | Local evidence | Independent acceptance |
|---|---|---|
| CA-002-01 | Python 3.12.13 isolated editable install and `python -m specforge` verified. | Pending |
| CA-002-02 | CLI valid/invalid cases and structured output covered by tests. | Pending |
| CA-002-03 | Schema/meta-schema, valid/invalid fixtures and distinct context/persisted/container revisions verified. | Pending |
| CA-002-04 | v1.1 schema/fixture and digest, source, dual-scope and operation-expiry regressions verified; v1.0 is parseable but explicitly unverified. | Pending |
| CA-002-05 | Synthetic Git branch, staged/unstaged/untracked, rename, detached, ancestry and credential-redaction tests pass. | Pending |
| CA-002-06 | Collision, traversal, symlink, lock, corruption, history/pointer/Markdown failure, recovery, journal and valid-history-vs-orphan classification tested. | Pending |
| CA-002-07 | New-process restore passes; final current checkpoint restore returned `READY` with a clean tree. | Pending |
| CA-002-08 | Expired/old-context handoffs, historical checkpoint selection and current pointer validity are distinguished; unrelated changes remain non-staling. | Pending |
| CA-002-09 | Separate-process handoff read returns `VALID`, `permission_grant: false`; tamper, scope, expiry and stale-source rejection cases pass. | Pending |
| CA-002-10 | 54 passed, 0 failed, 0 skipped; includes original 45 plus nine regressions; final remediation checkpoint/handoff are committed and restore, audit, link, secret/path and diff checks pass. | Pending |

## Architectural review remediation evidence

| Finding | Resolution and local evidence | Status |
|---|---|---|
| H-01 | `audit.py` separates active, historical and unclassified handoffs. `test_expired_previous_context_handoffs_are_historical_and_do_not_block_current_checkpoint` verifies an expired handoff does not block even when its source is current; after advancing the checkpoint, both the old valid and expired handoffs remain in history without affecting current classification. | Implemented; independent acceptance pending |
| H-02 | `store.py` requires every declared operation to fit both checkpoint and handoff scopes and enforces operation `valid_until` during creation and read. `test_operation_must_be_inside_both_checkpoint_and_handoff_scope` and `test_individual_operation_expiry_is_checked_during_creation_and_read` cover negative cases. | Implemented; independent acceptance pending |
| H-03 | Handoff v1.1 schema requires a SHA-256 digest over canonical content excluding `integrity`; new handoffs are sealed before immutable storage, and edits without a refreshed digest fail. `test_handoff_content_mutation_without_updated_digest_is_detected` covers direct read and audit; `test_legacy_handoff_is_readable_but_reported_unverified` confirms v1.0 compatibility without a false integrity claim. Docs distinguish integrity, immutability, authenticity and authorization. | Implemented; independent acceptance pending |
| H-04 | Audit reports selected artifact validity, pointer match, pointer-digest verification and actual current-pointer integrity separately. `test_historical_checkpoint_selection_reports_selected_and_current_pointer_separately` and `test_historical_selection_does_not_hide_invalid_current_pointer` cover valid and corrupt pointer cases. | Implemented; independent acceptance pending |
| H-05 | `prepare_checkpoint()` records all Git changes observed before the save, including `.specforge/context/` paths. `test_preexisting_context_store_changes_are_captured_but_new_checkpoint_outputs_are_not` verifies prior files are included and outputs from the current operation are not. | Implemented; independent acceptance pending |
| H-06 | Checkpoint writes leave a phase journal on partial failure. Audit distinguishes legitimate history, incomplete orphan, absent history and pointer-written journal residue. `test_pointer_failure_preserves_previous_current_and_reports_partial_history`, `test_history_write_failure_is_journaled_without_claiming_orphan_artifact`, `test_completed_noncurrent_checkpoint_is_legitimate_history_not_orphaned` and `test_markdown_failure_is_reported_after_canonical_pointer_update` cover failure and recovery states. | Implemented; independent acceptance pending |

Handoff v1.1 is the only contract version used for new writes. v1.0 remains parseable for historical artifacts but has no integrity proof and is not considered a verified active handoff. The digest detects content mismatch; it does not authenticate the sender or authorize listed operations. No format or API claim grants platform permissions.

Before this remediation, the latest live checkpoint was `chk-149b7927e885` and handoff `hof-5a408cd43007`; their context commit was `8cb37929a3f884ad7ad8825c36ac966b303bd548`. Those IDs are historical evidence for the initial PR state. The final remediation checkpoint and v1.1 handoff are persisted separately under `.specforge/context/`; resolve their identifiers from `current.json` and the handoff inventory. The checkpoint containing commit is derived from Git rather than embedded into the checkpoint.

## Validation and dependencies

- Initial implementation baseline: 45 passed, 0 failed, 0 skipped. Post-remediation `python -m unittest discover -s tests -v`: 54 passed, 0 failed, 0 skipped; all original 45 remain, with nine new regressions.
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
