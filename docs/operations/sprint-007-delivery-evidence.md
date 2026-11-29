# Sprint 007 — Delivery Evidence

**State:** ACTIVE; implementation and independent acceptance pending.
**Authorized branch:** `feature/sprint-007-bootstrap-engine`
**Starting `main`:** `6b75f56b8f0cca4a0c417c8eb9646142a58cb176`
**Draft PR:** [#8 — Sprint 007: Modular Bootstrap Engine](https://github.com/SalvadorAndrade/SpecForge/pull/8), open as Draft against `main`.
**Initial implementation commit:** `77ddc72f4aaa122db2bf81db3cb1aa4c23070559` (branch continues with this evidence update and final continuity artifacts).
**Additional budget:** USD 0.

This file is an append/updateable delivery ledger, not acceptance. It distinguishes this implementer's executed/verified evidence from Product-Owner-reported history and pending independent checks. No sprint closure, merge, release, public distribution or real-pilot initialization is authorized.

## Recovery and authorization — executed

| Check | Result |
|---|---|
| Repository / remote | `SalvadorAndrade/SpecForge`; `origin` is `https://github.com/SalvadorAndrade/SpecForge.git`. |
| Account | Connected GitHub identity verified as `SalvadorAndrade`. |
| Initial `main` | Local, `origin/main` tracking ref and live remote ref matched `6b75f56b8f0cca4a0c417c8eb9646142a58cb176`. |
| Initial tree | Clean on `main`; authorized branch `feature/sprint-007-bootstrap-engine` created from that exact HEAD. No prior local or remote branch existed. |
| Sprint 006 checkpoint | `chk-4f23ec09c4d3`; SHA-256 matched `fbcc59313e0e6eaf80a01800bde499870502462b2809f72b7a4829ecd544d90e`; all 14 linked reference hashes matched. |
| Sprint 006 handoff | `hof-98d1b676c6ba`; file SHA-256 matched `8be4773480fd4466b4077d7582ee3917f63a38985db27e2cd918f37c302a705836`; canonical digest matched `16cbf9c8c786ce014a9ce7fe5ec63fe36fbaa3a52badfe92261be12cb87bf924`; source checkpoint matched and `allowed_operations` was empty. |
| Branch-specific recovery | On synchronized `main`, restore/audit/handoff had been verified as ready/ready/valid. After switching to the authorized feature branch, the old main-bound checkpoint and handoff correctly returned `NEEDS_REVIEW`/`BRANCH_CHANGED`; this was a context-scope change, not an integrity failure or permission. A branch-bound Sprint 007 checkpoint and handoff were subsequently persisted and verified; see the final continuity section and Draft PR description. |
| Previous Sprint 006 final acceptance | The Product Owner reports independent architect verification and CA-006-10 acceptance. The queried PR #7 review/comment timeline returned no formal review submission. The report is therefore retained as PO-reported; this implementer independently recomputed the listed hashes and ancestry. The architect's earlier 249-test non-execution limitation is preserved. |
| Scoped readiness | Manual `READY_WITH_LIMITATIONS_MANUAL` for starting local Sprint 007 implementation; global readiness remains blocked. See [manual readiness](readiness-sprint-007.md). |

## Baseline validation — executed before implementation

- Runtime: existing `.venv`, Python `3.12.13`; SpecForge reports `0.0.1.dev0`.
- The system `python3` is Python `3.9.6` and cannot import this package; it was not used for project commands.
- Command: `./.venv/bin/python -m unittest discover -s tests -v`.
- Result: **249 passed, 0 failed, 0 skipped**, 423.720 seconds. This is the baseline on the Sprint 007 starting commit, not final Sprint 007 validation.
- Existing dependencies were not installed or modified.

## Decisions and plan

DC-037..DC-044, the 12 tasks and weights, and CA-007-01..12 were recorded from the Product Owner's explicit authorization. Total weight is 100%. See the [canonical ADR](../architecture/adr/0001-approved-baseline.md), [sprint plan](../planning/sprints/sprint-007.md) and [authorization](authorizations/sprint-007-product-owner-approval.md). No criterion is accepted at this planning stage.

## External candidate research — source identity review

Observation date: 2026-11-28. These are candidate-source observations only, not adoption, exhaustive review, current security verification, compatibility proof or license counsel. No repository was cloned/downloaded and no candidate code was run.

| Candidate | Primary source observed | Initial finding | State / next evidence |
|---|---|---|---|
| Next.js SaaS Starter | [nextjs/saas-starter](https://github.com/nextjs/saas-starter) | Official Next.js organization describes a TypeScript starter using Next.js, PostgreSQL, Stripe and shadcn/ui; repository index reports MIT. Current pinned commit and dependency/source inventory have not yet been verified. | CATALOGED; revision, bundled third-party terms, services, security and compatibility `UNKNOWN`; not import-approved. |
| Open SaaS | [wasp-lang/open-saas](https://github.com/wasp-lang/open-saas) | Repository page describes a Wasp full-stack SaaS boilerplate and reports MIT; exact revision and inherited scripts/dependencies need review. | CATALOGED; not import-approved. |
| Shadcn Admin | [satnaing/shadcn-admin](https://github.com/satnaing/shadcn-admin) | Authoritative public template source identified; the initial page inspection did not establish all rights/revision metadata. | CATALOGED; license/revision/maintenance review pending. |
| Mantis Free | [codedthemes/mantis-free-react-admin-template](https://github.com/codedthemes/mantis-free-react-admin-template) | Repository source identified; README and MUI Store describe the free dashboard and list MIT. The product-store listing reports release `2.0.0` dated 2025-10-29; no immutable repository commit is pinned here. | CATALOGED; exact source revision, inventory, runtime compatibility and security remain `UNKNOWN`. |
| Berry Free | [codedthemes/berry-free-react-admin-template](https://github.com/codedthemes/berry-free-react-admin-template) | GitHub repository's `LICENSE` page was inspected and contains MIT terms; exact commit, source inventory and compatibility remain unverified. | CATALOGED; not import-approved. |
| OpenStarterKit | [openstarterkit.dev](https://openstarterkit.dev/) and [openstarterkit/nextjs-saas-starter-kit](https://github.com/openstarterkit/nextjs-saas-starter-kit) | Authoritative repository identity was matched to the publisher site. Publisher-reported technologies/license remain unpinned metadata; no commit or dependency inventory was reviewed. | NEEDS_REVIEW; metadata-only; do not import. |
| Materialize CSS | [materializecss/materialize](https://github.com/materializecss/materialize) | Maintained repository identity is `materializecss/materialize`; the page lists MIT and `main`. No exact commit/package revision or project compatibility was verified. | NEEDS_REVIEW; source and license are reported, maintenance/compatibility remain unknown. |
| React Bits | [reactbits.dev](https://reactbits.dev/) and [official Pro license](https://pro.reactbits.dev/license) | Pro assets have a separate commercial, seat-bound license with redistribution restrictions. Those terms must not be generalized to the public/free component set; individual assets require their own license review. | NEEDS_REVIEW per asset; not assumed unrestricted MIT and not imported. |

Further official source review is required before candidate metadata is promoted from cataloged/review to verified. No external starter is available in the authorized local fixture at this stage; the real-starter empirical criterion remains pending until a suitable already-available, license-reviewed local copy is established.

## Implementation evidence — candidate for independent review

The authorized branch now contains the local Bootstrap implementation and supporting catalogs. This ledger records implementation evidence only; it is not independent architectural acceptance. Sprint 007 remains ACTIVE, global readiness remains `blocked`, global progress remains `UNKNOWN`, and the Product Owner has not authorized merge, closure, release, real pilot initialization or Sprint 008 work.

### Task matrix

| Task | Weight | Implementation evidence and limitations |
|---|---:|---|
| S007-01 | 8% | Versioned profile, plan, lock, catalog and generation contracts; architecture and compatibility map reuse existing engines. New schemas are Draft 2020-12 validated in the focused and final suite. |
| S007-02 | 10% | Starter Registry has 21 classified records and links to advisor candidates where they already exist. Unknown revisions, rights, security, maintenance and cost remain explicit. A real approved local external starter was unavailable; the synthetic import test is structural only. |
| S007-03 | 7% | UI/UX registry has 12 resources and four declarative visual profiles. Candidate license and revision claims remain conservative; generated React fixtures are structural only. |
| S007-04 | 8% | Feature registry has 33 providers in 18 categories; transitive dependency checks, incompatibility and unresolved evidence are covered by regression cases. No providers are installed. |
| S007-05 | 12% | Deterministic composition checks are integrated with existing advisors and hard constraints for the two owned generation profiles and restricted external passthrough. This is a bounded selection evaluator, not an arbitrary semver solver. |
| S007-06 | 10% | `init` supports a bounded interactive wizard, profile input, missing/conflicting inputs and cancellation without writes. CLI/catalog/plan/validate paths have functional regressions. |
| S007-07 | 10% | Plan is deterministic/read-only and binds relevant profile, Discovery, manifest, catalog, policy, source, destination and code inputs. Approval is checked separately; stale input and destination conflict are rejected. |
| S007-08 | 12% | Local apply stages new projects, confines paths, uses no-clobber/exclusive writes, detects symlinks and preserves user files. Interruption rollback is tested; multi-file atomicity is not claimed. |
| S007-09 | 8% | Generated projects receive independent identity, manifest, lock, selected skills/adapter, local Git and Context Engine artifacts. Python and both React fixtures verify local restore/audit/handoff; no remote is created and no master-project approvals/history are copied. |
| S007-10 | 5% | Setuptools 84.2.1 built the wheel. A fresh venv outside the checkout installed that local wheel; all 116 packaged resources and the Project Manifest schema matched source bytes, and version/catalog/plan/apply/restore/audit/handoff ran. `jsonschema` and its transitive dependencies were reused from the existing local site-packages path; no dependency wheels were installed into the fresh venv. |
| S007-11 | 5% | Three independent synthetic repositories were generated. The Python CLI fixture and tests ran; SaaS and Web Tool React fixtures were inspected structurally only. No real external starter source was available, and no React packages/build/browser were run. |
| S007-12 | 5% | Architecture, operator, generated-project, packaging, research, plan, readiness and traceability documents are updated. Delivery remains a candidate; independent review and separately authorized closure/post-merge continuity are pending. |
| **Total** | **100%** | Original task weights preserved. No derived sprint progress or acceptance is asserted by this table. |

### Acceptance criteria evidence matrix

| Criterion | Implementation evidence | Limitations / acceptance state |
|---|---|---|
| CA-007-01 | Versioned contracts, packaged schemas/catalogs and compatibility integration are exercised. | Independent review pending. |
| CA-007-02 | 21 stable starter records, provenance fields and conservative states pass catalog validation. | Real external source import was not exercised; independent review pending. |
| CA-007-03 | 12 UI/UX resources and four declarative profiles validate. | Catalog metadata is not a security/legal assessment; React fixtures were not built. |
| CA-007-04 | 33 feature providers, explicit selection states and transitive dependency rejection are exercised. | No automatic installation; independent review pending. |
| CA-007-05 | Deterministic composition rejects incompatible/unverified transitive providers; package and source runs return structured plans. | Does not resolve arbitrary package graphs; independent review pending. |
| CA-007-06 | Wizard, JSON profile flow, CLI output and side-effect-free cancellation are tested. | Interactive host-specific behavior is bounded to the implemented prompts. |
| CA-007-07 | Read-only plan, exact digest, approval binding, stale-plan and destination-conflict rejection are tested. | Declarative approvals do not authenticate identity or host permissions. |
| CA-007-08 | No-clobber generation, existing-user-file preservation, symlink rejection and interruption rollback are tested. | No universal multi-file transaction guarantee; platform-specific behavior remains limited to this host. |
| CA-007-09 | Generated project manifest/lock/skills/adapter/Context Engine are locally verified; restore/audit/handoff and G1/G2 pass in fixtures. | Local synthetic projects only; no remote recovery or real pilot. |
| CA-007-10 | Wheel was installed and executed in a fresh venv outside the source checkout; packaged resources matched byte-for-byte. | Runtime dependencies were reused from the existing local environment rather than installed from an offline wheel set. Evidence distinguishes this from a fully self-contained dependency install. |
| CA-007-11 | Separate SaaS, Web Tool and Python automation repositories were generated with distinct identities and context. | React is structural only; the real external-starter source was unavailable. No operational claim for React or external starter. |
| CA-007-12 | Delivery and continuity documentation are prepared on the authorized feature branch. | Independent review, PR review, any later merge and post-merge continuity remain pending and unauthorized here. |

## Validation record

- Baseline before Sprint 007 implementation: **249 passed, 0 failed, 0 skipped** on the starting commit; this is historical baseline evidence.
- Sprint 007 focused tests: **19 passed** as included in the final suite.
- Final command: `.venv/bin/python -m unittest discover -s tests -v`.
- Final result after the generated-project link regression: **268 passed, 0 failed, 0 skipped** in 358.460 seconds. The 249-test starting baseline is preserved; Sprint 007 adds 19 tests.
- `compileall`: `.venv/bin/python -m compileall -q src/specforge tests`; passed.
- Draft 2020-12 meta-validation: 44 schemas, including packaged and root canonical schemas; all valid.
- Wheel smoke: executed with local setuptools 84.2.1, `wheel` 0.46.3 and already available `uv`, with no network. A `--without-pip` venv outside the checkout received the local wheel with `--no-deps --no-index`; import resolved inside that venv. All 116 schema/catalog/template/asset/policy package resources and the Project Manifest schema matched source bytes. Installed `specforge --version`, catalog validation, plan, apply, generated restore `READY`, audit `READY`, handoff `VALID`, and the generated Python unittest passed. `jsonschema` and transitives came from the existing local site-packages path, not new environment wheels.
- Catalog validation: 21 starters, 12 UI/UX resources, 33 feature providers, three generation profiles; status `VALID`, errors empty, network access false.
- Core Skills validation: 14 owned skills, status `VALID`, no issues; updated `specforge-project-init` source and existing projections have matching digests.
- Full unittest and all-schema meta-validation: passed as recorded above.
- Generated-project Markdown regression: 16 local links checked in the Python fixture, none broken. Canonical source links are checked at their repository paths; packaged policy and skill resources are checked in their materialized project paths rather than their internal wheel paths.
- Markdown links: 113 relative links in changed canonical repository Markdown were checked at their repository paths, with zero broken links; a generated-project regression separately checked 16 projected links with zero broken links.
- Scoped scan across 79 changed files: zero secret-pattern or personal absolute-path findings.
- Staged `git diff --cached --check`: passed.
- `framework.yaml`: parsed successfully; Sprint 007 is `active`, implementation candidate prepared for independent review, acceptance pending, global readiness `blocked`, Sprint 008 `not_started`, `next_planned: false`, `next_authorized: false`.
- GitHub account: `SalvadorAndrade`. `main` remains at the authorized base `6b75f56b8f0cca4a0c417c8eb9646142a58cb176`; remote feature branch was newly published. PR #8 is open, Draft, targets `main`, and GitHub reported `mergeable: true` at the first publication check. The PR head and remote branch are rechecked after final continuity commits.
- The final branch-bound checkpoint and handoff are persisted and verified. Their identifiers and digests, plus the final PR/remote HEAD, are recorded in the Draft PR description; no permission is implied.

## Known limitations and blockers

- There is no already-available approved external starter checkout. The test uses a clearly synthetic local source and does not satisfy real-starter empirical validation.
- React/Vite projects were generated and structurally inspected only. No Node package installation, compilation, browser startup or user-level behavior was run.
- The wheel used the already installed setuptools backend. Its fresh virtual environment reused `jsonschema` and transitive packages through the existing local dependency path because no offline dependency-wheel set was used; no packages were downloaded or installed for this check.
- External candidate records remain `NEEDS_REVIEW` where revision, license scope, security, maintenance, cost or compatibility are unresolved. No candidate was automatically adopted.
- No generated real project, customer data, payment, service, infrastructure, remote, workflow, MCP server, external agent or public package was used.
- Independent architectural acceptance, CA-007-12 completion and any Sprint 007 closure remain pending. Sprint 008 is neither planned nor authorized.

## Final validation and continuity

The final Draft PR URL, published branch HEAD, checkpoint and handoff identifiers and digests are recorded in the PR description. The published branch was rechecked clean and synchronized; no merge or sprint closure is permitted by this authorization.
