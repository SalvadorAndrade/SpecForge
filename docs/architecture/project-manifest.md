# Project Manifest v1.0.0 — S001-05

Status: declarative contract; revised after H001-01/H001-02. JSON is the canonical format for structured contracts ([DC-013](adr/0001-approved-baseline.md)). Schema: [project-manifest.schema.json](../../schemas/project-manifest.schema.json). Fixtures: [discovery-valid](../../examples/manifests/project.valid.json), [approved selections](../../examples/manifests/project.approved-components.json), and the invalid cases under `examples/manifests/`.

The manifest records project inputs, lifecycle state and explicit selection status. It does not establish that an approval is authentic, that a project is ready to implement, or that a referenced resource is safe. It does not store derived readiness results, sprint progress, checkpoint contents or inferred permissions. A valid manifest is only structurally valid. Readiness gates and authorization are separate.

## Progressive discovery

The valid discovery fixture has project state `discovering`, type `automation`, maturity `beta`, risk `moderate`, private visibility, a proposed stack, candidate starter/skill and undecided deployment without a target. These fields are independent: maturity is not risk; project state is not readiness; deployment may remain unknown. The supported maturity values include prototype, MVP, beta, production and maintenance. Project types include automation. Visibility describes the generated project, not SpecForge, whose repository remains private.

Selection values are explicit: `undecided` / `proposed` / `approved` for stack and deployment; `none` / `candidate` / `approved` for starters; `candidate` / `approved` for skills and MCP. Candidate means preliminary and not approved for use. Approved means a decision reference and review metadata have been recorded; the reference string alone does not grant authority or satisfy effective platform permissions.

An undecided deployment has no target. Proposed or approved deployment records a target, and approval requires a nonblank `approval_reference`. Approval references for budgets, stack, deployment, starter, skill and MCP point to a separate decision record. The deterministic validator must resolve that record and check actor, action, destination, budget, scope, expiry and revocation. A manifest field cannot authenticate its author or authorize an external operation.

## Validation responsibilities

| Layer | Enforceable requirements | Not established by that layer |
|---|---|---|
| JSON Schema 2020-12 | Types, required fields, enums, nonblank strings, positive additional budget requiring an approval reference, approved starter provenance/commit/security/compatibility fields, approved components' required metadata, lexical relative path grammar, and the undecided deployment shape. | Uniqueness by a nested `id` across array entries; whether references resolve; whether an approval is authentic/current/in-scope; whether metadata is truthful; readiness for a particular project state. |
| Future deterministic Python validator | Reject duplicate skill and MCP identifiers; resolve and validate approval evidence; compare state-specific readiness gates; validate compatibility against selected runtime/stack; resolve documentation paths under the authorized project root and verify expected files; reject unknown or stale source records. Use fail-closed behavior when evidence is missing or unknown. | Host OS permissions, GitHub access, identity claims or isolation guarantees unless the platform exposes evidence for them. |
| Filesystem/platform controls | Canonicalize the authorized root and target paths; reject absolute paths, traversal, symlink/junction escape and races; recheck writes at execution time; require actual OS/repository permissions for writes and merges. | A schema or prose reference cannot enforce these controls. They must be implemented and verified at runtime/platform. |

The schema applies a lexical path pattern to documentation paths. It rejects obvious absolute, drive-rooted, backslash, empty-segment and `.`/`..` forms. This is only early input validation: platform-aware canonicalization, authorized-root comparison, symlink/junction and TOCTOU defenses remain mandatory. JSON Schema is not used for contextual filesystem properties.

## URI format policy

`source` fields carry the JSON Schema `format: uri` annotation. Format is not asserted by default. Validation must instantiate a Draft 2020-12 validator with an explicit URI format checker, for example `Draft202012Validator(schema, format_checker=FormatChecker(formats=["uri"]))`, and verify the checker is registered and its URI dependency is installed. Missing format support is a validation error in the validator environment; it must not silently pass. Current validation used the `jsonschema` 4.26.0 validator with the optional `rfc3986-validator` checker dependency; this does not create an application dependency or runtime implementation.

## Approved component metadata

Approved starters require nonblank identifier, source URI, version, license, a 40-character commit, approval reference, compatibility declaration and security review record. Approved skills and MCP entries require immutable commit provenance, approval reference and security review; skills require at least one compatible agent, and MCP entries require a compatibility declaration. Security review records its status, evidence reference and allowed permission categories. A schema can require that these fields exist and have valid shapes; Python must resolve evidence, verify component identity and evaluate compatibility/security acceptance. `accepted-risk` metadata requires its own explicit, in-scope approval.

The version and commit are recorded independently: the commit pins source content; the version is the component's declared release. Provenance and security metadata are not proof of authorization, supply-chain integrity or future safety.

## Readiness gates

The structural schema deliberately does not infer readiness from `project.state`, selected options, or populated fields. Before implementation, the future Readiness capability must evaluate the selected profile and project context.

| Project state | Additional readiness requirements |
|---|---|
| `draft` | No implementation gate; state and ownership are recorded before discovery begins. |
| `discovering` | Capture objective, type, maturity, risk, visibility, known constraints and unresolved questions. Stack/starter may be undecided or candidate; deployment may be undecided without a target. |
| `blocked` | Record blocker, affected gate, owner, evidence needed and recovery transition. Do not execute implementation work while the blocker is active. |
| `ready` | All gates applicable to the authorized task pass: scope and acceptance criteria, risk and unresolved assumptions, budget approval, required stack/runtime, deployment only if the task needs it, component provenance/compatibility/security, required documentation/evidence, and effective permissions for planned writes. |
| `initialized` | `ready` gates remain current; destination/root and write-safety preflight pass; bootstrap output and ownership are verified. |
| `active` | Acceptance criteria and current checkpoint exist; linked evidence remains current; unresolved blockers stop affected work. |
| `suspended` | Record reason, owner and recoverable checkpoint; re-evaluate any gate that becomes stale before resuming. |
| `archived` | Owner/PO records closure; no active task or unresolved external effect remains. Reopening requires a new recorded decision. |

At minimum, Readiness checks required discovery inputs and unresolved assumptions; acceptance and risk classification; approved scope and budget references; stack/runtime decisions needed by the task; deployment only when the task needs it; starter/component provenance, compatibility, permissions and review; required documentation and evidence; and effective platform permissions for any planned external or filesystem action. A missing or unknown applicable gate yields `blocked` or `needs_review`, not `ready`.

Discovery may proceed with undecided deployment, proposed stack and candidate selections. Transition to `ready` is governed by state-specific gates, not by schema validity. Requirements may be conditional on task and project type; the validator must report which gate applies and the evidence used rather than demanding irrelevant fields globally.

## Deferred deterministic checks and fixtures

| Check | Owner phase | Fixture/evidence needed |
|---|---|---|
| Duplicate skill/MCP IDs; missing, mismatched, expired or revoked approval record | Sprint 003 Readiness; shared approval checks in Sprint 005 | Duplicate IDs with distinct objects; unresolved approval; wrong scope/actor; expired and revoked approvals |
| Approved component identity, compatible runtime/agent, accepted-risk authority and security evidence resolution | Sprint 004 advisors; Sprint 006 registries | Unknown source/commit; incompatible runtime; missing review; accepted-risk without matching PO record |
| Project-state readiness gates and required evidence references | Sprint 003 Readiness | Discovery with undecided deployment; ready with a missing applicable gate; ready when optional deployment is irrelevant |
| Root confinement, symlink/junction escape, race and actual permission checks | Sprint 007 Bootstrap | POSIX traversal, Windows drive/UNC paths, symlink/junction escape, changed target between preflight and write |
| Evidence/provenance invalidation when referenced criteria or artifacts change | Sprint 005 evidence/progress | Changed linked artifact hash; changed criterion revision; unrelated commit that must not invalidate evidence |

These cases are contracts for future validation work, not executable validator behavior in Sprint 001. Schema version governs shape; SpecForge producer version is separate. Incompatible shape changes increment the schema major version with migration notes and fixtures. Unknown properties fail closed. Migration previews changes and preserves the source and user-owned files.
