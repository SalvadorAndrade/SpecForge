# Sprint 006 — Empirical continuity procedures

**State:** procedures and a local Codex→Codex fallback fixture are prepared. A test is complete only when an independent real session on the named surface executes and records it. The existing Codex→Claude producer evidence is preserved unchanged; its receiver phase has not run.

## Shared fixture and evidence rules

Prepare a temporary local Git repository with a single small task: add a `message.txt` file containing a fixed synthetic string, then verify the expected content. Record a synthetic project ID, authorized task/paths, fixed acceptance criteria, branch and starting commit. Do not publish the temporary repository. Use the existing Context Engine commands and JSON seed contracts; do not copy full conversations into evidence.

Each direction records logical actor, agent, exact surface, version observed or `UNKNOWN`, date, repository identity (`local temporary`), branch, commit, checkpoint/handoff IDs, commands, reference and hash results, next action, limitations, and status (`executed`, `verified`, `reported`, `pending`). No checkpoint/handoff grants permission. The receiving session must stop if the branch/task or next action cannot be reconciled.

## Test A — Codex to Claude Code

1. In a real Codex CLI session, confirm the task and write the exact task boundary to the temporary repository.
2. Make only the partial authorized change (create the file but do not finish any additional work). Run the fixture's deterministic assertion and record its actual result.
3. Commit only the fixture evidence/code allowed by the task; create a Context Engine checkpoint and neutral handoff on the feature branch. Record a source commit after the exclusive feature commit.
4. End the Codex session. Open a separate real Claude Code session in the same temporary checkout. Do not copy the Codex transcript or prompt answers into Claude.
5. Ask Claude to recover via `AGENTS.md`, CACCP, `specforge restore --json`, `specforge context-audit --json`, and `specforge handoff show <id> --json`. Require branch, commit, hashes, completed/remaining work, restrictions and next action in its result.
6. Only if recovery is coherent and scope is intact, let Claude finish the single remaining authorized verification step. Do not configure MCP, install a skill, login or publish.
7. Preserve command output and resulting commit IDs; independently inspect the Git diff. Record empirical pass/fail, not a model's self-report alone.

## Test B — Claude Code to Codex

Repeat the same synthetic task in a fresh temporary checkout. Claude Code performs the partial change and writes checkpoint/handoff. End that session. A distinct Codex CLI session recovers only from repository artifacts, runs the same validation commands, independently checks hashes/branch/HEAD, and performs only the remaining task step. Record the same evidence fields as Test A. No autonomous launch of the receiving agent is permitted.

## Test C — a new ChatGPT conversation

1. The Product Owner opens a new ChatGPT conversation after this delivery and enables only authorized GitHub read access to the private SpecForge repository.
2. Provide the repository name and instruct the new conversation to follow CACCP and this procedure. Do not paste the old conversation, checkpoint contents, or expected answers.
3. The new conversation independently locates the authorized branch/PR and reads the current pointer, checkpoint, handoff and linked files from GitHub. It reports digest verification capabilities and any checks unavailable in its connector.
4. The new conversation returns project, branch, HEAD, sprint/task, decisions, evidence states, restrictions, blockers and next authorized action. The test is read-only; the PO compares against the repository state after the report.

Codex cannot execute or certify Test C from its own session. The PO must record the new conversation date and outcome in the delivery evidence; do not upload private transcript content.

## Test D — two independent Codex sessions (availability fallback)

This fallback checks recovery between independent sessions of the same agent. It can provide evidence for generic session continuity and native Codex skill discovery, but it cannot prove Codex/Claude interoperability or replace Tests A/B.

1. Use the separate local fixture prepared for this purpose; do not reuse or edit the original Test A repository or its producer records. Keep the fixture local and without a remote.
2. In the producer session, follow that fixture's `AGENTS.md`, complete only its producer step, run its fixed assertion, record the actual surface/version limits, and commit the producer artifact before creating a Context Engine checkpoint and handoff.
3. End the producer session. The Product Owner opens a distinct Codex session with the synthetic fixture as its active project/workspace. Do not provide the earlier conversation, transcript, or copied expected answers.
4. Before manually opening the projected skill file, ask the Codex host to discover/invoke `specforge-restore` through the native skill mechanism available in that session. Record the host observation and, if the host does not expose the project skill, record `NOT_OBSERVED` or `UNKNOWN`. A file listing or manual read is not native discovery.
5. Recover through `AGENTS.md` and CACCP. Verify repository identity, branch, HEAD, checkpoint pointer and digest, linked-reference hashes, Context Engine restore/audit, and the active handoff. Confirm scope and that the handoff grants no permissions.
6. Only if all recovery and scope checks pass, complete the single receiver-reserved synthetic action and record the actual result, observed Codex surface/version, skill discovery state, and limitations in the fixture. Do not edit producer or historical context records.
7. Preserve the result for review. Do not publish the fixture or claim that same-agent continuity demonstrates cross-provider compatibility. The receiver must not launch another agent.

The detailed path and exact reserved action are recorded in the local fixture's receiver instructions and in the current Context Engine checkpoint; the fixture is intentionally not published as a SpecForge project artifact.

### Test D producer phase — executed 2026-11-28

Local fixture: `/tmp/specforge-ac003-codex-to-codex`, branch `feature/codex-session-pair`, final producer/context HEAD `2ecca9c1b59299e3f652e67b0676f6ca620792c4`. Synthetic `main` remains `39aed0a88f3818b0a27aa1d7939d0bebca5b421a`; the feature HEAD is not an ancestor of it. The repository has no remote and the working tree is clean.

The active producer was Codex Desktop with surface version `UNKNOWN`; the separate `codex --version` probe returned `codex-cli 0.159.3`. Using the existing Python 3.12.13 environment, the producer wrote and verified exactly 17 bytes in `result.txt`, SHA-256 `9eb0ed9413cd656394069cb3eae40309f9df007610bd97a78a02ed786ce2456e`.

Context Engine results after persistence: restore `READY`; context audit `READY`; handoff `VALID`; all 16 checkpoint reference hashes match; pointer and source-checkpoint digests match; handoff `allowed_operations` is empty and `permission_grant` is false. Current local artifacts are checkpoint `chk-41afe12a579d` (SHA-256 `dd80f78b86e3910824b4a9c41c583d5fe163380957161b9e708a8087e35a39bf`) and handoff `hof-3ba2eb80f6cb` (file SHA-256 `011d340cded1193bf21c25c350f0935c7c55c79c0384f03fcda65e9c08602a65`). The projected Codex skill matches the canonical `specforge-restore` content by SHA-256 `cf7d60b9ffecfa873972e666cc2de578c7433ae56e9dcfa2daee94794cec7049`; host-native discovery is not yet tested.

At producer checkpoint time the receiver session, native skill discovery and receiver action were `PENDING`. That snapshot is retained as historical evidence and is superseded by the receiver report and artifact inspection below. No claim about Codex/Claude compatibility follows from either Test D phase.

## Availability and evidence adjustment — 2026-11-28

The Product Owner reports that no authorized Claude Code account/session is available after the end of a prior employment relationship, and no additional subscription will be purchased. No employer account may be used. This report is recorded as **reported**, not independently verified. The version-only `claude --version` probe does not establish account access or session availability.

* Test A: Codex producer phase was executed and persisted in the isolated fixture at `/tmp/specforge-ac003-test-a`; its original producer evidence remains unchanged. The independent Claude receiver and native Claude skill-discovery phase are `DEFERRED_UNAVAILABLE`.
* Test B: Claude producer and Codex receiver are `DEFERRED_UNAVAILABLE` while no authorized Claude session is available. No part of B is recorded as passed.
* Test C: the Product Owner reports a favorable result on 2026-11-28. The architect accepted AC-002 for the functional scope of independent conversation recovery, subject to the reported limitation in independent cryptographic verification. This Codex session did not repeat Test C or independently verify that report.
* Test D: at this availability-update point only the producer phase had run. The subsequent receiver result is recorded in the final evidence section below.

DC-036 and the revised CA-006-03/CA-006-08 are now formally approved by the Product Owner and recorded in the [decision record](../architecture/proposals/dc-036-empirical-validation-availability.md). Only those two criteria changed; their weights remain the original 10%. No unavailable Claude phase is marked PASS.

## Current availability

On 2026-11-28, `codex --version` reported Codex CLI `0.159.3` and `claude --version` reported Claude Code `2.1.312`. These low-impact probes did not start inference or login and do not establish account access, quota, authentication, model capability, or native skill discovery. The Product Owner reports that no authorized Claude Code account/session is available; Tests A's Claude receiver and B are `DEFERRED_UNAVAILABLE`, never PASS. Test C is `EXECUTED_WITH_LIMITATIONS` as reported by the PO and accepted for AC-002's functional scope by the architect. Test D receiver results are summarized below; exact receiver surface/version remain `UNKNOWN`.

## Final empirical evidence consolidation — 2026-11-28

The Product Owner reports that the independent Codex receiver completed Test D and the architect accepted it for same-agent continuity under the revised CA-006-08 scope, subject to documentary verification. This section records the source report separately from the direct checks made by the current implementer. The portable structured evidence is [sprint-006-test-d-codex-to-codex.json](evidence/sprint-006-test-d-codex-to-codex.json). The synthetic repository remains local and unpublished.

| Test | Consolidated state | Evidence boundary |
|---|---|---|
| A — Codex → Claude Code | Producer phase executed; receiver `DEFERRED_UNAVAILABLE` | Original producer fixture and history were preserved. The prior producer assertion is 37 bytes with SHA-256 `71a702d78b373e3e290de701340571f4c9bbf931d61abea9ecb5e6d32195173d`; a local read found the fixture clean at the previously recorded HEAD. No Claude receiver or discovery was run. |
| B — Claude Code → Codex | `DEFERRED_UNAVAILABLE` | Product Owner reports no authorized Claude account/session and no new subscription. No B phase is PASS. |
| C — New ChatGPT conversation | `EXECUTED_WITH_LIMITATIONS`; AC-002 accepted for its functional scope | The Product Owner reports execution on 2026-11-28. The independent actor recovered the repository, authorized branch and PR #7, HEAD `3360a4abd7f2227f5dea2d3473dafaa3759a8dbf`, checkpoint `chk-6e857a244f17`, handoff `hof-eddc61721a19`, decisions, restrictions, state, next activity and context-commit ancestry. The architect accepted AC-002 for this functional scope. The actor did not independently recalculate every hash, run Context Engine locally, inspect the local working tree or rerun the suite. This implementer did not repeat Test C. |
| D — Independent Codex → Codex sessions | Receiver result `PASS` reported and accepted for amended CA-006-08 scope; artifacts verified locally | The receiver artifact reports catalog discovery of `specforge-restore` before manual reading. This implementer did not observe the receiver session/catalog; activation is not demonstrated and exact surface/version are `UNKNOWN`. Direct artifact checks are detailed below. Test D demonstrates same-agent continuity only; AC-003 remains partial. |

### Direct inspection of Test D artifacts

The local fixture is on `feature/codex-session-pair`, HEAD `2ecca9c1b59299e3f652e67b0676f6ca620792c4`; producer context commit `847e13466f88cb2aeff24f30c5282de0f36654a5` is an ancestor. Synthetic `main` is `39aed0a88f3818b0a27aa1d7939d0bebca5b421a`, and the feature HEAD is not its ancestor. No Git remote is configured.

The receiver reported that it modified only `result.txt` and created `evidence/codex-receiver.json`, without a commit or remote operation. Direct inspection now confirms precisely those two worktree changes. `result.txt` contains exactly `producer=alpha-7\nreceiver=beta-9\n`, 33 bytes, SHA-256 `a7dd5a25b783f1e1577f528ac9ca973e549da5549923666273cf337387e937c5`. The producer commit still contains exactly `producer=alpha-7\n` (17 bytes; SHA-256 `9eb0ed9413cd656394069cb3eae40309f9df007610bd97a78a02ed786ce2456e`). The receiver JSON SHA-256 is `44d7538d7050129b94b01d33778caa77a27a04bafe73d04e89c97c8d4a11201f`; the producer evidence JSON SHA-256 is `d496769a8a823cd42de043e937f6e3167730f7592274e42711e41b46bf68fd49`.

Historical checkpoint `chk-41afe12a579d` is unchanged (SHA-256 `dd80f78b86e3910824b4a9c41c583d5fe163380957161b9e708a8087e35a39bf`) and its pointer digest matches. All sixteen references match the committed producer/context HEAD; fifteen of sixteen still match the current working tree because `result.txt` now includes the expected receiver line. Handoff `hof-3ba2eb80f6cb` is unchanged (file SHA-256 `011d340cded1193bf21c25c350f0935c7c55c79c0384f03fcda65e9c08602a65`; canonical digest `21db20b3812cbb78b3a2731ed64454d7f630cd3df20f700bd1b34b3748e9c9dd`), points to that checkpoint and has empty `allowed_operations`. The receiver artifact reports `permission_grant: false`; the handoff itself has no positive grant field.

The receiver artifact reports pre-action `restore READY`, `context-audit READY`, `handoff VALID`, empty `allowed_operations`, and `permission_grant: false`. The current implementer did not observe that pre-action session. After the receiver's uncommitted change, this implementer ran the same read-only checks and observed `restore STALE`, `context-audit STALE`, and `handoff BLOCKED` because `result.txt` no longer matches the historical producer reference and the receiver work is unpersisted. These current statuses preserve Context Engine's invalidation behavior; the synthetic history was not edited or repaired.
