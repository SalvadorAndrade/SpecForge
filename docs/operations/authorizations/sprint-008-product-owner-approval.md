# Autorización del Product Owner — Sprint 008

## Reconciliación final de continuidad y governance — 2026-12-06

El Product Owner autoriza incorporar normativamente Bootstrap Transfer (obligatorio en la primera colaboración de un receptor en un proyecto), Remote Recovery (preferida en continuaciones) y Fallback Transfer (cuando no se recupere la fuente canónica) en CACCP y las instrucciones de adapters, reutilizando checkpoints/handoffs existentes. Autoriza registrar el dictamen arquitectónico recibido sobre dichas modalidades, mantener DEF-001/DEF-002 como candidatos S009 y FEAT-001 como iniciativa futura, y documentar el flujo mínimo de migración de MCP Redis sin ejecutarlo.

No se autoriza cambiar CF-006/CF-011, ADR 0004, G1/G2 o schemas para aceptar aprobación declarativa de bajo riesgo sin presentar antes el cambio explícito para aprobación. El cambio propuesto y sus consecuencias están en la [propuesta de assurance](../../architecture/proposals/approval-assurance-policy-change.md). Hasta una autorización expresa y revisión independiente se conservan las reglas actuales. Esta instrucción no modifica alcance, criterios o pesos de S008 ni autoriza cambios en PipelineForge/MCP Redis, merge, release, S009/S010 o gasto. Presupuesto adicional: USD 0.

- **Fecha:** 2026-12-04.
- **Repositorio:** `SalvadorAndrade/SpecForge`.
- **Rama de planificación revisada:** `planning/sprint-008-approval-lifecycle`.
- **HEAD revisado:** `c86b1bc0f0c98323ade575cbbfa8c34dca307c17`.
- **Presupuesto adicional:** USD 0.

## Alcance autorizado

El Product Owner autoriza la implementación local del objetivo Approval Lifecycle & Gate Resolution para S008-01..S008-06 y CA-008-01..CA-008-08, conservando los pesos aprobados de 15%, 20%, 15%, 15%, 20% y 15%. Autoriza commits locales y la publicación saneada de `feature/sprint-008-approval-lifecycle` con Draft PR hacia `main` únicamente si los controles vigentes permiten la publicación. No autoriza merge, release v0.1.1, cierre de Sprint 008, Numera MX, Sprint 009, Advanced, nuevos proveedores, infraestructura, servicios, dependencias permanentes o gasto.

El Product Owner acepta la dirección del ADR 0004 y el diagnóstico de causa raíz con estas precisiones: approvals reutilizables se vinculan a scope material estable y no a cada HEAD; trust store debe quedar fuera del control de escritura del proceso/agente y, de no poder verificarse, el resultado es `NEEDS_REVIEW`; adaptadores de permiso limitados a filesystem local y GitHub; acciones de riesgo alto requieren aprobación específica; G1/G2 consumen evidencia sin conceder permisos; la migración de MCP Redis es solo de lectura y su prueba real de publicación requiere autorización separada.

## Conservación de contratos e historial

Se conservan DC-001..DC-044, CACCP-001..CACCP-012, los contratos de aceptación global, el esquema v1 histórico y el tag `v0.1.0`. CA-008-01..08 son criterios aprobados del Sprint 008 y no reescriben AC-001..AC-011. Ningún registro v1 se eleva a auténtico por migración.

## Publicación condicionada — estado al 2026-12-04

La condición de esta sección fue registrada antes de DC-045; véase la enmienda de autorización al final de este documento.

GitHub informa que el repositorio es público, mientras que `framework.yaml` mantiene `visibility: private`, `license: deferred` y `public_distribution_authorized: false`, y DC-012 difiere la licencia pública. Este registro no resuelve esa inconsistencia. No se usarán los cambios de Sprint 008 para autoaprobar su propia publicación. La publicación de rama/PR queda detenida si el control v0.1.0 de distribución pública continúa aplicando; deberá identificarse el control y conservarse el trabajo local hasta una resolución autorizada de gobernanza.

Esta autorización es un registro declarativo: no autentica por sí sola la identidad del Product Owner ni sustituye permisos efectivos del host o de GitHub.

## Autorización R1 — correcciones de revisión arquitectónica — 2026-12-06

El Product Owner autorizó la implementación acotada de las correcciones P0 (evidencia de permiso GitHub), P1 (restricciones firmadas y cadena de confianza de `ssh-keygen`/`gh`) y P2 (`filesystem.read`), junto con regresiones dirigidas, documentación y continuidad. Se conserva el alcance S008; no se autoriza otro sprint, cambios en MCP Redis, merge ni publicación v0.1.1. Presupuesto adicional: USD 0. La disposición técnica, regresiones y limitaciones se registran en [R1 architectural corrections](../sprint-008-architectural-corrections-r1.md); esta enmienda no es aceptación arquitectónica independiente ni otorga permisos externos.

## Enmienda de autorización — distribución pública y revisión del Sprint 008

- **Fecha:** 2026-12-05.
- **Rama autorizada:** `feature/sprint-008-approval-lifecycle`.
- **HEAD local de partida:** `b2296bd04b81936a7a955b60738a03a949f3eafe`.
- **Checkpoint de partida:** `chk-ab44c9a33ffa`.
- **Handoff de partida:** `hof-8fa17ed9dcc2`.
- **Presupuesto adicional:** USD 0.

El Product Owner confirma que cuenta con los derechos necesarios para distribuir bajo MIT el código propio de SpecForge, respetando atribuciones y licencias de terceros. Autoriza registrar DC-045, reconciliar `framework.yaml`, incorporar `LICENSE`, actualizar Constitución, ADR, README bilingües y evidencia relacionada, revisar los cambios que se publicarán, actualizar Context Engine, publicar la rama autorizada y crear su Draft PR hacia `main` para revisión independiente.

Esta autorización sustituye la restricción de DC-012 únicamente en cuanto a licencia del código propio y distribución pública. Conserva la decisión histórica, no reescribe commits ni modifica el tag/release `v0.1.0`. No autoriza merge, release `v0.1.1`, MCP Redis, cambio remoto de visibilidad, Numera MX, Sprint 009, Advanced, nuevas funcionalidades, dependencias, servicios o gastos. Los hallazgos de privacidad/seguridad del audit histórico permanecen abiertos y no se consideran resueltos por el permiso de distribución.

Este registro conserva la declaración del Product Owner; no es una verificación independiente de titularidad ni una auditoría legal. No concede autenticidad de firma ni sustituye permisos efectivos del host o GitHub.

## Autorización final de assurance proporcional — 2026-12-06

El Product Owner autoriza expresamente adoptar e implementar la política canónica de assurance proporcional al riesgo y los cambios mínimos necesarios en CF-006, CF-011, ADR 0004, contratos, Approval Engine, validación y checks aplicables de G1/G2. Autoriza un contrato versionado mínimo únicamente cuando los contratos existentes no distingan sin ambigüedad la política fija y sus resultados. Presupuesto adicional: USD 0.

La política distingue autorización declarativa, autenticidad criptográfica, permiso efectivo, readiness y aceptación independiente. Una autorización consolidada puede cubrir únicamente operaciones rutinarias locales explícitas (Discovery, documentación, implementación, pruebas, Docker estrictamente local y commits locales) y decisiones G1 de riesgo bajo enumeradas por la política. Los commits locales no son operaciones GitHub. Push a rama de desarrollo y Draft PR pueden cubrirse con declaración explícita solo en los destinos y scopes que permite la política; se deben comprobar identidad, remoto, destino, scope, seguridad y permisos observables. Si GitHub no expone el permiso exacto previo, se permite solo la transición `AUTHORIZED_TO_ATTEMPT`; el permiso permanece `unknown`, no se ejecuta automáticamente y el resultado del proveedor se verifica y registra después.

Approval Engine v2, OpenSSH y trust store se preservan. La firma es obligatoria cuando la política la requiere, no por ser transporte de contexto ni de forma universal para tareas personales rutinarias. La selección de una política menos restrictiva por perfil, caller o agente está prohibida. Merge, release, producción, gastos y acciones destructivas requieren autorización específica y assurance correspondiente. No se altera ni se modifica retroactivamente ningún registro v1/v2 histórico.

La autorización no acepta arquitectónicamente la implementación, no certifica autenticidad de una declaración, no concede permisos efectivos, no autoriza merge/release, ni cambia el alcance o pesos de S008. MCP Redis permanece sin modificar; CA-008-08 permanece pendiente hasta una validación empírica real y separadamente autorizada. No se autorizan S009, DEF-001/DEF-002, S010/Fast-Track, PipelineForge ni gasto adicional. La implementación se presenta para revisión arquitectónica independiente.
