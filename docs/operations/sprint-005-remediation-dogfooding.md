# Sprint 005 — Remediation Dogfooding

**Purpose:** record the current deterministic result of running the real Sprint 005 records through the remediated engines. This is implementer-executed evidence, not independent architectural acceptance. The canonical transition, evidence, review and approval records remain unchanged.

## Execution identity

- Repository: `SalvadorAndrade/SpecForge`.
- Authorized branch: `feature/sprint-005-specs-sprints-progress`.
- Input snapshot: [the existing dogfooding bundle](sprint-005-dogfooding-bundle.json); it was read only.
- Evaluation date used by fixed-date checks: `2026-11-27`.
- The initial PR review HEAD was `90d65cf2476f74943aa6e055d1ec4f1af693ac49`. Final branch and checkpoint identities are recorded in the delivery addendum after publication.

## CLI results executed during remediation

| Command | Result | Observation |
|---|---|---|
| `specforge spec validate` with the bundle's `spec_records` and canonical acceptance catalog | `NEEDS_REVIEW` | Stale or insufficiently current criterion evidence prevents a clean structural review result. |
| `specforge sprint validate` | `VALID` | 10 tasks; weights total exactly 100; declarative approval is valid for scope but does not grant permissions. |
| `specforge trace audit` | `BLOCKED` | 30 issues: 9 `DEPENDENCIES_UNSATISFIED`, 10 `EVIDENCE_NOT_CURRENT`, 10 `CRITERION_EVIDENCE_MISSING`, and 1 `SPEC_RECORDS_REVIEW`. Transition replay is `BLOCKED`. |
| `specforge progress` | `BLOCKED` | No progress metrics or task rows are emitted because the trace/history cannot be validated. |

The nine historical task-start events for `TASK-S005-02` through `TASK-S005-10` occurred without effective accepted dependency states in the recorded sequence. The real bundle also contains evidence whose current linked artifacts no longer match or sufficiently cover the criteria. The engine therefore does not derive a favorable state or percentage from those records.

The earlier delivery snapshot's `100.00%` implementation and verified values with `0.00%` accepted are historical outputs from the pre-remediation evaluator. They are superseded for the current effective evaluation; no transition, evidence or review history was edited to make the new result favorable. The sprint remains `ACTIVE`, global implementation readiness remains `blocked`, and acceptance is still pending independent review.

## R2 CLI re-execution

After H005-R09..R14 changes, the real read-only CLI flow was executed again from the authorized worktree. `spec validate` received a temporary projection of the existing bundle's `spec_records` and acceptance catalog; the projection was removed when the command completed. The canonical dogfooding bundle and records were not changed.

| Command | Exit | Current result | Detail |
|---|---:|---|---|
| `spec validate` | 3 | `NEEDS_REVIEW` | One `ACCEPTANCE_RESOLUTION` issue; no acceptance is inferred. |
| `sprint validate` | 0 | `VALID` | Ten tasks and approved sprint weights total 100. |
| `trace audit` | 5 | `BLOCKED` | Thirty issues: nine unsatisfied historical dependencies, ten non-current evidence findings, ten missing current criterion evidence findings, and one specification review finding. |
| `sprint status` | 5 | `BLOCKED` | Complete bundle reconstruction returns a blocked trace and blocked history; 39 combined issue entries are reported. |
| `sprint next` | 5 | `BLOCKED` | `READINESS_EVIDENCE_MISSING`; a bare or absent readiness result does not release a task. |
| `progress` | 5 | `BLOCKED` | No implementation, verified, accepted, or global percentage is emitted for the invalid trace. |

The global MVP/release denominator remains absent and unapproved, so real global progress remains `UNKNOWN`; this re-run does not supply or invent a baseline. The results are execution evidence from the implementer, not independent review or acceptance.

## Regression evidence

The remediation adds synthetic tests for rejected-preview replay, indirect self-certification, evidence linked to the wrong test criterion, started/blocked work, zero-weight closure criteria, cross-sprint global effort, canonical resource-plan limits, current task-selection inputs and state, and post-integration evidence committed after the integrated commit. Resource regressions also cover a plan for another task, a missing required plan, insufficient budget and a reached iteration ceiling.

All fixtures use temporary repositories or clearly synthetic records. They do not create actual acceptance records for Sprint 005 and do not authorize execution, closing or merging. R2 regressions additionally cover chronological causal replay, G3 snapshot timing, CLI preview/apply/status/next behavior, approved scope revision application, stale historical review identities and exact bytes, lifecycle review revision resolution, and a digest-bound canonical global denominator.

## Interpretation and next action

This result distinguishes structural sprint-plan validity from valid transition history, current evidence and computable progress. Do not repair old events or hand-edit progress values. The next activity is independent architectural review of PR #6 after the remediated branch and continuity artifacts are published.
