# Public-readiness audit — local preparation

**Observed:** 2026-12-04. **Repository:** `SalvadorAndrade/SpecForge`. **Status:** not ready for a visibility change. This is a bounded preparation review, not a security certification or publication authorization.

## Repository and release state

- The active GitHub identity was `SalvadorAndrade`; the repository was observed private with administrator access.
- `main` and `origin/main` were synchronized at `d9f205de64e30353b2c3c5b843931ecf7cff075c` during recovery. PR #8 is merged.
- Annotated tag `v0.1.0` remains on its recorded source commit. The GitHub release remains a private pre-release.
- Downloaded wheel, source distribution and dependency lock matched the published `SHA256SUMS` manifest. No tag or release was changed.
- GitHub Secret Scanning and Dependabot alerts are disabled for this repository.

## Blocking history finding

A bounded scan of reachable Git objects and commit metadata found an author email using a corporate domain. The address and domain are intentionally omitted. Public visibility would expose that identity through reachable Git history; a source-only README edit cannot remove it.

Sanitizing the history would change commit identities reachable from `main` and intersect with the annotated `v0.1.0` tag and private release provenance. This preparation does not authorize history rewriting, tag movement, release replacement or a visibility change. A separate Product Owner decision must define the treatment of reachable refs and release assets before publication.

## Bounded scanner observations

- No `gitleaks`, `trufflehog` or `detect-secrets` executable was available; GitHub's corresponding alert services are disabled here.
- A local heuristic scan of tracked files and reachable Git blobs reported token-, private-key- and credential-shaped text in Sprint 007 security regression tests. These matches are in tests designed to exercise credential screening and are treated as synthetic fixtures, not evidence of active credentials. They remain scanner false-positive candidates for review before a visibility change.
- The bounded scan cannot establish absence of every secret, personal detail, private infrastructure reference or third-party licensing issue.
- The source archive also contains the security test fixtures. Its published checksum was verified, but a checksum is not a security audit.

## License and third-party material

DC-012 defers a public SpecForge license until Core is validated through Numera MX. The repository has no root public license and remains private. Do not add MIT or another license, describe the code as open source, or imply redistribution rights without a separate Product Owner decision and applicable rights review. Dependency and starter notices remain scoped to their respective artifacts.

The existing [license ADR](../architecture/adr/0003-license-proposal.md) compares MIT, Apache-2.0, GPL-3.0, AGPL-3.0 and proprietary terms at a high level. MIT was neither selected nor applied. The decision remains deferred; this portfolio preparation does not repeat or supersede it.

## Proposed GitHub metadata

- Name: `SpecForge`.
- Short description: `A local-first, spec-driven framework for governed project initialization and context continuity across AI-assisted development.`
- Suggested topics: `spec-driven-development`, `software-engineering`, `project-governance`, `context-engineering`, `ai-coding-agents`, `python`, `bootstrap`.
- Social Preview: original 1774 × 887 artwork is prepared at `assets/brand/specforge-social-preview.png`; GitHub repository settings were not changed.
- These are proposals only. Remote visibility, description, topics, license and Social Preview settings were not edited.

## Portfolio preparation

The Spanish README and English counterpart preserve the private pre-alpha status and limitations. Visual assets are original or generated for this showcase and contain no third-party marks. The case study separates public repository facts, owner-reported workflow and local read-only restore/audit checks.

## Continuity at the stop point

The authorized local branch `docs/public-portfolio-showcase` was created from synchronized `main`. The pre-existing user-owned untracked Playwright artifact was preserved and excluded. After the branch switch, `specforge restore --json` and `specforge context-audit --json` returned `NEEDS_REVIEW` for branch change, unpersisted work and the old handoff's branch binding. Historical checkpoint and handoff artifacts were not rewritten. A private documentation PR does not resolve or authorize a history rewrite.

## Next safe decision

Before changing repository visibility, the Product Owner must authorize whether and how to sanitize all reachable refs, how to handle `v0.1.0` and its release assets, and whether the bounded test-fixture matches should be restructured in a separately reviewed change. Until then, keep the repository private. This report grants no permission and does not resolve the finding.

## Authorized update — 2026-12-05

The preceding state describes the 2026-12-04 observation and remains as historical evidence. On 2026-12-05, GitHub again reported `SalvadorAndrade/SpecForge` as public. The Product Owner confirmed rights to distribute original SpecForge code under MIT while respecting third-party licenses and attributions. New decision DC-045 and the root `LICENSE` record that scope; the authorization covers the Sprint 008 branch and its Draft PR.

This authorization does not resolve the historical findings: corporate author metadata remains in reachable history, synthetic security-test fixture matches remain, specialized local scanners were unavailable, and scan limitations remain. No history is rewritten, the `v0.1.0` tag/release is unchanged, and no absence-of-secrets certification is claimed. Publishing this branch does not change the repository's current visibility.
