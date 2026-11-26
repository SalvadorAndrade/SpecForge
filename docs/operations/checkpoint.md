# Checkpoint — Sprint 001 Architecture Review Remediation

Date: 2026-11-25 local (America/Mexico_City). Work is exclusively on `docs/sprint-001-architecture`. Review baseline: `b2627c6a7af7f7c65ce9c9e301d6dcdad2061163`. Published remediation commit: `7d591a55ec46fc0da1353f5555d8729f651cfaca`. Existing [PR #2](https://github.com/SalvadorAndrade/SpecForge/pull/2) remains Open/Draft toward `main`; GitHub reported `MERGEABLE` after that push and after the PR description update. `main` remains at `8fc7f32e260dc88f62086d9e01c6bec0d9533cc9`; no merge occurred. Mergeability is a live GitHub property, not an architecture acceptance result.

## Scope and status

Authorized: resolve H001-01..H001-07, record DC-011..DC-014, validate declarative contracts, use an isolated local environment for the specifically authorized JSON Schema validator and publish updates on the existing branch/PR. No functional modules, CLI, validator or Sprint 002 implementation. No merge, no Sprint 001 closure, no Numera MX creation, no MCP activation, no CI workflow, no infrastructure, no public license/distribution. Additional spend: USD 0.

- Documentary coverage remains 10/10 (100%).
- Audit baseline weighted acceptance was 40%. Remediation evidence is submitted for 7/7 findings; the architect has not re-reviewed it, so accepted weighted progress remains 40% pending independent review.
- Current remediated CA-001..CA-010 evidence is linked in the [Sprint plan](../planning/sprints/sprint-001.md) and [remediation matrix](../specifications/sprint-001-remediation.md). CA acceptance remains pending re-review.
- Sprint 000 remains closed. Sprint 001 is open awaiting independent re-review/final PO acceptance. Sprint 002 is not started and still requires separate planning and authorization.

## Approved decisions

[DC-011..DC-014](../architecture/adr/0001-approved-baseline.md) record: Python 3.12+; public-license choice deferred until after validating Core via Numera MX, with SpecForge private/no public distribution; JSON structured contracts, Markdown docs and YAML only for existing/external-tool needs; local proportional validation, minimal dependencies, risk-based tests and no mandatory CI. DC-001..DC-010 remain unchanged. `framework.yaml`, both ADRs, architecture and related docs reflect the decisions.

## Findings and evidence

| Finding | Evidence/status |
|---|---|
| H001-01 | Manifest schema and contract separate JSON Schema, future Python semantic checks and filesystem/platform enforcement. Budget, approval reference, starter/component metadata, nonblank strings, URI configuration and lexical paths addressed. Duplicate IDs, approval resolution and root/symlink controls remain future implementation. |
| H001-02 | Discovery fixture validates with `automation`, `beta`, independent risk/visibility, candidate/proposed selections and undecided deployment without target. Validity does not imply readiness. |
| H001-03 | State contract covers project, readiness, sprint, task, evidence, checkpoint, handoff and approval, including initial/valid states, actors, preconditions, recovery, rejection, reopening and linked-evidence invalidation. |
| H001-04 | Permission matrix separates PO authorization from execution; scoped local work/commits and explicitly authorized branch/Draft PR are allowed to implementer; merge requires explicit PO authorization and effective platform permission. |
| H001-05 | AI Resource Governance contract covers inputs, complexity/risk, model/effort capabilities, context, limits, budget/modality, preconditions, outputs, errors, escalation, checkpoint, evidence and effects. No quota or capability access is claimed. |
| H001-06 | Constitution retains CF-001..CF-014 and adds reproducibility, context efficiency, continuous improvement, third-party confidentiality and proprietary employer/third-party code protections as CF-015..CF-019. Documentary exceptions cannot override technical controls or effective permissions. |
| H001-07 | Draft 2020-12 meta-schema and required valid/invalid cases passed with an explicit URI format checker; see validation results below. Duplicate-ID and contextual/filesystem behavior is intentionally not asserted by schema validation. |

## Semantic validation and isolated dependencies

Python 3.12.13 virtual environment created outside the repository; packages were fetched only from official PyPI (`https://pypi.org/simple`). No global or repository installation. Verified candidate: `jsonschema` 4.26.0 (production/stable, MIT, Draft 2020-12 support, Python 3.12 compatible; PyPI release provenance available). For `format: uri`, explicitly configured `FormatChecker(formats=["uri"])` and installed the optional checker package `rfc3986-validator` 0.1.1 (MIT); it is not a committed runtime dependency. Transitive/core environment packages: `attrs` 26.1.0 (MIT), `jsonschema-specifications` 2025.9.1 (MIT), `referencing` 0.37.0 (MIT), `rpds-py` 2026.9.1 (MIT), and `typing_extensions` 4.16.0 (PSF-2.0). This is verification evidence only; production dependency selection is revisited before implementation.

Executed using `Draft202012Validator.check_schema` and `Draft202012Validator(..., format_checker=FormatChecker(formats=["uri"]))`:

- Schema against Draft 2020-12 meta-schema: **passed**.
- `project.valid.json` discovery fixture and `project.approved-components.json`: **accepted**.
- `project.invalid.json` (unknown derived `readiness_status`, negative budget): **rejected**.
- Positive budget without approval reference: **rejected**.
- Approved starter missing required metadata: **rejected**.
- Approved component missing security review: **rejected**.
- Undecided deployment without target: **accepted**.
- Invalid enum values across project type/maturity/state/risk/visibility, stack/deployment/starter/skill/MCP and security-review status/permission: **rejected**.
- Whitespace-only required string: **rejected**.
- Invalid URI with explicit checker: **rejected**; valid fixture URIs passed.
- Lexical path traversal: **rejected**.
- Duplicate skill IDs with otherwise distinct objects: schema accepts the semantic fixture by design; future Python validator must reject it. Equivalent MCP uniqueness is also a deferred semantic check.

`jsonschema` documentation confirms `format` is not enforced by default and that URI requires an optional checker dependency; the explicit checker prevents this validation from silently treating URI format as annotation-only. Package/source references: [PyPI jsonschema](https://pypi.org/project/jsonschema/), [official validator documentation](https://python-jsonschema.readthedocs.io/en/stable/validate/), [URI checker metadata](https://pypi.org/project/rfc3986-validator/).

## Remaining blockers and next activity

1. Architect independently re-reviews H001-01..H001-07 and CA-001..CA-010; record accepted progress separately from coverage and semantic validation.
2. PO records Sprint 001 acceptance/closure only after review; public-license decision remains deferred to after Core validation via Numera MX.
3. Future sprints implement the semantic validator, state/evidence engine, AI-resource governance and filesystem/platform controls as assigned in the remediation matrix. These are not Sprint 001 blockers after the declarative contracts are accepted, but must be completed before the relevant functional release.

Next activity: independent architect re-review of H001-01..H001-07 and CA-001..CA-010, followed by a separate PO acceptance/closure decision. PR #2 remains Draft against `main`. This checkpoint and its commits do not authorize merge, Sprint 001 closure or Sprint 002 start.
