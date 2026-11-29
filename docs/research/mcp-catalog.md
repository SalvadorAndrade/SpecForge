# Catálogo MCP candidato — H-004

**Nota de vigencia:** este registro conserva la evaluación histórica de H-004. El catálogo versionado y el estado de las fuentes revisadas para Sprint 006 están en [`src/specforge/catalogs/mcp-registry.v1.json`](../../src/specforge/catalogs/mcp-registry.v1.json) y en el [contrato de adaptadores y MCP](../architecture/agent-adapters-and-skills.md). La referencia YAML de este directorio es ahora solo un puntero; no contiene una segunda lista canónica.

Registro de planificación, sin instalación ni activación. Los siete candidatos provienen de mcp/registry.yaml existente; esta remediación no repite investigación ni verifica conectividad, versión, licencia, precio o permisos efectivos. Compatibilidad a comprobar por agente antes de cada adopción. La disponibilidad de conectores en una sesión no constituye una integración de SpecForge.

| Candidato | Propósito / activación por necesidad | Permiso mínimo propuesto | Riesgos | Dependencias / costos potenciales | Verificación |
|---|---|---|---|---|---|
| GitHub | Consultar repo/PR cuando Git local sea insuficiente | Lectura de repo seleccionado; escrituras solo tarea autorizada | Código privado, tokens amplios, cambios remotos | Cuenta y servidor/conector compatible; plan/API/operación | Candidato; MCP no probado |
| Context7 | Documentación de librería cuando fuente local/oficial no baste | Búsqueda/lectura; consultas sin secretos | Fuente obsoleta, inyección, exposición de nombres privados | Servicio/cliente compatible; límites o planes a verificar | Candidato; no probado |
| Playwright | Validar flujo web que requiera navegador | Navegador de desarrollo aislado; sin sesiones personales | Cookies, capturas, acciones/destrucción, acceso red | Runtime/navegadores/servidor; cómputo e instalación futura aprobada | Candidato; no probado |
| Supabase | Solo proyecto que seleccione Supabase | Lectura esquema/DB sintética de desarrollo, proyecto único | Datos privados, SQL destructivo, acceso producción | Cuenta/proyecto y auth; hosting, DB, storage/API y cuotas | Candidato; no probado |
| Cloudflare | Solo stack/despliegue que requiera Cloudflare | Lectura recurso/cuenta específica; mutaciones explícitas | DNS, tráfico, secretos, costo por cambios | Cuenta/token y servicios elegidos; cómputo/storage/egress | Candidato; no probado |
| Render | Inspección de deploy/logs de proyecto aprobado | Lectura servicio de desarrollo seleccionado | Logs sensibles, despliegues o facturación involuntarios | Cuenta/servicios; cómputo, discos, DB/transferencia | Candidato; no probado |
| Vercel | Inspección de previews/builds de proyecto aprobado | Lectura proyecto seleccionado | Logs/variables, deploy producción, consumo | Cuenta/team/proyecto; compute, build, storage/transferencia | Candidato; no probado |

Activación: requisito registrado → revisar servidor original y versión/licencia → inventariar herramientas/auth/red/datos → estimar costo y verificar entitlement → aprobación explícita → prueba aislada → registro de evidencia. Sin permisos mínimos verificables, permanecer desactivado. No asumir que read-only en una descripción impide escrituras: comprobar enforcement real.

Las categorías docs-read, workspace-read, dev-db-read y memory-index de la investigación son casos de uso, no servidores instalados. Este catálogo amplía esos casos con candidatos concretos; MCP propio sigue en Advanced. Seguridad y fuentes previas: [recomendaciones](recommendations.md).
