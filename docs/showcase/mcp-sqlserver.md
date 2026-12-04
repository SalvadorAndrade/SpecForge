# Caso de portafolio / Portfolio case — MCP SQL Server

## Español

### Identidad y evidencia pública

- Repositorio: [SalvadorAndrade/mcp-sqlserver](https://github.com/SalvadorAndrade/mcp-sqlserver), público.
- Snapshot revisado: rama predeterminada `codex/sprint-001-mcp-implementation`, commit `f66f448e658e93c5126e51b19503f8bbee3c7ad1`.
- Alcance visible: Sprint 000 de Discovery/arquitectura y Sprint 001 de implementación; el README conserva la limitación de que el proyecto continúa como implementación de sprint, sin afirmar release o merge.
- Stack descrito: Node.js 24, TypeScript estricto, SDK TypeScript de MCP y transporte stdio.

### Cómo se aplicó SpecForge

Los registros públicos incluyen Discovery, Project Manifest, criterios de aceptación, readiness G0–G2, decisiones, autorizaciones, evidencia, checkpoints y handoffs bajo `.specforge/`. El manifiesto publicado declara presupuesto adicional USD 0. La readiness documentada es G0 `READY` y G1/G2 `NEEDS_REVIEW`; ninguna concede permisos.

El flujo entre roles descrito por el propietario fue: ChatGPT como arquitecto/revisor, Codex como implementador, SpecForge para persistir decisiones y evidencia, y GitHub como almacenamiento versionado que permite a ChatGPT recuperar el estado sin copiar informes completos. Es una experiencia reportada, no una prueba independiente entre conversaciones reproducida en este showcase.

Durante la preparación del showcase se clonó el snapshot público con su historia completa y se ejecutaron `specforge restore --json` y `specforge context-audit --json` localmente: ambos devolvieron `READY` para el checkpoint publicado. Esta comprobación verifica los artefactos disponibles en ese snapshot; no demuestra una recuperación por otra persona ni una nueva conversación de ChatGPT. No se trasladaron transcripciones.

### Validación técnica publicada

La [ejecución de GitHub Actions 47143539497](https://github.com/SalvadorAndrade/mcp-sqlserver/actions/runs/47143539497) aparece completada con conclusión satisfactoria. El README y el ledger público describen una ejecución manual en Ubuntu x86-64 con SQL Server 2022 Developer, descubrimiento de 20 herramientas MCP, compilación TypeScript estricta y ejecución SQL representativa de cuatro herramientas. También registran que una escritura de prueba fue denegada por SQL Server y que se eliminaron los recursos temporales.

### Límites

- La ejecución individual de las otras 16 herramientas no está demostrada por ese smoke test.
- Docker SQL Server en macOS ARM64 permanece sin verificar.
- No se publican benchmarks; el costo USD 0 es el presupuesto reportado, no una auditoría financiera independiente.
- El permiso MCP allowlist no reemplaza permisos del motor SQL.
- No hay evidencia de release o merge en el snapshot revisado.
- La recuperación local READY observada aquí no es evidencia de continuidad empírica ChatGPT↔Codex entre conversaciones independientes.

## English

### Identity and public evidence

- Repository: [SalvadorAndrade/mcp-sqlserver](https://github.com/SalvadorAndrade/mcp-sqlserver), public.
- Reviewed snapshot: default branch `codex/sprint-001-mcp-implementation`, commit `f66f448e658e93c5126e51b19503f8bbee3c7ad1`.
- Visible scope: Sprint 000 Discovery/architecture and Sprint 001 implementation; the README describes an implementation sprint and does not claim a release or merge.
- Described stack: Node.js 24, strict TypeScript, the MCP TypeScript SDK and stdio transport.

### How SpecForge was used

Public records include Discovery, Project Manifest, acceptance criteria, G0–G2 readiness, decisions, authorizations, evidence, checkpoints and handoffs under `.specforge/`. The published manifest declares an additional budget of USD 0. Documented readiness is G0 `READY` and G1/G2 `NEEDS_REVIEW`; none grants permission.

The owner-reported role flow was ChatGPT as architect/reviewer, Codex as implementer, SpecForge persisting decisions and evidence, and GitHub storing versioned artifacts that let ChatGPT recover project state without copying complete reports. This is reported experience, not an independently reproduced cross-conversation test in this showcase.

For this showcase preparation, the public snapshot was cloned with its full history and `specforge restore --json` plus `specforge context-audit --json` were run locally. Both returned `READY` for the published checkpoint. This checks the artifacts in that snapshot; it does not demonstrate recovery by another person or a new ChatGPT conversation. No transcripts were transferred.

### Published technical validation

The [GitHub Actions run 47143539497](https://github.com/SalvadorAndrade/mcp-sqlserver/actions/runs/47143539497) is completed with a successful conclusion. The README and public ledger describe a manual run on Ubuntu x86-64 with SQL Server 2022 Developer, discovery of 20 MCP tools, a strict TypeScript build and representative SQL execution for four tools. They also report that a test write was denied by SQL Server and temporary resources were removed.

### Limits

- Individual execution of the other 16 tools is not demonstrated by that smoke test.
- Docker SQL Server on macOS ARM64 remains unverified.
- No benchmarks are published; USD 0 is the reported budget, not an independent financial audit.
- The application MCP allowlist does not replace SQL engine permissions.
- The reviewed snapshot does not claim a release or merge.
- The local `READY` recovery observed here is not empirical ChatGPT↔Codex continuity across independent conversations.
