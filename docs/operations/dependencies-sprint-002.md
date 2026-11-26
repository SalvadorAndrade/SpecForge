# Sprint 002 dependency record

Verified 2026-11-25 in an isolated Python 3.12.13 virtual environment. Package release pages on official PyPI were checked for version, license expression and Python support; installed distribution metadata was also inspected. The runtime uses only `jsonschema==4.26.0` directly, for formal Draft 2020-12 validation. No optional format extras are installed. The application uses Python's standard library for CLI, timestamps, subprocess, hashing, filesystem writes and tests.

| Package | Installed version | Purpose | PyPI metadata license | Source and notes |
|---|---:|---|---|---|
| `jsonschema` | 4.26.0 | Direct runtime schema validator | MIT | [Official release](https://pypi.org/project/jsonschema/4.26.0/); stable, supports Python 3.10+ and Draft 2020-12; PyPI shows artifact provenance. |
| `attrs` | 26.1.0 | `jsonschema` transitive dependency | MIT | [Official release](https://pypi.org/project/attrs/26.1.0/); PyPI release metadata checked. |
| `jsonschema-specifications` | 2025.9.1 | `jsonschema` metaschemas/vocabularies | MIT | [Official release](https://pypi.org/project/jsonschema-specifications/2025.9.1/); PyPI shows provenance. |
| `referencing` | 0.37.0 | `jsonschema` reference resolution | MIT | [Official release](https://pypi.org/project/referencing/0.37.0/); Python 3.10+ metadata. |
| `rpds-py` | 2026.9.1 | `referencing` transitive dependency | MIT | [Official release](https://pypi.org/project/rpds-py/2026.9.1/); CPython 3.12 macOS ARM64 wheel installed; PyPI shows provenance. |
| `typing-extensions` | 4.16.0 | `referencing` transitive dependency | MIT | [Official release](https://pypi.org/project/typing-extensions/4.16.0/); PyPI release metadata checked. |
| `setuptools` | 84.2.1 | PEP 517/660 local editable build backend only | MIT | [Official release](https://pypi.org/project/setuptools/84.2.1/); Python >=3.10 and stable. PyPI lists this release without an attestation; it was taken from the official release page and its installed metadata identifies MIT. It is not a runtime dependency. |

Exact tested versions are pinned in [requirements-lock.txt](../../requirements-lock.txt); only `jsonschema==4.26.0` is a declared runtime dependency in `pyproject.toml`, and setuptools is a pinned build requirement. The environment's pip was 26.0. The editable install was built locally with `--no-build-isolation --no-deps` after the lock was installed. No global installation, public upload, extra or paid service was used. This lock captures the versions selected for this implementation; other operating systems require a compatible `rpds-py` wheel or locally available build capability and are not claimed empirically validated here.
