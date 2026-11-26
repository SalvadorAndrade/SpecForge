# Validación y pruebas de SpecForge Core — S001-09 proposal

Status: plan only. No test implementation/workflow in Sprint 001. Initial additional spend remains USD 0; no hosted runner required.

## Test layers by risk

1. **Static declarative checks:** JSON/YAML/Markdown syntax, JSON Schema meta-schema, required links/IDs, schema/fixture positives and negatives. Use existing tools first; choose dependency only after runtime ADR approval.
2. **Unit tests:** pure slug/path normalization, manifest migration mapping, state transition table, progress weights, cost arithmetic, permission policy. Keep each rule deterministic and small.
3. **Filesystem contract tests:** property-based/adversarial cases for traversal, absolute paths, symlink escape, pre-existing/custom collisions, concurrent target, partial write/rollback. These are critical because bootstrap writes files.
4. **State corruption/recovery:** truncated/invalid checkpoint, missing evidence and unknown state must block; preserve corrupt input and restore last known-good Git revision with an incident record.\n5. **Context recovery integration:** clean Git fixture; checkpoint → new process/session → restore; test stale commit and handoff mismatch.
6. **Agent compatibility tests (006): same synthetic fixture and task across Codex/Claude; report unsupported differences; do not use agent output as sole oracle.
7. **End-to-end:** only a single local workflow if unit/integration layers do not prove readiness-to-bootstrap behavior. No repeated equivalent E2E layers.

## Priorities

P0: path confinement/no overwrite; state/approval rejection; no spend/external write without approval. P1: manifest/schema and migration, readiness, checkpoint/restore, evidence progress. P2: display/status formatting. Tests use synthetic projects/data; no production credentials or real customer content.

Acceptance is observable postcondition, not coverage percentage. A failed P0 blocks release. Add regression case for each material failure. Manual review covers semantic spec quality, trust boundaries and whether costs/permissions are described accurately.

## Execution strategy

Local-first test command is proposed for later implementation; no CI workflow in baseline. If CI is considered in future, estimate Actions cost first, use minimal triggers and permissions, and get approval. Keep output reproducible; record runtime/tool version, seed, fixture commit and results. Do not claim coverage until evidence exists.
