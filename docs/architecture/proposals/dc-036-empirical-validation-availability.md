# Proposed DC-036 — Availability-conditioned empirical validation

**Status:** Proposed; pending formal Product Owner approval. This document is not part of the approved decision baseline and does not change DC-001..DC-035, Sprint 006 criteria, weights, or authorization.

## Proposal

**DC-036 — Validate agent-specific interoperability empirically only when a real, authorized agent session is available within the approved account, permission, and budget boundaries. If the required agent is unavailable without using a prohibited account or incurring new cost, record the affected empirical phase as `DEFERRED_UNAVAILABLE`. Do not report it as PASS or FAIL, do not infer cross-provider compatibility from another agent, and keep the affected acceptance criterion partial or pending until the criterion is formally amended and reviewed.**

The Product Owner reported on 2026-11-28 that authorized Claude Code access is no longer available following the end of a prior employment relationship and that no additional subscription will be purchased. This is recorded as a Product Owner report; this implementer did not inspect account access. No former-employer account, credentials, or subscription may be used.

## Proposed adjustment to CA-006-03

Proposed wording for review:

> The Claude Code adapter and its fourteen project-scope skill projections are documented, structurally validated, and preserved. A live host session is required to claim empirical discovery, loading, or execution. When no authorized Claude Code session is available within the approved budget, record empirical validation as `DEFERRED_UNAVAILABLE`; do not mark the criterion PASS. Reopen that validation only when the Product Owner provides authorized access or formally approves a changed acceptance criterion.

This adjustment does not change the adapter implementation, assert account availability, or certify native skill discovery. The existing version-only probe and projection hash audit remain limited evidence.

## Proposed adjustment to CA-006-08

Proposed wording for review:

> Record each continuity direction and environment independently. Real Codex→Claude Code and Claude Code→Codex phases require separate real sessions of both agents. If an agent is unavailable without prohibited access or additional cost, mark only the affected phase `DEFERRED_UNAVAILABLE`. An alternative test using two independent sessions of an available agent may evaluate same-agent session continuity and native skill discovery, but cannot replace or pass the cross-provider compatibility requirement. Keep AC-003 partial until the required provider-specific evidence or a formally approved criterion change is reviewed.

Test C is separate: the Product Owner reported a favorable new-ChatGPT recovery result on 2026-11-28. The architect accepted AC-002 for its functional scope with the reported limitation in independent cryptographic verification. This implementer did not repeat Test C or elevate the reported limitation to independently executed verification.

## Existing Test A producer evidence

The Codex producer phase remains in the local-only synthetic repository `/tmp/specforge-ac003-test-a`; this adjustment did not alter its files or history. The producer assertion recorded `message.txt` as 37 bytes with SHA-256 `71a702d78b373e3e290de701340571f4c9bbf931d61abea9ecb5e6d32195173d`. Its current checkpoint is `chk-5039a0eaea1e` (SHA-256 `787e1665b9ba4acca4fb7aa82eb9037d6353adf62b757b4da7f3890b3efe08f5`) and handoff is `hof-36f22b84b07d`; both were verified locally. The independent Claude receiver and native discovery were not run and are `DEFERRED_UNAVAILABLE` per the Product Owner report.

The separate fallback fixture is Test D in [Sprint 006 empirical procedures](../../operations/sprint-006-empirical-tests.md). It is local and unpublished; its receiving Codex session and native skill discovery remain pending. A result from Test D cannot establish Claude Code compatibility or satisfy CA-006-03.

## Change control

Until DC-036 and the proposed CA-006-03 / CA-006-08 changes receive formal Product Owner approval and independent architectural review, the original Sprint 006 contract remains authoritative. No criterion is self-accepted by this proposal. No account, subscription, inference call, external service, dependency, or additional budget is requested.
