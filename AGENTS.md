# AGENTS.md: unpolar-architecture

Architecture for unpolar, under review. Documentation only: do not write product
code, create the product repository or merge anything unless the user asks.
After approval, this content moves to `unpolar/docs/architecture/` (section 25).

## Rules

1. Product intent in `docs/02-product-business-architecture.md` section 2.0 is
   the user's. Until the owner's talk at Data Science Summit AI Edition in
   June 2027 the project has one goal, on-device inference: R1 is inference
   only, and the optimization program of `docs/34-inference-optimization.md`
   follows it ([ADR-0055](docs/adr/0055-inference-only-until-dss-2027.md)).
   Every change serves the engine, its measurement or the path that puts it
   in front of real posts. Keep the intent: the user defines their own
   filter, local inference, content always revealable. Keep the deferred
   intent recorded for the release after the talk, and do not build it
   before then: collection and fine-tuning are Premium only in R2 or later
   ([ADR-0058](docs/adr/0058-premium-collection-and-training.md)); model choice
   and personal training independent and optional,
   collecting the user's choice and asked in onboarding, minus/undo only and
   only while collecting, no manual annotation, every trained model measured
   against its original and released only when shown to be no worse, its
   comparison with the user's earlier models reported and never deciding, a
   Premium user free to go back to any delivered model, collection retention
   off by default and enabled only for the user's chosen number of days, and
   explicit consent for external transfer.
2. Requirement IDs are defined once, in the docs/02 REQ table. Other documents
   reference them; they never define new ones.
3. Each fact has one home. Link to it instead of restating it. Update every
   link when you rename or delete a document.
4. Every mandatory rule needs a gate in `docs/20-enforcement.md` (mechanism,
   command, stage, failure). A rule without a gate is guidance only.
5. Tag claims: **[verified]** with a source link or an executed check,
   **[design choice]** for proposals, **[assumption]** for anything unmeasured.
   Invent no benchmark numbers, tool capabilities or CI results.
6. Generic skills: `github.com/bajor/skills`, copied into the product repo with a
   lock. Generic CI checks: `github.com/bajor/buildkite-pipelines`, pinned by
   tag. App-specific skills and pipelines live only in the product repo.
7. Diagrams are fixed-width `text` blocks, at most 80 columns, with a legend.
   Do not add Mermaid; Entire shows it as source text.
8. Plain, direct sentences. Files under 1,000 lines.

## Checks before you finish

- Zero broken relative links across all Markdown files.
- Every REQ ID used anywhere is defined in the docs/02 table.
- JSON and YAML under `docs/specs/` parse; validate Buildkite YAML with the
  Buildkite MCP `validate_pipeline` tool when available.
- Report checks you could not run.

## Entire and publication

Run `entire status --json` and read `entire agent-help <command>` before trail
operations. Capture is enabled and checkpoint push is manual; do not change
setup or auth. Post review feedback with `entire trail finding`, not comments.
Commit and push verified work without waiting for confirmation, then walk the
user through the diff.

**Limits page and performance reports.** The open page
<https://bajor.github.io/unpolar-performance/> (repository
`github.com/bajor/unpolar-performance`) explains each limit of this
architecture, what causes it, what was measured against it and which
optimizations are open, and lists the performance reports of the R1
repositories at <https://bajor.github.io/unpolar-performance/raporty.html>. After a push that changes a limit, a measurement,
an experiment or a decision behind them, run that repository's
[`refresh-limits`](https://github.com/bajor/unpolar-performance/blob/main/.agents/skills/refresh-limits/SKILL.md)
skill. That is guidance, not a gate: the page restates this architecture,
which wins when they differ. The reports of the product and inference
repositories are gate PERF-12, which R1 cards P01a, P03c and 066g deliver
(066h waits with the training repository); this repository writes none,
because it measures nothing. The same site publishes the owner's weekly plan
to the talk, <https://bajor.github.io/unpolar-performance/plan.html>, and the
measured trajectory of section 34,
<https://bajor.github.io/unpolar-performance/postep.html>: when a card of the
optimization backlog changes its week or gets a record, update them there.

This repository currently holds the local workflow skill
[`implement-next-r1-ticket`](.agents/skills/implement-next-r1-ticket/SKILL.md)
under `.agents/skills/` (`.claude/skills` links to it, and Antigravity CLI `agy`,
Codex, and Pi discover `.agents/skills/` natively). Which harness reads which
path, and the evidence, is in
[section 21.3](docs/21-skills.md#213-harness-discovery). Edit a skill only under
`.agents/skills/`.
