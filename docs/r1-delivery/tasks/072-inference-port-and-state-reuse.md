---
id: "072"
trail: I
repository: et/unpolar/unpolar
depends_on: ["071"]
status: Planned
---
# 072. Serve decisions through one port and reuse the state

**[design choice]** One interface, one serial executor, and the item's state decoded once per item.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Release scope](../../25-roadmap.md#254-releases-after-bootstrap) and [ADR-0034](../../adr/0034-inference-ships-in-r1.md)
- [Filters at inference](../../30-inference-placement.md#305-filters-at-inference)
- [Shared design](../../30-inference-placement.md#302-shared-design)

## Deliver

1. Implement `InferencePort.decide(items, filterSet) -> [ItemDecision]` over one
   serial model executor: one load or one item at a time, one sequence per
   `llama_decode`.
2. Decode the template, system message and state once per item and continue each
   filter's question from it by copying the sequence; fall back to decoding each
   prompt whole when a model does not support it.
3. Key the probability cache by item digest, question digest and model tuple
   hash, never the cover decision.

## Verification and evidence

MODEL-05's state-reuse case: a reused state's probabilities are within 0.01 of the same prompt decoded from its first token. **[measured, M-2026-11-24]** 0.000e+00 on the Mac and 3.6e-03 on the floor iPad. PERF-06 counts prompts and re-classifications per fixture.

## Stop conditions

Do not use a saved sequence state on iOS: **[measured]** its 25.2 MB buffer takes the floor iPad over the 130 MB cap. Do not set `n_rs_seq`.

## Acceptance

One decoded state serves every filter of an item, the readout matches a whole decode within tolerance, and the cache holds probabilities only.
