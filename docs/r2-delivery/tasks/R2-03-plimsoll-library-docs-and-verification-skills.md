---
type: Issue
id: "R2-03"
trail: R2-RES
release: R2
repository: github.com/bajor/unpolar-inference
depends_on: ["065a"]
owner_gate: false
status: Deferred
---
# R2-03. `plimsoll` library docs, `optimizations/` folder + metrics catalog, and pre-push skills (`OPT-METRICS-01`, `DOCS-OPT-01`, `DOCS-SYNC-01`)

**[user requirement, 2027-01-02 UTC; [ADR-0101](../../adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)]**
Documentation and verification tooling only (`no_runtime_code_changes: true`) —
**zero changes to product or engine runtime code** (no edits to Swift/C++/Rust
inference execution paths). Prepares **`plimsoll`** (currently hosted at
`github.com/bajor/unpolar-inference` through R1/R2) with:
1. comprehensive standalone public-library documentation as if external Apple
   developers will adopt `plimsoll` directly in their own iOS, iPadOS, and
   macOS apps and extensions;
2. a structured **`optimizations/`** folder where **every optimization**
   (both `Accepted` and `Rejected`, starting from the stock `llama.cpp b12110`
   baseline) lives in its own numbered subfolder with a complete, meaningful
   metrics vector (`metrics.json`), human write-up (`README.md`), and
   `evidence.json`, indexed by an auto-generated Table of Contents in
   `optimizations/README.md` and a single-page trajectory dashboard with 5
   global multi-metric SVG charts in the repository's root `README.md`; and
3. three repo-local verification skills wired into `.githooks/pre-push` and
   portable PR CI (`Stage: I`, active in R2+ regardless of the `R3-DEC-01`
   outcome): **`verify-optimization-metrics`** (`OPT-METRICS-01`),
   **`verify-optimization-docs`** (`DOCS-OPT-01`), and
   **`verify-docs-code-sync`** (`DOCS-SYNC-01`).

## Read first

- [ADR-0101](../../adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)
  (R2 scope, `plimsoll` brand, and R3 decision/optimization rules)
- [Section 2.0: Product intent and primitives guiding principle](../../02-product-business-architecture.md#20-product-intent-and-user-control)
- [Section 20.3: Gate catalog](../../20-enforcement.md#203-gate-catalog)
  (`OPT-METRICS-01`, `DOCS-OPT-01`, `DOCS-SYNC-01`, `OPT-01`, `MODEL-05`,
  `PERF-08`)
- [Section 21: Skills](../../21-skills.md)
- [Section 34: Inference optimization program](../../34-inference-optimization.md)
  (`M1`–`M6` baseline metrics and `homelab` vs Apple testing split)
- `github.com/bajor/unpolar-inference/Package.swift`, `contract/profiles.yaml`,
  `contract/VERSION`, and `docs/diagrams/architecture.svg`

## Where we test (`homelab` vs Apple device)

- **`homelab` (`linux-opt-host`, AMD Ryzen 5 2600X `x86_64`):** runs all Python
  unit tests for all three verification skills, schema/arithmetic checks, SVG
  chart rendering checks, link/anchor/contract checks, seeded-break tests, and
  `make check-fast-portable`.
- **Apple device (`floor-mobile` / `floor-mac`):** not required for this card
  because zero runtime code changes; all baseline numbers seeded into
  `optimizations/00-baseline-llamacpp-b12110/` and `docs/memory-and-limits.md`
  must link existing physical Apple records (`065a`, `078`, `078p`,
  `M-2026-12-09`) with exact **[measured]** / **[computed]** / **[assumption]**
  tags.

## Deliver

### 1. Comprehensive standalone public-library documentation for `plimsoll`

Authored in English matching `github.com/bajor/unpolar-inference`,
self-contained for external Apple developers with zero `unpolar`-only
assumptions, and clearly separating shipped R1 `llama.cpp` APIs from
conditional R3 proposals:

- `README.md`: concise library overview (what `plimsoll` is — named after the
  Plimsoll load line below the iOS `Jetsam` ceiling — target workload: prefill
  + option logits with zero generated tokens inside `<= 124 MiB`), supported
  Apple platforms/floors, SwiftPM installation snippet, minimal working
  decision-scoring example, a prominent **single-page
  `## Optimization Trajectory vs stock llama.cpp`** section (`<!--
  opt-trajectory:begin -->` ... `<!-- opt-trajectory:end -->`) embedding all 5
  global multi-metric SVG charts from `optimizations/charts/opt-*.svg` and an
  auto-generated delta summary table linking each optimization subfolder
  (`optimizations/<NN>-<id>/README.md`), and a navigation table to `docs/` and
  `optimizations/`.
- `docs/getting-started.md`: step-by-step SwiftPM integration for iOS/iPadOS
  App Extensions (including Safari Web Extensions) and macOS persistent XPC
  services, read-only bundled `mmap` model setup, and required build flags.
- `docs/api-reference.md`: complete reference for every exported `public`
  declaration in shipped `Package.swift` library products (`DecisionKit`,
  `DecisionEngine`, `InferencePort`, model admission, calibration readout,
  state-reuse lifecycle, cancellation, concurrency guarantees, and error codes).
- `docs/memory-and-limits.md`: exact memory physics (`180 MiB` iOS Jetsam
  ceiling, `124 MiB` cap, `< 115 MiB` real-load gate, `730 MiB` macOS XPC cap),
  `mmap` vs `phys_footprint`, `use_extra_bufts = false`, hybrid Gated DeltaNet
  + KV cache math, and `contract/profiles.yaml` caps.
- `docs/model-format.md`: model artifact contract (`contract/VERSION`),
  format-2 prompt/option-code contract, `pico`/`pico-t` vocab trimming and
  quantization, calibration files, and dense-only admission rules.
- `docs/architecture.md`: public library architecture overview linking
  `docs/diagrams/architecture.svg` and cleanly separating shipped R1 components
  from conditional R3 architecture (`R3-DEC-01`).

### 2. Repository `optimizations/` folder layout and meaningful metrics catalog

Every optimization experiment (starting from the stock `llama.cpp b12110`
baseline and including both `Accepted` and `Rejected` trials) is documented in
its own numbered subfolder under `optimizations/` with an auto-generated Table
of Contents in `optimizations/README.md`:

```text
Legend: / directory; generated files are checked byte-for-byte by CI.

optimizations/
├── README.md                        # Metrics guide + generated ToC
├── metrics-schema.json              # Schema for M1-M6 + anti-metrics
├── trajectory.json                  # Append-only SSOT from subfolders
├── charts/                          # 5 global multi-metric SVG charts
│   ├── opt-latency-ms.svg           # 1. M1/M4 latency, prefill, cold
│   ├── opt-memory-mib.svg           # 2. M2 MiB, headroom, allocs
│   ├── opt-compute-cpu-energy.svg   # 3. M5 CPU, GPU, energy, thermal
│   ├── opt-phases-and-bandwidth.svg # 4. M6 phase % + effective GB/s
│   └── opt-tradeoff-and-parity.svg  # 5. Pareto (MiB vs p95) + M3
├── 00-baseline-llamacpp-b12110/     # Stock llama.cpp b12110 baseline
│   ├── README.md                    # Setup, repro cmd, metrics table
│   ├── metrics.json                 # Baseline M1-M6 metrics vector
│   └── evidence.json                # Links to M-2026-12-09 & 065a
└── 01-<opt-id>-<slug>/              # One subfolder per trial
    ├── README.md                    # Hypothesis, homelab/Apple, delta
    ├── metrics.json                 # Trial M1-M6 metrics vector
    └── evidence.json                # Commit SHA, record_path, profile
```

**Six measured metric families (`optimizations/metrics-schema.json`, mapped 1:1
to [section 34.2](../../34-inference-optimization.md#342-metrics) `M1`–`M6`,
plus a separate anti-metric ban rule so every optimization clearly shows
whether `plimsoll` moves in the right direction):**

1. **Family 1 (`M1`) — Item latency, tail & cold start (`ms` / `%`):**
   - `item_latency_p50_ms`, `item_latency_p95_ms`, `item_latency_p99_ms` (full
     post: 1 and 3 questions on `floor-mobile`; 1, 3, and 9 on `floor-mac`,
     `N >= 20` warm + 3 fresh processes),
   - `cold_start_ms` (fresh-process load + mmap to first prefill ready) and
     `cold_vs_warm_delta_pct`.
2. **Family 2 (`M2`) — Memory, Jetsam headroom & allocator pressure (`MiB` / counts):**
   - `phys_footprint_peak_mib` (authoritative Jetsam metric),
     `phys_footprint_steady_mib` (post-inference retention / leak check),
   - `cap_headroom_mib` (`cap_mib - phys_footprint_peak_mib`) and
     `jetsam_headroom_mib` (`kernel_limit_mib - phys_footprint_peak_mib`),
   - `peak_delta_over_empty_mib` (engine charge above an empty process),
   - `wired_mib` (mandatory on macOS Metal XPC),
   - `major_page_faults` (`ru_majflt` / `task_events_info.pageins`),
   - `hot_path_heap_alloc_count`, `hot_path_heap_alloc_bytes` (heap
     allocations inside the hot prefill/question loop — target `0`),
   - `jetsam_kills` (observed count; must equal `0` for `baseline` and
     `Accepted` entries).
3. **Family 3 (`M3`) — Correctness & `MODEL-05` parity:**
   - `parity_reference` (`stock_llamacpp_b12110` by default, or
     `pytorch_fp32_cpu` for non-BLAS `Q8_0` trials such as `O07`),
   - `model05_max_prob_drift` (hard gate `<= 0.01` against `parity_reference`
     for `Accepted`),
   - `model05_p95_prob_drift` (separates isolated outlier from systematic bias),
   - `option_logit_max_abs_err` (`<= 1e-2` centered option logits for
     `Accepted`),
   - `gate_flip_count` (observed count outside the `0.01` threshold band; must
     equal `0` for `Accepted`),
   - `non_finite_count` (observed `NaN`/`Inf` count; must equal `0` for
     `Accepted`),
   - optional `stock_blas_drift_info` (informational delta vs stock BLAS when
     `parity_reference = pytorch_fp32_cpu`, kept separate from the gate pass).
4. **Family 4 (`M4`) — Prefill rate, per-question cost & front-end overhead (`ms` / `tok/s`):**
   - `prefill_p50_ms`, `prefill_p95_ms`, `prefill_tok_per_s`,
   - `question_p50_ms`, `question_p95_ms` (marginal cost per question `c`),
   - `state_copy_ms` (`seq_cp` / state-copy overhead between questions),
   - `tokenize_ms`, `prompt_render_ms` (tokenizer + template overhead).
5. **Family 5 (`M5`) — Compute, CPU/GPU efficiency, energy & thermal:**
   - `cpu_user_ms_per_item`, `cpu_sys_ms_per_item` (separates compute from
     kernel/syscall/lock/fault overhead),
   - `cpu_utilization_ratio` (`(cpu_user + cpu_sys) / wall_ms` — exposes
     parallel scaling vs thread contention, making "less memory for slightly
     more CPU" trade-offs immediately visible),
   - `gpu_time_ms_per_item` (macOS Metal only — confirms real GPU placement and
     catches silent CPU fallback),
   - `energy_battery_pct_per_hour` (Mac `2,100 s` `IOPSCopyPowerSourcesInfo`,
     no `sudo`/`powermetrics`) and optional `energy_mj_per_item` (Apple Power
     Profiler `300 s` capture, mandatory on milestone cards `O01`/`O14`/`O15`),
   - `thermal_state_end` (`nominal | fair | serious | critical`) and
     `thermal_drift_pct` (p95 slowdown between first 5 and last 5 items in a
     sustained run).
6. **Family 6 (`M6`) — Phase breakdown, memory bandwidth & footprint sizes (diagnostic):**
   - `phase_breakdown_pct` (`tokenize`, `gdn_layers`, `attention_layers`,
     `lm_head`, `state_copy`, `other` — summing to `100% ± 0.5%`),
   - `effective_mem_bw_gb_s` (effective memory bandwidth vs hardware ceiling),
   - `artifact_size_mib` and `binary_size_mib` (model file and static engine
     binary/xcframework size).

**Separate anti-metric ban rule (enforced by `OPT-METRICS-01`):**
- **No `decode tok/s`** (`plimsoll` generates `0` tokens — prefill + option
  logits only);
- **No raw `RSS` replacing `phys_footprint`** (Apple `RSS` omits compressed
  and IOKit pages and misleads against Jetsam);
- **No `homelab` (`x86_64`) latency or memory points in Apple series**
  (`homelab` screening lives in a separate `homelab_screening` hypothesis
  object and never enters Apple trajectory charts).

**Series comparability & baseline seeding (`optimizations/00-baseline-llamacpp-b12110/`):**
- Every entry declares `(series_id, device, backend, model_artifact, workload)`
  and deltas are **computed strictly within the same `series_id`** (after
  verifying that `device`, `backend`, `model_artifact`, and `workload` agree
  across all entries in that `series_id` — preventing e.g. `macos-metal` from
  ever comparing against `macos-cpu-ref` or mismatched workloads).
- Historical reference records (`is_historical_reference: true`, such as
  `M-2026-12-09`) may explicitly encode uncollected fields as
  `{"status": "not_measured"}` (never inventing values); such fields are
  omitted from delta calculations and chart series rather than blocking
  validation.
- Seeded with:
  (a) the historical stock **`llama.cpp b12110`** `M-2026-12-09` reference
  records (`is_historical_reference: true`) with their exact original workloads
  and evidence tags (`iPad Air M3` `pico-t Q8_0` 256-token state: prefill
  `967.08 ms` **[measured]**, per-question `192.51 ms` **[measured]**,
  3-question sum `1,544.61 ms` **[computed from measured `M-2026-12-09`]**,
  10-filter run peak `107.89 MiB` **[measured]**, uncollected warm `p95`/`p99`
  marked `not_measured`; and `floor-mac` Metal 3-filter run `337.1 ms` /
  `224.9 MiB` **[measured]**); and
  (b) the frozen R1 baseline series (`065a` `B0-R1-065a` on `floor-mobile` and
  `floor-mac` Metal + CPU-ref, stock `llama.cpp b12110`, distinct `series_id`
  per backend/profile) as the authoritative baseline series against which every
  R3 optimization (`O05`–`O15` and any R3 engine change) is plotted sequentially
  within its matching `series_id`.
- All 5 global SVG charts (`optimizations/charts/opt-*.svg`) share the same
  chronological X-axis starting at `00-baseline-llamacpp-b12110`, use solid
  connected markers for `Accepted` steps and hollow annotated markers off the
  active curve for `Rejected` steps, and annotate trade-offs cleanly.

### 3. Three repo-local verification skills (`pre-push` + portable PR CI, `Stage: I`)

1. **Skill #1 — `verify-optimization-metrics` (gate `OPT-METRICS-01`):**
   - Add `.agents/skills/verify-optimization-metrics/SKILL.md` and
     `.agents/skills/verify-optimization-metrics/scripts/verify_optimization_metrics.py`
     (with unit tests under `tests/`).
   - Runs fail-closed in `.githooks/pre-push` and portable PR CI via
     `make check-opt-metrics`, validating `optimizations/metrics-schema.json`,
     every `optimizations/<NN>-<id>/metrics.json`, and
     `optimizations/trajectory.json`:
     - enforces all required fields and units across all 6 measured metric
       families (`M1`–`M6`), allowing `{"status": "not_measured"}` strictly for
       platform-inapplicable fields (e.g., `gpu_time_ms_per_item` on iOS),
       non-milestone energy fields, or historical reference seeds
       (`is_historical_reference: true`) so missing historical fields are never
       fabricated and are cleanly omitted from deltas and charts;
     - rejects forbidden anti-metrics (`decode_tok_s`, `rss_mib`, or `homelab`
       records inside any Apple `series_id`);
     - enforces arithmetic and monotonicity invariants whenever the referenced
       fields are present (`p50 <= p95 <= p99`,
       `cap_headroom_mib == cap_mib - phys_footprint_peak_mib` within
       `0.02 MiB`, `jetsam_headroom_mib == kernel_limit_mib - phys_footprint_peak_mib`,
       `phase_breakdown_pct` sum `100% ± 0.5%`, `cpu_utilization_ratio` matches
       `(cpu_user_ms_per_item + cpu_sys_ms_per_item) / wall_ms`);
     - validates non-negative integer/finite types for `jetsam_kills`,
       `non_finite_count`, and `gate_flip_count` on **all** trials (so trials
       rejected due to a Jetsam kill, NaN, or flip stay truthfully recorded as
       `Rejected`), while enforcing hard adoption limits (`jetsam_kills == 0`,
       `non_finite_count == 0`, `gate_flip_count == 0`,
       `model05_max_prob_drift <= 0.01` against declared `parity_reference`,
       `option_logit_max_abs_err <= 1e-2`, and
       `phys_footprint_peak_mib <= cap_mib`) strictly on `baseline` and
       `Accepted` entries;
     - cross-checks that every numeric metric cited in `metrics.json` matches
       its linked `docs/measurements/**/report.json` (when present), computes
       deltas strictly within matching `series_id` (verifying uniform
       `(device, backend, model_artifact, workload)` across the series), and
       **rejects any `Accepted` entry that regresses any gated metric (`M1`,
       `M2`, `M3`, `M4`, `M5`) beyond its recorded noise threshold** per
       [section 34.4](../../34-inference-optimization.md#344-rules-for-every-experiment-and-testing-split-homelab-vs-apple)
       (written trade-off notes document within-threshold shifts or explain
       `Rejected` outcomes, and never waive the adoption rule).
2. **Skill #2 — `verify-optimization-docs` (gate `DOCS-OPT-01`):**
   - Add `.agents/skills/verify-optimization-docs/SKILL.md` and
     `.agents/skills/verify-optimization-docs/scripts/verify_optimization_docs.py`
     (with unit tests under `tests/`).
   - Provides three modes:
     - `--scaffold <NN> <opt-id> <slug>`: creates a compliant subfolder
       `optimizations/<NN>-<opt-id>-<slug>/` with pre-populated `README.md`
       (hypothesis, pre-run prediction, `homelab` vs Apple split, metric delta
       table, trade-off analysis, verdict), `metrics.json`, and `evidence.json`.
     - `--render` (invoked via `make opt-charts`): deterministically aggregates
       all `optimizations/<NN>-*/metrics.json` into `optimizations/trajectory.json`,
       renders all 5 global SVG charts (`optimizations/charts/opt-*.svg`),
       rewrites the generated Table of Contents block in
       `optimizations/README.md`, and rewrites the generated
       `<!-- opt-trajectory:begin/end -->` block in root `README.md` containing
       **all 5 SVG embeds** (`![...](optimizations/charts/opt-*.svg)`) and the
       series-matched delta table linking every optimization subfolder.
     - `--check` (runs fail-closed in `.githooks/pre-push` and portable PR CI
       via `make check-docs-sync`):
       (a) enforces 1:1 bijection between `optimizations/<NN>-*/` subfolders,
       `optimizations/trajectory.json`, the Table of Contents in
       `optimizations/README.md`, and the summary table in root `README.md`
       (zero orphan folders, zero missing `README.md`/`metrics.json`/
       `evidence.json`, zero broken `record_path` links);
       (b) verifies byte-identical freshness of `optimizations/trajectory.json`,
       all 5 SVG charts (`optimizations/charts/opt-*.svg`), the generated ToC
       in `optimizations/README.md`, and the entire generated
       `<!-- opt-trajectory:begin/end -->` block in root `README.md` (all 5
       SVG embeds + delta table); and
       (c) detects any diff modifying engine optimization paths (`Sources/`,
       `crates/`, `ggml`, `contract/profiles.yaml`) or adding/modifying any
       file under `docs/measurements/**`, requiring matching experiment IDs and
       `record_path` links across the corresponding `optimizations/<NN>-*/`
       subfolder and every added/modified measurement record file (requiring
       changes to rendered SVGs / `README.md` only when a fresh render differs,
       or an explicit `No-Optimization-Doc-Change: <reason>` trailer for pure
       non-performance refactors).
3. **Skill #3 — `verify-docs-code-sync` (gate `DOCS-SYNC-01`):**
   - Add `.agents/skills/verify-docs-code-sync/SKILL.md` and
     `.agents/skills/verify-docs-code-sync/scripts/verify_docs_code_sync.py`
     (with unit tests under `tests/`).
   - Runs fail-closed in `.githooks/pre-push` and portable PR CI via
     `make check-docs-sync`, checking **bidirectional** consistency between
     `plimsoll` library docs (`README.md`, `docs/**/*.md`, `optimizations/**/*.md`)
     and actual repository code using one shared shipped public API inventory:
     - **Products/targets (both directions):** every SwiftPM product/target
       named in docs exists in `Package.swift`, and every shipped public
       library product in `Package.swift` is documented.
     - **Shipped public API surface (both directions, same inventory):**
       construct one authoritative inventory of exported `public`
       types/protocols/methods belonging to shipped `Package.swift` library
       products (excluding non-library internal targets such as
       `RuntimeExperiments`, plus exported `pub` / `extern "C"` symbols from
       shipped `crates/` and C ABI headers if `R3-DEC-01 = YES`, with an
       explicit reviewed allowlist only for internal SPI/testkit helpers).
       Verify **both** that every public API symbol cited in
       `docs/api-reference.md`, `README.md`, and `docs/getting-started.md`
       belongs to that shipped inventory **and** that every declaration in that
       shipped inventory is documented in `docs/api-reference.md`.
     - **Caps & contract parameters:** numeric limits, caps, and profile
       parameters in `docs/memory-and-limits.md` and `README.md` match
       `contract/profiles.yaml` and `contract/VERSION`.
     - **Links & scope:** zero broken relative file links or `#anchor`
       fragments across `README.md`, `docs/**/*.md`, and `optimizations/**/*.md`,
       and zero conditional R3 designs described as already shipped.

### 4. Hook & CI wiring plus seeded-break proofs

- Wire `verify_optimization_metrics.py --check` (`OPT-METRICS-01`),
  `verify_optimization_docs.py --check` (`DOCS-OPT-01`), and
  `verify_docs_code_sync.py --check` (`DOCS-SYNC-01`) into `Makefile`
  (`make check-opt-metrics` and `make check-docs-sync`, both invoked by
  `make check-fast-portable`), `.githooks/pre-push`, and GitHub Actions
  portable PR CI (`ubuntu-latest`).
- Run and record three seeded-break tests before closing the card:
  (a) seed an anti-metric (`decode_tok_s`) or broken headroom arithmetic in a
  scratch `metrics.json` -> confirm `OPT-METRICS-01` fails closed naming the
  violation;
  (b) add a scratch measurement record or remove one SVG embed from `README.md`
  -> confirm `DOCS-OPT-01` fails closed;
  (c) rename a documented public symbol, add an undocumented exported symbol,
  or alter a cap in `contract/profiles.yaml` without updating docs -> confirm
  `DOCS-SYNC-01` fails closed; revert all scratches and confirm green pass.

## Acceptance

- Standalone `plimsoll` library docs (`README.md` + 5 `docs/*.md`), the
  `optimizations/` folder with `README.md` (auto-generated ToC),
  `metrics-schema.json`, `trajectory.json`, `00-baseline-llamacpp-b12110/`
  (seeded from verified stock `llama.cpp b12110` baselines), and all 5 global
  SVG charts (`optimizations/charts/opt-*.svg`) embedded in root `README.md`
  exist in `github.com/bajor/unpolar-inference` and cite only tagged facts.
- Zero changes to runtime inference code (`Sources/`, `ggml`, `contract/`).
- All three skills (`verify-optimization-metrics` / `OPT-METRICS-01`,
  `verify-optimization-docs` / `DOCS-OPT-01`, and `verify-docs-code-sync` /
  `DOCS-SYNC-01`) pass unit tests on `homelab`, pass their seeded-break proofs,
  and run in `.githooks/pre-push` and portable PR CI in
  `github.com/bajor/unpolar-inference` (`Stage: I`).
- All three skills remain active in R3 regardless of the `R3-DEC-01` outcome
  (branch YES extends `DOCS-SYNC-01` to shipped Rust/FFI symbols; branch NO
  keeps it over `llama.cpp` + Swift `DecisionKit`).
