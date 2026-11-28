# Sprint 006 — Empirical continuity procedures

**State:** procedures prepared; no Claude session or new ChatGPT conversation has been started by Codex. All demonstrations use a synthetic temporary repository and must exclude personal/employer data. A test is complete only when a real session on the named surface executes and records it.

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

## Current availability

On 2026-11-28, `codex --version` reported Codex CLI `0.159.3` and `claude --version` reported Claude Code `2.1.312`. These low-impact probes did not start inference or login. A Claude account/session is not known to be available, and no separate ChatGPT conversation is active for this test. Therefore A, B and C remain `PENDING` until the participants execute them.
