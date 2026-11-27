# Discovery and Readiness — Sprint 003

Sprint 003 adds a small deterministic local evaluator. Discovery data, the Project Manifest, and profile JSON remain independent inputs; the evaluator returns a report and writes nothing. JSON Schemas live under `src/specforge/schemas/`, except the approved Project Manifest schema whose sole tracked canonical copy remains `schemas/project-manifest.schema.json`. Setuptools copies this source into the built wheel's `share/specforge/schemas/` data area so an installed CLI can validate manifests in another project without maintaining a second source file.

## Discovery

`discovery-brief.schema.json` version 1.0.0 accepts partial information. The `project` section holds identity and user/problem context; `requirements`, `scope`, `constraints`, `budget`, `assumptions`, and `success_criteria` capture the brief. `decision_register` points to canonical choices instead of copying stack or deployment data. Its statuses distinguish `unknown`, `not_applicable`, `proposed`, and `approved`; an approved entry requires an evidence reference. `open_questions` and `explicit_contradictions` are declarative. The evaluator never invents a requirement or approves a decision.

Required fields depend on the selected profile. Missing required values generate stable, deterministic prompts; optional questions do not block. An explicit not-applicable decision clears a required field only when it cites evidence. Structural validity is separate from Discovery completeness and readiness.

## Profile and gate model

`readiness-profile.schema.json` version 1.0.0 selects project type, maturity, risk classification, requested activity, and minimum Python runtime. It defines required Discovery paths and whether stack, deployment, starter, context, and hashed evidence apply. This intentionally small contract avoids a generic policy language.

| Gate | Evaluated input | Key behavior |
|---|---|---|
| G0 — Discovery | Discovery brief + profile | Required inputs and profile dimensions; open contradictions block; deployment and stack may remain undecided if not required |
| G1 — Architecture | Discovery + canonical manifest + profile | Manifest shape/semantics, consistent project identity/risk, state, required stack, deployment only when applicable, starter only when applicable, approval declarations |
| G2 — Activity readiness | G0/G1 + Python runtime + optional approval/evidence + current context when required | Acceptance references, digest-bound evidence, Context Engine restore and activity boundary |
| G3–G5 | Not implemented | Return `BLOCKED` with `NOT_IMPLEMENTED`; never return `READY` |

Each check reports stable ID, gate, applicability, severity, status, evidence, reason, owner, and recovery. Aggregate states are `READY`, `NEEDS_REVIEW`, and `BLOCKED`. `NOT_APPLICABLE` items do not block. A valid manifest alone never produces a readiness result.

## Approval and permissions

`approval-evidence.schema.json` records a declared actor/role, action, scope, destination, optional budget, validity, expiry and revocation. Sprint 003 verifies record shape, local source reference, action, role, project/subject scope, budget and time status. Every report says `authenticity: not_verified`, `effective_permission: not_verified`, and `permission_granted: false`. An implementation or initialization activity with only an unsigned declaration returns `NEEDS_REVIEW`. External deploy, publish or merge requests also require platform permission review. No record bypasses OS ACLs, repository rules or a separate Product Owner authorization.

URI fields are validated by an explicitly registered standard-library syntax checker; no network lookup occurs. Relative references use the Context Engine's repository confinement checks. Hashed evidence is `READY` only when the file is present, unchanged, committed, and its digest matches; missing digests or dirty referenced paths require review.

Sprint 003 does not change global `framework.yaml` readiness, implement G3–G5, persist derived readiness into the manifest, or authorize later sprints.
