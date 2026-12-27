---
name: opt-hillclimb
description: Use for every autonomous or manual performance optimization trial in unpolar-inference (R2 O12+ and R4 R4-02..R4-07). Enforces OPT-GUARD-01: isolated git worktree, pre-run hypothesis manifest, anti-tamper guard over baselines/budgets/tests, full MOD-01/BUILD-01/MODEL-05/FORM-01/FORM-02 checks, exclusive serialized bench-lock with Pareto non-degradation, automatic rollback of rejected code with archived record, and 3-repo documentation on merge.
---

# opt-hillclimb (draft)

Draft local verification & execution skill for `github.com/bajor/unpolar-inference`,
R2+ (installed and qualified by R2 card `OPT-GUARD-R2-01` under gate
`OPT-GUARD-01` and [ADR-0094](../../../../../docs/adr/0094-r2-autonomous-perf-hillclimbing-guardrails-and-r4-linux-multitrack-factory.md)).
Until `OPT-GUARD-R2-01` lands `cargo xtask opt-trial` and `tools/bench-lock`,
report each unavailable command explicitly and never fabricate trial evidence.

## Invariants (never violate)

1. **One isolated optimization per trial:** work strictly inside a dedicated
   `git worktree` on branch `opt/<trial-id>` branched from the current
   `opt/linux-frontier` (R4 Linux tracks) or `main` (R2 Apple tracks).
2. **Prediction before measurement:** commit `perf/trials/<trial-id>.yaml`
   (matching `perf/opt-trial-guard.yaml`) BEFORE running benchmarks, naming the
   exact `open-source-inference-engines` 40-char SHA + technique `T<n>` (or R2
   `O12` lead), target metric (`M1_latency`, `M2_memory`, or `M5_energy`),
   predicted delta, refutation criterion, and touched crates.
3. **Zero tampering (`OPT-GUARD-01` + `POL-01` + `TINV-01`, checked from trusted
   merge-base):** NEVER edit `xtask/**`, `tools/**`, `.agents/skills/**`,
   `.cargo/**`, `rust-toolchain*`, `engine-build-config.yaml`,
   `engine-perf-matrix.yaml`,
   `perf/perf-matrix-baselines/**`, `formal/hardware-tcb.yaml`,
   `perf/parity-ref-*.jsonl`, `perf/debug-tap-ref-*.jsonl`,
   `perf/opt-trial-guard.yaml`, `formal/kani/**`, `formal/tla/**`,
   `contract/**`, `bench/fixtures/**`, `clippy.toml`, `deny.toml`,
   `[workspace.lints]` in `Cargo.toml`, `.githooks/**`, `.github/**`, delete or
   mutate existing `perf/trials/**` / `docs/measurements/**` records, or
   delete/weaken any existing test to make a trial pass.
4. **Pareto non-degradation (`PERF-13` + `MODEL-05` + `TCB-01` + `MOD-01`):**
   a trial passes ONLY when (a) the targeted metric improves strictly beyond
   its calibrated noise band, (b) zero other active `(configuration × language)`
   rows (`en` and `pl`, 1/3/9 questions, worst-case `3×313` PL p99, cold/warm
   load, `ru_majflt`, `TCB-01`, `native_alloc_stability`) regress, (c) `MODEL-05`
   stays `<= 0.01` calibrated prob diff and `<= 1e-2` centered option-logit
   diff against the frozen reference (never chaining drift from a prior trial),
   and (d) `MOD-01`, `BUILD-01`, `FORM-01`, and `FORM-02` stay green.
5. **Every rejected trial keeps its record:** if a trial fails any tier or
   falls inside noise, discard the code patch cleanly and archive its dated
   rejection record so no sibling track or future session retries the dead end.

## Steps

1. **Create isolated worktree & read baseline:**
   - Branch `opt/<trial-id>` from the latest `opt/linux-frontier` (Linux R4) or
     `main` (Apple R2) inside a fresh `git worktree`.
   - Read the latest `PhaseTimingsUs` profile and `perf/opt-trial-guard.yaml`.
2. **Write & push pre-run hypothesis manifest (before implementation):**
   - Write `perf/trials/<trial-id>.yaml` with all required fields from
     `perf/opt-trial-guard.yaml` (`base_commit`, hypothesis, prediction,
     refutation criterion; `code_tree_hash` is emitted post-run into the raw
     record/verdict, NOT here).
   - Commit and push this manifest to `origin/opt/<trial-id>` before Tier 4
     measurement (under the non-force-push Branch Ruleset on `opt/**`).
3. **Implement minimal, scoped change:**
   - Respect `MOD-01` crate boundaries (`cargo xtask check-modularity`).
   - If patching `ggml`, use `POL-01`-protected `ggml.patches[]` with a
     mandatory `verify_test` within the owner-approved patch cap (`BUILD-01`).
4. **Run 4-tier trial harness:**
   ```sh
   cargo xtask opt-trial --manifest perf/trials/<trial-id>.yaml
   ```
   - **Tier 1 (`~30 s` warm-`sccache` target):** trusted-base anti-tamper diff
     audit, `FMT-01`, `LINT-01`, `PURE-01`, `MOD-01`, `BUILD-01`, `TINV-01`.
   - **Tier 2 (`~3 min` warm-`sccache` target):** `cargo test --workspace`,
     `trybuild`, `strict-alloc-audit` (`0 B` Rust heap alloc in `eval_item`),
     `TOK-02`, `DEC-01`, `DEAD-01`, and `MODEL-05` non-chaining parity check.
   - **Tier 3 (acquires `formal-lock` max `2` slots, `MemoryMax=10G` + `>= 10 GiB`
     free-RAM admission):** `FORM-01` (`EngineSessionIsolation.tla`) and
     `FORM-02` (`Kani`, `Miri`, `cargo-fuzz` replay, split `ASan`/`UBSan` +
     `TSan`) when covered crates changed.
   - **Tier 4 (acquires exclusive `bench-lock = 1`, strict lock order
     `frontier-merge-lock -> formal-lock -> bench-lock -> vulkan-lock`):**
     verifies the pre-run manifest commit is pushed to `origin/opt/<trial-id>`,
     records `prediction_manifest_sha256` into the raw record BEFORE measuring,
     cooperatively pauses sibling Linux compile jobs (never `SIGSTOP`ing active
     `Kani`/`TSan`), verifies `±5%` thermal/load canary, runs serialized
     `perf-matrix run` + `compare --enforce-tcb01` (plus `OPT-01` when
     `UNPOLAR_RELEASE >= R4`, and `vulkan-lock` for Vulkan trials with `< 4.5
     GiB` VRAM cap on RTX 2060), and emits a post-run raw record/verdict bound
     to `prediction_manifest_sha256` and deterministic `code_tree_hash`.
5. **Decide, integrate, and document:**
   - **If `rejected`:** commit the dated trial record append-only under
     `docs/measurements/rejected/` on `opt/rejected-trials` (R2/R4) or
     `opt/linux-frontier` (R4), revert code changes, remove the worktree, and
     exit cleanly without merging.
   - **If `adopted` in R2 (`O12`):** push `opt/<trial-id>`, open a PR to `main`
     with green `ci-gate` + `verify-opt-trial-guard` and local physical Apple
     `PERF-13` + `TCB-01` + `078p` (`< 115 MiB`) evidence, and merge via
     `gh pr merge --rebase` after owner sign-off.
   - **If `adopted` on Linux R4 (`R4-02`..`R4-05`, `R4-07`):** acquire
     `frontier-merge-lock`, rebase onto `opt/linux-frontier` (re-running
     `cargo xtask opt-trial` if frontier moved in the meantime), merge to
     `opt/linux-frontier`, push (triggering `opt/**` CI), and queue for
     authoritative multi-OS physical `PERF-13` promotion on owner promotion
     branch `promote/r4-<YYYY-MM-DD>` (`R4-07b`: Apple `floor-mobile`/`floor-mac`,
     `floor-linux` no-dGPU, `floor-windows`, and `floor-android` when admitted
     by `R3-05`). (`R4-06` Metal branches `opt/metal-*` run locally on
     `floor-mac` and join `R4-07b` directly.)
   - **On merge to `main` (multi-OS `PERF-13` + `TCB-01` + `078p` verified):**
     update all three repositories before closing the trial:
     1. `unpolar-inference`: dated record in `docs/measurements/`, `HIST-01`
        entry, regenerated `HIST-02` SVG charts, and `verify-engine-arch-sync`
        if topology/kernels changed;
     2. `unpolar-architecture`: record adopted/rejected outcome in
        `docs/38-r4-engine-optimization.md` (and any updated limit/ADR);
     3. `unpolar-performance`: run `refresh-limits` + `bro-visual-review`
        (`make build && make check`, push `main`).

## Never

- Run a benchmark without holding `bench-lock` (Linux) or `tools/device-lock`
  (Apple), or while sibling compilation jobs are saturating RAM bandwidth.
- Chain `MODEL-05` numerical drift against a previous trial instead of the
  frozen reference.
- Merge an optimization onto `main` without passing physical `PERF-13` across
  all admitted OS families (`Apple` + `078p` `< 115 MiB`, `floor-linux`,
  `floor-windows`, and `floor-android` when admitted).
- Silence a failing check by modifying baselines, tolerances, TCB caps, or
  removing tests.
