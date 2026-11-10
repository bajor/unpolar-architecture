# Agent policy

This repository contains architecture/governance documentation. Do not implement
product features, premium services or merge PRs. Preserve unrelated work, remotes,
agent integrations and transcript privacy; use installed Entire help/status.

- Read README.md and docs/architecture-foundation.md before editing.
- Preserve user-defined filters, independent starting-model/personal-training
  choices, minus/undo, system labeling, local inference and external-upload consent.
- Every feature has one complete owning directory. Domain logic is pure over
  explicit immutable values; effects have narrow owners. No hidden mutable state.
- No first-party source comments/suppressions; retain necessary legal/tool metadata.
- Generic skills and shared pipelines have one canonical source and pinned versions.
  Repository-specific verification remains local. No copied shared job bodies.
- Instructions are not enforcement: specify command, gate, evidence and failure
  behavior. Label source facts, design choices and unverified assumptions.
- Keep text diagrams <=80 columns with legends and Mermaid counterparts for
  supporting viewers; files <=1,000 lines; no invented benchmark results.
- Validate links, typed frontmatter, diagrams and examples. Report missing tools;
  do not invent application tests or claim native execution on Linux.
- Obtain required commit confirmation, preserve small coherent review units, and
  publish through the host workflow. Future work does not imply merge permission.
