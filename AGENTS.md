# AGENTS.md

This repository is documentation only: architecture, contracts, verification design
and the explicitly requested infrastructure PR/bootstrap roadmap. Do not implement
product features, create premium services or merge PRs here.

Read [the full repository policy](agents/unpolar-architecture.AGENTS.md) and
[shared engineering rules](docs/15-agent-development-architecture.md). Policy
templates for the proposed feature-oriented product repository are in agents/.

- Preserve the product intent in docs/02 and historical ADR-0012.
- Mandatory constraints need mechanism, command, CI gate, evidence and failure
  behavior in docs/20. Instructions alone are not enforcement.
- Domain implementation uses pure immutable functions; effects have explicit owners.
- No first-party source comments or suppressions; preserve required legal/tool text.
- Generic skills have one shared source github.com/bajor/skills and are copied to relvant repos in this project.
  Shared pipelines/checks live in bajor/buildkite-pipelines and are referenced by pin. But similarly custom pipelines can be defined on repo level.
- Keep ASCII diagrams at most 80 columns with legends and Mermaid counterparts.
- Tag verified source/execution, design choices and assumptions honestly. No invented
  benchmark, native tool, proof, CI or deployment claims. Files stay under 1,000 lines.
- Preserve unrelated work, remotes, hooks and personal settings. Entire capture is
  enabled and checkpoint push manual; private destination has not been established.
