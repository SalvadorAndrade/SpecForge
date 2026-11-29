# Sprint 007 — Authorized R3 remediation and alternative SaaS evidence

**Observed:** 2026-11-29
**Branch:** feature/sprint-007-bootstrap-engine
**PR:** [#8 — open Draft](https://github.com/SalvadorAndrade/SpecForge/pull/8)
**Functional remediation commit:** 233faa10b8d828f61072a59082b9380736dd74ea
**Additional budget:** USD 0

This record adds the Product Owner-authorized H007-03, H007-04 and H007-05 remediation and the bounded alternative-starter validation. It does not replace or reinterpret the earlier Next.js SaaS Starter, Saasy, React or Python results. Machine-readable results, hashes and per-fixture continuity are in [R3 empirical evidence](sprint-007-r3-empirical-evidence.json).

## Remediation results

| Finding | Cause and correction | Regression evidence | Implementer status |
|---|---|---|---|
| H007-03 — credentials in test paths | Test directory/file names no longer make credential-like values safe. Test context remains metadata. Arbitrary test JSON literals return NEEDS_REVIEW; ambiguous source literals return NEEDS_REVIEW or BLOCKED; recognized tokens and private keys remain BLOCKED regardless of path. | Added adversarial JSON/source test path cases for literal values, nested/misleading test paths, tokens, private keys, ambiguous fixture passwords, recognized placeholders, empty credentials, seed defaults, and exact review invalidation after digest or source-revision changes. | Implementer corrected and tested; independent review pending. |
| H007-04 — ambiguous credential expressions | SAFE_REVIEWED now requires a bounded, positively recognized safe expression or exact scoped review. A credential reference somewhere inside a larger expression no longer makes the whole expression safe. | Added cases for environment accessors, empty/environment fallbacks, conditionals, concatenation, templates, unsupported calls, hashing literal inputs, schema/type declarations with and without defaults, credential-related status labels, unsupported multiline expressions and comments. | Implementer corrected and tested; independent review pending. |
| H007-05 — Python generated README | Canonical README now invokes the actual src-layout module CLI using its normalized package name. | Generated “Billing Data Lab + API!”, normalized to billing_data_lab_api, then executed both documented CLI and unittest commands successfully. | Implementer corrected and tested; independent review pending. |

The full suite preserved the prior 272-test state and now reports **275 passed, 0 failed, 0 skipped**. Three regression methods were added. Compileall passed. No permanent SpecForge dependency was added.

The screening remains bounded. It does not prove that source content is safe, authenticate a reviewer, or replace a complete secret or dependency audit. High-confidence credentials, private keys, sensitive path restrictions, exact repository/revision/path/digest/category review binding, and apply-time source revalidation remain enforced.

## Bounded candidate comparison

The authorized search reviewed no more than five candidate sources at metadata/source level and attempted a full install/build on one new candidate.

| Candidate | Preliminary disposition |
|---|---|
| mailkite/saas-startup | Rejected before pin/install/build due to default or test seed credential risk. |
| MuathHassoun/multitenant-starter | Rejected before pin/install/build due to default or test seed credential risk. |
| devloadout/saas-starter-kit | Rejected before pin/install/build because its license was not verified. |
| lunny111/nextjs-saas-starter | Rejected before pin/install/build due to the Postgres/Docker path and seed-credential concerns. |
| mickasmt/next-saas-stripe-starter | Selected for a bounded local test at immutable commit c6df229ae73c207e87356d5e592779c511a9b56d. |

The earlier [preferred Next.js SaaS Starter](https://github.com/nextjs/saas-starter/tree/6e33e58b1e553a41fe22e6b941a7229a002de361) remains blocked before apply; its historical result is unchanged. The pinned [Saasy source](https://github.com/pilotpirxie/saasy/tree/951dedc1160ce06eaea784b4eebf3151bc53807b) retains its prior successful import/client evidence and upstream server TS2345 failure; it was not patched. The exact earlier failures remain in [prior empirical evidence](sprint-007-empirical-validation.md).

No canonical Starter Advisor candidate exists for mickasmt. The added Starter Registry item has no Advisor reference and remains needs_review. This bounded empirical selection is not a reusable Advisor recommendation.

## Remediated isolated SpecForge distribution

The remediated wheel was built without build isolation or network access, then installed from a hash-verified local wheelhouse into a fresh Python 3.12.13 virtual environment outside the checkout. The environment used no checkout imports, editable install, borrowed site-packages or PYTHONPATH.

- Wheel: specforge-0.0.1.dev0-py3-none-any.whl
- SHA-256: 226ad3f468cea9be465191deb103814b8bd2a0b83fc2dcd477c3d63d52d40630
- Runtime validation dependency: jsonschema 4.26.0; installed transitives and wheel hashes are listed in the machine record.
- Installed CLI: specforge 0.0.1.dev0.
- Packaged canonical payload members compared: 121; mismatches: 0.
- Draft 2020-12 schema meta-validations: 44; catalog validation: VALID.
- Bootstrap plan, validation and apply were exercised using this final installed wheel for all three fixtures.

This is new R3 evidence for the changed source, not a carry-forward of the earlier wheel’s result.

## Selected starter provenance and execution

The selected [mickasmt/next-saas-stripe-starter source](https://github.com/mickasmt/next-saas-stripe-starter/tree/c6df229ae73c207e87356d5e592779c511a9b56d) is pinned to commit c6df229ae73c207e87356d5e592779c511a9b56d. Its LICENSE.md states MIT and the notice was retained. The license SHA-256 is 93cd3561be70fbc975f5a6345bed41fccd14033c85e3b6caafc530fe1d7dd007. The package manifest SHA-256 is f786ddbcd5a64c9a3cb60b63b42d03a3127ac11f5d6f758a204c45a5eedb23f8; the native pnpm lock SHA-256 is 617c5f80051dd4712cdf2b0e073ad6b4f3b79d84bbf7f57f3297235b3bc97392.

Bootstrap’s actual external-starter passthrough archived 221 screened source files under .specforge/upstream/mickasmt-next-saas-stripe-starter. Inventory SHA-256: f0c7cdfde2ea934ec0d7a8ee3f67b7151a81e3eb8a946aafa01ad41ae18a38d6. Screening recorded 30 SAFE_REVIEWED findings, with zero BLOCKED and zero unresolved NEEDS_REVIEW findings under the bounded policy. The safe example environment file was not sourced or executed. Upstream Git history, workflows and agent instructions were not imported. No upstream source file was modified.

The passthrough archives the starter; it does not integrate application source at the generated project root. For this empirical run, the actual imported Next.js application was installed, built and started from its archived source path. This distinction is preserved explicitly.

Using Node v25.7.0 and pnpm 12.15.0, the frozen lockfile install completed offline with lifecycle scripts disabled. Typecheck and production build passed. The production server became Ready in 155 ms on loopback and was stopped with controlled SIGINT. HTTP checks passed for /, /docs and /blog. Browser inspection observed the home page, navigated Docs to Introduction, then Installation to its content. This verifies public content and navigation.

Authentication, database, billing and payment behavior were not tested. No database, account, payment, infrastructure or external authentication service was created. The source contains a public GitHub repository metadata endpoint and optional GITHUB_TOKEN use; GITHUB_TOKEN and GH_TOKEN were absent in the observed launch environment. Outbound requests were not instrumented. No credentials or private project data were intentionally supplied. No npm/pnpm dependency audit or comprehensive security review was performed.

## Three independent fixture results

| Fixture | Structural generation | Dependency/install | Type check | Build | Start / HTTP | Functional assertion |
|---|---|---|---|---|---|---|
| Real SaaS starter archive | VERIFIED | EXECUTED_PASS, frozen pnpm lock, scripts disabled | EXECUTED_PASS | EXECUTED_PASS | EXECUTED_PASS on loopback; three routes returned 200 | Browser verified home and Docs-to-Installation navigation. Service-backed features remain untested. |
| React/Vite/TypeScript | VERIFIED | EXECUTED_PASS; 69 npm packages; scripts disabled; package-lock SHA-256 2f0028bd59061c04834fd390b3fd84b15349a7a518a82cb61aa897e2d655cff1 | EXECUTED_PASS | EXECUTED_PASS | Production preview on loopback; HTTP 200; controlled shutdown | Browser rendered the generated fixture heading and description. |
| Python local automation | VERIFIED | NOT_APPLICABLE; standard library only | NOT_APPLICABLE | NOT_APPLICABLE | NOT_APPLICABLE | README CLI ran twice with identical output; one unit test passed; output is 28 bytes with SHA-256 98bb05d018abecae5ee60010c590f8f3a590893162c46621f8ea49b4db959ed5. |

All projects have separate identities, Git repositories, manifests, SpecForge locks, ownership inventories, checkpoints and handoffs. They have no remotes; each worktree is clean; project identities and repository identities are distinct; no master private identity or historical sprint records were found. Each current checkpoint has a matching pointer digest; restore and context-audit returned READY; handoff show returned VALID, with allowed_operations empty and permission_grant false. The Python context correction preserved earlier history and points to its newest checkpoint chk-264335a91a38 and handoff hof-70408a158ee2.

Exact per-project IDs, HEADs, manifests, lock and ownership hashes, checkpoints and handoff digests are in [R3 machine evidence](sprint-007-r3-empirical-evidence.json). The full temporary projects, package caches, node_modules and virtual environments are not published.

## Acceptance submission and remaining limits

- **CA-007-10:** submitted as empirically satisfied by the implementer for the remediated isolated distribution. Independent architectural acceptance is pending.
- **CA-007-11:** submitted as empirically satisfied by the implementer for the tested scope: actual imported starter public routes/navigation, owned React fixture and Python local automation. Independent architectural acceptance is pending. Authentication, database, billing and payment behavior remain explicitly unverified.
- **H007-03 through H007-05:** corrected and regression-tested; independent review pending.
- Sprint 007 remains ACTIVE; PR #8 remains open and Draft; global readiness remains BLOCKED; global progress remains UNKNOWN.
- Additional budget remains USD 0. No merge, closure, release, Numera MX initialization, Advanced work or Sprint 008 is authorized.

This is implementer evidence, not independent architectural acceptance. The next activity is independent review of the remediation, source archive semantics and CA-007-11 scope.
