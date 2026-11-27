# Sprint 003 — Discovery & Readiness Gate

Status: `ACTIVE — PRE-MERGE ACCEPTANCE RECORDED (95%)`. The Product Owner reports that the architect accepted H003-01..H003-07 and CA-003-01..CA-003-09 on audited HEAD `301ab72ebfc8fff1c24ef3991d6047f59cffe4f5`. The Product Owner explicitly authorized closure and squash merge of PR #4, conditional on final continuity validation. Sprint 003 remains active until the merge and post-merge continuity evidence are verified; CA-003-10 is conditional. Global `framework.yaml` readiness remains `implementation: blocked`. Sprint 004 is not authorized, planned, or started. See [Sprint 003 closure evidence](../../operations/sprint-003-delivery-evidence.md).

## Baseline and scope

- Repository: `SalvadorAndrade/SpecForge`; base `main` at `61bf911c79044437d64f04852c0e14c0696c92d4`.
- Work branch: `feature/sprint-003-discovery-readiness`.
- Objective: deterministic, local Discovery and G0/G1/G2 Readiness capability for SpecForge Core.
- Budget: USD 0 additional spend.
- Baseline: Python 3.12+, existing `argparse`, `unittest`, and `jsonschema==4.26.0`; standard library preferred.
- Out of scope: G3–G5, Sprint 004 advisors, Numera MX, external services, databases, embeddings, model APIs, new MCP, CI workflows, public distribution, orchestration, and Sprint 004.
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

## Architecture remediation H003-01..H003-07

This remediation continued the existing Sprint 003 scope on PR #4. It did not create new weighted sprint tasks or change the original S003/CA-003 weights. The architect's independent acceptance on audited HEAD `301ab72ebfc8fff1c24ef3991d6047f59cffe4f5` is reported by the Product Owner; the acceptance record and synthetic continuity evidence are in [Sprint 003 closure evidence](../../operations/sprint-003-delivery-evidence.md). Closure remains conditional on the authorized squash merge and post-merge validation.

| Finding | Remediation evidence required | Current implementation record |
|---|---|---|
| H003-01 | `src/specforge/readiness.py` activity/risk minimums and policy categories; negative profile and non-applicable-control regressions in `tests/test_discovery_readiness.py` | Accepted by architect on audited HEAD `301ab72ebfc8fff1c24ef3991d6047f59cffe4f5`; verdict reported by PO |
| H003-02 | Exact acceptance-catalog contract and confined CLI input in `src/specforge/acceptance.py`, `src/specforge/schemas/acceptance-catalog.schema.json`, and independent-project API/CLI regressions | Accepted by architect on audited HEAD `301ab72ebfc8fff1c24ef3991d6047f59cffe4f5`; verdict reported by PO |
| H003-03 | Historical commit existence, ancestry and blob digest in `src/specforge/references.py` / `src/specforge/git/inspector.py`; historical mismatch and dirty-worktree regressions | Accepted by architect on audited HEAD `301ab72ebfc8fff1c24ef3991d6047f59cffe4f5`; verdict reported by PO |
| H003-04 | Declared-input fingerprint plus effective evaluation identity containing result status and observed evidence/context digests and validation statuses; re-evaluation regressions | Accepted by architect on audited HEAD `301ab72ebfc8fff1c24ef3991d6047f59cffe4f5`; verdict reported by PO |
| H003-05 | Canonical manifest schema read from SpecForge source/package and evaluated-project override rejection plus installed-package fallback regressions | Accepted by architect on audited HEAD `301ab72ebfc8fff1c24ef3991d6047f59cffe4f5`; verdict reported by PO |
| H003-06 | Canonical [CACCP](../../../context/protocols/continuity.md), agent adapters and recovery procedures; provider claims bounded to reported/verified evidence | Accepted by architect on audited HEAD `301ab72ebfc8fff1c24ef3991d6047f59cffe4f5`; verdict reported by PO |
| H003-07 | `framework.yaml` and roadmap show S002 closed, S003 active with acceptance pending, S004 not started, global readiness blocked | Accepted by architect on audited HEAD `301ab72ebfc8fff1c24ef3991d6047f59cffe4f5`; verdict reported by PO |

CACCP-001..CACCP-012 are policy rules, not new functional subsystems. CACCP records the Product Owner's favorable report of new-session Codex recovery as **reported** evidence. It does not claim independent cross-conversation ChatGPT recovery or Codex/Claude parity before Sprint 006.

### Second review and targeted corrections

The Product Owner reports the final independent architectural verdict: H003-01..H003-07 and CA-003-01..CA-003-09 accepted at 95% weighted acceptance against `301ab72ebfc8fff1c24ef3991d6047f59cffe4f5`. Earlier acceptances of H003-02, H003-03, H003-05, H003-06 and H003-07 against `adae776728708c4f39dbe3bae9f62df9ce523781` are historical. H003-01-R1 keeps implementation/initialization minimums non-waivable and routes conditional exceptions to independent review. H003-04-R1 binds the effective evaluation identity to result status and observed evidence/context digests and validation states. The current verdict is classified as **PO-reported** because GitHub's PR review API returned no submitted review object in this closure attempt. Implementation evidence and acceptance are tracked separately. CA-003-10 remains conditional on successful post-merge continuity validation.

## CA-003-01..CA-003-10 implementation evidence

The entries below track evidence prepared by the implementer; they do not record independent acceptance. The original S003 task weights above remain unchanged.

| Criterion | Evidence prepared | State |
|---|---|---|
| CA-003-01 | Versioned Discovery schema and valid/incomplete/invalid fixtures; schema and discovery tests | Architecturally accepted on audited HEAD `301ab72ebfc8fff1c24ef3991d6047f59cffe4f5`; verdict reported by PO |
| CA-003-02 | Progressive Discovery evaluation, deterministic missing-field questions and contradiction tests; activity minimum fields resist reference-backed `not_applicable`, while profile-added fields require independent review | Architecturally accepted on audited HEAD `301ab72ebfc8fff1c24ef3991d6047f59cffe4f5`; verdict reported by PO |
| CA-003-03 | Canonical manifest schema validation, URI-format check and altered-project-schema rejection tests | Architecturally accepted on audited HEAD `301ab72ebfc8fff1c24ef3991d6047f59cffe4f5`; verdict reported by PO |
| CA-003-04 | Confined reference validation, historical blob SHA-256, ancestry/object checks and stale/dirty regressions | Architecturally accepted on audited HEAD `301ab72ebfc8fff1c24ef3991d6047f59cffe4f5`; verdict reported by PO |
| CA-003-05 | Activity/risk minimum policy, explicit non-waivable/conditional controls, stable gate checks, non-applicable cases and G3–G5 blocked results | Architecturally accepted on audited HEAD `301ab72ebfc8fff1c24ef3991d6047f59cffe4f5`; verdict reported by PO |
| CA-003-06 | Approval scope, role, destination, validity, expiry/revocation tests; authenticity and permission remain unverified | Architecturally accepted on audited HEAD `301ab72ebfc8fff1c24ef3991d6047f59cffe4f5`; verdict reported by PO |
| CA-003-07 | Context Engine restore integration and stale/relevant-reference regressions without a second persistence source | Architecturally accepted on audited HEAD `301ab72ebfc8fff1c24ef3991d6047f59cffe4f5`; verdict reported by PO |
| CA-003-08 | Structured readiness CLI, project-confined acceptance catalog option and existing command compatibility tests | Architecturally accepted on audited HEAD `301ab72ebfc8fff1c24ef3991d6047f59cffe4f5`; verdict reported by PO |
| CA-003-09 | Full local unittest suite including not-applicable bypass and evidence-observation identity regressions on synthetic repositories | Architecturally accepted on audited HEAD `301ab72ebfc8fff1c24ef3991d6047f59cffe4f5`; verdict reported by PO |
| CA-003-10 | CACCP, operations/architecture docs, branch checkpoint and handoff; post-merge recovery and final closure evidence | Conditional; requires successful authorized merge and post-merge continuity validation |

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
| Validation | Previous checkpoint: 80 tests. Targeted corrections: full `.venv/bin/python -m unittest discover -s tests` ran 83 tests, 0 failed, 0 skipped on Python 3.12.13 with existing `jsonschema==4.26.0`; focused acceptance-observation regression and `compileall` passed. Relative Markdown links in 3 changed documents and `git diff --check` passed; changed-file secret/personal-path scan found no matches | Earlier 73/80-test results remain historical evidence; latest 83-test and listed checks were executed for this remediation; no dependency installed |
| Independent acceptance | 95% weighted architectural acceptance reported by PO on audited HEAD `301ab72ebfc8fff1c24ef3991d6047f59cffe4f5`; CA-003-10 conditional | Architect acceptance is attributed as PO-reported because no GitHub PR review object was returned by the review API. CA-003-10 can be satisfied only by the post-merge continuity evidence; this is not yet sprint closure |
| Blockers | No implementation blocker identified | The built-in URI checker lacked a `uri` format; the project registered and tested a strict standard-library checker without adding dependencies. Approval authenticity/effective platform permission remain explicitly unverified by design. |

Dogfooding on the SpecForge repository with synthetic fixtures: incomplete G0 returned `BLOCKED` (exit 5); the sufficiently prepared automation `local_read` profile returned G0/G1/G2 `READY`; all reports kept authorization false and permissions unchecked. `manifest validate` returned `VALID` for the structurally and semantically valid discovery fixture; requesting G3 returned `BLOCKED` / `NOT_IMPLEMENTED`. Approved-component fixtures return G1 `NEEDS_REVIEW` because unsigned actor authenticity cannot be verified. The latest checkpoint and handoff for this R1 delivery are generated by the CLI and stored as immutable history; their identifiers, digest and post-persistence restore/audit results are recorded in the updated PR #4 description.

Planning HEAD: `61bf911c79044437d64f04852c0e14c0696c92d4`. Sprint-specific readiness is recorded in [readiness-sprint-003.md](../../operations/readiness-sprint-003.md). Historical checkpoints and handoffs are immutable; update current context only through the Context Engine CLI.
