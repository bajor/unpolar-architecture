---
name: verify-engine-formal
description: Use before pushing any R2 change in unpolar-inference that touches crates/unpolar-core, crates/unpolar-admission, crates/unpolar-tokenizer, crates/unpolar-ffi, crates/unpolar-runtime, or contract/hardware-tcb.yaml. Runs Kani + Miri + cargo-fuzz corpus (FORM-02), EngineSessionIsolation.tla via /statechart (FORM-01), checks sync_commit coverage against covered files, and verifies TCB-01 residual parity. Never weakens assertions or adds unjustified kani::assume calls.
---

# verify-engine-formal (draft)

Draft for `github.com/bajor/unpolar-inference`, R2 only. Rules come from
ADR-0080, gates FORM-01, FORM-02, and TCB-01, and architecture sections 23.3
and 27. Card `FV-03` qualifies this skill using
`create-formal-verification-skill` and keeps it synchronized with
`maintain-formal-verification-skill`; until `FV-02` and `FV-03` land, report
unavailable commands honestly.

## Coverage record (filled and maintained by FV-02 / FV-03)

- **`sync_commit`:** `<pinned commit SHA confirmed in FV-03>`
- **Covered files:**
  - `crates/unpolar-core/src/plan_validator.rs` (`verify_plan`, Static Arena bounds & disjoint liveness)
  - `crates/unpolar-core/src/session_machine.rs` (`EngineSessionIsolation.tla`, `DEC-03` state isolation)
  - `crates/unpolar-admission/src/**` (GGUF `SEC-02` overflow bounds, `PromptFit`, memory cap checks)
  - `crates/unpolar-tokenizer/src/uvocab*.rs` (`.uvocab` v1 `mmap` layout, `piece_hash_table` termination, `<= 16 MiB` streaming compiler)
  - `crates/unpolar-ffi/src/**` (`extern "C"` null/len/OOM contracts, `TrackingSystemAlloc` `0 B` hot-path guard)
  - `crates/unpolar-runtime/src/arena_bind.rs` (`BoundedArenaBackend` `arena_ptr + offset` bounds)
  - `contract/hardware-tcb.yaml` (calibrated TCB residuals for `TCB-01`)

## Steps

1. **Scope and drift check.** Diff `sync_commit..HEAD` against the covered
   files list. If no covered file changed, report "verify-engine-formal not
   applicable" and stop. If a covered file changed outside a formal-update
   workflow, run `maintain-formal-verification-skill` before advancing
   `sync_commit`.
2. **Fast `FORM-02` (`Kani` + `Miri`, `<= 3 min` PR budget).** Run
   `cargo xtask check-formal --fast` (executes Miri on pure/unsafe unit and
   property suites and Kani harnesses for affected crates, verifying zero
   unjustified `kani::assume` directives under `LINT-01`).
3. **Full `FORM-02` + `cargo-fuzz` corpus (Nightly / release / before `ENG-05`).**
   Run `cargo xtask check-formal --full` (full Kani unwind bounds plus
   deterministic `.uvocab` v1 and GGUF fuzz regression corpus, `<= 20 min`).
4. **`FORM-01` (`EngineSessionIsolation.tla`).** When `session_machine.rs` or
   cancellation/eviction handling changed, check `EngineSessionIsolation.tla`
   with the `/statechart` skill (pinned JRE/TLC); require zero invariant
   violations, non-zero explored states, and no timeout.
5. **Seeded-break verification (when adding or editing a harness or TLA+ model).**
   Introduce a scratch defect in the guarded production code (for example,
   removing a bounds check, `try_reserve`, `occupied < capacity`, or state
   clear on `cancel`), confirm the check fails with a counterexample, then
   revert the scratch defect and confirm the clean pass.
6. **`TCB-01` parity check.** Confirm `contract/hardware-tcb.yaml` matches the
   latest `PERF-11` / `PERF-13` floor-device residual measurements
   (`measured_residual_mib <= total_tcb_mib`).
7. **Advance `sync_commit`.** Move `sync_commit` forward only after confirming
   every harness and TLA+ model accurately describes the code at the new commit.

## Never

- Add a `kani::assume(...)` without citing the exact contract invariant it
  represents and without maintainer approval under `POL-01`.
- Weaken an assertion, lower a Kani unwind bound silently, or skip a failing
  TLA+ invariant to make CI green.
- Edit product code during a `maintain-formal-verification-skill` audit pass
  without explicit user direction; report real code counterexamples as bugs.

## Acceptance

Every affected harness and model passes with zero errors, `sync_commit` matches
the verified tree, any new or modified check passed a seeded-break test, and
`TCB-01` shows non-negative `tcb_headroom_mib`.
