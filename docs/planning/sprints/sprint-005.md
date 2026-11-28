# Sprint 005 — Spec Engine, Sprint Management & Verified Progress

Status: `CLOSED ADMINISTRATIVELY; FINAL CORE ACCEPTANCE 100% AFTER POST-MERGE CONTINUITY`. The Product Owner approved DC-022..DC-028, all ten criteria and the conditional squash merge of PR #6. The architect accepted CA-005-01..09 at 95% before merge; verified post-merge Context Engine recovery satisfies CA-005-10 and completes final acceptance at 100% for the delivered Core scope. This administrative closure does not claim a valid automated close transition: the real Sprint Engine derives `stale` after squash, real G3 final-close is `BLOCKED`, and dogfooding remains limited by historical records. AC-005 is partially satisfied; real global progress remains `UNKNOWN` without an approved baseline. Sprint 006 is `NOT_STARTED`, not planned or authorized. See the [approval record](../../operations/authorizations/sprint-005-product-owner-approval.md), [manual scoped readiness](../../operations/readiness-sprint-005.md), and [closure evidence](../../operations/sprint-005-delivery-evidence.md). Global `framework.yaml` implementation readiness remains `blocked`.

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

Manual Sprint 005 readiness passed on 2026-11-27; evidence is in the [readiness record](../../operations/readiness-sprint-005.md). This is a task-specific manual assessment, not an implemented general readiness engine. The baseline remains Python 3.12+, `argparse`, `unittest`, `jsonschema==4.26.0`, JSON, Git and filesystem. No new permanent dependency, external spend, service, workflow or infrastructure is authorized. The initial sprint state was `approved`; implementation began after the preparation records were committed as `a418c3fd0e74dded2125a7dba5acdd0da445f326`. At delivery, the sprint awaited independent architectural review. PR #6 is now integrated, and CA-005-10 has passed post-merge continuity validation; the sprint is closed administratively.

Sprint 006 remains `NOT_STARTED`; this closure does not plan or authorize it.

## Implemented surface and acceptance boundary

The branch now contains packaged contracts and local engines for requirements/specifications and trace auditing, immutable versioned records, sprint plan/dependency/state validation, explicit transition preview/application, Git-bound evidence and independent review, Decimal progress, and G3 pre-close/final-close. CLI forms and operational limits are documented in [the architecture contract](../../architecture/spec-engine.md). Global implementation readiness remains `blocked`.

The synthetic regression fixtures are separately labeled and create isolated temporary Git repositories. They cover successful G3 without close/merge authority, inconsistent scope/evidence/self-acceptance, approved scope changes with cancellation weight retained and selective evidence invalidation, and squash continuity with original records preserved and explicit evidence revalidation. These fixtures do not create or accept real historical Sprint 005 evidence.

At the pre-acceptance delivery snapshot, no task had yet been independently accepted. A calculated implementation/verified percentage, passing test suite, G3 report, and declarative Product Owner authorization are distinct evidence types. The later architect opinion and post-merge closure evidence are recorded in the [Sprint 005 delivery report](../../operations/sprint-005-delivery-evidence.md); the immutable canonical sprint record is preserved at its original revision in [S005-r1](../../../.specforge/records/sprints/S005-r1.json).

## Architecture remediation — H005-01..H005-08

The first independent architecture review found eight consistency gaps. The remediation preserves DC-001..DC-028, CACCP-001..CACCP-012, all ten original task weights and all ten acceptance criteria. It does not change sprint scope or readiness policy. The table below records the remediation state before the final architect opinion; acceptance and closure are updated in the final section.

| Finding | Remediation evidence | State |
|---|---|---|
| H005-01 — Transition rules | One semantic validator is shared by replay, preview and application; replay uses immutable canonical plans and full scope chains; writes re-evaluate current inputs under the local store lock. Historical validity is evaluated at event time. | Implemented; architect accepted for delivered Core scope |
| H005-02 — Review independence/scope | Review identities are matched against task assignee, evidence actor and task-designated reviewers; acceptance requires exact task, criterion, evidence and review revisions. Superseded/rejected reviews do not contribute. | Implemented; architect accepted for delivered Core scope |
| H005-03 — Evidence traceability | Exact task/requirement/specification/criterion/test revisions and methods are checked; relation failures make evidence ineligible; lifecycle invalidation and squash ancestry remain effective. | Implemented; architect accepted for delivered Core scope |
| H005-04 — Progress | Implementation requires valid submission; verification requires current task-scoped evidence; acceptance requires a current exact review matrix. Decimal denominators and zero-weight rows are retained. | Implemented; architect accepted for delivered Core scope; real dogfooding remains blocked |
| H005-05 — G3/closure | G3 checks every closure-required task and criterion independent of rounded percentage or weight, plus scope, dependency, resource, continuity and policy-specific integration conditions. G3 grants no authority. | Implemented; architect accepted for delivered Core scope |
| H005-06 — Task selection | Selection rejects a bare `READY` string and re-evaluates bound readiness inputs, current sprint, canonical scope, dependencies, evidence, blockers and resource records without starting work. | Implemented; architect accepted for delivered Core scope |
| H005-07 — Scope/global progress | Trace, progress and transition evaluation share the complete immutable scope-chain resolver. Global progress uses an approved effort baseline and independently evaluated sprint bundles; missing inputs stay `UNKNOWN`. | Implemented; synthetic two-sprint capability accepted for Core scope |
| H005-08 — Resources | Execution records resolve digest-bound, confined AI/CI plan files, reuse their validators and approval checks, and cannot raise plan limits or authorize execution. | Implemented; architect accepted for delivered Core scope |

The real-repository dogfooding bundle now evaluates **BLOCKED; progress is not calculable** under the corrected replay rules. Its saved snapshot contains nine task-start events whose declared dependencies were not accepted at those event points, and stale evidence. Those historical events remain unchanged; no prior percentage is copied into the current result. Details and blocking conditions are recorded in the [remediation dogfooding report](../../operations/sprint-005-remediation-dogfooding.md). This is implementation evidence, not independent acceptance of H005 or CA-005.

## Final closure and acceptance

PR #6 was squash-merged by explicit Product Owner authorization as `6ffe2f2dd58c0a3009d5af6207588db1efb72c0c` on 2026-11-28. Local `main` was fast-forwarded to the same commit. The architect's static opinion, supplied by the Product Owner, accepted CA-005-01..09 and H005-01..08/R09..R14 at 95% before merge; it did not independently rerun the 214-test suite or continuity hashes. Post-merge Context Engine recovery passed and satisfies CA-005-10; final acceptance is 100% for the approved Core scope.

| Criterion | Final closure evidence | State |
|---|---|---|
| CA-005-01 | Versioned contracts, unambiguous identities and canonical sources preserved | Accepted for delivered Core scope |
| CA-005-02 | Requirements, specifications and criteria validated against approved scope | Accepted for delivered Core scope |
| CA-005-03 | Traceability and dependency graph regressions passed, including temporal scope | Accepted for delivered Core scope |
| CA-005-04 | Shared transition validation, replay and local close fixture passed | Accepted for delivered Core scope; real post-squash state remains `stale` |
| CA-005-05 | Git-bound evidence, independent review rules and adversarial historical squash recovery passed | Accepted for delivered Core scope |
| CA-005-06 | Synthetic weighted sprint progress and approved two-sprint aggregation passed; missing real denominator remains `UNKNOWN` | Accepted as Core capability; AC-005 remains partial |
| CA-005-07 | G3 pre-close/final-close fixtures passed; G3 does not grant closure or merge authority | Accepted for delivered Core scope; real G3 remains `BLOCKED` |
| CA-005-08 | Existing AI/CI/context governance integrations and limits retained | Accepted for delivered Core scope |
| CA-005-09 | 214 tests passed; 211-test baseline retained with three added methods | Accepted for delivered Core scope |
| CA-005-10 | Post-squash restore `READY`, audit `READY`, handoff `VALID`, pointer digest and all 11 reference hashes verified on `main` | Satisfied; final Core acceptance 100% |

### Administrative and derived state are separate

The Product Owner authorized administrative closure under the already-approved manual procedure. This does not create or imply a valid automated Sprint Engine close transition. After squash and again after new continuity artifacts, `sprint status` returned `BLOCKED`, derived sprint state `stale`, `trace audit` returned `BLOCKED`, `progress` returned `BLOCKED` without metrics, and G3 `final_close` returned `BLOCKED` with `close_authorized: false` and `merge_authorized: false`. The cause includes feature-commit ancestry loss and existing incomplete/stale historical evidence. These records were not modified to force a different result. The new checkpoint and handoff restore transferable context only; they do not revalidate sprint evidence or make G3 READY.

Before replacing the current pointer, the historical checkpoint `chk-7dff5be3b987` still matched SHA-256 `ac24c62f029b14a12080e17160ec543ddf1803377979a9ab264dd07b7296e799`, and handoff `hof-081313687db6` still matched file SHA-256 `7e7a93717c1a4cce59801dc38304fe2e5a3201d79773e1d3155507b9e5872fd3`. Its feature context commit was not an ancestor of the squash commit; historical restore/audit correctly returned `STALE / COMMIT_NOT_ANCESTOR`. The checkpoint and handoff bytes were preserved. The immutable canonical sprint record [S005-r1](../../../.specforge/records/sprints/S005-r1.json), acceptance/evidence records and transition history were not changed, and no historical approvals or events were fabricated.

The full 214-test suite, compile, schema/fixture validation, CLI, traceability, chronological replay, G3, global two-sprint fixture, G0–G2 compatibility and G4/G5 blocked checks passed before merge. No dependencies or additional spend were introduced. Post-merge Context Engine artifact hashes, local recovery states and remote synchronization are recorded in the [delivery and closure report](../../operations/sprint-005-delivery-evidence.md).

AC-005 remains partially satisfied until a real approved global scope is evaluated. Real dogfooding remains limited and blocked; real global MVP/release progress remains `UNKNOWN`. Global implementation readiness stays `blocked`. Six of eight roadmap sprints (000–005) are closed, 75% by sprint count only. Sprint 006 remains `NOT_STARTED`, unplanned, and unauthorized; the next activity is to wait for a separate Product Owner authorization.
