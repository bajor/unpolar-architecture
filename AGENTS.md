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

1. Product intent and the **primitives & extensibility guiding principle**
   (guidance only, no gate; performance wins on conflict) live in
   [`docs/02-product-business-architecture.md` section 2.0](docs/02-product-business-architecture.md#20-product-intent-and-user-control).
   The project's goal is technical reputation earned through the best local
   inference performance on **iOS/iPadOS and macOS** (DSS June 2027 talk:
   *"A decision model inside a Safari extension on iPad, within the 124 MiB
   limit, with every optimization measured"*); revenue is not a goal
   **[user requirement, 2027-01-01 UTC]**
   ([ADR-0101](docs/adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)).
   Keep the core intent: the user defines their own filter, local inference on
   Apple devices, content always revealable, 100% free and open source
   (Apache-2.0). Exactly **three** releases exist (**R1**, **R2**, **R3**; no
   releases after R3):
   - **R1 (unchanged):** inference-only filtering on iOS/iPadOS and macOS
     Safari plus uniform removable site adapters (bundled `x` and `instagram`
     defaults with **Restore defaults**, user-pasted declarative site
     documents, one adapter per registrable domain, and in-app `(i)` AI
     authoring instructions under `SITE-02` and `URL-01`,
     [ADR-0055](docs/adr/0055-inference-only.md),
     [ADR-0077](docs/adr/0077-r1-post-training-repo-bf16-q4-quantization-and-hf-publication.md),
     [ADR-0098](docs/adr/0098-r1-primitive-imported-sites-removable-defaults-and-ai-instructions.md)).
   - **R2 — Performance research:** reports, standalone `plimsoll` library
     documentation, and pre-push/CI verification skills — zero product or
     engine runtime code changes. Reuses measurement/diagnostic cards
     `O01`–`O04` and `O13` (measurement only), adds
     [`R2-01`](docs/r2-delivery/tasks/R2-01-open-source-inference-engines-review.md)
     (review of `github.com/bajor/open-source-inference-engines` for `pico-t`,
     iOS CPU, and macOS Metal), adds
     [`R2-03`](docs/r2-delivery/tasks/R2-03-plimsoll-library-docs-and-verification-skills.md)
     (deep-dive visual standalone `plimsoll` library docs,
     `optimizations/<NN>-<id>/` folder + metrics catalog + 5 monochrome global
     SVG charts, and `verify-optimization-metrics` / `OPT-METRICS-01` +
     `verify-optimization-docs` / `DOCS-OPT-01` + `verify-docs-code-sync` /
     `DOCS-SYNC-01` + `verify-docs-visual-and-clarity` / `DOCS-VISUAL-01`), and
     closes on
     owner-approved
     [`R2-02`](docs/r2-delivery/tasks/R2-02-performance-research-report.md)
     (ranked optimization areas by expected gain, cost, risk, and `homelab`
     testability, with an evidence-backed recommendation on whether to build a
     Rust engine).
   - **R3 — Decision and optimizations:** opens with owner gate
     [`R3-DEC-01`](docs/r2-delivery/tasks/R3-DEC-01-rust-engine-decision-gate.md)
     (owner decides from `R2-02` whether to write a Rust engine or optimize
     `llama.cpp` with upstreamable patches, recorded in an ADR; `ADR-0075`'s
     pre-committed Rust engine requirement is rescinded until decided here) and
     [`R3-DEC-02`](docs/r2-delivery/tasks/R3-DEC-02-post-decision-backlog-reconciliation.md)
     (reconciles backlog, REQs, gates, and docs for the chosen branch). Until
     that decision, `ENG-*` and engine `FV-01`..`FV-03` cards remain unchanged
     in body as `Deferred` behind `R3-DEC-02`. Next come the R2-ranked
     optimization experiments (`O05`–`O08`, `O10`, `O11`, `O12a`–`O12d`, `O12`,
     `O14`, `O15`; one change, prediction first, negative results kept,
     `MODEL-05 <= 0.01` preserved, tested on `homelab` for correctness/screening
     and accepted **only** after physical Apple `floor-mobile` / `floor-mac`
     measurement). Custom dense model import (`BYOM-01`..`BYOM-07`, `077`,
     `FV-04`) and optional Core ML ANE (`ANE-01`) stay in R3 **after**
     optimizations (`O15`) and never block the June 2027 DSS talk.
   - **Withdrawn permanently ([ADR-0081](docs/adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md), [ADR-0101](docs/adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md)):**
     no Premium or paid features, no subscriptions, no user data collection or
     telemetry, no iCloud sync, no model training or fine-tuning (former R6/R7/
     R8; R1 weight-preserving vocab trim + quantization under `ADR-0077` is not
     training and stays in R1), and no non-Apple product platforms (no CUDA,
     Windows, Android, Chrome, Firefox, or Linux product/engine builds; Linux
     `homelab` stays active strictly as a test/CI/tooling host).
2. Requirement IDs are defined once, in the docs/02 REQ table. Other documents
   reference them; they never define new ones.
3. Each fact has one home. Link to it instead of restating it. Update every
   link when you rename or delete a document.
4. Every mandatory rule needs a gate in `docs/20-enforcement.md` (mechanism,
   command, stage, failure). A rule without a gate is guidance only.
5. Tag claims: **[verified]** with a source link or an executed check,
   **[measured]** for on-device measurements, **[computed]** for derived math,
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
- Confirm the R1, R2, and R3 backlog DAGs have no cycles, withdrawn
  dependencies, or pre-implementation R1 walls.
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
the final local commit via a fresh read-only session invoked through
`.agents/skills/implement-next-r1-ticket/scripts/run_claude_review.py`
using the automatic fallback order:
(1) `codex review -c 'sandbox_mode="read-only"' -c 'model_reasoning_effort="medium"'`
(primary, host flagship model from `~/.codex/config.toml`),
(2) fallback `claude --model opus --effort medium --strict-mcp-config -p`
(on missing `codex`, rate/usage limit, auth failure, interruption, or error;
`--strict-mcp-config` without `--mcp-config` skips external MCP servers while
keeping local file and git tools), and
(3) final fallback `agy --model claude-opus-5-5-medium --mode plan -p`
(retrying once with `gemini-4-neon-medium` on upstream rate limit)
(with no prior implementation context, after `make check-fast` is green on a
clean commit, monitoring for `stop_hook_loop`, `stop_hook_hang`,
`rate_limited`, `auth_error`, `interrupted`, `timeout`, and `empty_output`;
never after a push; see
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
(and [`sync-engine-architecture`](https://github.com/bajor/unpolar-performance/blob/main/.agents/skills/sync-engine-architecture/SKILL.md)
when engine ADRs/topology change) followed by
[`bro-visual-review`](https://github.com/bajor/unpolar-performance/blob/main/.agents/skills/bro-visual-review/SKILL.md)
(`bro-model` + monochrome SVG checks, `make build && make check`, commit, push
`main`) immediately after merging the change to `main` here (and verify with
strict `verify_performance_sync.py all` on `main`), rather than writing unmerged
feature-branch SHAs into `unpolar-performance`.
The page restates this architecture, which wins when they differ; write all
site prose per the `Editorial style` section of `unpolar-performance/AGENTS.md`.
The reports of the product and inference
repositories are gate PERF-12, which R1 cards P01a, P03c and 066g deliver;
`github.com/bajor/unpolar-sites` runs `verify-performance-sync` (`036d`) and
writes no `PERF-12` device performance report chain because plugin bundle-size
and runtime impact are measured in `github.com/bajor/unpolar` (whose
`perf-report` notes `github.com/bajor/unpolar-sites` pin moves), and this
repository writes none because it measures nothing. The same site publishes the
owner's weekly plan toward the June 2027 DSS talk,
<https://bajor.github.io/unpolar-performance/plan.html>, and the measured
trajectory of section 34,
<https://bajor.github.io/unpolar-performance/postep.html>: when a card of the
optimization backlog changes its week or gets a record, update them there.

This repository currently holds the local workflow and verification skills
[`implement-next-r1-ticket`](.agents/skills/implement-next-r1-ticket/SKILL.md),
[`linux-offload`](.agents/skills/linux-offload/SKILL.md),
[`verify-unpolar-architecture`](.agents/skills/verify-unpolar-architecture/SKILL.md),
and [`verify-performance-sync`](.agents/skills/verify-performance-sync/SKILL.md)
under `.agents/skills/` (`.claude/skills` links to it, and Antigravity CLI `agy`,
Codex, and Pi discover `.agents/skills/` natively). Which harness reads which
path, and the evidence, is in
[section 21.3](docs/21-skills.md#213-harness-discovery). Edit a skill only under
`.agents/skills/`.

**Mac-free Rust and Rex Linux offload (`ADR-0100`).** Per
[ADR-0100](docs/adr/0100-mac-free-rust-and-rex-linux-offload.md), `floor-mac`
carries zero local Rust toolchain (`rustc`, `cargo`, `rustup`, `rust-analyzer`,
`rust-analyzer-mcp`). Offload all Rust workloads and all Linux-testable checks
(Python, Node/TypeScript/pnpm/Vitest/ESLint, static site builds, architecture
validation, and `check-fast-portable`) from `floor-mac` to `linux-opt-host`
(`homelab`, AMD Ryzen 5 2600X `x86_64` `AVX2`/`FMA` + RTX 2060) over Rex
(`$UNPOLAR_LINUX_HOST`) via `make offload-*` /
[`.agents/skills/linux-offload/SKILL.md`](.agents/skills/linux-offload/SKILL.md),
keeping strictly Apple-native builds, Safari/Metal/Simulator checks, and
physical `floor-mobile` (`iPhone Air` first, `iPad Air M3` fallback per
[ADR-0099](docs/adr/0099-mobile-floor-preference-iphone-air-then-ipad-air-m3.md))
verification on `floor-mac`. Timings and memory measured on `homelab` are a
hypothesis about Apple hardware, never an authoritative result.

<!-- entire-agent:begin -->
Read .entire/agent-guide.md for this repository's workflow, source inspection, and verification guidance.
@.entire/agent-guide.md
<!-- entire-agent:end -->
