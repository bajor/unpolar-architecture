# ADR coherence and pre-implementation R1 walls

## Sub-features

- **Permanent live-orchestrator alignment (`ADR-0067`):** no active `Planned`
  card or doc instructs archiving `unpolar-architecture` or running retired
  commands (`make check-scenarios`, external Gherkin `.feature` runners).
- **R1 `unpolar-sites` separation and GitHub consolidation (`ADR-0068`, `ADR-0070`):**
  `036a`, `036b`, `036d`, `036e`, `036f`, `036g`, and `045` are active under
  `github.com/bajor/unpolar-sites` with native GitHub Releases directly on
  `github.com/bajor/unpolar-sites` (zero `unpolar-site-releases` /
  `unpolar-inference-releases` mirrors, zero Buildkite, zero `et/unpolar/` git
  origins, and zero non-negated `features/content-filtering/sites/` plugin
  directories in `github.com/bajor/unpolar`), while `080`–`082a` and `SITE-02`
  remain `Deferred` to R2+.
- **Gate & budget synchronization (`docs/20-enforcement.md` & `docs/specs/`):**
  every active R1 gate matches its definition, `budgets.example.yaml` preserves
  `questions_max_ios: 3` / `questions_max_macos: 9` and cited `storage_char_limit: 1200` /
  `item_text_byte_cap: 2400` agreeing with `docs/09-data-architecture.md#capture-window`
  and permitted by `secure-delivery.schema.json` (with zero `storage_token_limit`
  or non-null R1 redaction-budget leaks and valid measurement/ADR-0057 citations
  per `026c-bdd`), and `secure-delivery.schema.json` drops retired tokenizer
  fields while enforcing `maxItems: 9`.
- **Disjoint module ownership (`modules.example.yaml`):** no module path prefix
  overlaps another module's owned tree.
- **Anchor retirement hygiene:** active docs (`AGENTS.md`, `SKILL.md`,
  `docs/r1-delivery/README.md`, `HANDOFF.md`) point to `#inline-test-rules` and
  `#when-a-behavioral-test-fails` rather than deleted Gherkin anchors.
- **Diff-level qualitative wall inspection:** complementary manual checklist run
  during `Drive` to verify producer-before-consumer ordering, hardware queue
  availability, and Swift/TS/Rust contract consistency on changed files.

## How to get to it (user POV)

Starting ticket M01 (and every subsequent card through R1 release) executes
cleanly against real GitHub Actions runners, physical iPad/Mac lab runners, SwiftPM
contracts, and `DecisionKit` caps without discovering contradictory limits,
missing prerequisites, or retired tools mid-implementation.

## Driving it with `verify_architecture.py` + `git diff`

```sh
python3 .agents/skills/verify-unpolar-architecture/scripts/verify_architecture.py r1-walls
git diff origin/main...HEAD
```

Pair the automated `r1-walls` check with the qualitative diff audit described in
[`../SKILL.md#drive`](../SKILL.md#drive).

## Gotchas

- **Negated archival prohibitions:** explaining why archival is forbidden (e.g.,
  *"never archive `unpolar-architecture`"*) is valid under ADR-0067; the static
  verifier ignores negated phrasing within 60 characters and flags only
  positive archival instructions.
- **R2-only / withdrawn gate leakage:** gates reserved for R2+ or withdrawn
  (`DEC-03`, `MODEL-06/07/09`, `SITE-02`, `PRIV-01`, `CON-02`, `SEC-02`,
  `CFG-01`) must never become blocking R1 gates in `Planned` cards or
  `docs/specs/`.
- **Hardware and signing blockers are real walls:** changes affecting Xcode,
  macOS/iOS app extensions, or GitHub Actions device runners must explicitly match the
  runner split (`017a` local floor devices vs. `017b` self-hosted GitHub Actions lab
  runners) rather than assuming an unprovisioned device runner.
