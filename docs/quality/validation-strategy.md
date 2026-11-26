# SpecForge Core validation strategy — S001-09

Status: local validation plan under [DC-014](../architecture/adr/0001-approved-baseline.md). Prefer Python standard library; add the smallest justified dependency set. Use `unittest` for initial tests when Core implementation is authorized. Testing effort follows risk and project maturity. CI is optional and never a Sprint 001 prerequisite. Additional spend remains USD 0.

## Test layers by risk

1. **Declarative checks:** JSON/YAML/Markdown syntax, relative links, IDs and references. Validate JSON Schema against its declared Draft 2020-12 meta-schema and validate positive/negative fixtures. For `format: uri`, explicitly enable the URI `FormatChecker` and ensure its dependency is present; annotation-only validation is insufficient.
2. **Unit tests:** pure slug/path normalization, manifest validation and migration mapping, state transition table, progress weights, budget arithmetic, approval scoping and permission policy.
3. **Filesystem contract tests:** traversal, absolute paths, drive/UNC paths, symlink/junction escape, existing/custom collisions, concurrent target change, partial write and rollback. These are critical before bootstrap writes files.
4. **State, approval and recovery:** missing/expired/revoked approval, invalid transition, rejected evidence, relevant vs unrelated commit changes, truncated checkpoint, missing evidence and unknown state. Unknown required state blocks; preserve corrupt source and recover from last known-good Git revision with an incident record.
5. **Context recovery integration:** synthetic Git fixture; checkpoint → new process/session → restore; stale referenced commit/artifact and handoff mismatch.
6. **Agent compatibility (Sprint 006):** same synthetic task across supported adapters; report unsupported differences. Agent output is never the sole oracle.
7. **End-to-end:** one local flow only when unit/integration layers cannot establish readiness-to-bootstrap behavior. Avoid duplicate equivalent end-to-end layers.

## Priorities

- **P0:** path confinement/no overwrite; state and approval rejection; no extra spend or external write without both approval and effective permission.
- **P1:** manifest/schema and migration, readiness, checkpoint/restore, evidence progress, reproducibility.
- **P2:** status display and formatting.

Acceptance is an observable postcondition, not a coverage percentage. A failed P0 blocks release. Add a regression case for each material failure. Manual review covers semantic spec quality, trust boundaries, confidentiality, and whether costs/permissions are described accurately. Use synthetic project data; do not use employer code, third-party confidential data or production credentials.

## Execution and evidence

Start with available built-in tools. Record interpreter and validator versions, dependency/license evidence, URI checker configuration, fixture revision, command and result. Use a local virtual environment for an explicitly authorized validator review; never install globally or commit the environment. Pin dependencies only when implementation scope is authorized and repeat provenance/license review then. Do not introduce an automatic workflow in this baseline. If CI is considered later, estimate cost and request approval first.

Schema can prove shape, enumerations, nonblank values and simple conditional requirements. Semantic cross-record checks and filesystem/platform controls need distinct tests in their responsible sprints; see [manifest contract](../architecture/project-manifest.md). No test runner or validator is implemented as part of this planning document.
