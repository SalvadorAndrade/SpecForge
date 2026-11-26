# ADR propuesta 0003 — Licencia

Estado: decisión DC-012 aprobada; selección de licencia pública diferida hasta después de validar Core mediante Numera MX. El repo de SpecForge permanece privado y la distribución pública no está autorizada. La tabla es comparativa, no constituye una selección ni asesoría legal.

| Opción | Efecto general al distribuir framework | Trade-off |
|---|---|---|
| MIT | Permisiva; conservar copyright/licencia. | Muy sencilla; no expresa grant de patentes como Apache-2.0. |
| Apache-2.0 | Permisiva con grant/terminación de patentes, NOTICE y aviso de cambios. | Términos explícitos de patentes; más avisos. |
| GPL-3.0 | Copyleft sobre obras combinadas/modificadas distribuidas según términos; facilitar fuente y libertades a receptores. Venta comercial permitida bajo GPL. | Reciprocidad; puede restringir embedding según forma de combinación/distribución. |
| AGPL-3.0 | Copyleft GPL con obligación adicional de ofrecer fuente de versión modificada a quienes interactúan por red. | Reciprocidad para servicio remoto; puede reducir adopción propietaria. |
| Propietaria | Derechos reservados salvo concesiones contractuales. | Control, pero barrera de permiso y gestión legal; necesita modelo comercial definido. |

## Decisión vigente — DC-012

No se selecciona MIT, Apache-2.0, GPL-3.0, AGPL-3.0 ni licencia propietaria en este sprint. La selección se revisará solo después de validar SpecForge Core mediante el piloto Numera MX y antes de cualquier distribución pública. Mientras tanto, SpecForge se mantiene privado; no se agrega un archivo de licencia, no se habilitan forks/contribuciones públicas por inferencia y no se autoriza distribuir el framework ni sus artefactos. La titularidad y derechos de terceros permanecen sujetos a los términos aplicables.

La validación del piloto no crea automáticamente una licencia. El Product Owner debe registrar una decisión separada con intención de distribución, modelo de contribuciones, materiales de terceros y revisión legal previa a publicar.

Separar licencias: (1) SpecForge original; (2) dependencias/skills/templates terceros con licencias/notices individuales; (3) licencia de cada proyecto generado independiente, configurable por owner; (4) política de contribuciones/CLA; (5) licencia de docs/assets puede diferir. Nunca transferir licencia del framework automáticamente al output generado ni borrar términos de terceros.

Fuentes oficiales: OSI https://opensource.org/licenses ; MIT https://opensource.org/license/mit ; Apache https://www.apache.org/licenses/LICENSE-2.0 ; GNU GPL FAQ https://www.gnu.org/licenses/gpl-faq.html ; AGPL overview https://www.gnu.org/licenses/agpl-3.0.en.html . Un identificador no determina por sí mismo el resultado legal de una combinación concreta. La revisión final de elección y distribución queda para después de la validación del piloto.
