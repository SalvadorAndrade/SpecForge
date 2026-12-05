# Sprint 008 — Approval Lifecycle & Gate Resolution

**Estado:** propuesta para revisión arquitectónica; discovery completado parcialmente.
**Autorización vigente:** auditoría, discovery y propuesta arquitectónica únicamente.
**Implementación:** no iniciada ni autorizada.
**Presupuesto adicional:** USD 0.
**Versión:** no publicar ni anunciar v0.1.1 con esta propuesta.

## Objetivo

Diseñar una forma verificable y acotada de validar aprobaciones, identidad del aprobador y permisos efectivos, de modo que G1/G2 puedan resolver revisiones con evidencia confiable sin debilitar sus mínimos no dispensables.

El producto debe conservar el aislamiento entre autorización, autenticidad, permiso efectivo, readiness y aceptación independiente. La lógica seguirá siendo local-first, provider-neutral y no autónoma.

## Base y contexto

La auditoría del Core v0.1.0 muestra que la aprobación v1 se valida como declaración, pero no autentica al principal ni consulta permisos de host/plataforma. G1 y G2 preservan NEEDS_REVIEW; G2 no tiene adaptador de permiso efectivo. La causa raíz y la arquitectura propuesta están en [approval lifecycle design](../../architecture/approval-lifecycle-design.md).

Como caso real se propone MCP Redis. En esta fase solo se inspeccionaron evidencias persistidas y metadata pública/local necesaria para plantear una migración. No se repitió readiness, no se alteró el proyecto y no se publicó su contenido. El [registro de MCP Redis](../../operations/sprint-008-mcp-redis-discovery.md) separa lo observado de lo reportado.

## Alcance futuro propuesto

| Incluido para una eventual implementación | Fuera de alcance |
|---|---|
| Ciclo de vida de aprobación, firmas verificables y política de confianza acotada. | Plataforma IAM/RBAC empresarial o servicio de identidad central. |
| Evidencia de permiso efectivo mediante adapters de solo lectura y superficie identificada. | Conceder ACL, cambiar roles, login/OAuth automático o administrar secretos. |
| Resolución informada de G1/G2 y compatibilidad con aprobación v1. | Cambios a G3/G4/G5 salvo un impacto documentado que requiera autorización futura. |
| CLI local para inspección/verificación y reportes recuperables. | Daemon, dashboard, billing, automatización de merge/release/producción o loop autónomo. |
| Migración read-only de MCP Redis y pruebas adversariales sintéticas. | Modificar, publicar, crear PR o cambiar permisos en MCP Redis. |

## Tareas y pesos propuestos

Estos pesos son una distribución de complejidad candidata para revisión; no son horas, valores de progreso, aceptación aprobada ni cambios al catálogo global.

| Tarea candidata | Peso | Contenido |
|---|---:|---|
| S008-01 — Contratos y confianza | 15% | Sobre v2, resultado de verificación, observación de permisos, reviewer independiente y compatibilidad histórica v1. |
| S008-02 — Verificador y trust policy | 20% | Verificador de firma con herramienta existente; namespace, políticas externas, rotación y revocación; salida conservadora. |
| S008-03 — Autorización acotada y replay | 15% | Digest de sujeto, ejecutor, tareas, efectos, rama/destino, presupuesto, vigencia, operación única/reutilizable y límites de replay. |
| S008-04 — Evidencia de permiso efectivo | 15% | Contrato de observación y primer adapter elegido; freshness, principal, recurso, acción y límites del host. |
| S008-05 — Resolución G1/G2 | 20% | Integración con checks existentes; PASS/NEEDS_REVIEW/BLOCKED coherentes; ningún gate otorga permiso de ejecución. |
| S008-06 — CLI, compatibilidad, caso MCP Redis y documentación | 15% | Operaciones de lectura/verificación, regresiones, migración read-only y evidencia; sin acciones externas automáticas. |
| **Total propuesto** | **100%** | Pendiente de aprobación de scope/pesos antes de cualquier implementación. |

## Criterios de aceptación candidatos

No se agregan al catálogo canónico en esta fase. Los siguientes IDs son etiquetas provisionales para revisión del plan.

| ID propuesto | Evidencia que requeriría la futura implementación |
|---|---|
| CA-008-01 | Contratos versionados para aprobación firmada, resultados de verificación y permiso observado; v1 permanece interpretable sin elevar autenticidad. |
| CA-008-02 | Verificación de firma con una herramienta criptográfica existente y trust policy externa; casos de firma válida/inválida, principal desconocido, namespace incorrecto y clave revocada; cero claves privadas en Git. |
| CA-008-03 | Alcance vinculado al proyecto/repositorio, executor, sprint/tareas, operaciones, destino/rama, presupuesto, fecha y digest exacto; cambios materiales invalidan la aprobación. |
| CA-008-04 | Observación de permiso efectiva separada de la autorización, con fuente, principal, recurso, acción, timestamp/frescura y limitación; ausencia/denegación nunca pasa como permiso. |
| CA-008-05 | G1 resuelve checks solo con pruebas de autenticidad/alcance aplicables; v1 o confianza incompleta permanece en revisión. |
| CA-008-06 | G2 requiere G1 aplicable, evidencia fresca del scope y permiso; READY no otorga permiso ni activa una operación. |
| CA-008-07 | Revisión independiente enlazada a evidencia exacta y principal distinto del implementador; rechazo, revocación y evidencia reemplazada bloquean aceptación efectiva. |
| CA-008-08 | Caso MCP Redis migrado y evaluado de solo lectura, con evidencia real no reconstruida; los gates resuelven únicamente lo demostrado. Si el repositorio/proveedor no expone un permiso, el check sigue pendiente/bloqueado, no se sintetiza un PASS. |

## Dependencias y decisiones previas

* Revisión/aceptación independiente de [ADR 0004 propuesto](../../architecture/adr/0004-approval-lifecycle-proposal.md) y del [threat model](../../architecture/approval-lifecycle-threat-model.md).
* Definir el trust boundary operativo, propietario de la política de claves, protección y revocación antes de fijar el contrato v2.
* Seleccionar plataformas y permisos observables, y acordar vigencia/frescura y comportamiento offline.
* Definir una estrategia anti-replay compatible con approvals reutilizables y sin garantía ficticia entre clones.
* Confirmar qué rama/artefactos reales de MCP Redis pueden ser evaluados sin publicarlos o transferir su contexto privado.
* Mantener los registros v1 históricos y conservar resultados reales de gates.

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

Presupuesto propuesto: USD 0. No se prevé servicio central ni dependencia permanente en el diseño. Cualquier herramienta local de firma deberá existir en la plataforma validada o ser autorizada de forma separada; este documento no autoriza instalarla.

Esta propuesta no cambia version metadata, roadmap, framework, release v0.1.0, gates ni estado Sprint. La implementación de Sprint 008 requerirá aprobación formal separada del Product Owner sobre objetivo, tareas, pesos, acceptance criteria, presupuesto y exclusiones, además de la aceptación arquitectónica de este diseño.

## Próxima acción

Revisión arquitectónica independiente del root-cause audit, trust boundary, alternativa recomendada, threat model, contrato v2, reglas G1/G2 y propuesta de migración de MCP Redis. No iniciar implementación hasta nueva autorización.
