# Sprint 003 — Discovery & Readiness Gate

Status: `ACTIVE` under the Product Owner's explicit Sprint 003 authorization in the kickoff brief. This is a sprint-specific authorization and manual readiness record; global `framework.yaml` readiness remains `implementation: blocked`. No Sprint 004 work, merge, or sprint closure is authorized.

## Baseline and scope

- Repository: `SalvadorAndrade/SpecForge`; base `main` at `61bf911c79044437d64f04852c0e14c0696c92d4`.
- Work branch: `feature/sprint-003-discovery-readiness`.
- Objective: deterministic, local Discovery and G0/G1/G2 Readiness capability for SpecForge Core.
- Budget: USD 0 additional spend.
- Baseline: Python 3.12+, existing `argparse`, `unittest`, and `jsonschema==4.26.0`; standard library preferred.
- Out of scope: G3–G5, Sprint 004 advisors, Numera MX, external services, databases, embeddings, model APIs, new MCP, CI workflows, public distribution, orchestration, merge, and Sprint 004.
- The approved Project Manifest remains canonical at `schemas/project-manifest.schema.json`; no manually maintained schema copy is allowed.

## Tasks, weights, dependencies, and evidence

| Task | Weight | Dependencies | Completion evidence |
|---|---:|---|---|
| S003-01 Discovery contract and fixtures | 10% | None | Versioned Draft 2020-12 schema, ownership/reference documentation, valid/incomplete fixtures and schema tests |
| S003-02 Progressive deterministic capture | 10% | S003-01 | Missing/optional/blocking questions and explicit contradictions; approved decisions preserved; no inferred approvals |
| S003-03 Project Manifest Validator | 15% | Existing S001 schema and runtime | Canonical schema checked against meta-schema; explicit URI format policy; structural and semantic validation tests |
| S003-04 Reference and evidence validator | 10% | Existing Context Engine primitives | Synthetic repository tests for existence, confinement, symlink/traversal, identity and digest changes |
| S003-05 G0/G1/G2 readiness | 20% | S003-01..04 | Deterministic gate reports with applicability, stable check IDs, evidence, reasons, owner and recovery; G3–G5 never READY |
| S003-06 Approval evidence contract | 10% | S003-01, S003-03, S003-05 | Contract and tests for scope, actor/role declaration, operation, destination, budget, validity, expiry and revocation; no authentication/permission claim |
| S003-07 Context Engine integration | 5% | S003-04, S003-05 | Read-only restore/audit integration and stale-context tests without a second persistence source |
| S003-08 CLI | 5% | S003-02..07 | Stable JSON/text output and exit codes; existing Sprint 002 commands retained |
| S003-09 Tests and regressions | 10% | S003-01..08 | Prior 54 tests retained and passing; positive, negative, adversarial, multi-profile tests |
| S003-10 Documentation and dogfooding | 5% | S003-01..09 | Blocked and sufficiently prepared fixture demonstrations, docs, traceability, checkpoint and handoff |
| **Total** | **100%** | | |

## Acceptance criteria

| Criterion | Required result | Evidence target |
|---|---|---|
| CA-003-01 | Versioned Discovery contract and valid/incomplete fixtures | Schema, docs, tests |
| CA-003-02 | Progressive capture without invented requirements or premature technical decisions | Discovery operation tests |
| CA-003-03 | Structural and semantic validation using the approved canonical manifest schema | Schema and validator tests |
| CA-003-04 | Confined references with evidence of relevant content changes | Reference tests |
| CA-003-05 | Deterministic, explainable, applicability-aware G0/G1/G2 results | Gate tests for multiple profiles |
| CA-003-06 | Missing, expired, revoked or out-of-scope approval never grants implicit authority | Approval tests |
| CA-003-07 | Context integration detects stale evidence without duplicating source of truth | Restore/audit integration tests |
| CA-003-08 | Functional structured CLI with Sprint 002 compatibility | CLI tests |
| CA-003-09 | Existing 54-test suite preserved and new adversarial tests pass | Full local unittest run |
| CA-003-10 | Dogfooding, coherent docs, AC-004 traceability and verifiable checkpoint/handoff | CLI evidence and generated artifacts |

Global AC-001..AC-011 remain in force. Sprint 003 implementation of AC-004 requires independent review before acceptance. Implementation progress, test evidence, and independent acceptance are reported separately.

## Risks and controls

- The current `FormatChecker` inventory has no built-in `uri` checker. First evaluate a strict standard-library checker registered explicitly as `uri`; do not install a new permanent dependency without Product Owner approval. If it cannot meet the contract, block that subtask and report evidence.
- The manifest validator must read the one canonical schema and must not allow package/runtime copies to drift.
- Schema validity is not readiness; readiness is not authorization. Unknown authenticity or effective platform permission produces review/blocking, never implicit approval.
- Filesystem checks must reuse Context Engine confinement primitives; no remote evidence resolution or writes from evaluation.
- General readiness remains globally blocked; only this explicitly authorized sprint's local manual scope is active.

## Progress record

| Dimension | Initial state | Rule |
|---|---|---|
| Implementation | 100% implementation evidence recorded for S003-01..S003-10 on the feature branch | Weighted task evidence only; this is implementation progress, not sprint closure |
| Validation | Python 3.12.13; `jsonschema==4.26.0`; 73 tests passed, 0 failed, 0 skipped; `compileall`, Draft 2020-12 meta-schema checks, CLI cases, synthetic Context Engine integration, and wheel inclusion/hash of the canonical manifest schema passed | Only commands actually run are listed; no dependency installed |
| Independent acceptance | 0% at publication preparation | Implementer cannot self-accept AC-004 or other independent review criteria; acceptance is awaiting the architect |
| Blockers | No implementation blocker identified | The built-in URI checker lacked a `uri` format; the project registered and tested a strict standard-library checker without adding dependencies. Approval authenticity/effective platform permission remain explicitly unverified by design. |

Dogfooding on the SpecForge repository with synthetic fixtures: incomplete G0 returned `BLOCKED` (exit 5); the sufficiently prepared automation `local_read` profile returned G0/G1/G2 `READY`; all reports kept authorization false and permissions unchecked. `manifest validate` returned `VALID` for the structurally and semantically valid discovery fixture; requesting G3 returned `BLOCKED` / `NOT_IMPLEMENTED`. Approved-component fixtures return G1 `NEEDS_REVIEW` because unsigned actor authenticity cannot be verified. The current checkpoint and handoff are generated by the CLI, stored as immutable history and referenced by `.specforge/context/current.json`; their restore, audit, digest and handoff-integrity results are verified below in the final context record.

Planning HEAD: `61bf911c79044437d64f04852c0e14c0696c92d4`. Sprint-specific readiness is recorded in [readiness-sprint-003.md](../../operations/readiness-sprint-003.md). Historical checkpoints and handoffs are immutable; update current context only through the Context Engine CLI.
