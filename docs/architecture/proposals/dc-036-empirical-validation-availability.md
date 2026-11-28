# DC-036 — Availability-conditioned empirical validation

**Status:** Approved by the Product Owner on 2026-11-28; included in the [canonical approved baseline ADR](../adr/0001-approved-baseline.md). This record supersedes its previous proposal state. It preserves DC-001..DC-035 and does not authorize spending, merge, sprint closure, or Sprint 007.

## Decision

**DC-036 — Validate agent-specific interoperability empirically only when a real, authorized agent session is available within approved account, permission, and budget boundaries. If the required agent is unavailable without a prohibited account or new cost, and the Product Owner approves deferral, record only the affected empirical phase as `DEFERRED_UNAVAILABLE`. Do not report it as PASS or FAIL, infer cross-provider compatibility from another agent, or treat the deferral as evidence of capability, authorization, or permission.**

The Product Owner reported on 2026-11-28 that authorized Claude Code access is no longer available following the end of a prior employment relationship and that no additional subscription will be purchased. This is recorded as a Product Owner report; this implementer did not inspect account access. No former-employer account, credentials, or subscription may be used.

## Approved adjustment to CA-006-03

Approved wording:

> The Claude Code adapter is implemented and structurally validated. Empirical validation of the Claude Code host is deferred as `DEFERRED_UNAVAILABLE` because no authorized session is available within the approved budget. This does not claim native discovery, activation, or cross-provider compatibility.

The criterion's 10% weight is unchanged. The adjustment does not change the adapter implementation or certify native skill discovery. The version-only probe and projection hash audit remain limited evidence.

## Approved adjustment to CA-006-08

Approved wording:

> Demonstrate independent recovery from a new ChatGPT conversation and continuity between independent Codex sessions, including receiver-side native skill discovery when observable. Record Codex→Claude Code and Claude Code→Codex as separate empirical phases. When Claude Code is unavailable within approved access and budget, mark those phases `DEFERRED_UNAVAILABLE`; do not mark them PASS or infer provider parity. AC-003 remains partially satisfied.

The criterion's 10% weight is unchanged. For Test C, the architect accepted AC-002's functional scope based on the PO-reported result dated 2026-11-28, with limitations in independent cryptographic verification recorded. For Test D, the architect accepted same-agent continuity under the amended scope; the local artifact is inspected, while session identity and native catalog discovery remain receiver-reported. Activation was not demonstrated and the exact receiving host version remains `UNKNOWN`.

## Existing Test A producer evidence

The Codex producer phase remains in the local-only synthetic repository `/tmp/specforge-ac003-test-a`; this adjustment did not alter its files or history. The producer assertion recorded `message.txt` as 37 bytes with SHA-256 `71a702d78b373e3e290de701340571f4c9bbf931d61abea9ecb5e6d32195173d`. Its current checkpoint is `chk-5039a0eaea1e` (SHA-256 `787e1665b9ba4acca4fb7aa82eb9037d6353adf62b757b4da7f3890b3efe08f5`) and handoff is `hof-36f22b84b07d`; both were verified locally. The independent Claude receiver and native discovery were not run and are `DEFERRED_UNAVAILABLE` per the Product Owner report.

The separate fallback fixture is Test D in [Sprint 006 empirical procedures](../../operations/sprint-006-empirical-tests.md), with a portable summary in [Test D evidence](../../operations/evidence/sprint-006-test-d-codex-to-codex.json). It remains local and unpublished. It cannot establish Claude Code compatibility or satisfy CA-006-03.

## Change control

The PO approval changes only DC-036 and CA-006-03/CA-006-08; all other Sprint 006 criteria and weights remain unchanged. Remaining architectural acceptance is pending independent review. This record does not authenticate the PO, receiver, or session. No account, subscription, inference call, external service, dependency, or additional budget is requested.
