# Sprint 007 R6 — H007-10 JSON Serialization Evidence

**State:** correction implemented and submitted for independent verification. Sprint 007 remains ACTIVE; PR #8 remains open and Draft. No acceptance is self-certified.

**Authorized branch:** `feature/sprint-007-bootstrap-engine`  
**Starting remote HEAD:** `ca516740c119b9914e2beddb563f4c767713f10b`  
**Functional correction commit:** `fa2d9662f37733d74e18cffac450d65c3f6dca2f`  
**Additional budget:** USD 0. No permanent SpecForge dependency was added.

The Product Owner authorized only H007-10, its focused regression, affected validation, and documentation/continuity updates under Feature Freeze. The Product Owner reports that the independent architect accepts H007-09 and CA-007-07/08, and H007-01..09 within reviewed scope. The reported weighted reference is 95%, conditioned on H007-10 and CA-007-12. The architect did not independently rerun the 299 R5 tests or recalculate the R5 continuity digests. This R6 record reports that review as PO-reported; it does not claim independent H007-10 acceptance or unconditional release acceptance.

## H007-10 — cause and correction

`_generated_context()` used a `pathlib.Path` internally for the generated handoff file and returned that object as `git.handoff_path`. The CLI's JSON emitter uses strict `json.dumps`; it does not convert unsupported objects. Thus the R5 CLI invocation could finish materialization, journal and Git/Context Engine postconditions, then raise a serialization `TypeError` and exit nonzero. This cause is confirmed by the returned value and the strict emitter; the prior successful materialization followed by CLI serialization failure was recorded in R5 evidence.

The correction changes only the structured result field: after using the filesystem path for local reads and verification, Bootstrap returns `git.handoff_path` as a POSIX path relative to the generated project root, for example `.specforge/context/handoffs/<handoff-id>.json`. This preserves the resource location, avoids exposing a redundant absolute path, and makes the supported result JSON-compatible. No generic `json.dumps(default=str)` fallback was added. Materialization, Git commit integrity, approval handling, filesystem operations and Context Engine behavior are unchanged.

## Focused CLI regression

One end-to-end regression method executes two cases through `python -m specforge bootstrap apply --json` in an isolated synthetic repository:

| Case | Exit | Structured result | Postconditions |
|---|---:|---|---|
| Missing scoped approval | 5 | `BLOCKED`, valid JSON | Destination remains absent; no apply occurs. |
| Valid synthetic scoped approval | 0 | `APPLIED_LOCAL`, valid JSON; `git.handoff_path` is a relative string with the expected handoff ID | Journal is `COMPLETE`; the scaffold commit contains exactly the 33 planned create paths; `HEAD^{tree}` equals the index tree; the working tree is clean; restore/audit are `READY`; handoff is `VALID` with no allowed operations. |

The success case captures stdout and stderr, parses stdout as JSON, and asserts stderr is empty. It also checks `apply_authorized` and `execution_authorized` remain false. The regression is in [test_sprint007_bootstrap.py](../../tests/test_sprint007_bootstrap.py).

## Full regression and packaging

The full suite ran once after the final functional correction: **300 passed, 0 failed, 0 skipped**. The previous 299-test baseline is preserved; R6 adds one method. Compileall passed. Draft 2020-12 meta-validation passed for 44 schemas; Bootstrap catalog and skills validation returned `VALID`; `git diff --check` passed.

A new wheel was built from the corrected source with the existing `setuptools==84.2.1` build backend. Its wheel SHA-256 is `2935622f46d3d721cfa0a5c82917f5cbdfeb49a6f58f7249cd99d5ba917c28aa`. The pinned setuptools wheel was available from the local package cache when queried through the official PyPI index; its SHA-256 is `ca140b45d5325a9478f880e351484f62fef15f336462e449ca0c03c873d589c2` and it was installed only in a temporary build environment.

The new wheel was installed in a separate fresh Python 3.12.13 virtual environment with `include-system-site-packages = false`, using the existing SHA-256-verified offline runtime wheelhouse and lock. Installed SpecForge reports version `0.0.1.dev0` from the environment's `site-packages`; no checkout import, `PYTHONPATH`, editable install or borrowed site-packages were used. Runtime versions were `jsonschema==4.26.0`, `attrs==26.1.0`, `jsonschema-specifications==2025.9.1`, `referencing==0.37.0`, `rpds-py==2026.9.1` and `typing-extensions==4.16.0`. All 122 packaged resource files, including the separately packaged Project Manifest schema, matched canonical source digests; installed meta-validation covered 44 schemas.

## Installed CLI fixture

The installed distribution created and validated a new synthetic Python local-automation plan in a separate fixture repository, then executed Apply from that repository. The profile is owned-profile generation; no starter was acquired or used.

| Check | Observed result |
|---|---|
| Plan / validate | `PLANNED` / `VALID` |
| Installed `bootstrap apply --json` | Exit 0; stdout parsed as JSON; `APPLIED_LOCAL`; stderr empty |
| `git.handoff_path` | JSON string `.specforge/context/handoffs/hof-a6c958c83afd.json`; target exists |
| Operation journal | `COMPLETE` |
| Approved scaffold inventory | 33 paths in the first commit exactly match planned create operations; Git tree equals index |
| Project | `r6-installed-cli-python`; local repository identity `git-local:c1d5599a984327f28ba93cc4dcc8a7dc3a3c6eeb20012a92ee6f39dbfdf66678`; four expected local commits; no remote or approval directory in generated project |
| Context | Restore `READY`; context-audit `READY`; handoff `VALID`; checkpoint `chk-6f6857626e09`; handoff `hof-a6c958c83afd` |
| Permissions | `allowed_operations: []`; `permission_grant: false`; apply/execution authorization flags are false |

Plan digest: `e96b91970de4a85f38319d73bf641e572e44bb297217dd1f538052028e0fb881`. Generation-bundle SHA-256: `31b6b3e3b47b9c13981b1e3a0f6eabaa09377f0c310a054f8a51adccbf04f14c`. The fixture's manifest SHA-256 is `5d39188d41a20d09eb0595c3bc9bd82c655c2ec0d8aa763184ea7bae8d602d4d`; lock SHA-256 is `9d436b7a7c792c3a4cccdf44705d665f85bc88fb12c2822082850dc5ea30464e`. Its context commit is an ancestor of final HEAD. Checkpoint, pointer and handoff hashes and the handoff's source-checkpoint relation were verified by the installed Context Engine.

The temporary virtual environments, wheelhouse, plan, CLI output and generated fixture are reproducible test artifacts intentionally omitted from Git. Their relevant versions, digests, commands and outcomes are recorded here and in the machine-readable record; they are not indispensable context for recovering or continuing the SpecForge project. Historical R4/R5 application build and browser results retain their original provenance and were not rerun in R6.

## Status and limits

H007-10 is submitted for independent architectural verification. The R5 report and historical artifacts remain unchanged. No acceptance criterion or weight changed. The only changed functional files are `src/specforge/bootstrap.py` and `tests/test_sprint007_bootstrap.py`; R6 documentation records the authorization and evidence. No starter research, application build, external service, infrastructure, MCP, permanent dependency, merge, closure or release occurred. CA-007-12 and separate authorized closure remain pending. Sprint 007 remains ACTIVE, global readiness remains blocked, and global progress remains UNKNOWN.

See [machine-readable R6 evidence](sprint-007-r6-h007-10-evidence.json), the [Bootstrap result contract](../architecture/bootstrap-engine.md), and the [CLI operator guide](bootstrap-guide.md).
