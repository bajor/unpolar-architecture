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
   the user's. R1 ships first: inference-only filtering plus uniform removable
   site adapters (bundled `x` and `instagram` defaults with **Restore defaults**,
   user-pasted declarative site documents, one adapter per registrable domain,
   and in-app `(i)` AI authoring instructions under `SITE-02` and `URL-01`,
   [ADR-0098](docs/adr/0098-r1-primitive-imported-sites-removable-defaults-and-ai-instructions.md)),
   and the optimization program of `docs/34-inference-optimization.md` follows
   it ([ADR-0055](docs/adr/0055-inference-only.md)). R2 delivers the project's
   own engine **[user requirement, 2026-12-17]**
   ([ADR-0075](docs/adr/0075-r2-rust-engine.md)).
   Every change serves the engine, its measurement or the path that puts it
   in front of real posts. Keep the intent: the user defines their own
   filter, local inference, content always revealable. Keep the R2, R3, R4, R5, R6, R7
   and R8 intent recorded, and build R2 after R1 and before the mid-2027 milestone, never in R1
   **[user requirement, 2026-12-21; amended 2026-12-24, 2026-12-26, and 2026-12-27]**
   ([ADR-0081](docs/adr/0081-no-premium-no-collection-open-model-tuning-in-r3.md),
   [ADR-0084](docs/adr/0084-r2-engine-first-type-design-and-hardening.md),
   [ADR-0087](docs/adr/0087-r5-local-opt-in-collection-ai-attribution-and-generalization-guard.md),
   [ADR-0088](docs/adr/0088-r6-optional-paid-one-time-automated-personalized-training.md),
   [ADR-0089](docs/adr/0089-r3-cross-platform-browser-limits-and-builds-and-release-shift.md),
   [ADR-0091](docs/adr/0091-r4-engine-optimization-from-open-source-catalog-and-release-shift.md)):
   **R2** is engine-first before the mid-2027 milestone, unblocked from `BYOM-01`,
   `R3-01`, and `R4-01`, shipping the Rust engine, pragmatic type-level design, Static
   Arena/`TCB-01`, correctness-first `FORM-01`/`FORM-02`, formal same-model
   classification parity (`CLASS-01`, `CLASS-R2-01`), autonomous
   performance hill-climbing guardrails (`OPT-GUARD-01`, `OPT-GUARD-R2-01`,
   `RULESET-R2-01`), and cross-host physical device reachability preflight
   (`DEV-REACH-01`, `DEV-REACH-R2-01`)
   ([ADR-0084](docs/adr/0084-r2-engine-first-type-design-and-hardening.md),
   [ADR-0094](docs/adr/0094-r2-autonomous-perf-hillclimbing-guardrails-and-r4-linux-multitrack-factory.md),
   [ADR-0095](docs/adr/0095-swap-r3-r4-apple-first-opt-rulesets-and-device-reachability.md),
   [ADR-0096](docs/adr/0096-r2-r3-formal-engine-classification-parity-verification.md)),
   decoupled from `basal` as an architectural/tooling dependency from R2
   onward (`basal-omni-pico`/`pico-t` remain initial bundled defaults only,
   [ADR-0090](docs/adr/0090-decouple-from-basal-from-r2-onward.md)).
   **R3** ([ADR-0091](docs/adr/0091-r4-engine-optimization-from-open-source-catalog-and-release-shift.md),
   [ADR-0094](docs/adr/0094-r2-autonomous-perf-hillclimbing-guardrails-and-r4-linux-multitrack-factory.md),
   [ADR-0095](docs/adr/0095-swap-r3-r4-apple-first-opt-rulesets-and-device-reachability.md),
   [section 38](docs/38-r4-engine-optimization.md), gated by `R3-01`, after
   `REL-R2-01`) dedicates an entire Apple-first release exclusively to
   systematic, measurement-driven optimization of
   `github.com/bajor/unpolar-inference` based on techniques cataloged in
   `github.com/bajor/open-source-inference-engines` (`R3-00a`..`R3-08`,
   `OPT-01`, `OPT-GUARD-01`, `DEV-REACH-01`, `CLASS-01`) — developed and screened in
   parallel on `linux-opt-host` (`execution_host: linux-opt-host`, `R3-00a`,
   `R3-00b`, `R3-02`..`R3-05`), and authoritatively verified and shipped **only
   on Mac (`floor-mac` Metal/CPU) and one Apple mobile floor device (`floor-mobile`:
   `iPhone Air` first, `iPad Air M3` fallback, ARM64 CPU + `078p`,
   [ADR-0099](docs/adr/0099-mobile-floor-preference-iphone-air-then-ipad-air-m3.md))**
   (`execution_host: floor-mac`, `R3-01`, `R3-06`, `R3-07b`,
   `R3-08`) with zero Windows/Android variants tested in R3 while preserving
   `MOD-01` and `x86_64-unknown-linux-gnu` architectural portability (producing
   measured Apple optimization evidence for the performance report).
   **R4** ([ADR-0089](docs/adr/0089-r3-cross-platform-browser-limits-and-builds-and-release-shift.md),
   [ADR-0093](docs/adr/0093-r3-add-firefox-desktop-and-android-companion.md),
   [ADR-0095](docs/adr/0095-swap-r3-r4-apple-first-opt-rulesets-and-device-reachability.md),
   [section 37](docs/37-cross-platform-and-browser-limits.md), gated by `R4-01`,
   after `R3-08`) researches and measures limits, builds native versions
   inheriting R3's optimized engine for desktop Google Chrome (`Windows 11
   x64`, `macOS Apple Silicon`, `Linux x86_64`) and Firefox on every platform
   where Firefox supports extensions (`Windows 11 x64`, `macOS Apple Silicon`,
   `Linux x86_64`, and `Android arm64` via companion app + authenticated
   `127.0.0.1` loopback; alongside R1–R3's `iOS/iPadOS × Safari` and `macOS ×
   Safari`; `Android × Chrome`, `iOS/iPadOS × Firefox`, `Edge`, `Windows 10`,
   other browsers, and Flatpak/Snap Linux Chrome are excluded; an owner
   deferral of Android in `R4-01` never blocks `R4-05`, `R4-08`, or desktop
   delivery), and executes the Windows/Linux Vulkan (`coopmat`) + Android
   `arm64` CPU optimization pass (`R4-05`), closing in `R4-08`.
   **R5** adds custom model import of any compliant dense non-basal or basal
   model after the hard R5 pre-implementation design blocker `BYOM-01` in
   `docs/36-custom-model-verification-and-import.md` and Core ML `ANE-01` —
   after R4 (`R4-08`) (imported site documents and Sites AI instructions
   shipped in R1 per [ADR-0098](docs/adr/0098-r1-primitive-imported-sites-removable-defaults-and-ai-instructions.md);
   [ADR-0083](docs/adr/0083-withdraw-deterministic-inference.md)
   withdraws deterministic inference). **R6** adds full
   `windows-cuda`/`linux-cuda` engine builds (`ENG-R6-01`,
   [ADR-0084](docs/adr/0084-r2-engine-first-type-design-and-hardening.md),
   [ADR-0089](docs/adr/0089-r3-cross-platform-browser-limits-and-builds-and-release-shift.md)) and
   the project's open model tuning: it fine-tunes any `LIC-01`-approved dense
   starting model on openly licensed public datasets with the public
   `github.com/bajor/unpolar-post-training` (decoupled from `basal` CLI tools
   per [ADR-0090](docs/adr/0090-decouple-from-basal-from-r2-onward.md)),
   measures every trained model against its original and releases it only when
   shown to be no worse, reports its comparison with the project's earlier
   releases without letting it decide, and publishes each release with what is
   needed to repeat it; the user imports a release file and chooses the model
   on each device. **R7** ([ADR-0087](docs/adr/0087-r5-local-opt-in-collection-ai-attribution-and-generalization-guard.md))
   adds explicit opt-in (`OFF` by default) **local-only** pair collection
   visible and exportable only by the user (`(disliked_post,
   random_previous_ok_post, active_filters_snapshot)` up to cap `N` with a
   readiness indicator at `>= M_min` and local "Copy AI instructions" in the
   Data Collection UI), strictly local off-app AI pair-to-question labeling on
   local open-weights models (`ATTR-01`, zero external LLM APIs), and local
   off-app personal fine-tuning with a multi-domain generalization & local
   teacher verification guard (`MEAS-04`, zero pipeline uploads) in
   `github.com/bajor/unpolar-post-training`. **R8 (sketch)**
   ([ADR-0088](docs/adr/0088-r6-optional-paid-one-time-automated-personalized-training.md),
   gated by `R8-SEC-06` and `R8-01`, anchored by security analyses
   `R8-SEC-01`..`R8-SEC-05` spawning `R8-SEC-IMPL-*` cards and audited in
   `R8-SEC-07`) amends ADR-0081's blanket paid-feature ban strictly to
   offer an optional **one-time paid** (never a subscription) convenience
   automation of the exact same public R7 export + personalized fine-tuning
   pipeline (`PAID-01`) using strictly **local self-hosted open-weights teacher
   models** for data labeling and fine-tuned model verification (zero external
   third-party LLM API calls), with explicit per-run GDPR Art. 9 transfer
   consent and default-deny egress-restricted zero-retention ephemeral
   execution (`EPH-01`). All core and R1–R7 DIY
   capabilities remain permanently free and open source; no release has
   subscriptions, background developer data collection/telemetry, iCloud sync,
   or in-app training.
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
repositories are gate PERF-12, which R1 cards P01a, P03c and 066g deliver
(066h waits with the training repository); `github.com/bajor/unpolar-sites` runs
`verify-performance-sync` (`036d`) and writes no `PERF-12` device performance
report chain because plugin bundle-size and runtime impact are measured in
`github.com/bajor/unpolar` (whose `perf-report` notes `github.com/bajor/unpolar-sites`
pin moves), and this repository writes none because it measures nothing. The same site publishes the owner's weekly plan
to the mid-2027 milestone, <https://bajor.github.io/unpolar-performance/plan.html>, and the
measured trajectory of section 34,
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
over Rex (`$UNPOLAR_LINUX_HOST`) via `make offload-*` /
[`.agents/skills/linux-offload/SKILL.md`](.agents/skills/linux-offload/SKILL.md),
keeping strictly Apple-native builds, Safari/Metal/Simulator checks, and
physical `floor-mobile` verification on `floor-mac`.

<!-- entire-agent:begin -->
Read .entire/agent-guide.md for this repository's workflow, source inspection, and verification guidance.
@.entire/agent-guide.md
<!-- entire-agent:end -->
