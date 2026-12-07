# Propuesta — Continuidad híbrida CACCP

**Estado:** dirección de las modalidades aceptada para CACCP; propuesta de assurance pendiente de aprobación. No es una nueva DC ni cambia las reglas de autorización vigentes.
**Fecha:** 2026-12-06.
**Alcance:** experiencia de transferencia y recuperación de contexto entre sesiones/agentes. No autoriza operaciones de filesystem, GitHub, MCP ni otros efectos externos.
**Base:** CACCP-001..CACCP-012, contratos existentes de Context Engine, ADR 0004 y remediación R1 de Sprint 008.
**Presupuesto adicional:** USD 0.

> **Disposición posterior:** la dirección arquitectónica de las tres modalidades fue aceptada y autorizada para incorporación normativa en CACCP y los adapters. La propuesta inicial de assurance proporcional sigue pendiente: no cambia CF-006/CF-011, ADR 0004, G1/G2 ni los contratos hasta una aprobación explícita del Product Owner. Ver la [reconciliación de gobernanza de Sprint 008](../operations/sprint-008-governance-reconciliation.md) y la [propuesta de assurance declarativo](proposals/approval-assurance-policy-change.md).

## Recomendación

Adoptar tres modalidades operativas sobre los mismos artefactos de checkpoint y handoff. Preferir Remote Recovery cuando el repositorio pueda leerse; usar Bootstrap Transfer para sembrar una nueva sesión/agente con el paquete mínimo estructurado; recurrir a Fallback Transfer cuando el contexto remoto no pueda recuperarse. Las modalidades describen cómo se transfiere contexto, no cómo se autoriza trabajo.

No se propone otro motor, schema, servicio, catálogo de roles ni formato canónico. El checkpoint JSON, el handoff JSON y sus referencias siguen siendo la fuente de verdad. El handoff mantiene `allowed_operations: []` por defecto.

## Modalidades

| Modalidad | Cuándo | Material | Clasificación de verificación | Efecto |
|---|---|---|---|---|
| **Bootstrap Transfer** | Primera interacción de un agente receptor o al iniciar una colaboración nueva. | Informe breve derivado del checkpoint y handoff vigentes: proyecto, rama/HEAD, objetivo y tarea, alcance, decisiones relevantes, trabajo completado, evidencias y su autor, bloqueos, restricciones, siguiente actividad e identificadores/digests de referencia. Incluir solo los documentos necesarios para esa actividad. | El emisor marca cada resultado como ejecutado, verificado, reportado o pendiente. El receptor comprueba lo posible. El informe no sustituye el checkpoint ni se convierte en fuente canónica. | Transferencia de información. No escribe en el repositorio ni concede permiso.
| **Remote Recovery** | El receptor tiene acceso de lectura al repositorio y a la rama autorizada. | CACCP vigente: identidad, branch/PR/HEAD, pointer, checkpoint, handoff, referencias, hashes y relación Git. | Se eleva a verificado únicamente aquello que el receptor vuelve a comprobar desde la misma revisión remota. Un permiso de lectura remoto no prueba permiso de escritura. | Solo lectura. No requiere permiso para operaciones externas de escritura.
| **Fallback Transfer** | El repositorio, rama o evidencia canónica no están disponibles para lectura; también aplica si las herramientas del receptor no permiten comprobar referencias. | Bootstrap Transfer con los artefactos pertinentes disponibles y una lista explícita de información inaccesible, antigüedad y hashes comprobables. Puede entregarlo el propietario o el emisor autorizado. | Todo dato no contrastable con la fuente queda reportado o pendiente. Un hash puede detectar cambio de bytes si estos están disponibles, pero no autentica al autor ni el origen. No se infiere `READY`. | Permite comprender y preparar una continuación dentro del alcance ya autorizado; no desbloquea una acción que necesita evidencia o permiso efectivos.

### Selección y cambio de modalidad

1. En una nueva colaboración, Bootstrap Transfer entrega los identificadores y el contexto mínimo para arrancar. Si hay acceso de lectura, el receptor continúa mediante Remote Recovery.
2. Remote Recovery es la vía preferida cuando `current.json`, checkpoint, handoff y referencias están disponibles y verificables.
3. Si falla la lectura o verificación remota, usar Fallback Transfer. Declarar qué no se pudo verificar, sin copiar una conversación completa ni degradar su estado.
4. Cuando vuelva a estar disponible la fuente remota, recuperar desde ella y reconciliar diferencias. No sobrescribir artefactos históricos con valores del fallback.

Los informes pueden ser Markdown legible y datos de salida de los comandos existentes (`restore --json`, `context-audit --json`, `handoff show --json`). La propuesta no inventa un comando de exportación ni una segunda estructura JSON. Si más adelante se aprueba automatizar el empaquetado, debe ser una proyección determinista de estos artefactos, nunca una nueva fuente de verdad.

## Continuidad y autorización son planos independientes

| Necesidad | Control aplicable | Lo que no implica |
|---|---|---|
| Leer un repositorio y recuperar contexto | Acceso de lectura al repositorio, manejo de datos acorde con su clasificación y comprobaciones CACCP. Un repo privado puede exigir autenticación de lectura del proveedor. | No prueba identidad con autoridad para aprobar, permiso de escritura, autorización de una tarea externa ni aceptación independiente.
| Entregar checkpoint/handoff | Procedencia, hashes y etiquetas de evidencia; verificación del receptor cuando sea posible. | Hash correcto no prueba quién creó el dato. Un handoff no crea autorización ni permiso.
| Ejecutar trabajo local | Alcance de trabajo y política de aprobación vigente; permisos reales del filesystem/host cuando correspondan. | Poder leer el contexto no autoriza una modificación local fuera del alcance.
| Escribir en GitHub u otro proveedor | Aprobación explícita, destino/operación/ejecutor acotados y permiso efectivo del proveedor en el momento de la operación. Registrar por separado preflight y resultado. | Ni una transferencia completa, una firma, `admin=true`, `push=true` ni `READY` prueban por sí solos el permiso exacto.

La limitación P0 documentada en R1 se mantiene: una inspección GitHub read-only es `PRE_EXECUTION` / `NOT_ATTEMPTED`, y el permiso exacto para una operación y rama futuras puede ser imposible de demostrar anticipadamente. La continuidad no debe esperar una firma para transportar contexto; la operación que requiera esa firma o permiso continúa en `NEEDS_REVIEW` hasta que su regla vigente se satisfaga. No se añade un ejecutor ni se usa una operación de prueba para convertir el gate en PASS.

## Política proporcional de aprobaciones — propuesta pendiente

La política vigente y ADR 0004 no se reducen en esta propuesta. Se recomienda separar **integridad/procedencia del contexto** de **autenticidad de una aprobación**, y elegir el assurance requerido desde una política de confianza protegida y previamente autorizada, no desde una preferencia del caller ni desde el propio handoff.

| Riesgo orientativo | Recomendación para una política futura | Límite actual |
|---|---|---|
| Bajo, local, reversible y dentro del scope aprobado | Una aprobación declarativa solo podría bastar cuando la política canónica permita expresamente esa clase de operación y no exista un control obligatorio de firma. El permiso local del host sigue siendo independiente. | Los gates y contratos actuales no se deben reinterpretar en esta actualización; si requieren autenticidad, se mantiene `NEEDS_REVIEW` sin trust verificable.
| Escritura de repositorio o proveedor | Conservar scope, actor, destino y vigencia explícitos; verificar aprobación conforme a la política vigente y permiso efectivo del proveedor. La operación se intenta por separado. | El preflight GitHub R1 no demuestra scopes ocultos ni aceptación de reglas cambiantes; permanece `NEEDS_REVIEW` cuando no sea observable.
| Merge, release, producción, acción destructiva o gasto | Mantener autorización específica/fresca, autenticidad según política y permiso efectivo actual. Nunca heredarla de una transferencia de contexto. | Ninguna modalidad de continuidad relaja estos requisitos.

La criptografía puede ser configurable solo como requisito de assurance en una futura política explícita, protegida y revisada. El agente no puede rebajar el nivel, la ausencia de política no equivale a declarar, y las obligaciones actuales no tienen opt-out. Antes de implementarlo harían falta aprobación del PO y revisión arquitectónica, análisis de compatibilidad de Approval v1/v2 y definición versionada de cómo una política fija el nivel por efecto. Esta propuesta no asigna una DC ni define todavía ese campo o contrato.

## Ejemplo documental: MCP Redis

El ejemplo se limita a [MCP Redis discovery](../operations/sprint-008-mcp-redis-discovery.md) y [MCP Redis evaluation](../operations/sprint-008-mcp-redis-evaluation.md). Es una aplicación propuesta del flujo, no una nueva evaluación del repositorio ni una prueba ejecutada.

1. En el primer traspaso, el emisor compartiría un Bootstrap Transfer con la evidencia ya persistida sobre proyecto, estado reportado de G0/G1/G2, rama/HEAD si están disponibles, restricciones, siguiente paso y digests. No se incluirían archivos locales sin seguimiento ni detalles privados.
2. Si el receptor obtiene acceso de lectura al checkout/repositorio autorizado, haría Remote Recovery y recalcularía las referencias contra la fuente. Los documentos actuales reportan un remoto vacío; por ello no se debe inferir que existe una rama de publicación verificable.
3. Si el remoto sigue sin ofrecer esos artefactos, Fallback Transfer conservaría como **reportado** el estado previo y especificaría que la evaluación no se reejecutó. El receptor podría revisar el plan, pero no afirmar que G1/G2 están resueltos ni que una publicación está permitida.
4. Una futura operación real sobre MCP Redis requiere autorización específica para ese proyecto y operación, identidad/permisos efectivos y evidencia posterior. El alcance de Sprint 008 no autoriza realizarla.

## Cambios mínimos y disposición vigente

| Documento/contrato | Cambio propuesto después de revisión | En este PR |
|---|---|---|
| CACCP (`context/protocols/continuity.md`) | Definir modalidades y sus límites, conservar CACCP-001..012. | Incorporado normativamente en esta reconciliación.
| Constitución | Mantener CACCP-009 y los controles actuales; no se requiere reducir ni modificar CF-006/CF-011 para definir transporte de contexto. | Sin cambios.
| ADR 0004 | Registrar continuidad independiente de autenticidad/permiso, sin cambiar la decisión de aprobación ni asignar DC. | Enmienda documental añadida.
| Contratos de Context Engine | Reutilizar checkpoint/handoff actuales; no crear una estructura duplicada. | Sin cambios de código/schema.
| Approval/Trust contracts | Un eventual nivel declarativo local requiere decisión separada; mantener v1/v2 y resultados actuales hasta entonces. | Sin cambios; propuesta de assurance pendiente de aprobación.
| Adaptadores de agentes | Dar las mismas instrucciones a los receptores y preservar límites/evidencia. | Actualizados AGENTS.md, CLAUDE.md y el contrato de adapters.

## Disposición de las preguntas de la propuesta original

La propuesta original registró estas preguntas, que ahora se resuelven en cuanto al transporte. La aprobación de la modalidad no aprueba cambios de assurance:

| Pregunta | Disposición actual |
|---|---|
| ¿Remote Recovery es preferida y Bootstrap/Fallback son modalidades sobre los motores existentes? | Aceptado; quedó normativo en CACCP. |
| ¿Se conservan contratos existentes y se evita copiar conversaciones completas? | Aceptado; no se creó schema o motor nuevo. |
| ¿El transporte de contexto requiere autenticación criptográfica? | No por sí mismo; autenticidad sigue aplicándose donde la autorización/efecto/gate la exige. |
| ¿Puede usarse declaración para una parte de operaciones locales de bajo riesgo? | Propuesta explícita pendiente de decisión del Product Owner y revisión arquitectónica; no cambia G1/G2 actuales. |
| ¿Se acepta una política de assurance configurable o un contrato nuevo? | Pendiente; la propuesta detalla el cambio mínimo y su aprobación requerida. |

## Validación y límites

- Propuesta original revisada contra CACCP, Context Engine, contratos, ADR 0004 y evidencia read-only previamente documentada de MCP Redis.
- No se ejecutaron pruebas, evaluaciones de readiness, operaciones de proveedor ni acciones en MCP Redis.
- En la propuesta original no se cambiaron código funcional, Constitución, schemas o contratos de aprobación. La reconciliación posterior incorporó modalidades en CACCP y actualizó documentación de adapters/ADR; el cambio de assurance sigue pendiente.
- La propuesta no afirma compatibilidad empírica nueva entre agentes ni resultados de ahorro de tokens medidos.
