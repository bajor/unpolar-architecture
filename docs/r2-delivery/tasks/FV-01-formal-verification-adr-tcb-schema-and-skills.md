---
type: Issue
id: "FV-01"
trail: FV
repository: github.com/bajor/unpolar-inference
depends_on: ["ENG-01"]
owner_gate: false
status: Deferred
release: R2
---
# FV-01. Pin formal verification skills, `contract/hardware-tcb.yaml` schema, and `FORM-02` CI wiring

*(Note: this file retains its historical `-adr-` filename slug for link
stability; [ADR-0080](../../adr/0080-r2-static-arena-tcb-accounting-and-pragmatic-formal-verification.md)
already lives in `unpolar-architecture`, `FV-A14`.)*

**[user requirement, 2026-12-21 UTC]** Establishes the R2 pragmatic formal
verification foundation in `github.com/bajor/unpolar-inference` — vendoring the
shared formal verification skills from `github.com/bajor/skills` and locking
`verify-engine-formal` metadata, creating protected `contract/hardware-tcb.yaml`
seeded from `ENG-01`'s physical iPad measurements, pinning the `FORM-01` /
`FORM-02` toolchains and split sanitizer CI matrix, and defining `LINT-01` /
`BUDGET-03` schema rules — without introducing interactive theorem-prover
overhead
([ADR-0080](../../adr/0080-r2-static-arena-tcb-accounting-and-pragmatic-formal-verification.md)).
The `cargo xtask check-formal` CLI subcommand scaffolding itself is created in
[ENG-02](ENG-02-rust-core-and-declarative-build-configurator.md) alongside the
Cargo workspace and `xtask/` crate (`DC-02`), so `FV-01` never assumes a Cargo
workspace before `ENG-02` exists.

## Read first

- [ADR-0080](../../adr/0080-r2-static-arena-tcb-accounting-and-pragmatic-formal-verification.md),
  [ADR-0084](../../adr/0084-r2-engine-first-type-design-and-hardening.md), and
  [ADR-0085](../../adr/0085-r2-modularity-ffi-abi-type-level-formal-and-perf-hardening.md)
- [`hardware-tcb.example.yaml`](../../specs/hardware-tcb.example.yaml) and
  [`inference-ci.example.yml`](../../specs/inference-ci.example.yml)
- [ENG-02](ENG-02-rust-core-and-declarative-build-configurator.md) (owns the Cargo workspace and `cargo xtask check-formal` CLI scaffolding)
- [Section 23.3 Formal checks](../../23-feature-maps-and-formal-verification.md#233-formal-checks-form-01) and [Section 21 Skills](../../21-skills.md)
- `FORM-01`, `FORM-02`, `TCB-01`, `BUDGET-03`, and `LINT-01` in the [gate catalog](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. Vendor `create-formal-verification-skill`, `maintain-formal-verification-skill`,
   and `statechart` from pinned `github.com/bajor/skills` into
   `unpolar-inference/skills.lock.json` (`SKL-01`) and stage the
   `verify-engine-formal` skill lock entry (`unpolar/skills.lock.json`
   vendoring belongs to [FV-04](FV-04-product-tla-jetsam-probe-activation-sync-and-skill.md)).
2. Add protected `contract/hardware-tcb.yaml` in `github.com/bajor/unpolar-inference`
   from [`hardware-tcb.example.yaml`](../../specs/hardware-tcb.example.yaml),
   seeding the `ios-decision` residuals from [ENG-01](ENG-01-ios-rust-staticlib-and-tokenizer-memory-spike.md)'s
   measurement record and marking `contract/hardware-tcb.yaml`, `formal/**`,
   and `formal/kani/**` as protected paths (`POL-01`, section 20.8).
   Define and enforce `BUDGET-03` schema validation rules in
   `verify_inference_contract.py`:
   - every `tcb_axioms_mib.*` entry with `measured_mib != null` MUST carry a
     non-null `cites` path to a committed `docs/measurements/` record;
   - `measured_mib: null` (with `cites: null`) is permitted pre-`PERF-R2-02`
     (e.g., `macos-decision.allocator_slack_mib` prior to `floor-mac`
     calibration) and is rejected by `CalibratedTcb` on release builds
     (`FV-A07`, `RC-16`);
   - `total_tcb_mib` MUST equal the exact sum of `max_mib` entries.
3. Pin the formal and sanitizer toolchains and specify the split CI matrix
   contract ([`inference-ci.example.yml`](../../specs/inference-ci.example.yml),
   [ADR-0084](../../adr/0084-r2-engine-first-type-design-and-hardening.md),
   [ADR-0085](../../adr/0085-r2-modularity-ffi-abi-type-level-formal-and-perf-hardening.md))
   for `ENG-02`'s `cargo xtask check-formal` and `.github/workflows/ci.yml`:
   - keep toolchain count minimal and cached (3 Rust toolchains: pinned stable
     in `rust-toolchain.toml` for Apple cross-compile and `trybuild`, pinned
     `Kani` release, and ONE pinned `nightly-YYYY-MM-DD` with `rust-src`
     shared by `Miri`, `cargo-fuzz`, and Rust sanitizers — plus pinned
     JRE/TLC for `FORM-01`);
   - define the explicit **split sanitizer CI matrix** (`FV-A02`) — never
     combining ASan + TSan in one binary, never combining ASan with
     `global-tracking-alloc` / `strict-alloc-audit`, and never mixing Rust
     nightly `compiler-rt` with Xcode `libclang_rt.*.dylib`:
     - `ubuntu-latest` job 1 (`ASan + UBSan`): Rust + `ggml-sys` (CPU,
       matching Clang) + C `unpolar-ffi` harness built **without**
       `global-tracking-alloc`;
     - `ubuntu-latest` job 2 (`TSan` with `-Z build-std` + `rust-src`): Rust +
       `ggml-sys` (CPU, matching Clang) + C `unpolar-ffi` harness built
       **without** `global-tracking-alloc`;
     - `macos-26` separate jobs: `swift test --sanitize=address` and
       `swift test --sanitize=thread` over `DecisionKit` + Apple-Clang
       `ggml-sys` (and non-sanitizer Rust staticlib);
   - specify parametric small-`N` `Kani` proofs (explicit bounded symbolic
     scopes and a 30 min CI hang-safety timeout so CBMC never stalls runners
     for 6 h), `Miri` over pure slice cores, `trybuild`, and the committed
     250k `cargo-fuzz` corpus on PR Stage `B`, Nightly, and release;
   - wire `LINT-01` checking that `formal/kani/**` is the **sole legal path**
     for `kani::assume(...)` annotations (`FV-A06`, so `POL-01` path globs
     enforce maintainer review cleanly) and that every `kani::assume(...)`
     inside `formal/kani/**` cites an explicit contract invariant.

## Verification and acceptance

- `SKL-01` passes with the vendored formal verification skills locked in
  `unpolar-inference`.
- `contract/hardware-tcb.yaml` parses strictly, passes with `measured_mib: null`
  for uncalibrated pre-`PERF-R2-02` entries while failing `BUDGET-03` on a
  seeded `measured_mib != null` entry with `cites: null`, and triggers `POL-01`
  on an unapproved edit.
- `LINT-01` rejects any `kani::assume(...)` placed outside `formal/kani/**`
  as well as any unjustified `kani::assume(...)` inside `formal/kani/**`.
- Pinned toolchain versions and the split sanitizer CI matrix spec match
  [`inference-ci.example.yml`](../../specs/inference-ci.example.yml) with zero
  `ASan+TSan` or `ASan+global-tracking-alloc` combined binaries; `cargo xtask
  check-formal` wiring is deferred cleanly to `ENG-02`.
