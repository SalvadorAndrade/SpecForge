# Bootstrap package resources and clean installation

`pyproject.toml` packages Bootstrap schemas, canonical JSON catalogs, policies, owned templates and canonical skill assets. The Project Manifest schema remains in the source `schemas/` directory and is included as package data under `share/specforge/schemas/`; package code resolves it either from the source checkout or that installed data path.

Package inclusion can be checked without installation:

```sh
.venv/bin/python -m compileall -q src/specforge tests
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m unittest discover -s tests -p 'test_sprint007_bootstrap.py' -v
```

The tests compare every packaged skill asset with its source-controlled canonical skill and validate that every generation profile points to a packaged template. They also validate registry and schema contracts.

The user-authorized clean-install criterion requires a fresh isolated environment outside the source checkout, a built wheel, available local dependencies only, and tests of the installed entry point, schemas, catalogs, templates, plan/apply and generated-project restore. Do not substitute `PYTHONPATH=src`, an editable install or source-checkout imports for that check. Do not fetch tools or wheels, install globally, or use network package resolution. If setuptools/build backend or jsonschema wheel artifacts are unavailable locally, record the exact missing artifact and keep CA-007-10 pending rather than installing a substitute.

Observed candidate verification: setuptools 84.2.1 and wheel 0.46.3 built the wheel, then the local wheel was installed with the already available `uv` into a `--without-pip` venv outside the checkout. All 116 packaged resources and the Project Manifest schema matched source bytes. The installed `specforge --version`, catalog validation, planning, apply, generated-project restore, context-audit, handoff inspection and generated Python unittest passed. `jsonschema` and its transitive dependencies were supplied from the existing local environment through a dependency path; the new venv did not install their wheels. This checks the installed SpecForge package and packaged resources, but does not demonstrate a fully isolated offline dependency install. No package is published to an index.
