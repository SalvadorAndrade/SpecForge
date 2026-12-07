# Sprint 008 — Approval Lifecycle & Gate Resolution

**Estado:** ACTIVE — implementación autorizada por el Product Owner el 2026-12-04.
**Autorización vigente:** implementación local S008-01..S008-06, commits locales, publicación de esta rama y Draft PR para revisión independiente según enmienda PO del 2026-12-05.
**Implementación:** autorizada; publicación de la rama y Draft PR autorizados por enmienda PO del 2026-12-05 para revisión independiente. Sin autorización de merge, publicación v0.1.1, cierre o Sprint 009.
**Presupuesto adicional:** USD 0.
**Versión:** mantener Core v0.1.0; v0.1.1 no está autorizado.

## Objetivo

Diseñar una forma verificable y acotada de validar aprobaciones, identidad del aprobador y permisos efectivos, de modo que G1/G2 puedan resolver revisiones con evidencia confiable sin debilitar sus mínimos no dispensables.

El producto debe conservar el aislamiento entre autorización, autenticidad, permiso efectivo, readiness y aceptación independiente. La lógica seguirá siendo local-first, provider-neutral y no autónoma.

## Base y contexto

La auditoría del Core v0.1.0 muestra que la aprobación v1 se valida como declaración, pero no autentica al principal ni consulta permisos de host/plataforma. G1 y G2 preservan NEEDS_REVIEW; G2 no tiene adaptador de permiso efectivo. La causa raíz y la arquitectura propuesta están en [approval lifecycle design](../../architecture/approval-lifecycle-design.md).

Como caso real se propone MCP Redis. En esta fase solo se inspeccionaron evidencias persistidas y metadata pública/local necesaria para plantear una migración. No se repitió readiness, no se alteró el proyecto y no se publicó su contenido. El [registro de MCP Redis](../../operations/sprint-008-mcp-redis-discovery.md) separa lo observado de lo reportado.

## Alcance aprobado

| Incluido en esta implementación | Fuera de alcance |
|---|---|
| Ciclo de aprobación v2 con OpenSSH detached signatures, trust store protegido y compatibilidad histórica v1. | Plataforma IAM/RBAC empresarial o servicio de identidad central. |
| Autorizaciones reutilizables por scope material estable, con aprobaciones frescas para efectos de alto riesgo. | Vincular approvals rutinarias a cada HEAD o pedir firma repetida por tarea/commit cubierto. |
| Evidencia read-only de permisos locales de filesystem y operaciones GitHub. | Otros proveedores; conceder ACL, cambiar roles, login/OAuth automático o administrar secretos. |
| Resolución informada de G1/G2 y CLI mínimo. G0/G3 no cambian; G4/G5 siguen bloqueados/no implementados. | Readiness como permiso, ejecución automática, bypass booleano, automatización de merge/release/producción. |
| Migración y evaluación read-only de MCP Redis sin modificar su repositorio. | Publicar, crear PR o cambiar permisos en MCP Redis. |

## Tareas y pesos aprobados

Los pesos aprobados se conservan; son esfuerzo relativo del sprint, no horas ni progreso editable. El Product Owner aprobó S008-01..06 el 2026-12-04.

| Tarea candidata | Peso | Contenido |
|---|---:|---|
| S008-01 — Contratos y confianza | 15% | Approval v2, trust policy y permission observation versionados; v1 sin elevar autenticidad. |
| S008-02 — Verificador y trust policy | 20% | OpenSSH sign/verify, namespace, vigencia, revocación y detección de frontera de confianza protegida. |
| S008-03 — Autorización acotada y replay | 15% | Scope/digest material estable (sin HEAD), ejecutor/tareas/operaciones, destino, presupuesto, vigencia y reglas de uso/replay proporcionales. |
| S008-04 — Evidencia de permiso efectivo | 15% | Inspección read-only para filesystem y GitHub; identidad, recurso, operación, freshness y límites observables. |
| S008-05 — Resolución G1/G2 | 20% | Consumir verificación en checks aplicables; conservar READY/NEEDS_REVIEW/BLOCKED y no conceder permiso. G0/G3/G4/G5 según límites aprobados. |
| S008-06 — CLI, compatibilidad, caso MCP Redis y documentación | 15% | `approval verify`, `permission inspect`, integración `readiness evaluate`, migración MCP Redis read-only, pruebas y UX bilingüe. |
| **Total aprobado** | **100%** | DC-001..DC-044 y CACCP-001..CACCP-012 permanecen intactos. |

## Criterios de aceptación aprobados

El Product Owner aprobó CA-008-01..CA-008-08 para este sprint. No se agregan al catálogo global AC-001..AC-011 ni cambian sus definiciones.

| Criterio aprobado | Evidencia requerida |
|---|---|
| CA-008-01 | Contratos versionados para aprobación firmada, resultados de verificación y permiso observado; v1 permanece interpretable sin elevar autenticidad. |
| CA-008-02 | OpenSSH sign/verify con namespace y política protegida fuera del control del proceso; firma válida/inválida, principal desconocido, namespace incorrecto, revocación y estado NEEDS_REVIEW si falta frontera suficiente; cero claves privadas en Git. |
| CA-008-03 | Scope vinculado al proyecto/repositorio, executor, sprint/tareas, operaciones, destino/rama, presupuesto, fecha y digest material; commits rutinarios no invalidan, cambios materiales sí. Riesgo alto requiere approval fresca y específica. |
| CA-008-04 | Observación de permiso efectiva filesystem/GitHub separada de autorización, con fuente, principal, recurso, acción, timestamp/frescura y limitación; `admin`/`push` general no bastan para operación/branch exacta. |
| CA-008-05 | G1 resuelve checks solo con pruebas de autenticidad/alcance aplicables; v1 o confianza incompleta permanece en revisión. |
| CA-008-06 | G2 requiere G1 aplicable, evidencia fresca del scope y permiso; READY no otorga permiso ni activa una operación. |
| CA-008-07 | Revisión independiente enlazada a evidencia exacta y principal distinto del implementador; rechazo, revocación y evidencia reemplazada bloquean aceptación efectiva. |
| CA-008-08 | Migración/evaluación MCP Redis solo lectura con evidencia real no reconstruida; los gates resuelven solo lo demostrado. La prueba real de publicación queda pendiente de autorización separada; no se modifica ni publica MCP Redis. |

## Contratos, dependencias y límites vigentes

La dirección del ADR 0004 fue aceptada por el Product Owner para esta implementación acotada. La verificación local usa únicamente OpenSSH `ssh-keygen -Y sign/verify`; si no existe una política externa con frontera de escritura verificable, el resultado permanece `NEEDS_REVIEW`. La identidad de filesystem se observa como UID del proceso y no identifica una sesión de agente. La identidad GitHub puede observarse mediante `gh api user`, pero scopes del token y reglas de rama siguen siendo limitaciones separadas.

Los registros v1 permanecen sin cambios y sin autenticidad elevada. No se implementa anti-replay global para clones/offline. El caso MCP Redis continúa read-only; autorización de publicación y permiso efectivo en su repositorio requieren evidencia propia y autorización separada.

## Estrategia de pruebas candidata

1. Estructura/canonicalización: faltantes, campos desconocidos, serialización ambigua y digest.
2. Verificación: firma válida/inválida, clave no confiable, rol incorrecto, namespace incorrecto, revocación, expiración, reloj desconocido y política stale.
3. Alcance: otro proyecto/repo, tarea, executor, acción, presupuesto, branch o destino; cambio después de firma.
4. Replay/concurrencia: misma operación, reintento permitido, clon/restauración de ledger y acción de alto riesgo que requiere approval fresca.
5. Permisos: permiso observado, denegado, expirado, principal cambiado, proveedor no soportado, API sin acceso; no persistir tokens.
6. Gates: todas las combinaciones de G1/G2 y preservación de G0/G3; READY con authorization_granted=false.
7. MCP Redis: evaluación de los artefactos actuales de forma read-only; separar los checks que la evidencia puede resolver de las limitaciones externas.
8. Compatibilidad: v1 histórica no reescrita ni elevada; reportes viejos no reinterpretados.

No fijar un objetivo de cobertura arbitrario. La suite debe usar datos sintéticos; la fase de integración MCP Redis no ejecutará operaciones de publicación.

## Riesgos y límites

* La firma no resuelve la identidad real si la clave no tiene ancla de confianza externa.
* Un trust file en el mismo usuario/proceso no protege contra un agente con los mismos permisos.
* Una firma de commit autentica el objeto firmado, no necesariamente el rol, scope o permiso de operación.
* Los permisos observados son temporales; el host/proveedor sigue siendo autoridad.
* Revocación offline y anti-replay global no se garantizan sin estado confiable fuera del proyecto.
* La falta de una sesión firmante, adapter o permiso observable permanece NEEDS_REVIEW/BLOCKED.
* El repositorio del caso MCP Redis está actualmente vacío en GitHub; su contenido local no se debe copiar a esta propuesta.

## Presupuesto, release y autorización

Presupuesto autorizado: USD 0. No se agrega dependencia permanente, infraestructura o servicio. OpenSSH se invoca si está disponible; la implementación no lo instala. El tag `v0.1.0`, gates fuera de G1/G2 y registros históricos permanecen intactos.

Registro histórico del plan al 2026-12-04: la publicación de rama estaba condicionada por `public_distribution_authorized: false`, licencia diferida y DC-012. La enmienda PO del 2026-12-05 aprobó DC-045, MIT para código propio y publicación de la rama/Draft PR para revisión; `framework.yaml` y las referencias de licencia se reconciliaron. Los hallazgos de privacidad/seguridad no se consideran resueltos. La autorización no cubre merge, v0.1.1, cierre, MCP Redis, Numera MX, Sprint 009 o Advanced.

## Siguiente actividad

Completar S008-01..06 y las validaciones autorizadas; luego entregar para revisión arquitectónica independiente. No mergear, publicar v0.1.1, cerrar Sprint 008, modificar MCP Redis o iniciar Sprint 009.

## Correcciones de revisión arquitectónica R1

El Product Owner autorizó corregir los hallazgos P0/P1/P2 comunicados en la revisión arquitectónica del PR #10. La evidencia y límites se mantienen en [R1 architectural corrections](../../operations/sprint-008-architectural-corrections-r1.md). La inspección GitHub continúa sin afirmar permiso exacto; las restricciones firmadas no interpretadas requieren revisión; los ejecutables de verificación se resuelven contra una cadena del sistema protegida; `filesystem.read` usa `R_OK`. No cambian criterios, pesos, DC-001..DC-045, el caso read-only MCP Redis, merge ni release.

## Enmienda de assurance proporcional — autorización del Product Owner — 2026-12-06

El Product Owner autorizó los cambios mínimos de política y motor para resolver la propuesta de assurance proporcional. Se conserva el objetivo de S008, sus tareas y pesos 15/20/15/15/20/15, CA-008-01..08 y el Feature Freeze. La implementación entrega una política versionada fija, elegibilidad declarativa cerrada para operaciones locales explícitas, firma avanzada conforme al riesgo, separación de permiso efectivo y transición `AUTHORIZED_TO_ATTEMPT` para push/Draft PR de desarrollo cuando GitHub no demuestra el permiso exacto previo. Esta transición no marca G2 READY, no concede permiso ni ejecuta acciones. Véanse la [enmienda del ADR 0004](../../architecture/adr/0004-approval-lifecycle-proposal.md), [diseño](../../architecture/approval-lifecycle-design.md) y [evidencia](../../operations/sprint-008-implementation-evidence.md).

La autorización no altera criterios ni es aceptación arquitectónica. CA-008-08 continúa pendiente hasta la evaluación empírica real de MCP Redis bajo autorización separada. MCP Redis y PipelineForge no se modifican; S009, S010, merge y release quedan fuera de alcance.
