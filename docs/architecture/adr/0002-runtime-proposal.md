# ADR propuesta 0002 — Runtime de SpecForge

Estado: propuesta S001-03; **no adoptado**. PO decide. Consulta 2026-11-25 local; no se ejecutaron benchmarks ni prototipos.

| Criterio | Python | Node.js/TypeScript | Go | Bash |
|---|---|---|---|---|
| macOS/Linux/Windows | Alto, CPython disponible; usuario necesita runtime o empaquetado | Alto; runtime y versión Node deben instalarse/gestionar | Alto; compilar binario por OS/arch y distribuir | Bajo/medio; natural Unix, Windows requiere Git Bash/WSL u otra ruta |
| Distribución | Media: paquete/venv o bundle; dependencias/env | Media: package manager y runtime, árbol npm | Alta: ejecutable único en casos comunes; matriz binarios, firma/updates | Alta para script Unix sin resolver deps; shell/utils divergen |
| Files/Git/JSON | Alto ecosistema y stdlib; subprocess seguro requiere disciplina | Alto; APIs async/subprocess maduras; runtime | Alto stdlib y subprocess explícito; más código | Medio; automatización fácil, quoting/path/data frágiles |
| JSON Schema | Ecosistema alto; validator/version externo | Alto; validator/version dependencias | Medio-alto; librerías y compatibilidad del dialecto | Bajo; jq/yq/validator externo |
| Seguridad/deps | Serialización segura, paquetes fijados, subprocess | Árbol npm y scripts de install son superficie significativa | Puede reducir runtime deps; procedencia/update de binarios requeridos | Expansión, globbing, env y command injection fáciles de introducir |
| Mantenimiento | Código conciso/readable; disciplina type/lint | TS agrega toolchain; familiar en agentes/plugins | Explícito y compilado, más boilerplate | Crece mal como motor de estado cross-platform |
| Testing | Ecosistema CLI/unitario alto | Ecosistema alto | Testing/fuzzing stdlib alto | Harness adicional frecuente |
| Agentes | Muchos CLIs agente usan Python, pero adapters no requieren mismo runtime | Común en plugins/agentes; runtime compartido no garantiza interop | CLI invocable por cualquier agente | Fuerte para agentes Unix, débil paridad Windows |
| Recursos | Huella baja/media; intérprete | Media runtime/node_modules | Baja startup/footprint | Baja runtime; mantenimiento puede dominar |
| Alternativas no seleccionadas | No descartadas; opción preferida solo para evaluación | Sigue viable si stack/contribuidores JS priorizan | Sigue viable si binario único domina | No recomendado para motor de estado Core |

Puntuación cualitativa relativa, no benchmark. Ningún runtime cobra licencia de uso por el lenguaje según sus licencias abiertas habituales; esto no cubre soporte comercial, costos de mantenimiento, empaquetado, hosting de releases, API/modelos ni CI. No se presupuestaron horas ni servicios. Bash se descarta únicamente para el motor de estado Core por seguridad/mantenibilidad/paridad, no como wrapper.

## Recomendación propuesta al PO

Considerar Python para Core CLI si pesan iteración, manejo de documentos y lectura/mantenimiento. Riesgos: runtime y packaging Windows, dependencias para YAML/schema. Evitar claim de “sin dependencias” si usa validator externo. Go gana si binario único/footprint son prioritarios, con más código y release matrix. Node/TS gana si contributor ecosystem JS/plugins domina, con runtime y dependencias. Limitar Bash a wrappers Unix pequeños, no autoridad de manifest/estado.

Decisión final requiere confirmar entornos objetivo, distribución, familiaridad del mantenedor y JSON vs YAML canónico. Ninguna runtime/dependencia instalada ni elección hecha.

Fuentes oficiales:
- Python lifecycle/releases: https://devguide.python.org/versions/ y https://www.python.org/doc/versions/ . Python 3.14 bugfix hasta oct 2030 en consulta; 3.15 prerelease.
- Node lifecycle: https://nodejs.org/en/about/previous-releases . Node 26 pasó a LTS en oct 2026; 24/26 LTS.
- Go support/release: https://go.dev/doc/devel/release . Soporte hasta dos majors posteriores; Go 1.27.4 nov 10 2026.
- Bash/POSIX: https://www.gnu.org/software/bash/manual/bash.html .
- JSON Schema: https://json-schema.org/specification .
