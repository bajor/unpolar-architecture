---
id: "L0-01"
trail: L0
repository: et/unpolar/unpolar-training
depends_on: ["066f-bdd", "071-bdd"]
status: Planned
---
# L0-01. Name RunPod and Hugging Face in the corpus processing record

**[design choice]** No corpus leaves the Mac until its processing record
names the machines that will hold it and what is derived from it
([ADR-0050](../../adr/0050-runpod-training-and-device-tests.md),
[section 31.3](../../31-privacy-consent-and-legal-notices.md#313-project-training-corpora)).
This is the owner's decision card.

## Read first

- [How to execute R2 cards](../README.md#how-to-execute) and the
  [agent protocol](../../r1-delivery/agent-protocol.md)
- [Section 31.3](../../31-privacy-consent-and-legal-notices.md#313-project-training-corpora)
  and [section 31.9](../../31-privacy-consent-and-legal-notices.md#319-processing-authority-and-external-admission)
- DATA-01 and LIC-01 in the [gate catalog](../../20-enforcement.md#203-gate-catalog)
- The Civil Comments row of the
  [register](../../14-licensing-strategy.md#commercial-use-register)

## Deliver

1. The privacy owner writes the 31.9 record for the project's processing of
   the scrubbed Civil Comments corpus: the project as controller; RunPod as
   the processor of the corpus on pods and on any RunPod storage the runner
   uses; Hugging Face as the processor of the run outputs, which derive from
   the corpus; the subjects, purpose, fields, the Article 6 basis that 31.3
   proposes, substantiated, the Article 9 assessment, each processor's
   Article 28 terms with their version and date, international access, and
   retention: pod storage ends when the pod stops, and run outputs stay
   until the owner deletes them.
2. Bind the approved record to the corpus. The corpus policy in the training
   repository names the record's revision digest, and DATA-01's corpus half
   fails a corpus manifest that names no record or a stale revision.
3. Add the processors to the run manifest. A run manifest names its compute
   provider and its output store, and DATA-01 fails one whose provider or
   store the bound record does not list.

## Verification and evidence

Seeded manifests: one without a record, one with the previous revision and
one with an output store the record does not list. Each fails DATA-01 and
names the field. Record the approval with the privacy owner's role and the
date; keep contract text outside git.

## Stop conditions

The agent prepares the record's facts and does not decide. If the basis
cannot be substantiated or a processor's terms cannot be obtained, stop: no
corpus is uploaded, and the loop runs on the Mac, which needs no transfer.

## Acceptance

- The record is approved and its revision digest is bound to the corpus
  policy.
- Each seeded manifest fails DATA-01 naming the field.
