# context

The initial local, deterministic checkpoint/restore/audit/handoff engine is implemented in `src/specforge/context/` for Sprint 002. Its scope is local Git/filesystem persistence; there are no remote memory providers, embeddings, MCP connections, provider adapters or agent-launch operations. See [the contract](../docs/architecture/context-persistence.md), [operations guide](../docs/operations/context-engine.md) and [handoff protocol](protocols/handoff.md). Architecture acceptance is pending.
