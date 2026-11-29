# Bootstrap Engine — Sprint 007 contract

**State:** Sprint 007 implementation candidate; code and local fixtures are present on `feature/sprint-007-bootstrap-engine`. Independent architectural acceptance, real external-starter validation and authorized closure remain pending. The wheel was installed and exercised in a fresh venv outside the checkout using existing local dependencies; an isolated offline dependency-wheel installation was not performed. This document reports the current implemented Core subset, not a release claim.

## Boundaries

Bootstrap is a local in-process coordinator. It reuses Discovery/Manifest/Readiness, Sprint 004 advisors and cost governance, Sprint 006 registries and skill recommendations, approval evidence, `safe_repo_path()`, Git Inspector and Context Engine. It does not add another scoring, readiness, approval, task, context or package dependency-resolution engine. A new catalog contains only metadata that has no existing canonical source; where an advisor already owns candidate identity, the new record stores its advisor ID reference rather than cloning advisor evidence.

The project profile is user input, not an approval. An output `RECOMMENDED` is not a selection, a selection is not approval, approval is a declaration rather than authentication, readiness is not permission, and a plan does not authorize apply. No process can infer effective filesystem or platform permissions from JSON.

## Operations

| Operation | Input | Result | Effects |
|---|---|---|---|
| Catalog validate/list | Packaged versioned JSON catalogs | Schema, stable-ID/reference/dependency checks and conservative metadata state | READ |
| `init` | Interactive answers or one JSON profile | Deterministic profile validation and plan preview; cancellation is side-effect-free | READ |
| `bootstrap plan` | Confined profile plus current canonical Discovery/Manifest inputs, catalogs, source inventory and destination | Versioned plan with exact digests, compatibility, readiness stage, files, owners, conflicts, effects, budget and approval requirements | READ; does not create files or initialize Git |
| `bootstrap validate` | Saved plan and its source references | Recompute source/catalog/policy/destination identities and digest; changed input is stale | READ |
| `bootstrap apply` | Current plan, matching approval evidence and exact destination | Staged, no-clobber local materialization or a structured failure/journal | LOCAL_WRITE only; separate effective permission still applies |

The plan uses a fixed `evaluated_on` value, canonical JSON serialization and SHA-256. A plan digest is an integrity and input-identity value, never an authorization token. Apply must re-read every relevant source, approval, catalog, policy and destination fact immediately before writing. A changed fact invalidates the affected plan.

## Readiness staging

Before generation, run existing G0 on the supplied Discovery brief and profile; validate the candidate Project Manifest against the single canonical schema and perform deterministic composition checks. A new project cannot already satisfy post-generation file, Git identity or context checks, so those checks are marked `PENDING_POST_GENERATION`, never treated as READY. Existing-project initialization can validate its present Manifest/G1/G2 inputs before planning. After materialization and after establishing a real local Git baseline, validate the generated Manifest and applicable G1/G2/context checks again. No gate status is accepted from caller-supplied strings.

## Catalog and composition model

The Starter Registry is the canonical extended source for import/generation provenance; `advisor_candidate_ref` links it to Sprint 004 rather than duplicating advisor scores. UI/UX and Feature Registries are independent catalogs because those records did not previously have a canonical source. Packaged copies and templates must hash to their repository-owned canonical inputs. Each claim records source, observation date, version/revision when verified, state (`verified`, `reported`, `estimated`, `unknown`), confidence/limitations and the subject it supports. Cataloging a candidate does not approve it. Unknown license rights, source revision, compatibility, security, maintenance or cost stay UNKNOWN/NEEDS_REVIEW.

Compatibility is hard-constraint and relation based over a bounded explicit selection. It checks required runtime/framework, stack profile, required/transitive feature constraints, duplicate/conflicting providers, no-UI needs, mandatory services, deployment, license, security, maintenance and cost. Known incompatibility excludes the composition; unknown mandatory facts require review or block according to impact. It does not solve arbitrary package semver graphs. Native lockfiles are separate evidence.

## File ownership and apply

Every operation records a normalized relative path, source digest, size and ownership (`framework_generated`, `upstream_derived`, `user_owned`). Absolute paths, traversal, `.git`, reserved names, duplicate normalized or case-folded paths, symlinks/junction escapes, special files, secrets, size/count excess and unexpected source/destination changes are rejected. Import never reads through untrusted links. Skip dependency directories, caches, build output and upstream agent policy; never execute scripts, hooks, lifecycle commands or inherited workflows.

New projects use a bounded stage on the destination filesystem, validate staged content, then create the destination exclusively and materialize using exclusive file creation. Existing-project additions never replace a file; a conflict stops. A journal names only directories/files created by the current operation. Failure recovery may remove only those owned outputs. There is no universal multi-file transaction guarantee. Any incomplete rollback reports `PARTIAL_ROLLBACK`; it never reports success.

No-clobber and race-safe behavior is tested with temporary filesystems. Platforms that cannot demonstrate the supported no-follow/confinement behavior fail closed. Real project apply requires approval bound to the plan digest, project, operation, exact destination, validity and any positive budget, plus actual host permission.

## Generated project and lock

An independent project receives only applicable resources: project identity, canonical manifest, `AGENTS.md` and selected adapter projection, approved project-scope skills, governance and docs, `.specforge/lock.json`, local source tree and Context Engine artifacts after a valid repository identity/baseline. It does not receive SpecForge's identity, decisions, historical sprints, evidence, approvals, secrets, repository URL or Git history. No remote is created. A local Git baseline is created only if the plan includes it and author identity is explicitly supplied/observed; no commit identity is fabricated.

The lock records the plan/template/catalog digests, selected pinned sources, generated file inventory/hashes, ownership, license/attribution references and pending setup. It excludes itself, mutable runtime context, credentials, caches and native application lockfiles. It is a provenance baseline, not an upgrade engine.

## CLI and empirical truth

`specforge init`, `specforge bootstrap catalog|plan|validate|apply` are local. Init and plan are read-only; apply is explicit and approval-bound. The interactive wizard supports the owned Python local CLI and React/Vite/TypeScript profiles, selection inputs, `recommended`, and cancellation at any prompt. Other cataloged stacks remain `NEEDS_REVIEW` until a generation adapter exists. None downloads, installs packages, starts MCP, initializes a remote, runs CI or deploys. A generated project is classified separately as structurally generated, dependency-resolved, compiled, started or functionally exercised. No stronger label is claimed than the validation executed.

Only two owned templates currently generate project code: a Python local CLI and a React/Vite/TypeScript web scaffold. `external-starter-passthrough` can archive a pinned, already-present Next.js SaaS Starter source only when exact origin, revision, inventory and project-scoped license/import approvals validate. That archive is not an integrated or operational application. Catalog candidates outside these paths are descriptive and are not generation adapters. The import filter omits upstream instructions, workflows, scripts, caches and dependency directories; no lifecycle code or dependency installer runs.

Generated setup metadata records package manifests, declared dependencies and that installation was not performed. Generated React output was structurally validated only; no Node dependency install, bundling or browser startup is claimed. The Python local CLI fixture ran its generated unittest suite. Bootstrap output uses local Git, a project-local manifest/lock, selected skills and a new Context Engine checkpoint/handoff; it does not create a remote or carry the master's project identity, history, decisions or approvals.

The approved tasks, risks and criteria are in the [Sprint 007 plan](../planning/sprints/sprint-007.md). Commands, examples, import limits and packaging are in the [Bootstrap operator guide](../operations/bootstrap-guide.md), [generated-project guide](../operations/generated-project-guide.md) and [packaging guide](../operations/bootstrap-packaging.md). Candidate source observations are in [catalog research](../research/sprint-007-catalog-research.md). Global readiness remains blocked; Sprint 007 acceptance and the final architect review are pending.
