---
id: "078"
trail: I
repository: et/unpolar/unpolar-inference
depends_on: ["071-bdd", "072-bdd"]
status: Planned
---
# 078. Run the qualifying tier of the decision-runtime spike

**[design choice]** The engine numbers that reach the contract come from the production runtime in a real extension handler process on the required devices, and from nothing else.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Release scope](../../25-roadmap.md#254-releases-after-bootstrap), [ADR-0034](../../adr/0034-inference-ships-in-r1.md) and [ADR-0037](../../adr/0037-inference-repository.md)
- [The decision-runtime spike](../../30-inference-placement.md#3010-the-decision-runtime-spike)
- [Physical-device protocol](../../research/pico-mobile-protocol.md)
- [Validation protocol](../../29-device-performance.md#298-validation-protocol-and-pass-or-fail)
- [M-2026-11-24](../../measurements/2026-11-24-decision-runtime-spike/index.md), the feasibility tier, whose Mac Metal numbers (1.5 times the speed, 74 to 76 MB) choose the build and qualify nothing

## Deliver

1. Fix the three harness defects of section 30.10 in `bench/` so that a missing
   fixture file, a short row and a truncated file each fail loudly, then run the
   protocol through `BasalRuntime` inside the harness's Safari extension
   handler on the required floor devices (`floor-mobile` — floor iPad or floor
   iPhone, [ADR-0065](../../adr/0065-single-mobile-floor-device.md) — plus the
   floor Mac), with a fresh
   process per case and three consecutive completions per shape. On the floor
   Mac run every case on the Metal build and on the CPU reference build, with
   the GPU-execution, peak and wired-memory, latency and agreement checks of
   [section 30.4](../../30-inference-placement.md#the-metal-build-in-the-safari-handler).
2. Record the footprint by step, the kernel peak, per-item latency with no filter, with one question and, on the Mac, with three, state reuse, the tokenizer rows and every failure,
   and write the dated measurement record.
3. In a separate reviewed change, write the values the spike sets into
   `contract/profiles.yaml` with their citations: `n_ctx`, `n_batch`,
   `n_ubatch`, threads, `n_seq_max`, `n_outputs_max`, `state_reuse`, the
   engine peak and the chosen iOS `model`, and record the per-item cost by
   number of filters for task 079.

## Verification and evidence

BUDGET-03 fails any value that does not cite an existing record. The feasibility tier of M-2026-11-24 is the expected shape of the result, not a substitute for it: an app process qualifies nothing, and a harness counts only when it runs the engine in a real extension handler process.

## Stop conditions

A locked device, a missing kernel record, a watchdog timeout, a kill or a cap breach stops that configuration. On the Mac, a missing GPU-execution signal, a Metal p95 that is not lower than the CPU reference's or an agreement miss stops the Mac release for the owner's choice (section 30.4); do not switch the shipped build. Do not retry a configuration until it passes, and do not raise a cap.

## Acceptance

Each required device has a passing configuration recorded through the production runtime in an extension handler process, or it stays unavailable, and every written contract value cites it.
