# CACCP — Cross-Agent Context Continuity Protocol

**Fuente normativa canónica:** este documento define la continuidad verificable entre sesiones. [AGENTS.md](../../AGENTS.md), las instrucciones de Claude Code (cuando exista `CLAUDE.md`), el [protocolo de handoff](handoff.md) y las [operaciones de Context Engine](../../docs/operations/context-engine.md) remiten aquí y no duplican la política.

CACCP establece prácticas de lectura y persistencia sobre Git y el Context Engine existente. No agrega un servicio, motor autónomo, hook, proveedor ni permiso. Git y los artefactos versionados siguen siendo la fuente de verdad.

## Reglas

| ID | Regla |
|---|---|
| CACCP-001 | Git es la fuente de verdad del proyecto. El chat es una interfaz de trabajo, no el registro canónico. |
| CACCP-002 | Ninguna conversación es indispensable para recuperar el estado: persistir el alcance y evidencia suficiente en Git. |
| CACCP-003 | Al iniciar una sesión de trabajo, recuperar y verificar contexto antes de planear o modificar archivos. |
| CACCP-004 | Crear checkpoints después de hitos relevantes: cambios de arquitectura, tareas significativas, validaciones importantes y entregas de revisión. No crear uno después de cada interacción. |
| CACCP-005 | Cuando sea posible, persistir antes de una interrupción, compactación o cambio de sesión. No asumir ni prometer que un agente puede anticipar cuándo ocurrirá compactación. |
| CACCP-006 | Los handoffs usan roles e identificadores lógicos neutrales al proveedor. No lanzan otros agentes ni dependen de uno específico. |
| CACCP-007 | Verificar identidad del repositorio, rama, HEAD, digest del puntero y checkpoint, hashes de referencias y relaciones Git relevantes. |
| CACCP-008 | Etiquetar evidencia como **ejecutada**, **verificada**, **reportada** o **pendiente**. No presentar el reporte de otro actor como ejecución propia. |
| CACCP-009 | Checkpoints, handoffs, perfiles y declaraciones de aprobación no conceden permisos. La autorización del PO y los permisos efectivos del host o plataforma se verifican por separado. |
| CACCP-010 | Registrar siguiente actividad concreta, alcance vigente, restricciones, autorizaciones pendientes, bloqueos y propietario de cada pendiente. |
| CACCP-011 | Minimizar el contexto persistido; no copiar transcripciones, secretos ni información confidencial innecesaria. No repetir investigaciones cuya evidencia vigente ya fue verificada. |
| CACCP-012 | Diseñar los artefactos para que otro proceso, conversación o agente pueda recuperarlos y verificar referencias sin memoria del emisor. |

## Clasificación de evidencia

- **Ejecutada:** el actor que registra la evidencia ejecutó el comando, prueba o acción y conserva su salida o resultado identificable.
- **Verificada:** se comprobó identidad, digest, referencia, relación Git u otro resultado reproducible contra el repositorio. La verificación no equivale a aceptación arquitectónica.
- **Reportada:** el PO u otro agente comunicó el resultado; el receptor no lo ha reproducido. Conservar quién lo reportó y no elevarlo a evidencia ejecutada.
- **Pendiente:** aún no se ejecutó o verificó; indicar responsable, fase y condición de finalización.

## Modalidades de transferencia y recuperación

CACCP usa tres modalidades sobre los contratos existentes de checkpoint y handoff. Son formas de transportar o recuperar contexto; no añaden un motor, formato canónico, autenticación ni permiso.

| Modalidad | Uso | Información mínima | Verificación y límites |
|---|---|---|---|
| **Bootstrap Transfer** | Obligatoria al iniciar la primera colaboración entre un emisor y un agente receptor en un proyecto. | Resumen breve derivado del checkpoint/handoff vigentes: identidad de proyecto y repositorio, rama/HEAD y PR cuando aplique, sprint/tarea, objetivo y alcance, decisiones pertinentes, trabajo completado, evidencias con su clasificación, restricciones, bloqueos y siguiente actividad. | El emisor etiqueta lo ejecutado, verificado, reportado y pendiente. El resumen apunta a los artefactos fuente; no los sustituye ni se convierte en una fuente de verdad nueva. |
| **Remote Recovery** | Modalidad preferida en colaboraciones posteriores cuando el receptor puede leer la rama autorizada. | `current.json`, checkpoint, handoff y solo las referencias necesarias para la actividad. | El receptor vuelve a comprobar identidad, rama/HEAD, digests, hashes y relaciones Git. Acceso remoto de lectura no demuestra permiso de escritura. |
| **Fallback Transfer** | Alternativa cuando el repositorio, la rama o las herramientas necesarias no permiten recuperar/verificar la fuente remota. | El mismo resumen estructurado mínimo, más la fuente/revisión disponible, fecha de observación y lista concreta de artefactos y datos no verificables. | Lo no contrastado permanece **reportado** o **pendiente**; no se declara `READY` por el mero transporte ni se permite una operación que dependa de evidencia ausente. Al volver el acceso, se reconcilia desde Git sin reescribir el fallback ni el historial. |

En la primera colaboración se entrega Bootstrap Transfer y, si hay acceso, el receptor continúa con Remote Recovery antes de ejecutar trabajo. Después se prefiere Remote Recovery; solo si no está disponible se usa Fallback Transfer. En cualquier modalidad se comparte el contexto mínimo suficiente, nunca una transcripción completa por defecto.

Las tres modalidades son independientes de: (1) autorización del Product Owner, (2) autenticidad del aprobador o de la evidencia, (3) permiso efectivo del host/proveedor y (4) aceptación independiente. Leer un checkpoint no autoriza a editar; un hash correcto no autentica su origen; un handoff no amplía el alcance ni concede operaciones.

## Recuperación al iniciar una sesión

1. Confirma el checkout, remoto `origin`, identidad del repositorio, rama y HEAD. Revisa `git status`; conserva los cambios locales y no los descartes ni guardes automáticamente.
2. Identifica si esta es la primera colaboración del receptor en este proyecto o una continuación, y cuál rama y PR están autorizados. `main` puede reflejar el último sprint cerrado mientras una rama `feature` contiene el sprint activo. No deduzcas que `main` es el contexto más reciente.
3. En la primera colaboración, entrega Bootstrap Transfer. En continuaciones, usa Remote Recovery como preferida; sincroniza referencias (`git fetch origin`) o consulta el repositorio mediante acceso GitHub autorizado. Confirma el HEAD remoto de la rama y del PR; una referencia local `origin/*` por sí sola puede estar desactualizada. Si no se puede recuperar la fuente, usa Fallback Transfer y enumera las verificaciones pendientes.
4. Lee `.specforge/context/current.json`; sigue su ID a `.specforge/context/checkpoints/<id>.json`. Comprueba que el SHA-256 de los bytes del checkpoint coincide con `checkpoint_sha256`.
5. Ejecuta `specforge restore --json` y `specforge context-audit --json` cuando exista un checkout y CLI disponibles. Ejecuta `specforge handoff show <id> --json` para el handoff vigente. Confirma rama, identidad, commit, referencias documentales y estado del árbol.
6. Compara los SHA-256 de todas las referencias documentales con sus bytes actuales. Verifica la existencia del commit y la relación Git si se usan referencias a commits. Lee las decisiones y el sprint aplicables.
7. Distingue trabajo local, comprometido y disponible en el remoto. Un checkpoint local no publicado no se puede recuperar automáticamente desde otra sesión remota.
8. Informa los resultados y las verificaciones imposibles. Continúa solo dentro del alcance y autorizaciones vigentes.

Si hay varios PR, ramas o checkpoints candidatos y la autorización vigente no permite distinguirlos, no selecciones uno por parecido de título; solicita al PO identificar el autorizado.

## Política de persistencia y handoff

Guarda checkpoints para hitos relevantes, no para cada mensaje. Antes de ceder el trabajo, registra el commit de contexto (no el commit futuro que contendrá el checkpoint), los cambios persistidos y no persistidos, pruebas realmente ejecutadas, pendientes, bloqueos, restricciones y siguiente paso exacto. El commit que contiene el checkpoint se deriva de Git después de persistirlo.

Los artefactos históricos son inmutables. Usa el Context Engine para crear el checkpoint/handoff vigente; no edites a mano los JSON, `current.json` ni el Markdown generado. Los resultados futuros no se anotan como trabajo perdido. No afirmes que restore recupera código sin guardar.

El handoff transmite información y alcance documentado, no autoridad. Cada destinatario debe revalidar proyecto, rama, HEAD, digest, referencias y vigencia antes de actuar.

## Procedimientos por agente

### Codex con checkout local

Desde la raíz confirmada del repositorio, usa `git status --short --branch`, `git remote get-url origin`, `git fetch origin` cuando esté autorizado y compara el HEAD de la rama autorizada. Ejecuta `specforge restore --json`, `specforge context-audit --json` y `specforge handoff show <id> --json`; lee documentos referenciados y confirma sus digests antes de editar.

### Claude Code con checkout local

Sigue los mismos pasos locales y las mismas condiciones de autorización. Lee `AGENTS.md` y este protocolo antes de trabajar. `CLAUDE.md` es solo un adaptador; no reemplaza el registro ni las comprobaciones de Git. La paridad empírica completa entre Codex y Claude no se afirma antes de Sprint 006.

### ChatGPT con GitHub autorizado y sin terminal local

Usa únicamente el repositorio privado y la cuenta GitHub autorizados en la solicitud actual. No supongas acceso al filesystem local ni a una terminal. Consulta rama, PR y commit autorizados; inspecciona `main` y la rama activa por separado. Obtén `.specforge/context/current.json`, el checkpoint indicado, el handoff y cada documento vinculado desde la misma rama. Verifica digests sobre bytes exactos si la herramienta permite hacerlo; si no, reporta la limitación y clasifica la verificación como pendiente, no como `READY`. Comprueba que el checkpoint/PR corresponde al alcance autorizado y que el handoff no amplía permisos. Si la rama autorizada o el PR no pueden determinarse de forma única, solicita aclaración al PO.

## Estado de continuidad conocido

- El PO **reportó favorablemente** recuperación de contexto desde una nueva sesión de Codex. En esta anotación el resultado es **reportado**, no una repetición ejecutada por el implementador.
- La recuperación entre conversaciones distintas de ChatGPT con GitHub autorizado no está demostrada independientemente.
- No se afirma paridad empírica Codex/Claude antes de Sprint 006.
