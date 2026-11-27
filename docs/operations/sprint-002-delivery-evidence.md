# Sprint 002 — Delivery evidence addendum

Status: the second independent architecture review accepted H-01..H-06 and CA-002-01..CA-002-09 with 95% weighted acceptance against `56f4830be7d546c842f8487aaf86eaaeaca91605`. The Product Owner authorized squash merge and closure; PR #3 merged at `5d2100105e3fff935790dcfd3863bad411372e87`. CA-002-10's post-merge continuity condition passed, so Sprint 002 is closed. At that closure point, Sprint 003 had not started; its later authorization and current state are documented in the Sprint 003 plan. Global implementation readiness remains blocked. This addendum separates pre-merge acceptance from the effective closure evidence below.

## Readiness and scope

- Manual Sprint 002 readiness passed before implementation in [readiness-sprint-002.md](readiness-sprint-002.md). Global `framework.yaml` readiness remains `implementation: blocked`.
- DC-001..DC-014 and CF-001..CF-019 remain the recovered approved baseline. The implementation applies DC-011..DC-014; it does not alter DC-001..DC-010.
- Additional spend: USD 0. Sprint 003, public distribution, workflows, services, infrastructure, MCP, remote memory and provider-specific integration remain out of scope.
- The authorized branch was `feature/sprint-002-context-engine`. PR [#3](https://github.com/SalvadorAndrade/SpecForge/pull/3) targeted `main`, was verified open, Draft and mergeable at audited HEAD plus the acceptance-record documentation commit, then marked Ready for Review and squash-merged with the expected HEAD `007fb91ec7b2eae27b2b0e5d02f996ab2ad07946`.

## Task and acceptance evidence

“Implementation evidence” records local implementation and validation. Architectural acceptance below reflects the second independent review supplied by the Product Owner; effective sprint closure still requires successful post-merge continuity evidence.

| Task | Weight | Local implementation evidence | Independent acceptance |
|---|---:|---|---|
| S002-01 | 5% | Python 3.12.13 package, editable isolated installation, import and module entry point verified. | Accepted by architecture |
| S002-02 | 5% | Required CLI commands, help/version, JSON/human output and stable error cases implemented and tested. | Accepted by architecture |
| S002-03 | 10% | Versioned checkpoint schema, fixtures, format checking and non-self-referential commit model verified. | Accepted by architecture |
| S002-04 | 10% | Agent-neutral handoff schema v1.1 and fixtures; canonical-content digest, source and dual-scope checks, expiry enforcement; v1.0 identified as unverified legacy; no permission grant. | Accepted by architecture |
| S002-05 | 15% | Read-only Git Inspector uses explicit argument vectors, timeouts, NUL-delimited status and sanitized repository identity. | Accepted by architecture |
| S002-06 | 15% | Immutable checkpoint history, digest pointer, write-ahead operation journal, confined writes, lock/collision handling and per-file atomic replacement where supported. | Accepted by architecture |
| S002-07 | 15% | Read-only restore verified in a separate process; it distinguishes unsaved work and never rolls back files. | Accepted by architecture |
| S002-08 | 10% | Deterministic audit separates current checkpoint, active handoffs, historical handoffs, selected artifact validity, actual pointer validity, valid checkpoint history and incomplete persistence. | Accepted by architecture |
| S002-09 | 10% | Handoff create/read and separate-process validation implemented; content digest, both scope levels, operation expiry and authorization-reference provenance are checked; no permissions are expanded. | Accepted by architecture |
| S002-10 | 5% | 54 local tests pass, including the original 45 plus nine new review regressions; synthetic and real main recovery verified. | Post-merge closure condition satisfied |

| Criterion | Local evidence | Independent acceptance |
|---|---|---|
| CA-002-01 | Python 3.12.13 isolated editable install and `python -m specforge` verified. | Accepted by architecture |
| CA-002-02 | CLI valid/invalid cases and structured output covered by tests. | Accepted by architecture |
| CA-002-03 | Schema/meta-schema, valid/invalid fixtures and distinct context/persisted/container revisions verified. | Accepted by architecture |
| CA-002-04 | v1.1 schema/fixture and digest, source, dual-scope and operation-expiry regressions verified; v1.0 is parseable but explicitly unverified. | Accepted by architecture |
| CA-002-05 | Synthetic Git branch, staged/unstaged/untracked, rename, detached, ancestry and credential-redaction tests pass. | Accepted by architecture |
| CA-002-06 | Collision, traversal, symlink, lock, corruption, history/pointer/Markdown failure, recovery, journal and valid-history-vs-orphan classification tested. | Accepted by architecture |
| CA-002-07 | New-process restore passes; final current checkpoint restore returned `READY` with a clean tree. | Accepted by architecture |
| CA-002-08 | Expired/old-context handoffs, historical checkpoint selection and current pointer validity are distinguished; unrelated changes remain non-staling. | Accepted by architecture |
| CA-002-09 | Separate-process handoff read returns `VALID`, `permission_grant: false`; tamper, scope, expiry and stale-source rejection cases pass. | Accepted by architecture |
| CA-002-10 | 54 passed, 0 failed, 0 skipped; synthetic squash continuity passed; real main checkpoint `chk-f166d888d6db` has a valid pointer digest, restore `READY`, context audit `READY`, no issues and a clean tree. | Post-merge continuity condition satisfied; Sprint 002 closure recorded |

## Architectural review remediation evidence

| Finding | Resolution and local evidence | Status |
|---|---|---|
| H-01 | `audit.py` separates active, historical and unclassified handoffs. `test_expired_previous_context_handoffs_are_historical_and_do_not_block_current_checkpoint` verifies an expired handoff does not block even when its source is current; after advancing the checkpoint, both the old valid and expired handoffs remain in history without affecting current classification. | Accepted by the second independent architecture review |
| H-02 | `store.py` requires every declared operation to fit both checkpoint and handoff scopes and enforces operation `valid_until` during creation and read. `test_operation_must_be_inside_both_checkpoint_and_handoff_scope` and `test_individual_operation_expiry_is_checked_during_creation_and_read` cover negative cases. | Accepted by the second independent architecture review |
| H-03 | Handoff v1.1 schema requires a SHA-256 digest over canonical content excluding `integrity`; new handoffs are sealed before immutable storage, and edits without a refreshed digest fail. `test_handoff_content_mutation_without_updated_digest_is_detected` covers direct read and audit; `test_legacy_handoff_is_readable_but_reported_unverified` confirms v1.0 compatibility without a false integrity claim. Docs distinguish integrity, immutability, authenticity and authorization. | Accepted by the second independent architecture review |
| H-04 | Audit reports selected artifact validity, pointer match, pointer-digest verification and actual current-pointer integrity separately. `test_historical_checkpoint_selection_reports_selected_and_current_pointer_separately` and `test_historical_selection_does_not_hide_invalid_current_pointer` cover valid and corrupt pointer cases. | Accepted by the second independent architecture review |
| H-05 | `prepare_checkpoint()` records all Git changes observed before the save, including `.specforge/context/` paths. `test_preexisting_context_store_changes_are_captured_but_new_checkpoint_outputs_are_not` verifies prior files are included and outputs from the current operation are not. | Accepted by the second independent architecture review |
| H-06 | Checkpoint writes leave a phase journal on partial failure. Audit distinguishes legitimate history, incomplete orphan, absent history and pointer-written journal residue. `test_pointer_failure_preserves_previous_current_and_reports_partial_history`, `test_history_write_failure_is_journaled_without_claiming_orphan_artifact`, `test_completed_noncurrent_checkpoint_is_legitimate_history_not_orphaned` and `test_markdown_failure_is_reported_after_canonical_pointer_update` cover failure and recovery states. | Accepted by the second independent architecture review |

Handoff v1.1 is the only contract version used for new writes. v1.0 remains parseable for historical artifacts but has no integrity proof and is not considered a verified active handoff. The digest detects content mismatch; it does not authenticate the sender or authorize listed operations. No format or API claim grants platform permissions.

Before this remediation, the latest live checkpoint was `chk-149b7927e885` and handoff `hof-5a408cd43007`; their context commit was `8cb37929a3f884ad7ad8825c36ac966b303bd548`. Those IDs are historical evidence for the initial PR state. The final remediation checkpoint and v1.1 handoff are persisted separately under `.specforge/context/`; resolve their identifiers from `current.json` and the handoff inventory. The checkpoint containing commit is derived from Git rather than embedded into the checkpoint.

## Independent review and pre-merge continuity evidence

The Product Owner reported that the second independent review of PR #3 accepted H-01..H-06 and architectural decisions DC-011..DC-014, with 95% weighted acceptance, against `56f4830be7d546c842f8487aaf86eaaeaca91605`. CA-002-01..CA-002-09 are accepted. At the pre-merge review point, CA-002-10 was conditional; its real post-merge checkpoint, pointer, restore and context-audit condition passed as recorded below. The six finding resolutions above remain unchanged by this acceptance record.

The authorized pre-merge synthetic scenario ran in a disposable temporary Git repository using the actual CLI, with no additional services or dependencies:

1. A checkpoint and v1.1 handoff were persisted and committed on `feature/synthetic-context` (feature commit `62e34d950f36e608f1e66e517206abadc79a34b9`).
2. `git merge --squash` brought the feature files onto synthetic `main` (squash commit `388698e2a5f8de93da11398a85a152dfddc1b1d9`). The prior branch checkpoint classified `STALE` with `COMMIT_NOT_ANCESTOR`; the ancestry rule was not changed.
3. A new checkpoint was created on synthetic `main` (`chk-1fe34b3d99e3`) with a new handoff (`hof-c404d5c19579`). Separate CLI processes returned restore `READY`, context audit `READY`, and handoff `VALID` with `permission_grant: false`; pointer digest verified.
4. The prior checkpoint and handoff remained byte-for-byte unchanged (SHA-256: `6f0d352f7a955833c793585aa3b6554bec11a0a27041d43910d987b82a76cf27` and `4c476149a97037278cebc9f1ccbb267f536a8cca9c9f91450f4b41fc1304aecb`). The new Markdown matched the JSON-rendered checkpoint, and the synthetic tree was clean. The temporary repository was removed after recording these results.

For the real PR's final feature artifacts, pre-merge immutability baselines are checkpoint `chk-c9eaac2f5ddd` SHA-256 `cb43bdfa3d2a6d07f0c946fd44b7afec9244f51c99b1d7bb4ca8bc6aba20049e` and handoff `hof-ba8d06e6c6ec` SHA-256 `c9e94481215216d92043be21649c7ba9b58d978f46e03701b5490e35e9e4da4a`.

## Post-merge continuity and effective closure

- GitHub merged PR #3 by squash at `5d2100105e3fff935790dcfd3863bad411372e87`. Local `main` fast-forwarded from `f284d94f6631d7ac660d4a6b1b9a3be9245a77e6` to that merge; HEAD and `origin/main` matched immediately after synchronization.
- Post-merge `python -m unittest discover -s tests -v`: 54 passed, 0 failed, 0 skipped.
- The feature checkpoint `chk-c9eaac2f5ddd` was `STALE` on `main` with `COMMIT_NOT_ANCESTOR`, as expected after squash. No Git ancestry rule was relaxed. The old handoff reports the feature/main branch mismatch; it remains preserved as history.
- The original checkpoint SHA-256 remained `cb43bdfa3d2a6d07f0c946fd44b7afec9244f51c99b1d7bb4ca8bc6aba20049e`; the original handoff SHA-256 remained `c9e94481215216d92043be21649c7ba9b58d978f46e03701b5490e35e9e4da4a`. Prior checkpoint and handoff artifacts remain unchanged and classified as historical; no orphaned artifacts or incomplete operations were reported.
- An initial transition checkpoint `chk-6847c3fbc85c` was retained unchanged as history after restore correctly returned `NEEDS_REVIEW` because its seed placed untested future work in `non_persisted_information`. A corrected checkpoint `chk-f166d888d6db` recorded those items as pending; after committing it, restore and `context-audit` both returned `READY`, with pointer digest valid, no issues, clean worktree and containing commit derived by Git.
- Global `framework.yaml` readiness remains `implementation: blocked`; Sprint 002 is closed and its implementation complete. At Sprint 002 closure, Sprint 003 awaited separate authorization. Current Sprint 003 status is maintained in its own plan. Additional spend: USD 0.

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
- The independent architectural acceptance, Product Owner's squash-merge authorization, successful post-merge continuity validation, and Sprint 002 closure are recorded above. At the time of Sprint 002 closure, Sprint 003 awaited separate planning and authorization; its later authorization and active state are recorded in the Sprint 003 plan and readiness assessment.
