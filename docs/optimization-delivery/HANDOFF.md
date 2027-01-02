# Optimization Delivery Handoff (`OPT`)

<!-- handoff-state
state: idle
active_task: null
last_completed: null
stop_reason: null
release: OPT
updated_at: 2027-01-01T23:30:00Z
-->

## Current state

Optimization cards under `docs/optimization-delivery/tasks/` are scheduled into
**R2 (Performance research: `O01`–`O04`, `O13` measurement only)** and
**R3 (Decision and optimizations: `O05`–`O08`, `O10`, `O11`, conditional Rust
`O12a`–`O12d`/`O12`, `O14`, `O15`)** per
[ADR-0101](../adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)
and [`docs/specs/r2-delivery-contract.yaml`](../specs/r2-delivery-contract.yaml).
Former card `O09` is `Withdrawn` (superseded by `R2-02` + `R3-DEC-01`).

- **Backlog:** [`docs/optimization-delivery/README.md`](README.md)
- **Selector command:**
  `python3 .agents/skills/implement-next-r1-ticket/scripts/next_ticket.py --release OPT --check`
