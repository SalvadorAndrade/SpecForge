# Readiness — Sprint 008

- **Estado del sprint:** ACTIVE.
- **Readiness global del framework:** BLOCKED; no se modifica.
- **Readiness de implementación de Sprint 008:** NEEDS_REVIEW para uso real de aprobaciones y operaciones de repositorio hasta que exista una frontera de confianza del host y observaciones del recurso concretos.
- **Autorización:** implementación local y revisión; no merge, v0.1.1, cierre, MCP Redis, Sprint 009 o Advanced.

## Evidencia de la implementación

| Control | Resultado observado |
|---|---|
| OpenSSH | ssh-keygen -Y sign/verify disponible y probado con clave sintética efímera. No se usó una clave del Product Owner. |
| Política de confianza real | No configurada. Los archivos temporales del test son del mismo UID y el motor devuelve NEEDS_REVIEW; el test positivo de los gates sustituye explícitamente la observación del límite por una política sintética revisada. |
| G1 — firma y scope sintéticos | La prueba integrada usa el validador real, un manifiesto sintético y firma OpenSSH temporal. El check de aprobación y G1 llegan a PASS/READY bajo el límite de confianza simulado. No autentica a un propietario real. |
| G2 — implementación local sintética | La prueba integrada atraviesa G1 real, verificación real de aprobación y check de permiso local por ruta; un fixture de permiso explícitamente sintético permite READY. Sin solicitud de permiso, el mismo caso queda NEEDS_REVIEW. authorization_granted sigue false. |
| G2 — GitHub | Se ejercitó el resultado UNKNOWN cuando gh no está disponible y NEEDS_REVIEW cuando no se demuestra permiso para la operación. Ninguna operación remota se intentó. |
| G0/G3/G4/G5 | G0 y G3 no fueron rediseñados. G4/G5 continúan no implementados/bloqueados. |

Los estados READY anteriores pertenecen a fixtures sintéticos; no son la readiness real de SpecForge, MCP Redis o de un proyecto del Product Owner. READY no autoriza ni ejecuta operaciones.

## Condiciones antes de uso real

1. El administrador del host debe instalar una política allowed_signers y revocaciones protegidas fuera de la escritura del agente y del proceso; si la plataforma no demuestra esa frontera, el resultado permanece NEEDS_REVIEW.
2. El Product Owner debe firmar el scope real con una identidad cuya clave pública y rol estén registrados por esa política.
3. El ejecutor debe proporcionar la solicitud exacta del proyecto, repositorio, sprint/tarea, operación, rama/destino y presupuesto.
4. Para una operación GitHub, la identidad y los permisos observables deben corresponder al repositorio/recurso exacto. admin o push general no bastan; la autoridad final sigue en GitHub.

No se configuraron claves, permisos, sesiones ni políticas persistentes durante esta implementación. No hay claves privadas ni tokens en el repositorio.
