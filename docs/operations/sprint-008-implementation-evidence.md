# Sprint 008 — evidencia de implementación

- **Estado:** implementación local preparada para revisión arquitectónica independiente.
- **Sprint:** ACTIVE; no merge, release v0.1.1, cierre o Sprint 009.
- **Alcance:** S008-01..06 y CA-008-01..08; pesos originales conservados.
- **Presupuesto adicional:** USD 0.

> Reconciliación posterior de CACCP híbrido, adapters, assurance proporcional pendiente y ruta MCP Redis no ejecutada: [Sprint 008 governance reconciliation](sprint-008-governance-reconciliation.md).

## Preflight y publicación

* CACCP aplicado; la rama de planificación planning/sprint-008-approval-lifecycle y HEAD revisado c86b1bc0f0c98323ade575cbbfa8c34dca307c17 se verificaron antes de crear la rama de implementación.
* git fetch origin --prune y git pull --ff-only ejecutados. Resultado del pull: Already up to date.
* Identidad GitHub observada: SalvadorAndrade. Durante la captura de implementación GitHub reportó SalvadorAndrade/SpecForge como PUBLIC mientras framework.yaml aún declaraba visibilidad private, licencia diferida y distribución pública no autorizada. Esa discrepancia histórica se resolvió posteriormente por DC-045 y la autorización del Product Owner del 2026-12-05; véase la actualización de distribución al final.
* En la captura de implementación, feature/sprint-008-approval-lifecycle no existía en origin y no tenía PR; no se publicó en esa fase. La autorización posterior está documentada en la actualización de distribución al final.
* El checkout principal conserva su archivo local sin seguimiento preexistente; la implementación se aisló en un worktree temporal y ese archivo no fue leído, cambiado, movido ni incluido.

## Matriz de tareas

| Tarea | Peso | Evidencia preparada | Limitación |
|---|---:|---|---|
| S008-01 — Contratos y confianza | 15% | Schemas v2 de aprobación, política de confianza, solicitudes y resultados; schemas de permiso y digest. Se conserva el schema v1. | La política real del host y la firma del Product Owner no se configuraron. |
| S008-02 — Verificador | 20% | OpenSSH detached signature con namespace dedicado, principal/rol contra trust policy, vigencia y revocación/KRL. Setup reproducible documentado. | Confianza positiva únicamente sintética; la frontera efectiva depende del host. |
| S008-03 — Scope/replay | 15% | Digest estable de proyecto/repositorio, ejecutor, scope, operación, destino, presupuesto y restricciones; branch actual, tarea/sprint, rol y uso sensible se revalidan. HEAD rutinario no se incluye. | No existe prevención global de replay en clones/offline ni ledger monotónico externo. |
| S008-04 — Permiso efectivo | 15% | Observación read-only local por ruta y GitHub por cuenta/rol/endpoints disponibles; salidas ligadas a proyecto/repositorio, recurso, operación y frescura. | POSIX/os.access no inspecciona MAC/ACL completa; GitHub no demuestra scopes de token ni permiso futuro sobre rama. |
| S008-05 — Resolución G1/G2 | 20% | G1 solo pasa con todos los approvals dependientes verificados. G2 revalida alcance y exige permiso local observado; denegación bloquea y desconocido queda NEEDS_REVIEW. G0/G3 preservados y G4/G5 no implementados. | Un resultado READY de gate no autoriza ni ejecuta; positivo G1/G2 sintético usa trust boundary simulado. |
| S008-06 — CLI, compatibilidad, caso y documentación | 15% | approval digest/verify, permission inspect, flags de readiness evaluate; guía de confianza, readiness, evaluación MCP Redis y README bilingüe. | MCP Redis no fue re-evaluado en su checkout; se conserva como lectura documental y los estados reales permanecen reportados. |

## Criterios CA-008

La tabla registra la evidencia entregada para revisión, no aceptación propia del sprint.

| Criterio | Evidencia y resultado del implementador | Estado de aceptación |
|---|---|---|
| CA-008-01 | Contratos versionados; registro v1 continúa sin elevar autenticidad. | Pendiente de revisión independiente. |
| CA-008-02 | Pruebas sintéticas de firma correcta/incorrecta, namespace, principal desconocido/revocado, KRL y confianza ausente/no protegida. | Pendiente; la clave de prueba no es del Product Owner. |
| CA-008-03 | Pruebas de expiración, proyecto/repositorio, rama, tarea, operación, ejecutor y presupuesto; commits rutinarios preservan el scope. | Pendiente de revisión independiente. |
| CA-008-04 | Observación filesystem/GitHub; permiso admin/push no implica autorización efectiva; repositorio vacío queda UNKNOWN. | Pendiente de revisión independiente. |
| CA-008-05 | G1 sintético usa validate_manifest y firma OpenSSH real con política de host sustituida por fixture revisado; v1 conserva NEEDS_REVIEW. | Evidencia sintética; aceptación pendiente. |
| CA-008-06 | G2 sintético atraviesa G1 real, verificación v2 y permiso local de fixture; sin observación de permiso, G2 queda NEEDS_REVIEW. authorization_granted=false. | Evidencia sintética; aceptación pendiente. |
| CA-008-07 | El Review Engine y sus controles de independencia existentes no se reescribieron; la suite anterior permanece incluida. No se crearon revisiones ni aceptaciones reales. | Pendiente de revisión independiente. |
| CA-008-08 | Se documentó qué evidencia puede resolver el motor y qué requiere al PO/ejecutor. No se cambió ni publicó MCP Redis y no se fabricó estado. | Evaluación real posterior pendiente; no se presenta como PASS. |

## G1/G2 y confianza

* **Ejecutado:** fixtures sintéticos muestran G1 READY con aprobación v2 verificada bajo una frontera de confianza host-revisada simulada.
* **Ejecutado:** fixture sintético muestra G2 READY con G1, scope y permiso local de ruta presentes; el mismo caso sin solicitud de permiso produce NEEDS_REVIEW.
* **Ejecutado:** G2 local solo consume la observación de la raíz del proyecto (`.`); una ruta distinta falla. Para GitHub, el recurso debe corresponder al remoto del repositorio evaluado; un repositorio distinto falla. `deploy` permanece NEEDS_REVIEW porque no existe adaptador del proveedor de despliegue, aunque una observación sintética simulase permiso.
* **Ejecutado:** GitHub ausente produce UNKNOWN; cuenta/rol general sin permiso específico de escritura produce NEEDS_REVIEW; un HTTP 404 de repositorio queda UNKNOWN y no se interpreta como permiso de creación.
* **Verificado:** todos los reportes conservan authorization_granted: false y permission_granted: false.
* **Pendiente:** configuración persistente del trust store por un administrador del host y aprobación firmada por la clave real del Product Owner. Sin esa frontera, la evaluación real permanece NEEDS_REVIEW.

## Validación ejecutada en la revisión final local

* **Suite completa final, ejecutada:** `PYTHONPATH=src <Python del entorno verificado existente> -m unittest discover -s tests` — 322 pruebas, 0 fallos, 0 omitidas; 582.370 s. Python 3.12.13 y los paquetes validator ya presentes en el entorno verificado; no se instalaron paquetes. Una ejecución previa encontró una regresión textual en G1; se restauró la frase contractual sin cambiar la condición del gate y la suite completa se repitió con éxito.
* **Regresiones nuevas:** 22 métodos de `tests/test_approval_engine.py`; cubren firma OpenSSH, namespace, clave desconocida/revocada/KRL, expiración, proyecto/repositorio/rama/tarea/operación/ejecutor/presupuesto, una firma de scope reutilizada para `sprint.approve` y trabajo rutinario tras commit, compatibilidad v1 en G1, G1 con starter explícito `none`, G2 con fixtures sintéticos, límites de ruta/remoto, operaciones desconocidas, salida JSON del CLI, denegación, repositorio GitHub vacío y esquemas. También pasaron la regresión previa específica de G1 para `starter: none` y los 22 métodos focalizados: 23 en conjunto.
* **Ejecutado:** `compileall` de `src` y `tests`; meta-validación Draft 2020-12 de los 50 esquemas instalados; `--help` para `approval verify`, `permission inspect` y `readiness evaluate` y confirmación de sus flags; 90 enlaces locales en 14 archivos Markdown cambiados (0 rotos); `git diff --check`; escaneo acotado de 28 archivos cambiados para secretos de alta confianza y rutas personales (0 hallazgos).
* **Limitación:** estas pruebas usan datos y claves sintéticos. El READY de G1/G2 pertenece exclusivamente a fixtures bajo una política de confianza del host sustituida explícitamente en la prueba; no es un resultado READY del repositorio SpecForge ni de MCP Redis.

## Caso MCP Redis

El reporte previo informa G0 READY, G1 NEEDS_REVIEW, G2 BLOCKED y remoto público vacío; no se reejecutaron esos gates contra el checkout MCP Redis. G1 real necesita aprobación v2 firmada, principal/rol confiables, scope/digest, tarea/sprint, destino y vigencia. G2 puede observar identidad/rol de GitHub, pero el repo vacío no demuestra permiso para crear ramas o publicar. El Product Owner debe autorizar por separado cualquier operación real; no se crearon ramas, firmas, permisos ni PR.

La matriz read-only completa está en [evaluación MCP Redis](sprint-008-mcp-redis-evaluation.md). La evidencia histórica y la limitación de checkout siguen en [discovery de MCP Redis](sprint-008-mcp-redis-discovery.md).

## Archivos funcionales y contratos

* Funcionalidad: src/specforge/approval_engine.py, approvals.py, manifest.py, readiness.py, cli.py.
* Contratos JSON: approval-evidence-v2.schema.json, approval-trust-policy.schema.json, approval-verification-request.schema.json, approval-verification-result.schema.json, approval-digest-result.schema.json, permission-request.schema.json, permission-observation.schema.json.
* Pruebas: tests/test_approval_engine.py, además de regresiones existentes de manifest/readiness, Sprint Engine y revisión independiente.
* Documentación: ADR 0004 aceptada para implementación acotada, diseño, threat model, state/permissions, module contracts, plan, autorización PO, readiness, setup de confianza, MCP Redis, README ES/EN y roadmap.
* framework.yaml conserva v0.1.0, readiness global blocked, licencia y control de distribución existentes; solo el sprint actual apunta a Sprint 008.

## Límites y siguiente paso

No hay autenticación de identidad humana, protección contra root o todos los procesos del mismo UID, inspección completa de ACL, scopes efectivos de credenciales GitHub, anti-replay global, escritura externa, proveedor adicional, servicio, dependencia permanente, operación real de MCP Redis, merge, release o cierre.

La siguiente actividad es revisión arquitectónica independiente del diff, contratos, resultados G1/G2, fronteras de confianza y documentación. La publicación solo puede reconsiderarse tras resolver el control de distribución vigente fuera del código de Sprint 008.


## Actualización de distribución — 2026-12-05

La observación del encabezado describe el estado capturado durante la implementación y se conserva como evidencia histórica. Después, el Product Owner confirmó derechos para distribuir el código propio bajo MIT y autorizó publicar la rama como Draft PR para revisión independiente. DC-045 registra la autorización; `framework.yaml`, README y metadatos de licencia se reconciliaron en `docs/operations/sprint-008-publication-unblock.md`. No se alteran gates ni motores para permitir publicación. Los hallazgos históricos de privacidad/seguridad y el estado de confianza real pendiente permanecen documentados.
