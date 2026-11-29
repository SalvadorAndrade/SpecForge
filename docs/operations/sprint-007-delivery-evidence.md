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

Initial observation date: 2026-11-28. The source table below records that initial metadata-only state. The Product Owner's later bounded authorization and the 2026-11-29 pinned-source attempt are recorded in [empirical starter provenance](../research/sprint-007-catalog-research.md) and the empirical addendum below.

| Candidate | Primary source observed | Initial finding | State / next evidence |
|---|---|---|---|
| Next.js SaaS Starter | [nextjs/saas-starter](https://github.com/nextjs/saas-starter) | Initial metadata-only observation superseded by the pinned 2026-11-29 review at `6e33e58b1e553a41fe22e6b941a7229a002de361`; MIT license observed, but third-party notices/security are incomplete. Existing importer plan blocks this source before any write. | Pinned source reviewed; import `BLOCKED`; not imported or run. See the empirical provenance record. |
| Open SaaS | [wasp-lang/open-saas](https://github.com/wasp-lang/open-saas) | Repository page describes a Wasp full-stack SaaS boilerplate and reports MIT; exact revision and inherited scripts/dependencies need review. | CATALOGED; not import-approved. |
| Shadcn Admin | [satnaing/shadcn-admin](https://github.com/satnaing/shadcn-admin) | Authoritative public template source identified; the initial page inspection did not establish all rights/revision metadata. | CATALOGED; license/revision/maintenance review pending. |
| Mantis Free | [codedthemes/mantis-free-react-admin-template](https://github.com/codedthemes/mantis-free-react-admin-template) | Repository source identified; README and MUI Store describe the free dashboard and list MIT. The product-store listing reports release `2.0.0` dated 2025-10-29; no immutable repository commit is pinned here. | CATALOGED; exact source revision, inventory, runtime compatibility and security remain `UNKNOWN`. |
| Berry Free | [codedthemes/berry-free-react-admin-template](https://github.com/codedthemes/berry-free-react-admin-template) | GitHub repository's `LICENSE` page was inspected and contains MIT terms; exact commit, source inventory and compatibility remain unverified. | CATALOGED; not import-approved. |
| OpenStarterKit | [openstarterkit.dev](https://openstarterkit.dev/) and [openstarterkit/nextjs-saas-starter-kit](https://github.com/openstarterkit/nextjs-saas-starter-kit) | Authoritative repository identity was matched to the publisher site. Publisher-reported technologies/license remain unpinned metadata; no commit or dependency inventory was reviewed. | NEEDS_REVIEW; metadata-only; do not import. |
| Materialize CSS | [materializecss/materialize](https://github.com/materializecss/materialize) | Maintained repository identity is `materializecss/materialize`; the page lists MIT and `main`. No exact commit/package revision or project compatibility was verified. | NEEDS_REVIEW; source and license are reported, maintenance/compatibility remain unknown. |
| React Bits | [reactbits.dev](https://reactbits.dev/) and [official Pro license](https://pro.reactbits.dev/license) | Pro assets have a separate commercial, seat-bound license with redistribution restrictions. Those terms must not be generalized to the public/free component set; individual assets require their own license review. | NEEDS_REVIEW per asset; not assumed unrestricted MIT and not imported. |

The pinned Next.js source review and alternative Open SaaS assessment are recorded in the empirical provenance document. No external starter passed the current import gate, so no real external SaaS project was materialized. The real-starter portion of CA-007-11 remains blocked.

## Implementation evidence — candidate for independent review

The authorized branch now contains the local Bootstrap implementation and supporting catalogs. This ledger records implementation evidence only; it is not independent architectural acceptance. Sprint 007 remains ACTIVE, global readiness remains `blocked`, global progress remains `UNKNOWN`, and the Product Owner has not authorized merge, closure, release, real pilot initialization or Sprint 008 work.

### Task matrix

| Task | Weight | Implementation evidence and limitations |
|---|---:|---|
| S007-01 | 8% | Versioned profile, plan, lock, catalog and generation contracts; architecture and compatibility map reuse existing engines. New schemas are Draft 2020-12 validated in the focused and final suite. |
| S007-02 | 10% | Starter Registry has 21 classified records and links to advisor candidates where they already exist. Unknown revisions, rights, security, maintenance and cost remain explicit. The pinned Next.js source was acquired and reviewed, but Bootstrap plan blocks import; synthetic import tests remain structural only. |
| S007-03 | 7% | UI/UX registry has 12 resources and four declarative visual profiles. Candidate license and revision claims remain conservative; the owned React/Vite fixture was installed and run locally, but its strict TypeScript/build step is blocked by missing React type packages. |
| S007-04 | 8% | Feature registry has 33 providers in 18 categories; transitive dependency checks, incompatibility and unresolved evidence are covered by regression cases. No providers are installed. |
| S007-05 | 12% | Deterministic composition checks are integrated with existing advisors and hard constraints for the two owned generation profiles and restricted external passthrough. This is a bounded selection evaluator, not an arbitrary semver solver. |
| S007-06 | 10% | `init` supports a bounded interactive wizard, profile input, missing/conflicting inputs and cancellation without writes. CLI/catalog/plan/validate paths have functional regressions. |
| S007-07 | 10% | Plan is deterministic/read-only and binds relevant profile, Discovery, manifest, catalog, policy, source, destination and code inputs. Approval is checked separately; stale input and destination conflict are rejected. |
| S007-08 | 12% | Local apply stages new projects, confines paths, uses no-clobber/exclusive writes, detects symlinks and preserves user files. Interruption rollback is tested; multi-file atomicity is not claimed. |
| S007-09 | 8% | Generated projects receive independent identity, manifest, lock, selected skills/adapter, local Git and Context Engine artifacts. Python returns restore/audit/handoff `READY`/`READY`/`VALID`; the React fixture preserves its active build blocker as restore/audit `BLOCKED`/`BLOCKED` with a `VALID` handoff. No remote or master-project approvals/history are copied. |
| S007-10 | 5% | The 2026-11-29 isolated install rebuilt the wheel and installed it plus all six hash-verified runtime wheels into a fresh Python 3.12.13 venv outside the checkout. System site packages and user site were disabled, `PYTHONPATH` was unset, module origins were inside the venv, all 122 wheel payload members matched canonical sources, 44 schemas passed meta-validation, and installed CLI/Bootstrap/Context Engine checks passed. Exact hashes and commands are in the [empirical report](sprint-007-empirical-validation.md) and JSON record. Empirical result submitted as satisfied by the implementer; architectural acceptance pending. |
| S007-11 | 5% | Python automation ran its test and CLI; the owned React/Vite fixture installed 66 packages, failed strict TypeScript/build because the canonical template lacks React type packages, then started locally and passed HTTP 200 plus initial DOM rendering. A pinned real Next.js SaaS source was reviewed but Bootstrap plan blocked it before writes due credential-screening matches. No real external SaaS project or service-backed behavior was executed. CA-007-11 remains blocked. |
| S007-12 | 5% | Architecture, operator, generated-project, packaging, research, plan, readiness and traceability documents are updated. Delivery remains a candidate; independent review and separately authorized closure/post-merge continuity are pending. |
| **Total** | **100%** | Original task weights preserved. No derived sprint progress or acceptance is asserted by this table. |

### Acceptance criteria evidence matrix

| Criterion | Implementation evidence | Limitations / acceptance state |
|---|---|---|
| CA-007-01 | Versioned contracts, packaged schemas/catalogs and compatibility integration are exercised. | Independent review pending. |
| CA-007-02 | 21 stable starter records, provenance fields and conservative states pass catalog validation. | Real external source import was not exercised; independent review pending. |
| CA-007-03 | 12 UI/UX resources and four declarative profiles validate. | Catalog metadata is not a security/legal assessment; React strict type-check and build were attempted but blocked by missing type packages. |
| CA-007-04 | 33 feature providers, explicit selection states and transitive dependency rejection are exercised. | No automatic installation; independent review pending. |
| CA-007-05 | Deterministic composition rejects incompatible/unverified transitive providers; package and source runs return structured plans. | Does not resolve arbitrary package graphs; independent review pending. |
| CA-007-06 | Wizard, JSON profile flow, CLI output and side-effect-free cancellation are tested. | Interactive host-specific behavior is bounded to the implemented prompts. |
| CA-007-07 | Read-only plan, exact digest, approval binding, stale-plan and destination-conflict rejection are tested. | Declarative approvals do not authenticate identity or host permissions. |
| CA-007-08 | No-clobber generation, existing-user-file preservation, symlink rejection and interruption rollback are tested. | No universal multi-file transaction guarantee; platform-specific behavior remains limited to this host. |
| CA-007-09 | Generated project manifests/locks/skills/adapters and Context Engine artifacts are locally verified. Python restore/audit/handoff are `READY`/`READY`/`VALID`; React restore/audit are `BLOCKED` due its recorded active blocker and handoff is `VALID`. | Local synthetic projects only; no remote recovery or real pilot. |
| CA-007-10 | A rebuilt SpecForge wheel and hash-locked runtime dependency set were installed and exercised in a fresh venv outside the checkout, with no system/user site packages, editable install or source-checkout import. CLI, schemas, catalogs, templates, Bootstrap plan/validate/apply and generated-project restore/audit/handoff were executed. | Empirically satisfied by implementer for the isolated installation scope; independent architectural acceptance pending. No permanent dependency change or package-index publication. |
| CA-007-11 | Python local automation passed its generated unittest and CLI. React/Vite dependencies resolved and installed; local Vite startup, HTTP 200 and initial DOM were observed. Next.js SaaS source was pinned and reviewed, but its Bootstrap plan was `BLOCKED` before any write. | **BLOCKED / not satisfied.** React strict TypeScript check and production build failed because `@types/react` and `@types/react-dom` are missing from the owned template. No real external SaaS project was generated or run; its required database/payment path was not exercised. |
| CA-007-12 | Delivery and continuity documentation are prepared on the authorized feature branch. | Independent review, PR review, any later merge and post-merge continuity remain pending and unauthorized here. |

## Validation record

- Baseline before Sprint 007 implementation: **249 passed, 0 failed, 0 skipped** on the starting commit; this is historical baseline evidence.
- Sprint 007 focused tests: **19 passed** as included in the final suite.
- Final command: `.venv/bin/python -m unittest discover -s tests -v`.
- Final result after the generated-project link regression: **268 passed, 0 failed, 0 skipped** in 358.460 seconds. The 249-test starting baseline is preserved; Sprint 007 adds 19 tests.
- `compileall`: `.venv/bin/python -m compileall -q src/specforge tests`; passed.
- Draft 2020-12 meta-validation: 44 schemas, including packaged and root canonical schemas; all valid.
- The 268-test full suite, compileall and 44-schema validation were executed before this empirical-only phase. They remain historical results and were not rerun because functional source and tests are unchanged. This phase rebuilt and installed the wheel separately; see the packaging and empirical records for dependency hashes and actual isolated import origins.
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

- CA-007-11 remains blocked: the pinned Next.js SaaS starter source was not importable under existing credential screening, and the owned React/Vite profile's strict TypeScript build fails for missing React type declaration packages. No generated file was manually repaired.
- The Next.js source README requires database setup/migration/seed and Stripe login; no database, payment account, service or external starter script was run. Dependency audit and bundled third-party license review remain incomplete.
- `npm audit` was not run. React/browser evidence is limited to dependency resolution, a failed type/build step, local dev-server startup, HTTP 200 and initial DOM rendering; no further UI interaction was tested.
- External candidate records remain `NEEDS_REVIEW` where revision, license scope, security, maintenance, cost or compatibility are unresolved. No candidate was automatically adopted.
- No generated real project, customer data, payment, service, infrastructure, remote, workflow, MCP server, external agent or public package was used.
- Independent architectural acceptance, CA-007-12 completion and any Sprint 007 closure remain pending. Sprint 008 is neither planned nor authorized.

## Authorized empirical validation addendum — 2026-11-29

This section supersedes the prior CA-007-10/11 and external-source state above where they differ. The full evidence, including source digests, dependency wheel hashes, per-fixture stages, commands, exit codes, Context Engine results and blockers, is stored in [machine-readable evidence](sprint-007-empirical-evidence.json).

### CA-007-10 — isolated SpecForge distribution

**Implementer result: EXECUTED and VERIFIED; submitted as empirically satisfied, architectural acceptance pending.** The first isolated exercise used wheel SHA-256 `60d7848f768d872b31356f59dbae222ecb740b2055788e55252d1ddc9bde635b` for Bootstrap apply and Python-fixture execution. A subsequent rebuild of the same unchanged functional sources produced final wheel SHA-256 `f530ec9370240dc68a36d164643450e79c260c100eff44319eba010b9483d56e`; this exact wheel and six hash-locked runtime wheels were installed into a new Python 3.12.13 environment outside the checkout. Existing `uv 0.11.2`, `setuptools 84.2.1` and `wheel 0.46.3` were used. The venv had `include-system-site-packages=false`; `PYTHONPATH` was unset, user-site was disabled, and direct inspection confirmed that SpecForge and `jsonschema` imported from the final venv. Exact versions and SHA-256 values are recorded in the JSON evidence.

The final wheel had 127 archive members; all 122 non-metadata payload members matched canonical sources. Forty-three packaged Draft 2020-12 JSON schemas plus the Project Manifest schema passed meta-validation. From an independent generated Python project and outside the SpecForge checkout, the final installed entry point reported version `0.0.1.dev0`; catalog, skills and manifest validation ran. Bootstrap plan/validate/apply ran successfully during the first isolated-wheel exercise of this same unchanged functional source; the final wheel's payload was verified against canonical files. The Python fixture returned restore `READY`, context-audit `READY` and handoff `VALID`. This phase did not rerun the full SpecForge suite; the **268 passed, 0 failed, 0 skipped** result is the previously executed baseline, not a new run.

### CA-007-11 — independent fixture stages

| Fixture | Project identity | Structural generation | Dependencies | Type check | Production build | Startup | HTTP | Functional check |
|---|---|---|---|---|---|---|---|---|
| Real external Next.js SaaS source | Source pinned to `6e33e58b1e553a41fe22e6b941a7229a002de361`; no generated project identity because plan blocked | **BLOCKED** before write | Not run | Not run | Not run | Not run | Not run | Blocked |
| Owned React/Vite/TypeScript minimal profile | `sf007-react-vite`, independent local Git repo, final fixture HEAD `ac3ca4c6f582f32ad21e3af0bd8a0c6374bed92d` | **VERIFIED** | **VERIFIED**, 66 packages; npm lock SHA-256 `eafa7f6a54fe84c2ec7baf82958b66c1c58d0c2b09fd7ee1b83ff1a37755900e` | **BLOCKED** | **BLOCKED** before Vite build | **VERIFIED**, Vite `6.4.6` on loopback, controlled SIGINT shutdown | **VERIFIED**, HTTP 200 | **PARTIAL**: initial title, heading and main element rendered; no further interactions |
| Python local automation profile | `sf007-python-automation`, independent local Git repo, HEAD `d203bced2814148e543986614172946ada06ec17` | **VERIFIED** | **NOT_APPLICABLE**, no third-party runtime dependencies | **NOT_APPLICABLE** | **NOT_APPLICABLE** | **NOT_APPLICABLE** | **NOT_APPLICABLE** | **VERIFIED**: 1 unittest passed, CLI normalized one synthetic CSV row with expected output SHA-256 `dfaf8eba8192442ac2b868bcdd754db37e6cb05acf10d136dee39bce055d55da` |

The Python and React repositories are separate, with distinct manifests, SpecForge locks, ownership inventories and context artifacts; neither has a remote or dependency on the SpecForge checkout. The Python checkpoint/handoff verified `READY`/`READY`/`VALID`; the React checkpoint recorded the actual blocker and its restore/audit are `BLOCKED`, while its handoff is `VALID` with `allowed_operations: []` and `permission_grant: false`. The source-based SaaS project did not reach apply, so it does not have an independent generated-project identity, manifest, lock, checkpoint or handoff. A synthetic passthrough test does not replace it.

### Pinned starter decision and blocker

The preferred [Next.js SaaS Starter source at the pinned commit](https://github.com/nextjs/saas-starter/tree/6e33e58b1e553a41fe22e6b941a7229a002de361) has an observed MIT `LICENSE` (SHA-256 `20ea571df8e6868cf80e0c5262f535cc3d854f1416ae33f856f15544ebc65512`). Its pinned README describes authentication, RBAC, dashboard, Stripe payments and PostgreSQL/Drizzle, and requires Stripe login plus database setup, migrations and seeding. Its root package uses pnpm lockfile v9.0, declares no `engines` or `packageManager`, has 27 runtime dependencies, and no install lifecycle hooks. GitHub's advisory page showed no published repository advisories at observation time; this is not a dependency audit. No package was installed from this starter, no seed or script was run, and third-party license/security review remains incomplete.

The actual installed SpecForge Bootstrap plan returned **`BLOCKED`, `write_performed=false`** because `.env.example` matched the excluded credential-like path rule and `lib/db/schema.ts` / `lib/db/seed.ts` matched credential-content screening. No `bootstrap apply` occurred. The deterministic screening is a reproducible safety barrier; this report does not claim the source is malicious or weaken the control. Open SaaS was considered from its official README but not selected: its described Wasp toolchain and Stripe/Polar/Lemon Squeezy, analytics, S3, email and OpenAI integrations were not shown to satisfy this local-only service constraint. No dashboard-only substitute was used.

**Minimum next step:** independent architectural review of the importer/source-screening result and the React template type failure. If the architect approves a narrowly scoped policy/template correction, obtain separate functional-change authorization before modifying code and then repeat only the affected tests. Otherwise evaluate a different immutable SaaS starter that passes the current controls. CA-007-11 remains **BLOCKED**, not passed or waived.

### Security, cost and scope

Node `v25.7.0`, npm `11.10.1` and available pnpm `12.15.0` were observed; npm was used with `--ignore-scripts`, `--no-audit` and `--no-fund` against the official npm registry for the React fixture. No lifecycle hook ran. `npm audit` and third-party dependency-license audit were not executed. Stripe, PostgreSQL services, cloud resources, external authentication, external storage, production operations and downloaded upstream scripts were not used. No credentials or private repository contents were sent to package registries. Additional budget was **USD 0**; no permanent dependency or SpecForge functional code change was made.

## Final validation and continuity

The final Draft PR URL, published branch HEAD, checkpoint and handoff identifiers and digests are recorded in the PR description. The published branch was rechecked clean and synchronized; no merge or sprint closure is permitted by this authorization.
