---
id: "O15"
trail: O
repository: github.com/bajor/unpolar-inference
depends_on: ["O14"]
status: Deferred
week: "after O14, before the mid-2027 milestone; the owner sets the week (ADR-0075)"
release: R3
---
# O15. Run the final Apple device comparison against `B0-R1-065a` and freeze the evidence

**Question.** From the frozen shipped-R1 baseline `B0-R1-065a` (and R1 start
`B0-078`) to the final adopted R3 engine build selected by
[`R3-DEC-01`](../../r2-delivery/tasks/R3-DEC-01-rust-engine-decision-gate.md)
(either the adopted Rust engine if `R3-DEC-01 = YES` or the adopted patched
`llama.cpp` build if `R3-DEC-01 = NO`), what changed in M1 to M5 across **every
physical Apple device covered by
[065a](../../r1-delivery/tasks/065a-r1-full-device-performance-baseline-before-r2.md)**
(`floor-mac`, `floor-ipad`, and `floor-iphone`, carrying forward only `065a`'s
documented exceptions per the frozen-baseline exception in
[ADR-0099](../../adr/0099-mobile-floor-preference-iphone-air-then-ipad-air-m3.md)),
and which step caused each change?

## Read first

- [Section 34.7](../../34-inference-optimization.md#347-engine-evaluation): the engine evaluation
- [Card 065a](../../r1-delivery/tasks/065a-r1-full-device-performance-baseline-before-r2.md): frozen physical shipped-R1 baseline (`B0-R1-065a`)
- Decision ADR from [`R3-DEC-01`](../../r2-delivery/tasks/R3-DEC-01-rust-engine-decision-gate.md) and [`R3-DEC-02`](../../r2-delivery/tasks/R3-DEC-02-post-decision-backlog-reconciliation.md)
- **Conditional on `R3-DEC-01 = YES` (Rust engine):**
  [PERF-R2-02](../../r2-delivery/tasks/PERF-R2-02-engine-configuration-performance-matrix.md),
  [ENG-05b](../../r2-delivery/tasks/ENG-05b-unpolar-rust-engine-cutover-and-uvocab.md), and
  [REL-R2-01](../../r2-delivery/tasks/REL-R2-01-r2-release-signoff-and-cutover-closure.md)
  (`PERF-13`, `TCB-01`, `PhaseTimingsUs`)

## Deliver

1. Run the physical Apple comparison protocol matching `065a` (`B0-R1-065a`:
   every physical Apple device covered by `065a` — `floor-mac`, `floor-ipad`
   `iPad Air M3`, and `floor-iphone` `iPhone Air`, carrying forward only
   `065a`'s documented exceptions per the frozen-baseline exception in
   `ADR-0099` — separately for `en` and `pl`, with `warmup >= 3`, `measured >=
   20`, 3 fresh processes, thermal canary gate, and `floor-mac` Metal vs CPU
   reference comparison per [section
   30.4](../../30-inference-placement.md#the-metal-build-in-the-safari-handler))
   on the final adopted R3 engine build side-by-side against `B0-R1-065a` on
   the exact same fixtures. **If `R3-DEC-01 = YES`**, also emit the full
   `PERF-13` matrix (`cargo xtask perf-matrix`), `TCB-01` residual accounting,
   and 7-phase `PhaseTimingsUs`.
2. Record the full trajectory: `B0-078` and `B0-R1-065a` (`065a` frozen R1
   reference), R2 diagnostics (`O01`–`O04`, `O13`), every R3 step (`O05`–`O11`,
   plus `ENG-05`/`ENG-05b`/`O12` if `R3-DEC-01 = YES`, and `O14`), adopted or
   rejected, with its M1, M2, M3 (and `TCB-01` residual if `YES`) record, as
   the progress page of `unpolar-performance` shows it.
3. Freeze the list of numbers in the final report for the June 2027 DSS talk,
   each linked to its immutable record (and feeding `REL-R2-01` if `R3-DEC-01
   = YES`): a later change gets a new record and does not rewrite these.

## Where we test (`homelab` vs Apple device)

- **`homelab` (`linux-opt-host`, `x86_64`):** report generation, regression comparison tables against `B0-R1-065a`, and `unpolar-performance` build checks.
- **Apple device (`floor-mobile` / `floor-mac`):** authoritative final physical comparison against `B0-R1-065a` (M1–M5) providing the measured evidence for the June 2027 DSS talk.

## Acceptance

A frozen physical Apple comparison record on the adopted R3 engine (including
`PERF-13` if `R3-DEC-01 = YES`) compared 1:1 against `B0-R1-065a` that the DSS
report can cite for every number, and `unpolar-performance` (`postep.html`)
published at the same state.
