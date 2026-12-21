# AGENTS.md: unpolar-architecture

Architecture and project-wide orchestrator for `unpolar`. Documentation and
coordination only: do not write product code or create product repositories from
ad-hoc edits here (cross-repo product execution follows
[`implement-next-r1-ticket`](.agents/skills/implement-next-r1-ticket/SKILL.md)).
`unpolar-architecture` (`github.com/bajor/unpolar-architecture`) stays
permanently live and is never archived; after each architecture update,
`github.com/bajor/unpolar` syncs a pinned read-only copy into
`docs/architecture/` via `architecture.lock.json` and `tools/repo sync-architecture`
([ADR-0067](docs/adr/0067-live-architecture-orchestrator-and-pre-r1-hardening.md),
[ADR-0070](docs/adr/0070-github-hosting-and-github-actions-cicd.md)).

## Rules

1. Product intent in `docs/02-product-business-architecture.md` section 2.0 is
   the user's. Until the owner's talk at Data Science Summit AI Edition in
   June 2027 the project ships R1 and then R2, and the talk shows the
   project's own engine **[user requirement, 2026-12-17]**
   ([ADR-0075](docs/adr/0075-r2-before-the-talk-and-one-rust-engine.md)). R1
   is inference only, and the optimization program of
   `docs/34-inference-optimization.md` follows it
   ([ADR-0055](docs/adr/0055-inference-only-until-dss-2027.md)).
   Every change serves the engine, its measurement or the path that puts it
   in front of real posts. Keep the intent: the user defines their own
   filter, local inference, content always revealable. Keep the R2 intent
   recorded, and build it after R1 and before the talk, never in R1
   ([ADR-0071](docs/adr/0071-r2-custom-model-import-and-free-local-collection-export.md)):
   R2 Free (gated by the hard pre-implementation design blocker `BYOM-01`,
   `docs/36-custom-model-verification-and-import.md`) opens custom model import
   to any non-basal or basal model satisfying all device/performance criteria,
   and makes explicit opt-in collection (minus/undo only and only while
   collecting, no manual annotation, on-device PII redaction, retention off by
   default), optional private-iCloud capture sync (collected records only,
   `ADR-0063`) and previewed local self-export available to everyone; all
   paid Premium features (managed cloud personal training and delivered-model
   history) move to **R3 or later**
   ([ADR-0058](docs/adr/0058-premium-collection-and-training.md),
   amended by [ADR-0071](docs/adr/0071-r2-custom-model-import-and-free-local-collection-export.md)),
   with model choice and personal training independent and optional, every
   trained model measured against its original and released only when shown to
   be no worse, its comparison with the user's earlier models reported and
   never deciding, a Premium user free to go back to any delivered model, and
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
   lock. Generic CI checks: `github.com/bajor/github-workflows`, pinned by
   release tag and full commit SHA ([ADR-0070](docs/adr/0070-github-hosting-and-github-actions-cicd.md)).
   App-specific skills and workflows live only in their own repository.
7. Diagrams are fixed-width `text` blocks, at most 80 columns, with a legend.
   Do not add Mermaid; Entire shows it as source text.
8. Plain, direct sentences. Files under 1,000 lines.

## Checks before you finish

- Run the project verification skills
  [`.agents/skills/verify-unpolar-architecture/SKILL.md`](.agents/skills/verify-unpolar-architecture/SKILL.md)
  (`verify_architecture.py all --evidence-dir /tmp/verify-unpolar-architecture-proof`
  and `next_ticket.py --check`) and
  [`.agents/skills/verify-performance-sync/SKILL.md`](.agents/skills/verify-performance-sync/SKILL.md)
  (`verify_performance_sync.py all --branch-safe --evidence-dir /tmp/verify-performance-sync-proof`
  on feature branches; strict `verify_performance_sync.py all` on `main`)
  plus any other matching verification skill before pushing, opening a PR, or
  merging an Entire trail change. If any performance-related file changed,
  `github.com/bajor/unpolar-performance` must be checked and updated via its
  `refresh-limits` skill immediately after merging to `main` (and before pushing `main`),
  never pinning unmerged feature-branch SHAs into `unpolar-performance`.
- Zero broken relative links or `#anchor` fragments across all Markdown files.
- Every REQ ID used anywhere is defined in the docs/02 table, and every active R1
  `REQ-*` has an active R1 card or inline `-bdd` spec.
- JSON and YAML under `docs/specs/` and `.github/workflows/` parse; validate
  GitHub Actions workflow YAML with `actionlint` in CI (and locally when
  installed).
- Confirm the R1 backlog DAG has no cycles, withdrawn dependencies, or
  pre-implementation R1 walls.
- Local `pre-push` hook: never point `core.hooksPath` at `.githooks` (which
  causes `entire` hook updates to overwrite tracked `.githooks/*` scripts and
  leave `*.pre-entire` debris). Instead, keep `core.hooksPath` unset and run
  an untracked wrapper in `.git/hooks/pre-push` (or `.git/hooks/pre-push.pre-entire`
  when chained by Entire's `# Entire CLI hooks` shim) that executes
  `UNPOLAR_HOOK_NO_CHAIN=1 .githooks/pre-push` (`verify_architecture.py all`,
  `next_ticket.py --check`, and `verify_performance_sync.py all --branch-safe`)
  and invokes `entire hooks git pre-push "$1"` only when `[ -z "${ENTIRE_CHAINING_PRE_PUSH:-}" ]`
  so validation runs cleanly and Entire never executes twice per push.
- Report checks you could not run.

## Entire and publication

Run `entire status --json` and read `entire agent-help <command>` before trail
operations (`--project gh/bajor` on GitHub-backed repositories per
[ADR-0070](docs/adr/0070-github-hosting-and-github-actions-cicd.md)). Capture is enabled and checkpoint push is manual; do not change
setup or auth. Before pushing or creating a trail change, run
`.agents/skills/verify-unpolar-architecture/SKILL.md`,
`.agents/skills/verify-performance-sync/SKILL.md`, and any other matching
verification skill on the final tree, obtain an independent pre-push review of
the final local commit via a fresh
`claude --model opus --effort medium --strict-mcp-config -p`
session with no prior implementation context (`--strict-mcp-config` without
`--mcp-config` skips external MCP servers to reduce token usage while keeping
all local file and git tools; never after a push; see
[docs/r1-delivery/agent-protocol.md](docs/r1-delivery/agent-protocol.md#independent-fresh-session-review-checklist)),
and record verification results and any unavailable check in the trail
description. Post review feedback with `entire trail finding`,
not comments. Commit and push verified work without waiting for confirmation,
then walk the user through the diff.

**Limits page and performance reports.** The open page
<https://bajor.github.io/unpolar-performance/> (repository
`github.com/bajor/unpolar-performance`) explains each limit of this
architecture, what causes it, what was measured against it and which
optimizations are open, and lists the performance reports of the R1
repositories at <https://bajor.github.io/unpolar-performance/raporty.html>.
Before pushing `main` (and on feature branches with `--branch-safe`), run
`.agents/skills/verify-performance-sync/SKILL.md`: if any performance-related
change touched a limit, budget, measurement, experiment, ADR, or optimization
card, update `github.com/bajor/unpolar-performance` using its
[`refresh-limits`](https://github.com/bajor/unpolar-performance/blob/main/.agents/skills/refresh-limits/SKILL.md)
skill (`make build && make check`, commit, push `main`) immediately after merging
the change to `main` here (and verify with strict `verify_performance_sync.py all`
on `main`), rather than writing unmerged feature-branch SHAs into
`unpolar-performance`.
The page restates this architecture, which wins when they differ. The reports of the product and inference
repositories are gate PERF-12, which R1 cards P01a, P03c and 066g deliver
(066h waits with the training repository); `github.com/bajor/unpolar-sites` runs
`verify-performance-sync` (`036d`) and writes no `PERF-12` device performance
report chain because plugin bundle-size and runtime impact are measured in
`github.com/bajor/unpolar` (whose `perf-report` notes `github.com/bajor/unpolar-sites`
pin moves), and this repository writes none because it measures nothing. The same site publishes the owner's weekly plan
to the talk, <https://bajor.github.io/unpolar-performance/plan.html>, and the
measured trajectory of section 34,
<https://bajor.github.io/unpolar-performance/postep.html>: when a card of the
optimization backlog changes its week or gets a record, update them there.

This repository currently holds the local workflow and verification skills
[`implement-next-r1-ticket`](.agents/skills/implement-next-r1-ticket/SKILL.md),
[`verify-unpolar-architecture`](.agents/skills/verify-unpolar-architecture/SKILL.md),
and [`verify-performance-sync`](.agents/skills/verify-performance-sync/SKILL.md)
under `.agents/skills/` (`.claude/skills` links to it, and Antigravity CLI `agy`,
Codex, and Pi discover `.agents/skills/` natively). Which harness reads which
path, and the evidence, is in
[section 21.3](docs/21-skills.md#213-harness-discovery). Edit a skill only under
`.agents/skills/`.
