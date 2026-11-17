# AGENTS.md: perf

On-device performance and energy benchmarks (section 29 of the architecture).
Apply the release scope in section 20.3: collection budgets before R1, inference
and model budgets before R2, training/sync checks before R3. Unmeasured applicable
budgets fail; future model budgets do not block model-free R1 collection.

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
