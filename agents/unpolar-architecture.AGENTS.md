# AGENTS.md — unpolar-architecture

> This repository already uses this file (see repo root `AGENTS.md`, which points
> here). It extends the shared rules in docs/15.

## Repository purpose

The architecture blueprint and repository-governance plan. Documentation only; no
application code. It fixes repository boundaries, module ownership, public
contracts, plugin extensibility, agent responsibilities, and the Entire workflow.

## You MAY modify

- `docs/` sections and `agents/` templates.
- Diagrams (keep the ASCII-first + Mermaid convention; ASCII ≤ 80 columns with a
  legend so it renders on Entire).

## You MUST NOT modify

- Nothing outside this repo. This repo documents; it does not own code.
- Do not turn the blueprint into an implementation schedule or backlog.

## Architectural invariants (of the document)

- Keep claims tagged: **[verified]** (with a source link), **[assumption]** (needs
  an experiment), or **[design choice]**.
- Never invent benchmark numbers; call out required empirical validation.
- Keep each file under 1,000 lines; split a section before it exceeds the limit.
- When a decision changes, update the ADR (docs/13) and the affected section
  together; do not leave contradictions.

## Testing responsibilities

- Markdown/link lint and a diagram render check. No application tests.

## Documentation responsibilities

- This whole repo is documentation; keep the README document-map and the final
  blueprint (docs/19) consistent with any change.

## Cross-repository change protocol

- If a contract or boundary decision changes here, reflect it in
  `unpolar-contracts` and the relevant `agents/*.AGENTS.md`; note it in a
  project Trail so downstream repos see the governance change.

## Entire workflow expectations

- Capture enabled; private checkpoints; manual push. Changes are reviewed Trails;
  this repo is the governance reference other repos cite.

## Definition of done

The change is internally consistent (README map, ADRs, affected sections, agent
templates); claims are tagged and sourced; no invented numbers; Trail documents the
governance impact.
