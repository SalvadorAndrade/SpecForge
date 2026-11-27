# AI Resource Governance — operation contract

Status: declarative contract for [DC-007/DC-014](adr/0001-approved-baseline.md), with a local planning-only command delivered in Sprint 004. There is still no quota API, runtime resource control, usage monitor or autonomous agent loop. It names no provider, commercial model, price table or fixed provider limit. A capability, price or quota is usable only when the active host exposes verifiable current evidence. See [the Sprint 004 AI plan contract](advisors-and-cost-governance.md#ai-resource-plan) and [local CLI usage](../planning/sprints/sprint-004.md#cli-target).

## Inputs and preconditions

Before a task uses model-mediated work, the plan records:

- Approved task ID, scope, acceptance criteria, destination and allowed effect class (`READ`, `LOCAL_WRITE`, `EXTERNAL_WRITE`, `COSTED`).
- Complexity and risk classification with the reason; sensitivity class and only the context references required for the task.
- Model identifier chosen by project configuration, requested reasoning effort, and the capability evidence/source/version that confirms the host supports them. Names and capability values are runtime inputs, never hardcoded policy defaults.
- Maximum iterations and maximum retries for this task, including who authorized those limits. Retries count toward the total iteration ceiling; no automatic unbounded retry. Sprint 004 plan validation rejects retry limits above two, while still not enforcing agent execution.
- Budget amount, currency, period/scope, and consumption modality (`included`, `metered`, `seat`, `credit`, or `unknown`); approval record for any additional spend. Baseline additional spend remains USD 0 unless the PO explicitly approves a change.
- Required readiness/preflight results, current repository/branch/commit, effective tool permissions, and interruption/checkpoint location.

Missing scope, required acceptance criteria, applicable gate, permission, or iteration ceiling means `BLOCKED`. Unknown price/quota is not treated as zero or as permission. If a task is allowed within an already-approved included entitlement but the host cannot report usage, record usage as `UNKNOWN`, keep within task iteration/retry bounds, and escalate before any additional paid or external action.

## Bounded operation

1. Check the task scope, applicable readiness/security gates, available context references, approved model/effort capability, iteration/retry ceilings, remaining authorized budget and current effective permissions.
2. Load only necessary canonical context; record references instead of copying unrelated/confidential material. Do not add third-party/employer confidential data or secrets.
3. Work only on the authorized effects and destination. Before each paid or external operation, verify its separate PO authorization and current host/platform permission. An authorization record does not grant technical access.
4. Stop when an iteration/retry ceiling, budget, scope, gate, permission, context-integrity or safety precondition is reached. Do not silently switch model/effort, expand context, raise a limit, re-run a paid action or convert an unknown capability into an assertion.
5. On interruption or before handoff, persist a checkpoint with current commit/dirty state, completed and incomplete work, current iteration/retry count, known/unknown usage, blockers, remaining budget evidence and next safe action. If persistence is not authorized or fails, report the checkpoint as unpersisted.

## Outputs

The operation returns a concise result and recommendation containing: task/criteria reference; model identifier and effort actually reported by the host (otherwise `UNKNOWN`); context references; iterations/retries consumed against ceilings; budget/consumption evidence or `UNKNOWN`; preflight result; completed/incomplete work; errors and blockers; escalation needed; checkpoint commit/path/state; and side effects actually performed. It must distinguish observed fact, inference and unknown value.

## Errors and escalation

Return structured status codes such as `OUT_OF_SCOPE`, `READINESS_BLOCKED`, `CAPABILITY_UNKNOWN`, `LIMIT_REACHED`, `BUDGET_UNAPPROVED`, `PERMISSION_DENIED`, `CONTEXT_UNAVAILABLE`, `INTERRUPTED`, `CHECKPOINT_FAILED`, or `PARTIAL_EFFECT`. Preserve already observed effects and inspect external state before retrying a possibly completed action.

Escalate to the PO for new scope, added spend, changed consumption terms, new external destination, merge, sensitive data use or an operation not covered by the approval record. Escalate to the architect/reviewer for unresolved contract, risk or evidence ambiguity. Do not ask for approval when no action depends on it; report the blocker and safe next step.

## Allowed effects and non-claims

Default effect is `READ`; authorized `LOCAL_WRITE` stays inside the approved repository/project boundary. `EXTERNAL_WRITE` and `COSTED` are separate effects requiring the exact authorization plus effective host/platform permission. This contract does not claim that a quota, model, reasoning setting, usage measurement, entitlement or sandbox control exists. Unknown values remain unknown. It does not guarantee a provider will honor a request or that a prompt is a security boundary.

Initial execution policy is local and proportional: use built-in host/library capabilities where suitable, keep dependencies minimal, and select validation effort by risk. Future implementation and evidence ownership: Sprint 004 resource/cost planning; Sprint 005 bounded task/progress records; Sprint 006 host capability mapping. Sprint 001 defines no executable monitor, quota client or provider integration.
