# Sprint 007 catalog source observations

**Observed:** 2026-11-28. **Method:** read-only examination of official project repositories, official project pages and the Agent Skills specification. No candidate repository was cloned, downloaded, executed or installed. A source page's own claims remain `reported`; they do not establish pinned-source compatibility, security, maintenance, total cost or approval.

## Starter Registry

The catalog contains 21 candidates. Most external entries remain `needs_review`/metadata-only because the catalog does not pin an immutable source revision and inspect its complete files, license scope, dependencies, security and costs. The three code generation profiles are a separate capability set: Python local automation and owned React/Vite/TypeScript generation, plus a constrained Next.js SaaS source-passthrough profile. A catalog entry alone does not select or generate a project.

The supplied [Next.js SaaS Starter](https://github.com/nextjs/saas-starter), [Wasp Open SaaS](https://github.com/wasp-lang/open-saas), [Shadcn Admin](https://github.com/satnaing/shadcn-admin), [Materio Free](https://github.com/themeselection/materio-mui-nextjs-admin-template-free), [Modernize Free](https://github.com/adminmart/Modernize-Nextjs-Free), and [Refine](https://github.com/refinedev/refine) repository identities were inspected. Their revisions and license scope are not asserted as verified in the catalog.

Mantis is identified as [`codedthemes/mantis-free-react-admin-template`](https://github.com/codedthemes/mantis-free-react-admin-template). Its repository page lists an MIT license and a `master` branch; its release page reports v2.2.0. The catalog records those as reported, with no immutable release commit or full asset review, so it stays `needs_review`.

Berry is identified as [`codedthemes/berry-free-react-admin-template`](https://github.com/codedthemes/berry-free-react-admin-template). Its repository page lists MIT and the `main` branch. The catalog source now records `main`; no revision is pinned and included third-party asset rights are not assessed, so it stays `needs_review`.

OpenStarterKit's authoritative repository identity is [`openstarterkit/nextjs-saas-starter-kit`](https://github.com/openstarterkit/nextjs-saas-starter-kit), linked from [openstarterkit.dev](https://openstarterkit.dev/). The publisher describes a Next.js SaaS starter and reports Better Auth, Stripe, Prisma, Tailwind CSS, TypeScript and MIT. The catalog records these as reported, with no pinned commit, dependency audit or scoped redistribution review. It is metadata-only and cannot be imported by the current passthrough adapter.

## UI/UX Registry

The registry contains 12 visual resources and four owned declarative design profiles: Enterprise, Modern Minimal, Creative Studio and Dark Tech. Libraries, design references and agent skills are separate kinds. Impeccable reuses its Sprint 006 skill identity; React Bits and Aceternity remain under review for exact license scope.

The [Materialize official repository](https://github.com/materializecss/materialize) is identified as `materializecss/materialize`; its page lists MIT and `main`. This does not pin a current package revision or establish current project compatibility, so its catalog status remains `needs_review`.

## Feature Registry

The registry contains 33 providers across the approved feature categories. Candidate metadata remains conservative: provider, license, security, compatibility, cost and version fields stay unknown or reported unless source evidence is pinned. Selection never installs code; required transitive providers are checked and unresolved required evidence blocks a confirmed compatible plan.

## Skills and sources

The [Agent Skills specification](https://agentskills.io/specification) was checked for the required `SKILL.md` YAML frontmatter, directory naming and required `name` and `description` fields. Bootstrap ships only the repository-owned reviewed skills selected for a project. It does not install external skills.

These observations are a bounded source-identity review, not a complete legal, security or compatibility assessment. Unpinned, inaccessible or otherwise unresolved candidate details remain `UNKNOWN`/`NEEDS_REVIEW`; no external source is approved for the real SaaS pilot by this catalog work.

## Authorized empirical source review — 2026-11-29

The Product Owner authorized free source and dependency downloads, isolated installs and local testing only for CA-007-10/11. The scope is recorded in the [authorization addendum](../operations/authorizations/sprint-007-product-owner-approval.md). This empirical attempt does not change catalog approval or the independent-review boundary.

### Next.js SaaS Starter — pinned source and import result

The authoritative public repository is [nextjs/saas-starter](https://github.com/nextjs/saas-starter). The isolated source review pinned commit [`6e33e58b1e553a41fe22e6b941a7229a002de361`](https://github.com/nextjs/saas-starter/tree/6e33e58b1e553a41fe22e6b941a7229a002de361), dated 2025-12-11. The source checkout was read-only and temporary; it was not copied into SpecForge, and its Git history was not imported.

| Item | Observation |
|---|---|
| License | The pinned [`LICENSE`](https://github.com/nextjs/saas-starter/blob/6e33e58b1e553a41fe22e6b941a7229a002de361/LICENSE) identifies MIT, copyright 2025 Vercel. The license text must be preserved if import is later approved. This did not assess every bundled third-party right. |
| Source digests | `LICENSE` `20ea571df8e6868cf80e0c5262f535cc3d854f1416ae33f856f15544ebc65512`; `README.md` `fa5ca24285adf44bb5061de1904b6651d9d294598ae5f495c2fbe31dd317aca7`; `package.json` `a400adb82feae55f2a9a7453be65f8d33fc3942b48ec8532a0ba7aeb32dc9465`; `pnpm-lock.yaml` `f289636b937c0330b631b0e1b9dc455d78714903fec88d5620cc54f95a76c54b`. |
| Runtime / package manager | README documents Next.js and uses `pnpm`; lockfile version is `9.0`. `package.json` declares neither `engines` nor `packageManager`. There are 27 direct runtime dependencies and no dev dependencies in that manifest. |
| Included functionality | Pinned README describes authentication, dashboard/CRUD, basic RBAC, activity logging, subscription management and Stripe Checkout/Customer Portal. It identifies PostgreSQL, Drizzle, Stripe and shadcn/ui. These are upstream-described capabilities, not verified working behavior in this run. |
| Services / scripts | README's local setup requires a Stripe login and database setup, migration and seed. Scripts include `db:setup`, `db:seed`, `db:generate`, `db:migrate` and `db:studio`; `db:setup` invokes `npx tsx`. No script, package manager, database, payment integration or service was run. |
| Lifecycle hooks | The root package manifest contains no `preinstall`, `install`, `postinstall` or `prepare` script. This did not make its other scripts trusted or authorize their execution. |
| Security observations | GitHub's [repository advisory page](https://github.com/nextjs/saas-starter/security/advisories) showed no published advisories at review time. This is not a dependency audit or a statement that the starter is vulnerability-free. `npm audit` was not run; transitive dependency and bundled-license review remains incomplete. |
| Source inventory | The existing Bootstrap inventory contained 52 entries, digest `3cccf89c87d0eed91769f55f6fada87cb09947e2e159aba22530b1e9d83920ff`. The source includes `.env.example` and the database schema/seed files. No values from those files are reproduced here. |
| Bootstrap plan | The installed SpecForge CLI returned `BLOCKED` before any write: excluded credential-like path `.env.example`; credential screening matched `lib/db/schema.ts` and `lib/db/seed.ts`. `write_performed` was false. `bootstrap apply` was not attempted. The source and its scripts were not modified to bypass this control. |

This is a confirmed blocker in the current source/import-policy combination, not proof that the public source is malicious. The file-content matches may include safe schema fields, but the deterministic importer cannot establish that distinction. Do not broaden the allowlist or copy the sample seed. CA-007-11 requires independent architectural review of a narrowly scoped handling policy or selection of another pinned React/Node SaaS source that passes existing controls; any functional policy change requires separate authorization before implementation. The exact plan result and evidence digests are in [the empirical report](../operations/sprint-007-empirical-validation.md) and [JSON record](../operations/sprint-007-empirical-evidence.json).

### Alternative considered: Wasp Open SaaS

The official [Wasp Open SaaS README](https://github.com/wasp-lang/open-saas/blob/main/README.md) describes a Wasp-based React/Node/Prisma template with Stripe, Polar or Lemon Squeezy, analytics, S3 and email integrations, plus an OpenAI API example. The README calls it open-source and free, but this observation did not pin a revision or inspect its license file, dependency inventory or scripts. It would introduce a Wasp toolchain and multiple optional external integrations, and no local-only configuration was verified. It was therefore kept as `NEEDS_REVIEW`; it was not downloaded, installed, imported or run as a substitute.

No dashboard template was substituted for the required SaaS starter. No real SaaS project was materialized in this initial preferred-source attempt; the later authorized Saasy revalidation is recorded below.

## H007 authorized external-source revalidation — 2026-11-29

The prior Next.js SaaS Starter finding remains unchanged: that exact revision was blocked before apply and was not waived. After the Product Owner authorized H007-02, the bounded classifier was exercised on a different immutable candidate for the empirical SaaS fixture: [`pilotpirxie/saasy`](https://github.com/pilotpirxie/saasy), commit [`951dedc1160ce06eaea784b4eebf3151bc53807b`](https://github.com/pilotpirxie/saasy/tree/951dedc1160ce06eaea784b4eebf3151bc53807b). The pinned `LICENSE.md` states MIT; its SHA-256 is `867c0cc5be6783df1c2f63c0f881efa469d9fd1765999eaca618fe41c48c21b4`. The imported source retained `LICENSE.md` and README attribution, excluded `.git`, and configured no remote. The 173-entry import inventory digest is `baff15e44be75077a1d389740fc5e6b8b2a08e3aa46303df33fac797f8699068`.

The installed remediated Bootstrap screen classified 102 findings as `SAFE_REVIEWED`, with redacted output. This is the classifier's bounded result, not a complete secret or security audit. The project imported and its client built; its server build failed on an upstream TypeScript `TS2345` error at `packages/server/src/data/prismaFixSequences.ts:25:20`. The server was not started, and database, SMTP, OAuth and billing behaviors were not verified. `Starter Advisor` has no canonical candidate reference for Saasy; the candidate was selected only for this authorized empirical test, while Bootstrap reported `COMPATIBLE_FOR_STRUCTURAL_GENERATION`. This was not an Advisor recommendation. See the [H007 evidence](../operations/sprint-007-h007-remediation-evidence.md) and [machine record](../operations/sprint-007-empirical-evidence.json).
