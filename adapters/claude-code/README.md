# Claude Code adapter

The root [CLAUDE.md](../../CLAUDE.md) is a short reference to [AGENTS.md](../../AGENTS.md) and canonical [CACCP](../../context/protocols/continuity.md). Claude Code project skills, when present, use `.claude/skills/<skill-name>/SKILL.md`. This does not mean every Claude surface loads the same project files; surface differences and official references are recorded in [the architecture contract](../../docs/architecture/agent-adapters-and-skills.md).

Do not install Claude Code, log into an account, read global configuration or credentials, enable auto memory, modify global settings, add `.mcp.json`, or start an MCP server under Sprint 006.

Local diagnostic evidence on 2026-11-28: the `claude` executable returned version `2.1.312`. No Claude session or inference was started; account/entitlement, project skill discovery and empirical inter-agent compatibility remain `UNKNOWN`/pending.
