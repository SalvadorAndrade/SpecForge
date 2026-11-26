# Roadmap oficial

Secuencia aprobada por [DC-010](../architecture/adr/0001-approved-baseline.md). Ningún sprint posterior está iniciado por esta actualización. Sprint 001 permanece pendiente de planificación y autorización explícita. El estado de Sprint 000 antes del merge es “listo para cierre, abierto”; después de un squash merge exitoso pasa a “cerrado”, con SHA/URL de merge registrados en checkpoint.

## SpecForge Core

| Sprint | Alcance |
|---|---|
| 000 | Research & Benchmarking — dictamen técnico aprobado; listo para cierre; hasta squash merge exitoso y autorizado permanece abierto. Después del merge se registra cerrado con evidencia del merge. |
| 001 | Constitución y arquitectura |
| 002 | Contexto y continuidad |
| 003 | Discovery y Readiness Gate |
| 004 | Stack, deployment, CI/CD y costos de IA |
| 005 | Specs, sprints y progreso |
| 006 | Adaptadores y skills |
| 007 | Bootstrap de proyectos independientes |

Hito posterior al Sprint 007: SpecForge Core v0.1.0 e inicialización de Numera MX. Requiere evidencia de aceptación y autorización; no es compromiso de fecha. Core debe rechazar sobrescrituras accidentales de archivos personalizados desde bootstrap.

## SpecForge Advanced

Actualizaciones no destructivas; automatización de CI/CD; auditoría avanzada de drift; hooks automatizados; status line personalizada; orquestación multiagente; loops autónomos; memoria vectorial opcional; MCP propio opcional; dashboard web opcional. Sin fechas ni sprints asignados hasta contar con evidencia del piloto.

## Trazabilidad del roadmap original

Baseline original conservada por Git en 98dff577299c6d34232bd6abc15814a1ed44e7c9: docs/planning/roadmap.md.

| Plan original | Destino vigente |
|---|---|
| 000–004 investigación, arquitectura, contexto, readiness, evaluación | Core 000–004; 004 incorpora costos IA |
| 005 specs; 006 progreso | Core 005 |
| 007 adaptadores/orquestación; 008 skills | Adaptadores/skills Core 006; orquestación Advanced |
| 009 sprint engine/loops | Flujo manual Core 005; loops Advanced |
| 010 MCP; 011 hooks | Catálogo/evaluación opcional Core 006; MCP propio/hooks automatizados Advanced |
| 012 CLI/bootstrap | Bootstrap Core 007; runtime/CLI aún por decidir |
| 013 contexto remoto; 014 validación real | Memoria Advanced; piloto tras Core 007 |
| 015 distribución/upgrades/v1.0 | Upgrades Advanced; licencia en 001; sin compromiso v1.0 |
