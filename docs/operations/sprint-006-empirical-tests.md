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

The receiver session, native skill discovery and receiver action remain `PENDING`. No claim about Codex/Claude compatibility or acceptance is made from this producer phase.

## Availability and evidence adjustment — 2026-11-28

The Product Owner reports that no authorized Claude Code account/session is available after the end of a prior employment relationship, and no additional subscription will be purchased. No employer account may be used. This report is recorded as **reported**, not independently verified. The version-only `claude --version` probe does not establish account access or session availability.

* Test A: Codex producer phase was executed and persisted in the isolated fixture at `/tmp/specforge-ac003-test-a`; its original producer evidence remains unchanged. The independent Claude receiver and native Claude skill-discovery phase are `DEFERRED_UNAVAILABLE`.
* Test B: Claude producer and Codex receiver are `DEFERRED_UNAVAILABLE` while no authorized Claude session is available. No part of B is recorded as passed.
* Test C: the Product Owner reports a favorable result on 2026-11-28. The architect accepted AC-002 for the functional scope of independent conversation recovery, subject to the reported limitation in independent cryptographic verification. This Codex session did not repeat Test C or independently verify that report.
* Test D: the producer phase of the local, separate Codex→Codex scenario has been executed and Context Engine artifacts validate as listed above; the receiving session and native skill discovery remain pending. A favorable D result would demonstrate same-agent session continuity only.

The proposed availability policy and proposed CA-006-03 / CA-006-08 wording are recorded separately in [the DC-036 proposal](../architecture/proposals/dc-036-empirical-validation-availability.md). DC-036 and the criteria adjustments remain unapproved; the original Sprint 006 acceptance criteria remain in force until the Product Owner approves a formal change. No criterion is marked PASS because a required session has not run.

## Current availability

On 2026-11-28, `codex --version` reported Codex CLI `0.159.3` and `claude --version` reported Claude Code `2.1.312`. These low-impact probes did not start inference or login. The Product Owner now reports that no authorized Claude Code account/session is available; the Claude-dependent phases of Tests A and B are `DEFERRED_UNAVAILABLE`, not passed. Test C has a Product Owner-reported favorable result with a cryptographic-verification limitation and architectural acceptance of AC-002 for its functional scope. Test D's independent receiving session is pending. The executable probes do not establish account access, quota, authentication, model capability, or actual native skill discovery.
