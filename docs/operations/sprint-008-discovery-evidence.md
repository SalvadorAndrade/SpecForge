# Evidencia de discovery — Sprint 008

**Fecha:** 2026-12-04.
**Estado de trabajo:** diseño y documentación solamente.
**Autorización:** Product Owner autoriza auditoría, alternativas, threat model, propuesta de plan/criterios y uso read-only de MCP Redis. No autoriza implementación, cambios a MCP Redis, merge ni release.

## Recuperación de SpecForge

| Control | Resultado |
|---|---|
| Repositorio y cuenta | Remoto identificado como SalvadorAndrade/SpecForge; GitHub CLI autenticado como SalvadorAndrade. |
| Visibilidad | GitHub reportó repositorio PUBLIC. El framework.yaml vigente aún declara visibility private, license deferred y public_distribution_authorized false. Se registra la discrepancia y no se modifica en esta fase. |
| Sincronización | Se actualizó local main con fast-forward antes del trabajo; HEAD local y origin/main coinciden en 34c671c600529c43b682cd43e8398360d43bd1ca. |
| PRs abiertos | Ninguno al inicio del discovery. |
| Release/tag | v0.1.0 existe como prerelease con su tag y assets; no se modificó. No se autorizó ni creó v0.1.1. |
| Estado de Sprint | Sprint 007 continúa administrativamente cerrado. Roadmap indica Core 8/8 cerrado; Sprint 008 no está incluido ni autorizado para implementación. |
| Cambios locales | Se conservó un artefacto local sin seguimiento preexistente sin leerlo, alterarlo ni incorporarlo. |

## Context Engine previo

La CLI del checkout sí está disponible en .venv/bin/specforge, versión 0.1.0.

| Comando/artefacto | Resultado observado |
|---|---|
| specforge restore --json | Ejecutado; exit code 5, estado BLOCKED. El puntero y bytes del checkpoint coinciden; el checkpoint seleccionado es chk-b0dc44b54330 y su SHA-256 es b42c3daa336a7f8da8b82a2add54a2f255393bf48299bcf3a611abe2a48128aa. |
| Referencias | 15 referencias en el checkpoint; 14 coinciden y README.md difiere después de un commit remoto posterior. |
| specforge context-audit --json | Ejecutado; exit code 5, estado BLOCKED por REFERENCE_CHANGED, trabajo local no persistido, blocker registrado e handoff stale. |
| specforge handoff show hof-f311126661d3 --json | Ejecutado; exit code 6, estado BLOCKED porque la evidencia fuente README.md ya no coincide. No se consideró vigente. |
| Handoff | El registro histórico conserva allowed_operations vacío. No se usó como autorización. |

El checkpoint histórico y el handoff no se editaron. La referencia obsoleta se reemplazará por una nueva captura del trabajo de diseño en la rama de planificación. Los bloqueos de publicación/licencia y el artefacto local sin seguimiento se conservarán como hechos, no se eliminarán para forzar READY.

## Auditoría técnica ejecutada

* Inspección read-only de approvals.py, readiness.py, governance.py, approval-evidence.schema.json, pruebas de readiness, política de permisos, contratos de módulos, constitución y Context Engine.
* Verificación de que el esquema v1 fija authenticity y effective_permission a not_verified.
* Verificación de que validate_approval devuelve DECLARATION_VALID para una declaración que cumple acción, alcance, rol declarado, destino y vigencia, pero mantiene autenticidad/permisos no verificados y permission_granted false.
* Verificación de G1-APPROVAL-DECLARATIONS → NEEDS_REVIEW, G2-PREREQUISITE-G1 propagando G1, G2-OPERATION/SCOPE-AUTHORIZATION volviendo a revisar declaraciones y G2-EFFECTIVE-PERMISSION sin inspección de ACL.
* No se cambiaron los gates ni se ejecutaron pruebas de implementación.

## Investigación externa

Se consultaron fuentes primarias oficiales de OpenSSH/OpenBSD, Git y GitHub para firmas de datos, verificación de commits y eventos de revisión. Los enlaces y el alcance de esas fuentes están en [ADR 0004 propuesto](../architecture/adr/0004-approval-lifecycle-proposal.md) y [threat model](../architecture/approval-lifecycle-threat-model.md). La investigación respalda alternativas técnicas; no constituye prueba de una identidad, configuración o permiso real.

## Caso MCP Redis

* Los registros de MCP Redis reportan G0 READY, G1 NEEDS_REVIEW y G2 BLOCKED; no se volvieron a ejecutar.
* GitHub reportó que el repositorio MCP Redis público no tiene contenido/ramas remotas al momento de la consulta.
* El checkout local preexistente se mantuvo read-only; no se publicaron código, commits, evidencias de detalle, rutas o material sin seguimiento.
* La migración propuesta está en [MCP Redis: discovery](sprint-008-mcp-redis-discovery.md).

## Artefactos preparados

* [Diseño del ciclo de aprobación](../architecture/approval-lifecycle-design.md).
* [Threat model de aprobación](../architecture/approval-lifecycle-threat-model.md).
* [ADR 0004 propuesto](../architecture/adr/0004-approval-lifecycle-proposal.md).
* [Plan propuesto del Sprint 008](../planning/sprints/sprint-008.md).
* [Caso MCP Redis](sprint-008-mcp-redis-discovery.md).

Todos son documentos de propuesta. No alteran DC-001..DC-044, el catálogo de aceptación, framework.yaml, roadmap, G0-G5, código funcional, release v0.1.0 ni MCP Redis.

## Pendientes y siguiente actividad

1. Revisión arquitectónica independiente del diagnóstico, trust boundary, alternativa recomendada, threat model, contrato v2, resolución G1/G2 y alcance/pesos.
2. Aclarar en una tarea separada la discrepancia entre visibilidad PUBLIC observada en GitHub y framework/license records que todavía indican PRIVATE/deferred. No forma parte del diseño de Sprint 008.
3. Si el diseño se acepta, obtener autorización formal del Product Owner para implementación, con tareas, pesos, criterios, presupuesto y límites aprobados.
4. Solo entonces preparar una evaluación MCP Redis en modo de solo lectura con evidencia de aprobación y permiso realmente disponible.

Presupuesto adicional consumido: USD 0. No se ejecutó la suite de unittest ni se modificó código funcional.

## Actualización de gobernanza — 2026-12-05

La discrepancia registrada arriba se resolvió por nueva autorización del Product Owner: DC-045 establece MIT para el código propio de SpecForge y autoriza distribución pública dentro del alcance descrito en el registro de autorización Sprint 008. `framework.yaml` refleja la visibilidad pública observada, la licencia MIT y `public_distribution_authorized: true`. Se conserva DC-012 como decisión histórica y no se cambian DC-001..DC-044.

La autorización cubre reconciliación documental, persistencia mediante Context Engine, publicación de `feature/sprint-008-approval-lifecycle` y creación de Draft PR hacia `main`. No cubre merge, v0.1.1, MCP Redis, Numera MX, Sprint 009, Advanced ni gasto adicional. Los hallazgos históricos del audit de privacidad/seguridad siguen abiertos. No se repitieron las 322 pruebas previamente ejecutadas porque el cambio autorizado en esta reconciliación es documental y de metadatos/licencia, no del motor funcional; el historial de validación no se presenta como nueva ejecución.
