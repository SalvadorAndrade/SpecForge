# Roadmap oficial

Secuencia aprobada por [DC-010](../architecture/adr/0001-approved-baseline.md), con las decisiones posteriores [DC-011..DC-036](../architecture/adr/0001-approved-baseline.md). Sprint 000 y Sprint 001 están cerrados; PR #2 está integrado. Sprint 002 quedó cerrado tras el squash merge autorizado del PR #3 (`5d2100105e3fff935790dcfd3863bad411372e87`) y la verificación de continuidad en `main`. Sprint 003 quedó cerrado tras la aceptación arquitectónica ponderada del 95% para CA-003-01..09 antes del merge, el cumplimiento posterior de CA-003-10 mediante continuidad y cierre efectivo del 100% de sus criterios, el squash merge autorizado del PR #4 (`287f31a50fa88c4528dbc979af2bfb292fa062e1`) y la validación posterior en `main`; consulte el [plan Sprint 003](sprints/sprint-003.md) y la [evidencia de cierre](../operations/sprint-003-delivery-evidence.md). Sprint 004 quedó cerrado tras la aceptación arquitectónica pre-merge del 95% para CA-004-01..09, la validación de CA-004-10, el squash merge autorizado del PR #5 (`47de961f034197e91595b2b67491979d80b3185a`) y la recuperación verificada desde `main`; consulte [Sprint 004](sprints/sprint-004.md) y su [evidencia de cierre](../operations/sprint-004-delivery-evidence.md). El PR #6 de Sprint 005 se squash-mergeó en `main` como `6ffe2f2dd58c0a3009d5af6207588db1efb72c0c`; el arquitecto aceptó CA-005-01..09 al 95% antes del merge y la continuidad post-merge satisface CA-005-10, completando 100% de aceptación para el alcance Core. El cierre es administrativo: el Sprint Engine deriva `stale` después del squash y el G3 real permanece `BLOCKED`; AC-005 está parcialmente satisfecho y el progreso global real es `UNKNOWN` sin baseline aprobada. Consulte [Sprint 005](sprints/sprint-005.md) y la [evidencia](../operations/sprint-005-delivery-evidence.md). Sprint 006 está `ACTIVE` y en proceso de cierre autorizado: el arquitecto acepta H006-01..04 y CA-006-01..09 al 95% sobre el HEAD auditado; CA-006-10 permanece pendiente de continuidad posterior al squash. El Product Owner autorizó cierre y squash merge condicionado a las validaciones finales; esta autorización no equivale a cierre efectivo. La readiness manual es `READY_WITH_LIMITATIONS` y no altera la readiness global bloqueada. Sprint 007 sigue `NOT_STARTED`, no planificado ni autorizado. La evidencia de Sprint 002 está en su [addendum de entrega](../operations/sprint-002-delivery-evidence.md), [checkpoint](../operations/checkpoint.md) y [plan](sprints/sprint-002.md).

## SpecForge Core

| Sprint | Alcance |
|---|---|
| 000 | Research & Benchmarking — cerrado; PR #1 integrado |
| 001 | [Constitución y arquitectura — cerrado; PR #2 integrado](sprints/sprint-001.md) |
| 002 | Contexto y continuidad — cerrado tras squash merge autorizado y validación de continuidad |
| 003 | [Discovery y Readiness Gate — cerrado tras squash merge autorizado y continuidad verificada](sprints/sprint-003.md) |
| 004 | [Stack, deployment, starters y gobernanza de costos — cerrado; CA-004-01..10 aceptados, 100% después de continuidad post-merge](sprints/sprint-004.md) |
| 005 | [Specs, sprints y progreso — cerrado administrativamente; aceptación Core 100% tras continuidad post-merge](sprints/sprint-005.md) |
| 006 | [Adaptadores, skills y compatibilidad empírica — `ACTIVE`; 95% aceptado antes del merge, CA-006-10 condicionado al cierre](sprints/sprint-006.md) |
| 007 | Bootstrap de proyectos independientes |

Hito posterior al Sprint 007: SpecForge Core v0.1.0 e inicialización de Numera MX. Requiere evidencia de aceptación y autorización; no es compromiso de fecha. Core debe rechazar sobrescrituras accidentales de archivos personalizados desde bootstrap.

## SpecForge Advanced

Actualizaciones no destructivas; automatización de CI/CD; auditoría avanzada de drift; hooks automatizados; status line personalizada; orquestación multiagente; loops autónomos; memoria vectorial opcional; MCP propio opcional; dashboard web opcional. Sin fechas ni sprints asignados hasta contar con evidencia del piloto.

Backlog Advanced no bloqueante identificado durante la revisión de continuidad de Sprint 005: evaluar atestación de identidad independiente basada en capacidades efectivas del host; mejores herramientas de inspección de historiales largos de transiciones y cierres; y detección semántica de drift más allá de referencias y digests exactos. No se asignan a Sprint 006 ni se consideran requisitos de este candidato de cierre.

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

El PO autorizó explícitamente el cierre y squash merge de Sprint 006 sujeto a las validaciones de continuidad. El arquitecto acepta H006-01..04 y CA-006-01..09 al 95%; la revisión fue estática y criptográfica, sin ejecutar las 249 pruebas ni inspeccionar el árbol local. CA-006-10 depende de la prueba sintética previa y la continuidad post-merge. Test C fue reportado favorable y AC-002 aceptado para su alcance funcional con limitaciones; Test D Codex→Codex fue aceptado para continuidad entre sesiones tras inspección documental, sin demostrar paridad Codex/Claude. Test A-receiver y Test B permanecen `DEFERRED_UNAVAILABLE`; AC-003 sigue parcial. Esta autorización no permite iniciar Sprint 007; la readiness global continúa bloqueada.
