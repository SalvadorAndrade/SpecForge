# Roadmap oficial

Secuencia aprobada por [DC-010](../architecture/adr/0001-approved-baseline.md), con las decisiones posteriores [DC-011..DC-044](../architecture/adr/0001-approved-baseline.md). Sprint 000 y Sprint 001 están cerrados; PR #2 está integrado. Sprint 002 quedó cerrado tras el squash merge autorizado del PR #3 (`5d2100105e3fff935790dcfd3863bad411372e87`) y la verificación de continuidad en `main`. Sprint 003 quedó cerrado tras la aceptación arquitectónica ponderada del 95% para CA-003-01..09 antes del merge, el cumplimiento posterior de CA-003-10 mediante continuidad y cierre efectivo del 100% de sus criterios, el squash merge autorizado del PR #4 (`287f31a50fa88c4528dbc979af2bfb292fa062e1`) y la validación posterior en `main`; consulte el [plan Sprint 003](sprints/sprint-003.md) y la [evidencia de cierre](../operations/sprint-003-delivery-evidence.md). Sprint 004 quedó cerrado tras la aceptación arquitectónica pre-merge del 95% para CA-004-01..09, la validación de CA-004-10, el squash merge autorizado del PR #5 (`47de961f034197e91595b2b67491979d80b3185a`) y la recuperación verificada desde `main`; consulte [Sprint 004](sprints/sprint-004.md) y su [evidencia de cierre](../operations/sprint-004-delivery-evidence.md). El PR #6 de Sprint 005 se squash-mergeó en `main` como `6ffe2f2dd58c0a3009d5af6207588db1efb72c0c`; el arquitecto aceptó CA-005-01..09 al 95% antes del merge y la continuidad post-merge satisface CA-005-10, completando 100% de aceptación para el alcance Core. El cierre es administrativo: el Sprint Engine deriva `stale` después del squash y el G3 real permanece `BLOCKED`; AC-005 está parcialmente satisfecho y el progreso global real es `UNKNOWN` sin baseline aprobada. Consulte [Sprint 005](sprints/sprint-005.md) y la [evidencia](../operations/sprint-005-delivery-evidence.md). Sprint 006 quedó `CLOSED` administrativamente tras el squash merge autorizado del PR #7 (`4851cc50d8a28075fe9e24aa1de5ad6ef629ece8`). El arquitecto aceptó CA-006-01..09 al 95% antes del merge y la continuidad post-squash satisface CA-006-10, completando 100% del alcance Core ajustado. El PO reporta la aceptación independiente final; esta recuperación recalculó checkpoint, referencias y handoff. El timeline de PR #7 consultado no contiene reseña formal, por lo que ese dictamen permanece PO-reportado. No se declara G3 real `READY`. Se preservan AC-002 con limitaciones, AC-003 parcial y las fases Claude A-receiver/B `DEFERRED_UNAVAILABLE`. La readiness global permanece bloqueada y el progreso global `UNKNOWN`. Sprint 007 quedó CLOSED administrativamente el 2026-11-30 tras el squash merge autorizado del PR #8 y la validación de continuidad post-merge. El cierre no afirma G3 READY ni una nueva aceptación arquitectónica independiente de H007-10; readiness global sigue BLOCKED y progreso global UNKNOWN. Véanse su [plan](sprints/sprint-007.md), [evidencia de entrega](../operations/sprint-007-delivery-evidence.md) y [evidencia de cierre](../operations/sprint-007-closure-evidence.md). La evidencia de Sprint 002 está en su [addendum de entrega](../operations/sprint-002-delivery-evidence.md), [checkpoint](../operations/checkpoint.md) y [plan](sprints/sprint-002.md).

## SpecForge Core

**Avance del roadmap Core:** 8 de 8 sprints cerrados (100% por cantidad de sprints; no representa esfuerzo ponderado). El hito de cierre de Sprint 007 no equivale a progreso ponderado global ni finaliza Core v0.1.0.

| Sprint | Alcance |
|---|---|
| 000 | Research & Benchmarking — cerrado; PR #1 integrado |
| 001 | [Constitución y arquitectura — cerrado; PR #2 integrado](sprints/sprint-001.md) |
| 002 | Contexto y continuidad — cerrado tras squash merge autorizado y validación de continuidad |
| 003 | [Discovery y Readiness Gate — cerrado tras squash merge autorizado y continuidad verificada](sprints/sprint-003.md) |
| 004 | [Stack, deployment, starters y gobernanza de costos — cerrado; CA-004-01..10 aceptados, 100% después de continuidad post-merge](sprints/sprint-004.md) |
| 005 | [Specs, sprints y progreso — cerrado administrativamente; aceptación Core 100% tras continuidad post-merge](sprints/sprint-005.md) |
| 006 | [Adaptadores, skills y compatibilidad empírica — `CLOSED` administrativamente; alcance ajustado aceptado al 100% tras continuidad post-squash](sprints/sprint-006.md) |
| 007 | [Bootstrap de proyectos independientes — cerrado administrativamente tras PR #8 y continuidad post-merge](sprints/sprint-007.md) |

## Trabajo de mantenimiento autorizado después de v0.1.0

El Product Owner autorizó Sprint 008 el 2026-12-04 para Approval Lifecycle & Gate Resolution; el sprint está `ACTIVE` en `feature/sprint-008-approval-lifecycle`. Sus tareas y criterios son los del [plan S008](sprints/sprint-008.md). Este esfuerzo correctivo posterior a la primera release no reabre los cierres 000–007 ni altera la métrica histórica Core de 8/8 sprints. v0.1.0, el tag y sus artefactos permanecen intactos; v0.1.1 no está autorizado para publicar. Hay una [propuesta de Sprint 009](proposals/sprint-009-multisprint-lifecycle-traceability.md), todavía sin plan aprobado, pesos, rama ni autorización de implementación. La readiness global permanece `BLOCKED` y el progreso global `UNKNOWN`.

## Propuestas de backlog no autorizadas

| Candidato | Estado | Referencia y límite |
|---|---|---|
| Sprint 009 — Multi-Sprint Lifecycle & Traceability Fix | Propuesta para revisión; no es un sprint activo ni autoriza implementación. | [Propuesta S009](proposals/sprint-009-multisprint-lifecycle-traceability.md); pesos y criterios oficiales pendientes de aprobación del Product Owner y revisión arquitectónica. |
| FEAT-001 — Fast-Track Governance | Iniciativa candidata para evaluar posteriormente como posible alcance de Sprint 010; no está planificada ni autorizada. | [Propuesta FEAT-001](proposals/feat-001-fast-track-governance.md); controles obligatorios y aceptación independiente se conservan. |

Hito posterior al Sprint 007: primera release privada y pre-alpha de SpecForge Core v0.1.0, sujeta a verificación independiente de la evidencia publicada. Numera MX es una actividad posterior y requiere autorización expresa separada; esta release no inicializa el piloto ni habilita Sprint 008/Advanced.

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

El cierre autorizado de Sprint 006 se ejecutó el 2026-11-29 mediante squash merge del PR #7. La aceptación arquitectónica previa fue 95% (CA-006-01..09); tras la validación de continuidad sintética y post-merge, CA-006-10 queda satisfecha y el alcance ajustado alcanza 100%. La revisión arquitectónica previa fue estática/criptográfica y no ejecutó la suite de 249 pruebas; estas fueron ejecutadas por el implementador antes del merge. Roadmap Core: 7 de 8 sprints cerrados, 87.5% únicamente por cantidad de sprints, no por esfuerzo ponderado. El progreso global real sigue `UNKNOWN` sin baseline aprobada. Test C fue reportado favorable y AC-002 aceptado para su alcance funcional con limitaciones; Test D Codex→Codex fue aceptado para continuidad entre sesiones, sin demostrar paridad Codex/Claude. Test A-receiver y Test B permanecen `DEFERRED_UNAVAILABLE`; AC-003 sigue parcial. Al momento del cierre de Sprint 006, Sprint 007 estaba `NOT_STARTED` y sin autorización. La posterior instrucción explícita del PO lo autorizó y activó en `feature/sprint-007-bootstrap-engine`; su aceptación permanece pendiente.
