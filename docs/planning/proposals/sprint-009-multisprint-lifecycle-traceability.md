# Propuesta de Sprint 009 — Multi-Sprint Lifecycle & Traceability Fix

**Estado:** propuesta de backlog; no aprobada ni autorizada para implementación.
**Relación con Sprint 008:** iniciativa posterior e independiente. Sprint 008 permanece `ACTIVE` en `feature/sprint-008-approval-lifecycle` y conserva su alcance y criterios aprobados.
**Presupuesto:** por determinar; no se solicita gasto adicional.
**Pesos y criterios oficiales:** pendientes de aprobación del Product Owner y revisión arquitectónica. Los identificadores `P-AC-S009-*` de este documento son etiquetas de propuesta, no criterios canónicos.

## Objetivo propuesto

Corregir y validar el ciclo de vida de transiciones cuando un proyecto mantiene varios sprints y permitir que una tarea esté cubierta por varias especificaciones vinculadas a revisiones exactas. Preservar el historial global, la integridad de trazabilidad, compatibilidad histórica, controles G3 y protección contra concurrencia y replay.

## Evidencia y procedencia

| Hallazgo | Estado de la evidencia | Referencia |
|---|---|---|
| DEF-001 — Transiciones multi-sprint | ChatGPT reportó inspección independiente de PipelineForge PR #1 en HEAD `7019c8ff2ee4d94eeaa7de65fabd05a0856839af` y una reproducción `PREVIEW_VALID` seguida de `STALE` al aplicar S001 con eventos históricos S000. Este agente confirmó estáticamente en la fuente etiquetada `v0.1.0` que la fase de aplicación de `preview_transition(..., apply=True)` carga los JSON de `.specforge/records/transitions` y compara el conjunto global con los eventos recibidos. La reproducción ejecutable no se repitió aquí. | `src/specforge/sprint_engine.py`, `preview_transition`; origen de la reproducción: PipelineForge PR #1 / HEAD indicado por el arquitecto. El URL canónico del PR no estaba incluido en el contexto entregado. |
| DEF-002 — Cobertura multi-especificación | Confirmación estática de este agente: el contrato `sprint-plan` permite un array de `specification_refs`; `requirements-specifications` permite múltiples especificaciones. `audit_traceability` exige hoy que cada especificación vinculada cubra individualmente todos los requisitos y criterios de la tarea. El contrato no declara que cada especificación deba ser autosuficiente. No se ejecutaron pruebas. | `src/specforge/spec_engine.py`, `audit_traceability`; `src/specforge/schemas/sprint-plan.schema.json`; `src/specforge/schemas/requirements-specifications.schema.json`. |

La observación de PipelineForge permanece reportada por el arquitecto; la inspección estática del código de SpecForge está verificada en este registro. No se inspeccionó ni modificó PipelineForge. El tag `v0.1.0`, sus archivos y registros históricos permanecen intactos.

## DEF-001 — Resolver historial por proyecto, sprint y entidad

**Prioridad comunicada:** P0, propuesta; no es una severidad aprobada.

### Causa confirmada estáticamente

El store de transiciones es global al proyecto. La aplicación relee todos los JSON del directorio y compara los mapas globales de `event_id` contra la lista que recibió el preview. Si el bundle evaluado contiene solo el historial de S001, eventos canónicos válidos de S000 hacen que los mapas difieran y la operación quede `STALE`. Esto explica la reproducción reportada, pero no sustituye una reproducción ejecutable propia.

El schema v1 permite omitir `sprint_id`. El replay acepta eventos históricos sin esa propiedad en ciertos casos; filtrarlos sin validación podría esconder registros ambiguos, malformados o conflictos de identidad.

### Dirección mínima propuesta

1. Mantener un único historial global append-only y cargarlo completamente para auditoría. Validar todos los archivos, formatos, schema version, identidad de proyecto, nombres/IDs, unicidad global de `event_id` y cualquier conflicto antes de resolver el scope. Un registro inválido no se elimina del conjunto mediante un filtro de sprint.
2. Resolver un historial efectivo para el proyecto, plan/sprint y entidad examinados. Eventos v1 con `sprint_id` explícito se asignan conforme a esa identidad. Un evento v1 sin `sprint_id` solo puede asociarse si los planes/scope canónicos disponibles permiten determinar un único sprint para ese proyecto, entidad y revisión; si el ID se reutilizó o falta información, queda ambiguo y bloquea o requiere revisión. No se reescriben eventos históricos.
3. Reutilizar exactamente el mismo resolver para preview, replay y apply. El preview conserva la instantánea/global fingerprint suficiente para detectar IDs duplicados o cambios; dentro del lock, apply revalida el historial global y compara de nuevo el historial relevante. Un cambio relevante o una colisión produce `STALE`/`BLOCKED`; un evento válido, no relacionado y de otra entidad/sprint no vuelve obsoleto el preview solo por pertenecer al store global.
4. Conservar secuencias, estados previos, plan/scope revision, tiempo, aprobación y precondiciones semánticas. Eventos del mismo proyecto con IDs o entidades ambiguas no se descartan para obtener un resultado favorable.
5. No ajustar `G3` para cerrar tareas. G3 continúa evaluando el alcance aprobado del sprint activo y sus criterios aplicables.

### Criterios y pruebas propuestas

| Etiqueta propuesta | Criterio de aceptación candidato | Regresiones focalizadas candidatas |
|---|---|---|
| P-AC-S009-01 | El replay y la aplicación derivan el estado del sprint objetivo usando historia aplicable, sin ignorar fallas del historial global. Eventos válidos de un sprint anterior no causan `STALE` por sí solos. | Repositorio temporal con S000 aceptado y S001 activo: preview y apply de transición válida S001; verificar ambas transiciones y replay posterior. |
| P-AC-S009-02 | Se conservan unicidad global de `event_id`, identidad de proyecto, estado previo, secuencia, alcance y protección contra replay. Entradas globales inválidas o conflictivas nunca desaparecen mediante filtrado. | JSON malformado, schema inválido, IDs duplicados entre sprints, repo/proyecto discordante, evento de otra entidad con colisión, repetición de evento ya aplicado. |
| P-AC-S009-03 | Preview y apply comparten el mismo resolver y precondiciones. Bajo lock, cambios relevantes invalidan el preview; cambios válidos ajenos no lo invalidan solo por estar en el directorio global. | Inyección determinista de append/cambio relevante entre preview y lock; append de evento de entidad distinta en otro sprint; verificar `STALE` solo en el primero y detección global de colisiones en ambos. |
| P-AC-S009-04 | Eventos históricos v1 con `sprint_id` ausente siguen siendo legibles y reproducibles cuando su pertenencia es única; la ambigüedad se expone y no se autoasigna. El historial permanece inmutable. | Eventos v1 sin `sprint_id` con entidad única; ID de tarea reutilizado en dos sprints; evento antiguo sin identidad suficiente; confirmar no migración ni edición de bytes. |
| P-AC-S009-05 | Una tarea puede estar cubierta por la unión de varias referencias exactas de especificación cuando esa unión contiene todos sus requisitos y criterios. Se preservan referencias válidas, proyecto, revisión exacta, criterios obligatorios, métodos de validación, tests, evidencia y review. | Dos specs que cubren partes complementarias pasan; cobertura incompleta en la unión falla; revisión obsoleta/inexistente/duplicada/otro proyecto falla; método incompatible, test o evidencia inconsistente sigue fallando. |
| P-AC-S009-06 | Una fixture multi-sprint conserva G3 final-close para el sprint objetivo y no acepta por porcentaje redondeado ni por eventos de otro sprint. | S000 histórico y S001 candidato a cierre con una obligación pendiente, luego con todas las condiciones presentes; confirmar que solo la evaluación canónica de S001 determina G3. |
| P-AC-S009-07 | La reproducción externa se contrasta con el caso PipelineForge identificado y el resultado distingue ejecución, reporte y verificación independiente. | Reproducir el caso a partir de fixture sintético primero; repetir en PipelineForge solo con autorización del propietario de ese proyecto. No modificar PipelineForge. |

Estas pruebas serían nuevas y proporcionales a los defectos; no son resultados ejecutados ni objetivos de cobertura. La compatibilidad de la semántica de unión debe revisarse antes de asignar el criterio oficial: el schema permite múltiples specs, pero el validador actual tiene una semántica más estricta.

## Paquetes de trabajo candidatos

1. **Resolución de identidad e historial multi-sprint:** audit global, selección efectiva y compatibilidad v1.
2. **Consistencia de preview/apply:** instantánea relevante, concurrencia bajo lock e idempotencia.
3. **Cobertura agregada de especificaciones:** unión de requisitos/criterios sobre revisiones exactas, con cadena de tests/evidencia intacta.
4. **Fixtures y validación de cierre:** regressiones adversariales multi-sprint, trazabilidad y G3, junto con el caso PipelineForge sujeto a autorización.

No se asignan IDs oficiales, pesos, fechas o responsables hasta recibir aprobación del sprint. No se inicia código, rama ni trabajo de Sprint 009 por esta propuesta.

## Casos empíricos propuestos

- **MCP Redis:** permanece el caso separado de Approval Lifecycle y continuidad en Sprint 008. No se recalculan sus gates ni se modifica su repositorio.
- **PipelineForge:** caso candidato para contrastar transiciones multi-sprint, cobertura de especificaciones y cierre G3. La referencia de PR #1/HEAD indicada es evidencia reportada; cualquier acceso/escritura futura requiere autorización propia. El alcance mínimo debería usar un fixture aislado y no depender de cambios en PipelineForge.
- **MCP PostgreSQL:** candidato futuro para observar eficiencia operativa de FEAT-001; no se inspecciona ni modifica en esta propuesta.

## Límites y decisiones pendientes

- No asignar una nueva DC ni alterar DC-001..DC-045.
- Sprint 008 conserva sus tareas, criterios y autorización. Esta propuesta no habilita trabajo en paralelo dentro de ese sprint.
- El Product Owner debe aprobar S009 y pesos; el arquitecto debe aceptar la semántica de identidad v1, aislamiento por sprint, concurrencia y unión multi-spec.
- La reproducción de PipelineForge permanece **reportada** hasta que un actor autorizado la ejecute y preserve la salida reproducible.
- No modificar registros históricos, `v0.1.0`, tags, MCP Redis ni PipelineForge.
