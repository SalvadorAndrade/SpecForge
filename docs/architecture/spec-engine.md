# Spec Engine, Sprint Engine and Progress Tracker

Status: implementation integrated and accepted for the delivered Sprint 005 Core scope by authorized PR #6 squash merge `6ffe2f2dd58c0a3009d5af6207588db1efb72c0c`; the architect accepted CA-005-01..09 at 95% before merge, and verified CA-005-10 post-merge continuity completes final acceptance at 100%. The runtime uses local Git/filesystem records and packaged JSON Schema Draft 2020-12 contracts. No service or new dependency is involved. Administrative closure does not claim a successful real Sprint Engine close: derived state after squash is `stale`, real G3 final-close is `BLOCKED`, and AC-005 remains partial until an approved real global denominator exists. The sprint scope, weights and authorization are in [the sprint plan](../planning/sprints/sprint-005.md).

## Canonical records and identity

Versioned project records live under `.specforge/records/` and are confined to the current repository. Each entity has a stable project-local ID and revision. `RecordStore` validates against the packaged schema and uses immutable writes, so an existing revision is never silently overwritten. Effective states and percentages are calculated from records; they are not separate editable state files.

| Record | Canonical group | Packaged contract |
|---|---|---|
| Requirements and specifications | `specifications/` | `requirements-specifications.schema.json` |
| Acceptance criteria | `acceptance/` | Existing `acceptance-catalog.schema.json` (compatible extension; no second catalog) |
| Sprint plan | `sprints/` | `sprint-plan.schema.json` |
| Scope revision | `scope-revisions/` | `scope-revision.schema.json` |
| Transition event | `transitions/` | `transition-event.schema.json` |
| Evidence | `evidence/` | `evidence-record.schema.json` |
| Review | `reviews/` | `review-record.schema.json` |
| Test/validation definition | `tests/` | `validation-definition.schema.json` |
| AI/CI resource execution record | `resources/` | `resource-execution-record.schema.json` |

`evaluation-bundle.schema.json` is a read-only envelope for trace, progress and G3 evaluation. It references the project identity, canonical spec/acceptance data, sprint plan, test definitions, evidence, reviews, transitions, scope revisions, resource records, optional global effort baseline and continuity context. Every project/repository reference is checked against the checkout. Project acceptance IDs remain in the existing acceptance-catalog namespace; AC, CA, and framework criterion namespaces must remain distinguishable by their documented names and scope.

The record store is append-only at the entity/revision filename. Updates create a higher revision. It uses repository-confinement and immutable-write utilities; the local lock is not a distributed lock or cross-process security boundary. JSON hashes prove bytes, not who authored or approved them.

## Spec and trace engines

`validate_spec_records()` checks schema, project/repository identity, exact requirement/specification revisions, approved mandatory requirement coverage, and criteria through the existing `validate_acceptance_catalog()`. Draft records can be valid data while remaining unsuitable for implementation. A stored or structurally valid specification is not thereby approved or satisfied.

`audit_traceability()` resolves `REQ → SPEC → AC → TASK → TEST → EVD → REVIEW` using ID-indexed maps. It reports structural coverage separately from criterion satisfaction, checks exact project and revision identity, dependency cycles in O(V+E), test/criterion/method links, scoped resource plans, evidence records, review decisions, transition events and approved scope revisions. Evidence with a broken relation is ineligible for verified or accepted progress. It does not infer semantic dependencies from source code. Missing or malformed inputs produce a structured status and issues.

Acceptance catalog entries with `applicability: not_applicable` require the existing rationale and evidence fields; the trace engine does not convert a declaration into proof that the underlying exception is authentic. Mandatory criteria require an explicit method that is compatible with the task method. Evidence and independent review remain necessary for accepted progress.

## Transition history and task selection

`sprint_engine.py` uses the versioned state sets in [state and permissions](state-and-permissions.md). A shared semantic transition validator is used by replay, preview, and explicit application. Replay requires the immutable canonical plan and ordered canonical scope chain; prospective writes recheck plan, Git snapshot, transition history, approvals, evidence and current evaluation inputs while holding the local store lock. It preserves historical validity at event time separately from current eligibility. An expired approval does not rewrite an event valid when recorded, while new operations require currently applicable approval. Unknown entities, stale revisions, unmet dependencies, invalid evidence, future events and undeclared reviewers cannot create favorable states.

`preview_transition()` is read-only by default. It verifies expected state, sequence, canonical plan/scope revision, current commit, role declaration, task assignment, dependency state, exact evidence/review references, current readiness/resource inputs and applicable approval declarations. Reviewers must be designated for the task and differ from the implementer identity recorded in the task, evidence and review. Reopening a cancelled sprint/task requires a new, narrow `sprint.scope.reopen` Product Owner declaration scoped to that sprint and destination. `--apply` explicitly appends the event after re-reading and re-evaluating the canonical transition history under the local store lock. A race or stale expectation is rejected. This validates declarations and repository data; it cannot authenticate the actor or enforce host/platform permission.

`sprint next` orders eligible `ready` tasks deterministically by descending effort weight then ID. It requires an approved scope declaration, current `READY` readiness input, satisfied dependencies and no supplied blockers. It returns `execution_authorized: false` and does not start the task.

Scope revisions require an in-scope declared approval, exact base plan revision, unique task changes and a valid revised graph whose weights total 100. One resolver checks the complete persisted revision chain and is reused by trace, progress, transitions and G3; callers cannot omit or substitute stored revisions. Added tasks carry a full task definition. Canceled effort remains in the denominator. The old plan and revision are retained.

## Evidence and independent review

Evidence is tied to project/repository, task, exact requirement/specification/criterion/test revisions, method, result, actor declaration, timestamp, source commit and path/hash references. `validate_references()` and `GitInspector` verify local bytes and Git provenance. A file's existence alone does not prove a test ran. Reported, unknown, failed, stale or cross-project evidence does not satisfy a criterion.

Reviews name the exact project, task and revision, evidence IDs/revisions, and acceptance criteria/revisions reviewed. The task assignee must match the implementer recorded by linked evidence and review; the reviewer must be designated for that task and differ from the implementer. A declared reviewer identity must use an architect/reviewer role. These are consistency checks, not human authentication. Accepted progress is joined on the exact task/criterion/evidence/review tuple. New review or evidence revisions supersede prior versions for effective calculations while preserving the older files; rejection, revocation, invalidation or conflict removes the effective acceptance.

Evidence freshness is selective: linked criterion/revision/hash and commit ancestry matter; unrelated commits do not invalidate it. A squash commit that omits the original feature commit makes that source stale by the existing `COMMIT_NOT_ANCESTOR` rule. The engine does not relax ancestry. Evidence/review records need explicit new revisions and current provenance where revalidation is required.

## Progress calculation

`calculate_progress()` uses finite `Decimal` effort. Sprint weights must total exactly 100. It reports implementation, verified and accepted effort separately, acceptance coverage, blocker count, next action and effective scope revision. Implementation requires a valid submitted/review transition, not merely `in_progress`, `blocked` or `rejected`. Verified effort requires current passing evidence whose task/test/criterion relationships are valid; accepted effort additionally requires every mandatory applicable criterion's current independent review of the exact evidence and an effective `accepted` task state. Zero-weight tasks remain visible and are checked by closure independently of displayed percentages. There is no arbitrary partial task percentage.

Scope changes produce a new approved denominator. Canceled tasks and their effort are retained and shown. Linked evidence invalidation recalculates only affected contributions. Global MVP/release progress is `UNKNOWN` without a separately approved baseline; it is not the mean of sprint percentages. The baseline is one immutable `global_scope.schema.json` record under `.specforge/records/global-scopes/`, selected by the approved sprint plan's exact `global_scope_reference`. Its approval declaration carries the SHA-256 of the stored bytes and exact scope revision; a caller-supplied projection is checked against that record and cannot replace it. The baseline maps global effort units to unique exact task references. A task can contribute only once. If the evaluation bundle lacks any referenced sprint/task revision, the global result stays `UNKNOWN`; completion IDs supplied by the caller are not accepted. No global denominator is authorized for the SpecForge dogfooding records, so real AC-005 global progress remains `UNKNOWN`.

The optional global baseline uses the existing approval-evidence validator with action `global.progress.baseline.approve`, a declared Product Owner role, project plus `milestone:<scope_id>` scope, destination `project:<project_id>`, and current validity. `DECLARATION_VALID` still means authenticity and effective permission are not verified. Progress reports never grant authorization.

Readiness is a separate gate, not a progress percentage. G3 `pre_close` evaluates the canonical approved scope, every closure-required task and mandatory criterion (including zero-weight tasks), exact current evidence/reviews, effective dependencies, blockers, applicable budget/resource limits and context continuity. `final_close` also requires policy-applicable post-integration evidence that names this project, sprint, policy and integrated commit, and a valid handoff verified through the full Context Engine audit whose source checkpoint exactly matches the checkpoint selected by `current.json`; a valid historical handoff is insufficient. Neither stage authorizes close or merge; the separate closing transition needs a current Product Owner declaration and a passing final-close report. A project with `integration_policy: none` can evaluate local close conditions without a PR. G0–G2 remain unchanged; G4/G5 remain `NOT_IMPLEMENTED/BLOCKED`; global implementation readiness stays blocked.

Resource execution records reference the exact confined, digest-checked AI/CI plan linked from the task and reuse the existing plan validators and approval evidence. Project/sprint/task, mode/model/effort, iteration and retry limits, consumption, budget, period/destination and stop conditions are compared with that source plan; a record cannot raise its ceilings. `REACHED` is distinct from `EXCEEDED`. Unknown host capability, quota, consumption or budget causes review; the existing two-retry maximum is checked. These records do not measure hidden tokens, stop an external agent, inspect account permissions or grant execution.

## CLI

All evaluation commands are local and read-only unless an explicit write flag is supplied. Use `--json` for machine-readable reports. Current command forms include:

```text
specforge spec validate --input spec-records.json --json
specforge trace audit --input evaluation-bundle.json --json
specforge sprint validate --input sprint-plan.json --json
specforge sprint status --input evaluation-bundle.json --json
specforge sprint next --input evaluation-bundle.json --json
specforge sprint transition --input transition-payload.json --json
specforge sprint transition --input transition-payload.json --apply --json
specforge evidence validate --kind evidence --input evidence-record.json --json
specforge evidence validate --kind review --input review-with-evidence.json --json
specforge progress --input evaluation-bundle.json --json
specforge readiness evaluate --gate G3 --input evaluation-bundle.json --stage pre_close --json
specforge record save --kind sprints --input sprint-plan.json --apply --json
```

The transition input is a JSON object containing `sprint_plan`, `transition_events`, and the proposed `event`. The command previews unless `--apply` is given. Record writes likewise require `--apply`. Neither operation commits, pushes, merges, contacts a service or authorizes an external effect. `--apply` changes only a confined immutable local record.

## Fixtures, dogfooding and limits

The regression suite creates four explicitly synthetic, temporary-repository fixtures: a successful sprint/G3 case; an inconsistent sprint with cycles, absent evidence and self-acceptance; scope/evidence revisions and unrelated vs relevant file changes; and feature-to-main squash with stale historical evidence followed by explicit new revisions. Synthetic reviewer records are labeled synthetic and never represented as real architectural approval. No historical user/project acceptance is reconstructed.

The Sprint 005 plan itself is the authorized real project scope. Until actual completion records and execution evidence are persisted, implementation reports cannot claim tasks accepted. This engine's repository-local tests do not prove recovery from another ChatGPT conversation, Codex/Claude parity, human identity, GitHub permissions, new-environment installation, G4/G5 or advanced semantic drift. Those remain outside this sprint or are explicitly pending independent verification.
