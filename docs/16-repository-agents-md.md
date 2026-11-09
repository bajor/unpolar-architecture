# 16. Repository AGENTS.md Files

A shared `AGENTS.md` **convention** is used across all repos and all agents (Codex,
Claude Code, OpenCode, Pi): every repo has one root `AGENTS.md` that (a) states the
repo's scope, (b) lists what agents may and must not modify, and (c) defers to the
shared rules in [docs/15](15-agent-development-architecture.md). The multi-agent
tools all read a root `AGENTS.md`, so one file serves them without conflicting
instructions.

Ready-to-copy files live in [`agents/`](../agents/). Copy each into the root of its
repository as `AGENTS.md`.

| Repo | Ready-to-copy file |
|---|---|
| `unpolar` | [agents/unpolar.AGENTS.md](../agents/unpolar.AGENTS.md) |
| `unpolar-contracts` | [agents/unpolar-contracts.AGENTS.md](../agents/unpolar-contracts.AGENTS.md) |
| `unpolar-plugins` | [agents/unpolar-plugins.AGENTS.md](../agents/unpolar-plugins.AGENTS.md) |
| `unpolar-training` | [agents/unpolar-training.AGENTS.md](../agents/unpolar-training.AGENTS.md) |
| `unpolar-architecture` | [agents/unpolar-architecture.AGENTS.md](../agents/unpolar-architecture.AGENTS.md) |

Each file defines, as the brief requires: repository purpose; what the agent may
modify; what it must not modify; dependencies and stable contracts; architectural
invariants; testing responsibilities; documentation responsibilities; the
cross-repository change protocol; Entire workflow expectations; and a definition of
done. None of them contain implementation tasks — they enable independent
implementation by any agent.

## Keeping instructions consistent across agents

- **One root `AGENTS.md` per repo** is the canonical entry point. If a specific
  agent needs its own entry file, use a symlink or a one-line pointer to
  `AGENTS.md` rather than a divergent copy (brief §10: avoid divergent copies).
- The shared rules (docs/15) are referenced, not duplicated, so a rule changes in
  one place.
- Repo-specific scope lives only in that repo's `AGENTS.md`; cross-repo rules live
  only in docs/15. No overlap, no contradiction.
