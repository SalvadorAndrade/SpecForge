# Skills registry

`src/specforge/catalogs/skills-registry.v1.json` is the sole canonical metadata registry. The fourteen authored skill bodies live under `skills/core/<name>/SKILL.md`. The copies under `.agents/skills/` and `.claude/skills/` are generated project-scope projections and must match the registry SHA-256 values.

Validate with `specforge skills validate --json`. Preview destinations with `specforge adapter plan --input tests/fixtures/sprint-006/adapter-request-codex.json --json`. To create missing repository-local projections explicitly, run `.venv/bin/python -m tools.project_core_skills --agent codex --agent claude-code --apply`. The helper refuses conflicts and never edits global settings. Do not install external candidates through this registry.
