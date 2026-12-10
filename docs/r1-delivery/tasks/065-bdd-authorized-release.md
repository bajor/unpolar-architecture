---
id: "065-bdd"
trail: H
repository: et/unpolar/unpolar
depends_on: []
verifies: "065"
status: Merged
merged_into: "065"
---
# 065-bdd. Gherkin scenarios for 065: Authorized release

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `065` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` scenarios below directly as native Swift Testing (`@Test`), Vitest or XCUITest tests inside card `065`'s PR rather than as a separate blocking `-bdd` PR.

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
build the merged task [065](065-authorized-release.md) published is the
verified payload of task 064, installs and works from the Store on every
floor device, and that a pending, rejected or blocked outcome is never
recorded as a release, under the [follow-up protocol](../bdd-follow-ups.md).
The owner's recorded release authorization and the published App Store
record are preconditions. This card ends the backlog
([order](../bdd-follow-ups.md#order)).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 065](065-authorized-release.md) and the sources its Read first lists
- [Release evidence](../../22-apple-verification.md#225-release-evidence-and-acceptance)

## Behavior scenarios

Every scenario carries `@task-065`; B2 also carries `@REQ-FREE`, and B3
`@REQ-DEVICE-FLOOR`. B1 to B3 and A1 need the release itself, so they carry
`@release` ([runs](../bdd-follow-ups.md#runs)).

- **B1.** Given the published App Store build, when it is installed from the
  Store on the two required floor devices (`floor-mobile` — iPad or iPhone,
  ADR-0065 — plus `floor-mac`), then its version, build and digests match task
  064's candidate (`@device`, `@release`).
- **B2.** Given that released install on each required floor device, when the
  R1 core journeys run with no purchase and no unpolar account, then they reach
  the results task 064 recorded with the bundled prebuilt defaults active
  (never shipping an un-qualified no-model iOS build per ADR-0064 decision 15;
  `@device`, `@release`).
- **B3.** Given the sealed archive of task 063's payload, when DEV-01's
  release verification runs on it, then its `UIRequiredDeviceCapabilities`
  keys and deployment targets equal `distribution` in `perf/budgets.yaml`,
  and its macOS executables are arm64-only (DEV-01, `@release`).
- **B4.** Given an upload that is started, queued for review or awaiting
  approval, when the release record is checked, then it reports the release
  pending with its next owner action, never as published.
- **B5.** Given a rejection, requested changes or a changed payload, when
  the release record is checked, then it reports the release incomplete and
  names verification as the next step.

## Architecture scenarios

- **A1.** Given the release record, when the binary identifiers and digests
  it names are compared with the sealed manifest of task 063's payload, then
  they are equal (`@release`).
- **A2.** Given the release record, when it is scanned, then it holds no
  credential, signing identity, review access detail or device identifier.

## Seeded deviations

On disposable branches:

- Compare the install with a candidate record of another digest: B1 fails.
- Record a queued review as published: B4 fails.
- Put a signing identity in the release record: A2 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B5, A1, A2 and the deviations above. The handoff cites P17-bdd A3 and
063-bdd A1, which read the owner block and the single upload route from the
pipeline files. It records once the submission's run through task P17's
pipeline and the published App Store record, with its device requirements
against `distribution` and its privacy claims and metadata against task
062's reconciled declarations, because a plain scenario reads neither the
hosted build nor the Store.
