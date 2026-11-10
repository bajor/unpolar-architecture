# AGENTS.md: unpolar product repository

Bootstrap template for the future product monorepo. Shared architecture is defined
in the pinned unpolar-architecture revision; this template is not installed yet.

- Each feature owns exactly one features/<id> directory, including domain,
  application, UI, adapters, contracts, tests, fixtures and migrations. Platform
  roots compose approved public surfaces; no sibling implementation imports.
- Use pure functions and immutable validated domain values. No mutable globals,
  service locators, hidden clocks/randomness or effectful callbacks in the core.
  Explicit platform resource owners persist/execute declared authorized effects.
- Follow user-defined filtering, independent starting-model/personalization choice,
  minus/undo only, automatic criteria labeling and no mandatory user annotation.
  Inference stays local, fails open, and filtering remains revealable.
- Add no source comments, doc comments or suppressions. Required legal/tool metadata
  has exact protected exceptions. Explain architecture in Markdown/contracts/tests.
- Use Apple's official Xcode MCP via xcrun mcpbridge for supported interactive work.
  Use official Apple CLI for unattended build/test/device/results/debug/profiling.
  Do not create redundant Xcode wrappers/MCP servers or silently switch providers.
- Discover approved shared skills in .agents/skills, with generated harness links
  where required. Use local verify-unpolar and its generated map index referencing
  features/<id>/verification.json for application-specific scenarios.
- Generic skill logic is pinned from tools-configs, never independently edited.
  Shared Buildkite pipelines/checks are pinned references to buildkite-pipelines;
  this repo owns targets/scenarios, not duplicate shared job bodies.
- Execute required build/type/lint/unit/integration/property/mutation/formal/native/
  privacy/performance/model checks for the affected closure. No empty/skipped suite,
  old results or coverage percentage can authorize a pass.
- Collect current source/base/policy/tool/device/scenario evidence before completion.
  Keep maps synchronized with independent requirements. Never weaken checks,
  baselines, properties or expected behavior to conceal a regression.
- Keep training dependencies/data out of signed Apple outputs. V1 does not require
  premium services. Respect consent, bounded capture, account and artifact trust.
- Preserve existing work/remotes/settings and Entire privacy; follow installed help,
  reviewed branch/commit/publication workflow and explicit merge authorization.

Acceptance: applicable trusted gates pass with authentic current evidence, mandatory
negative fixtures detect defects, maps/contracts match approved requirements, and
independent review has no unresolved blocker. Missing tool/device/proof is blocked.
