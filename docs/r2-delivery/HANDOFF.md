# R2 Delivery Handoff

<!-- handoff-state
state: idle
active_task: null
last_completed: null
stop_reason: null
release: R2
entry_gate: 065a
updated_at: 2027-01-01T23:30:00Z
-->

## Current state

**R2 — Performance research**
([ADR-0101](../adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md))
is **ready to activate immediately after R1 finishes** (`065` release +
[`065a`](../r1-delivery/tasks/065a-r1-full-device-performance-baseline-before-r2.md)
frozen `B0-R1-065a` baseline on `unpolar-performance`). R2 produces **reports
and measurement records only** (zero product or engine code changes) and
concludes with owner approval of [`R2-02`](tasks/R2-02-performance-research-report.md),
which unlocks **R3** ([`R3-DEC-01`](tasks/R3-DEC-01-rust-engine-decision-gate.md)).

- **Delivery contract:** [`docs/specs/r2-delivery-contract.yaml`](../specs/r2-delivery-contract.yaml)
- **Backlog & DAG:** [`docs/r2-delivery/README.md`](README.md) and
  [`docs/optimization-delivery/README.md`](../optimization-delivery/README.md)
- **Selector command:**
  `python3 .agents/skills/implement-next-r1-ticket/scripts/next_ticket.py --release R2 --check`
- **Closure card:** [`R2-02`](tasks/R2-02-performance-research-report.md) (`owner_gate: true`)

## Activation procedure after `065a` closes

1. Verify `065` and `065a` are `status: Done` in `docs/r1-delivery/tasks/`.
2. Flip the 7 R2 research cards listed in `active_r2_cards` in
   [`docs/specs/r2-delivery-contract.yaml`](../specs/r2-delivery-contract.yaml)
   (`O01`, `O02`, `O03`, `O04`, `O13`, `R2-01`, `R2-02`) from `Deferred` to
   `Planned`.
3. Update this handoff state from `idle` to active R2 delivery and run
   `next_ticket.py --release R2 --check` and `verify_architecture.py all`.
4. Execute `O01`–`O04`, `O13` (measurement only), and `R2-01`, then deliver
   [`R2-02`](tasks/R2-02-performance-research-report.md) for owner sign-off.
   Do **not** modify product or engine code during R2.

## Session log

- `2027-01-01`: Refocused R2 into performance research (`O01`–`O04`, `O13`,
  `R2-01`, `R2-02`) and moved the Rust engine decision (`R3-DEC-01`/`R3-DEC-02`),
  Apple optimizations (`O05`–`O15`), and post-optimization BYOM/ANE into R3 per
  `ADR-0101`. Withdrew R4–R8.
- `2026-12-26`: Initialized R2 handoff and executable contract. Awaiting R1
  `065` + `065a` completion.
