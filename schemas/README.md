# Schema proposals

Project Manifest v1.0.0: [JSON Schema 2020-12](project-manifest.schema.json), human-readable contract [here](../docs/architecture/project-manifest.md), synthetic fixtures in `../examples/manifests/`. Declarative only; no runtime validator or CLI is implemented. `jsonschema` 4.26.0 was verified as the selected candidate for a future validator and used only in an isolated review environment. Unknown properties fail closed.
