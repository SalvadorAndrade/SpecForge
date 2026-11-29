# Sprint 006 — Agent Adapters, Skills Registry & Empirical Compatibility

**State:** CLOSED administratively for the adjusted Core scope after authorized PR #7 squash merge; CA-006-10 continuity condition satisfied, final artifact review pending
**Branch:** `feature/sprint-006-agent-adapters-skills`
**Budget:** USD 0 additional
**Global implementation readiness:** remains `blocked`
**Independent acceptance:** CA-006-01..09 accepted at 95% pre-merge; CA-006-10 closure condition completed post-merge; 100% final for the adjusted sprint scope, pending independent review of final published artifacts

## Goal and approved scope

Build a thin, local interoperability layer for Codex, Claude Code, and ChatGPT that describes agent-surface capabilities, validates and selects reusable skills, evaluates optional MCP candidates, and produces reproducible inactive projection plans. Existing Core engines remain canonical. Agent discovery and capability declarations never grant permission. Work is bounded by the [Product Owner authorization](../../operations/authorizations/sprint-006-product-owner-approval.md) and the [manual Sprint 006 readiness record](../../operations/readiness-sprint-006.md).

Preserve all Sprint 005 outcomes and limitations: it closed administratively; real Sprint Engine state after squash is stale; real G3 final-close and real dogfooding remain blocked; AC-005 is partial and global progress is unknown. These facts are not repaired in this sprint and do not imply G3 READY. Cross-agent and cross-conversation empirical tests remain evidence requirements and are not simulated.

## Tasks, weights, and acceptance

| Task | Weight | Acceptance criterion | Scope summary |
|---|---:|---|---|
| S006-01 | 10% | CA-006-01 | Versioned provider-neutral contracts for capabilities, evidence, profiles, projections, skills, MCP and empirical tests. |
| S006-02 | 10% | CA-006-02 | Codex adapter for an identified surface/version; official sources, instruction/skill paths and conservative local diagnosis. |
| S006-03 | 10% | CA-006-03 | Claude Code adapter implemented and structurally validated; empirical host validation is `DEFERRED_UNAVAILABLE` without authorized access. |
| S006-04 | 10% | CA-006-04 | One canonical skills registry with conservative frontmatter, path, dependency, provenance and compatibility validation. |
| S006-05 | 20% | CA-006-05 | Fourteen concise `specforge-*` Agent Skills on Core workflows, with reproducible Codex/Claude project-scope projections. |
| S006-06 | 10% | CA-006-06 | Deterministic, need-based selection and documented assessment of Spec Kit, Impeccable, Claude Mem, GoalSpec and UI references; no install. |
| S006-07 | 10% | CA-006-07 | MCP candidate registry and inactive least-privilege evaluations; no server start, connection, OAuth or package installation. |
| S006-08 | 10% | CA-006-08 | Independent recovery from a new ChatGPT conversation and between independent Codex sessions, including receiver-side native skill discovery when observable; real Codex/Claude phases remain `DEFERRED_UNAVAILABLE`. |
| S006-09 | 5% | CA-006-09 | Functional local read-only CLI, diagnostics and regression tests; preserve the 214-test baseline. |
| S006-10 | 5% | CA-006-10 | Architecture, documented official sources, candidate analysis, empirical procedures, dogfooding and CACCP continuity. |
| **Total** | **100%** |  |  |

### Approved empirical criteria adjustment — 2026-11-28

The Product Owner approved DC-036 and amended only CA-006-03 and CA-006-08. Their original 10% weights remain unchanged. CA-006-03 requires structural validation of the Claude Code adapter; host-specific empirical validation is deferred because no authorized Claude session is available within the approved budget. CA-006-08 covers Test C's independent ChatGPT recovery and Test D's independent Codex-session continuity. Test A's Claude receiver and Test B remain `DEFERRED_UNAVAILABLE`. This does not establish Claude compatibility or complete AC-003. See the [decision and approval record](../../architecture/proposals/dc-036-empirical-validation-availability.md).

### Authorized targeted architecture remediation H006 — 2026-11-28

The Product Owner authorized H006-01..H006-04 for the existing PR #7 branch at audited HEAD `015e1bf35d375fae75b57daf122c6803cc617bf1`. The four findings address: (1) `agent doctor` reporting global readiness without executable/adapter checks; (2) skill selection omitting transitive dependencies; (3) MCP plans listing candidates whose required effects are undocumented; and (4) empty ChatGPT projections incorrectly auditing as `MATCH`. The authorized corrections and evidence are tracked in the [H006 remediation record](../../operations/sprint-006-remediation-evidence.md).

This remediation does not change the sprint's ten tasks, weights, or acceptance criteria and does not revisit Test C/Test D or any Claude Code phase. The original weights remain intact; at this stage acceptance remained pending. The later architect dictamen is recorded in the closure section below.

## Pre-merge closure candidate — historical snapshot, 2026-11-28

The architect independently accepted H006-01..H006-04 and CA-006-01..CA-006-09 on audited HEAD `fa7f7959c121ef33de29a8047e9a51470481d012`; weighted pre-merge acceptance is 95%. The review verified GitHub metadata and exact checkpoint/reference/handoff digests but was static: the architect did not execute the 249 tests or inspect the local working tree. CA-006-10 (5%) remains conditional on the pre-merge synthetic squash scenario and post-merge continuity evidence.

At the time of this pre-merge snapshot, the Product Owner had authorized the gated procedure but the merge and post-merge validation had not yet occurred. The final outcome is recorded in [Final closure](#final-closure--2026-11-29) and [closure evidence](../../operations/sprint-006-closure-evidence.md). Sprint 007 remains `NOT_STARTED`, `next_planned: false`, and `next_authorized: false`.

## Dependencies and contracts

Depends on accepted Core-scope contracts through Sprint 005, packaged JSON Schema Draft 2020-12, `GitInspector`, `validate_references()`, `validate_approval()`, Context Engine and AI/CI governance. It must not rebuild those engines. `skills/registry.yaml` and `mcp/registry.yaml` are legacy pointers to their respective canonical JSON registries; no YAML parser dependency is added. YAML frontmatter support is limited to the documented subset used by these repository-owned skills.

## Risks and controls

| Risk | Control / recovery |
|---|---|
| Surface support differs across CLI, IDE, desktop and cloud | Record capability per surface; unknown unless direct docs or local/empirical evidence supports it. |
| Old Sprint 005 records derive stale after squash | Preserve and disclose the limitation; do not treat administrative closure as G3. |
| Generated skill copies conflict with custom files | Plan/audit are read-only; generate only missing repository projections, compare exact digests and preserve conflicts. |
| External skills or MCP content is untrusted | Metadata validation is not security review; no install, execution, connection or activation. |
| Claude or new ChatGPT session unavailable | Prepare reproducible handoff procedures; mark empirical acceptance pending, without blocking other technical delivery. |
| YAML parser or dependency scope expands | Parse only two required scalar frontmatter keys; reject unsupported structures and keep existing dependencies. |

## Validation strategy

Preserve and run the full existing `unittest` suite; `compileall`; Draft 2020-12 schema meta-validation; all skill/frontmatter and catalog checks; CLI behavior tests; projection safety; selection and MCP policy tests; Fixtures A–E; G0–G3 compatibility and G4/G5 blocked behavior; links; `git diff --check`; and secret/personal-path scans. Automated tests must remain local and avoid network, agent inference, installs, MCP or external APIs. Tests cannot satisfy empirical CA-006-08.

## Required evidence and exclusions

Persist per-task and CA-006-01..10 evidence, DC-029..036, official documentation snapshot dates and URLs, agent versions actually observed, fixture outputs, remaining UNKNOWN values, and an implementer/architect acceptance distinction. No agent installation, login, global config edits, MCP activation, service, paid usage, dependency, workflow, bootstrap, or Sprint 007 work. A closure/squash merge is permitted only under the separate explicit PO authorization and only after all stated preconditions pass.

## Decision record

DC-029..DC-035 and their explicit scope are recorded in the [approved baseline ADR](../../architecture/adr/0001-approved-baseline.md). The global readiness field in `framework.yaml` remains blocked.

## Final closure — 2026-11-29

PR #7 was squash-merged with merge commit `4851cc50d8a28075fe9e24aa1de5ad6ef629ece8`; feature HEAD at merge was `7de7252828d187bb443b261d3609ad31b8f153ec`. Local `main` was advanced by fast-forward and matched `origin/main`. The architect's 95% pre-merge acceptance of CA-006-01..09 was preserved as a historical stage; the authorized post-squash continuity checks satisfied CA-006-10, so final acceptance is 100% for this sprint's adjusted Core scope, pending independent review of final published artifacts.

Closure is administrative because the real Sprint Engine/G3 path cannot represent a valid post-squash final-close from the preserved historical context. No G3 `READY` result or fabricated transition/review was created. The previous branch checkpoint `chk-86207606fdc3` remains immutable and becomes `STALE` on main with `COMMIT_NOT_ANCESTOR`; its handoff is retained historically and does not grant permissions. A fresh main-bound checkpoint/handoff is maintained by Context Engine; consult `.specforge/context/current.json` and [generated checkpoint report](../../operations/checkpoint.md) for the current identity and integrity.

Preserved status: DC-001..DC-036, CF-001..CF-019 and CACCP-001..CACCP-012 remain intact; global readiness is `BLOCKED`; global progress is `UNKNOWN`; AC-002 remains accepted functionally with limitations; AC-003 remains partial; Claude-dependent Test A receiver and Test B remain `DEFERRED_UNAVAILABLE`. Sprint 007 is `NOT_STARTED`, `next_planned: false`, `next_authorized: false`. Roadmap progress is 7/8 sprints (87.5% by sprint count only), not weighted effort. Additional budget: USD 0.
