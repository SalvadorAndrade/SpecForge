# MCP registry

The sole candidate catalog is the packaged JSON file `src/specforge/catalogs/mcp-registry.v1.json`; `registry.yaml` is a pointer only. No server is active by default. `specforge mcp evaluate --input ... --json` and `specforge mcp plan --input ... --json` are local, read-only proposals. They do not connect, authenticate, start a server, write configuration, grant permissions or authorize spending.

Review [the canonical adapter/MCP contract](../docs/architecture/agent-adapters-and-skills.md) before proposing a server. Unknown costs, endpoints, authentication, tool scope or effective permissions remain unknown and require separate review.
