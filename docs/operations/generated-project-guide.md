# Generated project guide

Bootstrap creates a separate local project. The generated project has its own canonical `.specforge/manifest.json`, `.specforge/lock.json`, instructions, project governance, local Git baseline and initial Context Engine checkpoint/handoff. It does not inherit the SpecForge master project's identity, remote, approvals, decisions, sprint records or history.

The lockfile records the plan and catalog digests, selected component provenance, generated-file hashes and ownership, and dependency setup state. It is a baseline for provenance and drift review, not an upgrade engine. Mutable context and native application lockfiles are outside the immutable generated-file list.

## Read the result accurately

- **Structurally generated** means files, schemas and local context were created and validated.
- **Dependency-resolved** requires an actual package-manager resolution and resulting lockfile; Bootstrap does not do this.
- **Compiled or built** requires the corresponding build command to have been run successfully.
- **Started** requires a local process to have been launched and observed.
- **Functionally exercised** requires the relevant user-level behavior to have been executed.

Do not infer a later level from the existence of source files or a successful Context Engine restore. The remediated Sprint 007 React/Vite fixture independently resolved a native npm lockfile, installed without lifecycle scripts, passed strict TypeScript checking and production build, and passed loopback production-preview plus browser initial-render checks. This validates the generated scaffold, not a backend service workflow. The Python fixture ran one local unittest and a deterministic synthetic CSV CLI. The separate external Saasy fixture imported and built its client, but its upstream server build failed; authentication, database and billing behavior remain unverified. See the [current H007 evidence](sprint-007-h007-remediation-evidence.md).

## Review before continuing

1. Run `specforge restore --json`, `specforge context-audit --json` and `specforge handoff show <id> --json` inside the generated repository.
2. Review `.specforge/manifest.json`, `.specforge/lock.json`, `docs/specifications/discovery.json` and `THIRD_PARTY_NOTICES.md`.
3. Review package manifests and declared ranges before separately authorizing any package installation.
4. Validate G1/G2 and project-specific decisions. A generated initial `READY` result is not project approval or permission to implement/deploy.
5. Keep user-owned files and customized agent projections. A conflict blocks apply; Bootstrap does not overwrite them.

External starter passthrough stores source under `.specforge/upstream/` and is not integration. Review its pinned origin, attribution, license evidence, excluded files and feature coverage before treating any upstream code as part of the application. Starter scripts and lifecycle hooks are never executed by Bootstrap.
