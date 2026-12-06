# Public-readiness audit — local preparation

**Observed:** 2026-12-04. **Repository:** `SalvadorAndrade/SpecForge`. **Status:** not ready for a visibility change. This report records a bounded preparation review; it is not a security certification or authorization to publish.

## Repository and release state

- GitHub identity was `SalvadorAndrade`; this repository was observed private with administrator access.
- `main` and `origin/main` were synchronized at `d9f205de64e30353b2c3c5b843931ecf7cff075c` during recovery. PR #8 is merged.
- Annotated tag `v0.1.0` remains on the previously recorded source commit. The GitHub release remains a private pre-release.
- The downloaded wheel, source distribution and dependency lock matched the published `SHA256SUMS` manifest. No release or tag was changed.
- GitHub Secret Scanning and Dependabot alerts are disabled for this repository.

## Blocking history finding

A bounded scan of reachable Git objects and commit metadata found an author email using a corporate domain. The address and domain are intentionally omitted from this report. Making the repository public would expose that identity through reachable Git history. A source-only README update would not remove it.

Sanitizing that history would change commit identities reachable from `main` and intersect with the existing annotated `v0.1.0` tag and private release provenance. No history rewrite, tag movement, release replacement or public visibility change is authorized by this preparation. Obtain a separate Product Owner decision defining the full history/ref and release-artifact treatment before public publication.

## Bounded scanner observations

- No `gitleaks`, `trufflehog` or `detect-secrets` executable was available; GitHub's corresponding alert services are disabled here.
- A local heuristic scan inspected tracked current files and reachable Git blobs. It reported token-, private-key- and credential-shaped text in the Sprint 007 security regression tests. Those matches are in tests specifically exercising credential screening and are treated as synthetic test fixtures, not as evidence of active credentials. They remain scanner false-positive candidates and should be reviewed before changing repository visibility.
- The scan is bounded and does not establish absence of all secrets, personal information, private infrastructure references or third-party licensing issues.
- The release source archive also contains those test fixtures; its published checksum was verified, but checksum integrity is not a security audit.

## License and third-party material

DC-012 defers a public SpecForge license until Core has been validated through Numera MX. The repository has no root public license and remains private. Do not add MIT or another license, describe the code as open source, or imply redistribution rights without a new explicit Product Owner decision and applicable rights review. Existing dependency and starter notices remain scoped to their own artifacts.

The existing [license ADR](../architecture/adr/0003-license-proposal.md) compares MIT, Apache-2.0, GPL-3.0, AGPL-3.0 and proprietary terms at a high level. MIT was not selected or applied. The decision remains deferred; this portfolio preparation does not repeat or supersede that evaluation.

## Proposed GitHub metadata

- Name: `SpecForge`.
- Short description: `A local-first, spec-driven framework for governed project initialization and context continuity across AI-assisted development.`
- Suggested topics: `spec-driven-development`, `software-engineering`, `project-governance`, `context-engineering`, `ai-coding-agents`, `python`, `bootstrap`.
- Social Preview: an original 1774 × 887 image is prepared at `assets/brand/specforge-social-preview.png`; GitHub repository settings were not changed.
- These are proposals only. No visibility, description, topic, license or Social Preview setting was edited remotely.

## Portfolio preparation

The Spanish README and local English counterpart describe the private pre-alpha status and limitations. Visual assets are original or generated for this showcase; they contain no third-party marks. The repository Social Preview setting has not been changed. The linked MCP SQL Server case study separates public repository facts, owner-reported workflow and the local read-only restore/audit performed for this review.

## Continuity at the stop point

The authorized local branch `docs/public-portfolio-showcase` was created from the synchronized `main`. The existing user-owned untracked Playwright artifact was preserved and excluded from all changes. After switching branches, `specforge restore --json` and `specforge context-audit --json` returned `NEEDS_REVIEW` for branch change, unpersisted work and the old handoff's branch binding. The prior checkpoint and handoff were not rewritten. Any subsequent documentation-only PR remains private review; it does not resolve or authorize history rewriting.

## Next safe decision

Before a public visibility change, the Product Owner must authorize whether and how to sanitize all reachable refs, how to handle `v0.1.0` and its existing release assets, and whether the bounded test-fixture matches should be restructured in a separately reviewed change. Until then, keep the repository private. This report grants no permission and does not itself resolve the finding.

## Actualización autorizada — 2026-12-05

El estado anterior describe la observación del 2026-12-04 y se conserva como registro histórico. El 2026-12-05, GitHub volvió a reportar `SalvadorAndrade/SpecForge` como público. El Product Owner confirmó que cuenta con derechos para distribuir bajo MIT el código propio de SpecForge, respetando licencias y atribuciones de terceros. La nueva decisión DC-045 y el archivo raíz `LICENSE` registran ese alcance; la autorización cubre esta rama de Sprint 008 y su Draft PR.

La autorización no hace que los hallazgos históricos se consideren resueltos: siguen documentados los metadatos de autor corporativos en historia alcanzable, las coincidencias sintéticas en fixtures de seguridad, la ausencia de herramientas locales especializadas y las limitaciones del escaneo. No se reescribe la historia, no se cambia el tag ni la release `v0.1.0`, y no se declara una certificación de ausencia de secretos. La publicación de esta rama no cambia la visibilidad actual del repositorio.
