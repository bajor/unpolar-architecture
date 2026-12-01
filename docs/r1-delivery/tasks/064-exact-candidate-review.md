---
id: "064"
trail: H
repository: et/unpolar/unpolar
depends_on: ["063-bdd"]
status: Planned
---
# 064. Verify and independently review the exact release candidate

**[design choice]** Assemble observed readiness for the exact published revision.

## Read first

- [Agent protocol](../agent-protocol.md#verification-and-publication)
- [R1 scope](../../25-roadmap.md#254-releases-after-bootstrap)
- [Requirement-to-merge evidence](../../17-entire-architecture.md#requirement-to-merge-chain)
- [Release acceptance](../../22-apple-verification.md#225-release-evidence-and-acceptance)

## Deliver

1. Produce the sealed release candidate and run all applicable local and exact-head
   CI gates, required physical rows and real user journeys against its payload.
2. Review current R1 findings and trace every delivered requirement portion to
   behavior, checks and evidence. Keep unrelated R2 issues outside this release.
3. Obtain independent source/privacy/behavior review of the exact revision. Post
   native findings, fix them in focused changes and regenerate/reverify affected
   payload evidence after source, dependency or environment changes.

## Verification and evidence

Attach full source/payload identities, current build and review URLs, physical
records and required owner signoffs. Verify missing/outdated consent, on-by-default and explicitly-off sites,
paired capture, crash/retry, removal and app-not-running behavior, both with no
model activated and with the prebuilt defaults active, and the R1 inference scope
([ADR-0034](../../adr/0034-inference-ships-in-r1.md)): filters and "Try it", dim
and reveal, model import, choice and rollback, and imported sites.

## Stop conditions

Unresolved R1 findings, missing hardware/checks, stale evidence or an unavailable
independent reviewer blocks readiness. Do not label a rate-limited session a pass
or change paid-provider settings to evade it.

## Acceptance

The exact candidate has complete current R1 verification and independent review,
with no unresolved mandatory evidence or approval prerequisite before task 065.
