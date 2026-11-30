# Sprint 007 R5 — H007-09 Evidence

**State:** implementer remediation submitted for independent architectural review. Sprint 007 remains ACTIVE; PR #8 remains open and Draft.

**Authorized branch:** `feature/sprint-007-bootstrap-engine`  
**Starting remote HEAD:** `216c831039838129282797a8c559f3c0f7e8f16b`  
**Functional remediation commit:** `e65f74eb8829bb8044388461507a84304d21e254` (`fix: bind Bootstrap Git commits to approved content`)  
**Additional budget:** USD 0. No permanent dependency was added.

The Product Owner authorized H007-09, its focused regressions, affected functionality validation, and documentation/continuity updates under Feature Freeze. This report does not self-accept H007-09 or any conditional acceptance criteria. It preserves all R1–R4 reports and their results.

## H007-09 — approved materialization and Git baseline

**Root cause:** Bootstrap checked the materialized bundle before publication/additive writes, but subsequent path-based checks did not prove that the Git index and committed tree contained those exact approved bytes. A changed file or index entry could cross the Git staging boundary.

**Correction:** `apply_bootstrap_plan()` now rechecks the destination identity and exact project inventory at the Git boundary. Created files are opened relative to the verified root with no-follow behavior and their recorded device, inode, mode and SHA-256 are checked. Preserved files and the full expected path inventory are checked before staging. Staging writes explicit blobs with `git hash-object --no-filters` and inserts only planned path/mode/blob entries with `git update-index --cacheinfo`; Bootstrap no longer uses `git add`. It compares the complete index and resulting tree with the expected entries, verifies the parent and branch before commit, then verifies the actual commit tree, parent, ref and index. Content/index mismatches stop as partial initialization/recovery required; changed content and any already-created Git history are preserved, with no reset, amend or rewrite.

Journal transitions are generated from the supported state recipe and committed as journal-only changes. Context Engine files are constrained to the paths declared by the plan, checked against the generated checkpoint/pointer/handoff and committed as a separate exact tree. The final operation journal is also a journal-only commit. Lockfiles, journals, Git metadata and Context Engine artifacts retain their non-recursive derived-artifact treatment.

System/global Git config, inherited Git directory/index overrides and Git attributes from system configuration are excluded within the operation. Existing repositories with local includes, external filters or fsmonitor commands fail closed; hooks and signing are disabled for these local commits. The tested host was macOS. This narrows and detects the relevant races; it does not claim immunity to every same-user, kernel or hostile-filesystem race.

### Focused regressions

Seven new test methods (eight deterministic scenarios, counting the two index mutation subcases) passed:

| Regression | Observed behavior |
|---|---|
| File changed before Git staging | Stops with recovery required; does not commit the changed bytes. |
| File changed during staging | Detects the mutation; preserves it and does not create a baseline commit. |
| Unexpected index path / unexpected index blob | Rejects both; does not commit an unapproved index. |
| Existing preserved file changed concurrently | Keeps the user's change and original HEAD; no rollback over that file. |
| Git blob transformation | Rejects a transformed blob; generated file bytes remain intact. |
| Index changed after tree verification | Preserves the actual mismatching commit and reports recovery required; no history rewrite. |
| Unchanged baseline and journal sequence | Confirms the scaffold tree, journal-only transitions and declared Context Engine paths. |

The existing no-clobber, destination, additive-write, approval, rollback, plan-drift, and file-system safety assertions remain in the suite.

## Validation results

The full `unittest` suite ran after the final functional correction: **299 passed, 0 failed, 0 skipped**. The previous 292-test baseline remains present; R5 added seven methods. `compileall` passed. Draft 2020-12 meta-validation passed for 44 schemas. Installed catalog validation and skills validation both returned `VALID` with zero reported issues.

The wheel was rebuilt from the R5 functional source and installed offline into a fresh isolated Python 3.12.13 virtual environment using the previously hash-verified wheelhouse and a hash-required lock. The wheel SHA-256 is `e64bbb14868c4ca05d779c45b4b0973d00b9eae8bf8642024b12ea5d70264603`. Installed `specforge` imports from the venv's `site-packages`, reports version `0.0.1.dev0`, and uses `jsonschema==4.26.0`; the checkout and `PYTHONPATH` were not used for installed imports. All 121 packaged SpecForge payload files and the separately packaged Project Manifest schema matched their canonical source digests. No dependency was added to SpecForge.

Installed CLI version, Bootstrap plan and saved-plan validation commands worked. Plans validated as `VALID`; their `write_performed` values remained false. Apply then completed through the installed distribution and its resulting commits and Context Engine state were independently inspected. One pre-existing output defect surfaced: `specforge bootstrap apply --json` completed its React materialization but exited 1 while JSON-encoding the result because the report includes a `pathlib.Path` value (`git.handoff_path`). The same Path-valued field exists at the starting revision. This did not affect the completed journal, commits or postconditions. It is a separate CLI-reporting backlog item, outside the R5 authorization; it remains uncorrected and is not counted as a passing CLI apply response. The other three applies were invoked through the installed package API. The CLI was used for their plan, validation, restore, audit and handoff checks.

## Installed-distribution materialization revalidation

Four independent temporary projects were generated from the remediated installed distribution. For each, the initial commit's exact path inventory matched the plan's create operations. The commit also matched every explicit planned blob digest and expected `100644` mode (36 React files, 34 Python files, 250 SaaS Project Root files and 251 Archive files); its lockfile blob matched the persisted lock. Four-commit history has only the expected scaffold, journal-only, declared Context Engine and final journal-only path changes. The journal is `COMPLETE`; no generated project has a remote or inherited approval directory. Restore returned `READY`, context-audit returned `READY`, and handoff show returned `VALID`. Handoffs have `allowed_operations: []` and `permission_grant: false`. Every checkpoint pointer digest and all six linked reference hashes verified.

| Fixture | Project ID | Strategy | Initial Git tree | Context |
|---|---|---|---:|---|
| React/Vite/TypeScript | `react-r5-independent` | owned profile | 38 planned paths | `chk-df19906f2202`; `hof-d4215777321d` |
| Python automation | `python-r5-independent` | owned profile | 36 planned paths | `chk-d66f4b7b762a`; `hof-5217f5466ada` |
| Pinned SaaS starter | `saas-r5-project-root` | `PROJECT_ROOT` | 252 planned paths | `chk-369a33d437dc`; `hof-4ff61c808301` |
| Pinned SaaS starter | `saas-r5-archive` | `ARCHIVE` | 253 planned paths | `chk-16772ccc9406`; `hof-602c05800efe` |

The external source was the previously approved `mickasmt/next-saas-stripe-starter` commit `c6df229ae73c207e87356d5e592779c511a9b56d`; its inventory digest remains `f0c7cdfde2ea934ec0d7a8ee3f67b7151a81e3eb8a946aafa01ad41ae18a38d6`. The Project Root fixture places the application manifest and starter files at the project root and has no duplicate `.specforge/upstream` application. The Archive fixture retains the source under `.specforge/upstream`; it is not represented as root-integrated generation. Both use separate project IDs, Git identities, manifests, locks, ownership inventories, checkpoints and handoffs.

These R5 runs revalidated materialization, Git baseline integrity and Context Engine behavior. Application dependency installation, type checking, builds, startup and browser checks were **not rerun**. The prior R4 SaaS, React and Python application results remain historical evidence in [the R4 report](sprint-007-r4-remediation-evidence.md), not R5 execution results. R5 changed Bootstrap and its tests; the application templates, pinned SaaS source, native lockfile and app dependency configuration were unchanged. SaaS authentication, database, billing, payments and outbound-network isolation remain unverified as previously documented.

## Acceptance submission and remaining work

H007-09 is submitted for independent verification. Its Git tree and recovery evidence support reconsideration of the conditional CA-007-07 and CA-007-08 findings. No independent acceptance is claimed; the architect must verify them. The earlier 73% weighted baseline, conditional 95% expectation and final 5% closure condition remain the reported architectural position, not an implementer conclusion.

CA-007-10 has fresh isolated installation/resource/plan/validation/apply evidence for the remediated wheel, with the CLI JSON reporting defect above disclosed. CA-007-11's previous bounded application evidence is preserved; this R5 run only regenerates and verifies approved materialization and context. CA-007-12 remains pending independent review and separately authorized closure. Sprint 007 remains ACTIVE; PR #8 remains Draft; main was not modified.

Machine-readable details, per-fixture Git/context hashes, package versions and observed command dispositions are in [the R5 evidence JSON](sprint-007-r5-h007-09-evidence.json).
