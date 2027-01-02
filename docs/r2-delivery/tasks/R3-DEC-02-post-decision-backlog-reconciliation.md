---
type: Issue
id: "R3-DEC-02"
trail: R3-DEC
release: R3
repository: github.com/bajor/unpolar-architecture
depends_on: ["R3-DEC-01"]
owner_gate: false
status: Deferred
---
# R3-DEC-02. Post-decision backlog, REQ, gate, and documentation reconciliation

**[user requirement, 2027-01-01 UTC; [ADR-0101](../../adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)]**
**Second card of R3 (depends on [`R3-DEC-01`](R3-DEC-01-rust-engine-decision-gate.md)).**
Reconciles the R3 backlog, card dependencies, REQs, enforcement gates, specs,
and active documents strictly according to the ADR recorded in `R3-DEC-01`.
No R3 implementation or optimization card begins until this reconciliation is
merged and passes `verify_architecture.py all`.

## Read first

- The new decision ADR created in [`R3-DEC-01`](R3-DEC-01-rust-engine-decision-gate.md)
- Final R2 report from [`R2-02`](R2-02-performance-research-report.md)
- [ADR-0101](../../adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)
- [docs/r2-delivery/README.md](../README.md) and
  [docs/optimization-delivery/README.md](../../optimization-delivery/README.md)
- [docs/20-enforcement.md](../../20-enforcement.md) and
  [docs/specs/r2-delivery-contract.yaml](../../specs/r2-delivery-contract.yaml)

## Branch YES — Owner chose to build the Rust engine

Keep every existing Rust engine, formal verification, and engine-gate card and
refresh their scope, dependencies, and priorities against the `R2-02` report:

1. **Keep & activate/refresh Rust core & CLI cards (13 cards):**
   `ENG-01`, `ENG-02`, `ENG-02a`, `ENG-03`, `ENG-04`, `ENG-04b`, `ENG-04c`,
   `ENG-05`, `ENG-05b`, `ENG-06`, `ENG-CLI-01`, `ENG-CLI-02`, `ENG-CLI-03`.
2. **Keep & activate/refresh engine formal verification cards (3 cards):**
   `FV-01`, `FV-02`, `FV-03`.
3. **Keep & activate/refresh Rust engine infrastructure & parity cards (7 cards):**
   `ARCH-SYNC-R2-01`, `PERF-R2-02`, `CLASS-R2-01`, `OPT-GUARD-R2-01`,
   `RULESET-R2-01`, `DEV-REACH-R2-01`, `REL-R2-01`.
4. **Keep & activate/refresh Rust post-cutover optimization cards (5 cards):**
   `O12a`, `O12b`, `O12c`, `O12d`, `O12`.
5. **Keep & activate common R3 start gates & experiments (13 cards):**
   `PERF-R2-01`, `POL-R2-01`, `CI-R2-01`, `DEAD-R2-01`, `BMB-R2-01`,
   `O05`, `O06`, `O07`, `O08`, `O10`, `O11`, `O14`, `O15` — ordered by the
   `R2-02` ranking, with `O05`–`O08`/`O10`/`O11` scoped to transferable `ggml`
   or Rust-engine runs per `R2-02`.
6. **Keep post-optimization BYOM & ANE cards after `O15` (12 cards):**
   `BYOM-01`, `BYOM-02`, `BYOM-03`, `BYOM-04`, `BYOM-05`, `BYOM-06`, `BYOM-07`,
   `077`, `077-bdd`, `FV-04`, `ANE-01`, `BMB-R5-01` (none blocks `O15` or the
   June 2027 DSS talk; `077` and `077-bdd` remain partitioned under `release: R3`
   by `next_ticket.py` and `verify_architecture.py` so activating them in R3
   never affects R1 checks). Before activating `BYOM-03`–`BYOM-05`, trim their
   delivery and acceptance criteria to Apple profiles only (`ios-decision` and
   `macos-decision`), removing withdrawn Windows/Linux/Android deliverables and
   `R4-01` cap references (`ADR-0101`).
7. **Gates & specs:** confirm `OPT-METRICS-01`, `DOCS-OPT-01`, `DOCS-SYNC-01`,
   `DOCS-VISUAL-01` (extending `DOCS-SYNC-01` to Rust crate & C ABI public
   symbols), `BUILD-01`, `MOD-01`,
   `TOK-02`, `FORM-01`, `FORM-02`, `TCB-01`, `CLASS-01`, `PERF-13`,
   `OPT-GUARD-01`, `DEV-REACH-01`, and `ARCH-SYNC-01` as active R3 gates in
   `docs/20-enforcement.md` and `docs/specs/r2-delivery-contract.yaml`.

## Branch NO — Owner chose to optimize `llama.cpp` (preferring upstreamable patches)

Withdraw every card, gate, and spec that exists solely for the Rust engine,
rewire remaining R3 dependencies cleanly, and order the `llama.cpp` patch
experiments strictly by the `R2-02` ranking:

1. **Mark `status: Withdrawn` all Rust core & CLI cards (13 cards):**
   `ENG-01`, `ENG-02`, `ENG-02a`, `ENG-03`, `ENG-04`, `ENG-04b`, `ENG-04c`,
   `ENG-05`, `ENG-05b`, `ENG-06`, `ENG-CLI-01`, `ENG-CLI-02`, `ENG-CLI-03`.
2. **Mark `status: Withdrawn` all Rust-engine formal verification cards (3 cards):**
   `FV-01`, `FV-02`, `FV-03`.
3. **Mark `status: Withdrawn` all Rust-only infrastructure/cutover cards (7 cards):**
   `ARCH-SYNC-R2-01`, `PERF-R2-02`, `CLASS-R2-01`, `OPT-GUARD-R2-01`,
   `RULESET-R2-01`, `DEV-REACH-R2-01`, `REL-R2-01`.
4. **Mark `status: Withdrawn` Rust-only post-cutover cards (5 cards):**
   `O12a`, `O12b`, `O12c`, `O12d`, `O12` (or fold any `llama.cpp`-applicable
   Mac prefix / warmup experiment into `O05`–`O11` without depending on
   `ENG-05`).
5. **Keep & rewire common R3 start gates & `llama.cpp` optimization cards (13 cards):**
   - Start gates (`depends_on: ["R3-DEC-02"]`): `PERF-R2-01`, `POL-R2-01`,
     `CI-R2-01`, `DEAD-R2-01`, `BMB-R2-01`.
   - `llama.cpp` optimization experiments (preferring upstreamable patches,
     ordered by `R2-02` ranking, `depends_on` referencing `R3-DEC-02` and prior
     `O*` records only): `O05`, `O06`, `O07`, `O08`, `O10`, `O11`. Remove the
     obsolete `2027-03-01` / `ENG-04` Rust-only pause cutoff from the bodies of
     `O10` and `O11` so both run cleanly on `llama.cpp`.
   - User-view & final DSS evidence cards: rewire `O14` (`depends_on` from
     `[O12, ENG-05b, 078c]` -> `[R3-DEC-02, 078c]` plus the adopted `O05`–`O11`
     experiments) and `O15` (`depends_on: ["O14"]`, comparing final patched
     `llama.cpp` against `B0-R1-065a`).
6. **Keep & rewire post-optimization BYOM & ANE cards after `O15` (12 cards):**
   `BYOM-01`, `BYOM-02` (remove `ENG-03`/`ENG-05` from `depends_on`; depend on
   `[BYOM-01, O15, 065a]`), `BYOM-03`, `BYOM-04`, `BYOM-05`, `BYOM-06`,
   `BYOM-07`, `077`, `077-bdd`, `FV-04`, `ANE-01` (remove `ENG-03`/`ENG-05`
   from `depends_on`; depend on `[BYOM-01, O15]`), `BMB-R5-01`. Before
   activating `BYOM-03`–`BYOM-05`, limit their deliverables and acceptance
   criteria strictly to Apple platforms (`ios-decision` and `macos-decision`,
   removing withdrawn Windows/Linux/Android and `R4-01` references) **and**
   update `BYOM-03` and `BYOM-05` from Rust-only `.uvocab`/`TOK-02`
   requirements to the selected `llama.cpp` / `TOK-01` tokenizer format.
7. **Withdraw Rust-only gates, REQs, specs, and docs:**
   - Mark `Withdrawn` in `docs/20-enforcement.md`: `BUILD-01`, `MOD-01`,
     `TOK-02`, `FORM-01` (engine model; keep product TLA+ in `FV-04`),
     `FORM-02`, `TCB-01`, `CLASS-01`, `PERF-13`, `OPT-GUARD-01`,
     `DEV-REACH-01`, and `ARCH-SYNC-01`. Keep `OPT-METRICS-01`, `DOCS-OPT-01`,
     `DOCS-SYNC-01`, `DOCS-VISUAL-01`, `PERF-09`, `PERF-11`, `PERF-08`,
     `MODEL-05`, `OPT-01`, `DEAD-01`, `REL-01`
     (removing the `ENG-06` no-`llama.cpp` clause), and `CFG-01`.
   - Remove Rust-only specs from active validation (`r2_checks.py`,
     `engine-build-config.example.yaml`, `hardware-tcb.example.yaml`,
     `unpolar-ffi-abi.md`, `uvocab-v1-format.md`) and update `docs/30`,
     `docs/34`, `docs/36`, `docs/r2-delivery/README.md`, and
     `docs/specs/r2-delivery-contract.yaml` for the upstreamable `llama.cpp`
     patch series.

## Acceptance

- Every card ID listed under the chosen branch has updated `status`, `release`,
  and `depends_on` with zero dangling or `Withdrawn` dependencies.
- `docs/20-enforcement.md`, `docs/34-inference-optimization.md`,
  `docs/r2-delivery/README.md`, `docs/optimization-delivery/README.md`, and
  `docs/specs/r2-delivery-contract.yaml` match the chosen branch.
- `verify_architecture.py all`, `next_ticket.py --check` (`R1`, `R2`, `R3`,
  `OPT`), and `verify_performance_sync.py all --branch-safe` pass with 0 errors
  before merging to `main`; immediately after merging to `main`, refresh
  `github.com/bajor/unpolar-performance` and confirm strict
  `verify_performance_sync.py all` passes on `main`.
