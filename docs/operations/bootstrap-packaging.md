# Bootstrap package resources and clean installation

`pyproject.toml` packages Bootstrap schemas, canonical JSON catalogs, policies, owned templates and canonical skill assets. The Project Manifest schema remains in the source `schemas/` directory and is included as package data under `share/specforge/schemas/`; package code resolves it either from the source checkout or that installed data path.

Package inclusion can be checked without installation:

```sh
.venv/bin/python -m compileall -q src/specforge tests
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m unittest discover -s tests -p 'test_sprint007_bootstrap.py' -v
```

The tests compare every packaged skill asset with its source-controlled canonical skill and validate that every generation profile points to a packaged template. They also validate registry and schema contracts.

The original sprint baseline required a fresh isolated environment outside the source checkout and available local wheel artifacts; it prohibited downloads. The Product Owner's later dated addendum supersedes only that no-download condition for verified starter/runtime wheels required by CA-007-10/11. The isolation conditions remain: do not substitute `PYTHONPATH=src`, an editable install or source-checkout imports; do not install globally; use hash-verified local wheelhouse artifacts for offline installation. The empirical evidence below records the authorized registry downloads and isolated install.

## Authorized empirical validation — 2026-11-29

The Product Owner's later addendum authorizes an isolated dependency installation solely for CA-007-10/11. This supersedes the initial prohibition on downloads only within that scope. No dependency was added to SpecForge's permanent requirements.

The wheel was rebuilt from the audited SpecForge source with the existing local backend using `uv build --wheel --no-build-isolation --no-index --out-dir <wheel-output>` (exit 0). Build tooling observed: `uv 0.11.2`, `setuptools 84.2.1`, `wheel 0.46.3`. The final wheel `specforge-0.0.1.dev0-py3-none-any.whl` has SHA-256 `f530ec9370240dc68a36d164643450e79c260c100eff44319eba010b9483d56e`; an earlier wheel build used for the first isolated Bootstrap apply exercise had SHA-256 `60d7848f768d872b31356f59dbae222ecb740b2055788e55252d1ddc9bde635b`. Both were built from unchanged functional sources.

A new Python 3.12.13 venv was created outside the checkout. `include-system-site-packages = false`, user-site packages were disabled, `PYTHONPATH` was unset, and imports resolved inside that venv. A hash-locked wheelhouse was populated from official PyPI package artifacts, then installed offline with `uv pip install --offline --no-index --find-links <wheelhouse> --python <fresh-venv>/bin/python --require-hashes -r <runtime.lock>` (exit 0; six packages checked/installed). Installed runtime versions: SpecForge `0.0.1.dev0`, `jsonschema 4.26.0`, `attrs 26.1.0`, `jsonschema-specifications 2025.9.1`, `referencing 0.37.0`, `rpds-py 2026.9.1` and `typing-extensions 4.16.0`. Exact wheel hashes and official registry provenance are in [machine-readable empirical evidence](sprint-007-empirical-evidence.json).

The final wheel has 127 archive members. All 122 non-metadata payload members were compared byte-for-byte with canonical sources, including package code, skills, schemas, catalogs, policies, templates and the separately packaged canonical Project Manifest schema; zero mismatches were found. All 43 packaged Draft 2020-12 JSON schemas plus the Project Manifest schema (44 total) passed meta-validation. The canonical Manifest schema SHA-256 is `7d72d256983cd02f4bb0b3385fac06b731f4681a5fc92271b04c73865a26a232`.

From an independent generated Python project and outside the SpecForge checkout, installed CLI checks reported `specforge 0.0.1.dev0`, catalog validation `VALID`, owned skill catalog validation `VALID`, manifest validation `VALID`, plan `PLANNED`, plan validation `VALID`, and apply `APPLIED_LOCAL`. The packaged Python project ran its unittest and local CLI. Its Context Engine returned restore `READY`, context-audit `READY`, and handoff `VALID`. Installed module origins, venv configuration and versions were checked directly. No editable install, checkout import, user-site dependency or system site-package dependency was used.

This satisfied the initial empirical isolation condition for CA-007-10 at the implementer level, subject to independent architectural review. The 268-test full SpecForge suite was the prior baseline at that point. This historical wheel was built before H007 changed the template, registry and screening behavior; current distribution evidence is recorded below. No wheel was published to a package index.

## Remediated distribution — H007 revalidation

After the authorized H007 changes, the full suite ran again: **272 passed, 0 failed, 0 skipped**. A new wheel was built from functional revision `cdc3290f47d85353fbf8ffc151d178a822b31bb4`, SHA-256 `299c42eac6dce82bd1e3bc966e2ac07d361fbc79dda94ea16c6b89f7d3c88b56`, and installed into a fresh isolated Python 3.12.13 environment. The isolation conditions remained in place: no system/user site packages, no checkout import, no `PYTHONPATH`, and no editable installation. All 122 non-metadata wheel payload members matched canonical sources; all 44 schema meta-validations passed. The remediated distribution rendered and applied the corrected React template and imported the pinned Saasy source through the bounded screening workflow. Exact package versions, hashes, fixture results and the remaining upstream server-build blocker are in the [machine-readable evidence](sprint-007-empirical-evidence.json) and [H007 report](sprint-007-h007-remediation-evidence.md). This is implementer-run evidence; independent architectural acceptance is pending. No wheel was published.
