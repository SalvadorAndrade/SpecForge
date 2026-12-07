# ADR propuesta 0003 — Licencia

Estado histórico: la decisión DC-012 difirió la licencia pública hasta la validación de Core mediante Numera MX. El Product Owner aprobó posteriormente DC-045 el 2026-12-05: MIT para el código original propio de SpecForge y distribución pública autorizada. Esta actualización no modifica tags/releases y no extiende MIT a materiales de terceros. La tabla conserva el análisis histórico y no constituye asesoría legal.

| Opción | Efecto general al distribuir framework | Trade-off |
|---|---|---|
| MIT | Permisiva; conservar copyright/licencia. | Muy sencilla; no expresa grant de patentes como Apache-2.0. |
| Apache-2.0 | Permisiva con grant/terminación de patentes, NOTICE y aviso de cambios. | Términos explícitos de patentes; más avisos. |
| GPL-3.0 | Copyleft sobre obras combinadas/modificadas distribuidas según términos; facilitar fuente y libertades a receptores. Venta comercial permitida bajo GPL. | Reciprocidad; puede restringir embedding según forma de combinación/distribución. |
| AGPL-3.0 | Copyleft GPL con obligación adicional de ofrecer fuente de versión modificada a quienes interactúan por red. | Reciprocidad para servicio remoto; puede reducir adopción propietaria. |
| Propietaria | Derechos reservados salvo concesiones contractuales. | Control, pero barrera de permiso y gestión legal; necesita modelo comercial definido. |

## Decisión histórica — DC-012

No se selecciona MIT, Apache-2.0, GPL-3.0, AGPL-3.0 ni licencia propietaria en este sprint. La selección se revisará solo después de validar SpecForge Core mediante el piloto Numera MX y antes de cualquier distribución pública. Mientras tanto, SpecForge se mantiene privado; no se agrega un archivo de licencia, no se habilitan forks/contribuciones públicas por inferencia y no se autoriza distribuir el framework ni sus artefactos. La titularidad y derechos de terceros permanecen sujetos a los términos aplicables.

La validación del piloto no crea automáticamente una licencia. El Product Owner debe registrar una decisión separada con intención de distribución, modelo de contribuciones, materiales de terceros y revisión legal previa a publicar.

Separar licencias: (1) SpecForge original; (2) dependencias/skills/templates terceros con licencias/notices individuales; (3) licencia de cada proyecto generado independiente, configurable por owner; (4) política de contribuciones/CLA; (5) licencia de docs/assets puede diferir. Nunca transferir licencia del framework automáticamente al output generado ni borrar términos de terceros.

## Decisión vigente — DC-045

El Product Owner aprobó MIT para el código original propio de SpecForge y autorizó su distribución pública el 2026-12-05. El Product Owner declaró que cuenta con los derechos necesarios y confirmó que se respetarán las licencias y atribuciones de terceros. DC-045 sustituye DC-012 solo en esta cuestión; no altera el historial ni los artefactos del tag/release `v0.1.0`.

`LICENSE` contiene el texto estándar MIT para el código original propio de SpecForge. La selección no concede derechos sobre código, documentación, marcas, skills, starters, dependencias, fixtures o assets de terceros; sus licencias y avisos se conservan. `THIRD_PARTY_NOTICES.md` identifica el alcance conocido del código fuente incorporado. La revisión aquí documentada refleja la autorización del Product Owner y no es una auditoría legal independiente.

La rama pública de revisión no cambia los hallazgos históricos del [audit de publicación](../../operations/public-readiness-audit.md): metadatos de autor en historia existente, coincidencias sintéticas en pruebas, límites de escaneo y servicios de Secret Scanning/Dependabot deshabilitados permanecen como hechos históricos no resueltos. No se reescribe historia ni se retira la evidencia.

Fuentes de la comparación histórica: OSI https://opensource.org/licenses ; MIT https://opensource.org/license/mit ; Apache https://www.apache.org/licenses/LICENSE-2.0 ; GNU GPL FAQ https://www.gnu.org/licenses/gpl-faq.html ; AGPL overview https://www.gnu.org/licenses/agpl-3.0.en.html . Un identificador no determina por sí mismo el resultado legal de una combinación concreta. DC-045 es la decisión vigente para el alcance de distribución del código propio; cualquier cambio de ese alcance requiere una nueva decisión.
