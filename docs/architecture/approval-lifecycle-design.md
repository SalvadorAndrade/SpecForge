# Diseño de ciclo de vida de aprobación y resolución de gates

**Estado:** DC-046 implementada localmente bajo autorización del Product Owner; aceptación arquitectónica independiente pendiente.
**Fase autorizada:** implementación S008-01..06; no autoriza merge, release, cierre o cambio de permisos en MCP Redis.
**Base inspeccionada:** Core v0.1.0, checkout de main en 34c671c600529c43b682cd43e8398360d43bd1ca.
**Alcance:** Approval Lifecycle, Trust Verification, Effective Permission Evidence, Gate Resolution y autorización acotada.

## Resumen

**Enmienda DC-046 (2026-12-06):** la política de assurance Core 1.0.0 ahora permite declaraciones v1 explícitamente optadas solo en su lista cerrada de operaciones locales rutinarias y decisiones G1 locales limitadas. `authenticity`, permiso efectivo y readiness siguen siendo dimensiones separadas. Push a rama de desarrollo/Draft PR puede producir `AUTHORIZED_TO_ATTEMPT` después de prechecks; si el permiso exacto es desconocido, G2 permanece `NEEDS_REVIEW`, el intento no lo ejecuta SpecForge y su resultado se verifica después. La descripción del comportamiento anterior que aparece más abajo es una captura histórica previa a esta enmienda.

El comportamiento observado es conservador y coherente con el contrato actual: los registros v1 describen lo que alguien declara, pero no prueban quién lo declaró ni qué permisos efectivos tiene el proceso. G1 mantiene NEEDS_REVIEW cuando depende de esas declaraciones. G2 hereda el estado de G1, vuelve a validar la declaración y deja NEEDS_REVIEW cuando no puede observar permisos del host o de la plataforma.

La causa raíz no es una condición aislada que deba cambiarse a PASS. Falta una cadena de confianza que vincule una autorización exacta a un aprobador confiable y una observación independiente de permisos efectivos. Quitar los checks actuales o confiar en un campo verified no resuelve esa falta y debilitaría los controles.

El diseño separa cuatro hechos que no pueden derivarse del mismo JSON:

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
| G1 (captura pre-DC-046) | Antes de la política proporcional, G1-APPROVAL-DECLARATIONS requería `VERIFIED_VALID` para todas las aprobaciones dependientes. | Este estado histórico explica la implementación original; la regla actual acotada está en “Resolución de G1 y G2 autorizada”. |
| G2 (captura pre-DC-046) | Antes de la política proporcional, G2 mapeaba declaraciones no autenticadas a revisión y exigía permiso efectivo verificable. | El permiso efectivo sigue separado y no se deriva de la declaración bajo DC-046. |
| Reportes | authorization_granted permanece false; los permisos efectivos permanecen not_checked. | El reporte evita afirmar que SpecForge concede permisos. Este invariante debe continuar. |

El flujo actual es:

Idea y alcance → registro v1 → validación estructural → autenticidad no verificada → G1 NEEDS_REVIEW → G2 hereda la revisión. Para actividad externa, el check de permisos queda NEEDS_REVIEW porque el motor local no consulta la ACL del proveedor.

Las pruebas existentes que esperan estos estados son evidencia de una frontera intencional, no asserts que deban relajarse para obtener una salida favorable. El código de Sprint 008 añade verificación de v2 y deja los registros v1 en revisión.

## Contrato de aprobación v2

### Sobre de autorización versionado

El contrato v2 separado del registro v1 identifica, como mínimo:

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

La firma es separada sobre `canonical_json` con namespace `specforge-approval-v2`; no se representa con un booleano ni autoafirmación dentro del payload. Una aprobación reutilizable liga datos materiales (proyecto, sprint/tareas, operaciones, destino/rama, presupuesto y restricciones), no un HEAD inmutable: commits rutinarios cubiertos no la invalidan. La solicitud actual debe identificar el sprint o la tarea, el rol esperado y el destino; no se permite omitir el contexto para ampliar una aprobación. Cambios materiales requieren otra aprobación. Merge, release, producción, destrucción y gasto requieren autorización fresca y específica. Las claves privadas, tokens, `allowed_signers` y listas de revocación no se guardan en el repositorio.

El verificador reutiliza OpenSSH `ssh-keygen -Y sign/verify` cuando esté disponible; fija namespace, valida principal contra una política externa y consulta revocaciones. Si la capacidad o política no puede verificarse, devuelve `NEEDS_REVIEW`. No se implementa criptografía propia ni se instala dependencia permanente.

### Política de confianza fuera del proyecto

Una firma prueba que la clave correspondiente produjo esos bytes, pero no demuestra por sí sola identidad del Product Owner. La política del propietario vincula clave pública, principal, rol y alcance, y debe estar fuera del control de escritura del proceso/agente, no solo fuera del repo.

Un archivo bajo el mismo UID no constituye frontera contra un proceso con esos permisos. La implementación comprueba propiedad/permisos en plataformas compatibles; si el proceso puede modificar la política o no se inspecciona ACL efectivo, autenticidad permanece `NEEDS_REVIEW`. La clave privada debe quedar protegida por el propietario, passphrase o autenticador; SpecForge no administra claves.

La configuración inicial es de una sola vez: el propietario selecciona o genera una identidad OpenSSH protegida, entrega solo la clave pública a un administrador del host y registra principal/rol en una política protegida. El proceso observa su UID local como principal delegado (`uid:<n>`), que no identifica una sesión de Codex/Claude; para operaciones GitHub observa la cuenta mediante `gh api user`. No se ejecutan comandos administrativos ni se modifica la clave automáticamente.

### Observación de permisos efectivos

Un registro de permisos será independiente de la aprobación y se obtendrá mediante adaptadores de solo lectura para la superficie pertinente:

| Operación | Evidencia que podría aplicar | Límite |
|---|---|---|
| Escritura local | Identidad del proceso, ruta confinada, ACL/propiedad observada y prueba de acceso no destructiva cuando sea apropiada. | Un resultado local no predice permisos de otra cuenta ni neutraliza una carrera posterior. |
| GitHub | `gh` observa principal y rol general; API consulta reglas y protección de la rama cuando la superficie lo permite. El recurso debe coincidir con el remoto GitHub del repositorio evaluado y las operaciones de push/PR deben nombrar una rama. | `admin=true` o `push=true` no prueban scopes del token ni permiso exacto de rama/operación. En repositorios vacíos o no accesibles, la distinción puede ser imposible. La evidencia es `PRE_EXECUTION`, `NOT_ATTEMPTED`; permiso positivo no observado permanece `NEEDS_REVIEW`. |
| Otro proveedor | No implementado en Sprint 008. | UNKNOWN/NEEDS_REVIEW; no inferir permisos por nombre de cuenta. |

Los adaptadores iniciales son filesystem local y GitHub. Cada observación registra superficie, principal/autenticación, recurso, acción, fuente, hora, vigencia y limitaciones, sin tokens. La observación es efímera y no concede permisos. Si no se verifican ACL, scope del token o reglas de rama aplicables, permanece `NEEDS_REVIEW`.

### GitHub: preflight y resultado de operación

La API de GitHub no proporciona una prueba general que garantice que una credencial podrá completar un push exacto en una rama en el momento futuro de ejecución. La respuesta de rol, la identidad de `gh`, las reglas observadas y el estado de un repositorio vacío son evidencia previa parcial; no resuelven scopes ocultos, políticas de organización, reglas que cambian o la decisión final del servicio. El contrato de `permission inspect` lo declara con `evidence_stage: PRE_EXECUTION`, `operation_outcome: NOT_ATTEMPTED`, `effective_permission: unknown` y `permission_granted: false`. Incluso `push=true` sobre un repositorio vacío no produce PASS.

La transición segura no hace circular el gate: `readiness evaluate` es una evaluación y no un lanzador. Una aprobación autenticada conforme a Trust Verification, vigente y limitada al repositorio, rama, operación, actor y presupuesto puede acompañar **un intento** independiente si el Product Owner y el ejecutor lo permiten; cuando esa autenticación no puede verificarse, no se considera satisfecha. La operación se ejecuta explícitamente mediante Git/GitHub, que aplica la autenticación y reglas definitivas. Se persisten el comando/operación, respuesta, actor observado, hora y ref resultante sin tokens; la evidencia se clasifica como reportada salvo que exista una fuente independiente verificable. Nunca representa permiso anticipado ni grant de SpecForge. Una inspección posterior puede verificar estado del recurso, pero no siempre prueba quién causó el cambio. Sprint 008 no añade un executor ni ejecuta operaciones externas automáticamente. Si el proceso operativo requiere que G2 sea `READY` antes de intentar, el caso se mantiene `NEEDS_REVIEW` y necesita decisión humana, no un PASS inferido.

Para creación de repositorios, un 404 no distingue con seguridad entre “no existe” y “no es accesible”; por ello no demuestra permiso para crear, incluso con una identidad autenticada. La creación requiere autorización explícita y la propia respuesta de GitHub como resultado. Los repositorios existentes vacíos se informan como `repository_state: empty`, pero el permiso de crear su primera rama sigue sin verificarse hasta que GitHub procese el push autorizado.

### Restricciones y cadena de herramientas

Las entradas firmadas de `restrictions.items` se evalúan con una gramática acotada. `note:<texto>` es documental y se informa aparte; los tokens reconocidos `no-merge`, `no-release`, `no-production`, `no-destructive`, `no-spend`, `no-push`, `no-pull-request`, `no-repository-create` y `no-filesystem-write`, además de `deny:<operation>` para una operación clasificada, se evalúan contra la operación solicitada. Una restricción coincidente bloquea. Toda frase obligatoria desconocida o malformada produce `NEEDS_REVIEW`; nunca se omite silenciosamente. Los resultados exponen por separado elementos documentales, evaluados, no resueltos y conflictos.

`ssh-keygen` y `gh` se descubren con `PATH` solo como indicio. Antes de ejecutarlos, el motor resuelve a una ruta absoluta y exige archivo ejecutable regular y cadena de directorios protegida, propiedad de root y no modificable por grupo/otros. Se ejecutan sin shell y con un `PATH` reducido. Una instalación gestionada por el usuario, un wrapper, una ruta no verificable o un host no compatible queda `NEEDS_REVIEW`/`UNKNOWN`, sin usar su salida para autenticar un aprobador o identidad GitHub. La comprobación no resiste root, kernel comprometido ni toda carrera del filesystem; tampoco verifica ACL extendidas o firma de código en cada plataforma.

Para `filesystem.read`, la inspección usa `R_OK` sobre el objetivo existente; un objetivo ausente es `BLOCKED`, no se infiere lectura desde el directorio padre. Las escrituras de archivos nuevos requieren acceso de escritura y búsqueda en el directorio padre; una observación de acceso sigue siendo puntual y no elimina carreras posteriores.

La distinción sigue las superficies documentadas: [GitHub Get a repository](https://docs.github.com/en/rest/repos/repos#get-a-repository) expone un objeto `permissions` general, mientras que [branch protection](https://docs.github.com/en/rest/branches/branch-protection) y [repository rules](https://docs.github.com/en/rest/repos/rules) muestran políticas que pueden requerir scopes adicionales y no constituyen una predicción universal de la siguiente operación. Las respuestas `403`/`404` se conservan como evidencia de acceso no disponible o ambiguo; no autorizan la acción.

En G2, la observación filesystem local se limita a la raíz del proyecto evaluado (`.`). Una ruta distinta no satisface el permiso de implementación/inicialización. La inspección GitHub queda limitada a merge/publicación del repositorio remoto coincidente; no prueba permisos de despliegue. Como no se implementa adaptador del proveedor de despliegue, G2 `deploy` permanece `NEEDS_REVIEW`, aunque se suministre una observación de otro adaptador.

### Firma y aceptación independiente

La firma de aprobación no sustituye la aceptación independiente. Cuando se requiera un revisor, el registro de revisión debe:

* identificar al revisor y al implementador como principales distintos;
* enlazar el proyecto, tarea, criterios, revisiones y digest exacto de la evidencia revisada;
* estar firmado/verificado con política de confianza para el rol de revisor;
* conservar los dictámenes contradictorios o revocados, sin reescribirlos;
* declarar explícitamente autenticidad no establecida cuando no haya ancla suficiente.

Una revisión de aprobación no autoriza al ejecutor; una aprobación del PO no equivale a aceptación arquitectónica.

## Resolución de G1 y G2 autorizada

Los resultados finales siguen siendo READY, NEEDS_REVIEW o BLOCKED. El verificador agrega evidencia a los checks aplicables; no cambia el significado de un gate.

| Comprobación | PASS solo si… | NEEDS_REVIEW si… | BLOCKED si… |
|---|---|---|---|
| G1: aprobación dependiente | Todas las aprobaciones son firmadas/verificadas, o todas las declaraciones son elegibles según acción, marcador y scope explícitos de la política canónica (`manifest.stack.approve` y `manifest.starter.none` solamente). Una declaración mantiene autenticidad no verificada. | Opt-in/scope ausente, acción fuera de la lista de declaraciones, firma/confianza no disponible. | Firma inválida, scope incorrecto, revocación, expiración o rol incompatible. |
| G2: prerrequisito G1 | G1 actual está READY. | G1 está NEEDS_REVIEW. | G1 tiene un control obligatorio fallido. |
| G2 local: autorización | Firma v2 válida o declaración v1 elegible para la autorización consolidada de implementación/inicialización, incluyendo todas las etiquetas de operaciones de la política. | Declaración histórica sin opt-in, scope incompleto o autenticidad que una política de riesgo superior requiera. | Acción fuera de scope, firma inválida, revocación o expiración. |
| G2 local: permiso efectivo | Observación vigente confirma escritura efectiva en la raíz del proyecto. | Observación no disponible o anticuada. | Host deniega acceso o identidad/recurso no coincide. |
| G2 GitHub: desarrollo | Autorización exacta, rama en namespace permitido, identidad autenticada, recurso remoto coincidente y rol general de escritura observable habilitan solo `AUTHORIZED_TO_ATTEMPT`. | El proveedor no expone el permiso exacto; `effective_permission` queda `unknown`, `G2-EFFECTIVE-PERMISSION` queda `NEEDS_REVIEW` y no se afirma gate `READY`. | Identidad, repo o rama distintos; rol observado de solo lectura; denegación. |

G2 solo puede ser READY si todas las condiciones aplicables pasan. La respuesta conserva `authorization_granted: false`; READY no ejecuta acciones. G0/G3 no cambian y G4/G5 siguen no implementados.

No se modifica G0/G3; G4/G5 siguen no implementados.

## Vigencia, revocación, cambios y replay

* El digest estable cubre solo el scope material, no HEAD ni commits rutinarios. Cambios de proyecto, plan/tareas, ejecutor, operaciones, presupuesto, destino/rama o restricciones requieren otro digest/aprobación.
* La revocación debe tener evidencia autenticada independiente. Un campo editable en el mismo JSON de aprobación no basta.
* La expiración se calcula contra una fuente de tiempo confiable. Si el reloj o la vigencia de la política no pueden verificarse, el estado es NEEDS_REVIEW.
* Aprobaciones de rutina se reutilizan dentro del conjunto finito de tareas/operaciones autorizadas. Merge, release, producción, destrucción y gasto requieren autorización fresca, específica y ligada a una operación.
* Un ledger en Git detecta repeticiones locales, pero no evita replay si se copia o reescribe el historial. Una garantía de uso único entre clones exige estado monotónico fuera del control del agente o autorización fresca del host/proveedor. Sin ello, no se afirma prevención global de replay.
* La revalidación reduce ventanas de carrera, pero no elimina carreras del sistema operativo, del proveedor, de la red ni del mismo usuario.

## Compatibilidad

* No alterar ni reescribir registros v1. Siguen siendo legibles como declaraciones históricas y el resultado actual DECLARATION_VALID no pasa a significar autenticación.
* v1 puede ser base declarativa únicamente para acciones enumeradas bajo DC-046 y con marcador/scope exactos. Para otras acciones o una clase que exija firma, v1 sigue en NEEDS_REVIEW.
* v2 se introduce con versión de esquema y canonicalización explícitas. No se interpretan campos ausentes como verificados y no se hace migración automática.
* Approval verification result 1.2.0 informa política canónica y su digest, `authorization_basis`, autenticidad, permiso y `readiness: NOT_EVALUATED`. Ningún resultado se llama `authorization_granted`.

## UX y CLI mínimos autorizados

1. El PO define un scope material de sprint/tareas, operaciones, ejecutor, rama y límites.
2. Se firma el payload canónico una vez fuera del agente; se reutiliza dentro del scope sin repetir firma por tarea/commit.
3. `specforge approval digest` prepara el digest material; `specforge approval verify` valida payload, firma, rol, trust, revocación, vigencia y request actual.
4. `specforge permission inspect` observa filesystem local o GitHub sin revelar credenciales.
5. `specforge readiness evaluate` revalida los checks G1/G2 aplicables; READY no concede permiso.
6. Las operaciones de riesgo 3 requieren una aprobación fresca y el host conserva autoridad.

La interfaz se limita a `approval digest`, `approval verify`, `permission inspect` y `readiness evaluate`; no hay daemon, dashboard, ejecución de operaciones ni administración automática de claves.

## Estado de implementación Sprint 008

La implementación local añade contratos v2 para aprobación, confianza externa, solicitud y resultado de verificación, observación de permisos y resultado de digest. `approval verify` valida la firma detached OpenSSH, el principal/rol en la política externa, la revocación, la vigencia, el repositorio, la rama actual, el presupuesto y el sprint/tarea solicitado. El registro v1 conserva `DECLARATION_VALID` y sigue sin resolver autenticidad.

G1 pasa si cada aprobación dependiente es `VERIFIED_VALID` o una declaración elegible por la política canónica para una decisión local permitida; las declaraciones no autenticadas conservan esa condición visible. G2 revalida el scope exacto y, para implementación/inicialización local, exige observación vigente de escritura efectiva en la raíz. Para push/Draft PR de desarrollo puede declarar por separado `AUTHORIZED_TO_ATTEMPT` tras los prechecks cuando exista rol general observable; el permiso efectivo exacto permanece `unknown` y el check del permiso mantiene `NEEDS_REVIEW`. Merge/release/producción/gasto/destrucción quedan en el camino de firma y autorización específica. La evidencia de permisos no es una concesión; todos los reportes mantienen `authorization_granted: false`.

La frontera local comprueba rutas no enlazadas, propiedad y permisos POSIX de política, firmantes y revocaciones; no enumera ACL extendidas, no resiste a root ni a todo proceso del mismo usuario, y devuelve `NEEDS_REVIEW` si no puede establecer esa frontera. Los adaptadores son solo filesystem y GitHub. `G0` y `G3` no se modifican; `G4/G5` siguen no implementados. La cobertura se limita a los patrones y superficies descritos; no es IAM ni una auditoría de seguridad integral.

Las pruebas sintéticas de G1/G2 ejercitan los motores con firmas efímeras y un límite de confianza host-revisado simulado. No equivalen a una clave real del Product Owner ni a permisos reales de un proveedor. En el entorno actual no se instaló una trust policy protegida ni se usaron claves del propietario.

## Caso real previsto

MCP Redis queda como caso de aceptación futuro, solo de lectura en esta fase. Sus artefactos históricos no se copian ni se modifican. El informe separado [MCP Redis: migración y validación](../operations/sprint-008-mcp-redis-discovery.md) marca explícitamente qué resultados son reportados y qué verificaciones están pendientes.

## Estado de aceptación y publicación

La autorización de implementación del Product Owner para S008-01..06 y CA-008-01..08 está en [registro canónico](../operations/authorizations/sprint-008-product-owner-approval.md). No añade DC ni altera AC-001..AC-011, DC-001..DC-044, CACCP o el tag `v0.1.0`. La publicación de rama queda condicionada al control vigente `public_distribution_authorized: false`; el código nuevo no se autoaprueba. MCP Redis permanece read-only y su publicación requiere autorización separada. La aceptación de este diseño y las pruebas locales no constituyen aceptación arquitectónica independiente.

**Estado tras DC-046:** el Product Owner autorizó la política proporcional y la implementación mínima en CF-006/CF-011, G1/G2 y contratos. CA-008-08 sigue pendiente hasta una operación real autorizada en MCP Redis; no se ha ejecutado ni modificado ese repositorio. El contenido histórico sobre distribución pública previo a DC-045 se conserva como historial y no determina los permisos de este cambio. S008 sigue sujeto a revisión independiente; esta actualización no acepta el sprint ni la implementación.
