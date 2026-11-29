# Sprint 007 R4 Remediation and Empirical Evidence

**State:** R4 implementation and bounded empirical execution completed by the implementer; independent architectural review pending. Sprint 007 remains ACTIVE. PR #8 remains open and Draft.  
**Authorized branch:** `feature/sprint-007-bootstrap-engine`.  
**Initial HEAD:** `98dc8ddaea74a7483818406dd486c3d30f2feb0d`.  
**R4 functional commit:** `65a24227dd522ded264e11e8dedf64d4ed9c8cd5`.  
**Budget:** USD 0. No permanent dependency was added.  
**Scope:** H007-06..H007-08 and the two authorized integration strategies. This record preserves R1..R3 results and does not certify architecture, security, or production readiness.

Machine-readable command, package, fixture and continuity results are in [the R4 empirical evidence record](sprint-007-r4-empirical-evidence.json). The R4 authorization is recorded in [the Product Owner authorization ledger](authorizations/sprint-007-product-owner-approval.md).

## H007-06 — approved plan equals materialized bundle

**Cause:** Apply revalidated the plan but did not bind every byte and operation in its final generated bundle to the exact plan that had been approved.

**Correction:** Bootstrap Plan/Apply now use one deterministic composition representation. Plan 1.1 binds canonical project/profile and Discovery/Manifest inputs, selected catalog and policy/engine digests, destination identity/state, strategy, source revision/inventory, operation type, ownership, path and content digest, plus explicit derived-artifact recipes. Apply rechecks plan digest, scoped approval and its validity, canonical input/profile/catalog/template/source data, destination, operations, ownership, exact file inventory and file digests before materialization. Only the verified bundle is staged. Inputs and bundle are rechecked before publication or the first additive write; apply does not perform a later unbound source read.

**Regressions:** `test_approval_stage_input_mutation_returns_stale_without_materializing`, `test_discovery_and_manifest_mutations_during_staging_are_stale`, `test_catalog_digest_change_during_staging_is_stale`, `test_approval_revocation_during_staging_blocks_publication`, `test_staging_mutation_before_publication_is_rejected_and_preserved`, `test_template_mutation_after_plan_makes_materialization_stale`, `test_revoked_apply_approval_after_first_check_blocks_without_writes`, and `test_tampered_planned_file_digest_is_invalid_even_with_recomputed_plan_digest` passed. Mutations are deterministic injection points, not timing-only races.

**Limit:** These checks bind the approved bytes and narrow the race window. They do not claim elimination of every same-user, kernel, or hostile-filesystem race.

## H007-07 — destination concurrency, ownership and recovery

**Cause:** A destination could change after an absence check, and cleanup/publication did not consistently prove ownership of each effect.

**Correction:** New-project plans state an explicit absent-destination policy. A newly appearing directory, symlink, file or other entry conflicts instead of being adopted. The complete project is prepared and verified in same-filesystem staging; macOS/Linux use the supported atomic no-replace publication primitive, and unsupported primitives fail closed. No replacing rename is used as a substitute. Existing-project mode remains additive, requires a clean independently identified Git state, uses exclusive directory-relative/no-follow file creation where supported, and preserves existing user files and Git metadata. A bounded operation journal records owned paths, identity/digest evidence, completed/pending stages and recovery instructions. Rollback removes only artifacts whose current identity and digest still match the operation; it does not recursively remove a user-owned directory or existing `.git`. Ambiguous partial effects are retained and reported for recovery.

**Regressions:** `test_destination_created_before_atomic_publication_is_never_adopted`, `test_publication_parent_replaced_with_symlink_fails_closed`, `test_concurrent_identical_file_is_not_adopted_or_overwritten`, `test_rollback_preserves_concurrently_modified_created_file`, `test_rollback_preserves_concurrent_symlink_replacement`, `test_unsupported_no_replace_primitive_fails_before_publication`, and `test_failure_after_publication_preserves_recovery_journal_and_partial_project` passed, alongside existing destination, symlink, additive-write and rollback tests.

**Observed correction during empirical apply:** The first fresh Project Root apply preserved a partial recovery state after the upstream `.gitignore` excluded `.env.example`; the partial operation and journal were not deleted or rewritten. The exact planned source paths are now force-added to the operation's local Git baseline after verified materialization. A new independent Project Root fixture passed and asserts that `.env.example` is tracked. This correction does not relax screening or alter the file bytes.

**Limits:** No universal multi-file transaction is claimed. Parent replacement and unsupported no-replace cases fail closed on the tested host; platform/filesystem behavior outside the tested primitives remains a limitation. Partial initialization may require explicit recovery.

## H007-08 — lockfile and dependency provenance

**Correction:** Lock schema 1.1 records selected components and states, generation profile/stack/starter/UI/features/skills and providers, agent projections when present, catalog/source identity and exact source revision when known, license reference, ownership and provenance. It binds each planned/generated file path, digest, source and transformation. Bounded dependency discovery operates on manifests in the approved inventory, records manifest path and digest, native lockfile path/digest, declared range and dependency group, and keeps duplicate names in separate workspaces distinct. Resolved/installed versions remain UNKNOWN until actually observed. Caches, `node_modules`, virtual environments, build output, secrets and recursive lock hashes are excluded. Earlier schema 1.0 remains explicitly handled; old plans are not silently reinterpreted as Project Root.

**Regressions:** `test_project_root_strategy_preserves_upstream_files_and_records_nested_dependencies` and `test_dependency_inventory_is_bounded_and_disambiguates_workspaces` passed, covering a root manifest/lock, nested and workspace manifests, duplicate package names scoped by manifest, selected-but-not-installed components, source and overlay ownership, and unknown versions. Historical generated locks were not rewritten.

## Integration strategies

`ARCHIVE` retains `.specforge/upstream/<starter-id>/` and identifies that archive as the retained source/application root; it is not described as a root-integrated application. Existing Archive compatibility tests passed. R3's empirical Archive result remains historical and was not converted into R4 Project Root evidence.

`PROJECT_ROOT` imports the exact pinned and inventoried external source as the application root of a new independent project. It does not duplicate the source under `.specforge/upstream`. Upstream README, package manifest, native lockfile, and license are preserved; `.gitignore` is an explicit additive merge. SpecForge governance overlays are planned by path and digest. User-owned files take precedence; unsupported collisions block. Upstream history, active workflows and unreviewed agent instructions are excluded. There is no arbitrary merge into an existing non-empty app and no automatic strategy migration.

The selected mickasmt starter has no canonical Starter Advisor candidate reference. The fixture was selected for the already authorized bounded empirical validation and compatibility was evaluated by the existing Bootstrap rules; this is not a Starter Advisor recommendation. Its catalog status and that limitation remain visible.

## Real SaaS Project Root fixture

**Source:** `mickasmt/next-saas-stripe-starter`, immutable revision `c6df229ae73c207e87356d5e592779c511a9b56d`; MIT `LICENSE.md` preserved. The 221-file source inventory digest is `f0c7cdfde2ea934ec0d7a8ee3f67b7151a81e3eb8a946aafa01ad41ae18a38d6`. Native `pnpm-lock.yaml` digest is `617c5f80051dd4712cdf2b0e073ad6b4f3b79d84bbf7f57f3297235b3bc97392`.

The installed remediated SpecForge CLI generated and applied a new `PROJECT_ROOT` plan: 252 operations, 249 application files, plan digest `114c0c9920c28d9d596b37cb9f07b62c2a3e1149fa2091cd2ec26e9bbebfb705`, materialization bundle digest `15afc6e8c52ae534dcbe8cb442fdd46ef0de212820eb93752b95c5544815bc82`. Source is at the project root, with no duplicate archive tree. Screening produced 30 bounded findings, all `SAFE_REVIEWED` and zero blocking/unresolved items; the scanner is not comprehensive and does not certify the source as secure. No credentials were supplied.

Node `v25.7.0`, pnpm `12.15.0`. `pnpm install --offline --frozen-lockfile --ignore-scripts` passed: 913 packages added/reused from local cache, 0 downloaded, lifecycle scripts disabled. Typecheck and production build passed. Production start bound to `127.0.0.1`; `/`, `/docs` and `/blog` returned 200; browser navigation verified home, docs and blog content. The process was stopped with SIGINT and absence was checked. Browser observation recorded five requests to `api.fontshare.com` and `cdn.fontshare.com`; therefore zero outbound traffic is not claimed. A separate macOS network-deny build attempt made no progress and was interrupted (exit 130); that result does not replace the successful normal build and its cause is unknown.

Authentication, database, billing and payment behavior, external tenants/accounts, and production behavior were not tested. This is bounded local execution evidence, not general SaaS readiness.

## Owned React and Python fixtures

**React/Vite/TypeScript:** generated afresh from the canonical profile by the installed distribution. Node `v25.7.0`, npm `11.10.1`. An empirical `package-lock.json` was resolved offline and frozen-install hash recorded as `c642f4cb2f3fabba76903ac16ebf1560086dd92f7db2ed8cb5b6017cd776d54b`. `npm ci --ignore-scripts --offline` installed 69 packages; explicit typecheck and production build passed. Loopback production preview returned 200; Playwright verified document readiness, title and fixture heading, with requests only to loopback. Controlled SIGINT stopped the preview. A favicon request returned 404; the scaffold's post-install descriptive text remains stale and was not manually patched.

**Python local automation:** independently generated module `sprint007_r4_python_local_independent`; the README command executed and normalized one synthetic row, and its unittest passed (1 test). Output SHA-256: `98bb05d018abecae5ee60010c590f8f3a590893162c46621f8ea49b4db959ed5`. No runtime dependency, server, database or external service was needed.

The three projects have distinct project IDs, repositories, manifest and lock identities, ownership inventories, checkpoints and handoffs; none has a remote. Their exact hashes and Git identities are in the machine record. No master-project authorization or historical sprint record was copied into them.

## Packaging and regression results

The wheel was built from the R4 functional source using the existing `uv 0.11.2` / setuptools packaging baseline, without changing permanent dependencies. Wheel SHA-256: `a21e7593b27190b874e1b7bbdc05f4aac89c35a37baab2c146ec748a4b077b82`. It was installed offline into a fresh Python 3.12.13 virtual environment outside the checkout; no editable install, checkout import, `PYTHONPATH` dependency, user-site or global packages were used. Installed module origins were in that isolated environment. Six pinned runtime wheels were hash-verified. All 122 packaged resource members matched canonical source bytes; the 43 packaged JSON schemas and the Project Manifest schema validated. Catalog validation returned `VALID`, with network access false. The installed CLI was used for all three Bootstrap/context fixture workflows.

The complete suite ran after the final functional change: **292 passed, 0 failed, 0 skipped**. This includes the previous 275 tests and 17 new R4 test methods. The new methods exercise plan/input/approval mutation, source/template/catalog digest drift, atomic no-replace publication, concurrency, rollback ownership, unsupported primitives, Project Root and bounded dependency inventory. Compileall passed; Draft 2020-12 meta-validation passed for 43 schemas; Bootstrap catalog validation returned `VALID`; `git diff --check` passed. No external service calls were part of the unit suite.

## Continuity for independent fixtures

Each fixture has a current committed R4 evidence record and a new Context Engine checkpoint/handoff. All three returned restore `READY`, context-audit `READY`, handoff `VALID`; each handoff has `allowed_operations: []` and `permission_grant: false`. Reference counts were 10 (SaaS), 10 (React), and 9 (Python). Their checkpoint, pointer, handoff-file and canonical handoff digests are recorded in the JSON evidence file. The SaaS limitations remain in its evidence and pending review; READY describes recoverable context and integrity, not SaaS acceptance.

## Acceptance submission

| Criterion | Implementer evidence | State for independent review |
|---|---|---|
| CA-007-01 | Versioned Archive/Project Root strategy and Plan/Lock schemas | Submitted; acceptance pending |
| CA-007-02 | Pinned source identity, license, inventory and hashes | Submitted; no general recommendation claimed |
| CA-007-05 | Explicit collision/overlay policy and regressions | Submitted; acceptance pending |
| CA-007-07 | Exact plan/bundle validation and deterministic stale-input tests | Submitted; residual OS race limits documented |
| CA-007-08 | No-replace destination, additive mode, ownership rollback and journal tests | Submitted; supported platform guarantees are bounded |
| CA-007-09 | Component, file, lockfile, dependency-group and context provenance | Submitted; declared ranges are not presented as resolved versions |
| CA-007-10 | Fresh isolated remediated wheel install and runtime/CLI/resource checks | Empirically submitted satisfied; independent acceptance pending |
| CA-007-11 | Three distinct projects; real SaaS operates from Project Root with build/start/HTTP/browser evidence | Empirically submitted for the approved bounded scope; auth/database/billing/payments and full outbound isolation remain unverified; independent acceptance pending |
| CA-007-12 | Independent review and separately authorized closure | Pending; not performed or self-certified |

CA-007-11 is not represented as production readiness, security certification, or full validation of every SaaS feature. Earlier Next.js SaaS Starter and Saasy failures remain unchanged. Sprint 007 remains ACTIVE; no merge, close, release, Numera MX initialization, Advanced work or Sprint 008 work occurred.
