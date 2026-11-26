# Arquitectura lógica de SpecForge Core — propuesta S001-02

Estado: propuesta pendiente de revisión. Describe responsabilidades lógicas, no módulos ejecutables ni servicios. Base: [DC](adr/0001-approved-baseline.md), [constitución propuesta](../../core/constitution.md), [roadmap](../planning/roadmap.md).

| Capacidad | Responsabilidad | Entradas → artefactos | Fase |
|---|---|---|---|
| Discovery | Objetivo, usuarios, requisitos, restricciones, incógnitas | Entrevista → brief | 003 |
| Readiness | Revisar evidencia/bloqueos; frenar coding sin gate | Brief/manifest → resultado y causas | 003 |
| Stack Advisor | Comparar stacks según requisitos y operación | Requisitos → recomendación/ADR | 004 |
| Deployment Advisor | Comparar local, self-hosted, hosted | Requisitos/costos → recomendación | 004 |
| Starter Advisor | Fit, origen, licencia, dependencias | Stack/necesidades → candidato/risks | 004 |
| CI/CD Governance | Estimar checks y gasto proporcionados | Riesgo/budget → plan, sin workflow automático | 004 |
| AI Resource Governance | Limitar modelo/contexto/retries/costo y checkpoint | Tarea/riesgo/budget → uso autorizado | Transversal |
| Spec Engine | Relacionar requisitos, criterios y cambio | Brief/ADR → specs | 005 |
| Sprint Engine | Tareas limitadas, aceptación y checkpoints | Specs → plan/estado | 005 |
| Context Manager | Persistir/restaurar checkpoint y handoff Git | Docs/commit → checkpoint/handoff | 002 |
| Progress Tracker | Calcular desde tareas aceptadas/evidencia | Sprint/evidence → reporte | 005 |
| Skills Registry | Filtrar skills por proyecto/agente/policy | Requisitos/registry → recomendaciones | 006 |
| MCP Registry | Catálogo de servidores, scopes, approval | Necesidad/candidatos → selección inactiva | 006 |
| Agent Adapters | Mapear instrucciones neutras a superficies | Workflow → config/salida específica | 006 |
| Bootstrap | Crear repo independiente sin colisiones | Manifest/readiness → plan/archivos | 007 |

Mantenerlos inicialmente en una aplicación/runtime local; no dividir servicios sin medición. Advisors producen recomendación/evidencia, no mutan fuente. Readiness evalúa outputs pero no escoge por el usuario. Context persiste estados aceptados; Progress lee evidencia pero no acepta.

Flujo: owner → Discovery → advisors → project manifest + ADR → Readiness. Si bloqueado, vuelve a owner; si listo y aprobado, Spec/Sprint → adapter ejecuta tarea acotada → reviewer acepta evidencia → Git checkpoint/handoff → reporte de progreso. Skills/MCP dan información opcional revisada, son input no confiable. Fuente de verdad: archivos Git versionados, manifest y evidencia aceptada. Chat, logs, status line, cachés e índices semánticos son derivados. Output del modelo es propuesta; aprobación controla scope, gasto, escrituras externas y aceptación semántica.

Límites de confianza: 1) input/approval PO explícito; 2) skill/MCP/starter/scripts/dependencias terceros no confiables, fijar provenance y mínimo permiso; 3) agente no aprueba su propia evidencia; 4) bootstrap resuelve paths bajo raíz autorizada y rechaza symlink escapes/collisions antes de cambios atómicos; 5) políticas documentales separadas de controles de filesystem/host/GitHub.

Advanced: loops/orquestación, drift avanzado, hooks/CI automáticos, memoria remota/vector, MCP propio y dashboard según [roadmap](../planning/roadmap.md). CA: [plan Sprint 001](../planning/sprints/sprint-001.md).


Detailed draft contracts: [manifest](project-manifest.md), [module operations](module-contracts.md), [project layout and write safety](project-structure.md), [states and permissions](state-and-permissions.md), [validation strategy](../quality/validation-strategy.md), and [runtime](adr/0002-runtime-proposal.md)/[license](adr/0003-license-proposal.md) proposals.
