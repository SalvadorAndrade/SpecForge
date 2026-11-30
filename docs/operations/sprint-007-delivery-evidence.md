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

At the initial empirical attempt, the pinned Next.js source was blocked before apply and no real external SaaS project was materialized. The later authorized Saasy import and its server-build blocker are recorded in the H007 revalidation section below. The real-starter portion of CA-007-11 remains blocked.

## Implementation evidence — candidate for independent review

The authorized branch now contains the local Bootstrap implementation and supporting catalogs. This ledger records implementation evidence only; it is not independent architectural acceptance. Sprint 007 remains ACTIVE, global readiness remains `blocked`, global progress remains `UNKNOWN`, and the Product Owner has not authorized merge, closure, release, real pilot initialization or Sprint 008 work.

### Task matrix

| Task | Weight | Implementation evidence and limitations |
|---|---:|---|
| S007-01 | 8% | Versioned profile, plan, lock, catalog and generation contracts; architecture and compatibility map reuse existing engines. New schemas are Draft 2020-12 validated in the focused and final suite. |
| S007-02 | 10% | Starter Registry has 21 classified records. The preferred Next.js source remains blocked at its pinned revision; the H007 revalidation imported a different pinned Saasy source using the remediated screening workflow and recorded MIT provenance/attribution. Its server build is blocked upstream. |
| S007-03 | 7% | UI/UX registry has 12 resources and four declarative visual profiles. The remediated React/Vite fixture passed strict typecheck, production build, loopback preview and browser initial-render checks. Candidate metadata remains bounded and independent review is pending. |
| S007-04 | 8% | Feature registry has 33 providers in 18 categories; transitive dependency checks, incompatibility and unresolved evidence are covered by regression cases. No providers are installed. |
| S007-05 | 12% | Deterministic composition checks are integrated with existing advisors and hard constraints for the two owned generation profiles and restricted external passthrough. This is a bounded selection evaluator, not an arbitrary semver solver. |
| S007-06 | 10% | `init` supports a bounded interactive wizard, profile input, missing/conflicting inputs and cancellation without writes. CLI/catalog/plan/validate paths have functional regressions. |
| S007-07 | 10% | Plan is deterministic/read-only and binds relevant profile, Discovery, manifest, catalog, policy, source, destination and code inputs. Approval is checked separately; stale input and destination conflict are rejected. |
| S007-08 | 12% | Local apply stages new projects, confines paths, uses no-clobber/exclusive writes, detects symlinks and preserves user files. Interruption rollback is tested; multi-file atomicity is not claimed. |
| S007-09 | 8% | Three generated projects have distinct identities, manifests, locks, ownership inventories, local Git histories and Context Engine records, with no remotes. React and Python restore/audit/handoff are `READY`/`READY`/`VALID`; the SaaS fixture records its server-build blocker as `BLOCKED`/`BLOCKED` with a `VALID` no-permissions handoff. |
| S007-10 | 5% | The remediated wheel SHA-256 `299c42eac6dce82bd1e3bc966e2ac07d361fbc79dda94ea16c6b89f7d3c88b56` was installed in a new isolated Python 3.12.13 venv. System/user site packages, `PYTHONPATH`, editable installs and checkout imports were absent; 122 payload hashes matched; 44 schemas passed meta-validation. Implementer evidence is submitted for independent acceptance. |
| S007-11 | 5% | Remediated React fixture passed install, typecheck, build, loopback production preview and browser initial render; Python passed its generated test and CLI. The real pinned Saasy source imported and its client built/rendered, but its server build failed on upstream TS2345 and backend/service features remain unverified. CA-007-11 remains blocked. |
| S007-12 | 5% | Architecture, operator, generated-project, packaging, research, plan, readiness and traceability documents are updated. Delivery remains a candidate; independent review and separately authorized closure/post-merge continuity are pending. |
| **Total** | **100%** | Original task weights preserved. No derived sprint progress or acceptance is asserted by this table. |

### Acceptance criteria evidence matrix

| Criterion | Implementation evidence | Limitations / acceptance state |
|---|---|---|
| CA-007-01 | Versioned contracts, packaged schemas/catalogs and compatibility integration are exercised. | Independent review pending. |
| CA-007-02 | 21 starter records pass catalog validation; a real pinned Saasy source was imported under the H007 screen, while the preferred Next.js revision remains blocked. | Saasy has no Advisor candidate reference; no recommendation claim. Upstream server build failed; independent review pending. |
| CA-007-03 | 12 UI/UX resources and four profiles validate. Remediated generated React/Vite passed typecheck/build/preview/initial-render checks. | Catalog metadata is not a security/legal assessment; independent review pending. |
| CA-007-04 | 33 feature providers, explicit selection states and transitive dependency rejection are exercised. | No automatic installation; independent review pending. |
| CA-007-05 | Deterministic composition rejects incompatible/unverified transitive providers; package and source runs return structured plans. | Does not resolve arbitrary package graphs; independent review pending. |
| CA-007-06 | Wizard, JSON profile flow, CLI output and side-effect-free cancellation are tested. | Interactive host-specific behavior is bounded to the implemented prompts. |
| CA-007-07 | Read-only plan, exact digest, approval binding, stale-plan and destination-conflict rejection are tested. | Declarative approvals do not authenticate identity or host permissions. |
| CA-007-08 | No-clobber generation, existing-user-file preservation, symlink rejection and interruption rollback are tested. | No universal multi-file transaction guarantee; platform-specific behavior remains limited to this host. |
| CA-007-09 | Three independent projects have separate manifests, locks, identities, ownership inventories, checkpoints and handoffs. React/Python restore/audit/handoff are `READY`/`READY`/`VALID`; SaaS remains `BLOCKED` due its explicit server build blocker, with handoff `VALID`. | Local fixture evidence only; no remote recovery or pilot. |
| CA-007-10 | Remediated wheel `299c42e…88b56` and verified runtime wheels were installed in a new isolated venv, with module origins inside that environment, 122 matching payload hashes, 44 schema validations, CLI and Bootstrap/context checks. | Empirically satisfied by implementer and submitted for independent acceptance. No permanent dependency change or package-index publication. |
| CA-007-11 | React/Vite passed lockfile install, strict typecheck, production build/preview and browser initial render; Python passed its local test and CLI; a real pinned Saasy source imported, client built and rendered. | **BLOCKED / not satisfied.** Saasy server build fails upstream with TS2345; server startup and auth/database/billing features were not verified. The preferred Next.js source remains blocked at its pinned revision. |
| CA-007-12 | Delivery and continuity documentation are prepared on the authorized feature branch. | Independent review, PR review, any later merge and post-merge continuity remain pending and unauthorized here. |

## Validation record

- Baseline before Sprint 007 implementation: **249 passed, 0 failed, 0 skipped** on the starting commit; this is historical baseline evidence.
- Sprint 007 focused test methods: 19 before H007 and 23 after four added regression methods.
- The pre-H007 final command `.venv/bin/python -m unittest discover -s tests -v` returned **268 passed, 0 failed, 0 skipped** in 358.460 seconds; this remains historical evidence.
- After H007 functional changes, the full suite ran using the isolated Python 3.12.13 environment: `PYTHONPATH=src <isolated-venv-python> -m unittest discover -s tests -v`; result **272 passed, 0 failed, 0 skipped** in 370.243 seconds. The 268-test baseline was preserved.
- `compileall`: `.venv/bin/python -m compileall -q src/specforge tests`; passed.
- Draft 2020-12 meta-validation: 44 schemas, including packaged and root canonical schemas; all valid.
- Compileall and 44-schema meta-validation passed for the remediated revision. The new wheel and its runtime environment are documented in [H007 remediation evidence](sprint-007-h007-remediation-evidence.md) and [packaging evidence](bootstrap-packaging.md).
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

## Initial empirical blockers — historical; current status follows H007 revalidation

- CA-007-11 remains blocked: the pinned Next.js SaaS starter source was not importable under existing credential screening, and the owned React/Vite profile's strict TypeScript build fails for missing React type declaration packages. No generated file was manually repaired.
- The Next.js source README requires database setup/migration/seed and Stripe login; no database, payment account, service or external starter script was run. Dependency audit and bundled third-party license review remain incomplete.
- `npm audit` was not run. React/browser evidence is limited to dependency resolution, a failed type/build step, local dev-server startup, HTTP 200 and initial DOM rendering; no further UI interaction was tested.
- External candidate records remain `NEEDS_REVIEW` where revision, license scope, security, maintenance, cost or compatibility are unresolved. No candidate was automatically adopted.
- No generated real project, customer data, payment, service, infrastructure, remote, workflow, MCP server, external agent or public package was used.
- Independent architectural acceptance, CA-007-12 completion and any Sprint 007 closure remain pending. Sprint 008 is neither planned nor authorized.

The React and importer issues in this historical list were remediated under the later Product Owner authorization. The server-side SaaS build failure, service-backed limitations and pending independent review remain current; see [H007 remediation evidence](sprint-007-h007-remediation-evidence.md).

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

## H007 authorized remediation and current empirical state

This section supersedes pre-H007 statements above about the React type/build failure, blocked external starter import and the 268-test suite, while preserving those earlier outcomes as historical evidence. The Product Owner separately authorized exactly H007-01/H007-02 and affected empirical revalidation. Functional remediation commit: `cdc3290f47d85353fbf8ffc151d178a822b31bb4`. The original 268-test baseline remains intact; the complete post-change suite returned **272 passed, 0 failed, 0 skipped**. Compileall passed. The functional correction changed six files: `src/specforge/bootstrap.py`, `src/specforge/catalogs/starter-registry.v1.json`, `src/specforge/cli.py`, `src/specforge/schemas/bootstrap-profile.schema.json`, `src/specforge/templates/react-vite-typescript-minimal/package.json` and `tests/test_sprint007_bootstrap.py`.

| Finding / criterion | Current implementer result | Independent acceptance |
|---|---|---|
| H007-01 | Canonical React template now includes React type declarations in devDependencies, explicit typecheck and strict build; newly generated fixture passed typecheck/build and local production preview/browser initial render. | Pending architect review. |
| H007-02 | Bounded redacted screening classifies the pinned Saasy source findings; exact source/path/digest/category/disposition review binding, blocked finding behavior and apply-time revalidation have regressions. | Pending architect review; not a comprehensive secret/security audit. |
| CA-007-10 | Remediated wheel SHA-256 `299c42eac6dce82bd1e3bc966e2ac07d361fbc79dda94ea16c6b89f7d3c88b56` installed and exercised in a fresh isolated Python 3.12.13 environment. | Submitted as empirically satisfied by implementer; independent acceptance pending. |
| CA-007-11 | React fixture passed its applicable stages; Python automation passed its test/CLI; real pinned Saasy imported and its client built/rendered, but its upstream server build failed TS2345. Auth/database/billing behavior was not verified. | `BLOCKED_NOT_SATISFIED`; no waiver claimed. |

The preferred Next.js SaaS source remains blocked at its pinned revision and was not given an exception. Saasy has no canonical Starter Advisor candidate reference; it was selected for the bounded authorized empirical import, and `COMPATIBLE_FOR_STRUCTURAL_GENERATION` is not a Starter Advisor recommendation. No remote services or accounts were created. The current machine record and per-fixture Context Engine IDs/digests are in [H007 remediation evidence](sprint-007-h007-remediation-evidence.md) and [empirical evidence JSON](sprint-007-empirical-evidence.json). The historical Python README command discrepancy, absent package-security/license audit and SaaS service limitations remain visible.

Sprint 007 remains ACTIVE, global readiness remains `blocked`, and global progress remains `UNKNOWN`. PR #8 remains open and Draft. This change does not authorize merge, closure, release, Numera MX, or Sprint 008.

### Branch continuity for independent review

Context Engine persisted checkpoint `chk-9366261b8752` with SHA-256 `cf3bcd745b31ed39cfeb403142710b4d1dc0e2dda0e03c0e8cbe0c7c17e8449b` and pointer SHA-256 `11909a58c059c34f180c3c263840ec2a34cf52169943dbd7572e8e36aa270734`. It is bound to context commit `f63451f4f21c5f03770c3586a6a591e9729fe44a`; all ten linked reference hashes match. Handoff `hof-7cd13a463b2a` has file SHA-256 `c0544296719358c31d371ecee3f791cbc56b35f328e067aea59e27dabcd71b5b` and canonical digest `1b9de69ce221358dc08ab28b7d0db2277944b4dc6344af1a70f7c6a6b0fc3c41`; it references this exact checkpoint, has `allowed_operations: []` and `permission_grant: false`.

Post-persistence Context Engine results are restore `BLOCKED` and context-audit `BLOCKED` with `ACTIVE_BLOCKER`, because the checkpoint explicitly records the current CA-007-11 SaaS server-build blocker; this is the truthful state and not a reference/hash failure. `handoff show` is `VALID`. The checkpoint and handoff histories were preserved. The independent architect should read the checkpoint, H007 evidence and machine record before review.

## Authorized R3 remediation and alternative empirical validation — 2026-11-29

This addendum is the current implementer evidence. Earlier sections remain contemporaneous historical records, including the earlier Saasy backend failure, initial blocked CA-007-11, previous React runs and earlier wheel digests; they are not overwritten.

Functional remediation commit: 233faa10b8d828f61072a59082b9380736dd74ea. Full suite: 275 passed, 0 failed, 0 skipped (272-test baseline preserved, three regression methods added). Compileall passed. Five files changed: src/specforge/bootstrap.py, tests/test_sprint007_bootstrap.py, src/specforge/templates/python-local-automation/README.md, src/specforge/catalogs/starter-registry.v1.json and docs/operations/authorizations/sprint-007-product-owner-approval.md. No permanent dependency was added.

H007-03..05 are resolved by the implementer and submitted for independent review. V007-06 compared five candidates and selected mickasmt/next-saas-stripe-starter at immutable revision c6df229ae73c207e87356d5e592779c511a9b56d. No canonical Starter Advisor recommendation exists: its registry entry is needs_review and advisor_candidate_ref is null.

The remediated wheel specforge-0.0.1.dev0-py3-none-any.whl has SHA-256 226ad3f468cea9be465191deb103814b8bd2a0b83fc2dcd477c3d63d52d40630. It was installed into a fresh isolated Python 3.12.13 environment outside the checkout, without PYTHONPATH, editable install, borrowed system/user sites or checkout import. Six pinned runtime packages came from the verified local wheelhouse. 121 packaged payloads matched canonical resources; 44 Draft 2020-12 checks passed; catalog and CLI checks passed; Bootstrap plan/validate/apply ran from this distribution.

The new SaaS fixture, sprint007-mickasmt-saas, uses local Git identity git-local:ae8fd2774491c3cca7bc6dd5d2ae1f0e8e2c968c7d9801e77aa904bc2470807c and commit 52da9035029b64e04846f7662b506981da544d0e. Bootstrap imported the exact upstream revision as .specforge/upstream/mickasmt-next-saas-starter; source was not patched or manually reassembled. MIT attribution was preserved. Frozen pnpm install from the existing cache with lifecycle scripts disabled passed; typecheck/build passed; loopback startup, expected content on /, /docs and /blog, browser navigation and controlled shutdown were observed. Authentication, database, billing and payment behavior were not exercised. Outbound requests were not instrumented and a package vulnerability audit was not run.

The independent React fixture passed frozen dependency install, strict TypeScript typecheck, production build, loopback preview and initial browser render. The Python fixture passed its unit test and deterministic documented CLI. All three have distinct project/Git identities, manifests, locks, ownership inventories, checkpoints and handoffs; no remotes or implicit permissions were present. See sprint-007-r3-empirical-evidence.json for identifiers and digests.

| Criterion | Implementer submission | Independent acceptance |
|---|---|---|
| CA-007-10 | EMPIRICALLY_SATISFIED for remediated isolated distribution. | Pending. |
| CA-007-11 | EMPIRICALLY_SATISFIED_FOR_TESTED_SCOPE: alternative real SaaS app imported and public behavior executed; independent React and Python projects validated. | Pending. Authentication, database, billing and payments were not verified; no waiver claimed. |
| Sprint 007 / PR #8 | ACTIVE; PR open Draft. | Await independent review. |

Additional budget: USD 0. No merge, closure, release, Numera MX or Sprint 008 work occurred.

## Authorized R4 remediation addendum — plan binding and Project Root validation

The Product Owner authorized H007-06..H007-08, the explicit `ARCHIVE` and `PROJECT_ROOT` strategies, and affected regressions/empirical revalidation. The implementation commit is `65a24227dd522ded264e11e8dedf64d4ed9c8cd5`. The complete suite passed **292 tests** (275 prior tests preserved, 17 new methods; zero failures/skips). Compileall, schema meta-validation, catalog validation and diff-check passed.

The new installed-distribution SaaS fixture imported the pinned mickasmt starter at `c6df229ae73c207e87356d5e592779c511a9b56d` as `PROJECT_ROOT`, and executed from that generated root. Frozen offline install, typecheck, production build, local startup, `/`, `/docs`, `/blog` HTTP checks and browser navigation passed. The independent React/Vite fixture passed frozen install, TypeScript typecheck, build, loopback preview and browser assertions. The Python fixture passed its documented CLI and unit test. Three distinct local Git identities, manifests, SpecForge locks, ownership inventories, checkpoints and handoffs were verified. Full results and digests are in [R4 remediation evidence](sprint-007-r4-remediation-evidence.md) and [machine-readable empirical evidence](sprint-007-r4-empirical-evidence.json).

H007-06..08 are submitted for independent review. CA-007-10 is submitted as empirically satisfied after fresh isolated installation of the remediated wheel. CA-007-11 is submitted for the approved bounded three-project scope; the SaaS screen is not a security certification, authentication/database/billing/payments were not exercised, and browser requests to Fontshare were observed (complete outbound isolation was not established). There is no canonical Starter Advisor candidate reference for mickasmt; this remains an empirical fixture, not an Advisor recommendation. Earlier R1..R3 results and failures remain intact.

Sprint 007 remains ACTIVE, PR #8 remains open and Draft, global readiness remains blocked, and global progress remains UNKNOWN. No main change, merge, closure, release, Numera MX initialization, Advanced work or Sprint 008 work occurred. Independent architectural review is the next action.

## R5 H007-09 — implementer submission pending independent review

The Product Owner authorized only H007-09, focused regressions, affected validation, documentation and continuity under Feature Freeze. The implementation stages explicit Git blobs from no-follow verified bytes without `git add`, verifies exact index paths/modes/blob IDs and tree contents, verifies commit parent/tree postconditions, and preserves any mismatched commit for recovery. Detailed test outcomes, isolated installed-wheel evidence and the limits of the guarantees are in the [R5 evidence report](sprint-007-r5-h007-09-evidence.md). No independent acceptance is claimed; H007-09 and CA-007-07/08 remain pending the architect.

The R5 full suite passed 299 tests (292 preserved plus seven new methods), with zero failures/skips. The remediated wheel SHA-256 is `e64bbb14868c4ca05d779c45b4b0973d00b9eae8bf8642024b12ea5d70264603`. Four installed-distribution fixtures had first Git trees matching approved paths and blob digests, `COMPLETE` journals and Context Engine `READY/READY/VALID`. `bootstrap apply --json` has a separately disclosed pre-existing serialization failure after the React fixture completed; no fix was made outside R5 scope.

## R6 H007-10 — CLI JSON serialization correction submitted for review

The Product Owner separately authorized only H007-10, its focused CLI regression, affected validation, and documentation/continuity updates under Feature Freeze. The Product Owner reports the architect accepts H007-09 and CA-007-07/08 within scope and H007-01..09 as reviewed; the reported weighted reference is 95%, conditioned on H007-10 and CA-007-12. The architect did not independently rerun the R5 suite or recalculate its latest continuity digests. This is PO-reported review context, not H007-10 acceptance.

Functional commit: `fa2d9662f37733d74e18cffac450d65c3f6dca2f`. `git.handoff_path` is now a project-relative POSIX string at the structured-result boundary; internal file operations retain the filesystem `Path`. The full suite passed **300 tests, 0 failures, 0 skips** (299 prior tests preserved, one new end-to-end CLI method). The fresh isolated R6 wheel is `2935622f46d3d721cfa0a5c82917f5cbdfeb49a6f58f7249cd99d5ba917c28aa`. An installed owned-profile fixture returned valid JSON, exit 0, `APPLIED_LOCAL`, a `COMPLETE` journal, exact 33-path baseline, clean Git tree and Context Engine restore/audit/handoff `READY/READY/VALID`. The focused negative case retained exit 5 and a structured `BLOCKED` result. Full digests and provenance are in the [R6 evidence report](sprint-007-r6-h007-10-evidence.md) and [machine-readable record](sprint-007-r6-h007-10-evidence.json).

R6 does not repeat R4/R5 application builds or browser checks. Temporary test environments and generated fixture trees are documented as reproducible validation artifacts, not indispensable recovery context. H007-10 remains pending independent review; CA-007-12 and separate authorized closure remain pending. Sprint 007 remains ACTIVE; this addendum changes no criteria, weights or historical R1–R5 results.

## Final README, squash merge and administrative closure — 2026-11-30

Under the Product Owner's final authorization, the root README was redesigned in Spanish before merge. The pre-merge documentation pass changed only README.md; its required sections, three Mermaid diagrams, nine local links, 20 CLI command names and diff-check were validated. README.en.md was deferred. No broad functional suite was rerun for the documentation-only pass; the R6 full suite remains 300 passed, 0 failed, 0 skipped from its original execution.

PR #8 was squash-merged from feature HEAD 3ab30a12a9b806c82332dbec531109da767b1679 as 8421662ea79d76adf2e53e4466c4e1683d29a649. Sprint 007 was then closed administratively after post-merge continuity, under explicit Product Owner authorization. The R6 correction remains implementer-tested; no new independent architectural acceptance of H007-10 or weighted acceptance percentage is asserted. CA-007-12 documentation/handoff/continuity work is complete for the authorized administrative closure. Details and preserved limitations are in the [closure evidence](sprint-007-closure-evidence.md).

The historical R6 checkpoint remains intact and reports COMMIT_NOT_ANCESTOR after squash; this is expected. A new checkpoint and handoff were generated from main by Context Engine. The current pointer, generated checkpoint report and active handoff contain their IDs and integrity data. Restore/audit outcomes and any remaining blocker are preserved as observed; no status was changed to READY merely to complete closure. Global readiness remains blocked, global progress UNKNOWN, Core v0.1.0 unreleased, Numera MX uninitialized, and Sprint 008 NOT_STARTED and unauthorized.
