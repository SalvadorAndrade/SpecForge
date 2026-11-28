# Sprint 005 — Spec Engine, Sprint Management & Verified Progress

Status: `ACTIVE; IMPLEMENTATION IN PROGRESS; ACCEPTANCE PENDING`. The Product Owner approved the design, DC-022..DC-028, all ten criteria and local implementation on 2026-11-27. Work is restricted to `feature/sprint-005-specs-sprints-progress`; commits, branch publication and a Draft PR to `main` are authorized. Merge, sprint closure and planning/starting Sprint 006 are not authorized. See the [approval record](../../operations/authorizations/sprint-005-product-owner-approval.md) and [manual scoped readiness](../../operations/readiness-sprint-005.md). Global `framework.yaml` implementation readiness remains `blocked`.

## Goal and boundaries

Implement local, deterministic, versioned requirements/specification/acceptance records, sprint plans and transitions, evidence/reviews, verified progress and G3 pre-close/final-close readiness. The trace chain is `REQ → SPEC → AC → TASK → TEST → EVD → REVIEW`. Validation may be automated, manual, documentary, static or functional, according to explicit criteria and risk.

Core remains local-first, stack-agnostic, deployment-agnostic and agent-agnostic. Reports do not authorize work or authenticate actors. Transitions are preview-only by default and use explicit application. There is no autonomous task execution, merge, remote service, dashboard, general project-management platform, distributed lock, automatic hook, G4/G5, advanced drift engine, or Sprint 006 work. Budget: **USD 0 additional**; no permanent dependency is authorized.

## Canonical sources and contracts

- Structured records use versioned JSON under `.specforge/records/`; histories are immutable/versioned and effective state/progress is derived, not independently editable.
- Reuse `acceptance-catalog.schema.json` and `validate_acceptance_catalog()` for project acceptance identity; evolve compatibly only if needed. Do not add a competing acceptance catalog.
- Reuse `validate_references()`, `validate_approval()`, `GitInspector`, Context Engine, Manifest, Discovery, Readiness and AI/CI governance contracts.
- Preserve existing G0/G1/G2 semantics; G3 is a scoped addition; G4/G5 remain blocked/not implemented.
- Any incompatible contract change requires schema/version migration, identified consumers, and compatibility tests.

## Task plan and weights

| Task | Weight | Scope and completion evidence | Dependencies |
|---|---:|---|---|
| S005-01 Contracts and canonical models | 10% | Versioned grouped JSON contracts, stable project-scoped IDs/revisions, canonical paths, compatibility with existing acceptance catalog | None |
| S005-02 Spec Engine | 15% | Requirements, specifications and criteria validation; applicability rules; draft vs approved scope; authorized source links | 01 |
| S005-03 Traceability and dependencies | 10% | Indexed cross-record resolution, missing/duplicate/cross-project/revision issues, O(V+E) cycle detection, structural coverage separate from satisfaction | 01–02 |
| S005-04 Sprint Engine and transitions | 15% | Contract states, append-only transition events, preview/apply with revalidation, approval/actor checks, deterministic available-task selection without execution | 01–03 |
| S005-05 Evidence and independent review | 15% | Git-bound artifacts and references, criterion/revision-specific review, selective invalidation, authenticity limits and squash revalidation | 01, 03–04 |
| S005-06 Progress Tracker | 15% | Exact weighted implementation/verified/accepted metrics, coverage/readiness/blockers separated, scope revisions and global denominator handling | 02–05 |
| S005-07 Readiness G3 | 5% | Pre-close and final-close gates, explicit applicability/recovery, no circular close prerequisite or implicit authorization; G0–G2 preserved | 03–06 |
| S005-08 AI/CI/context integration | 5% | References to existing bounded resource plans and context artifacts; observed/reported/unknown distinctions | 04–07 |
| S005-09 Tests and regressions | 5% | Preserve all 159 baseline tests and add positive, negative, adversarial, isolated-repository and squash cases | 01–08 |
| S005-10 CLI, documentation and dogfooding | 5% | Stable JSON/text CLI, explicit write effects, real Sprint 005 records without fabricated history or self-acceptance | 01–09 |
| **Total** | **100%** | | |

## Acceptance criteria

| Criterion | Acceptance evidence |
|---|---|
| CA-005-01 | Versioned contracts, unambiguous IDs, canonical sources and prior-consumer compatibility |
| CA-005-02 | Requirements/specifications/criteria are coherent, versioned and traceable to approved scope |
| CA-005-03 | Deterministic trace/dependency audit finds invalid references and cycles without external execution |
| CA-005-04 | Valid authorized transitions, safe recovery, immutable event history and non-executing next-task selection |
| CA-005-05 | Git-linked evidence and independent reviews with selective, reproducible invalidation |
| CA-005-06 | Reproducible weighted progress with scope revisions, no double counting and no invented global denominator |
| CA-005-07 | G3 pre-close/final-close conditions work without granting merge/close authorization; G0–G2 remain compatible |
| CA-005-08 | Existing AI/CI/context contracts are linked without duplicate catalogs, budgets or memory systems |
| CA-005-09 | 159 prior tests remain passing and adversarial regressions cover authorized failure cases |
| CA-005-10 | CLI/docs and verifiable dogfooding reflect real implementation, evidence, pending reviews and continuity |

## Risk, test and execution plan

Primary risks: ambiguous ID namespaces; conflicting revisions; self-declared roles; approval authenticity and effective permissions remaining unverified; unrelated commits invalidating evidence; scope changes altering denominators; G3 becoming circular; operational records being confused with trusted security boundaries; and Sprint 005 records falsely claiming historical approval. Mitigations are explicit project/scope/revision IDs, canonical JSON, append-only history, exact path/hash references, shared approval/reference validators, selective invalidation, fixed dates in tests, synthetic reviewer labels, and honest unknown states.

Use `unittest`, temporary independent repositories and versioned fixtures. Required fixtures A–D are the successful sprint, inconsistent sprint, scope/evidence change, and feature-to-main squash continuity scenario. Do not use external services. The final battery will cover schemas, CLI, trace graph, transitions, approvals, evidence, progress, scope changes, G3 and Context Engine behavior. Verification effort will follow risk; no coverage percentage target is introduced. Record outputs and current/pending status without claiming independent architectural acceptance.

## Readiness and state

Manual Sprint 005 readiness passed on 2026-11-27; evidence is in the [readiness record](../../operations/readiness-sprint-005.md). This is a task-specific manual assessment, not an implemented general readiness engine. The baseline remains Python 3.12+, `argparse`, `unittest`, `jsonschema==4.26.0`, JSON, Git and filesystem. No new permanent dependency, external spend, service, workflow or infrastructure is authorized. The initial sprint state was `approved`; implementation began after the preparation records were committed as `a418c3fd0e74dded2125a7dba5acdd0da445f326`. Sprint 005 remains open and awaiting independent architectural review at delivery; no merge/closure occurs in this authorization.

Sprint 006 remains `not_started` and is not authorized or planned by this sprint.

## Implemented surface and acceptance boundary

The branch now contains packaged contracts and local engines for requirements/specifications and trace auditing, immutable versioned records, sprint plan/dependency/state validation, explicit transition preview/application, Git-bound evidence and independent review, Decimal progress, and G3 pre-close/final-close. CLI forms and operational limits are documented in [the architecture contract](../../architecture/spec-engine.md). Global implementation readiness remains `blocked`.

The synthetic regression fixtures are separately labeled and create isolated temporary Git repositories. They cover successful G3 without close/merge authority, inconsistent scope/evidence/self-acceptance, approved scope changes with cancellation weight retained and selective evidence invalidation, and squash continuity with original records preserved and explicit evidence revalidation. These fixtures do not create or accept real historical Sprint 005 evidence.

No task is independently accepted by this implementation. In particular, a calculated implementation/verified percentage, passing test suite, G3 report, and declarative Product Owner authorization are distinct evidence types; none substitutes for the independent architectural review required by the delivery conditions. Real repository dogfooding and final validation evidence are recorded separately in the [Sprint 005 delivery report](../../operations/sprint-005-delivery-evidence.md) and [canonical sprint record](../../../.specforge/records/sprints/S005-r1.json).

## Architecture remediation — H005-01..H005-08

The first independent architecture review found eight consistency gaps. The remediation preserves DC-001..DC-028, CACCP-001..CACCP-012, all ten original task weights and all ten acceptance criteria. It does not change sprint scope or readiness policy.

| Finding | Remediation evidence | State |
|---|---|---|
| H005-01 — Transition rules | One semantic validator is shared by replay, preview and application; replay uses immutable canonical plans and full scope chains; writes re-evaluate current inputs under the local store lock. Historical validity is evaluated at event time. | Implemented; final validation pending |
| H005-02 — Review independence/scope | Review identities are matched against task assignee, evidence actor and task-designated reviewers; acceptance requires exact task, criterion, evidence and review revisions. Superseded/rejected reviews do not contribute. | Implemented; independent review pending |
| H005-03 — Evidence traceability | Exact task/requirement/specification/criterion/test revisions and methods are checked; relation failures make evidence ineligible; lifecycle invalidation and squash ancestry remain effective. | Implemented; independent review pending |
| H005-04 — Progress | Implementation requires valid submission; verification requires current task-scoped evidence; acceptance requires a current exact review matrix. Decimal denominators and zero-weight rows are retained. | Implemented; dogfooding recalculated below |
| H005-05 — G3/closure | G3 checks every closure-required task and criterion independent of rounded percentage or weight, plus scope, dependency, resource, continuity and policy-specific integration conditions. G3 grants no authority. | Implemented; independent review pending |
| H005-06 — Task selection | Selection rejects a bare `READY` string and re-evaluates bound readiness inputs, current sprint, canonical scope, dependencies, evidence, blockers and resource records without starting work. | Implemented; independent review pending |
| H005-07 — Scope/global progress | Trace, progress and transition evaluation share the complete immutable scope-chain resolver. Global progress uses an approved effort baseline and independently evaluated sprint bundles; missing inputs stay `UNKNOWN`. | Implemented; synthetic two-sprint regression added |
| H005-08 — Resources | Execution records resolve digest-bound, confined AI/CI plan files, reuse their validators and approval checks, and cannot raise plan limits or authorize execution. | Implemented; canonical-limit regression added |

The real-repository dogfooding bundle now evaluates **BLOCKED; progress is not calculable** under the corrected replay rules. Its saved snapshot contains nine task-start events whose declared dependencies were not accepted at those event points, and stale evidence. Those historical events remain unchanged; no prior percentage is copied into the current result. Details and blocking conditions are recorded in the [remediation dogfooding report](../../operations/sprint-005-remediation-dogfooding.md). This is implementation evidence, not independent acceptance of H005 or CA-005.
