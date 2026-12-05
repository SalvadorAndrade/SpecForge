# Propuesta de ciclo de vida de aprobación y resolución de gates

**Estado:** propuesta para revisión arquitectónica independiente.
**Fase autorizada:** discovery y diseño; no autoriza implementación.
**Base inspeccionada:** Core v0.1.0, checkout de main en 34c671c600529c43b682cd43e8398360d43bd1ca.
**Alcance:** Approval Lifecycle, Trust Verification, Effective Permission Evidence, Gate Resolution y autorización acotada.

## Resumen

El comportamiento observado es conservador y coherente con el contrato actual: los registros v1 describen lo que alguien declara, pero no prueban quién lo declaró ni qué permisos efectivos tiene el proceso. G1 mantiene NEEDS_REVIEW cuando depende de esas declaraciones. G2 hereda el estado de G1, vuelve a validar la declaración y deja NEEDS_REVIEW cuando no puede observar permisos del host o de la plataforma.

La causa raíz no es una condición aislada que deba cambiarse a PASS. Falta una cadena de confianza que vincule una autorización exacta a un aprobador confiable y una observación independiente de permisos efectivos. Quitar los checks actuales o confiar en un campo verified no resuelve esa falta y debilitaría los controles.

La dirección propuesta separa cuatro hechos que hoy no pueden derivarse del mismo JSON:

1. **Autorización:** qué alcance declara y firma un Product Owner confiable.
2. **Autenticidad:** si la firma corresponde a una clave que una política externa al proyecto confía para ese rol.
3. **Permiso efectivo:** si el host o proveedor permite al principal realizar esa operación en el recurso actual.
4. **Readiness:** si los requisitos técnicos y de gobernanza aplicables están satisfechos.

La verificación debe alimentar G1/G2 sin convertir READY en permiso de ejecución. La operación vuelve a comprobar vigencia, alcance y permisos inmediatamente antes de ejecutarse.

## Auditoría de causa raíz

| Área | Comportamiento actual comprobado | Efecto |
|---|---|---|
| approvals.validate_approval() | Confina la referencia y revisa esquema, acción, proyecto/alcance, rol declarado, destino, presupuesto, vigencia, expiración y revocación declarada. Devuelve DECLARATION_VALID cuando esos campos coinciden. | Es validación estructural y de aplicabilidad; no autentica al actor ni inspecciona ACL del host/proveedor. |
| Contrato de aprobación v1 | authenticity y effective_permission están fijados a not_verified. La revocación vive dentro del mismo registro declarativo. | No hay espacio contractual para una prueba de firma, una política de confianza o una observación independiente de permiso. |
| G1 | G1-APPROVAL-DECLARATIONS devuelve NEEDS_REVIEW si el manifiesto depende de evidencia de aprobación válida como declaración. | Las decisiones técnicas que por sí solas cumplen el esquema no resuelven autenticidad. |
| G2 | G2-PREREQUISITE-G1 propaga G1. Las comprobaciones de alcance/operación vuelven a mapear DECLARATION_VALID a NEEDS_REVIEW; G2-EFFECTIVE-PERMISSION también requiere revisión para actividad externa. | Incluso una declaración bien acotada no prueba permiso efectivo; G2 no puede quedar READY solo por referencia a un JSON. |
| Reportes | authorization_granted permanece false; los permisos efectivos permanecen not_checked. | El reporte evita afirmar que SpecForge concede permisos. Este invariante debe continuar. |

El flujo actual es:

Idea y alcance → registro v1 → validación estructural → autenticidad no verificada → G1 NEEDS_REVIEW → G2 hereda la revisión. Para actividad externa, el check de permisos queda NEEDS_REVIEW porque el motor local no consulta la ACL del proveedor.

Las pruebas existentes que esperan estos estados son evidencia de una frontera intencional, no asserts que deban relajarse para obtener una salida favorable. La implementación futura debe añadir evidencia verificable y regresiones negativas antes de cambiar los resultados.

## Modelo propuesto

### Sobre de autorización versionado

Introducir en una fase futura un contrato v2 separado del registro v1. El contenido canónico firmado deberá identificar, como mínimo:

| Campo | Finalidad |
|---|---|
| approval_id, versión y esquema de canonicalización | Identidad estable e interpretación determinista del contenido firmado. |
| Proyecto y repositorio | Evitar trasladar una aprobación entre proyectos o repositorios. |
| Aprobador y rol | Principal lógico cuyo rol se resuelve contra una política de confianza externa. No confiar en el rol escrito por sí solo. |
| Ejecutor o identidad delegada | Limitar quién puede efectuar el trabajo autorizado. |
| Acción y operaciones permitidas | Lista cerrada de efectos, por ejemplo LOCAL_WRITE o publicación de una rama exacta. |
| Sprint/tareas y digest de sujeto | Enlazar la aprobación a plan, criterios y entradas canónicas vigentes. |
| Destino, repositorio y rama | Evitar que la autorización se aplique a otro destino o rama. |
| Presupuesto y límites | Importe, moneda, límites de iteración y cualquier restricción aplicable; USD 0 no significa permiso externo. |
| Vigencia y restricciones | Inicio, expiración, condiciones de parada y requisitos de revalidación. |
| Identificador de solicitud/uso | Distinguir cada operación y soportar detección de repetición. |

La firma será una firma separada sobre bytes canónicos con separación de dominio. La firma no se guarda como un booleano ni como una autoafirmación dentro del payload. Las claves privadas, tokens, archivos allowed_signers y listas de revocación no se guardan en el repositorio del proyecto.

La propuesta preferida para el primer verificador es reutilizar OpenSSH ssh-keygen -Y sign/verify si el entorno identificado lo soporta. El verificador debe fijar un namespace propio, verificar el principal esperado contra una política de confianza externa y consultar la lista de revocación. Se debe comprobar versión/capacidad del ejecutable y fallar a NEEDS_REVIEW si no está disponible. No se implementará criptografía propia ni se instalará una dependencia permanente para este diseño.

### Política de confianza fuera del proyecto

Una firma prueba que la clave correspondiente produjo la firma de esos bytes; no demuestra por sí sola que su poseedor sea el Product Owner autorizado. Una política administrada por el propietario debe vincular claves públicas a principales, roles y ámbitos. La política debe estar fuera del control unilateral del repositorio evaluado y del proceso agente.

Un archivo local bajo el mismo usuario no constituye una frontera contra otro proceso con los mismos permisos. Si el agente puede sustituir tanto el sobre como la política de confianza, no hay verificación de identidad útil. La garantía más fuerte requiere una frontera del sistema operativo distinta, una clave no exportable/confirmación humana o evidencia autenticada del proveedor. Si esa frontera no está presente, la autenticidad permanece NEEDS_REVIEW.

La política de confianza necesita propietario, versión, fecha de actualización, digests de claves, rol/ámbito, vigencia y revocación. Los cambios en la confianza se auditan por separado de los registros del proyecto.

### Observación de permisos efectivos

Un registro de permisos será independiente de la aprobación y se obtendrá mediante adaptadores de solo lectura para la superficie pertinente:

| Operación | Evidencia que podría aplicar | Límite |
|---|---|---|
| Escritura local | Identidad del proceso, ruta confinada, ACL/propiedad observada y prueba de acceso no destructiva cuando sea apropiada. | Un resultado local no predice permisos de otra cuenta ni neutraliza una carrera posterior. |
| GitHub | Principal autenticado observado y permiso para el repositorio, recurso, rama y operación requerida. | La sesión/token puede cambiar; visibilidad pública o acceso de lectura no prueban permiso de escritura. |
| Otro proveedor | Adaptador específico, con principal, recurso, acción, fuente y momento observados. | Sin adaptador/evidencia válida: UNKNOWN o NEEDS_REVIEW; no inferir permisos por nombre de cuenta. |

Cada observación registrará superficie, principal, recurso, acción, método, resultado, hora de observación, vigencia y limitaciones. No incluirá tokens ni secretos. El motor debe declarar cuándo la observación caducó y comprobar el permiso nuevamente antes de operaciones externas.

### Firma y aceptación independiente

La firma de aprobación no sustituye la aceptación independiente. Cuando se requiera un revisor, el registro de revisión debe:

* identificar al revisor y al implementador como principales distintos;
* enlazar el proyecto, tarea, criterios, revisiones y digest exacto de la evidencia revisada;
* estar firmado/verificado con política de confianza para el rol de revisor;
* conservar los dictámenes contradictorios o revocados, sin reescribirlos;
* declarar explícitamente autenticidad no establecida cuando no haya ancla suficiente.

Una revisión de aprobación no autoriza al ejecutor; una aprobación del PO no equivale a aceptación arquitectónica.

## Resolución propuesta de G1 y G2

Los resultados finales siguen siendo READY, NEEDS_REVIEW o BLOCKED. El verificador agrega evidencia a los checks aplicables; no cambia el significado de un gate.

| Comprobación futura | PASS solo si… | NEEDS_REVIEW si… | BLOCKED si… |
|---|---|---|---|
| G1: aprobación dependiente | Firma válida, clave confiable para rol/alcance, proyecto y digest exactos, vigencia actual y condiciones completas. | Política/firmante desconocidos, evidencia de confianza vencida o no disponible. | Firma inválida, alcance/digest incorrecto, revocación efectiva, expiración o rol incompatible. |
| G2: prerrequisito G1 | G1 actual está READY. | G1 está NEEDS_REVIEW. | G1 tiene un control obligatorio fallido. |
| G2: autorización de alcance/operación | Sobre verificado cubre ejecutor, acción, recurso, rama/destino, presupuesto y condiciones de la operación evaluada. | Parte de la evidencia no puede verificarse en esta superficie. | Acción fuera de alcance, aprobación revocada/expirada o firma no válida. |
| G2: permiso efectivo | Observación vigente del adaptador confirma que el proceso autenticado puede realizar exactamente la acción en el recurso. | Adaptador ausente, observación antigua o identidad/permisos no observables. | Denegación del host/plataforma, identidad distinta o permiso insuficiente. |

G2 solo puede ser READY si todas las condiciones aplicables pasan. La respuesta debe seguir incluyendo authorization_granted: false; READY no permite ejecución automática. El invocador revalida firma, alcance, revocación, vigencia, contexto y permiso justo antes del efecto.

No se modifica G0, G3, G4 o G5 en esta propuesta. G3 conserva su relación con el cierre y no depende de una autorización implícita.

## Vigencia, revocación, cambios y replay

* Un cambio de sujeto, plan, manifiesto, ejecutor, operación, presupuesto, destino o rama invalida el digest o queda fuera del alcance; debe solicitarse una nueva aprobación.
* La revocación debe tener evidencia autenticada independiente. Un campo editable en el mismo JSON de aprobación no basta.
* La expiración se calcula contra una fuente de tiempo confiable. Si el reloj o la vigencia de la política no pueden verificarse, el estado es NEEDS_REVIEW.
* Cada uso genera un identificador de operación ligado al digest del sobre y al contexto evaluado. Una aprobación reutilizable puede permitir un conjunto finito de tareas/operaciones; merge, release, producción y acciones destructivas requieren una aprobación fresca y separada.
* Un ledger en Git detecta repeticiones locales, pero no evita replay si se copia o reescribe el historial. Una garantía de uso único entre clones exige estado monotónico fuera del control del agente o autorización fresca del host/proveedor. Sin ello, no se afirma prevención global de replay.
* La revalidación reduce ventanas de carrera, pero no elimina carreras del sistema operativo, del proveedor, de la red ni del mismo usuario.

## Compatibilidad

* No alterar ni reescribir registros v1. Siguen siendo legibles como declaraciones históricas y el resultado actual DECLARATION_VALID no pasa a significar autenticación.
* v1 puede continuar soportando operaciones sin aprobación adicional que ya sean válidas bajo la política vigente. Para un gate que dependa de autenticidad, v1 sigue en NEEDS_REVIEW.
* v2 se introduce con versión de esquema y canonicalización explícitas. No se interpretan campos ausentes como verificados y no se hace migración automática.
* Los resultados nuevos distinguirán declaration, signature, trust, scope, revocation, permission_observation y readiness. Ningún resultado se llama authorization_granted.

## UX y CLI mínimos propuestos

1. PO crea una solicitud legible con alcance, ejecutor, destino, límites y digest de sujeto.
2. SpecForge valida la forma y muestra el diff de alcance. La solicitud todavía no está aprobada.
3. PO firma con una herramienta existente fuera del agente; se entrega la firma, nunca la clave privada.
4. approval verify valida sobre, firma, política de confianza, revocación y vigencia.
5. permission inspect o el adaptador configurado registra solo lo que el host/proveedor puede observar.
6. G1/G2 evalúan esos artefactos y muestran por check el estado, fuente, frescura y recuperación.
7. El ejecutor revalida antes del efecto y persiste evidencia con un resumen mínimo para CACCP.

Los nombres exactos son propuestas. Se prioriza un comando de verificación y la reutilización de readiness evaluate, sin daemon, dashboard, cuenta cloud obligatoria o CLI de administración de claves. Si la firma se hace fuera de CLI, el resultado debe indicar claramente cómo producirla y verificarla.

## Caso real previsto

MCP Redis queda como caso de aceptación futuro, solo de lectura en esta fase. Sus artefactos históricos no se copian ni se modifican. El informe separado [MCP Redis: migración y validación](../operations/sprint-008-mcp-redis-discovery.md) marca explícitamente qué resultados son reportados y qué verificaciones están pendientes.

## Decisiones que requieren revisión

La recomendación del ADR [ADR 0004 propuesto](adr/0004-approval-lifecycle-proposal.md) debe recibir revisión arquitectónica independiente. Cualquier contrato, política de confianza, CLI, cambio de gate, estimación o criterio aquí descrito es una propuesta; no añade DC, no cambia criterios globales, no autoriza el Sprint 008 ni modifica Core v0.1.0.
