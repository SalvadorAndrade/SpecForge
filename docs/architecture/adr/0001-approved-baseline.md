# Línea base aprobada — DC-001 a DC-010

Estado: aprobado por el Product Owner el 2026-11-25, mediante el encargo Architecture Review Remediation de esta sesión. Registro canónico de decisiones; su aprobación no cierra Sprint 000 ni autoriza Sprint 001 o implementación. Revisión de referencia: PR #1, commit 434786ead2532025a7283542aadfb126db103852.

| Decisión | Contenido aprobado |
|---|---|
| DC-001 | Git como fuente de verdad. |
| DC-002 | Agent Skills como formato estándar de intercambio. |
| DC-003 | Separar SpecForge Core de SpecForge Advanced. |
| DC-004 | Numera MX como primer proyecto piloto independiente. |
| DC-005 | Memoria remota, MCP y hooks opcionales. |
| DC-006 | Presupuesto adicional inicial de $0 USD. |
| DC-007 | Incorporar gobernanza del consumo de IA. |
| DC-008 | GoalSpec permanece como candidato no identificado y no bloqueante. |
| DC-009 | Seleccionar skills y starters según requisitos de cada proyecto. |
| DC-010 | Adoptar roadmap acelerado hacia Core v0.1.0. |

Aplicación: [arquitectura](../overview.md), [roadmap](../../planning/roadmap.md), [trazabilidad](../../specifications/traceability.md), [gobernanza IA](../../operations/ai-resource-governance.md). Cambios futuros requieren registrar motivo, impacto y aprobación; conservar historial en Git.

## Decisiones pendientes y fase responsable

| Pendiente | Fase/sprint | Evidencia para decidir |
|---|---|---|
| Lenguaje/runtime SpecForge | Core / 001 | Portabilidad, dependencias, mantenimiento y validadores necesarios |
| Licencia SpecForge | Core / 001 | Derechos de distribución y componentes reutilizados |
| Stack Numera MX | Discovery del piloto / evaluación 004 | Usuarios, requisitos, riesgos y despliegue |
| Starter Numera MX | Evaluación 004, confirmación antes del piloto | Matriz de encaje, licencia, dependencias y costo |
| Herramientas externas definitivas | Evaluación 004 y adaptadores 006 | Revisión por proyecto y aprobación |
| Cuota GitHub y límites Codex | Gobernanza 004, antes de uso dependiente de cuota | Entitlement verificable por owner; si no existe acceso, dato desconocido y límite manual |
