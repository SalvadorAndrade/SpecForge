# Sprint 007 — Initial Authorized Empirical Validation (Historical)

**Observed:** 2026-11-29
**Branch:** `feature/sprint-007-bootstrap-engine`
**PR:** [#8 — Draft](https://github.com/SalvadorAndrade/SpecForge/pull/8)
**SpecForge source revision:** `70fb34d6ee8660c0d979276a26dacf67cca910d2`
**Additional budget:** USD 0
**Functional SpecForge changes in this initial phase:** none; subsequent H007 remediation is recorded separately.

This report records empirical work within the Product Owner's bounded addendum in the [authorization record](authorizations/sprint-007-product-owner-approval.md). It does not claim independent architectural acceptance. The machine-readable record contains digests, commands, exit codes, dependency versions, fixture identities and Context Engine results: [sprint-007-empirical-evidence.json](sprint-007-empirical-evidence.json).

The initial results below remain historical and are not rewritten. The later Product-Owner-authorized corrections and affected revalidation supersede the current React-template and external-starter statuses described here; see [H007 remediation and empirical revalidation](sprint-007-h007-remediation-evidence.md) and the `h007_revalidation` object in the machine-readable record.

## CA-007-10 — isolated installation

**Implementer result: EXECUTED and VERIFIED; submitted as empirically satisfied for independent review.**

The wheel was built from the unchanged functional source using existing `uv 0.11.2`, `setuptools 84.2.1` and `wheel 0.46.3`. Final wheel:

- `specforge-0.0.1.dev0-py3-none-any.whl`
- SHA-256: `f530ec9370240dc68a36d164643450e79c260c100eff44319eba010b9483d56e`

It was installed in a newly created Python 3.12.13 virtual environment outside the checkout. The venv had `include-system-site-packages=false`, user-site disabled and no `PYTHONPATH`. `specforge` and `jsonschema` import origins were directly observed inside the new environment. The six pinned runtime dependency wheels were downloaded from official PyPI artifacts, checked against hashes in a local lock file and installed offline with `--no-index --require-hashes`:

| Package | Installed version |
|---|---:|
| jsonschema | 4.26.0 |
| attrs | 26.1.0 |
| jsonschema-specifications | 2025.9.1 |
| referencing | 0.37.0 |
| rpds-py | 2026.9.1 |
| typing-extensions | 4.16.0 |

Exact wheel hashes are in the JSON record. SpecForge's permanent dependencies were not changed. The installed entry point reported `specforge 0.0.1.dev0`. Catalog, skill registry and generated Project Manifest validation returned `VALID`. Forty-three packaged Draft 2020-12 schemas and the packaged canonical Project Manifest schema passed meta-validation. All 122 non-metadata wheel payload members, including code and resources, matched their canonical sources byte-for-byte; there were zero mismatches.

Bootstrap `plan`, `validate` and `apply` ran successfully from the first isolated wheel exercise of this same unchanged functional source. The later final wheel was installed into a second fresh venv, its package origins/resources/schemas and CLI were verified, and it retained the same canonical payload. The generated Python project was produced through Bootstrap from the installed distribution; its Context Engine checks were rerun with the final installed wheel and returned restore `READY`, context-audit `READY`, handoff `VALID`, `allowed_operations: []` and `permission_grant: false`.

The full SpecForge regression result **268 passed, 0 failed, 0 skipped** is from the earlier completed suite. It was not rerun because this phase made no functional source or test changes.

## CA-007-11 — fixture results

| Fixture | Generated | Dependencies | Type check | Build | Start / HTTP | Functional evidence |
|---|---|---|---|---|---|---|
| Pinned real Next.js SaaS starter | **Blocked before apply** | Not installed | Not run | Not run | Not run | No external project was produced |
| Owned React/Vite/TypeScript minimal | Yes | 66 packages installed from npm with lifecycle scripts disabled | **Blocked** | **Blocked** | Vite started on loopback; HTTP 200 | Initial page rendered; no further interactions |
| Python local automation | Yes | Not applicable; no third-party runtime dependency | Not applicable | Not applicable | No server required | 1 unittest and deterministic local CLI assertion passed |

### Real starter provenance and import gate

The preferred [Next.js SaaS Starter](https://github.com/nextjs/saas-starter/tree/6e33e58b1e553a41fe22e6b941a7229a002de361) was pinned to commit `6e33e58b1e553a41fe22e6b941a7229a002de361`. Its pinned [`LICENSE`](https://github.com/nextjs/saas-starter/blob/6e33e58b1e553a41fe22e6b941a7229a002de361/LICENSE) states MIT and copyright 2025 Vercel. The pinned [README](https://github.com/nextjs/saas-starter/blob/6e33e58b1e553a41fe22e6b941a7229a002de361/README.md) describes authentication, dashboard/CRUD, basic RBAC, Stripe payments, PostgreSQL and Drizzle. It instructs a Stripe account login and database setup, migrations and seed for local use. Root package metadata uses pnpm lockfile version 9, has no `engines` or `packageManager` field, and declares 27 runtime dependencies. No install lifecycle hook exists in the root package manifest.

The installed Bootstrap planner evaluated that exact source and returned **`BLOCKED`**, CLI exit code **5**, and `write_performed: false`. Its reasons were `.env.example` matching the excluded credential-like path rule and `lib/db/schema.ts` plus `lib/db/seed.ts` matching credential-content screening. `bootstrap apply` was not run. No upstream script, dependency, database, payment account or service was run or created. This is a reproducible importer/source-policy blocker; this report does not call the source malicious and does not bypass the control.

GitHub's [repository security-advisory page](https://github.com/nextjs/saas-starter/security/advisories) displayed no published repository advisories at observation time. That does not establish that the project or dependencies are secure. `npm audit` and complete bundled third-party license review were not performed.

[Wasp Open SaaS](https://github.com/wasp-lang/open-saas/blob/main/README.md) was considered from its official README. It describes a Wasp toolchain and Stripe/Polar/Lemon Squeezy, analytics, S3, email and OpenAI integrations; local-only operation and dependency/license details were not established. It was not downloaded, installed or used as a substitute. No dashboard template was passed off as a SaaS starter.

### React/Vite fixture

The generated project `sf007-react-vite` received npm `11.10.1` / Node `v25.7.0` resolution using the official npm registry. `npm install --package-lock-only --ignore-scripts --no-audit --no-fund` and `npm ci --ignore-scripts --no-audit --no-fund` both exited 0; 66 packages were installed. The lockfile is retained as [sprint-007-react-vite.package-lock.json](empirical-artifacts/sprint-007-react-vite.package-lock.json), SHA-256 `eafa7f6a54fe84c2ec7baf82958b66c1c58d0c2b09fd7ee1b83ff1a37755900e`.

`npm run build` exited 1 because strict TypeScript could not type-check JSX without `@types/react` and `@types/react-dom`; Vite's production build stage was not reached. No generated file was patched. The local dev server started on `127.0.0.1:4179`, served HTTP 200, and was shut down with SIGINT. A local browser showed the synthetic page title, heading and one main element. This is a basic initial-render check; no further user interactions or production behavior were demonstrated. The React project's checkpoint records the blocker: restore and context audit return `BLOCKED`; its handoff remains `VALID` and grants no operations.

Minimum correction proposed for a later authorized remediation: add compatible React declaration packages to the canonical React/Vite profile, regenerate the fixture and rerun type-check/build. No such functional change is authorized or included here.

### Python automation fixture

The independent project `sf007-python-automation` ran one unittest and its deterministic CSV CLI using the installed SpecForge distribution environment, with synthetic input only. Expected output was `id,value\n1,offline-synthetic\n`, SHA-256 `dfaf8eba8192442ac2b868bcdd754db37e6cb05acf10d136dee39bce055d55da`; the small output artifact is [sprint-007-python-automation-output.csv](empirical-artifacts/sprint-007-python-automation-output.csv). No web server, database or external service was needed. Its current Context Engine results are restore `READY`, context-audit `READY`, handoff `VALID`, no remote, no permission grant and no allowed operations.

The Python and React fixture repositories have distinct project IDs, local Git identities, manifests, SpecForge lock/ownership inventories, checkpoints and handoffs. Neither has a remote or a dependency on the original checkout. The real external SaaS source did not reach Bootstrap apply and therefore has **no generated project identity or project context artifacts**. The three-fixture independence condition is consequently incomplete.

## Security, costs and scope

- npm lifecycle scripts were disabled for install; upstream starter scripts were reviewed but not run.
- No payment account, database/cloud service, external auth/storage, infrastructure or production configuration was used.
- No MCP was activated. No private repository contents or credentials were sent to package registries.
- The repository advisory observation is limited; no npm dependency audit was run.
- No permanent SpecForge dependency, functional code or test change was made; additional budget remains USD 0.

## Acceptance status and next step

- **CA-007-10:** empirically satisfied by the implementer for the isolated-install scope; independent architectural acceptance pending.
- **CA-007-11:** blocked, not passed or waived. The actual SaaS starter fails current source screening before import, and the owned React fixture cannot type-check/build with the canonical template.
- **Next step:** independent architectural review of the importer screening result and React template defect. If a minimal functional correction is approved, obtain separate authorization before implementation and rerun only affected checks. Otherwise select another pinned SaaS starter that passes current controls. Sprint 007 stays ACTIVE; PR #8 stays open and Draft.
