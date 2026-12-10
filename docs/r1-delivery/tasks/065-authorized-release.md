---
id: "065"
trail: H
repository: et/unpolar/unpolar
depends_on: ["064"]
owner_gate: true
status: Planned
---
# 065. Perform the explicitly authorized release

**[design choice]** Submission/publication is a separate human-authorized operation.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Release candidate acceptance](064-exact-candidate-review.md)
- [One-payload release](../../24-buildkite-automation.md#241-pipelines)
- [Apple release constraints](../../22-apple-verification.md#225-release-evidence-and-acceptance)

## Deliver

1. Verify explicit owner release authorization, required maintainer blocks,
   `platform/apple/shared/legal/r1-free-release-assessment.yaml` (`LEGAL-01`), confirmed App Store
   Connect EU DSA trader/non-trader status (`Art. 30–31`), exact candidate
   evidence and the authorized Store/signing access. The backlog itself grants
   none of these permissions.
2. Submit only the verified payload through task P17's delivery pipeline and its
   owner block; do not alter the binary, signing route, metadata or privacy
   claims silently.
3. Publish the verified final sealed release manifest and release notes to
   `github.com/bajor/unpolar` alongside the authorized App Store release, and
   record release identity, actual external review/publication state, supported
   configuration and follow-up ownership. Provide the user the real outcome and
   URLs.

## Verification and evidence

Match submitted identifiers/digests to task 064, confirm the authorized publication
state using the authoritative Store workflow and verify the released install when
available. Keep private credentials and review access details outside public records.

## Stop conditions

Upload started, queued review or pending approval is not completed publication.
Rejection, requested changes or a changed payload returns to verification. Never
bypass a gate, change credentials or infer approval from the preceding task.

## Acceptance

Accept this task only after authorized publication and released-install verification
of the verified payload. A pending, rejected or blocked outcome must be reported
with its next owner action, but is not completion of this task or of R1.
