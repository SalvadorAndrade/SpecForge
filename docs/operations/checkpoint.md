# Checkpoint — S006 context persisted

This file is generated from the structured checkpoint; JSON is authoritative.

## Identity and Git

- Checkpoint: `chk-c3e67e999114` (schema 1.0).
- Created (UTC): `2026-11-28T20:52:48Z`.
- Project: `specforge`; repository: `https://github.com/SalvadorAndrade/SpecForge.git`.
- Branch: `feature/sprint-006-agent-adapters-skills`; context commit: `0d32bc6a225d3500483f2d371c498f1bf0e2a0c4`.
- Working tree at capture: `clean`.
- Commit containing this checkpoint is derived from Git after the artifact is committed; it is not embedded here.
- Persistence: `local`; local revision `1`.

## Session and goal

- Session: `sprint-006-final-continuity`; role: `implementer`.
- Sprint/task: `S006` / `S006-10`.
- Objective: Record the committed and published Sprint 006 delivery for independent architectural review.

## Authorized scope and references

- Implement the Product Owner-approved Sprint 006 scope on feature/sprint-006-agent-adapters-skills.
- Commit and publish this branch and create/update Draft PR #7 toward main.
- Do not merge, close Sprint 006, plan or start Sprint 007, activate MCP, install agents or skills, or incur additional cost.
- Decisions: DC-029, DC-030, DC-031, DC-032, DC-033, DC-034, DC-035.
- Acceptance: AC-002, AC-003, AC-008.

## Evidence

- [passed/test] Full unittest suite passed: 235 tests, 0 failures, 0 skipped; compileall and all 33 Draft 2020-12 schema checks passed. (`docs/operations/sprint-006-delivery-evidence.md`)
- [passed/command] Codex and Claude project-scope projection audits matched 14/14 skills each; skills and MCP registries validated; synthetic fixtures A/B/C behaved as recorded. (`docs/operations/sprint-006-delivery-evidence.md`)
- [passed/artifact] Existing setuptools backend built a wheel without installing dependencies; packaged resources matched source files byte-for-byte; clean-environment install remains assigned to Sprint 007. (`docs/operations/sprint-006-delivery-evidence.md`)
- [passed/command] Draft PR #7 is open against main; commits 799f416bb39b543bd210cfb4a16b143d6f5395ec and 6255e269a8cbcd5f387bfd5739342744a8eea793 are published.
- [pending/artifact] Real Codex-to-Claude, Claude-to-Codex and independent new-ChatGPT continuity sessions have not been performed. (`docs/operations/sprint-006-empirical-tests.md`)

## Changes and unpersisted information

- `src/specforge/interop.py` — Added deterministic local agent, skills, projection and MCP operations.
- `src/specforge/cli.py` — Exposed agent, adapter, skills and MCP command families.
- `src/specforge/catalogs` — Added canonical agent capability, skills and inactive MCP catalogs.
- `skills/core` — Added fourteen canonical Core Agent Skills and hash-checked project-scope projections.
- `docs/operations/sprint-006-delivery-evidence.md` — Persisted implementation, validation, candidate, traceability and limitation evidence.
- `docs/planning/sprints/sprint-006.md` — Recorded approved scope, weights, risks and validation plan.

## Blockers and pending work

- No active implementation blockers recorded.
- Independent architectural review of open Draft PR #7 and its published evidence. (owner: Architect / independent reviewer; phase: Sprint 006 acceptance)
- Run a real Codex session followed by a separate real Claude Code session in an isolated synthetic repository using procedure A. (owner: Product Owner with Codex and Claude Code sessions; phase: CA-006-08 empirical continuity)
- Run a real Claude Code session followed by a distinct Codex session in the isolated synthetic repository using procedure B. (owner: Product Owner with Claude Code and Codex sessions; phase: CA-006-08 empirical continuity)
- From a new ChatGPT conversation, recover read-only context from the private repository, authorized branch and PR using CACCP artifacts. (owner: Product Owner and independent ChatGPT conversation; phase: AC-002 / CA-006-08)
- Clean-environment installation remains unverified and assigned to Sprint 007; do not begin it under this authorization. (owner: Future separately authorized Sprint 007; phase: Sprint 007)

## Constraints

- No merge, Sprint 006 closure, Sprint 007 planning or implementation.
- No agent installation/login/inference/launch, MCP activation, OAuth, service, workflow or infrastructure.
- No global user configuration changes, secret access, new dependency or additional spending; budget USD 0.
- Sprint 005 historical limitations remain unchanged; global readiness remains blocked and global project progress remains UNKNOWN.
- A checkpoint or handoff grants no permission; independent acceptance is pending.

## Next action

Wait for independent architectural review of Draft PR #7; do not merge or close Sprint 006. The reviewer may then coordinate the explicitly documented empirical continuity procedures with the Product Owner.

## Integrity and recovery

- Verify `current.json`, the checkpoint digest and Git references with `specforge restore` or `specforge context-audit`.
- Restore is read-only; it does not roll back code. Dirty work is not recoverable from this checkpoint.
- Linked evidence is stale only when its referenced content changes; unrelated commits do not invalidate it.
