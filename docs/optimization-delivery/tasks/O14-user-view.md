---
id: "O14"
trail: O
repository: et/unpolar/unpolar
depends_on: ["O12", "079-bdd"]
status: Planned
week: "T20, 2027-04-19"
---
# O14. Measure what the user sees

**Question.** With the adopted engine in the app, how fast do posts arrive
while scrolling, how many are decided before they leave the screen and
within the owner's 5 s, and what does a session cost in battery?

## Read first

- [Experiment 33.6](../../33-r1-experiments.md#336-item-arrival-rate-while-scrolling) and [33.8](../../33-r1-experiments.md#338-energy-of-a-sustained-inference-session)
- Card [079](../../r1-delivery/tasks/079-inference-performance-qualification.md): `item_latency_p95_max_ms` is the owner's 5,000 ms, with a 5 s timeout and a window of 10 posts ([ADR-0057](../../adr/0057-five-seconds-per-post.md))

## Predict

The arrival rate of an ordinary scroll on X, and the share of posts decided
before they leave the screen at B0's and at the adopted latency.

## Deliver

1. 33.6 on the floor iPhone: arrival counts per second of real scrolling,
   counts only, never text.
2. The share of visible posts decided in time, at B0 and with the adopted
   engine, from the scroll session of PERF-02.
3. 33.8's sustained run with the adopted engine, at least two battery steps,
   against B0's energy.
4. The Mac with up to nine questions (and `floor-mobile` with up to three,
   [ADR-0066](../../adr/0066-three-ios-nine-macos-questions.md)): M1 on the Metal
   build and its CPU reference (30.4).
5. The session's per-item p95 against the owner's 5,000 ms, and how many
   posts the default timeout and window leave undecided.

## Acceptance

A record with the four measurements and the share of posts decided within
the owner's 5 s.
