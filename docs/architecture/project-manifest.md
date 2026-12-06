# Project Manifest v1.0.0 — S001-05

Status: declarative contract; revised after H001-01/H001-02. JSON is the canonical format for structured contracts ([DC-013](adr/0001-approved-baseline.md)). Schema: [project-manifest.schema.json](../../schemas/project-manifest.schema.json). Fixtures: [discovery-valid](../../examples/manifests/project.valid.json), [approved selections](../../examples/manifests/project.approved-components.json), and the invalid cases under `examples/manifests/`.

The manifest records project inputs, lifecycle state and explicit selection status. It does not establish that an approval is authentic, that a project is ready to implement, or that a referenced resource is safe. It does not store derived readiness results, sprint progress, checkpoint contents or inferred permissions. A valid manifest is only structurally valid. Readiness gates and authorization are separate.

## Progressive discovery

The valid discovery fixture has project state `discovering`, type `automation`, maturity `beta`, risk `moderate`, private visibility, a proposed stack, candidate starter/skill and undecided deployment without a target. These fields are independent: maturity is not risk; project state is not readiness; deployment may remain unknown. The supported maturity values include prototype, MVP, beta, production and maintenance. Project types include automation. Visibility describes the generated project, independently of the SpecForge repository visibility recorded in `framework.yaml`.

Selection values are explicit: `undecided` / `proposed` / `approved` for stack and deployment; `undecided` / `none` / `candidate` / `approved` for starters; `candidate` / `approved` for skills and MCP. `undecided` means no starter decision has been made; `candidate` means an external option is preliminary; `none` is a deliberate no-external-starter decision and requires a nonblank `none_reason` plus a scoped Product Owner approval declaration (`manifest.starter.none`). The example is [project.no-starter.json](../../examples/manifests/project.no-starter.json). None of these values waives project features, security review or readiness. Approval references are declarations, not permission or authentication.

An undecided deployment has no target. An undecided starter has no selected candidate; initialization remains incomplete until an approved external starter or explicit no-external-starter decision is recorded. Proposed or approved deployment records a target, and approval requires a nonblank `approval_reference`. Approval references for budgets, stack, deployment, approved/none starter decisions, skill and MCP resolve to a repository-local JSON approval record. The Sprint 003 validator checks its shape, declared role, action, project/subject scope, destination, budget, source evidence, validity, expiry and revocation. The record explicitly states that authenticity and effective permission are unverified; a manifest field cannot authenticate its author or authorize an external operation.

## Validation responsibilities

| Layer | Enforceable requirements | Not established by that layer |
|---|---|---|
| JSON Schema 2020-12 | Types, required fields, enums, nonblank strings, positive additional budget requiring an approval reference, approved starter provenance/commit/security/compatibility fields, approved components' required metadata, lexical relative path grammar, and the undecided deployment shape. URI formats are explicitly asserted by the validator. | Uniqueness by a nested `id`; whether references resolve; whether an approval is authentic/current/in-scope; whether metadata is truthful; readiness for a particular project state. |
| Sprint 003 deterministic Python validator | Reject duplicate skill/MCP identifiers; resolve local approval records and check declared action, role, scope, budget and temporal state; resolve documentation/security evidence paths within the repository; verify optional evidence hashes and source commit objects; evaluate profile-specific G0/G1/G2 inputs. Missing/unknown evidence fails closed or requires review. | Approval authenticity, source truth, component safety, host OS permissions, GitHub identity or effective repository/platform permission. |
| Filesystem/platform controls | Context Engine path primitives reject absolute paths, traversal and symlink escapes for read references. Write-time TOCTOU/race defense, Windows junction behavior, actual OS/repository permission checks, and merge enforcement remain platform controls or belong to later phases. | A schema, approval JSON or local read-only validator cannot enforce permissions or guarantee platform isolation. |

The schema applies a lexical path pattern to documentation paths. It rejects obvious absolute, drive-rooted, backslash, empty-segment and `.`/`..` forms. This is only early input validation: platform-aware canonicalization, authorized-root comparison, symlink/junction and TOCTOU defenses remain mandatory. JSON Schema is not used for contextual filesystem properties.

## URI format policy

`source` fields carry JSON Schema `format: uri`. The validator registers a local RFC 3986 syntax checker built from Python's standard library because the existing `jsonschema` environment does not register `uri`. Schema inspection rejects any format name that lacks an explicit registered checker; unsupported formats cannot silently pass. This check validates syntax only. It performs no network resolution, safe-scheme policy, or reachability/authenticity check.

## Approved component metadata

Approved external starters require nonblank identifier, source URI, version, license, a 40-character commit, approval reference, compatibility declaration and security review record. An explicit `none` starter decision must not contain external component metadata; it records `none_reason` and a scoped approval reference. `undecided` must not carry candidate/component metadata and remains incomplete for initialization. Approved skills and MCP entries require commit provenance, approval reference and security review; skills require at least one compatible agent, and MCP entries require a compatibility declaration. The runtime validator resolves security review paths and approval JSON, checks local commit identity where available, and reports declared actor authenticity as unverified. Compatibility and security acceptance remain evidence for an independent reviewer, not guarantees produced by the schema.

The version and commit are recorded independently: the commit pins source content; the version is the component's declared release. Provenance and security metadata are not proof of authorization, supply-chain integrity or future safety.

## Readiness gates

The structural schema deliberately does not infer readiness from `project.state`, selected options, or populated fields. Sprint 003 implements a read-only manual-profile evaluator for G0, G1 and G2. It does not implement the global readiness engine or G3-G5.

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

G0 checks profile-required discovery inputs and explicit contradictions. G1 checks the manifest, profile dimensions, decision/deployment/starter applicability and local references. For initialization, G1 accepts either an approved external starter or a structurally complete no-external-starter decision that matches the Discovery register and has a valid scoped declaration; the declaration may still require independent review. G2 requires G0/G1, the configured Python runtime, required acceptance/evidence references and current context when the profile requires them. An activity requiring a declared PO authorization remains `needs_review` if authenticity cannot be established; the evaluator never checks or grants effective platform permissions. Unimplemented G3-G5 return `BLOCKED` with `NOT_IMPLEMENTED`, never `READY`.

Discovery may proceed with undecided deployment, proposed stack and candidate selections. Transition to `ready` is governed by state-specific gates, not by schema validity. Requirements may be conditional on task and project type; the validator must report which gate applies and the evidence used rather than demanding irrelevant fields globally.

## Deferred deterministic checks and fixtures

| Check | Owner phase | Fixture/evidence needed |
|---|---|---|
| Approval authenticity, digital signing and platform permission | Later identity/platform integration phase; no sprint assigned | Unsigned declaration, unavailable actor verification, missing effective permission evidence |
| Approved component identity, compatible runtime/agent, accepted-risk authority and security evidence resolution | Sprint 004 advisors; Sprint 006 registries | Unknown source/commit; incompatible runtime; missing review; accepted-risk without matching PO record |
| G3-G5 readiness gates and generated-project profile rules | Later roadmap phase; no sprint assigned | Unimplemented gate never reports READY; activity-specific risk cases |
| Write-time TOCTOU/race and actual permission checks | Sprint 007 Bootstrap / host platform | Windows junction escape, changed target between preflight and write, denied OS/repository permissions |
| Evidence/provenance invalidation when referenced criteria or artifacts change | Sprint 005 evidence/progress | Changed linked artifact hash; changed criterion revision; unrelated commit that must not invalidate evidence |

Schema version governs shape; SpecForge producer version is separate. Incompatible shape changes increment the schema major version with migration notes and fixtures. Unknown properties fail closed. Migration previews changes and preserves the source and user-owned files.
