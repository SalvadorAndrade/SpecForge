# ADR propuesta 0002 — Runtime de SpecForge

Estado: comparación conservada como evidencia; runtime aprobado por DC-011. Consulta técnica verificada el 2026-11-25 local; no se ejecutaron benchmarks ni prototipos. La decisión no autoriza implementación funcional en este sprint.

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

## Baseline aprobado y validación del candidato de esquema

Por [DC-011](0001-approved-baseline.md), SpecForge Core usa Python 3.12+. La CLI inicial se define con `argparse`; el runner de pruebas inicial es `unittest`; el formato de empaquetado será `pyproject.toml`; la persistencia usa Git y filesystem. Se selecciona `jsonschema` como candidato para validar JSON Schema 2020-12, sujeto a revisión de dependencias antes de su incorporación al runtime. Es una decisión arquitectónica, no una instrucción para construir la CLI o módulos durante Sprint 001. No se introduce servidor web, base de datos, Docker obligatorio ni infraestructura adicional.

Para validar el contrato JSON Schema 2020-12 se comprobó en un entorno virtual temporal aislado Python 3.12.13 con `jsonschema` 4.26.0. PyPI lo identifica como estable, MIT, compatible con Python 3.12 y con soporte completo de Draft 2020-12. Sus dependencias base instaladas fueron `attrs`, `jsonschema-specifications`, `referencing`, `rpds-py` y, transitivamente, `typing-extensions`. La comprobación de `format: uri` requiere habilitar explícitamente un `FormatChecker`; para esta validación se agregó el soporte opcional `rfc3986-validator` 0.1.1 (MIT). No se añadió ninguna dependencia al repositorio ni se implementó un validador del producto. El paquete de formato opcional se debe volver a evaluar por mantenimiento y licencia antes de adoptarlo en producción.

La evidencia de PyPI indica que 4.26.0 es la versión estable publicada y que el wheel tiene procedencia de publicación verificada. La documentación del proyecto confirma Draft 2020-12 y advierte que `format` es una anotación salvo que se conecte un checker y estén instaladas las dependencias del formato. El smoke check local confirma que el checker URI estuvo registrado y que una URI inválida fue rechazada.

La validación local no es un benchmark, auditoría de seguridad ni adopción global del paquete. Antes del Sprint 003, fijar versión y revisar el árbol de dependencias que vaya a quedar en la implementación; mantener biblioteca estándar donde cubra el requisito. Sin necesidad aprobada, no instalar ni configurar otros paquetes.

Fuentes oficiales:
- Python lifecycle/releases: https://devguide.python.org/versions/ y https://www.python.org/doc/versions/ .
- Node lifecycle: https://nodejs.org/en/about/previous-releases .
- Go support/release: https://go.dev/doc/devel/release .
- Bash/POSIX: https://www.gnu.org/software/bash/manual/bash.html .
- JSON Schema specifications: https://json-schema.org/specification .
- `jsonschema` package metadata, version, compatibility, MIT license and provenance: https://pypi.org/project/jsonschema/ .
- `jsonschema` Draft 2020-12 and `format` behavior: https://python-jsonschema.readthedocs.io/en/stable/validate/ .
- URI checker dependency and MIT license: https://pypi.org/project/rfc3986-validator/ .
