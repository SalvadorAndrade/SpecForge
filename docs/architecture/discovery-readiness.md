# Discovery and Readiness — Sprint 003

Sprint 003 adds a small deterministic local evaluator. Discovery data, the Project Manifest, and profile JSON remain independent inputs; the evaluator returns a report and writes nothing. JSON Schemas live under `src/specforge/schemas/`, except the approved Project Manifest schema whose sole tracked canonical copy remains `schemas/project-manifest.schema.json`. Setuptools copies this source into the built wheel's `share/specforge/schemas/` data area so an installed CLI can validate manifests in another project without maintaining a second source file.

## Discovery

`discovery-brief.schema.json` version 1.0.0 accepts partial information. The `project` section holds identity and user/problem context; `requirements`, `scope`, `constraints`, `budget`, `assumptions`, and `success_criteria` capture the brief. `decision_register` points to canonical choices instead of copying stack or deployment data. Its statuses distinguish `unknown`, `not_applicable`, `proposed`, and `approved`; an approved entry requires an evidence reference. `open_questions` and `explicit_contradictions` are declarative. The evaluator never invents a requirement or approves a decision.

Required fields depend on the requested activity and selected profile. Activity minimum fields are non-waivable: a `not_applicable` decision cannot remove them even when its reference resolves. A profile may add conditional fields; a `not_applicable` declaration for such a field requires independent review and does not silently clear the control. Missing required values generate stable, deterministic prompts; optional questions do not block. Structural validity is separate from Discovery completeness and readiness.

## Profile and gate model

`readiness-profile.schema.json` version 1.0.0 selects project type, maturity, risk classification, requested activity, and minimum Python runtime. It defines additional Discovery paths and controls. The profile can add requirements but cannot remove activity/risk minimums. Policy identity is `specforge-core-readiness-minimums@1.0.0`; its small explicit activity map avoids a generic policy language.

### Minimum and conditional controls

| Activity | Mandatory minimum | Conditional controls and non-applicable items |
|---|---|---|
| `discovery` | Project ID, name/type/risk, problem and success criteria | Stack, deployment, starter, context, authorization and acceptance evidence do not apply unless a profile adds an applicable control |
| `local_read` | Project ID, type and risk | A profile may require additional context/evidence; deployment and starter do not apply; approved stack is not a minimum |
| `implementation` | Project identity/objective/type/risk, functional requirements, MVP scope, exclusions, constraints, success criteria, Python 3.12+, context, digest-bound evidence, approved stack decision, scope authorization declaration and at least one exact acceptance criterion reference | Deployment and starter do not apply |
| `initialize` | Project identity/name/objective/type/risk, functional requirements, MVP scope, exclusions, constraints, success criteria, Python 3.12+, context, evidence, approved stack, approved starter or explicit approved no-external-starter decision, scope authorization declaration and acceptance reference | Deployment does not apply unless a later authorized operation requests it |
| `deploy` | Project ID/type/risk/visibility, context, digest-bound evidence, approved deployment target, exact acceptance reference, authorization declaration and separate platform-permission review | Starter does not apply; effective platform permissions remain unverified and prevent `READY` |
| `publish` | Project ID/type/risk/visibility, context, evidence, acceptance reference, authorization declaration and platform-permission review | Deployment target and starter are not required solely because of publication |
| `merge` | Project ID/type/risk, context, evidence, acceptance reference, authorization declaration and platform-permission review | Deployment target and starter are not required solely because of merge |

High/critical risk adds context, evidence and acceptance references for activities other than discovery. The profile cannot turn off a mandatory control or omit all criterion IDs when the activity requires acceptance. Implementation and initialization always require functional requirements, constraints and success criteria to be present; explicit empty lists represent a recorded absence only where the contract permits it, while missing fields remain blocking. Requirements are categorized in each report as minimum-mandatory, profile additions, conditional, or not applicable. Deployment is required only for `deploy`; a local read remains eligible for `READY` without deployment when its applicable inputs pass. The global `framework.yaml` readiness state remains separate from any per-project gate result.

### Acceptance references and evaluation identity

G2 resolves exact criterion IDs through a project-owned `acceptance-catalog.schema.json` input. Catalog identity must match the evaluated project and repository; each record declares applicability and has digest-bound evidence references. For non-applicable criteria, a rationale and evidence are required. The evaluator does not search arbitrary prose for ID strings and reports criterion satisfaction as `not_assessed`; resolution proves identity/evidence linkage only. Because applicability is project-declared and not independently decided, a required criterion marked not applicable produces `NEEDS_REVIEW`.

Every valid evaluation report includes repository and project identity, branch and context commit, canonical JSON SHA-256 digests for declared Discovery, Manifest, profile, acceptance catalog and evidence inputs, the policy ID/version, evidence references and evaluation time. `declared_input_fingerprint` (with `input_fingerprint` retained as a compatibility alias) identifies these declared inputs only. `effective_evaluation_id` additionally binds the result status and observed digests/statuses of declared evidence, acceptance evidence and applicable checkpoint references. Thus a referenced file changing without a manifest/profile change preserves the declared fingerprint but changes the effective evaluation identity and can make the result non-ready. Its validity is point-in-time only. Reports are returned only; no readiness result is persisted or reused automatically, and neither fingerprint nor evaluation ID is an authorization token.

| Gate | Evaluated input | Key behavior |
|---|---|---|
| G0 — Discovery | Discovery brief + profile | Required inputs and profile dimensions; open contradictions block; deployment and stack may remain undecided if not required |
| G1 — Architecture | Discovery + canonical manifest + profile | Manifest shape/semantics, consistent project identity/risk, state, required stack, deployment only when applicable, starter only when applicable, approval declarations |
| G2 — Activity readiness | G0/G1 + Python runtime + optional approval/evidence + current context when required | Acceptance references, digest-bound evidence, Context Engine restore and activity boundary |
| G3–G5 | Not implemented | Return `BLOCKED` with `NOT_IMPLEMENTED`; never return `READY` |

Each check reports stable ID, gate, applicability, severity, status, evidence, reason, owner, and recovery. Aggregate states are `READY`, `NEEDS_REVIEW`, and `BLOCKED`. `NOT_APPLICABLE` items do not block. A valid manifest alone never produces a readiness result.

## Approval and permissions

`approval-evidence.schema.json` records a declared actor/role, action, scope, destination, optional budget, validity, expiry and revocation. Sprint 003 verifies record shape, local source reference, action, role, project/subject scope, budget and time status. Every report says `authenticity: not_verified`, `effective_permission: not_verified`, and `permission_granted: false`. An implementation or initialization activity with only an unsigned declaration returns `NEEDS_REVIEW`. External deploy, publish or merge requests also require platform permission review. No record bypasses OS ACLs, repository rules or a separate Product Owner authorization.

URI fields are validated by an explicitly registered standard-library syntax checker; no network lookup occurs. Relative references use the Context Engine's repository confinement checks. Hashed evidence is `READY` only when current bytes and, when declared, the source-commit blob bytes match the digest, the source commit exists and is an ancestor of the context commit, and the reference is unchanged/committed. Missing digests or dirty referenced paths require review.

The Project Manifest schema is loaded from SpecForge's canonical source tree or its reproducibly packaged wheel data, never from `schemas/project-manifest.schema.json` inside the project being evaluated. Project-specific schemas cannot replace or weaken the base contract. The one tracked source remains `schemas/project-manifest.schema.json`.

Sprint 003 does not change global `framework.yaml` readiness, implement G3–G5, persist derived readiness into the manifest, or authorize later sprints.
