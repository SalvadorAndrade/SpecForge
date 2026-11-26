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

## Catálogo MCP

Catálogo canónico ampliado: [candidatos MCP](mcp-catalog.md). Todos siguen sin instalación o verificación de integración.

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
| R8 | GoalSpec identity ambiguous | Unidentified, non-blocking per DC-008; no adoption by inference |
| R9 | Real data appears in portfolio | Synthetic datasets only; explicitly label fixtures |
| R10 | Skill licenses differ by folder | Audit component license and redistribution rights individually |

## Decisiones y políticas vigentes

Las decisiones aprobadas y las pendientes por fase están en el [registro canónico](../architecture/adr/0001-approved-baseline.md). La selección se rige por [selection-policy](selection-policy.md); el gasto de IA por [gobernanza IA](../operations/ai-resource-governance.md). GoalSpec queda no identificado y no bloqueante; no impide revisión de Core.
