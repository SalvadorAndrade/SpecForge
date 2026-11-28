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

## Regression evidence

The remediation adds synthetic tests for rejected-preview replay, indirect self-certification, evidence linked to the wrong test criterion, started/blocked work, zero-weight closure criteria, cross-sprint global effort, canonical resource-plan limits, current task-selection inputs and state, and post-integration evidence committed after the integrated commit. Resource regressions also cover a plan for another task, a missing required plan, insufficient budget and a reached iteration ceiling.

All fixtures use temporary repositories or clearly synthetic records. They do not create actual acceptance records for Sprint 005 and do not authorize execution, closing or merging.

## Interpretation and next action

This result distinguishes structural sprint-plan validity from valid transition history, current evidence and computable progress. Do not repair old events or hand-edit progress values. The next activity is independent architectural review of PR #6 after the remediated branch and continuity artifacts are published.
