# Preparación de publicación pública — revisión privada

**Estado: PREPARACIÓN; no autoriza publicación.** Al 4 de diciembre de 2026, `SalvadorAndrade/SpecForge` sigue privado, PR #9 sigue abierto en Draft y no se modificaron visibilidad, tags, release, topics ni configuración Social Preview. No se hizo force-push ni reescritura del historial.

## Estado de recuperación

| Elemento | Estado verificado |
|---|---|
| Repositorio | `SalvadorAndrade/SpecForge`, privado |
| PR | [#9](https://github.com/SalvadorAndrade/SpecForge/pull/9), abierto y Draft, base `main` |
| HEAD de la rama | `cef74c86a677c69ffc77a6c52bc1637a3751efb0`; coincide con `origin/docs/public-portfolio-showcase` |
| HEAD de `main` | `d9f205de64e30353b2c3c5b843931ecf7cff075c` |
| Descripción de GitHub | Ya coincide exactamente con la descripción propuesta por el Product Owner |
| Topics | Ninguno configurado |
| Tag/release original | `v0.1.0`, release privada marcada pre-release; ambos permanecen intactos |

La identidad activa de GitHub para las consultas fue `SalvadorAndrade`; `user.name` y el correo local de Git están configurados con el nombre y noreply personal autorizados. No se usó la cuenta secundaria que aparece inactiva en el CLI.

## Respaldo privado verificable

Se preparó un espejo Git y un bundle fuera del checkout y fuera del webroot. El respaldo incluye 10 ramas, el tag `v0.1.0`, 10 refs de PR (nueve refs `head` y una ref `merge`), metadatos y conversaciones accesibles de los nueve PR, metadatos del repositorio y del release, cero ejecuciones de workflow devueltas por la API, los cuatro assets del release y sus registros de checksum.

- Bundle de todas las refs: SHA-256 `358b399baefafc80e9578ca35b8ef9cf595cbec98276c66a57edd80f224be4de`; `git bundle verify` pasó.
- Inventario final del respaldo: SHA-256 `97001383b71dc0bb782385450fac150e7bfe39d399a2bbc077182af5fcd43469`.
- Los cuatro assets descargados coinciden con los digests declarados por GitHub; las entradas de `SHA256SUMS` también pasaron.
- Directorios `0700`, archivos `0600`. El respaldo es local y restringido por permisos; **no está cifrado**.
- Se excluyó el log local no versionado del usuario. Se conserva sin inspeccionarlo ni copiarlo.

El respaldo contiene datos privados de PR y GitHub. No subirlo ni incluirlo en una futura copia pública.

## Inventario de sanitización

El escaneo se ejecutó sobre las 21 refs guardadas en el espejo, sus 207 objetos commit alcanzables, 2,730 blobs únicos, metadatos accesibles de PR y release, y el wheel/sdist originales. Los valores encontrados no se imprimieron ni copiaron a este documento.

| Área | Resultado | Tratamiento necesario |
|---|---|---|
| Identidades de commits | Los 207 commits tienen variantes del nombre del Product Owner como autor. Catorce commits usan además un dominio corporativo en identidad de autor/committer; otros commits propios usan direcciones que no son el noreply autorizado. Nueve commits registran `GitHub` como committer de integración. | No publicar las refs históricas originales. Crear el commit inicial de la copia pública con identidad personal noreply. Si alguna vez se conserva historia pública, mapear cada commit propio a noreply y mantener sin cambios identidades legítimas de bots/terceros. |
| Autores de PR | Los nueve PR enumerados fueron abiertos por el Product Owner. Se archivó un comentario de issue/PR; no se devolvieron reviews ni comentarios inline. Los aciertos de texto con forma de correo en el JSON de PR eran URLs de clon SSH, no direcciones. | Mantener PR, conversaciones, diff refs y metadatos exclusivamente en el repositorio privado. No copiar `/pull/1..9` ni sus cuerpos al nuevo repositorio público. |
| Ramas, tags y refs históricas | El espejo conserva refs de las 10 ramas, del tag original y de los PR. | No hacer público el repositorio histórico. No mover ni reemplazar `v0.1.0`. |
| Secretos y credenciales | Los detectores locales marcaron cadenas de prueba con forma de token, clave privada y credenciales únicamente en fixtures de regresión de Bootstrap. El sdist original contiene esas pruebas; el wheel original no mostró esos patrones. Se clasifican como fixtures sintéticos conocidos, no como credenciales activas. | Revisión individual de fixtures en la futura copia pública y repetición de escaneo antes de publicación. No desactivar controles ni presentarlos como secretos revocados. |
| Correos en archivos | Los hallazgos en blobs de pruebas usan dominios reservados `.invalid`; otras coincidencias corresponden a sintaxis SSH `git@github.com`. No se detectaron rutas locales absolutas en los blobs versionados ni en metadatos de PR/release con las reglas usadas. | Mantener solo placeholders reservados y volver a escanear la copia pública completa. |
| Rutas/personales | No se encontraron rutas locales absolutas en las refs escaneadas. El archivo no versionado del usuario no fue leído y no está en el respaldo. | Excluir archivos locales, ambientes, credenciales y logs de la copia pública. |
| Pull requests y acciones | Nueve PR archivados; cero workflow runs devueltos por la API en esta captura. | Los PR y registros/logs de GitHub no son portables como historia Git; mantenerlos privados. Revalidar antes de cualquier cambio de visibilidad. |

No estaban instalados `gitleaks`, `trufflehog`, `detect-secrets` ni `git-filter-repo`. La revisión utilizó Git, expresiones deterministas en Python estándar, consultas de solo lectura a GitHub y checksums; no constituye un escaneo exhaustivo ni una certificación de ausencia de secretos. La API consultada no devolvió un estado de Secret Scanning para este repositorio.

## Licencias y atribución

- El repositorio no tiene `LICENSE` raíz. DC-012 y ADR 0003 difieren la licencia pública; MIT sigue **pendiente de confirmación de derechos**. No se añadió licencia ni se concede permiso de redistribución.
- `requirements-lock.txt` fija `jsonschema==4.26.0` como runtime; sus dependencias fijadas son `attrs`, `jsonschema-specifications`, `referencing`, `rpds-py` y `typing-extensions`. Los metadatos locales registran MIT para los primeros cinco y PSF-2.0 para `typing-extensions`; `setuptools==84.2.1` es build-only y registra MIT. Las páginas fijadas de [PyPI jsonschema](https://pypi.org/project/jsonschema/4.26.0/), [attrs](https://pypi.org/project/attrs/26.1.0/), [jsonschema-specifications](https://pypi.org/project/jsonschema-specifications/2025.9.1/), [referencing](https://pypi.org/project/referencing/0.37.0/), [rpds-py](https://pypi.org/project/rpds-py/2026.9.1/), [typing-extensions](https://pypi.org/project/typing-extensions/4.16.0/) y [setuptools](https://pypi.org/project/setuptools/84.2.1/) son referencias de revisión, no una auditoría legal de distribución.
- `THIRD_PARTY_NOTICES.md` indica que el paquete Core no incorpora código fuente de terceros. Los lockfiles de la fixture React registran licencias MIT, Apache-2.0, CC-BY-4.0, ISC y BSD-3-Clause para dependencias de proyectos generados; esas dependencias no se empaquetan dentro del wheel de SpecForge.
- Las fuentes fijadas de los starters evaluados documentan licencias MIT: [mickasmt/next-saas-stripe-starter](https://github.com/mickasmt/next-saas-stripe-starter/blob/c6df229ae73c207e87356d5e592779c511a9b56d/LICENSE.md), [Saasy](https://github.com/pilotpirxie/saasy/blob/951dedc1160ce06eaea784b4eebf3151bc53807b/LICENSE.md) y [Next.js SaaS Starter](https://github.com/nextjs/saas-starter/blob/6e33e58b1e553a41fe22e6b941a7229a002de361/LICENSE). No se incorporan sus árboles de código al paquete SpecForge. Preservar las licencias de dependencias en una app generada no concede licencia al framework.
- Antes de añadir MIT se necesita confirmación explícita de titularidad/derechos sobre el código propio y revisión de contribuciones, materiales, skills, templates y avisos. No basta con que el Product Owner controle el repositorio.

## Estrategia recomendada para historia y v0.1.0

1. **Conservar este repositorio privado sin reescribirlo.** El espejo y bundle guardan el historial, refs, PR, tag y assets originales; `main`, PR #9 y `v0.1.0` quedan intactos.
2. **Preparar una copia pública separada desde un snapshot aprobado**, en un repositorio nuevo con nombre pendiente de autorización. No transferir branches, tags, PRs, reviews, logs, checkpoints/handoffs históricos ni la release privada. Auditar la lista de archivos del snapshot y generar un checkpoint/handoff nuevo contra la identidad pública únicamente después de crear ese repositorio.
3. **Sanitizar antes del commit inicial:** excluir evidencia operativa privada; revisar rutas, correos, identidades, secretos, fixtures y dependencias. Usar un solo commit inicial con el noreply personal autorizado; preservar las atribuciones/licencias de terceros que apliquen. No usar `.mailmap` como sanitización porque no cambia los bytes del metadata histórico.
4. **No copiar los assets originales de la release a la publicación pública.** Recompilar wheel y sdist desde el snapshot público, registrar nuevo commit fuente, herramientas, hashes y dependencias. Aunque el código funcional sea equivalente, los nuevos assets tienen nueva procedencia y no se describirán como idénticos a los assets privados originales. Publicar notas que expliquen la reconstrucción; mantener los originales solo en el archivo privado.
5. Si el Product Owner exige conservar historia pública en vez de una raíz limpia, preparar una transformación separada de todas las refs y commits propios, mapear identidades a noreply, conservar terceros/bots, revisar cada mensaje, archivo, PR y checkpoint, y obtener autorización específica antes de reemplazar refs. No está preparado ni ejecutado en esta revisión.

La ruta recomendada evita alterar el repositorio privado y su tag original, y excluye la superficie de PR/historia que GitHub puede exponer al cambiar visibilidad. No resuelve por sí sola la titularidad ni autoriza crear el nuevo repositorio o publicar.

## README, badges y metadata de GitHub

- README español e inglés: navegación cruzada, banner, sección de eficiencia de tokens, Context Engineering, Cost-Aware AI Development, CACCP, arquitectura, Quick Start, casos de uso y autoría ya están presentes. Se añadieron badges estáticos vinculados a su fuente: Python `>=3.12` (`pyproject.toml`), release privada `v0.1.0` pre-alpha y licencia pendiente. No se añadió badge de tests/CI porque este repositorio no reporta ejecuciones de workflows.
- Descripción actual: coincide con la propuesta del Product Owner. No se cambió.
- Topics propuestos, aún no aplicados: `ai-assisted-development`, `spec-driven-development`, `context-engineering`, `token-efficiency`, `cross-agent-continuity`, `project-bootstrap`, `local-first`, `cost-aware-governance`.
- Social Preview: se preparó `assets/brand/specforge-social-preview.jpg`, 1774 × 887, 257,135 bytes, SHA-256 `768b376d69ef0d11e523cea1448de28342443f4a6ac7537a4690f4a7f055e3ef`. Es una re-encoding de la imagen PNG original, que se conserva; no son bytes idénticos. No se modificó la configuración de GitHub.
- GitHub indica que los topics son públicos incluso cuando el repositorio es privado y que una imagen Social Preview se comparte desde un repositorio público. Por eso se pospone aplicar los topics y la imagen hasta el repositorio público autorizado. Véanse [topics](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/classifying-your-repository-with-topics) y [Social Preview](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/customizing-your-repositorys-social-media-preview).

## Operaciones pendientes de autorización final

- Confirmar derechos y aprobar la licencia raíz (MIT u otra) tras revisar la titularidad y el alcance de distribución.
- Elegir nombre/propietario del repositorio público y autorizar su creación/publicación.
- Autorizar el snapshot público y su contenido; excluir o revisar expresamente artefactos de test que disparan patrones de secretos.
- Autorizar crear el nuevo tag/release público y publicar assets reconstruidos con hashes nuevos.
- Aplicar topics y Social Preview después de la decisión sobre visibilidad.
- No autorizar en esta fase: cambio a público del repositorio histórico, force-push, movimiento/borrado de tags, publicación de los assets originales, PyPI ni distribución de código con licencia no resuelta.

## Actualización posterior — PR #9 y autorización del Product Owner

Actualizado el 4 de diciembre de 2026, después del estado de preparación descrito arriba:

- El Product Owner confirmó que cuenta con derechos para distribuir el código propio de SpecForge bajo MIT, respetando licencias y atribuciones de terceros. Este registro refleja esa autorización; no constituye una auditoría legal independiente.
- El PR #9 fue marcado Ready for Review y squash-merged en el repositorio privado. La rama `docs/public-portfolio-showcase` terminó en `7ca220652266c076888b8b27c17d7a636de8f64b`; el commit de squash en `main` es `78a5bce5437b94658b6a1f3a975860a95e97cc2a`.
- Los README español e inglés, el logo y las imágenes Social Preview están disponibles en `main`. El merge no cambió código funcional.
- El repositorio continúa privado. El tag `v0.1.0` conserva el objeto `f588975b8c4f7f904d9e13ef8277ca4da9641a95`; la release sigue pre-release y sus cuatro assets no se modificaron.
- La autorización para usar MIT no ha materializado todavía un archivo `LICENSE` ni ha cambiado la configuración de licencia del framework. No hubo publicación pública en esta operación.
- Sigue pendiente decidir el slug público. GitHub advierte que crear un nuevo repositorio en el nombre anterior después de renombrar el histórico desactiva las redirecciones al repositorio renombrado ([documentación de GitHub](https://docs.github.com/en/repositories/creating-and-managing-repositories/renaming-a-repository)). Por eso no se renombró el histórico ni se creó el repositorio público. Elegir otro slug o aceptar explícitamente el impacto en redirecciones requiere una decisión del Product Owner.
- El PR #9 ya está cerrado por merge; los datos de preparación y sanitización de este documento permanecen como evidencia privada. El release original, las refs históricas y el respaldo se conservaron.

## Actualización de autorización — Sprint 008, 2026-12-05

El contenido de las secciones anteriores es una captura histórica del 2026-12-04; sus afirmaciones sobre visibilidad, licencia pendiente y falta de autorización describen ese momento. El Product Owner confirmó el 2026-12-05 que tiene los derechos necesarios para licenciar el código propio de SpecForge bajo MIT respetando términos y atribuciones de terceros, y autorizó registrar DC-045, reconciliar `framework.yaml`, añadir `LICENSE` y publicar la rama `feature/sprint-008-approval-lifecycle` como Draft PR para revisión independiente.

El repositorio ya se observó público en GitHub; esta autorización no cambia su visibilidad. Los metadatos corporativos en historia alcanzable, las coincidencias sintéticas en fixtures, la indisponibilidad histórica de escáneres especializados y los límites del análisis siguen siendo hallazgos abiertos. No se reescriben refs, no se modifica el tag ni los assets de `v0.1.0`, no se hace merge ni release `v0.1.1`, y no se modifica MCP Redis. La publicación autorizada añade una licencia para el código propio actual y no reescribe los metadatos históricos del paquete/tag v0.1.0.
