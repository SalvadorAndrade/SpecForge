# ADR propuesta 0003 — Licencia

Estado: propuesta S001-04; no seleccionar licencia aún. PO decide. Repo privado y distribución pública no autorizada. Resumen informativo, no asesoría legal; revisar con asesor calificado previo a publicar.

| Opción | Efecto general al distribuir framework | Trade-off |
|---|---|---|
| MIT | Permisiva; conservar copyright/licencia. | Muy sencilla; no expresa grant de patentes como Apache-2.0. |
| Apache-2.0 | Permisiva con grant/terminación de patentes, NOTICE y aviso de cambios. | Términos explícitos de patentes; más avisos. |
| GPL-3.0 | Copyleft sobre obras combinadas/modificadas distribuidas según términos; facilitar fuente y libertades a receptores. Venta comercial permitida bajo GPL. | Reciprocidad; puede restringir embedding según forma de combinación/distribución. |
| AGPL-3.0 | Copyleft GPL con obligación adicional de ofrecer fuente de versión modificada a quienes interactúan por red. | Reciprocidad para servicio remoto; puede reducir adopción propietaria. |
| Propietaria | Derechos reservados salvo concesiones contractuales. | Control, pero barrera de permiso y gestión legal; necesita modelo comercial definido. |

Recomendación: diferir hasta que el PO defina distribución/colaboración. Si objetivo es adopción reutilizable, comparar MIT por sencillez y Apache por patentes con revisión legal. GPL/AGPL solo si reciprocidad es una intención. Propietaria solo con estrategia comercial clara. Esta es recomendación, no selección.

Separar licencias: (1) SpecForge original; (2) dependencias/skills/templates terceros con licencias/notices individuales; (3) licencia de cada proyecto generado independiente, configurable por owner; (4) política de contribuciones/CLA; (5) licencia de docs/assets puede diferir. Nunca transferir licencia del framework automáticamente al output generado ni borrar términos de terceros.

Fuentes oficiales: OSI https://opensource.org/licenses ; MIT https://opensource.org/license/mit ; Apache https://www.apache.org/licenses/LICENSE-2.0 ; GNU GPL FAQ https://www.gnu.org/licenses/gpl-faq.html ; AGPL overview https://www.gnu.org/licenses/agpl-3.0.en.html . Un identificador no determina por sí mismo el resultado legal de una combinación concreta.
