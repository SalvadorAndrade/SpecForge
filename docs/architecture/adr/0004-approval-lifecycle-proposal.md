# ADR 0004 — Verificación de confianza y permisos para aprobaciones

**Estado:** Propuesto; pendiente de revisión arquitectónica independiente.
**Fecha:** 2026-12-04.
**Fase:** discovery/diseño. No es una decisión aprobada ni autorización de implementación.
**Alcance:** futura evolución del ciclo de aprobación y los gates G1/G2.
**Decisiones DC:** no se asigna un ID DC. Las decisiones existentes DC-001..DC-044 no cambian.

## Contexto

El contrato de aprobación Core v0.1.0 conserva una declaración de aprobación estructuralmente válida como DECLARATION_VALID, pero autenticidad y permiso efectivo se reportan not_verified. G1 mantiene NEEDS_REVIEW cuando depende de esas declaraciones. G2 propaga el resultado de G1, repite validaciones de alcance y deja sin verificar permisos de plataforma para operaciones externas.

El comportamiento impide que una declaración editable o un rol escrito en JSON se convierta en autorización confiable. La solución necesita añadir fuentes de confianza y observación, no retirar esos checks.

## Decisión propuesta

Evaluar una interfaz neutral de verificación de aprobación que:

1. mantenga v1 como declaración no autenticada e histórica;
2. introduzca en una futura versión un sobre v2 firmado sobre un payload canónico, vinculado al proyecto/repositorio, sujeto exacto, ejecutor, tareas, operaciones, destino/rama, presupuesto, límites y vigencia;
3. use un verificador criptográfico ya mantenido (preferentemente OpenSSH ssh-keygen -Y verify donde exista), con namespace dedicado y claves confiables en una política externa al repositorio;
4. trate estado de trust/revocación/tiempo no verificable como NEEDS_REVIEW, y firmas inválidas, revocaciones, expiración o scope incorrecto como BLOCKED;
5. modele permiso efectivo en una observación independiente por host/proveedor, con principal, recurso, acción, fuente y hora;
6. conserve G1/G2 como evaluadores de readiness. READY no concede permiso ni inicia la operación;
7. requiera aprobación fresca para merge, release, producción y efectos destructivos;
8. revalide contenido, vigencia, revocación, contexto y permisos inmediatamente antes de cualquier efecto.

Esta propuesta no autoriza una modificación de esquema ni de código. La implementación deberá volver a revisar compatibilidad y seguridad.

## Alternativas consideradas

| Alternativa | Ventajas | Limitaciones | Disposición |
|---|---|---|---|
| Declaraciones JSON v1 solamente | Simple, local, auditable por hash, ya soportada. | El hash prueba correspondencia de bytes, no identidad ni permiso. El autor del repositorio puede editar tanto el dato como su referencia. | Mantener para historia y operaciones sin dependencia de autenticidad; no resuelve el gate. |
| Firma detached con OpenSSH | Utilidad mantenida, permite firmar datos exactos, namespace y lista de signers/revocación; no necesita servicio central ni dependencia Python permanente. | Requiere distribución protegida de la política de confianza, custodia de clave, ejecutable compatible y frontera contra el mismo usuario/agente. No mide ACL del host ni aporta timestamp confiable por sí sola. | Recomendación inicial condicionada a verificación de versión y trust store externo. |
| Firma de commits/tags de Git | Integra procedencia con el objeto Git y GitHub puede presentar estado de verificación. | Firma el objeto Git, no necesariamente la autorización exacta y reusable; actor/rol y permisos actuales necesitan política extra; no se debe confundir Verified con permiso para una acción. | Evidencia complementaria/procedencia, no único mecanismo de aprobación. |
| Adaptador de identidad/permisos del proveedor | Puede observar actor, revisión, repositorio y ACL de la superficie real; produce evidencia contextual. | Proveedor-específico, depende de credenciales/API/versión, datos pueden caducar y una cuenta no equivale automáticamente a rol PO. No cubre operaciones locales/otros proveedores. | Opcional y modular; falla a desconocido si no hay fuente verificable. |
| Revisión independiente firmada | Hace explícita la diferencia entre aprobación del PO y aceptación del arquitecto/revisor. | Igual requiere identidad/rol confiables y enlazar digest exacto de evidencia. | Necesaria donde se exija independencia; no es un gate de identidad por sí sola. |
| Trust store local del propietario | Mantiene la confianza fuera del repo y puede funcionar sin servicio central. | Si el agente y el trust store comparten los mismos privilegios, no es una frontera efectiva. Protección, revocación y sincronización son manuales. | Fuente posible de política local solo si su límite de escritura se verifica; de lo contrario conserva revisión. |

## Consecuencias

### Positivas

* Corrige la falta de evidencia sin convertir JSON, prompts o roles declarados en fronteras de seguridad.
* Permite aprobar de manera reusable un conjunto finito de tareas rutinarias y reducir re-aprobaciones idénticas.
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

Registros v1 y resultados históricos no se migran ni reescriben. Se conservan legibles pero no satisfacen gates que requieran autenticidad. Una futura v2 debe declarar esquema/canonicalización, soportar verificación paralela y usar explícitamente la misma fuente de aprobación sin cambiar el significado de v1. No se cambian acceptance catalog, framework, estado del roadmap ni DC en esta propuesta.

## Validación requerida antes de implementar

Revisión arquitectónica de amenaza/trust boundary; elección aprobada de formato y política de confianza; identificación de plataformas/versiones soportadas; pruebas positivas/negativas de firma y replay; matriz de permisos local/proveedor; migración real de MCP Redis en modo de solo lectura; evidencia de que gates no conceden permiso; revisión de compatibilidad y plan de recuperación ante revocación/clave perdida.

## Referencias

* [Diseño detallado y resolución de gates](../approval-lifecycle-design.md).
* [Threat model](../approval-lifecycle-threat-model.md).
* [Plan propuesto del Sprint 008](../../planning/sprints/sprint-008.md).
* [Evidencia de discovery](../../operations/sprint-008-discovery-evidence.md).
