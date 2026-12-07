# Threat model — aprobación y permiso efectivo

**Estado:** límites de diseño aceptados para Sprint 008; describe riesgos residuales y no es una evaluación de seguridad integral.
**Ámbito:** resolución verificable de aprobaciones y G1/G2 en Core local-first.
**Fuera de alcance:** IAM empresarial, servicio central, ejecución remota, G3/G4/G5 y enforcement del host.

## Implementación acotada de Sprint 008

El módulo local `approval_engine` y los contratos asociados implementan verificación v2 con `ssh-keygen -Y verify`, digest canónico, principal/rol confiables, vigencia, revocación, proyecto/repositorio, destino/rama, operación, presupuesto y contexto de sprint/tarea. Los registros v1 permanecen declaraciones sin autenticidad elevada.

El adaptador filesystem observa permiso efectivo de una ruta dentro del repositorio usando acceso efectivo del proceso; el adaptador GitHub observa la cuenta `gh`, rol de repositorio y endpoints de reglas/protección cuando están disponibles. Ninguno escribe ni concede permisos. Roles generales de GitHub no bastan para declarar permitido un push, PR, merge o deploy. G1/G2 conservan `NEEDS_REVIEW` ante evidencia insuficiente.

Las verificaciones OpenSSH y las resoluciones positivas G1/G2 se probaron con datos sintéticos. El test positivo simula que el administrador del host verificó la frontera del trust store; no usa ni representa una clave real del Product Owner. En esta instalación no se configuró trust root persistente. La inspección de ACL extendidas y garantías contra administradores/root quedan fuera de la capacidad implementada.

## Activos

* Intención y alcance de la aprobación del Product Owner.
* Identidad y rol del aprobador, ejecutor y revisor independiente.
* Identidad del proyecto/repositorio, plan, tarea, destino, rama y operaciones permitidas.
* Presupuesto y límites de ejecución.
* Vigencia, revocación y uso permitido de cada aprobación.
* Observaciones de ACL/permiso del host o proveedor.
* Resultados reproducibles de G1/G2 y evidencia que consume un revisor.

## Límites de confianza

| Límite | A través de él puede llegar… | Regla |
|---|---|---|
| Chat/agente → archivo de proyecto | Declaraciones, prompts, roles, JSON o documentación editables | No son autenticación, permisos ni fuente de confianza. |
| Repositorio del proyecto → política de confianza | Cambios al proyecto o artefactos de aprobación | El proyecto no puede reemplazar las claves confiables, revocaciones o política externa. |
| Agente → firma | Solicitud de firma o uso de una clave | La operación de firma necesita confirmación/protección fuera del control unilateral del proceso agente. |
| CLI local → host | Intento de leer, escribir o ejecutar | Readiness no equivale a permiso efectivo; el host aplica su propio ACL. |
| Adaptador → proveedor | Evidencia de identidad/permisos mediante API o sesión | Registrar principal, recurso, operación, hora y frescura. No persistir credenciales. |
| Aprobador → ejecutor | Delegación de tareas | La delegación no puede exceder proyecto, plan, operaciones, destino, presupuesto ni vigencia aprobados. |

## Amenazas y tratamiento propuesto

| Amenaza | Ejemplo de riesgo | Tratamiento propuesto | Riesgo residual |
|---|---|---|---|
| Suplantación de rol | JSON afirma product_owner, aunque lo creó el implementador. | Verificar firma con clave mapeada externamente a principal/rol. | La asignación de clave a persona/rol depende del administrador de confianza. |
| Sustitución de trust store | El mismo agente cambia la lista de claves confiables junto con la aprobación. | Guardar política fuera del repo y restringirla con otra identidad/medio del sistema operativo. | En una única cuenta con los mismos permisos, el aislamiento no se puede garantizar solo con archivos. |
| Cambio o replay de aprobación | Reutilizar una aprobación para otra rama, repo o destino. | Firma sobre payload canónico; digest exacto de sujeto; destino/operaciones explícitos; id de operación; vigencia. | Un ledger local copiable no prueba uso único global; acción sensible requiere confirmación fresca o estado externo confiable. |
| Cambio después de aprobar | Plan, tarea, presupuesto o destino cambia después de la firma. | Volver a calcular digest y revalidar todos los campos justo antes de la operación. | Un cambio concurrente posterior a la última lectura sigue dentro de límites de plataforma/OS. |
| Revocación falsificada u oculta | El autor edita el JSON o usa una copia de trust store sin revocación. | Revocación firmada fuera del proyecto, lista/KRL vigente y evidencia de frescura. | Operación offline no puede saber de una revocación no sincronizada; resultado debe ser revisión/bloqueo. |
| Caducidad por reloj incorrecto | Aprobación expirada parece vigente por reloj atrasado. | Evaluar fuente/hora de confianza y vigencia de trust policy. | Sin fuente confiable, el estado queda NEEDS_REVIEW. |
| Permiso cambiado o confundido | Token distinto, rol retirado, repositorio o rama equivocados. | Adaptador observa principal/recurso/acción actuales; revalidación en el host antes de efecto. | Una respuesta de API puede quedar obsoleta inmediatamente; no sustituye permiso en el momento de ejecución. |
| Aprobador y ejecutor coludidos/autocertificación | El implementador produce tanto el cambio como su aceptación. | Identidades distintas por política; firma independiente sobre evidencia y revisión. | La clave compartida o suplantación en el equipo no se resuelve solo con roles declarados. |
| Replay de acción externa | Repetir push/merge/release desde una autorización vieja. | Efectos sensibles requieren una aprobación fresca de una sola operación; autorización ligada a destino/operación y host revalida. | No hay prevención global de replay en clones/offline; la protección final la aplica host/proveedor. |
| Falsedad de proveedor | Reporte de adapter reutiliza resultado de otro repo o fecha. | Evidencia del adaptador enlaza repo, principal, acción, fuente y momento; validar esquema y origen. | Un adaptador local podría estar comprometido; la salida no es atestación del host. |
| Filtración de secretos | Clave, token o autorización sensible termina en Git o logs. | No serializar valores secretos; secretos fuera del repositorio; redacción de errores/logs. | Riesgos de malware, capturas del host o configuraciones externas no los elimina Core. |
| Confusión de firma | Firma válida para otro uso se acepta como una aprobación. | Namespace/uso de firma específico y payload con tipo/versionado fijo. | La lógica de verificación y canonicalización aún requiere revisión y pruebas independiente. |
| Exceso de presupuesto | Aprobación concede monto amplio o total ilimitado. | Monto exacto con moneda, límite por tarea/período y validación de acumulado; valor UNKNOWN no equivale a cero. | Cuotas y billing efectivos requieren telemetría del proveedor. |
| Restricción firmada sin intérprete | `restrictions.items` contiene una obligación que el motor ignora y aun así valida el scope. | Gramática positiva limitada; `note:` es documental, tokens reconocidos se evalúan, y cualquier otro requisito se mantiene NEEDS_REVIEW. | La gramática es deliberadamente acotada; nuevos tokens requieren revisión de contrato y regresiones. |
| Ejecutable sustituido por PATH | Un `gh` falso reporta otra identidad o un `ssh-keygen` sustituido responde éxito. | Resolver a ruta absoluta, validar archivo/directorios OS-owned y no escribibles por grupo/otros; ejecución sin shell y PATH reducido. | No cubre root, kernel comprometido, ACL extendidas no observadas ni carreras adversariales de filesystem. |
| Permiso GitHub confundido con operación permitida | Un rol `admin`/`push` o repo vacío se trata como permiso exacto para una rama. | La observación se rotula PRE_EXECUTION/NOT_ATTEMPTED y las operaciones positivas no pasan sin evidencia aplicable; GitHub decide al ejecutar. | GitHub no ofrece un preflight universal que garantice el permiso futuro exacto. Una operación autorizada puede fallar por scopes/políticas cambiantes. |

## Requisitos mínimos de mitigación

1. No confiar en un booleano verified ni en una firma cuya clave no tenga política externa.
2. Mantener autorización, autenticidad, permiso efectivo, readiness y aceptación independientes.
3. Firmar contenido canónico con separación de dominio; verificar firma con herramienta criptográfica mantenida, no código propio.
4. Mantener claves privadas, tokens, trust store y estado sensible fuera del proyecto.
5. Volver a validar aprobación y permisos antes del efecto; denegación prevalece sobre autorización declarada.
6. Datos o trust policy vencidos, no observables o contradictorios llevan a NEEDS_REVIEW; fallas obligatorias/denegaciones llevan a BLOCKED.
7. Merge, release, producción y acciones destructivas necesitan aprobación separada y fresca, además de permisos del host.
8. Si no puede establecerse una frontera del sistema operativo entre agente y trust store, documentar que la identidad es reportada/declarativa y no resolver autenticidad.

## Límites de assurance

Esta propuesta no garantiza que una persona real controle una clave, no impide que un usuario con privilegios administrativos modifique su propio entorno, no fija ACL del proveedor, no prueba la frescura de una API fuera de su ventana de observación y no impide un acto externo posterior. Verificar una firma prueba correspondencia criptográfica del contenido con una clave pública; la identidad y autoridad son derivadas de la política de confianza, que también necesita protección. Los gates nunca son una frontera de seguridad del host.

La inspección GitHub actual es evidencia previa y nunca un resultado de operación: `evidence_stage=PRE_EXECUTION`, `operation_outcome=NOT_ATTEMPTED`, `permission_granted=false`. Para evitar un bloqueo circular, el gate no ejecuta acciones ni concede permisos; una autorización firmada exacta puede habilitar que un operador autorizado decida intentar la operación por separado. La respuesta de GitHub es la decisión efectiva para ese intento y se registra como evidencia posterior. Si la evidencia posterior no permite verificar el efecto y actor requeridos, la decisión permanece NEEDS_REVIEW. Creación de repositorio no se preautoriza por un 404.

La verificación de herramientas requiere rutas OS-owned según el modelo POSIX implementado. Instalaciones de `gh` gestionadas por el usuario (por ejemplo, rutas modificables por el mismo principal) no autentican identidad; se informa UNKNOWN/NEEDS_REVIEW. `filesystem.read` observa `R_OK` sobre un objetivo existente; no prueba lectura de objetivos ausentes.

## Material de referencia revisado

* [OpenBSD ssh-keygen(1)](https://man.openbsd.org/ssh-keygen.1): firmas de datos OpenSSH, namespace, allowed signers y archivo de revocación.
* [Git verify-commit](https://git-scm.com/docs/git-verify-commit): verifica una firma de commit; una firma de commit no define por sí sola el alcance de aprobación del proyecto.
* [GitHub: verificación de firmas de commits](https://docs.github.com/en/authentication/managing-commit-signature-verification/about-commit-signature-verification): GitHub ofrece estados de firma para commits/tags, pero no transforma el commit en prueba de permisos actuales del proceso.
* [GitHub REST API: revisiones de pull request](https://docs.github.com/en/rest/pulls/reviews): los registros pueden atribuir una revisión a una cuenta y a un commit; esa evidencia es específica de la plataforma y no autentica por sí sola el rol de Product Owner en SpecForge.

Fuentes oficiales consultadas el 2026-12-04. Las páginas y la capacidad local instalada deben volver a identificarse al iniciar una futura implementación.
