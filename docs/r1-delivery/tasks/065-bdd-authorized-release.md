---
id: "065-bdd"
trail: H
repository: et/unpolar/unpolar
depends_on: ["065"]
verifies: "065"
status: Planned
---
# 065-bdd. Gherkin scenarios for 065: Authorized release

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
`@REQ-DEVICE-FLOOR`.

- **B1.** Given the published App Store build, when it is installed from the
  Store on the floor iPhone, iPad and Mac, then its version, build and
  digests match task 064's candidate (`@device`).
- **B2.** Given that released install on each floor device, when the R1
  core journeys run with no purchase and no account, then they reach the
  results task 064 recorded, with no model activated and with the prebuilt
  defaults active (`@device`).
- **B3.** Given the published App Store record, when its device
  requirements are compared with `distribution` in `perf/budgets.yaml`, then
  they match, so the store alone restricts devices (DEV-01).
- **B4.** Given an upload that is started, queued for review or awaiting
  approval, when the release record is checked, then it reports the release
  pending with its next owner action, never as published.
- **B5.** Given a rejection, requested changes or a changed payload, when
  the release record is checked, then it reports the release incomplete and
  names verification as the next step.

## Architecture scenarios

- **A1.** Given the submitted binary, when its identifiers and digests are
  compared with the sealed payload of task 063, then they are equal, and
  the submission ran through task P17's delivery pipeline behind its owner
  block, with no second upload route.
- **A2.** Given the release record, when it is scanned, then it holds no
  credential, signing identity, review access detail or device identifier.
- **A3.** Given the published privacy claims and metadata, when they are
  compared with task 062's reconciled declarations, then they are unchanged.

## Seeded deviations

On disposable branches:

- Compare the install with a candidate record of another digest: B1 fails.
- Record a queued review as published: B4 fails.
- Put a signing identity in the release record: A2 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B5, A1 to A3 and the deviations above.
