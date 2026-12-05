# Checkpoint — S008 context persisted

This file is generated from the structured checkpoint; JSON is authoritative.

## Identity and Git

- Checkpoint: `chk-e1d9b8ade36d` (schema 1.0).
- Created (UTC): `2026-12-05T04:10:39Z`.
- Project: `specforge`; repository: `https://github.com/SalvadorAndrade/SpecForge.git`.
- Branch: `planning/sprint-008-approval-lifecycle`; context commit: `21b2c417994f861bdff73f0bca45d63ac07c39e2`.
- Working tree at capture: `clean`.
- Commit containing this checkpoint is derived from Git after the artifact is committed; it is not embedded here.
- Persistence: `local`; local revision `1`.

## Session and goal

- Session: `sprint-008-approval-discovery-2026-12-04`; role: `implementer`.
- Sprint/task: `S008` / `unspecified`.
- Objective: Persist the final authorized Sprint 008 approval lifecycle discovery, design artifacts and architecture-review handoff.

## Authorized scope and references

- Read-only audit of approval, readiness, governance and related contracts.
- Prepare a proposed threat model, alternatives, trust design, G1/G2 resolution, candidate plan and acceptance criteria.
- Inspect the MCP Redis case read-only; do not modify or publish its repository.
- Publish only sanitized architecture and planning documents on planning/sprint-008-approval-lifecycle.
- Decisions: (none recorded).
- Acceptance: (none recorded).

## Evidence

- [informational/command] Prior checkpoint and handoff were blocked/stale before this milestone; current planning branch context is being persisted separately without suppressing historical findings. (`docs/operations/sprint-008-discovery-evidence.md`)
- [passed/artifact] Read-only source audit and proposed separation of declaration, authenticity, effective permission and readiness. (`docs/architecture/approval-lifecycle-design.md`)
- [passed/artifact] Alternatives compared; recommendation remains proposed and assigns no new DC identifier. (`docs/architecture/adr/0004-approval-lifecycle-proposal.md`)
- [informational/command] Persisted MCP Redis gate results were read as reported; no current gate evaluation or project write was performed. (`docs/operations/sprint-008-mcp-redis-discovery.md`)

## Changes and unpersisted information

- `.specforge/context/checkpoints/chk-2d37c5668bb2.json` — Preserved the first discovery checkpoint; it remains immutable history and is superseded by this final checkpoint.
- `docs/architecture/approval-lifecycle-design.md` — Added proposed approval lifecycle, contracts, gate resolution, UX and compatibility design.
- `docs/architecture/approval-lifecycle-threat-model.md` — Added threats, controls and residual assurance limits.
- `docs/architecture/adr/0004-approval-lifecycle-proposal.md` — Added a proposed ADR comparing trust alternatives.
- `docs/planning/sprints/sprint-008.md` — Added candidate scope, weights and criteria explicitly marked unapproved.
- `docs/operations/sprint-008-mcp-redis-discovery.md` — Added sanitized read-only MCP Redis migration plan and evidence classification.
- `docs/operations/sprint-008-discovery-evidence.md` — Recorded repository recovery, source audit and validation provenance.
- Not persisted: The primary user checkout contains pre-existing untracked local material that was preserved and excluded; this isolated branch worktree does not represent that primary checkout's cleanliness.
- Not persisted: MCP Redis source, local paths, untracked material, full approvals and operational records were not copied into this repository.

## Blockers and pending work

- FRAMEWORK_PUBLIC_STATE_RECONCILIATION — GitHub reports this repository as PUBLIC while framework.yaml still records private visibility, deferred license and public_distribution_authorized false. (owner: product_owner/architect; recovery: Reconcile the canonical metadata in a separately authorized publication-governance task; this design task does not change framework or licensing records.)
- MCP_REDIS_REMOTE_PERMISSION_UNOBSERVABLE — The MCP Redis GitHub repository is empty, so no remote branch permission can be observed for the proposed real external-publication case. (owner: product_owner; recovery: Keep external permission acceptance pending until an authorized target repository/branch and verifiable permission evidence exist; do not create or publish one in this task.)
- Obtain independent architectural review of ADR 0004, trust boundary, threat model, G1/G2 behavior, compatibility and candidate scope. (owner: architect; phase: after discovery publication)
- Obtain a separate Product Owner approval before implementation, including final task weights and acceptance criteria. (owner: product_owner; phase: before implementation)
- Re-evaluate MCP Redis using real current evidence only if separately authorized; existing G0/G1/G2 results were not rerun. (owner: implementer/product_owner; phase: future acceptance)

## Constraints

- No functional implementation or changes to approval/readiness code or schemas.
- No modification, publication, PR, branch creation or permission change in MCP Redis.
- No merge, release, v0.1.1 publication, Numera MX or Advanced work.
- No new dependencies, service, infrastructure, credentials or private data in Git.
- Proposed weights and criteria are not approved and do not change DC-001..DC-044 or canonical acceptance catalogs.
- Checkpoints and handoffs do not grant permissions.

## Next action

Submit the sanitized proposal on the planning branch for independent architectural review; wait for separate Product Owner approval before implementation.

## Integrity and recovery

- Verify `current.json`, the checkpoint digest and Git references with `specforge restore` or `specforge context-audit`.
- Restore is read-only; it does not roll back code. Dirty work is not recoverable from this checkpoint.
- Linked evidence is stale only when its referenced content changes; unrelated commits do not invalidate it.
