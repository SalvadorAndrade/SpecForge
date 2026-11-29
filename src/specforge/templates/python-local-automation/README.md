# {{project.name}}

{{project.objective}}

## Local use

Python 3.12+ and the standard library are sufficient. From this directory run:

```sh
PYTHONPATH=src python -m {{project.package}}.cli data/input.csv --output output/result.csv
PYTHONPATH=src python -m unittest discover -s tests -v
```

This scaffold does not install dependencies, start a service, deploy, or access a network.

## Project records

The independent project identity is in `.specforge/manifest.json`; provenance is recorded in `.specforge/lock.json`. See `docs/` for the initial project-specific governance records.
