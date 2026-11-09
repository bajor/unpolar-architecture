# AGENTS.md

This repository is **documentation only** (an architecture and repository-governance
blueprint). The full agent instructions for this repo are in
[`agents/unpolar-architecture.AGENTS.md`](agents/unpolar-architecture.AGENTS.md).

Shared agent rules for the whole project are in
[`docs/15-agent-development-architecture.md`](docs/15-agent-development-architecture.md).
Ready-to-copy `AGENTS.md` files for every V1 repository are in
[`agents/`](agents/).

Quick rules:
- Do not add application code or an implementation schedule here.
- Keep diagrams ASCII-first (≤ 80 cols, with a legend) plus a Mermaid block.
- Tag claims as [verified] (with a source link), [assumption], or [design choice];
  never invent benchmark numbers.
- Keep each file under 1,000 lines.
- Entire: capture enabled, private checkpoints, manual push; changes are reviewed
  Trails.
