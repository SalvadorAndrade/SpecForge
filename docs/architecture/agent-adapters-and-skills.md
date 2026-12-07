# Agent adapters, skills and MCP — Core contract

**Status:** Sprint 006 implementation in progress; independent review pending.
**Evaluation date for public sources:** 2026-11-28.
**Canonical policy:** [CACCP](../../context/protocols/continuity.md), [permissions](state-and-permissions.md), [AI Resource Governance](ai-resource-governance.md), and the existing engines. This document adds no permission or runtime enforcement.

## Boundaries

Agent adapters translate Core workflows into documented host surfaces. Agent Skills provide reusable instructions with progressive disclosure. Catalogs describe candidates and evidence. MCP evaluations create inactive proposals only. The Core remains provider-neutral; `AGENTS.md`, JSON contracts and Context Engine remain authoritative. A documented feature is not proof that the host has it enabled, that the current account can use it, that a permission is effective, or that an operation is authorized.

Use evidence states consistently:

| State | Meaning |
|---|---|
| `SUPPORTED` | Current official documentation describes the capability for the exact recorded product surface. |
| `VERIFIED` | A bounded local/empirical test observed the capability on the exact surface and version. It does not authenticate a person or prove permission. |
| `MANUAL` | A person must perform or validate the step; no automated claim is made. |
| `UNSUPPORTED` | Official documentation explicitly says the capability is absent for the recorded surface/version. |
| `UNKNOWN` | Evidence is missing, ambiguous, stale or not specific to that surface. |

Evidence records retain source URL, observation date, version or revision when visible, validation method and limitations. Local executable presence/version, documented capability, session availability, account entitlement, authorization and effective host permission are separate fields.

### CACCP adapter behavior

Every agent adapter follows the same provider-neutral transfer policy in [CACCP](../../context/protocols/continuity.md): provide a concise **Bootstrap Transfer** on the receiver's first collaboration in a project; prefer **Remote Recovery** for later work when the authorized source is readable; use **Fallback Transfer** only when canonical remote recovery is unavailable. A transfer is a minimal projection of existing checkpoint/handoff evidence, not a transcript or a new state store. Adapters preserve evidence labels and report which checks they did not perform. Reading or summarizing context does not authenticate an approver, grant filesystem/GitHub/MCP permission, change readiness, or constitute review acceptance.

## Current host evidence

| Surface | Observed evidence | Not established |
|---|---|---|
| Codex CLI | `codex` executable is present; `codex --version` returned `codex-cli 0.159.3` on 2026-11-28. This is a low-impact version probe; no inference session was started by the probe. The active workspace included the repository `AGENTS.md`, which was read and followed. | CLI version is not the Codex desktop/IDE version. Automatic discovery of a newly materialized project skill by this already-running session is not independently observable here and remains `MANUAL` pending a fresh safe host inspection. |
| Claude Code CLI | `claude` executable was present; `claude --version` returned `2.1.312` on 2026-11-28. The PO now reports that no authorized account/session is available. | No login, session, inference or skill discovery was performed. Account access, quota, entitlement and runtime permissions were not inspected and remain `UNKNOWN`; empirical phases are `DEFERRED_UNAVAILABLE` per PO report. |
| ChatGPT conversation | The PO reports a favorable new-conversation recovery on 2026-11-28; the architect accepted AC-002 for its functional scope. | This implementer did not repeat the conversation or independently verify its cryptographic check. The PO-reported limitations remain attached; see [traceability](../specifications/traceability.md). |

## Official documentation snapshot

The following first-party/public specifications were opened on 2026-11-28. Release/version details are recorded only where visible; otherwise the source revision or product version is `UNKNOWN`.

| Product/specification | Source pages | Findings used in this adapter |
|---|---|---|
| Codex | [Codex docs](https://developers.openai.com/codex/); [AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md); [Build skills](https://learn.chatgpt.com/docs/build-skills); [MCP](https://learn.chatgpt.com/docs/extend/mcp?surface=cli); [configuration reference](https://learn.chatgpt.com/docs/config-file/config-reference) | Codex reads `AGENTS.md` project instruction chains; project skills load from `.agents/skills`; skills support explicit and implicit selection and progressive disclosure. Project and user configuration scopes differ. Do not infer support for one Codex surface from another. The docs describe skill discovery, but this session has not empirically verified that a new project skill is visible after generation. |
| Claude Code | [Overview](https://code.claude.com/docs/en/overview); [memory and instructions](https://code.claude.com/docs/en/memory); [skills](https://code.claude.com/docs/en/skills); [.claude directory](https://code.claude.com/docs/en/claude-directory); [MCP](https://code.claude.com/docs/en/mcp) | Project instructions may use `CLAUDE.md`; current Claude Code docs also describe reading `AGENTS.md`. Project skills use `.claude/skills/<name>/SKILL.md`. Surfaces differ (terminal, IDE, desktop, cloud). Project `.mcp.json` can represent servers and may prompt for approval in interactive contexts; this repo does not create that file or activate a server. |
| Agent Skills | [Specification](https://agentskills.io/specification) | A skill is a directory with `SKILL.md`; frontmatter requires `name` and `description` and allows optional fields. Spec constraints include a 64-character name, 1024-character description and exact directory-name match. This implementation deliberately supports only the quoted scalar subset used by the owned skills; it does not claim general YAML conformance. |
| MCP | [Specification 2025-11-25](https://modelcontextprotocol.io/specification/2025-11-25); [authorization](https://modelcontextprotocol.io/specification/2025-11-25/basic/authorization) | MCP connects hosts, clients and servers using JSON-RPC. Remote account connections, authentication and tool scope are distinct from a local candidate record. This project creates no MCP client/server and makes no connection. |

## Skills source of truth and projection

`src/specforge/catalogs/skills-registry.v1.json` is the only metadata catalog; `skills/core/<skill-id>/SKILL.md` is the canonical instruction content. Codex and Claude project-scope copies are generated at `.agents/skills/<skill-id>/SKILL.md` and `.claude/skills/<skill-id>/SKILL.md`. The registry records source paths and SHA-256; projection plans derive destination paths and compare hashes. `specforge adapter plan` and `specforge adapter audit` are read-only. The explicit maintainer script `python -m tools.project_core_skills --agent codex --agent claude-code --apply` creates only missing paths under this repository and refuses to overwrite existing content. A mismatch is a conflict and must be resolved by a person. No symlink is required.

The parser accepts frontmatter containing exactly `name: <unquoted slug>` and `description: "<JSON-compatible quoted string>"`, followed by Markdown. Unknown frontmatter, block scalars, tags, aliases, duplicate keys, tabs and unsupported quoting make validation `INVALID`; structural validity still does not grant security approval. JSON string quoting is a conservative subset of YAML double-quoted scalars; no full YAML parser is implemented.

The versioned packaged contracts are `agent-capabilities.schema.json`, `agent-profile.schema.json`, `agent-doctor-result.schema.json`, `adapter-projection-request.schema.json`, `adapter-projection-plan.schema.json`, `adapter-audit-result.schema.json`, `skill-registry.schema.json`, `skill-selection.schema.json`, `skill-selection-result.schema.json`, `mcp-registry.schema.json`, `mcp-evaluation.schema.json`, `mcp-evaluation-result.schema.json` and `empirical-compatibility.schema.json`. The two added result schemas formalize previously implicit local diagnostic/audit outputs. A profile references an exact recorded agent surface and capability IDs; it is declarative and is not a setting applied to the host. Capability evidence references resolve to dated sources in the same registry.

`AGENTS.md` stays the main Codex/project instruction entry to CACCP and canonical policies. `CLAUDE.md` stays a short pointer to `AGENTS.md` and CACCP. The ChatGPT procedure is documentation-only: ChatGPT must use authorized GitHub access to inspect the named branch/PR, `current.json`, checkpoint, handoff and references. No local filesystem access is assumed.

## Local commands

The following commands are local and read-only. Their JSON result distinguishes documented support, host observation, unknown account state, and permission. `doctor` probes only `codex --version` or `claude --version` with a short timeout; it does not start inference, login, inspect global config or read credentials. Its `READY` result means the local context, executable/version, adapter implementation and applicable skill projection checks passed. It reports authorization and effective permissions as `UNKNOWN`; `READY` does not establish account access, entitlement or permission to perform external actions. `context_readiness`, executable availability, adapter availability, documented capabilities and observed capabilities are separate output fields.

```text
specforge agent describe --agent codex --json
specforge agent doctor --agent claude-code --json
specforge adapter plan --input adapter-request.json --json
specforge adapter audit --input adapter-request.json --json
specforge skills list --json
specforge skills validate --json
specforge skills recommend --input skill-needs.json --json
specforge mcp list --json
specforge mcp evaluate --input mcp-needs.json --json
specforge mcp plan --input mcp-needs.json --json
```

`adapter-request.json` names an `agent` (`codex`, `claude-code`, or `chatgpt`). The plan names exact project paths, source hashes, existing-file state and `LOCAL_WRITE` effect; planning itself writes nothing and grants no authorization. Audits return `NOT_APPLICABLE` for surfaces without a local projection (currently ChatGPT), `MATCH` only when a non-empty applicable projection is complete and hash-matched, `NEEDS_REVIEW` for missing files, `CONFLICT` for custom/unsafe/mismatched files, or `INVALID` for invalid inputs/catalogs. Consumers must handle `NOT_APPLICABLE` explicitly; it was added as an additive audit result and maps to CLI success because no local projection is required. The separate maintainer tool requires explicit `--apply` and uses exclusive creation. A partial filesystem failure is reported with created paths; it does not delete or overwrite them automatically.

Skill recommendations include the dependency closure in deterministic dependency-first order. Each entry labels whether it matched a need directly or was included as a transitive dependency. If a required dependency is missing, cyclic or incompatible with the requested agent surface, the affected recommendation is blocked; no dependency is installed or activated. MCP plans preserve identified candidates and incompatibility reasons, but `configuration.server_ids` contains only candidates whose declared effects cover the requested effects. Extra declared effects are surfaced for least-privilege review. All plans remain inactive and do not grant permission or authorize execution.

Minimal request:

```json
{"schema_version":"1.0.0","agent":"codex"}
```

The MCP registry is `src/specforge/catalogs/mcp-registry.v1.json`; the agent capability registry is `src/specforge/catalogs/agent-capabilities.v1.json`. The legacy YAML registry paths are pointers only and contain no competing candidate data. The JSON catalogs and schemas are included by the existing setuptools package-data patterns. Canonical skill Markdown and the generated project-scope copies are repository assets; a clean installation of the distribution does not install skills into another project.

## External skill and UI candidates

These are catalog entries, not installed dependencies, recommendations for every project, endorsements, security approvals or license advice.

| Candidate | Official source observed | Metadata/evaluation | Sprint 006 disposition |
|---|---|---|---|
| GitHub Spec Kit | [`github/spec-kit`](https://github.com/github/spec-kit), [releases](https://github.com/github/spec-kit/releases), [license](https://github.com/github/spec-kit/blob/main/LICENSE), [`pyproject.toml`](https://github.com/github/spec-kit/blob/main/pyproject.toml) | Repository describes a spec-driven development toolkit and `specify init`; latest release page observed tag `v1.4.5`, MIT license, Python 3.11+ and `uv` in repository setup. The default branch project metadata was also observed as `1.1.2.dev0` with several dependencies, so release/source version correspondence requires pin-specific review. | `NEEDS_REVIEW`; strong overlap with SpecForge Spec/Sprint Engine and bootstrap. Do not install, use as a second methodology, or adopt its templates without later project-specific approval. Commit and security/compatibility review are not pinned here. |
| Impeccable | [`pbakaus/impeccable`](https://github.com/pbakaus/impeccable), [release page](https://github.com/pbakaus/impeccable/releases), [`package.json`](https://github.com/pbakaus/impeccable/blob/main/package.json), [skill source](https://github.com/pbakaus/impeccable/blob/main/skill/SKILL.src.md) | Latest release page observed `4.11.1` on 2026-11-26, Apache-2.0; official repository describes UI-specific design skills and native adapters. Current package metadata lists Node `>=18.19.0`; the installer adds other behaviors including hooks/commands that are outside this authorization. | Candidate only for visual projects; `NEEDS_REVIEW` until exact release assets, license scope, dependencies, security and compatibility are checked. No install or hook activation. |
| Claude Mem | [`thedotmack/claude-mem`](https://github.com/thedotmack/claude-mem), [README](https://github.com/thedotmack/claude-mem/blob/main/README.md), [license](https://github.com/thedotmack/claude-mem/blob/main/LICENSE) | Third-party project, not an Anthropic product. Repository states Apache-2.0; describes capturing/compressing agent observations and reinjecting context; code/docs identify SQLite and Chroma/vector search plus Node/Bun/uv and Claude Agent SDK/model-mediated summarization. Current exact release pin and data-handling review are `UNKNOWN`; usage cost and external transfer behavior are not certified here. | `NEEDS_REVIEW` and not selected: duplicates CACCP/Context Engine and conflicts with no vector memory/new dependency scope. No installation or activation. |
| GoalSpec | No unambiguous primary source, owner, version or license identified in the supplied project context. | Identity, contract, compatibility, license, security and cost all `UNKNOWN`. | `NEEDS_REVIEW`; non-blocking candidate only; no matching by name alone. |
| Agent Skills | [agentskills.io specification](https://agentskills.io/specification) | Interoperability format/standard; not a skill package to install. | Adopt format; validate only the supported subset. |

UI resources remain a distinct `ui_reference` category, never Agent Skills by URL alone: [amicro.dev](https://amicro.dev/) was inaccessible to the public documentation fetcher on the review date (HTTP 403), so its contents and license are `UNKNOWN`; [React Bits](https://reactbits.dev/) describes reusable animated React component source; [Aceternity UI](https://ui.aceternity.com/components) lists UI components/templates; [shadcn/ui](https://ui.shadcn.com/) describes customizable accessible components. These sites are only source directories for future project-specific review. Their release, component license, dependency, security and compatibility metadata is not verified comprehensively here. No code was downloaded or installed.

## MCP candidate policy

`mcp/registry.v1.json` is the only MCP catalog. Candidate identity, provider, server, transport, scope, auth, tools, effect class, cost, evidence and version are separate. A provider name never identifies a server. Evaluations may return `NOT_NEEDED`, `NEEDS_REVIEW` or `BLOCKED`; every plan reports `active: false`, `authorization_granted: false` and `execution_authorized: false`. An unknown effect, cost, permission, endpoint or authentication requirement cannot be treated as zero or read-only. A local/CLI alternative is preferred if it meets the actual need.

| Candidate | First-party evidence / observed behavior | Initial policy |
|---|---|---|
| GitHub | [Official server repository](https://github.com/github/github-mcp-server); [configuration guide](https://github.com/github/github-mcp-server/blob/main/docs/server-configuration.md) documents read-only mode and toolsets. | Potential repository-scoped READ candidate. Toolsets/credential scope and remote/local surface require separate verification; no token or server access. |
| Cloudflare | [Agents MCP docs](https://developers.cloudflare.com/agents/model-context-protocol/) and [server portal](https://developers.cloudflare.com/agents/model-context-protocol/cloudflare/mcp-portal/) describe building/connecting remote HTTP MCP servers. | Provider platform is verified as an MCP hosting/integration surface; a general Cloudflare account-management MCP server was not identified. Documentation MCP and account-management server must not be conflated. |
| Supabase | [Supabase MCP docs](https://supabase.com/docs/guides/ai-tools/mcp) and [security notes](https://supabase.com/blog/mcp) describe an MCP server with project/database capabilities. | Potentially high impact; OAuth/server identity, project target, operations and permissions must be fixed before any later proposal. No connect. |
| Render | [Render MCP docs](https://render.com/docs/mcp-server) document `https://mcp.render.com/mcp`, OAuth/API-key options and service/database/deploy operations including writes. | External-write and possibly costed. Needs resource/workspace scope and separate authorization; no connect. |
| Vercel | [Vercel MCP docs](https://vercel.com/docs/agent-resources/vercel-mcp) document remote server `https://mcp.vercel.com`, OAuth and project/deployment management. | External-write and possibly costed; provider identity alone is insufficient. No connect. |
| Context7 | [Official Upstash repository](https://github.com/upstash/context7), [MCP package manifest](https://github.com/upstash/context7/blob/master/packages/mcp/mcpb/manifest.json) | Documentation query service; package metadata observed MIT and a Node runtime requirement; server may query remote docs and may use an optional API key. Current entitlement, service limits, cost and data policy applicability remain unknown. No install/connect. |
| Playwright | [Microsoft repository](https://github.com/microsoft/playwright-mcp), [official usage guide](https://playwright.dev/mcp) | Apache-2.0; local stdio MCP package `@playwright/mcp` and browser-control capabilities. It can navigate and interact with external pages; browser install/download and permissions remain relevant. No `npx`, package install, server start or browser control. |

No catalog entry is activated. Provider/service documentation and endpoint strings are time-sensitive; a later user task must refresh them before connection or use.

## Empirical compatibility status

The procedures and evidence for AC-002/AC-003 and CA-006-08 are in [cross-agent continuity tests](../operations/sprint-006-empirical-tests.md). The PO-reported Test C result and architect acceptance of AC-002's functional scope are recorded with the limitation in independent cryptographic verification. Test A's Claude receiver and Test B remain `DEFERRED_UNAVAILABLE` under approved DC-036; they are not PASS. Test D's Codex receiver evidence supports same-agent recovery and reports native catalog discovery of `specforge-restore`; this implementer verified the files and hashes but did not observe that session's catalog. Activation was not demonstrated, the host version remains `UNKNOWN`, and Test D cannot establish provider parity. CA-006-03/08 now use the PO-approved revised wording; AC-003 remains partial.

## Authorization and context transport

CACCP transfer mode is independent of authorization, cryptographic authenticity, effective host/provider permission, readiness and independent acceptance. A checkpoint or handoff carries no permission, and an agent adapter cannot select a less restrictive assurance policy. Sprint 008 uses a packaged, versioned, digest-pinned Core policy: an explicit v1 declaration may cover only listed local routine work and scoped development-branch push/Draft PR attempts. Exact GitHub permission may remain unknown; `AUTHORIZED_TO_ATTEMPT` is a recorded boundary, never an automatic operation or `READY`. A Draft PR must be explicitly represented as draft in the permission request and its approval scope. Merge, release, production, spend and destructive work continue to require specific higher-assurance authorization.
