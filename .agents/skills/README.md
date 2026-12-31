# Skills of this repository

A new skill goes in its own folder here, with its `SKILL.md`;
`.claude/skills` links to this folder, Antigravity CLI (`agy`) discovers
`.agents/skills/*/SKILL.md` directly from the workspace root, and
[section 21.3](../../docs/21-skills.md#213-harness-discovery) lists which
harness reads which path. The limits page's skill lives in its own
repository:
<https://github.com/bajor/unpolar-performance/blob/main/.agents/skills/refresh-limits/SKILL.md>.

## Available skills

- [`implement-next-r1-ticket`](implement-next-r1-ticket/SKILL.md): picks the next
  ready (or `in_progress` handoff) R1 delivery card via
  [`scripts/next_ticket.py`](implement-next-r1-ticket/scripts/next_ticket.py),
  halts immediately without taking action whenever `STOP` is active, locates
  or clones the target repository, implements and verifies it (testing physical
  mobile builds on one device: iPhone Air first, then iPad Air M3 fallback, and
  falling back to the Mac's iOS Simulator for functional checks when neither
  physical device is available per ADR-0099), merges to `main` (or aborts and marks
  `STOP` if a fatal wall prevents completion), marks the card `Done`, writes
  [`docs/r1-delivery/HANDOFF.md`](../../docs/r1-delivery/HANDOFF.md) for the
  next fresh session, and syncs `docs/architecture/` via
  `tools/repo sync-architecture` without archiving this repository.
- [`verify-unpolar-architecture`](verify-unpolar-architecture/SKILL.md): verifies
  relative links and `#anchor` slugs, specs and `REQ-*` completeness, R1 DAG
  topological readiness, and R1 pre-implementation walls before every push or
  trail change.
- [`verify-performance-sync`](verify-performance-sync/SKILL.md): checks before
  every push whether any performance-related file changed since
  `unpolar-performance`'s `data/meta.json` `source_commit`, verifies links and
  budget parity against `docs/specs/budgets.example.yaml`, runs `make check` in
  `../unpolar-performance`, and requires syncing via `refresh-limits` when out
  of sync.
- [`linux-offload`](linux-offload/SKILL.md): offloads all Rust workloads and all
  Linux-testable checks from macOS (`floor-mac`) to `linux-opt-host` over Rex
  (`$UNPOLAR_LINUX_HOST`), keeping only Apple-native work on Mac (`ADR-0100`).
