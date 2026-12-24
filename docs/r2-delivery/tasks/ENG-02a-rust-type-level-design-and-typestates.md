---
type: Issue
id: "ENG-02a"
trail: ENG
repository: github.com/bajor/unpolar-inference
depends_on: ["ENG-02"]
status: Deferred
release: R2
---
# ENG-02a. Pragmatic Rust type-level design and typestates in `unpolar-core` and `unpolar-admission` (R2a)

**[user requirement, 2026-12-24 UTC]** Implements the mandatory pragmatic
type-level design (Alexander Granin) for the R2 `#![no_std]` Rust engine crates
`unpolar-core` and `unpolar-admission`, making unverified arena allocation,
cross-item state misuse, unit confusion, invalid probabilities, and illegal
platform backends unconstructable at compile time with zero runtime memory or
latency overhead ([ADR-0084](../../adr/0084-r2a-engine-first-type-design-and-hardening.md),
[section 7](../../07-module-catalog-contracts.md),
[section 36](../../36-custom-model-verification-and-import.md)).

## Read first

- [ADR-0084](../../adr/0084-r2a-engine-first-type-design-and-hardening.md)
- [ADR-0080](../../adr/0080-r2-static-arena-tcb-accounting-and-pragmatic-formal-verification.md) and
  [ADR-0083](../../adr/0083-withdraw-deterministic-inference.md)
- [Section 7, Contract-first component specification](../../07-module-catalog-contracts.md)
- [ENG-02](ENG-02-rust-core-and-declarative-build-configurator.md) and
  [FV-02](FV-02-static-arena-verify-plan-zero-alloc-and-ffi-kani.md)
- `github.com/bajor/unpolar-inference/docs/r2-engine-architecture.md`

## Deliver

1. **Newtypes and validated units (`unpolar-core`, `unpolar-admission`) — zero
   raw `u64`/`usize`/`f32` in public signatures:**
   - `Bytes(u64)` (checked arithmetic only)
   - `AlignedOffset<const ALIGN: usize>(u64)` (constructor validates alignment
     and bounds; `64 B` CPU / `16 KiB` GPU/page)
   - `TokenId(u32)` and `SeqId(u8)` (distinct opaque types, never
     interchangeable)
   - `FiniteProb(f32)` (constructor rejects `NaN`, `Inf`, and values outside
     `[0.0, 1.0]`, plus `OptionProbs` enforcing 2..5 finite probabilities
     summing to `1.0` within tolerance)
   - `VerifiedSha256([u8; 32])` (constructed only by hash validation)
2. **Compile-time proof token typestate for Static Arena (`plan_validator`):**
   - `UnverifiedPlan` -> `verify_plan(raw: UnverifiedPlan, tcb: &HardwareTcb, profile: &ProfileCap) -> Result<VerifiedPlan, PlanReject>`
   - `VerifiedPlan` has private fields and a private constructor confined to
     `unpolar_core::plan_validator`; it is the **only** accepted input to
     `BoundArena::alloc_once(plan: VerifiedPlan)` and
     `BoundedArenaBackend::bind`.
   - Enforce dual thresholds on `ios-decision` inside `verify_plan` against
     the static plan total `plan_total_mib = certified_arena_mib +
     total_tcb_mib + product_reserve_mib` using `contract/hardware-tcb.yaml`
     (single home): hard reject (`PlanReject::OverProfileCap`) above
     `profile_cap_mib` (`124.00 MiB`) for all models, and
     `PlanReject::OverRealLoadGate` at `>= 115.00 MiB` (`real_load_gate_mib`)
     for project default models (warning for user-imported BYOM models)
     ([ADR-0084](../../adr/0084-r2a-engine-first-type-design-and-hardening.md)).
3. **Session-isolation typestate (`EngineSession<'a, S>` + RAII `HotPathGuard`):**
   - Zero-size marker types `Idle` and `Prefilled` (`PhantomData<S>`, `0 B`
     runtime overhead) borrowing `&'a mut BoundArena`:
     - `EngineSession<'a, Idle>::prefill(self, item: &BoundedTokens) -> Result<EngineSession<'a, Prefilled>, EngineErr>`
     - `EngineSession<'a, Prefilled>::eval_question(&mut self, q: &VerifiedQuestion) -> Result<OptionProbs, EngineErr>`
     - `EngineSession<'a, Prefilled>::reset_or_cancel(self) -> EngineSession<'a, Idle>` (consumes `Prefilled`, clears KV/GDN state, restores `Idle`)
   - Pair `eval_question` / `eval_item` with RAII `HotPathGuard` activating
     `TrackingSystemAlloc` on entry and restoring it on `Drop`.
   - Enforces cross-item session isolation (`EngineSessionIsolation.tla`,
     `FORM-01`) at compile time without reviving withdrawn bit-exact
     determinism ([ADR-0083](../../adr/0083-withdraw-deterministic-inference.md)).
4. **Sum types (ADTs) and sealed traits replacing `bool` flags:**
   - `Provenance::ProjectSigned(Ed25519Proof) | UserImportedUnverified`
   - `Calibration::Fitted(TempScale) | Uncalibrated`
   - Sealed backend/tokenizer traits and Cargo-feature isolation so `MetalBackend`
     does not even exist as a type in `ios-decision` builds.
   - Explicitly avoid encoding dynamic tensor dimensions `[B, H, D]` in Rust
     `const generics` (preserves BYOM GGUF generality and avoids `staticlib`
     monomorphization bloat).
5. **Compile-fail (`trybuild`) and unit/property tests (`TYPE-01`, `PROP-01`):**
   - Compile-fail tests proving that calling `eval_question` on
     `EngineSession<Idle>`, constructing `VerifiedPlan` outside
     `plan_validator`, passing `UnverifiedPlan` to `BoundArena`, mixing
     `Bytes` with `TokenId`, or referencing `MetalBackend` under `ios-decision`
     fails to compile.
   - Unit and `proptest` suites proving `FiniteProb` rejects `NaN`, `Inf`,
     `-0.01`, and `1.01`, and `AlignedOffset<64>` rejects unaligned offsets.

## Verification and acceptance

- Every public signature in `crates/unpolar-core` and
  `crates/unpolar-admission` uses validated domain types (zero raw `u64`/`usize`
  for offsets, byte sizes, token IDs, or sequence IDs).
- All `trybuild` compile-fail tests fail compilation for invalid states and
  pass the test suite cleanly; `PURE-01` (`#![no_std]` + `alloc`), `Miri`, and
  `Kani` pass with zero UB or runtime overhead (`size_of::<EngineSession<Idle>>() == size_of::<&mut BoundArena>()`).
- `verify-engine-arch-sync` (`ARCH-SYNC-01`) confirms `docs/r2-engine-architecture.md`
  and `unpolar-performance/src/silnik-r2.html` match the delivered types.

## Stop conditions

Do not introduce Free Monad / heavy effect frameworks ([ADR-0014](../../adr/0014-functional-feature-core.md))
or `const generic` tensor dimensions `[B, H, D]`. Do not add `DEC-03`
bit-exact determinism requirements ([ADR-0083](../../adr/0083-withdraw-deterministic-inference.md)).
