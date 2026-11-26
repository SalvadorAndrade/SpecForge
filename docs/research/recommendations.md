# Strategies, MCP catalog, risks and pending decisions
Research date: 2026-11-25.

## Context persistence / restore

Git is source of truth. Persist decisions, task state, evidence and next action as files with commit/path/date references. A checkpoint is a compact index, not another copy of requirements. Restore order: AGENTS.md → checkpoint → sprint/spec/ADR links → git status/log/diff; verify branch and commit, then resume. Handoff records goal/scope, commit, uncommitted changes, decisions/evidence, validation, blockers and next task. Session memory is replaceable.

Future retrieval may index paths and commit IDs; any index is derived, rebuildable, deletable and never authoritative. Remote memory/vector search is optional and deferred. Claude Mem should not process Numera context until privacy, retention/deletion, local permissions, ports, model costs and exportability have been reviewed.

## Bounded sprint, readiness and progress

Use a sequential workflow first. Sprint manifest states scope, dependencies, acceptance, evidence, budget/iteration limits and approvals. A deterministic local verifier checks required fields, schema, links, task status and existence of evidence, returning READY/BLOCKED/NEEDS_REVIEW with reasons. It cannot judge semantic quality; human review remains explicit.

Freeze task weights before execution. Progress = accepted task weights / total weights. Count a task done only when acceptance passes and evidence points to a file/commit. Also report evidence coverage and blockers; do not score lines/prompts/commits. Future loop limits: iterations, time/model budget, allowed paths, max diff, stop conditions, checkpoint each cycle, reversible branch/worktree and human review; no push/merge/autonomous deployment.

## CI, GitHub permissions and cost

No workflows this sprint. First use deterministic local checks; introduce CI only after risk/stack approval. Then use relevant PR/push triggers, cancellation/deduplication, modest caches, pinned actions, minimum job-level GITHUB_TOKEN scopes, no secrets unless necessary, and no write token for fork code. Separate CI from deployment.

GitHub docs say standard hosted runners on public repos and self-hosted runners are free under stated conditions; private hosted runner quota depends on plan and excess is billable. Budget controls can stop usage when the limit is hit. Account plan, quota and budget were not inspected. Source: https://docs.github.com/en/actions/concepts/billing-and-usage ; https://docs.github.com/en/billing/concepts/product-billing/github-actions ; https://docs.github.com/en/billing/how-tos/set-up-budgets . Permissions can restrict GITHUB_TOKEN by job; beware pull_request_target: https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax ; https://docs.github.com/en/actions/concepts/security/github_token .

Estimate costs from OS minutes × multipliers, storage GB-hours, cache, reruns and product/API costs, offset by verified included quota. Report assumptions and a range. A repository cannot enforce billing against an owner/admin who can change account policy.

## Initial optional MCP catalog

| ID | Use | Scope and activation |
|---|---|---|
| docs-read | Official docs lookup | Read-only, no credentials; on-demand |
| git-host | Repo issues/PR metadata | Selected repository; read-only initially; writes only through explicit task |
| workspace-read | Specific docs/spec files | Explicit paths only; no home/secrets; on-demand |
| dev-db-read | Synthetic development DB/schema | Read-only, isolated dev DB; defer until needed |
| memory-index | Derived retrieval pointers | No authoritative writes; path/retention bound; deferred |

MCP is optional. Review publisher, version, auth, transport, tools, data flows, logs, filesystem/network scopes, prompt-injection exposure and runtime approvals. Descriptions/instructions are not authorization. Prefer existing tools and read-only scopes. MCP security guidance describes confused-deputy, token passthrough, SSRF, session hijacking, local server compromise and scope minimization risks: https://modelcontextprotocol.io/docs/2025-11-25/tutorials/security/security_best_practices . HTTP authorization is optional in the protocol and has scope/credential requirements: https://modelcontextprotocol.io/specification/2025-11-25/basic/authorization . OpenAI docs MCP is a documentation-only example: https://developers.openai.com/learn/docs-mcp ; protocol overview: https://modelcontextprotocol.io/ .

## Risk register

| ID | Risk | Mitigation |
|---|---|---|
| R1 | Harness feature drift | Versioned adapter contract and compatibility check |
| R2 | Malicious/overbroad skills, hooks, MCP | Disabled by default, allowlist, inspect source, least privilege |
| R3 | External context leaks prompts | Git-first; no memory service until privacy review |
| R4 | Text gate mistaken for hard security control | Label deterministic/manual/platform-enforced separately |
| R5 | CI/model overage and loops | Verified quota, hard budgets when available, bounded runs |
| R6 | Starter lock-in or paid services | Pin/audit source; local-first; no services before approval |
| R7 | Subjective progress falsely closes sprint | Predefined weights and accepted evidence |
| R8 | GoalSpec identity ambiguous | Ask for precise source; do not infer |
| R9 | Real data appears in portfolio | Synthetic datasets only; explicitly label fixtures |
| R10 | Skill licenses differ by folder | Audit component license and redistribution rights individually |

## Open decisions for review

1. Exact GoalSpec URL and intended role.
2. OpenSpec vs Spec Kit vs minimal SpecForge schemas; comparative spike criteria.
3. Numera product scope, user, requirements, jurisdictional obligations, stack and deployment.
4. Runtime/validator language and SpecForge license.
5. Task weight and evidence acceptance policy.
6. GitHub plan/quota and whether a blocking budget is wanted.
7. Third-party skill/script policy.
8. Synthetic dataset shape and pilot criteria.
9. Keep remote memory, CI generation, MCP, hooks and bounded loops outside MVP unless an approved need appears.
10. Approve or revise the accelerated roadmap; no architecture decision is final until owner review.
