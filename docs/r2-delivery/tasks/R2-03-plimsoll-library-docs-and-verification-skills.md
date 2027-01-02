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
# R2-03. Comprehensive `plimsoll` library documentation and pre-push docs/optimization verification skills (`DOCS-OPT-01`, `DOCS-SYNC-01`)

**[user requirement, 2027-01-02 UTC; [ADR-0101](../../adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)]**
Documentation and verification tooling only — **zero changes to product or
engine runtime code** (no edits to Swift/C++/Rust inference execution paths).
Prepares **`plimsoll`** (currently hosted at
`github.com/bajor/unpolar-inference` through R1/R2) with comprehensive,
standalone library documentation as if external Apple developers will adopt it
directly in their own iOS, iPadOS, and macOS apps and extensions, and installs
two repo-local verification skills wired into `pre-push` and CI so every R3
optimization is documented and code-vs-docs drift fails closed before push.

## Read first

- [ADR-0101](../../adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)
  (R2 research scope, `plimsoll` brand, and R3 decision/optimization rules)
- [Section 2.0: Product intent and primitives guiding principle](../../02-product-business-architecture.md#20-product-intent-and-user-control)
- [Section 20.3: Gate catalog](../../20-enforcement.md#203-gate-catalog)
  (`DOCS-OPT-01`, `DOCS-SYNC-01`, `OPT-01`, `MODEL-05`, `PERF-08`)
- [Section 21: Skills](../../21-skills.md)
- [Section 34: Inference optimization program](../../34-inference-optimization.md)
- `github.com/bajor/unpolar-inference/Package.swift`, `contract/profiles.yaml`,
  `contract/VERSION`, and `docs/diagrams/architecture.svg`

## Where we test (`homelab` vs Apple device)

- **`homelab` (`linux-opt-host`, AMD Ryzen 5 2600X `x86_64`):** runs all Python
  unit tests for both verification skills, link/anchor/contract checks,
  seeded-break tests, and `make check-fast-portable`.
- **Apple device (`floor-mobile` / `floor-mac`):** not required for this card
  because zero runtime code changes; all baseline numbers cited in
  `docs/optimizations.md` and `docs/memory-and-limits.md` must link existing
  physical Apple records (`065a`, `078`, `078p`, `M-2026-12-09`) with exact
  **[measured]** / **[computed]** / **[assumption]** tags.

## Deliver

1. **Comprehensive public-library documentation for `plimsoll`** (authored in
   English matching `github.com/bajor/unpolar-inference`, self-contained for
   external Apple developers with zero `unpolar`-only assumptions, and
   distinguishing shipped R1 `llama.cpp` APIs from conditional R3 proposals):
   - `README.md`: concise library overview (what `plimsoll` is — named after
     the Plimsoll load line below the iOS `Jetsam` ceiling — target workload:
     prefill + option logits with zero generated tokens inside `<= 124 MiB`),
     supported Apple platforms/floors, SwiftPM installation snippet, minimal
     working decision-scoring example, a prominent **single-page
     `## Optimization Trajectory vs stock llama.cpp`** section embedding the
     global multi-metric SVG chart suite and an auto-generated delta summary
     table showing how each sequential optimization moves latency, peak memory,
     CPU/energy cost, and `MODEL-05` parity relative to the initial stock
     `llama.cpp b12110` baseline, and a navigation table to `docs/`.
   - `docs/getting-started.md`: step-by-step SwiftPM integration for iOS/iPadOS
     App Extensions (including Safari Web Extensions) and macOS persistent XPC
     services, read-only bundled `mmap` model setup, and required build flags.
   - `docs/api-reference.md`: complete reference for public `DecisionKit` /
     `DecisionEngine` / `InferencePort` types, model admission, calibration
     temperature readout, state-reuse lifecycle, cancellation, concurrency
     guarantees, and error codes.
   - `docs/memory-and-limits.md`: exact memory physics (`180 MiB` iOS Jetsam
     ceiling, `124 MiB` cap, `< 115 MiB` real-load gate, `730 MiB` macOS XPC
     cap), `mmap` vs `phys_footprint`, `use_extra_bufts = false`, hybrid
     Gated DeltaNet + KV cache math, and `contract/profiles.yaml` caps.
   - `docs/model-format.md`: model artifact contract (`contract/VERSION`),
     format-2 prompt/option-code contract, `pico`/`pico-t` vocab trimming and
     quantization, calibration files, and dense-only admission rules.
   - `docs/optimizations.md` + `docs/optimizations/trajectory.json` +
     `docs/charts/opt-*.svg`: structured, append-only optimization ledger and
     single-source-of-truth machine-readable dataset (`trajectory.json`)
     partitioned by explicit `(series_id, device, model_artifact, workload)`
     so deltas are **computed strictly against the matching baseline workload**
     (never comparing mismatched workloads or silently overwriting historical
     series). Seeded with:
     (a) the historical stock **`llama.cpp b12110`** `M-2026-12-09` reference
     records preserving their exact original workloads and evidence tags
     (`iPad Air M3` `pico-t Q8_0` 256-token state: prefill `967.08 ms`
     **[measured]**, per-question `192.51 ms` **[measured]**, 3-question sum
     `1,544.61 ms` **[computed from measured `M-2026-12-09`]**, 10-filter run
     peak `107.89 MiB` **[measured]**; and `floor-mac` Metal 3-filter run
     `337.1 ms` / `224.9 MiB` **[measured]**); and
     (b) the frozen R1 baseline series (`065a` `B0-R1-065a` on `floor-mobile`
     and `floor-mac`, stock `llama.cpp b12110`) as the authoritative series
     baseline against which every R3 optimization (`O05`–`O15` and any R3
     engine change) is plotted as the next chronological point and compared
     directly on identical `(device, model_artifact, workload)`. Each entry
     records: optimization ID/card, `series_id`, `(device, model_artifact,
     workload)`, hypothesis & predicted gain, what `homelab` screened vs
     authoritative physical Apple measurement (`floor-mobile` and `floor-mac`),
     M1 latency (prefill + per-question + 3q/9q total), M2 peak
     `phys_footprint` MiB, CPU time / throughput / energy (`mJ/post` or
     `CPU-ms/wall-ms`), M3 `MODEL-05` max probability drift against that
     trial's authoritative `parity_reference` (`stock_llamacpp_b12110` by
     default, or `pytorch_fp32_cpu` for non-BLAS `Q8_0` trials such as `O07`,
     with any informational stock-BLAS delta stored separately in
     `stock_blas_drift_info` so compliant `O07` trials never appear to fail
     `MODEL-05`), decision (**baseline**, **Accepted**, or **Rejected**
     — negative results preserved), evidence tags (**[measured]** /
     **[computed]** / **[assumption]**), and commit/record links.
   - **Global multi-metric SVG chart suite embedded on the main `README.md`
     page** (deterministic monochrome/high-contrast SVGs rendered from
     `docs/optimizations/trajectory.json` with shared X-axis = sequential
     optimizations starting from `llama.cpp b12110`, solid connected markers
     for `Accepted` steps and hollow annotated markers off the active line for
     `Rejected` steps so every trade-off is immediately visible):
     1. `docs/charts/opt-latency-ms.svg` — item latency (`ms`: prefill +
        questions) vs `llama.cpp b12110` baseline and `5,000 ms` budget.
     2. `docs/charts/opt-memory-mib.svg` — peak `phys_footprint` (`MiB`) vs
        `llama.cpp b12110` baseline, `124 MiB` cap, `115 MiB` real-load gate,
        `180 MiB` Jetsam ceiling (iOS), and `730 MiB` cap (macOS XPC).
     3. `docs/charts/opt-compute-cpu-energy.svg` — compute & resource
        trade-offs (`prefill ms` / `tok/s`, `per-question ms`, CPU-time ratio,
        and `mJ/post` energy) so trade-offs such as "less memory for slightly
        more CPU" stand out immediately alongside latency and memory.
     4. `docs/charts/opt-tradeoff-and-parity.svg` — 2D memory-vs-latency
        Pareto trajectory (arrows from `llama.cpp b12110` through each step)
        paired with `MODEL-05` max probability drift plotted against each
        trial's recorded `parity_reference` (`<= 0.01` gate line, annotating
        the reference such as `b12110` vs `FP32` and keeping any separate
        informational stock-BLAS delta distinct from the gate pass/fail).
   - `docs/architecture.md`: public library architecture overview linking
     `docs/diagrams/architecture.svg` and cleanly separating shipped R1
     components from conditional R3 architecture (`R3-DEC-01`).
2. **Verification skill #1 — `verify-optimization-docs` (gate `DOCS-OPT-01`):**
   - Add `.agents/skills/verify-optimization-docs/SKILL.md` and
     `.agents/skills/verify-optimization-docs/scripts/verify_optimization_docs.py`
     (with unit tests under `tests/`).
   - Provides three modes:
     - `--scaffold <opt-id>`: generates a compliant entry skeleton in
       `docs/optimizations.md` and `docs/optimizations/trajectory.json`
       pre-populated with required fields (hypothesis, `homelab` vs Apple
       split, M1–M3 + CPU/energy table, `MODEL-05` vs `llama.cpp b12110`,
       status, evidence tag, and record link) so agents document every
       optimization consistently.
     - `--render-charts` (invoked via `make opt-charts`): deterministically
       renders the 4 global SVG charts (`docs/charts/opt-*.svg`) and updates
       the generated `<!-- opt-trajectory:begin -->` ...
       `<!-- opt-trajectory:end -->` block in `README.md` containing **both**
       all 4 SVG image embeds (`![...](docs/charts/opt-*.svg)`) and the
       series-matched delta summary table directly from
       `docs/optimizations/trajectory.json`.
     - `--check`: runs fail-closed before push and in CI, verifying that:
       (a) every series in `docs/optimizations/trajectory.json` starts with an
       explicit verified stock `llama.cpp b12110` baseline entry, computes
       deltas strictly within matching `(device, model_artifact, workload)`,
       and every entry in `trajectory.json` and `docs/optimizations.md`
       contains all required fields, valid evidence tags, a resolving
       measurement `record_path`, and explicit `baseline`, `Accepted`, or
       `Rejected` status;
       (b) the 4 committed SVG charts (`docs/charts/opt-*.svg`) and the entire
       generated `<!-- opt-trajectory:begin/end -->` block in `README.md`
       (all 4 SVG embeds + delta summary table) match a fresh render from
       `trajectory.json` byte-for-byte; and
       (c) any diff modifying engine optimization paths (`Sources/`, `crates/`,
       `ggml`, `contract/profiles.yaml`) or adding/modifying any file under
       `docs/measurements/**` maintains matching experiment IDs and `record_path`
       links across `docs/optimizations/trajectory.json`,
       `docs/optimizations.md`, and every added/modified measurement record
       file (requiring updates to `docs/charts/opt-*.svg` and `README.md` only
       when a fresh render from `trajectory.json` differs, so valid metadata
       fixes to a measurement record never conflict with clause (b), or an
       explicit `No-Optimization-Doc-Change: <reason>` trailer for pure
       non-performance refactors).
3. **Verification skill #2 — `verify-docs-code-sync` (gate `DOCS-SYNC-01`):**
   - Add `.agents/skills/verify-docs-code-sync/SKILL.md` and
     `.agents/skills/verify-docs-code-sync/scripts/verify_docs_code_sync.py`
     (with unit tests under `tests/`).
   - Runs fail-closed on local `pre-push` and portable PR CI in
     `github.com/bajor/unpolar-inference`, checking **bidirectional**
     consistency between `plimsoll` library docs (`README.md`, `docs/**/*.md`)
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
       fragments across `README.md` and `docs/**/*.md`, and zero conditional R3
       designs described as already shipped.
4. **Hook & CI wiring plus seeded-break proof:**
   - Wire both `verify_optimization_docs.py --check` (`DOCS-OPT-01`) and
     `verify_docs_code_sync.py --check` (`DOCS-SYNC-01`) into `Makefile`
     (`make check-docs-sync`, invoked by `make check-fast-portable`),
     `.githooks/pre-push`, and GitHub Actions CI (`ubuntu-latest` portable job).
   - Run and record two seeded-break tests before closing the card:
     (a) temporarily rename a documented public symbol or alter a cap in
     `contract/profiles.yaml` without updating docs -> confirm `DOCS-SYNC-01`
     fails closed naming the drifted symbol/cap;
     (b) temporarily add a scratch measurement record or optimization edit
     without updating `docs/optimizations.md` -> confirm `DOCS-OPT-01` fails
     closed; revert both scratches and confirm green pass.

## Acceptance

- All 7 library documentation files (`README.md` + 6 `docs/*.md`), the
  seeded `docs/optimizations/trajectory.json` (starting from the verified stock
  `llama.cpp b12110` baseline), and the 4 rendered global SVG charts
  (`docs/charts/opt-*.svg`) embedded in `README.md` exist in
  `github.com/bajor/unpolar-inference`, read cleanly as standalone Apple
  library docs for `plimsoll`, and cite only verified/measured facts with tags.
- Zero changes to runtime inference code (`Sources/`, `ggml`, `contract/`).
- Both `.agents/skills/verify-optimization-docs/` (`DOCS-OPT-01`) and
  `.agents/skills/verify-docs-code-sync/` (`DOCS-SYNC-01`) pass unit tests on
  `homelab`, pass their seeded-break proofs, and run in `.githooks/pre-push`
  and portable PR CI in `github.com/bajor/unpolar-inference` (`Stage: I`).
- Both skills remain active in R3 regardless of the `R3-DEC-01` outcome
  (branch YES extends `DOCS-SYNC-01` to Rust/FFI symbols; branch NO keeps it
  over `llama.cpp` + Swift `DecisionKit`).
