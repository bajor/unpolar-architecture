# AGENTS.md: perf

On-device performance and energy benchmarks (section 29 of the architecture).
Apply the release scope in section 20.3: inference and bundled-model budgets
before R1 (ADR-0055), own Rust engine (`PERF-13`/`TCB-01`) in R2 (ADR-0084),
custom model qualification (`BYOM`) in R3 (ADR-0071, ADR-0084), import of the
project's released models in R4 (ADR-0081), opt-in local pair collection in R5
(ADR-0087), and optional one-time paid automation in R6 (ADR-0088); R1–R4 have
no collection, redaction or export checks, and no release redacts on the
device. Unmeasured
applicable budgets fail; if `pico-t` fails
R1 qualification, R1 ships macOS only rather than an empty iOS build
(ADR-0064).

- Run benchmarks with the `device-perf` skill on a physical device. Simulator
  numbers are not evidence for latency, memory, energy or thermal behavior.
- `perf/budgets.yaml` and `perf/memory-ledger.yaml` are protected.
- Replace ledger estimates with measurements, citing the measurement ID.
- Keep PERF-06 work-count tests deterministic: fixed fixtures, fake native
  bridge, no timing assertions.
- Never raise a cap or budget, or change the sample count, corpus or session
  length, to make a run pass. Report the regression.
- Keep fixtures synthetic and deterministic. Never add real user content.
- Record device model, OS build, thermal state at start and charging state with
  every result. Energy runs need the charger disconnected.
- Follow the validation protocol (architecture section 29.8): a fresh handler
  process per case, peak from the kernel `ledger_phys_footprint_peak` (never a
  sampled maximum), 3 consecutive completions to pass, every output checked
  for finiteness, and a matched kernel `memorystatus` record for any
  termination. One completed run that does not repeat is a failure.
