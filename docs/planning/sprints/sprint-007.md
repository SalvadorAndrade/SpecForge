# Sprint 007 — Modular Bootstrap Engine & Independent Project Initialization

**State:** CLOSED administratively on 2026-11-30 after authorized PR #8 squash merge and post-merge continuity validation.
**Merged branch:** `feature/sprint-007-bootstrap-engine` (`3ab30a12a9b806c82332dbec531109da767b1679`)
**Merge commit:** `8421662ea79d76adf2e53e4466c4e1683d29a649`
**Starting main HEAD:** `6b75f56b8f0cca4a0c417c8eb9646142a58cb176`
**Budget:** USD 0 additional.
**Global readiness:** `blocked` (unchanged).
**Sprint readiness:** manual `READY_WITH_LIMITATIONS_MANUAL`; this does not authorize an individual project apply.

## Goal and approved scope

Implement a local-first, stack-neutral and agent-neutral Bootstrap Engine that composes existing Discovery, Readiness, advisor, governance, skills/adapter, Spec/Sprint and Context capabilities. The generated application's stack is independent of SpecForge's Python 3.12+ runtime. React, Node.js and TypeScript receive initial catalog priority without excluding Python, PHP, mobile or other supported stacks.

Separate catalog evaluation, composition validation, plan creation, approval validation, generation and independent-project initialization. Do not recreate existing engines or introduce a competing scoring, approval, readiness or source-of-truth system. Preserve DC-001..DC-036, CF-001..CF-019 and CACCP-001..CACCP-012.

The explicit Product Owner approval and its limits are recorded in [Sprint 007 authorization](../../operations/authorizations/sprint-007-product-owner-approval.md); manual scoped readiness is in [readiness-sprint-007.md](../../operations/readiness-sprint-007.md). The general implementation readiness remains blocked.

## Tasks, weights and acceptance mapping

| Task | Weight | Criterion | Deliverable and evidence |
|---|---:|---|---|
| S007-01 | 8% | CA-007-01 | Versioned contracts, architecture, canonical resource loading and compatibility map to existing engines. |
| S007-02 | 10% | CA-007-02 | Starter catalog with stable IDs, classifications, sources, revisions, rights, dependencies, provenance and explicit UNKNOWN values; no automatic adoption. |
| S007-03 | 7% | CA-007-03 | Independent UI/UX and visual-reference catalog with declarative profiles, types and license-aware evidence; no forced UI. |
| S007-04 | 8% | CA-007-04 | Feature categories/providers, need-based selection states, duplicate prevention and no automatic installation. |
| S007-05 | 12% | CA-007-05 | Deterministic compatibility evaluation for bounded selected compositions, hard conflicts, unknowns and evidence; reuse Sprint 004 rules. |
| S007-06 | 10% | CA-007-06 | Bounded `specforge init` interaction and reproducible JSON profile flow; missing/conflicting inputs and cancellation remain explicit. |
| S007-07 | 10% | CA-007-07 | Read-only digest-bound plan, exact file operations/ownership, stale-plan checks, approval validation and conflict report. |
| S007-08 | 12% | CA-007-08 | Confined local generation with staging, no-clobber semantics, exclusive writes, journals and fault-injection recovery. |
| S007-09 | 8% | CA-007-09 | Independent generated-project identity, selected skills/adapters, governance, valid references and Context Engine recovery. |
| S007-10 | 5% | CA-007-10 | Wheel resources and clean isolated installation outside the checkout with hash-verified dependencies; no global install. |
| S007-11 | 5% | CA-007-11 | Empirical evidence for the pinned real SaaS starter, owned React/Vite/TypeScript profile and local Python automation; report structural, install, type-check, build, startup, HTTP and functional stages separately. |
| S007-12 | 5% | CA-007-12 | Docs, traceability, delivery evidence, independent review handoff and continuity; remains conditional on review and authorized closure. |
| **Total** | **100%** |  |  |

## Dependencies and work sequence

1. S007-01 contracts and architecture precede catalog and engine implementation.
2. S007-02..04 define catalog identities; S007-05 validates their bounded composition.
3. S007-06 consumes existing Discovery answers and catalog/engine reports; it never downloads, installs, writes or applies implicitly.
4. S007-07 binds inputs, approvals, source bytes, catalog/policy digests, destination and file inventory into a deterministic read-only plan.
5. S007-08 revalidates the plan and destination immediately before writes; S007-09 initializes independent governance only after identity/Git baseline exists.
6. S007-10 verifies packaged data; S007-11 runs isolated fixtures; S007-12 records evidence and prepares PR review.

Existing dependencies are Python 3.12+, `argparse`, `unittest`, `jsonschema==4.26.0`, `GitInspector`, `safe_repo_path()`, reference and approval validators, existing schemas/catalogs, `validate_acceptance_catalog()`, Discovery/Readiness, Sprint 004 advisor rules, Sprint 006 skill/adapters and Context Engine. No new permanent dependency is planned.

## Contracts and operating boundaries

- JSON is canonical for schemas, plans, catalogs, lockfiles and evidence; Markdown documents procedures and generated human-readable projections.
- A profile is preference/input, not an approval. Recommendations, approval, readiness, authorization and execution remain separate.
- Plan is read-only and deterministic. Apply requires separately scoped, currently valid approval tied to plan digest, project, destination and operation plus effective local permissions.
- Generate an independent project identity, repository, manifest, `.specforge/lock.json`, instructions, selected skills, context and records. Never copy SpecForge history, identity, approvals, secrets or remote.
- Use source SHA-256 and stable catalog IDs; unknown rights, provenance, security, compatibility, version or cost cannot be treated as verified.
- Preserve user files. Reject traversal, symlink/junction escapes, duplicate normalized/case-fold paths, Git internals, unsupported entries, unexpected source changes and unbounded copies.
- Existing-project multi-file writes are not claimed universally atomic; use a bounded journal and only roll back files demonstrably created by this operation.
- The initial sprint plan limited external starter import to an already available approved local copy. The Product Owner's 2026-11-29 addendum authorizes free source/dependency downloads and isolated local execution only for CA-007-10/11. It does not permit bypassing source controls, running unreviewed scripts/hooks, importing upstream Git history or activating upstream workflows. A synthetic import does not satisfy real-starter evidence.
- MCP candidates stay inactive; no services, paid calls, infrastructure, workflow, global settings or external API operations.
- Structural output, dependency resolution, build, startup and functional behavior are separate evidence states.

## Risks and recovery

| Risk | Control and recovery |
|---|---|
| Existing engines or catalogs diverge | One canonical source per record; explicit adapter/reference layer; compatibility tests against existing consumers. |
| Unknown external rights or source bytes | Keep candidate `UNKNOWN`/`NEEDS_REVIEW`; do not import. Use synthetic structural fixture without claiming external-starter acceptance. |
| User customization or destination race | Plan reports conflicts; apply rechecks identity/plan/destination and uses no-clobber exclusive writes; stop with exact recovery on conflict. |
| Unsafe symlink or filesystem semantics | Fail closed on unsupported entry types or platform-specific containment uncertainty; test symlink/junction cases. |
| Partial materialization | Staging and journal, bounded rollback of only newly created files; report partial rollback honestly. |
| Offline wheel artifacts unavailable | Do not fetch/install tools; record exact missing artifact and leave clean-install criterion pending. |
| Starter scripts or package installation could have side effects | Never execute them during import; setup stays an explicit documented later action. |
| Global readiness and prior Sprint 005 engine limits | Keep global readiness blocked; do not fabricate real G3 or modify Sprint 005 history. |

## Validation strategy

Preserve the previously accepted 249-test baseline and run the full suite after implementation. Also run compileall, Draft 2020-12 meta-validation, output contracts, CLI, registry/compatibility tests, path and ownership adversarial tests, fault injection, packaging and clean-install checks if local offline artifacts allow, independent project fixtures, selected-skill/context recovery, links, `git diff --check`, and scoped secret/personal-path scans. No tests may access the network, call external services, install packages or run an agent. Use fixed dates and synthetic identities where applicable.

Do not run the unrelated full battery after each trivial edit; run focused regressions during implementation and the complete validation at delivery. Record commands, actual counts and every blocked or pending criterion. The implementer does not self-accept architectural criteria.

## Explicit exclusions and stop conditions

No real Numera MX initialization, public distribution/release, migration or automatic upgrade engine, marketplace, arbitrary package dependency solver, all-provider code composition, general external starter acquisition or installation outside the bounded CA-007-10/11 authorization, unreviewed scripts, deployment, MCP activation, new service/database, new permanent dependency, workflow, web UI, autonomous agent orchestration, Advanced roadmap, Sprint 008 planning or implementation. Stop an individual generation on changed plan inputs, invalid/absent approval, destination conflict, uncertain containment, budget/effect expansion, or a partial write that cannot be safely recovered.

### Bounded empirical authorization addendum — 2026-11-29

The Product Owner separately authorized free downloads of verified open-source starter source and official-registry dependencies, installation into isolated environments, and local compile/start/function checks strictly necessary for CA-007-10 and CA-007-11. Additional budget remains USD 0. No permanent SpecForge dependency, paid service, infrastructure, global configuration, production activity, merge, closure, release, Numera MX initialization or Sprint 008 work is authorized. Source review and CA-007-10/11 results are recorded in [the authorization record](../../operations/authorizations/sprint-007-product-owner-approval.md) and [empirical evidence](../../operations/sprint-007-empirical-validation.md).

## Current evidence state

At plan creation, S007-01..S007-12 and CA-007-01..CA-007-12 are pending implementation evidence and independent acceptance. Manual readiness is complete for starting the authorized scope. Sprint 005 limitations remain unchanged; Sprint 006 is closed administratively for its adjusted Core scope, with Claude empirical phases deferred. Global progress remains `UNKNOWN` without an approved cross-sprint baseline.

## Implementation evidence — candidate for independent review

The authorized branch now contains versioned contracts and JSON catalogs, bounded compatibility and planning, a cancelable `init` wizard, approval-bound no-clobber apply, project-specific governance, and project-local Context Engine initialization. Two owned generation profiles are exercised: Python local automation and React/Vite/TypeScript. A constrained third profile archives, but does not integrate or execute, a pinned local Next.js SaaS source supplied by the caller. The synthetic source test does not count as real external-starter validation.

The original pre-remediation evidence and failures remain historical. Under the later authorized H007 remediation, a new React fixture passed strict typecheck, production build, loopback production preview and initial browser render; a new Python fixture passed its local unit test and deterministic CLI. A real pinned SaaS starter imported and built its client, but its upstream server build failed; server-dependent behavior remains unverified. The full suite after functional remediation passed 272 tests, preserving the 268-test baseline and adding four regression methods. The remediated wheel was installed and exercised in a fresh isolated venv. Details are in the [H007 evidence](../../operations/sprint-007-h007-remediation-evidence.md). Sprint 007 remains ACTIVE, independent acceptance and CA-007-12 remain pending, and no Sprint 008 planning is authorized or recorded.

## Authorized R3 remediation and evidence addendum

On 2026-11-29 the Product Owner authorized H007-03..05, alternative real SaaS starter selection and bounded empirical validation, and repetition of affected tests/package/empirical checks. Decisions, acceptance criteria and weights are unchanged. Additional budget is USD 0. Historical Saasy, Next.js, React and Python outcomes remain preserved.

The implementer resolved H007-03..05 and submitted them for independent review. The selected alternative mickasmt/next-saas-stripe-starter is pinned to c6df229ae73c207e87356d5e592779c511a9b56d. Bootstrap imported it as a confined upstream archive; frozen offline install, typecheck, build, loopback startup and public-content/browser navigation passed. This bounded test is not a general Starter Advisor recommendation. Authentication, database, billing and payments remain unverified.

The 275-test suite (272 prior tests plus three regression methods) and compileall passed. The remediated wheel passed isolated installation/runtime checks. CA-007-10 and CA-007-11 are submitted as empirically satisfied for the tested scope, pending independent architectural acceptance. Sprint 007 remains ACTIVE; original weights are unchanged and this addendum does not authorize merge, closure, release or Sprint 008. See the R3 remediation report and machine evidence.

## Authorized R4 remediation addendum — plan integrity, safe materialization and Project Root

On 2026-11-29 the Product Owner authorized H007-06..H007-08 and the explicit `ARCHIVE`/`PROJECT_ROOT` integration strategies, while preserving all historical evidence, approved criteria and task weights. The authorization covers only this bounded remediation and affected empirical revalidation; additional budget remains USD 0. No merge, closure, release, Numera MX initialization, Advanced implementation or Sprint 008 work is authorized.

This addendum does not change S007-01..S007-12 or CA-007-01..CA-007-12. It records the work sequencing: (1) bind a deterministic generation bundle and all plan inputs, (2) revalidate and materialize only that bundle, (3) implement fail-closed destination publication and ownership-aware recovery, (4) extend lock provenance and bounded dependency inventory, (5) retain Archive compatibility and add Project Root overlays, then (6) repeat the installed distribution and fixture checks. Independent architectural review remains the next activity after publication; no acceptance is self-certified.

Implementation and affected empirical validation are complete for R4 on functional commit `65a24227dd522ded264e11e8dedf64d4ed9c8cd5`. The 292-test suite passed (275 prior tests plus 17 methods); new Project Root/Archive, Plan/Apply consistency, concurrent destination safety and dependency inventory evidence is recorded in [the R4 remediation report](../../operations/sprint-007-r4-remediation-evidence.md) and [machine evidence](../../operations/sprint-007-r4-empirical-evidence.json). CA-007-10 is submitted as empirically satisfied for the remediated installed distribution. CA-007-11 is submitted for independent review based on three independent fixtures, with external SaaS limitations preserved. Sprint 007 remains ACTIVE and architectural acceptance remains pending. No scope, criteria, weights, readiness policy, or global progress have changed.

## R5 Feature Freeze addendum — H007-09 only

On 2026-11-29 the Product Owner authorized the bounded R5 correction for H007-09, focused regressions, affected functionality validation, and documentation/continuity updates. Feature Freeze is effective. The authorization preserves DC-001..DC-044, all CA-007 criteria and weights, historical evidence, and the existing R1..R4 implementation. It does not authorize feature work, new starters/providers, dependencies, infrastructure, merge, sprint closure, release, Numera MX, Advanced or Sprint 008.

H007-09 requires the Git index and every Bootstrap commit tree to match the approved materialization inventory plus the exact permitted journal and Context Engine recipes. Any mismatch must stop with recovery required; committed history is preserved. See the [R5 evidence](../../operations/sprint-007-r5-h007-09-evidence.md) and [Product Owner authorization](../../operations/authorizations/sprint-007-product-owner-approval.md). This sentence records R5 state at that point; current closure status is recorded below.

## Authorized merge and administrative closure — 2026-11-30

The Product Owner authorized a final documentation-only README improvement, squash merge of PR #8, post-merge continuity validation and administrative closure. The Spanish root README was redesigned before merge. The pre-merge README commit was `3ab30a12a9b806c82332dbec531109da767b1679`; the final documentation pass changed only `README.md`. The optional `README.en.md` was deferred to keep closure focused.

PR #8 was squash-merged into `main` as `8421662ea79d76adf2e53e4466c4e1683d29a649`. Sprint 007 is CLOSED administratively under the explicit Product Owner authorization, subject to the recorded post-merge continuity result. The prior R6 checkpoint remains intact and now reports `COMMIT_NOT_ANCESTOR` after the squash; a new checkpoint and handoff are generated from `main` for the post-merge state.

R6's 300-test suite and isolated installed-distribution CLI evidence remain the executed functional evidence; broad functional tests were not rerun for the README-only pass. The merge and administrative closure do not assert `G3 READY`, release readiness, global progress, or a new independent architectural acceptance of H007-10. The prior 95% architectural acceptance reference is retained as pre-merge history and was not recalculated here. Global implementation readiness remains `blocked`, global progress remains `UNKNOWN`, Core v0.1.0 is not released, and Sprint 008 remains NOT_STARTED and unauthorized. See the [closure evidence](../../operations/sprint-007-closure-evidence.md).


## Post-closure acceptance reconciliation — 2026-11-29

The Product Owner reports that the architect accepted H007-01..H007-10 and CA-007-01..CA-007-11 at 95% weighted pre-merge acceptance and considered CA-007-12 conditional on authorized merge and post-merge continuity. The authorized merge was completed. The current implementer verified continuity evidence and submits CA-007-12 for independent confirmation; no final percentage is self-calculated. Sprint 007 remains closed administratively. This documentary reconciliation does not reopen implementation or change any original criteria or weights.

## Subsequent private Core release — 2026-11-30

The separately authorized SpecForge Core v0.1.0 private pre-release was published after Sprint 007's administrative closure. This is a release activity, not a reopening of Sprint 007. The Product Owner-reported 95% pre-merge acceptance, implementer-verified CA-007-12 continuity evidence, administrative closure and pending final independent confirmation remain distinct; see [release evidence](../../operations/releases/v0.1.0-evidence.md). Global implementation readiness remains `blocked`, global progress remains `UNKNOWN`, and Sprint 008/Numera MX remain unauthorized.
