# Instalación de SpecForge Core

SpecForge Core requiere Python 3.12 o posterior. Git se requiere para operaciones que inspeccionan rama, commits, referencias o continuidad de repositorio. El repositorio `SalvadorAndrade/SpecForge` es público. La release/tag `v0.1.0` es un artefacto histórico; esta guía no cambia sus bytes ni metadatos.

Estas instrucciones instalan el CLI. No inicializan un proyecto, no aprueban Bootstrap, no instalan dependencias de una aplicación generada y no ejecutan esa aplicación.

## A. Instalar el wheel de la release histórica v0.1.0

1. Descargue los assets de la release desde GitHub CLI o la página de release:

```sh
gh release download v0.1.0 \
  --repo SalvadorAndrade/SpecForge \
  --pattern 'specforge-0.1.0-py3-none-any.whl' \
  --pattern 'specforge-0.1.0.tar.gz' \
  --pattern 'requirements-lock.txt' \
  --pattern 'SHA256SUMS' \
  --dir release-assets
cd release-assets
shasum -a 256 -c SHA256SUMS
```

`SHA256SUMS` verifica los bytes del wheel, el sdist y el archivo de versiones fijadas publicados, no las dependencias obtenidas de registries. Si el asset no aparece o el digest no coincide, detenga la instalación y reporte la discrepancia.

2. Cree y active un virtualenv aislado:

```sh
python3.12 -m venv .venv
. .venv/bin/activate
```

3. Instale el conjunto de versiones pinneadas documentado y después el wheel sin resolver de nuevo sus dependencias:

```sh
python -m pip install -r requirements-lock.txt
python -m pip install --no-deps ./specforge-0.1.0-py3-none-any.whl
specforge --version
```

La lista existente fija versiones, pero no incluye hashes por requisito ni suministra los paquetes. Para una instalación sin esa lista, `python -m pip install ./specforge-0.1.0-py3-none-any.whl` usa el metadata de la rueda para solicitar `jsonschema==4.26.0` y sus dependencias al índice configurado. El wheel no es autosuficiente.

## B. Instalar desde el repositorio fuente público

```sh
git clone --branch v0.1.0 --depth 1 https://github.com/SalvadorAndrade/SpecForge.git
cd SpecForge
python3.12 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-lock.txt
python -m pip install --no-build-isolation --no-deps .
specforge --version
```

El tag `v0.1.0` identifica la revisión fuente histórica de la release y no contiene los cambios de licencia posteriores bajo DC-045. La instalación sin build isolation usa el setuptools fijado por `requirements-lock.txt`. No se usa instalación editable.

## Preparar un proyecto es otro flujo

Los perfiles, Discovery y Manifest pertenecen al repositorio del proyecto que se va a preparar, en sus rutas locales canónicas; por ejemplo, perfiles Bootstrap bajo `.specforge/bootstrap/profiles/`. Un plan es de solo lectura. La aprobación declarativa de Apply debe estar en el destino de proyecto autorizado, por ejemplo `.specforge/approvals/`, y debe corresponder a ese proyecto, operación, plan y destino. La guía de [Bootstrap](operations/bootstrap-guide.md) define contratos y rutas vigentes. Las declaraciones no autentican personas ni conceden permisos de host.

| Operación | Efecto |
|---|---|
| Instalar SpecForge CLI | Instala el paquete y runtime Python en el virtualenv. |
| Inicializar/preparar un proyecto | Genera o valida Discovery/Manifest y un plan; no implica Apply. |
| Autorizar Bootstrap Apply | Requiere aprobación declarativa válida y permisos efectivos para el destino. |
| Instalar dependencias de la app generada | Operación separada, siguiendo el lockfile y scripts revisados del proyecto. |
| Ejecutar la app generada | Operación local separada; no la realiza la instalación de SpecForge. |

SpecForge Bootstrap no despliega ni crea infraestructura, configura cuentas, activa MCP ni ejecuta scripts externos automáticamente.
