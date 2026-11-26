# Codex vs Claude Code capability matrix
Official documentation reviewed 2026-11-25. Installed versions/flags were not checked locally; products change frequently.

| Capability | Codex | Claude Code | SpecForge implication |
|---|---|---|---|
| Project instructions | AGENTS.md and product/config surfaces; see https://developers.openai.com/codex/ | CLAUDE.md, memory/instruction files; https://code.claude.com/docs/en/overview | Canonical policy stays in neutral Git docs. Small AGENTS.md / CLAUDE.md adapters point to same source. |
| Skills / commands | Skills and plugins documented; OpenAI says Skills align with Agent Skills. | SKILL.md skills load on demand and can be invoked by slash name; old custom commands continue working. https://code.claude.com/docs/en/skills | Share core skill content; adapter owns discovery, paths, invocation and optional metadata. |
| Hooks | Available in some Codex surfaces/plugin configurations; exact parity and availability depend on host/version. | Broad lifecycle hook API with event-specific decision controls. https://code.claude.com/docs/en/hooks | Don’t put shared gate truth in a hook. A deterministic local verifier is primary; hooks are optional wrappers. |
| Permissions / sandbox | Sandbox and approval are separate controls; vary by environment/config. | Permission rules and optional OS sandbox; hooks can run configured commands. | Prompts are not security boundaries. Keep runtime least privilege and document unsupported controls per adapter. |
| MCP | Supported by Codex CLI/IDE; config and policy are product-specific. OpenAI docs MCP example: https://developers.openai.com/learn/docs-mcp | Local/remote MCP with Claude-specific setup and approvals. | Optional registry, disabled until needed, selected server/tool scopes, read-only first. |
| Status display | Session status exists, but uniform custom status-line capability across surfaces not verified. | Custom /statusline documented. | Status is a neutral command/report based on persisted artifacts; UI status line is optional adapter. |
| Cross-session continuity | Some Codex surfaces support session/thread resume; not a durable project checkpoint. | Session management and memory instructions exist; not equivalent to a Git checkpoint. | New chat must read authorized repo checkpoint and verify branch/commit. Never promise cross-account retrieval absent access. |
| Agent loops | Some surfaces/SDKs support longer runs or subtasks; limits vary. | Subagents and hooks extend workflows; permissions/cost vary. | MVP is sequential and human-reviewed; defer orchestration. |
| Cost | Subscription/API entitlements vary; model/tool use can be metered. | Subscription/Console/provider pricing and limits vary. | Show cost assumptions/ranges; no fixed total-cost claim. |

## Adapter contract recommendation

Canonical schemas, evidence, states and transitions belong in project files. Each harness adapter only specifies supported filenames/commands, skill invocation, permission controls, hooks and status output. Unsupported means manual/unavailable, never “gate passed.” Prove both adapters on the same synthetic task before claiming parity.

Sources: https://developers.openai.com/codex/ ; https://developers.openai.com/api/docs/guides/tools-skills ; https://code.claude.com/docs/en/overview ; https://code.claude.com/docs/en/skills ; https://code.claude.com/docs/en/hooks ; https://agentskills.io/specification .
