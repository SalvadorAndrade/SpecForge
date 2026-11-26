# Sprint 001 — Constitution & Architecture

Status: CLOSED. Independent architectural review accepted all ten documentary criteria at dc9ab067f0a00997643979fdfaa3041996fb0444. PO explicitly authorized closure and squash merge of [PR #2](https://github.com/SalvadorAndrade/SpecForge/pull/2); GitHub confirmed merge 7003911c2ee246aee6e4c43822eed9de653e0fe8. Sprint 002 not started.

## Goal and boundaries

Approve a minimum, stack/provider/agent-independent SpecForge Core architecture that allows later authorized implementation to follow explicit contracts. Declarative schemas, synthetic fixtures, documentation and isolated semantic schema validation are in scope. Runtime validator, CLI, modules, generated app, repository dependencies, infra, external activation and workflows are out of scope.

DC-001..DC-010 remain unchanged and authoritative; [DC-011..DC-014](../../architecture/adr/0001-approved-baseline.md) record the four PO decisions. Constitution, schemas and architecture are accepted documentary contracts; functional enforcement remains pending. The temporary validation environment is outside the repository and is not an adopted runtime dependency set.

Audit baseline: commit `b2627c6a7af7f7c65ce9c9e301d6dcdad2061163` had 100% documentary coverage, 40% weighted progress accepted by architecture, and seven findings H001-01..H001-07. The second review accepted all seven documentary remediations or their assigned deferrals; accepted weighted progress is 100%.

## Weights

Proposed weights sum to 100%; no adjustment made: 5+15+10+5+15+10+15+10+10+5 = 100%.

| ID | Task / weight | Required evidence | Final status | Acceptance basis |
|---|---|---|---|---|
| S001-01 | Constitution — 5% | CF-001..CF-019 with norm, owner, exception, compliance level | Accepted documentarily | Reviewer accepts restored principles and non-bypassable safety/permission boundaries |
| S001-02 | Logical architecture — 15% | Responsibilities, dependencies, flows, truth, trust boundaries, approved baseline | Accepted documentarily | Reviewer accepts Core/Advanced split and consistency |
| S001-03 | Runtime comparison — 10% | Python/Node TS/Go/Bash comparison, evidence and runtime baseline | Accepted documentarily | Reviewer confirms evidence and implementation boundary |
| S001-04 | License evaluation — 5% | MIT/Apache/GPL/AGPL/proprietary comparison and layers | Accepted documentarily | Reviewer confirms no implied public distribution or license |
| S001-05 | Project Manifest — 15% | JSON Schema 2020-12, discovery/approved fixtures, semantic/FS boundaries | Accepted documentarily | Reviewer accepts field authority, contextual boundaries and gates |
| S001-06 | Project structure — 10% | Layout, ownership, path/write safety contract | Accepted documentarily | Reviewer accepts lexical vs runtime boundary and recovery requirements |
| S001-07 | Module contracts — 15% | Inputs, outputs, pre/post, deps, errors, effects/artifacts | Accepted documentarily | Reviewer checks capabilities, effects and PO/implementer separation |
| S001-08 | States and permissions — 10% | States, transitions, blockers/recovery/reopen/invalidation, role matrix | Accepted documentarily | Reviewer confirms recovery paths and no self-acceptance/authorization bypass |
| S001-09 | Validation strategy — 10% | Local proportional validation, synthetic/adversarial cases, $0/no CI | Accepted documentarily | Reviewer accepts risk coverage and dependency boundary |
| S001-10 | Architecture acceptance — 5% | CA-001..CA-010, H001-01..07, DC/AC trace, risks, preliminary Sprint 002 only | Accepted documentarily | Independent reviewer reevaluates; PO decides acceptance/closure |

## CA-001..CA-010

| CA | Sprint 001 acceptance criterion | Evidence | DC / existing AC trace | Status |
|---|---|---|---|---|
| CA-001 | Constitution has stable IDs, normative statements, exceptions/owners and distinguishes documentary, deterministic and platform enforcement. | core/constitution.md | DC-001,005,006,007,014; AC-004,007 | Accepted documentarily |
| CA-002 | Architecture defines every requested capability, dependencies, data/trust boundaries and Core/Advanced scope, including approved baseline. | docs/architecture/overview.md | DC-003,005,010..014; AC-004,006,009 | Accepted documentarily |
| CA-003 | Runtime ADR compares candidates, records Python 3.12+ and verified JSON Schema candidate with license/dependency evidence. | ADR 0002 | DC-011,013,014; AC-001,009,011 | Accepted documentarily |
| CA-004 | License ADR compares five classes and records PO deferment; no selection or public distribution. | ADR 0003 | DC-012; AC-010,011 | Accepted documentarily |
| CA-005 | Versioned manifest schema and fixtures capture discovery and approval status; validation distinguishes shape, semantics and filesystem. | schema, manifest note, fixtures | DC-001,004,006,007,009,011,013; AC-001,007,009,011 | Accepted documentarily; semantic validation reported by Codex |
| CA-006 | Structure separates repo/config/docs/adapters/code/custom files/evidence and defines safe conflict/path policy. | project-structure.md, manifest contract | DC-001,003,004,009,011,013; AC-001,009,010,011 | Accepted documentarily |
| CA-007 | Contracts cover capabilities' inputs, outputs, pre/postconditions, dependencies, errors and allowed effects. | module-contracts.md, AI Resource Governance | DC-001,002,005,007,011,014; AC-002,003,005,008 | Accepted documentarily |
| CA-008 | Entity states, recovery, rejection, reopening, relevant-evidence invalidation and configurable permissions are defined. | state-and-permissions.md | DC-001,005,006,007,014; AC-004,007,008 | Accepted documentarily |
| CA-009 | Proportional validation prioritizes local/security checks and synthetic fixtures; no required CI or extra spend. | validation-strategy.md, checkpoint | DC-005,006,014; AC-004,005,007,008,009,010 | Accepted documentarily; semantic validation reported by Codex |
| CA-010 | Findings, decisions, risks/open questions and preliminary Sprint 002 scope trace DC-001..014 and AC-001..011. | remediation matrix, traceability, plan, checkpoint | DC-001..014; AC-001..011 | Accepted documentarily |

## Work plan and blockers

Deliver evidence per table. Schema semantic validation now uses a temporary isolated environment; no repository dependency is introduced. The architect accepted CA-001..CA-010; the PO authorized closure. DC-011..014 are PO-approved, while the public license remains intentionally deferred. Open risks: platform filesystem atomicity; authentication of approval authority; limited quota visibility; validation of approved component provenance/security evidence. No choice may be silently inferred.

## Preliminary Sprint 002 scope (not started)

Proposed: define checkpoint/handoff schema and Git commit references; implement persistence/restore contracts after runtime approval; test new-session recovery, stale checkpoint, interrupted task and both agent handoff directions with synthetic repos; report missing/unpersisted work explicitly. Exclude remote memory, vector index, MCP, dashboard and autonomous orchestration. Start only after Sprint 001 review, PO approval and explicit sprint authorization.


Matriz ampliada: [CA/DC/AC traceability](../../specifications/architecture-traceability.md).


## Risks and contradictions to resolve

| ID | Risk / question | Impact and owner | Planned disposition |
|---|---|---|---|
| S1-R1 | `format` is annotation-only unless a URI checker is configured; optional checker package maintenance must be revisited before runtime adoption | Manifest semantics; runtime owner | ADR 0002; explicit `FormatChecker(formats=["uri"])`; current semantic validation evidence and dependency list in checkpoint |
| S1-R2 | Public license affects distribution/contributions and generated apps | Legal/reuse; PO | DC-012 defers selection until after Core validation via Numera MX; no public distribution authorized |
| S1-R3 | Approval references can exist without authentic authority or effective permission | Unauthorized spend/write/merge; PO/security owner | Scope/action/destination/expiry records plus future identity and platform permission checks; ref is locator only |
| S1-R4 | Cross-platform filesystem lacks universal atomic multi-file writes | Partial bootstrap damage; architect | Stage/journal/rollback, test OS-specific limits |
| S1-R5 | Approval actor identity may be textual only in some hosts | Unauthorized transition/cost; security owner | Require authenticated platform permission for sensitive action; textual policy is not an enforcement boundary |
| S1-R6 | Quota/API availability may be opaque to agent | Budget overrun; PO | Fail closed, manual approval, report unknown |
| S1-R7 | Previous docs describe architecture candidates; no runtime API exists | S002 implementation ambiguity; architect | Contracts accepted; authorize Sprint 002 before coding |
| S1-R8 | TypeScript is one runtime candidate while product vision says no mandatory TypeScript | No conflict if optional; PO | Retain neutrality; no mandatory stack assumption |

Validation state: 10/10 criteria accepted (100% weighted documentary progress). Schema validation reported by Codex; independent review inspected the evidence but did not rerun the full suite. Sprint 001 closed, Sprint 002 not started. Deferred controls remain required in their assigned phases.
