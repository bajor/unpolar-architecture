# R1 delivery backlog DAG and topological order

## Sub-features

- **Card schema and graph validity:** delegates to
  [`implement-next-r1-ticket/scripts/next_ticket.py --check`](../../implement-next-r1-ticket/scripts/next_ticket.py)
  to ensure all task cards have valid status, repository, trails, and `depends_on`
  edges without cycles.
- **`STOP` circuit-breaker consistency:** `status: STOP` is a valid active status
  whose presence is validated consistently across the card frontmatter
  (`stopped_at`, `stopped_reason`), `**[STOP]**` in
  `docs/r1-delivery/README.md`, and `state: stopped` (`stop_reason`) in
  `docs/r1-delivery/HANDOFF.md`.
- **Active vs. Withdrawn/Deferred isolation:** no `Planned` card or active
  `-bdd` spec depends on a `Withdrawn` or `Deferred` card.
- **Inline `-bdd` lifecycle lockstep:** every `Planned` parent card has either
  an inline `Merged` `-bdd` companion or `verifies:` coverage without stale
  dependencies on withdrawn parents.
- **Strictly topological `docs/r1-delivery/README.md` order:** every card in
  a group section is listed after all of its `Planned` dependencies, matching the
  actual execution order without manual guesswork.

## How to get to it (user POV)

An agent running `implement-next-r1-ticket` (or an engineer reading
`docs/r1-delivery/README.md`) always gets an executable, cycle-free queue of
ready tickets and never hits an unbuilt dependency or an obsolete card.

## Driving it with `verify_architecture.py`

```sh
python3 .agents/skills/verify-unpolar-architecture/scripts/verify_architecture.py dag
python3 .agents/skills/implement-next-r1-ticket/scripts/next_ticket.py --check
```

Use `--root <path>` on `verify_architecture.py dag` (or `--json` on
`next_ticket.py`) to inspect ready root cards and `unmet_dependencies`.

## Gotchas

- **Every `Planned` card needs an unbroken path from Day 1:** Day-1 roots
  (`depends_on: []`) are `001`, `017a`, `P00`, `P00a`, `P00b`, `P01a` (`036a` and
  `066c` start right after `P00b`), and intentional terminal leaves (`025`,
  `036b`, `065`, `066d`, `066g`, `P03b`, `P03c`) are tracked explicitly. Any
  accidental cycle or dangling `depends_on` breaks scheduling.
- **README section vs. group edge cases:** when moving or adding a dependency
  that lives earlier or later inside the same README group section (e.g., `019`
  before `P03b`, `P11`, `P12`), update both YAML `depends_on` and the card's
  position in `docs/r1-delivery/README.md`.
- **Withdrawn cards must stay quarantined:** `006`, `010a`, `014`, `024`,
  `026b`, `P06` and their withdrawn follow-ups remain on disk only as historical
  records and must never appear in active `depends_on` lists.
