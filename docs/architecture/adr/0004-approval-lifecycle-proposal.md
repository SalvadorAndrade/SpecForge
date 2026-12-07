# ADR 0004 — Verificación de confianza y permisos para aprobaciones

> **Enmienda autorizada para Sprint 008 — 2026-12-06 (DC-046):** el Product Owner autorizó la política canónica `specforge-core-proportional-assurance` 1.0.0 y la interpretación acotada de CF-006/CF-011, Approval Engine, G1/G2 y contratos documentada aquí. Los registros v1 pueden resolver solo acciones explícitas enumeradas por la política y que incluyan el marcador y scope obligatorios; conservan `authenticity: not_verified`. La firma v2/OpenSSH/trust store se conserva y es obligatoria para clases sensibles. Push a rama de desarrollo y Draft PR pueden obtener `AUTHORIZED_TO_ATTEMPT` tras prechecks explícitos; permiso efectivo desconocido sigue desconocido, el gate no concede permisos ni ejecuta, y la respuesta del proveedor debe verificarse después. Merge, release, producción, gasto y operaciones destructivas siguen con autorización específica. Esta implementación queda para aceptación arquitectónica independiente.
>
> **Enmienda posterior de continuidad y assurance — 2026-12-06:** el dictamen arquitectónico comunicado para esta reconciliación acepta Bootstrap Transfer, Remote Recovery y Fallback Transfer como modalidades de CACCP sobre los contratos checkpoint/handoff existentes. La regla normativa está en [CACCP](../../../context/protocols/continuity.md); no se introduce otro motor, esquema ni fuente de verdad. La transferencia de contexto queda separada de autorización, autenticidad, permiso efectivo y aceptación independiente.
>
>
> El estado pendiente de la propuesta anterior describe el período previo a DC-046; esta enmienda posterior la reemplaza dentro del alcance autorizado. No modifica retrospectivamente registros ni evidencia histórica.

**Estado:** Implementación de S008 entregada bajo la autorización de DC-046; aceptación arquitectónica independiente pendiente. El registro inicial del 2026-12-04 se conserva como antecedente.
**Fecha:** 2026-12-04.
**Fase:** implementación de Sprint 008 autorizada con los límites de confianza y experiencia indicados abajo.
**Alcance:** ciclo de aprobación y los gates G1/G2 implementados dentro de Sprint 008; aceptación independiente pendiente.
**Decisiones DC:** DC-046 agrega la política de assurance proporcional. DC-001..DC-045 permanecen preservadas.

## Contexto

El contrato de aprobación Core v0.1.0 conserva una declaración de aprobación estructuralmente válida como DECLARATION_VALID, pero autenticidad y permiso efectivo se reportan not_verified. G1 mantiene NEEDS_REVIEW cuando depende de esas declaraciones. G2 propaga el resultado de G1, repite validaciones de alcance y deja sin verificar permisos de plataforma para operaciones externas.

El comportamiento impide que una declaración editable o un rol escrito en JSON se convierta en autorización confiable. La solución necesita añadir fuentes de confianza y observación, no retirar esos checks.

## Decisión aceptada para implementación

Implementar una interfaz neutral de verificación de aprobación que:

1. mantenga v1 como declaración no autenticada e histórica;
2. introduzca un sobre v2 firmado sobre payload canónico, vinculado al proyecto/repositorio, sujeto material, ejecutor delegado, sprint/tareas, operaciones, destino/rama, presupuesto, límites y vigencia; los commits rutinarios dentro de un scope aprobado no invalidan la aprobación porque HEAD no forma parte del digest material;
3. use OpenSSH `ssh-keygen -Y sign/verify` cuando la capacidad exista, con namespace dedicado, lista de revocación y política de confianza protegida fuera del repo y del control de escritura del proceso;
4. trate estado de trust/revocación/tiempo no verificable como NEEDS_REVIEW, y firmas inválidas, revocaciones, expiración o scope incorrecto como BLOCKED;
5. modele permiso efectivo en una observación independiente por host/proveedor, con principal, recurso, acción, fuente y hora;
6. conserve G1/G2 como evaluadores de readiness. READY no concede permiso ni inicia la operación;
7. permita reutilizar una aprobación de alcance para actividades rutinarias cubiertas, pero requiera aprobación específica y fresca para merge, release, producción, operaciones destructivas y gasto;
8. revalide contenido, vigencia, revocación, contexto y permisos inmediatamente antes de cualquier efecto.

La autorización del Product Owner del 2026-12-04 cubre S008-01..S008-06, pesos 15/20/15/15/20/15, CA-008-01..08 y USD 0. No agrega decisiones DC ni altera DC-001..DC-044, CACCP-001..CACCP-012, el contrato histórico v1 o el tag `v0.1.0`.

## Alternativas consideradas

| Alternativa | Ventajas | Limitaciones | Disposición |
|---|---|---|---|
| Declaraciones JSON v1 solamente | Simple, local, auditable por hash, ya soportada. | El hash prueba correspondencia de bytes, no identidad ni permiso. El autor del repositorio puede editar tanto el dato como su referencia. | Mantener para historia y operaciones sin dependencia de autenticidad; no resuelve el gate. |
| Firma detached con OpenSSH | Utilidad mantenida, permite firmar datos exactos, namespace y lista de signers/revocación; no necesita servicio central ni dependencia Python permanente. | Requiere distribución protegida de la política de confianza, custodia de clave, ejecutable compatible y frontera contra el mismo usuario/agente. No mide ACL del host ni aporta timestamp confiable por sí sola. | Recomendación inicial condicionada a verificación de versión y trust store externo. |
| Firma de commits/tags de Git | Integra procedencia con el objeto Git y GitHub puede presentar estado de verificación. | Firma el objeto Git, no necesariamente la autorización exacta y reusable; actor/rol y permisos actuales necesitan política extra; no se debe confundir Verified con permiso para una acción. | Evidencia complementaria/procedencia, no único mecanismo de aprobación. |
| Adaptadores de filesystem local y GitHub | Pueden observar el principal, recurso, acción, ACL local o permiso/repositorio/reglas cuando la fuente los expone. | Evidencia de proceso/host puede quedar obsoleta; GitHub repo role o `admin/push` no prueba permiso efectivo del token y branch específico. | Únicas superficies del sprint; desconocido o no observable conserva NEEDS_REVIEW. |
| Revisión independiente firmada | Hace explícita la diferencia entre aprobación del PO y aceptación del arquitecto/revisor. | Igual requiere identidad/rol confiables y enlazar digest exacto de evidencia. | Necesaria donde se exija independencia; no es un gate de identidad por sí sola. |
| Trust store local del propietario | Mantiene la confianza fuera del repo y puede funcionar sin servicio central. | Si el agente y el trust store comparten los mismos privilegios, no es una frontera efectiva. Protección, revocación y sincronización son manuales. | Fuente posible de política local solo si su límite de escritura se verifica; de lo contrario conserva revisión. |

## Consecuencias

### Positivas

* Corrige la falta de evidencia sin convertir JSON, prompts o roles declarados en fronteras de seguridad.
* Permite aprobar un conjunto finito de tareas rutinarias por sprint y reducir re-aprobaciones idénticas; no caduca por cada commit rutinario.
* Separa los permisos reales del host/proveedor y mantiene un Core agnóstico al proveedor.
* Conserva el comportamiento conservador cuando la confianza o la capacidad de observar permisos falta.
* No obliga a servicio central, nueva cuenta cloud, billing o nueva dependencia permanente.

### Costos y riesgos

* PO debe firmar o proporcionar evidencia verificable; setup y rotación de claves son carga real de usuario.
* La verificación de permisos puede requerir adapters, scopes de lectura y cambios de sesión.
* Revocación y prevención de replay offline requieren estado fuera del repo o aprobación fresca; un ledger local puede restaurarse o clonarse.
* Los diferentes sistemas operativos/host tienen distintas capacidades de ACL y claves protegidas.
* Un sobre y un adaptador aumentan superficie de pruebas; la implementación debe permanecer acotada y no convertirse en IAM.

## Rechazado

* Cambiar de NEEDS_REVIEW a PASS por tener una autorización escrita por PO, un commit o checkpoint.
* Confiar en verified: true, un campo de rol o una firma sin trust anchor externo.
* Guardar claves privadas, tokens o trust store en el repositorio.
* Usar readiness, permiso declarado o prueba sintética como autorización efectiva.
* Crear servicio web, identidad central, sistema de billing o dashboard.
* Tratar una firma de commit Git como aprobación de una operación no incluida en su payload.

## Compatibilidad

Registros v1 y resultados históricos no se migran ni reescriben. Se conservan legibles pero no satisfacen gates que requieran autenticidad. La v2 declara esquema/canonicalización y se verifica en paralelo sin cambiar el significado de v1. G0/G3 no cambian; G4/G5 siguen no implementados. `READY` no da permiso ni inicia acciones.

## Experiencia inicial y límites

El propietario configura una identidad de firma una sola vez, conserva la clave privada protegida y registra la clave pública y el principal/rol en una política de host protegida. El proceso/agente no puede modificar la política ni su lista de revocación; si el sistema operativo no permite probarlo, el resultado sigue en `NEEDS_REVIEW`. Después, el PO firma un scope de sprint/tareas una vez; el ejecutor puede verificar tareas rutinarias dentro de ese scope sin pedir otra firma por tarea o commit. Las acciones de nivel 3 requieren aprobación fresca y exacta. No se instalan ni administran claves automáticamente.

Los tres niveles de riesgo son acotados: (1) lectura de discovery, documentación, implementación, pruebas y Docker local; (2) creación de repositorio, commit, push y PR; (3) merge, release, producción, destrucción y gasto. No son una plataforma IAM/RBAC. Los adaptadores son solo filesystem local y GitHub. No se implementa prevención global de replay en clones/offline ni se inventa una ACL no observable.

La rama de implementación y Draft PR solo se publican si las políticas vigentes lo permiten. El control v0.1.0 `framework.yaml: public_distribution_authorized: false`, junto con DC-012/licencia diferida, no se modifica ni se autoaprueba mediante esta implementación. El repositorio visible en GitHub y los metadatos canónicos inconsistentes quedan como bloqueo separado para cualquier publicación pública de la rama.

## Validación de implementación requerida

Pruebas positivas/negativas de firma, trust store, revocación, expiración, alcance, operación, presupuesto, permiso desconocido/denegado, reutilización, v1 y G1/G2. La migración MCP Redis es read-only; permiso de publicación y cualquier operación real quedan pendientes de autorización/observación en ese repositorio.

## Referencias

* [Diseño detallado y resolución de gates](../approval-lifecycle-design.md).
* [Threat model](../approval-lifecycle-threat-model.md).
* [Plan aprobado del Sprint 008](../../planning/sprints/sprint-008.md).
* [Evidencia de discovery](../../operations/sprint-008-discovery-evidence.md).


## Enmienda de gobernanza de publicación — 2026-12-05

El párrafo previo sobre el bloqueo de publicación describe la autorización disponible el 2026-12-04. La enmienda posterior del Product Owner y DC-045 reconcilian la licencia del código propio con MIT y autorizan publicar `feature/sprint-008-approval-lifecycle` como Draft PR para revisión independiente. Esto no aprueba los gates, no aporta firma real, no demuestra permiso de operaciones en GitHub y no autoriza merge, release, MCP Redis, cierre de sprint o cambios funcionales adicionales. La autorización no resuelve los hallazgos históricos del [audit de preparación pública](../../operations/public-readiness-audit.md).

## Enmienda de assurance proporcional — 2026-12-06

La solicitud aprobada por el Product Owner resolvió la propuesta previa. La política Core versionada define un único mínimo no reducible por perfil/request: opt-in explícito y conjunto cerrado de operaciones, identidad/scope/vigencia exactos, permiso local observado y firma cuando la clase de riesgo la exige. La decisión no convierte v1 en autenticado ni permite declaraciones para acciones de riesgo 3.

Para G1, solo los actos locales limitados `manifest.stack.approve` y `manifest.starter.none` pueden resolverse por declaración marcada bajo DC-046; otras decisiones mantienen los requisitos anteriores. Para G2 local, la autorización puede resolverse declarativamente para implementación/inicialización cuando se declaran todas las operaciones rutinarias del conjunto y el permiso del filesystem para la raíz se observa como permitido. Para push y Draft PR, el preflight identifica usuario, remoto, rol general y rama; ese rol no acredita el permiso exacto. Si el scope declara la operación, identidad y destino de una rama en namespace de desarrollo, puede reportarse `AUTHORIZED_TO_ATTEMPT`, mientras `effective_permission` sigue `unknown` y el gate no reporta `READY` por ese check. El resultado posterior se registra como evidencia del proveedor; no existe executor automático.

`approval-verification-result` 1.2.0 separa base de autorización, política canónica, autenticidad, permiso efectivo y estado `readiness: NOT_EVALUATED`. El recurso `assurance-policy-v1.json` es empaquetado y validado por su schema; callers no pueden enviar política alternativa. La autoridad del ejecutor, límites del SO y la verificación de outcome real continúan fuera de lo que el JSON por sí solo demuestra.
