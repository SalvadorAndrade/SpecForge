# Sprint 006 — Delivery Evidence

**State:** `ACTIVE`, implementation submitted for independent architectural review. Sprint closure and merge are not authorized.
**Branch:** `feature/sprint-006-agent-adapters-skills`
**Initial synchronized `main` HEAD:** `1c54ffb91b535fdc20585d9f4877242aba0d4b6e`
**Final branch HEAD:** recorded in the Draft PR summary after the final continuity commit.
**Draft PR:** [#7 — Sprint 006 adapters and skills](https://github.com/SalvadorAndrade/SpecForge/pull/7).
**Global implementation readiness:** `blocked`.
**Additional budget:** USD 0.

This is implementer evidence. It is not independent acceptance. The reported task weights describe scope; they are not an acceptance percentage.

## Recovery and authorization

The verified `origin` is `https://github.com/SalvadorAndrade/SpecForge.git`; the connected GitHub login is `SalvadorAndrade`, and repository permissions include push. The authorized feature branch was created from synchronized `main` with a clean initial worktree. No remote branch or PR for this feature existed at preflight. Sprint 005 PR #6 is merged, but its preserved limitations remain: administrative closure only, real Sprint Engine state stale after squash, real G3 and dogfooding blocked, AC-005 partial, and real global progress `UNKNOWN`.

At preflight, checkpoint `chk-24bcd8e5e94b` had SHA-256 `43a095a46c2e35a26387b92526b126e3d4e35c10e53be2804f8ee6561b6af4b2`; its twelve linked references verified, and restore/context-audit were `READY`. Handoff `hof-c6be5e032391` had file SHA-256 `13a15e5af6ca89b4e1687b4757da9904cb98238e180adc066498f9839bd55767` and canonical digest `c44133bbdb7b9a1eede3160a838250dd792837c6bb442589cdd79614343dda8e`; it was `VALID`, with no allowed operations or permission grant. Final Sprint 006 checkpoint and handoff identifiers and digests are recorded below after they are generated and verified.

The PO's approval of DC-029..DC-035 and this exact scope is recorded in [Sprint 006 authorization](authorizations/sprint-006-product-owner-approval.md). The scoped readiness assessment is manual; it does not change global readiness or imply G3.

## Decisions and architecture

DC-029..DC-035 are recorded in the canonical baseline ADR and retain their approved scope. The new `interop` layer reuses the existing JSON Schema, repository path, Git, context, approval and CLI infrastructure. It does not replace or rebuild Discovery, Readiness, Advisors, Sprint Engine, Progress Tracker, Context Engine, or AI/CI Governance.

Canonical data is packaged as JSON:

* `src/specforge/catalogs/agent-capabilities.v1.json`
* `src/specforge/catalogs/skills-registry.v1.json`
* `src/specforge/catalogs/mcp-registry.v1.json`

The root YAML registry files are pointers to those canonical catalogs. The fourteen Core skills have one canonical copy under `skills/core/`; verified project-scope projections are materialized under `.agents/skills/` and `.claude/skills/`. Projection audit is read-only and compares the exact SHA-256. Existing custom files and unsafe symlinks are reported as conflicts. The frontmatter reader supports only the declared subset used here; it is not a general YAML parser.

Agent Skills and MCP are optional. Skill recommendations do not install or activate candidates. MCP remains inactive by default; evaluation and plans do not connect, start a server, perform OAuth, read credentials, write configuration, or grant permissions. Unknown costs, entitlements, transports and versions remain `UNKNOWN`.

### Approved decisions

| Decision | Recorded direction |
|---|---|
| DC-029 | Thin agent adapters; Core stays provider-independent. |
| DC-030 | Versioned per-surface capabilities distinguish documentation from empirical verification. |
| DC-031 | Agent Skills is the common format; load skill detail progressively. |
| DC-032 | Select skills by need, provenance, compatibility, license and risk. |
| DC-033 | MCP is optional and inactive by default, with least privilege. |
| DC-034 | Empirical continuity uses real sessions and provider-neutral CACCP artifacts. |
| DC-035 | Configuration projections are reproducible, preserve customizations and do not apply globally. |

### Capability matrix

| Agent and surface | Documented support | Local/empirical observation | Limits |
|---|---|---|---|
| Codex CLI 0.159.3 | `AGENTS.md`, project-scoped `.agents/skills/`, explicit/host discovery and MCP configuration are documented. | Executable/version and current repository instructions observed; adapter audit returned 14/14 `MATCH`. | New-skill discovery by a fresh Codex session and cross-agent handoff are not empirically demonstrated. CLI observations do not establish IDE/desktop/cloud support. |
| Claude Code CLI 2.1.312 | `CLAUDE.md`, `.claude/skills/`, project configuration, permissions and MCP are documented. | Executable/version observed; adapter audit returned 14/14 `MATCH`. | No login, inference, skill discovery or real session; account/entitlement and runtime permissions remain `UNKNOWN`. |
| ChatGPT conversation | CACCP recovery from an authorized private GitHub repository is documented as a procedure. | No local executable or filesystem access is claimed. | New-conversation recovery is pending; availability of connected repository access must be verified in that session. |

Documented support references exact surfaces in the canonical agent catalog. A projection `MATCH` proves byte correspondence between repository-owned source and destination files; it does not prove the host discovered, loaded or executed them.

### Core skill inventory

The registry validates these fourteen canonical skills:

1. `specforge-project-init`
2. `specforge-discovery`
3. `specforge-readiness`
4. `specforge-stack-advisor`
5. `specforge-deployment-advisor`
6. `specforge-starter-advisor`
7. `specforge-cicd-manager`
8. `specforge-spec-manager`
9. `specforge-sprint-manager`
10. `specforge-checkpoint`
11. `specforge-restore`
12. `specforge-progress-tracker`
13. `specforge-agent-handoff`
14. `specforge-drift-auditor`

### MCP catalog inventory

| Catalog ID | Purpose class | Effective status |
|---|---|---|
| `github` | Repository and pull request operations | Candidate; permission scope and active toolset need review |
| `cloudflare` | Hosting / remote integration | Needs review; exact account MCP identity unknown |
| `supabase` | Database/platform operations | Needs review; account/project scope and costs unknown |
| `render` | Hosting/service operations | Needs review; identity, account permissions and costs unknown |
| `vercel` | Project/deployment operations | Needs review; exact permissions and account costs unknown |
| `context7` | Documentation retrieval | Candidate; service entitlement and cost unknown |
| `playwright` | Browser automation/testing | Needs review; package/runtime not installed or authorized |

All entries are declarative catalog candidates only. The registry reports `default_active: false`; no credentials or provider connections were read.

## Sprint task and acceptance matrix

| Task | Weight | Evidence/result | Acceptance state |
|---|---:|---|---|
| S006-01 Contracts and catalogs | 10% | Versioned Draft 2020-12 schemas and canonical JSON catalogs; catalog validation passed. | Implemented; independent review pending |
| S006-02 Codex adapter | 10% | Codex CLI version observed as 0.159.3; AGENTS.md used; 14 project-scope projections audit as `MATCH`. Automatic discovery of the new skills by a fresh host session was not independently observed. | Partial host evidence; review pending |
| S006-03 Claude Code adapter | 10% | Claude Code CLI version probe reported 2.1.312; 14 `.claude/skills` projections audit as `MATCH`. The PO reports no authorized account/session is available and will not purchase a subscription. No login, inference, native discovery or real Claude session was executed. | Revised CA-006-03: adapter implemented and structurally validated; host validation `DEFERRED_UNAVAILABLE`. Independent review pending |
| S006-04 Skills registry | 10% | One canonical JSON catalog; all 14 skills validate with unique IDs, supported frontmatter, hashes, paths and acyclic dependencies. | Implemented; independent review pending |
| S006-05 Fourteen Core skills | 20% | Fourteen concise canonical `specforge-*` skills and 28 hash-checked project-scope projections. | Implemented; independent review pending |
| S006-06 External skill selection | 10% | Need-based local selection; Spec Kit, Impeccable, Claude Mem and GoalSpec assessed conservatively; UI references are not classified as Agent Skills. No install or third-party code use. | Implemented with candidate limitations; review pending |
| S006-07 MCP governance | 10% | Seven provider/server candidates represented separately; least-privilege evaluations and inactive plans; no connection or activation. | Implemented; independent review pending |
| S006-08 Empirical continuity | 10% | Test A producer executed; Claude receiver and Test B `DEFERRED_UNAVAILABLE`. Test C was reported favorable with stated verification limits; architect accepted AC-002's functional scope. Test D receiver `PASS` is reported; fixture and result bytes are directly verified by this implementer. Native skill catalog exposure remains receiver-reported. | Architect accepted CA-006-08 for the PO-amended scope per PO report; no Claude parity or activation claim |
| S006-09 CLI, diagnostics and regressions | 5% | Functional commands, safe version probes, fixture operations and full regression suite. | Implemented and locally verified; review pending |
| S006-10 Documentation and continuity | 5% | Architecture, source references, procedures, portable evidence, and current Context Engine artifacts. | Documentation and continuity evidence prepared; final independent acceptance pending |

No other criterion is self-accepted as architect. CA-006-08 acceptance is recorded only for the PO-amended scope and architect decision reported by the PO; Test D is synthetic same-agent continuity evidence and does not establish Claude compatibility.

## Candidate and MCP results

* **Spec Kit:** GitHub repository and MIT metadata documented, but release/source revision metadata differs (`v1.4.5` release vs `1.1.2.dev0` source metadata); version pin and methodological overlap remain for review. Not installed or adopted.
* **Impeccable:** UI-focused candidate; repository reports Apache-2.0 and release 4.11.1 observed 2026-11-26. Its installer may add hooks/commands, so it remains `NEEDS_REVIEW`. Not installed.
* **Claude Mem:** third-party candidate; possible Context Engine duplication and dependencies, persistence, privacy and cost remain `UNKNOWN`. Not installed or activated.
* **GoalSpec:** identity, source and license not resolved; `NEEDS_REVIEW`.
* UI resources (`amicro.dev`, React Bits, Aceternity UI, shadcn/ui) are component/documentation resources, not Agent Skills. Component-level licenses and fit require project-specific review.
* MCP catalog includes GitHub, Cloudflare, Supabase, Render, Vercel, Context7 and Playwright. Provider identity is distinct from MCP server identity. Exact revisions, account entitlements, costs and permission effects remain unknown where not verified. No MCP is active.

Official documentation references reviewed on 2026-11-28 are listed in [adapter architecture](../architecture/agent-adapters-and-skills.md), including [Codex](https://developers.openai.com/codex/), [Codex agent configuration](https://learn.chatgpt.com/docs/agent-configuration/agents-md), [Claude Code](https://code.claude.com/docs/en/overview), [Agent Skills specification](https://agentskills.io/specification), and the [MCP specification](https://modelcontextprotocol.io/specification/2025-11-25). Provider and candidate sources are recorded in the canonical catalogs and architecture note; they are reference evidence, not permission to use services.

## Fixture results

All fixtures are synthetic and are not project acceptance evidence.

| Fixture | Observed result |
|---|---|
| A — SaaS with visual UI | Five relevant Core skills were recommended by need; Impeccable remained `NEEDS_REVIEW`; no install or MCP was forced. |
| B — Offline automation | Skill selection returned `NOT_NEEDED` with no UI/UX or external candidate; MCP evaluation returned `NOT_NEEDED` with no candidates. |
| C — API/backend external documentation | Context7 was identified as a candidate, but result was `NEEDS_REVIEW`; cost/entitlement stayed unknown, plan inactive and execution unauthorized. |
| D — Adapters and conflicts | Codex/Claude projections matched by digest. Automated tests confirmed custom-file preservation and symlink-escape rejection. |
| E — Local continuity | Synthetic provider-neutral handoff only. It does not prove Codex/Claude or cross-conversation ChatGPT compatibility. |

## Validation executed

| Validation | Result |
|---|---|
| Full `unittest` suite | **235 passed, 0 failed, 0 skipped** (214 pre-existing plus 21 Sprint 006 tests), after the final fixture-contract regression was added. |
| `compileall` | Passed for `src/specforge` and `tools`. |
| JSON Schema meta-validation | All 33 schemas passed Draft 2020-12 meta-schema validation. |
| Skills CLI/catalog | `VALID`; 14 Core skills and 9 external/UI resource candidates. |
| MCP CLI/catalog | `VALID`; 7 candidates, all inactive by default. |
| Projection audits | Codex and Claude Code each returned `MATCH` for all 14 projected skills, no conflict and no write during audit. |
| Fixtures A–C | A returned `RECOMMENDED`; B returned `NOT_NEEDED`; C returned `NEEDS_REVIEW` as expected. |
| G4/G5 compatibility | Existing engine reports `BLOCKED` / `NOT_IMPLEMENTED`; Sprint 006 did not change readiness engines. |
| Wheel build | Existing setuptools backend built a wheel without installing anything. It contained package code, entry point, all 33 schemas and 5 catalogs, including the canonical Project Manifest schema. 38 schema/catalog resources matched their sources byte-for-byte. No clean environment install was performed; that remains assigned to Sprint 007. |
| Relative Markdown links | Before Context Engine artifacts: all 62 implementation/evidence Markdown files checked, 0 broken relative links. The complete branch diff was rechecked after context persistence; final counts are in the Draft PR summary. |
| `git diff --check` | Passed for the staged implementation and evidence; rechecked after Context Engine artifacts before publication. |
| Secret and personal-path scan | Before Context Engine artifacts: 92 implementation/evidence text files scanned, 0 secret-pattern or personal-path matches. The complete branch diff was rechecked after context persistence; final counts are in the Draft PR summary. |

No dependencies were added or installed. The existing environment used Python 3.12.13 and `jsonschema 4.26.0`. No services, APIs, MCP, agent inference, workflow, OAuth, infrastructure or additional spending were used.

### Consolidation verification — 2026-11-28

The 235-test suite result above is from the previously executed full run. It was not rerun for this documentation/evidence-only consolidation. Git comparison confirms that functional code, schemas, skills, adapters and tests remain unchanged from the previously validated HEAD. The new Test D evidence record validates against `empirical-compatibility.schema.json` Draft 2020-12. The eleven updated Markdown documents have zero broken relative links; `git diff --check` passes, and the scoped secret/personal-path scan returned no matches. The local fixture's producer and receiver files, Git ancestry, no-remote state, checkpoint/handoff integrity and exact post-receiver working-tree changes were inspected directly; native discovery and receiver-session identity remain reported, not independently observed. Current post-action restore/audit are `STALE` and handoff is `BLOCKED` because the historical producer result reference changed and the receiver edits are uncommitted; this is expected and recorded without rewriting historical artifacts.

## Empirical continuity

| Direction | Evidence state | Required independent action |
|---|---|---|
| A: Codex → Claude Code | Producer executed; Claude receiver `DEFERRED_UNAVAILABLE` | Original producer artifacts remain in `/tmp/specforge-ac003-test-a` and were not modified. No Claude session or native Claude skill discovery was executed. |
| B: Claude Code → Codex | `DEFERRED_UNAVAILABLE` | The PO reports no authorized Claude Code session and no new subscription will be purchased. No part of B is recorded as PASS. |
| C: new ChatGPT conversation | `REPORTED_FAVORABLE`; AC-002 accepted for functional scope | The PO reports execution on 2026-11-28; the architect accepts AC-002 for its functional scope. Independent cryptographic verification had limitations. This implementer did not repeat or independently verify the conversation report. |
| D: Codex → Codex (fallback) | Receiver result `PASS` reported and architect-accepted for amended CA-006-08; artifact bytes and provenance directly inspected | Portable evidence: [Test D record](evidence/sprint-006-test-d-codex-to-codex.json). Fixture HEAD `2ecca9c1b59299e3f652e67b0676f6ca620792c4`; receiver left only `result.txt` plus `evidence/codex-receiver.json` uncommitted, with no remote. The result is 33 bytes, SHA-256 `a7dd5a25b783f1e1577f528ac9ca973e549da5549923666273cf337387e937c5`. Receiver reports native catalog exposure of `specforge-restore` before manual read; this implementer did not observe the session/catalog. Activation not demonstrated; receiver host version UNKNOWN. After the action, current restore/audit are STALE and handoff BLOCKED because the historical checkpoint references the pre-action result and the work is unpersisted. This demonstrates same-agent continuity only, not Codex/Claude parity. |

Procedures and result fields are in [empirical continuity tests](sprint-006-empirical-tests.md). The host probes only establish that local executables and their reported versions are present; they do not establish account access, quota, authentication, model capability, or actual skill discovery.

## Global traceability and limitations

* AC-001 remains partial; project initialization remains assigned to Sprint 007.
* AC-002 is accepted by the architect for functional independent-conversation recovery based on the PO-reported favorable Test C result of 2026-11-28; the reported limitation in independent cryptographic verification remains attached to that scope. This implementer did not rerun Test C.
* AC-003 remains partially satisfied. Test D is architect-accepted for the amended CA-006-08 scope, but same-agent Codex continuity does not prove provider parity. Claude-dependent Tests A/B are `DEFERRED_UNAVAILABLE`; no Claude compatibility claim is made.
* AC-008 retains the previously accepted local recovery scope and the reported evidence; it does not imply that this implementer repeated a new ChatGPT conversation test.
* AC-004 remains accepted only for Discovery and G0–G2 scope. AC-005 remains partial; real dogfooding and global progress remain blocked/unknown. AC-006 remains Advanced. AC-007 remains accepted only for local cost evaluation, with external enforcement unproven. AC-009 and core AC-010 remain pending; AC-011 remains pilot-pending.
* Sprint 005 records and known limitations were preserved; no historical checkpoint, handoff, transition, evidence or review was rewritten.
* The Sprint 006 manual readiness result applies only to local work in the approved scope. Global implementation readiness remains `blocked`.
* At the time of this earlier delivery snapshot, Sprint 006 remained `ACTIVE` / submitted for review and no merge or closure had been performed. This historical status is superseded by the authorized final closure record below.

## Empirical availability adjustment — approved 2026-11-28

The Product Owner reports that authorized Claude Code account access ended with a prior employment relationship. No account or credentials from that employer will be used, and no additional subscription will be purchased. The report is classified as `reported`; no account access was inspected. The Claude Code adapter, canonical skill definitions, all fourteen `.claude/skills/` projections and original Test A producer evidence are preserved.

DC-036 and the revised CA-006-03 / CA-006-08 are approved by the Product Owner and recorded in the [canonical ADR](../architecture/adr/0001-approved-baseline.md). Only those two criteria changed; their original weights are preserved. No other acceptance is self-certified. Claude-dependent phases remain `DEFERRED_UNAVAILABLE`, not PASS.

At the time of this earlier evidence snapshot, Test C and D results and their provenance were recorded in [empirical procedures](sprint-006-empirical-tests.md) and [portable Test D evidence](evidence/sprint-006-test-d-codex-to-codex.json); the later closure authorization and acceptance are recorded below.

## Final publication and continuity record

* Draft PR: [#7](https://github.com/SalvadorAndrade/SpecForge/pull/7), open in Draft state. The final local/remote branch HEAD is recorded in its summary after the final continuity commit.
* The canonical checkpoint pointer is `.specforge/context/current.json`; final restore/audit evidence and handoff identity are recorded in the PR summary to avoid a self-referential checkpoint digest.
* Final `restore`, `context-audit`, and `handoff show` are verified after publication. Handoff allowed operations remain empty; no permission grant.

The exact final HEAD is derived from Git after the immutable context artifacts and report are committed; it is not embedded into the checkpoint that records its own creation commit.

**Next activity:** independent architectural review of the published Draft PR, then the authorized participants may run the pending real-agent and new-ChatGPT continuity procedures. No Sprint 007 work is authorized here.

## H006 authorized final remediation — 2026-11-28

The Product Owner authorized H006-01..H006-04 on the existing PR #7 branch at audited HEAD `015e1bf35d375fae75b57daf122c6803cc617bf1`. The authorization and finding matrix are recorded in [Sprint 006 approval](authorizations/sprint-006-product-owner-approval.md), the [Sprint 006 plan](../planning/sprints/sprint-006.md), and [H006 remediation evidence](sprint-006-remediation-evidence.md). The matrix records cause, correction, affected files, regressions, result and residual limitations for each finding.

The full repository `unittest` suite was executed on the H006 delivery code: **249 passed, 0 failed, 0 skipped**. The previous 235 passing Sprint 006 tests remain in the suite; 14 new regressions cover H006. `compileall` passed for `src/specforge`, `tools` and `tests`; all 35 current packaged schemas passed Draft 2020-12 meta-validation. The focused interop module passed 35 tests, and the four dependency-graph regressions were rerun after the final dependency-state complexity refinement. CLI/output-contract checks returned `RECOMMENDED` for skill selection, inactive `NEEDS_REVIEW` for MCP planning, `MATCH` for Codex projection audit, and `NOT_APPLICABLE` (exit 0) for ChatGPT projection audit. ChatGPT doctor returned `NEEDS_REVIEW` and kept effective permissions `UNKNOWN`. The pre-persistence Codex doctor returned `STALE` against the prior checkpoint because the H006 files had changed; final Context Engine results are verified after new persistence.

The H006 delta documentation check found zero broken links in five changed Markdown files. The scoped secret/personal-path scan found no matches in twelve H006 delta files, and `git diff --check` passed. Final checkpoint, handoff, complete reference hashes and post-persistence doctor state are verified after persistence and summarized in the PR description.

H006 changed the local diagnostic result, skill-selection result, MCP plan resolution, and adapter audit result contracts. New result schemas cover agent doctor and adapter audit. Adapter audit `NOT_APPLICABLE` is an additive contract status and has CLI exit 0. At the time of this original delivery entry, independent architectural acceptance was pending. The subsequent dictamen and gated close procedure are recorded below; Sprint 006 remains open until post-merge validation succeeds.

## Closure authorization and architectural acceptance

Historical pre-merge snapshot (superseded by the final closure section below): on 2026-11-28 the Product Owner authorized a gated closure and squash merge of PR #7. The architect accepted H006-01..04 and CA-006-01..09 on audited HEAD `fa7f7959c121ef33de29a8047e9a51470481d012` at 95% weighted acceptance. The review was static/cryptographic through GitHub and did not execute the 249 tests or inspect the local working tree. At that snapshot CA-006-10 remained conditional and the merge had not yet occurred.


## Authorized final closure — 2026-11-29

PR #7 was marked Ready for Review and squash-merged after the gated pre-merge validations. The merge commit is `4851cc50d8a28075fe9e24aa1de5ad6ef629ece8`; the merged feature HEAD was `7de7252828d187bb443b261d3609ad31b8f153ec`, and the PR is closed/merged. Local `main` was fast-forward synchronized with `origin/main`. The independent pre-merge architectural acceptance remains 95% (CA-006-01..09); the authorized post-squash continuity condition CA-006-10 was satisfied, completing 100% for the adjusted Sprint 006 Core scope. The prior architect did not execute the 249 tests; the implementer did so before merge.

The prior feature-bound checkpoint `chk-86207606fdc3` is preserved intact and now reports `STALE / COMMIT_NOT_ANCESTOR` on main because squash removed ancestry. Its historic handoff remains preserved and grants no permissions. A fresh main-bound checkpoint and handoff are maintained through Context Engine; final IDs, digests, reference count and READY/READY/VALID results are in the merged PR #7 record and the generated [checkpoint report](checkpoint.md). Closure is administrative; real G3 is not claimed READY. Sprint 007 remains `NOT_STARTED`, not planned or authorized. Global readiness stays blocked, global progress unknown, AC-002 keeps its functional acceptance with limitations, and AC-003 remains partial with Claude phases deferred.
