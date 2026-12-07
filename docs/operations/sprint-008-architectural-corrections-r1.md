# Sprint 008 — R1 architectural corrections

**Estado:** correcciones implementadas y validadas de forma focalizada; aceptación arquitectónica independiente pendiente.
**Alcance:** cuatro hallazgos de la revisión del PR #10; no modifica aceptación, gates no relacionados ni MCP Redis.
**Base revisada:** `a96bc87c7ce2817bd4da80b373cb73263ef2273f`.
**Presupuesto adicional:** USD 0.

## Disposición

| Hallazgo | Causa | Corrección acotada | Evidencia necesaria | Estado |
|---|---|---|---|---|
| P0 — Permisos GitHub | La API observa identidad, rol general y reglas disponibles, pero no puede garantizar scopes de token ni permiso exacto/futuro de una operación sobre una rama; 404 también puede significar inaccesible. | Formalizar cada inspección como `PRE_EXECUTION`/`NOT_ATTEMPTED`; readiness no transforma esa etapa en PASS; vincular `owner/repo` con el remoto actual; exigir rama en push/PR/merge/publicación; mantener permiso positivo no demostrado en `NEEDS_REVIEW`, incluso con `admin`/`push` y en repositorios vacíos. | Casos sintéticos de rol general, remoto distinto, repositorio vacío/no accesible, preflight positivo y contrato JSON; G2 no pasa con una observación positiva PRE_EXECUTION. | Implementado conservadoramente; el permiso exacto sigue sin demostrarse y queda `NEEDS_REVIEW` para decisión del revisor. |
| P1 — Restricciones firmadas | Una firma autenticaba bytes, pero no había intérprete de `restrictions.items`; valores arbitrarios podían quedar sin efecto. | Gramática positiva acotada. `note:<texto>` se reporta como documental; tokens reconocidos y `deny:<operation>` se evalúan; conflicto es `BLOCKED`; frase no reconocida/malformada es `NEEDS_REVIEW`. El resultado distingue listas documentales, evaluadas, no resueltas y conflictos. | Casos sintéticos de restricción documental, irrelevante, coincidente, desconocida y firma válida. | Implementado y verificado en pruebas focalizadas. |
| P1 — Cadena de confianza | `shutil.which` y ejecutar el resultado podían confiar en un wrapper seleccionado por PATH. | PATH solo sirve para localizar; se resuelve ruta absoluta y se comprueban archivo ejecutable regular, propiedad OS/root y cadena de padres no modificable por grupo/otros. Subprocess usa ruta absoluta, `shell=False` y PATH reducido. Rutas no confiables conservan `NEEDS_REVIEW`/`UNKNOWN`. | Regresión de ejecutable falso en ruta temporal, verificación OpenSSH y observación `gh`. | Implementado y verificado en pruebas focalizadas. |
| P2 — `filesystem.read` | La rama de lectura elegía `W_OK` salvo para `discovery.read`; además, un objetivo ausente podía heredar una observación del padre. | `discovery.read` y `filesystem.read` usan `R_OK`; carpetas requieren búsqueda (`X_OK`) y lectura de objetivo inexistente queda bloqueada. Escrituras de nuevos archivos requieren `W_OK|X_OK` en el directorio destino. | Regresiones de modo de acceso y destino inexistente. | Implementado y verificado en pruebas focalizadas. |

## P0: transición segura sin autoaprobación

El motor no implementa un ejecutor GitHub y no debe esperar que readiness pruebe una operación que todavía no ocurrió. La lectura previa nunca convierte `admin=true`, `push=true`, reglas observables o un repositorio vacío en `PASS`; el resultado es una evidencia temporal `PRE_EXECUTION` y `NOT_ATTEMPTED`.

Un actor autorizado puede, bajo aprobación firmada y explícita de scope/destino/operación/ejecutor/presupuesto, decidir por separado intentar la operación. Git/GitHub aplica las credenciales y reglas definitivas. El proveedor es la autoridad para aceptar o rechazar ese intento; su resultado se registra como evidencia posterior, no como grant de SpecForge. Una reevaluación solo resuelve el check si los artefactos posteriores verifican el efecto requerido; cuando no se puede atribuir o verificar suficientemente, permanece `NEEDS_REVIEW`. No se ejecuta nada desde `permission inspect` ni `readiness evaluate`. Para creación de un repositorio, un 404 es ambiguo y requiere autorización/resultado propios.

## Compatibilidad y límites

Los registros v1 y las decisiones DC-001..DC-045 permanecen intactos. Los resultados de observación de permiso y verificación de aprobación pasan explícitamente de 1.0.0 a 1.1.0; el request de inspección permanece 1.0.0. Los consumidores deben validar la versión nueva. La verificación de aprobación ahora incluye `restriction_evaluation`; cuando un token está sin resolver o contradice la operación, se conserva `authenticity: verified_signature_and_policy` y se devuelve NEEDS_REVIEW/BLOCKED, separando autenticidad del efecto permitido. La versión de producto no se incrementa ni se publica. El trust check es local y proporcional: no resiste root/kernel comprometido, no inspecciona todas las ACL extendidas y no elimina carreras hostiles de filesystem. `gh` instalado en una ruta gestionada por el mismo usuario puede ser rechazado aunque sea legítimo; el resultado se conserva UNKNOWN/NEEDS_REVIEW, no se reduce el control.

## Validación ejecutada — 2026-12-06

- **Ejecutado:** `PYTHONPATH=<worktree>/src python -m unittest tests.test_approval_engine -q`: 29 passed, 0 failed, 0 skipped. La versión base de esta clase en el HEAD de entrada tenía 22 métodos; se añadieron 7 regresiones focalizadas. No se ejecutó la suite completa, conforme al alcance autorizado.
- **Ejecutado:** `compileall` de `approval_engine.py`, `readiness.py` y `cli.py`.
- **Ejecutado:** la prueba de meta-validación comprobó los siete contratos Sprint 008, incluidos Approval Verification Result 1.1.0, Permission Observation 1.1.0 y Approval Evidence v2.
- **Ejecutado:** la clase focalizada incluye pruebas CLI de `approval verify` y `permission inspect`; la observación positiva ficticia de GitHub en etapa PRE_EXECUTION no resuelve G2.
- **Ejecutado:** seis enlaces Markdown locales de los cinco documentos R1; cero rotos.
- **Ejecutado:** `git diff --check`; limpio.
- **Ejecutado:** revisión de 12 rutas cambiadas con patrones dirigidos a tokens de proveedores comunes, claves privadas y rutas personales conocidas; cero coincidencias. No hay un escáner dedicado de secretos disponible en este entorno; esto no constituye una detección exhaustiva.
- **No ejecutado:** no hubo llamadas reales a GitHub API, no se probó una operación real y no se usaron credenciales; las respuestas GitHub son fixtures sintéticos. No se accedió ni modificó MCP Redis.

La suite completa previa de 322 pruebas es evidencia histórica del HEAD anterior; no se presenta como repetida ni necesaria para estos cambios focalizados. La versión de producto/tag `v0.1.0` no cambia y no se publica `v0.1.1`.
