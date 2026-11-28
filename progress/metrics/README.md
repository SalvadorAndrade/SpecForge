# Progress metrics

Sprint 005 implements local, read-only metrics in `specforge progress --input <bundle.json> --json`. Progress is derived from approved scope, append-only transition records, current evidence, and current independent reviews. It is never an editable percentage or permission token. See the [engine contract](../../docs/architecture/spec-engine.md).

## Separate measures

* **Implementation** counts the full task weight once the effective task state enters `in_progress` (or later work states). It does not award arbitrary partial credit.
* **Verified** counts task effort only when each mandatory criterion has current passing evidence with a structurally verified or execution-recorded class.
* **Accepted** counts task effort only when all required evidence is current, every mandatory criterion has a valid independent acceptance review, and the effective task state is `accepted`.
* **Acceptance coverage** reports satisfied criteria against applicable criteria in the approved evaluated scope.
* **Global MVP/release progress** is calculated only from a separately approved global scope baseline whose work units map to unique exact sprint/task revisions. If referenced sprints are absent from the evaluation bundle, the global value is `UNKNOWN`; sprint percentages are never averaged.
* **Readiness** is a separate gate result. **Blockers** and next action are reported separately.

All effort values use `Decimal`-compatible finite non-negative numbers. Sprint weights must sum exactly to 100. A zero-weight task may carry implementation/evidence state but contributes no effort. An empty global scope or a missing global baseline does not produce 100%.

## Scope changes and evidence freshness

Scope revisions require a declared, in-scope Product Owner approval record and an immutable revision. Added and reweighted tasks alter the current denominator only through that revision. Canceled task weight remains visible in the denominator; it is not silently removed. Reports include baseline/current scope revision, canceled tasks and retained canceled weight.

Evidence is invalidated selectively by exact linked criterion revisions, source commits, file paths and SHA-256 values. An unrelated commit does not invalidate evidence. After squash, evidence whose source commit is no longer an ancestor becomes stale; records are preserved and a new evidence/review revision is required when revalidation is needed.

## Global baseline declaration

The optional `global_scope` object in an evaluation bundle is a versioned effort denominator, not a list of self-declared completed units. Each unit maps to one or more exact `{sprint_id, task_id, revision}` references. A task revision can contribute to at most one global unit. The baseline must reference a repository-confined approval record with action `global.progress.baseline.approve`, Product Owner role declaration, project scope, `milestone:<scope_id>` scope, destination `project:<project_id>`, and current validity. The existing approval validator checks this declaration and expiry; authenticity and effective permissions remain `not_verified`. No global value is treated as authorization to execute work.

Accepted global effort is derived only when every task reference is present in the evaluation bundle and its task has current accepted evidence/review. If any sprint is missing, the denominator may be known but the global result is `UNKNOWN`. No cross-sprint status is inferred from an ID, external report, manually supplied accepted-unit list or a sprint percentage.

## Report interpretation

The JSON report provides numerator, denominator, percentage, effective scope, criterion IDs, blockers, accepted unit IDs derived from records, approval declaration status, and `authorization_granted: false`. If acceptance evidence becomes stale or a scope revision changes, the calculated contribution changes while historical records remain intact. Independent architectural acceptance remains separate from implementation and test results.
