# Sprint 004 — Stack, Deployment, Starters & Cost Governance

Status: `CLOSED — IMPLEMENTATION COMPLETE; FINAL ACCEPTANCE 100% AFTER CA-004-10`. The Product Owner approved the architecture and implementation scope on 2026-11-27 and later authorized the conditional squash merge of PR #5. The PR was squash-merged as `47de961f034197e91595b2b67491979d80b3185a`; the post-merge Context Engine recovery gate passed on `main`. Delivery and closure evidence are in [the Sprint 004 delivery report](../../operations/sprint-004-delivery-evidence.md). The manual sprint-specific readiness assessment is in [readiness-sprint-004.md](../../operations/readiness-sprint-004.md). Global `framework.yaml` implementation readiness remains `blocked`; this sprint closure does not change it. Sprint 005 remains `not_started` and is not authorized by this closure.

## Goal and authorized scope

Build local, deterministic, explainable and reusable advisors for technology stacks, deployment modes, starters/reuse, CI/CD cost and AI resource planning. Recommendations use explicit requirements, constraints, dated versioned catalog evidence, risks, costs and compatibility. They do not make final decisions, approve components, grant permissions, modify manifests, install or run third-party code, provision infrastructure, invoke external services, or activate workflows.

The original authorization covered local work, commits, publication of `feature/sprint-004-advisors-cost-governance`, and one Draft PR to `main`. A later explicit Product Owner instruction separately authorized closure and squash merge of PR #5, conditioned on final continuity checks. Sprint 005, additional spend, public distribution, dependencies beyond the existing baseline, services, infrastructure, workflow changes, MCP, APIs and external execution remain unauthorized. Additional budget: **USD 0**.

## Baseline and contracts

- Python 3.12+, `argparse`, `unittest`, `pyproject.toml`, existing `jsonschema==4.26.0` and Draft 2020-12.
- Prefer standard-library code; JSON contracts and catalogs are canonical, Markdown is explanatory documentation. Do not maintain duplicate YAML/JSON catalogs.
- Reuse Discovery/Manifest/Readiness, approval and reference contracts, Context Engine, Git Inspector and AI Resource Governance. Do not create a parallel validation engine or readiness source of truth.
- Advisors are read-only and local. Runtime evaluation must not require internet access.
- Missing evidence, prices, entitlements, versions, licenses or capabilities stays `UNKNOWN`; unknown is not zero or approval.
- Candidate facts identify source, observation date, revision/version when applicable, validity, evidence state, limitations and evidence coverage/confidence.
- No benchmark, commercial price, quota, license or compatibility fact may be invented. External research may consult official sources; it does not authorize download, install, execution or purchase.

## Tasks, weights, dependencies and evidence

| Task | Weight | Dependencies | Completion evidence |
|---|---:|---|---|
| S004-01 Contracts and catalogs | 10% | Existing JSON Schema/Manifest/Readiness conventions | Versioned schemas/catalogs for evaluation, candidate, evidence, criteria, constraints, results, costs/quotas and compatibility; provenance, validity and explicit unknowns; one canonical format/source |
| S004-02 Shared multicriteria engine | 15% | S004-01 | Deterministic structural/semantic checks, hard constraints, compatibility, weighted comparison, evidence coverage, uncertainty, explicit ties and stable outcome statuses |
| S004-03 Stack Advisor | 15% | S004-01..02 | Complete architecture candidates and synthetic independent projects whose requirements produce differentiated, justified recommendations; no universal stack or unsupported performance claim |
| S004-04 Deployment Advisor | 10% | S004-01..03 | Local, on-premise, VPS, PaaS, serverless, managed cloud and hybrid alternatives evaluated only where applicable; compatibility, operations, risks and unknown costs exposed |
| S004-05 Starter Advisor and reuse | 15% | S004-01..04 | Official-source candidate evidence and per-feature reuse matrix; compatible/partial/missing/unknown distinctions; from-scratch/no-starter is a valid explicit decision; no external code execution |
| S004-06 CI/CD Governance | 10% | S004-01..02 and existing approvals | Local low/base/high estimate and base/proposed plan audit; shared quota, runner-specific factors/rates, uncertainty, budget and incremental-cost handling; no workflow generation |
| S004-07 AI Resource Governance | 10% | Existing AI governance contract; S004-01..02 | Provider-neutral bounded task plan, capability/consumption unknowns, iteration/retry/time limits, budget, escalation and stop conditions; no runtime monitoring or API call |
| S004-08 Manifest and Readiness integration | 5% | S004-02..07; Sprint 003 contracts | Candidates/recommendations/proposals/approvals/readiness/execution remain separate; compatible references without mutation or weaker minimum gates |
| S004-09 Tests and regressions | 5% | S004-01..08 | All existing 83 tests retained; proportional positive, negative and adversarial regressions; fixed test dates; no network-dependent suite |
| S004-10 Documentation, CLI and continuity | 5% | S004-01..09 | Stable compatible CLI, docs/examples/traces, local validations, actual fixture evidence, Context Engine checkpoint/handoff and Draft PR evidence |
| **Total** | **100%** | | |

## Acceptance criteria

| Criterion | Required result | Evidence target |
|---|---|---|
| CA-004-01 | Versioned contracts and catalogs carry provenance, validity, evidence state, coverage and explicit unknowns | Schema/meta-schema validation, catalog fixtures and canonical-source check |
| CA-004-02 | Shared engine is deterministic and rejects invalid weights/IDs/non-finite scores; hard incompatibilities are excluded before scoring | Unit tests for constraints, unknown required values, coverage, ties, rounding and repeatability |
| CA-004-03 | Independent projects with different requirements yield differentiated whole-stack recommendations | Synthetic Fixture A, B and C results with cited rationale and evidence boundaries |
| CA-004-04 | Deployment suggestions respect task applicability, stack compatibility, operations and evidence sufficiency | Compatible/incompatible/unknown deployment cases; no deployment required when not applicable |
| CA-004-05 | Starter and build-own choices are compared for provenance, feature fit, license, security, dependencies and total cost | Official-source catalog, per-feature outcomes, incomplete-evidence review and no-starter case |
| CA-004-06 | CI/CD estimates distinguish project usage, shared quota, runner factors, baseline/proposed plan, incremental and total spend | Reproducible Decimal-based low/base/high examples, UNKNOWN cases and unauthorized-cost rejection |
| CA-004-07 | AI plans are provider-neutral, bounded, uncertainty-aware and do not authorize extra spend or switch providers automatically | Valid/invalid plans for unknown capability/quota, retry ceilings, escalation and stop conditions |
| CA-004-08 | Integration preserves Manifest/Readiness minimums and separates recommendations from decisions and operations | Cross-contract regressions; no manifest mutation or implicit approval |
| CA-004-09 | Existing 83 tests remain passing and risk-proportional regressions cover core behavior without external services | Full `unittest` suite and per-suite results |
| CA-004-10 | CLI, documentation, traceability and continuity are verifiable and compatible with existing commands | CLI tests, links/schema checks, final checkpoint/handoff, restore/audit/handoff verification |

## CLI target

Maintain existing commands. Provide `specforge advise {stack,deployment,starter,architecture} --input evaluation.json --json`, `specforge cicd {estimate,audit} --input cicd-plan.json --json`, and `specforge ai plan --input ai-task.json --json`. Any deviation requires a compatibility reason in docs and tests. Reads are local and side-effect-free.

## Required synthetic fixtures

- **A — SaaS web inspired by Numera MX:** filters, synthetic data generation, CSV export and simulated payments; no subscriber data and no real pilot implementation.
- **B — Mobile loyalty app:** mobile client, QR, backend and Wallet compatibility if applicable; no real app or provider connection.
- **C — Local automation:** file processing and offline operation without mandatory cloud services.

Fixtures must be explicitly synthetic and separate from investigated catalogs. No winner is predetermined.

## Initial candidate taxonomy

These are bounded comparison candidates, not approved defaults or exhaustive ecosystems: TypeScript/Node.js, Python, PHP, Go, .NET, static architectures, mobile clients and local automation; deployment modes local, on-premise, VPS, PaaS, serverless, managed cloud and hybrid; external starters Wasp Open SaaS, Next.js SaaS Starter, Laravel React/Vue/Livewire/Svelte Starter Kits, and Full Stack FastAPI Template. Minimal/no external starter and from-scratch are explicit alternatives. Each candidate may be omitted when it does not apply; unknown fit, version, license, cost or safety is not inferred. The starter candidates' dated, pinned source evidence is in [advisor and cost governance](../../architecture/advisors-and-cost-governance.md).

## Risks and controls

| Risk | Control / stop condition |
|---|---|
| Stale or unproven product facts | Date/source/revision every volatile fact; mark UNKNOWN when source does not establish it; no stale fact presented as current |
| Unknown cost, quota or entitlement mistaken for free | Decimal arithmetic, distinguish unknown/included/metered/seat/credit, reject remote spend when positive/unknown against USD 0 |
| Weighted average hides hard incompatibility | Apply mandatory constraints and compatibility before scoring; preserve each exclusion reason |
| Unequal evidence coverage creates misleading ranking | Report coverage separately; do not rank materially incomparable coverage; return NEEDS_REVIEW |
| Starter source treated as proof of safety/license | Verify each property independently from official source/revision; unknown stays candidate/review; no clone/download/install/run |
| Recommendations confused with approval/readiness | Read-only outputs and explicit status/authority semantics; reuse Sprint 003 gates without writes |
| Scope expansion into later sprints | No bootstrap, installers, real project generation, G3–G5, Spec Engine, manager, workflows, MCP, services, APIs, hooks, dashboard or loops |

## Validation strategy

Use local `unittest`, `compileall`, existing Draft 2020-12 validator, CLI subprocess tests, fixtures with fixed dates, synthetic compatibility/cost scenarios, schema and relative-link checks, `git diff --check`, and repository secret/personal-path review. The test suite must not query external services. Official research may use primary public sources outside test execution. No dependency installation or spend is allowed. Record actual environment limits and distinguish executed, verified, PO-reported and pending evidence.

## State and acceptance

## Closure record

- **Sprint:** `CLOSED`; implementation complete; all ten acceptance criteria accepted at final **100%** after CA-004-10 continuity verification.
- **Pre-merge acceptance:** the independent architect accepted H004-01..H004-07 and CA-004-01..CA-004-09 at weighted **95%** on audited HEAD `34feb74269bc5cadd8c27cf8f255bb706f76afe4`. The architect's review was static/read-only and did not rerun 159 tests or recalculate the R1 checkpoint digests. The implementer separately reran the complete suite with 159 passed, 0 failed, 0 skipped.
- **Closure authorization and merge:** the PO explicitly authorized conditional closure/squash merge. PR #5 merged to `main` as `47de961f034197e91595b2b67491979d80b3185a`.
- **CA-004-10:** accepted after the synthetic squash continuity reproduction and post-merge `main` recovery returned restore `READY`, context-audit `READY`, and handoff `VALID`, with verified SHA-256 and no implicit permissions. The definitive checkpoint/handoff identifiers and post-publication verification are in the GitHub PR #5 closure record.
- **Current global state:** `framework.yaml` readiness remains `implementation: blocked`; Sprint 005 remains `not_started` and was not planned or initiated.
- **Deferred:** complete wheel installation in a new environment remains assigned to Sprint 007; AC-002 ChatGPT conversation continuity and AC-003 Codex/Claude parity remain pending in their existing phases.
