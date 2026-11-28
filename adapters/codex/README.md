# Codex adapter

This thin adapter points to the root [AGENTS.md](../../AGENTS.md), canonical [CACCP](../../context/protocols/continuity.md), and project-scoped skills under `.agents/skills/`. The current official Codex documentation distinguishes repository `AGENTS.md`, project skill discovery, user/global configuration and individual product surfaces; see the source snapshot in [the architecture contract](../../docs/architecture/agent-adapters-and-skills.md).

Do not write `~/.codex/config.toml`, install an agent, change sandbox/approval settings, or configure MCP. The adapter records document support separately from host detection and execution permission.

Local diagnostic evidence on 2026-11-28: the `codex` executable returned version `0.159.3`. This proves only the CLI executable/version is present. Current desktop/IDE version, account entitlement, runtime permissions and automatic discovery of newly added skills remain unverified. The existing workspace session read root `AGENTS.md`; a fresh-session skill-discovery check remains in the empirical test procedure.
