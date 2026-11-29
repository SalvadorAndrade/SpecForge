# Agent adapters

The provider-neutral capability and profile records are in `src/specforge/catalogs/agent-capabilities.v1.json`; `registry.yaml` is a pointer only. Adapter behavior and limits are specified in [the architecture contract](../docs/architecture/agent-adapters-and-skills.md).

- [Codex](codex/README.md)
- [Claude Code](claude-code/README.md)
- [ChatGPT recovery](chatgpt/README.md)

`agent describe` and `agent doctor` are read-only. A local executable version probe does not establish account access, quota, effective permissions or cross-agent compatibility.
