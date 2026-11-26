# Sprint 001 — Constitution & Architecture

Status: planning artifacts prepared; independent architectural review and PO approval pending. Sprint 000 closed. No Sprint 002 work starts here.

## Goal and boundaries

Approve a minimum, stack/provider/agent-independent SpecForge Core architecture that allows Sprint 002 to implement Git-first context continuity without improvising contracts. Declarative schemas and synthetic fixtures are in scope. Runtime validator, CLI, modules, generated app, dependencies, infra, external activation and workflows are out of scope.

Baseline DC-001..DC-010 remains authoritative. Runtime and license ADRs are proposals only. Proposed constitution, schemas and architecture do not become approved policy until review.

## Weights

Proposed weights sum to 100%; no adjustment made: 5+15+10+5+15+10+15+10+10+5 = 100%.

| ID | Task / weight | Required evidence | Status in this branch | Acceptance still requires |
|---|---|---|---|---|
| S001-01 | Constitution — 5% | CF-001..CF-014 with norm, owner, exception, compliance level | Draft prepared | Reviewer approves clarity, exception model and controllability claims |
| S001-02 | Logical architecture — 15% | Responsibilities, dependencies, flows, truth, trust boundaries | Draft prepared | Reviewer approves Core/Advanced split and minimum grouping |
| S001-03 | Runtime comparison — 10% | Python/Node TS/Go/Bash table, source links, proposed ADR | Proposal prepared; Python candidate recommendation | PO selects or defers with required proof |
| S001-04 | License evaluation — 5% | MIT/Apache/GPL/AGPL/proprietary comparison and layers | Proposal prepared; no choice | PO decides or explicitly defers; legal review before distribution |
| S001-05 | Project Manifest — 15% | JSON Schema 2020-12, valid/invalid examples, version policy | Schema and fixtures drafted | Reviewer validates field authority; schema validator later chosen |
| S001-06 | Project structure — 10% | Layout, ownership, path/write safety contract | Draft prepared | Reviewer accepts collision/path/rollback requirements |
| S001-07 | Module contracts — 15% | Inputs, outputs, pre/post, deps, errors, effects/artifacts | Draft prepared | Reviewer checks all logical capabilities and no excess abstractions |
| S001-08 | States and permissions — 10% | States, transitions, blockers/recovery, role matrix | Draft prepared | Reviewer checks invalid transitions and role/platform separation |
| S001-09 | Validation strategy — 10% | Local proportional test plan, synthetic/adversarial cases | Draft prepared | Reviewer approves risk coverage and $0 constraints |
| S001-10 | Architecture acceptance — 5% | CA-001..CA-010, DC/AC mapping, risks, Sprint 002 proposal | Draft prepared | Independent reviewer evaluates evidence; PO approves closure |

## CA-001..CA-010

| CA | Sprint 001 acceptance criterion | Evidence | DC / existing AC trace | Status |
|---|---|---|---|---|
| CA-001 | Constitution has stable IDs, normative statements, exceptions/owners and distinguishes documentary, deterministic and platform enforcement. | core/constitution.md | DC-001,005,006,007; AC-004,007 | Pending review |
| CA-002 | Architecture defines every requested capability, dependencies, data/trust boundaries and Core/Advanced scope. | docs/architecture/overview.md | DC-003,005,010; AC-004,006,009 | Pending review |
| CA-003 | Runtime ADR compares all four candidates across requested dimensions, cites primary sources, recommends without adopting. | ADR 0002 | DC-003; AC-001,009,011 | Pending PO choice |
| CA-004 | License ADR compares all five classes, separates framework/dependencies/generated projects and leaves selection to PO. | ADR 0003 | DC-009; AC-010,011 | Pending PO choice |
| CA-005 | Versioned manifest schema has valid/invalid fixtures; fields capture requested inputs without duplicating derived state. | schema, manifest note and fixtures | DC-001,004,006,007,009; AC-001,007,009,011 | Pending review |
| CA-006 | Structure separates repo/config/docs/adapters/code/custom files/evidence and states safe conflict/path policy. | project-structure.md | DC-001,003,004,009; AC-001,009,010,011 | Pending review |
| CA-007 | Contracts cover each capability's inputs, outputs, pre/postconditions, dependencies, errors and allowed effects. | module-contracts.md | DC-001,002,005,007; AC-002,003,005,008 | Pending review |
| CA-008 | Entity states, invalid transitions, recovery and configurable role permissions are defined; text is not treated as security enforcement. | state-and-permissions.md | DC-001,005,006,007; AC-004,007,008 | Pending review |
| CA-009 | Proportional validation plan prioritizes deterministic/local/security tests and synthetic fixtures; no required CI or extra spend. | validation-strategy.md | DC-005,006; AC-004,005,007,008,009,010 | Pending review |
| CA-010 | Risks/open questions and dependency-aware preliminary Sprint 002 scope trace DC-001..010 and AC-001..011. | traceability, this plan, checkpoint | DC-001..010; AC-001..011 | Pending review |

## Work plan and blockers

Deliver evidence per table; validate syntax/relative links with available tooling; independent reviewer assesses CA evidence; PO records decisions on runtime/license and approves sprint acceptance. A missing final choice for runtime/license can be explicitly deferred if Sprint 002 contracts remain implementable; no choice may be silently inferred. Open risks: filesystem atomicity cross-platform; validator dependency/runtime; how approval authority is authenticated; unknown quota enforcement; exact future distribution rights.

## Preliminary Sprint 002 scope (not started)

Proposed: define checkpoint/handoff schema and Git commit references; implement persistence/restore contracts after runtime approval; test new-session recovery, stale checkpoint, interrupted task and both agent handoff directions with synthetic repos; report missing/unpersisted work explicitly. Exclude remote memory, vector index, MCP, dashboard and autonomous orchestration. Start only after Sprint 001 review, PO approval and explicit sprint authorization.


Matriz ampliada: [CA/DC/AC traceability](../../specifications/architecture-traceability.md).


## Risks and contradictions to resolve

| ID | Risk / question | Impact and owner | Planned disposition |
|---|---|---|---|
| S1-R1 | Python recommendation vs runtime choice unresolved | Packaging/portability; PO | ADR 0002; approval required |
| S1-R2 | License impacts distribution/contributions and generated apps | Legal/reuse; PO | ADR 0003; choose or defer with reason |
| S1-R3 | Format URI annotations are not always asserted by validators | Manifest semantics; runtime owner | Select validator and specify format assertion in implementation sprint |
| S1-R4 | Cross-platform filesystem lacks universal atomic multi-file writes | Partial bootstrap damage; architect | Stage/journal/rollback, test OS-specific limits |
| S1-R5 | Approval actor identity may be textual only in some hosts | Unauthorized transition/cost; security owner | Require authenticated platform permission for sensitive action |
| S1-R6 | Quota/API availability may be opaque to agent | Budget overrun; PO | Fail closed, manual approval, report unknown |
| S1-R7 | Previous docs describe architecture candidates; no runtime API exists | S002 implementation ambiguity; architect | This plan defines proposed contract only; approve before coding |
| S1-R8 | TypeScript is one runtime candidate while product vision says no mandatory TypeScript | No conflict if optional; PO | Retain neutrality; no mandatory stack assumption |

Validation state: document/link/JSON syntax checks are in progress. Schema semantic validation awaits an already-available compatible validator; no dependency will be installed. Proposals are drafts until reviewer acceptance and PO decision.
