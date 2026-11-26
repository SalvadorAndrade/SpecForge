# Roadmap oficial

Secuencia aprobada por [DC-010](../architecture/adr/0001-approved-baseline.md), con las decisiones posteriores [DC-011..DC-014](../architecture/adr/0001-approved-baseline.md). Sprint 000 y Sprint 001 cerrados; PR #2 integrado con aceptación arquitectónica y autorización del PO. El Product Owner autorizó Sprint 002 y su readiness manual específico pasó; Sprint 002 está en implementación local en `feature/sprint-002-context-engine`, pendiente de aceptación arquitectónica independiente. El readiness global de implementación permanece bloqueado; este trabajo no implementa el motor general de readiness. Evidencia vigente en [checkpoint](../operations/checkpoint.md) y [plan de Sprint 002](sprints/sprint-002.md).

## SpecForge Core

| Sprint | Alcance |
|---|---|
| 000 | Research & Benchmarking — cerrado; PR #1 integrado |
| 001 | [Constitución y arquitectura — cerrado; PR #2 integrado](sprints/sprint-001.md) |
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
| 012 CLI/bootstrap | Python 3.12+ y `argparse` aprobados como baseline; implementación/bootstrap Core 007 tras autorización |
| 013 contexto remoto; 014 validación real | Memoria Advanced; piloto tras Core 007 |
| 015 distribución/upgrades/v1.0 | Upgrades Advanced; licencia pública diferida hasta después de validar Core mediante Numera MX; no hay autorización de distribución pública ni compromiso v1.0 |
