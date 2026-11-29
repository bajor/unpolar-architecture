---
id: "069a"
trail: I
repository: et/unpolar/unpolar-inference
depends_on: ["069-bdd"]
status: Planned
---
# 069a. Record inference metrics with time and commit before every push

**[user requirement, 2026-11-27 UTC]** The inference repository has a
verification skill that, before every push, records the current metrics with
the UTC time and the measured commit, so the repository carries its own
metrics history the way the product's `performance/measurements/` does
([task P09](P09-device-performance-history.md)). It records runnability and
performance numbers only, never model quality
([ADR-0029](../../adr/0029-llm-named-clusters-no-evaluation.md)). It runs
after task 069 because the envelope and build produce the first real
numbers. Only its follow-up card waits for this one.

## Read first

- [Agent protocol](../agent-protocol.md)
- [HIST-01 and BUDGET-03](../../20-enforcement.md#203-gate-catalog) and
  [the inference repository](../../20-enforcement.md#208-the-inference-repository)
- [Validation protocol](../../29-device-performance.md#298-validation-protocol-and-pass-or-fail)

## Dependencies

- 066c: the repository and its locked generic skills, including
  `create-verification-skill`.
- 067 to 069: `decisions check` readouts, the tokenizer binding and the
  envelope with its build digest, which produce the metrics worth recording.

## Deliver

1. Create `docs/measurements/history/` in the repository. One entry per run:
   the UTC time, the full measured commit, tool and OS versions, the host or
   device class without device identifiers, and the current metrics: the
   fixture readout numbers `decisions check` reports (finiteness, trim
   divergence, state-reuse delta), the envelope values of
   `contract/profiles.yaml` with the measurement record each cites
   (BUDGET-03), and the `bench/` results for any measured path the change
   touched.
2. Follow `create-verification-skill` once to write
   `.agents/skills/metrics-history/SKILL.md`: before any push, run the
   commands that produce the metrics, append the entry and commit it with
   the push. A metric that cannot be measured is recorded as blocked, never
   invented.
3. Add HIST-01 to this repository's `make check`, under the stage-I rules of
   section 20.8: fail when the newest entry does not name the measured
   commit, when a measured path changed after it, or when a value lacks its
   source. Evidence-only commits after the measured commit keep the entry
   valid.

## Verification and evidence

Seed: a push with no entry for the current commit; an entry naming another
commit; a value without a source; a measured-path change after the newest
entry. Each fails HIST-01 with the entry and field named. Two runs on one
commit append two entries and both remain valid history.

## Stop conditions

No quality metric and no comparison between models (ADR-0029): the history
records whether and how fast models run, never how good they are. Do not
invent a number for an unavailable device; record blocked and stop.

## Acceptance

- `docs/measurements/history/` holds this task's first entry, naming the UTC
  time, the measured commit and each value's source.
- Each seeded fixture fails HIST-01 until a fresh entry is recorded.
- A fresh session discovers `metrics-history`, and the skill names the entry
  path and the command that produces each metric.
