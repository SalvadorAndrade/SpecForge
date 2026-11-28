# Checkpoint — S006 context persisted

This file is generated from the structured checkpoint; JSON is authoritative.

## Identity and Git

- Checkpoint: `chk-6e857a244f17` (schema 1.0).
- Created (UTC): `2026-11-28T20:55:21Z`.
- Project: `specforge`; repository: `https://github.com/SalvadorAndrade/SpecForge.git`.
- Branch: `feature/sprint-006-agent-adapters-skills`; context commit: `9ee06d6a5be826f54289f915083203db24cbfb68`.
- Working tree at capture: `clean`.
- Commit containing this checkpoint is derived from Git after the artifact is committed; it is not embedded here.
- Persistence: `local`; local revision `1`.

## Session and goal

- Session: `sprint-006-final-publication`; role: `implementer`.
- Sprint/task: `S006` / `S006-10`.
- Objective: Record the final published Sprint 006 delivery and branch state for independent review.

## Authorized scope and references

- Implement the Product Owner-approved Sprint 006 scope on feature/sprint-006-agent-adapters-skills.
- Commit and publish this branch and create/update Draft PR #7 toward main.
- Do not merge, close Sprint 006, plan or start Sprint 007, activate MCP, install agents or skills, or incur additional cost.
- Decisions: DC-029, DC-030, DC-031, DC-032, DC-033, DC-034, DC-035.
- Acceptance: AC-002, AC-003, AC-008.

## Evidence

- [passed/test] Full unittest suite passed: 235 tests, 0 failed, 0 skipped; compileall and all 33 Draft 2020-12 schema checks passed. (`docs/operations/sprint-006-delivery-evidence.md`)
- [passed/command] Both project-scope projection audits matched 14/14 skills; catalogs validate; fixtures A/B/C produced the expected recommendation/review/no-need states. (`docs/operations/sprint-006-delivery-evidence.md`)
- [passed/artifact] Existing setuptools backend built a wheel without dependency installation; packaged schema/catalog resources matched canonical sources. Clean environment install remains assigned to Sprint 007. (`docs/operations/sprint-006-delivery-evidence.md`)
- [passed/command] Draft PR #7 is open against main. Published branch implementation and evidence commits are recorded in GitHub.
- [pending/artifact] Real Codex-to-Claude, Claude-to-Codex and independent new-ChatGPT continuity sessions are pending. (`docs/operations/sprint-006-empirical-tests.md`)

## Changes and unpersisted information

- `src/specforge/interop.py` — Added deterministic local agent, skill, projection and MCP operations.
- `src/specforge/cli.py` — Exposed local agent, adapter, skills and MCP command groups.
- `src/specforge/catalogs` — Added canonical capability, skills and inactive MCP catalogs.
- `skills/core` — Added fourteen canonical Core Agent Skills and their hash-checked project projections.
- `docs/operations/sprint-006-delivery-evidence.md` — Persisted Sprint 006 matrix, actual validation results and empirical limitations.
- `docs/planning/sprints/sprint-006.md` — Recorded authorized scope, weights, criteria and validation plan.

## Blockers and pending work

- No active implementation blockers recorded.
- Independent architectural review of open Draft PR #7 and published evidence. (owner: Architect / independent reviewer; phase: Sprint 006 acceptance)
- Execute procedure A with separate real Codex and Claude Code sessions in an isolated synthetic repository. (owner: Product Owner with both agent sessions; phase: CA-006-08)
- Execute procedure B with a real Claude Code session followed by a distinct Codex session. (owner: Product Owner with both agent sessions; phase: CA-006-08)
- Execute procedure C from a new ChatGPT conversation with authorized read-only access to the private repository, branch and PR. (owner: Product Owner and independent ChatGPT conversation; phase: AC-002 / CA-006-08)
- Clean-environment installation remains assigned to Sprint 007 and is not authorized now. (owner: Future separately authorized Sprint 007; phase: Sprint 007)

## Constraints

- No merge, Sprint 006 closure, Sprint 007 planning or implementation.
- No agent install/login/inference/launch, MCP activation, OAuth, services, workflows or infrastructure.
- No global configuration changes, secret access, new dependencies or additional spending; budget USD 0.
- Preserve Sprint 005 history and limitations; global readiness remains blocked and global progress UNKNOWN.
- No checkpoint or handoff grants permission; independent acceptance is pending.

## Next action

Wait for independent architectural review of Draft PR #7; do not merge or close Sprint 006.

## Integrity and recovery

- Verify `current.json`, the checkpoint digest and Git references with `specforge restore` or `specforge context-audit`.
- Restore is read-only; it does not roll back code. Dirty work is not recoverable from this checkpoint.
- Linked evidence is stale only when its referenced content changes; unrelated commits do not invalidate it.
