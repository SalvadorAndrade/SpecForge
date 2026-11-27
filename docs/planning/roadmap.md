# Roadmap oficial

Secuencia aprobada por [DC-010](../architecture/adr/0001-approved-baseline.md), con las decisiones posteriores [DC-011..DC-014](../architecture/adr/0001-approved-baseline.md). Sprint 000 y Sprint 001 están cerrados; PR #2 está integrado. Sprint 002 quedó cerrado tras el squash merge autorizado del PR #3 (`5d2100105e3fff935790dcfd3863bad411372e87`) y la verificación de continuidad en `main`. El Product Owner autorizó Sprint 003; su plan y readiness manual están en [Sprint 003](sprints/sprint-003.md) y su [evaluación específica](../operations/readiness-sprint-003.md). Su implementación y la remediación H003-01..H003-07 están presentadas como evidencia en el PR #4 Draft; la aceptación arquitectónica independiente sigue pendiente. Sprint 003 continúa activo. Sprint 004 no ha iniciado. La readiness global de implementación permanece bloqueada. Evidencia de cierre de Sprint 002 en el [addendum de entrega](../operations/sprint-002-delivery-evidence.md), el [checkpoint generado](../operations/checkpoint.md) y el [plan de Sprint 002](sprints/sprint-002.md).

## SpecForge Core

| Sprint | Alcance |
|---|---|
| 000 | Research & Benchmarking — cerrado; PR #1 integrado |
| 001 | [Constitución y arquitectura — cerrado; PR #2 integrado](sprints/sprint-001.md) |
| 002 | Contexto y continuidad — cerrado tras squash merge autorizado y validación de continuidad |
| 003 | [Discovery y Readiness Gate — activo; implementación en remediación y aceptación independiente pendiente](sprints/sprint-003.md) |
| 004 | Stack, deployment, CI/CD y costos de IA — no iniciado |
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
