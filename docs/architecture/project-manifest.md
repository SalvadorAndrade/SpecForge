# Project Manifest v1.0.0 — S001-05 proposal

Status: declarative contract proposal. JSON Schema 2020-12; runtime validator not selected or implemented. Schema: [project-manifest.schema.json](../../schemas/project-manifest.schema.json). [Valid fixture](../../examples/manifests/project.valid.json); [invalid fixture](../../examples/manifests/project.invalid.json).

Manifest stores project inputs and explicit selections, not derived readiness state, sprint progress, current checkpoint or approval inferred from prose. Schema version governs shape; SpecForge producer version is separate. Unknown top-level fields fail closed. Migration is explicit, previews changes and preserves original/custom files; no silent rewrite. Incompatible schema changes increment schema major and include migration fixtures/notes.

## Fields

Identity/objective/type/maturity; stack and deployment status; starter choice and provenance; project-configured roles/providers; separate CI and AI additional monthly USD budgets; Git as context authority with optional remote provider; reviewed skill selections with source/version/license/agent compatibility/dependencies; MCP selection with scopes and disabled activation; readiness profile identifier, not readiness result; canonical documentation paths. No secrets belong in manifest.

Schema restricts unknown keys, enumerates choices, validates slug/commit/version shape, requires language when stack is approved, requires pinned source/license/version when a starter is approved, and rejects negative money. URI format annotation may not be enforced by every validator; provenance checks require future deterministic validation. approval_reference is a documentary pointer, not proof of permission. Provider/model are config, not defaults. Budget maximum is authorized extra spend, not detected quota.

Fixture expectation: valid JSON is accepted; invalid fixture is rejected for unknown derived readiness field and negative AI budget. JSON syntax can be checked with existing standard library; schema semantics need a validator selected after runtime approval.
