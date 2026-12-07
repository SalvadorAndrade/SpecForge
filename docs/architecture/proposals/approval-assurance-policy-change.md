# Assurance proporcional para aprobaciones declarativas — Sprint 008

**Estado:** Product Owner autorizó adopción e implementación el 2026-12-06 (DC-046); la política y su integración están implementadas localmente y esperan revisión arquitectónica independiente.
**Alcance:** cambios mínimos en CF-006, CF-011, ADR 0004, Approval Engine y G1/G2. No implementa Fast-Track completo.
**Presupuesto:** USD 0.

## Resolución autorizada e implementación actual

El Product Owner autorizó lo que el documento proponía, con estas reglas deterministas:

* El recurso empaquetado `src/specforge/policies/assurance-policy-v1.json` y su schema son la única política ejecutable para Core 1.0.0; perfiles, requests, handoffs y agentes no pueden seleccionarla ni reducirla. El runtime no acepta una ruta alternativa.
* Una aprobación v1 puede servir de base **declarativa** solo para una acción enumerada por la política y si su `scope` incorpora `assurance:core-proportional-v1` junto con todas las etiquetas requeridas. Los registros históricos sin ese opt-in conservan su resultado previo y no se elevan automáticamente.
* G1 permite esta ruta solo para `manifest.stack.approve` y `manifest.starter.none`; deployment, starters externos, skills, MCP, accepted-risk, presupuesto y acciones no listadas mantienen revisión/firma aplicables.
* Una sola aprobación `scope.local_implementation` puede autorizar explícitamente el conjunto finito de operaciones de Discovery de solo lectura, documentación, implementación, pruebas, Docker local y `git.commit`; el conjunto de inicialización es separado. `git.commit` es riesgo 1/local y no una escritura GitHub. G2 aún requiere permiso efectivo observado para filesystem.
* `git.push` y `pull_request.create` son riesgo 2 y pueden habilitarse solo para `feature/`, `codex/`, `dev/` o `development/`, con autorización exacta, identidad GitHub autenticada, repositorio/remoto y branch coincidentes, rol general de escritura observable y prechecks de seguridad. Esto produce `AUTHORIZED_TO_ATTEMPT`, nunca permiso concedido. La comprobación de permiso y el gate G2 permanecen `unknown`/`NEEDS_REVIEW` cuando el proveedor no prueba la operación exacta. La operación no se ejecuta por SpecForge; el usuario verifica y registra después el resultado del proveedor.
* Riesgo 3 y las acciones sensibles requieren aprobación v2 fresca de operación única con OpenSSH/trust store cuando la política los exige. La autenticidad no es permiso, readiness no es autorización y ninguna ruta cambia los controles técnicos obligatorios.
* El resultado `approval-verification-result` 1.2.0 informa base de autorización, identidad de la política y digest, autenticidad, permiso efectivo separado y `readiness: NOT_EVALUATED`. El contrato de v2 no permite campos de política suministrados por el caller.

El texto de abajo conserva la motivación y el diseño originalmente propuesto; donde su lenguaje presente una alternativa en vez de una regla implementada, prevalece esta resolución autorizada y la política canónica versionada.

## Problema y regla anterior a DC-046 — antecedente histórico

La continuidad de contexto no debe depender de autenticación avanzada. Sin embargo, los gates de aprobación conservan su semántica actual: Approval v1 es una declaración estructural, no autentica a su autor, y permanece `NEEDS_REVIEW` cuando G1/G2 requieren identidad confiable. Approval Engine v2, OpenSSH y trust store se conservan como capacidades de seguridad avanzada. Esta propuesta no cambia esos resultados ni reduce ese assurance.

CF-006 exige mínimo privilegio y permisos efectivos del host/plataforma; CF-011 exige pasar cada gate aplicable y no permite diferir controles críticos. Una aprobación declarativa no puede reemplazar permisos efectivos, controles técnicos obligatorios o aceptación independiente.

## Propuesta inicial preservada como antecedente

1. Establecer en política canónica de Core una clasificación cerrada de assurance por clase de operación. El nivel no se elige desde el request, perfil de proyecto, handoff o preferencia del agente. La política ausente, inválida o no vigente conserva el comportamiento actual más estricto. Un perfil de proyecto solo puede exigir más assurance, nunca reducir el mínimo canónico.
2. Permitir que una sola declaración explícita del Product Owner cubra, sin aprobación repetida por tarea o commit, un conjunto finito de operaciones locales rutinarias, reversibles y sin efecto externo ni gasto dentro del proyecto/sprint, con destino, límites, exclusiones y vigencia explícitos. No cubriría tareas no listadas ni cambios materiales. El actor/agente que presenta la declaración no puede crearla en nombre del PO. Se reporta como **declarada, no autenticada**, nunca como firma verificada.
3. Conservar verificación separada de permisos efectivos: G2 local debe comprobar el acceso requerido a la ruta exacta. Denegación o estado desconocido no se vuelve concedido por la declaración.
4. Mantener la exigencia actual de autenticidad/permiso para escrituras en GitHub y cualquier operación externa, y la autorización fresca, específica y con permisos actuales para merge, release, producción, destrucción y gasto. GitHub preflight sigue siendo observación previa parcial; el resultado de una operación autorizada solo se registra después de ejecutarse y no se retroconvierte en prueba previa.
5. Conservar `NEEDS_REVIEW` ante autenticidad, identidad, scope, vigencia, política o permiso insuficientes. `READY` solo describe los checks que la política vigente defina y nunca ejecuta ni concede.

### Clases de operación consideradas

| Nivel de riesgo | Operaciones de referencia | Disposición propuesta |
|---|---|---|
| **1 — local/rutinario** | Discovery, documentación, implementación, pruebas y Docker estrictamente local, sin descarga/red externa, gasto ni efecto irreversible. | Una aprobación declarativa consolidada podría cubrir el conjunto finito aprobado para el proyecto/sprint; permiso del filesystem y controles técnicos siguen requeridos. |
| **2 — repositorio/proveedor** | Crear repositorio, commit, push y pull request. | Mantener autorización de operación/destino y evidencia de permisos del proveedor conforme a las reglas actuales; resultado preflight desconocido no es permiso. |
| **3 — sensible** | Merge, release, producción, acción destructiva y gasto. | Mantener aprobación fresca de operación única, assurance/autenticidad exigidos y permiso efectivo actual. |

## Interacción propuesta con constitución y gates

| Elemento | Regla vigente preservada | Cambio que requeriría aprobación |
|---|---|---|
| **CF-006** | Mínimo privilegio, autorización y permiso efectivo del host/proveedor siguen siendo obligatorios; no se exime seguridad ni derechos sobre datos. | Aclarar que una declaración explícita puede ser base de autorización para el subconjunto local descrito, sin tratarla como autenticación ni permiso técnico. |
| **CF-011** | Todo gate aplicable debe pasar; no se difiere un gate crítico ni un requisito técnico/security. | Actualizar la definición de evidencia suficiente para los checks G1/G2 que, bajo la política canónica aprobada, cubran solo operaciones rutinarias locales. |
| **ADR 0004** | v1 sigue declarativa; v2/OpenSSH y trust store permanecen; permisos y readiness son distintos. | Añadir una enmienda que permita assurance declarativo limitado bajo una política canónica fija y versionada, revisada independientemente. |
| **G1** | Las reglas de autenticidad vigentes se mantienen; declaraciones v1 no pasan un check que actualmente exige identidad confiable. | Solo para un efecto local expresamente clasificado, permitir a G1 resolver aplicabilidad/alcance como declaración explícita y mantener `authenticity=not_verified` en una dimensión separada. |
| **G2** | Hereda el G1 aplicable y exige la observación de permiso local; permisos externos desconocidos permanecen `NEEDS_REVIEW`. | El check de autorización local podría aceptar la base declarativa autorizada; el check independiente de acceso efectivo no cambia. Operaciones GitHub conservan evidencia previa `PRE_EXECUTION`/`NOT_ATTEMPTED` y no se declaran permitidas. |

## Preguntas originales de decisión — resueltas por la autorización DC-046

Para hacer el cambio determinista en CLI/readiness se propone un contrato versionado mínimo de política/resultado de assurance. La política asignaría clases de efectos a assurance mínimo y sería aprobada/cambiada mediante revisión independiente; el agente no seleccionaría ni editaría un nivel de assurance durante una tarea. Un perfil de proyecto solo podría elevar el nivel. La salida separaría `authorization_basis` (por ejemplo, declaración aplicable o firma verificada), `authenticity`, `effective_permission` y `readiness`. Ningún booleano único sería suficiente. La compatibilidad debe dejar v1 como declaración histórica, preservar v2/OpenSSH y tratar contratos sin nivel explícito con las reglas actuales.

Antes de diseñarlo o implementarlo, el Product Owner debe decidir expresamente:

- si autoriza esa única excepción de assurance para el subconjunto local indicado;
- si autoriza actualizar la interpretación aplicable de CF-006/CF-011 y los checks concretos G1/G2 sin diferir ningún control obligatorio;
- si autoriza el nuevo contrato versionado descrito arriba o solicita que arquitectura demuestre que los contratos vigentes bastan sin ambigüedad.

Después se requiere revisión arquitectónica independiente de semántica, compatibilidad, política no seleccionable por el agente y regresiones. Hasta entonces no se alteran código, schemas, readiness ni las reglas de aprobación actuales.

## Alcance excluido

No se propone IAM/RBAC, administración de claves, trust store automáticamente confiable, proveedor adicional, operación externa automática, aprobación de merge/release/gasto, autenticación humana simulada, firma generada por un agente ni permiso efectivo derivado de Git o JSON.
