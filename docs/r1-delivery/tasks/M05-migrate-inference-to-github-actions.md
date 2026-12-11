---
id: "M05"
trail: M
repository: github.com/bajor/unpolar-inference
depends_on: ["M02", "M04"]
owner_gate: true
status: Planned
---
# M05. Migrate `unpolar-inference` (`066c` code) to GitHub Actions and native GitHub Releases

**[user requirement, 2026-12-11 UTC, [ADR-0070](../../adr/0070-github-hosting-and-github-actions-cicd.md)]**
Move the already-reviewed `066c` foundation code (`77d60648...`) from
`et/unpolar/unpolar-inference` to `github.com/bajor/unpolar-inference`, replace
`.buildkite/pipeline.yml` with `.github/workflows/ci.yml` backed by
`github.com/bajor/github-workflows@v1.0.0`, and qualify native GitHub Releases
and unauthenticated HTTPS SwiftPM resolution directly from
`github.com/bajor/unpolar-inference`.

## Read first

- [Agent protocol](../agent-protocol.md)
- [ADR-0037](../../adr/0037-inference-repository.md) and [ADR-0070](../../adr/0070-github-hosting-and-github-actions-cicd.md)
- [GitHub Actions workflows](../../24-github-actions-automation.md#241-workflows) and [Protected-path gate](../../24-github-actions-automation.md#244-protected-path-gate)
- [Task 066c](066c-inference-repository.md)

## Deliver

1. Create public repository `github.com/bajor/unpolar-inference`
   (`owner_gate: true`) with `allow_rebase_merge: true`,
   `allow_merge_commit: false`, `allow_squash_merge: false`,
   `delete_branch_on_merge: true`, and protected GitHub Environment
   `protected-paths` (`Required reviewers = bajor`).
2. Push the reviewed `main` commit (`77d60648...`) from local
   `../unpolar-inference` to `github.com/bajor/unpolar-inference` `main`, switch
   local `origin` to `https://github.com/bajor/unpolar-inference.git`, and
   verify `entire enable` on `--project gh/bajor`.
3. On a feature branch via GitHub-backed Entire Trail (`gh/bajor`):
   - Delete `.buildkite/pipeline.yml` and remove every Buildkite,
     `bajor/buildkite-pipelines`, `et/unpolar/`, and
     `unpolar-inference-releases` reference from `Makefile` (replace
     `BUILDKITE` check with `GITHUB_ACTIONS`), `AGENTS.md`, `README.md`,
     `tools/inference`, `tools/lib/*`, and `tools/protected-paths.yaml` (switch
     protected path `.buildkite/**` -> `.github/workflows/**`,
     `.github/CODEOWNERS`; switch `check-hygiene` cache source to pinned
     `github.com/bajor/github-workflows@v1.0.0`).
   - Add `.github/CODEOWNERS` and `.github/workflows/ci.yml` with:
     - `check-fast-portable` (`ubuntu-latest`)
     - `hygiene` (`bajor/github-workflows/.github/workflows/hygiene.yml@<v1.0.0-sha>`)
     - `policy-gate` (`ubuntu-latest`, writing `needs_maintainer_approval` to
       `$GITHUB_OUTPUT`) + `policy-approval` (`environment: protected-paths`)
     - `check-swift` (`macos-26`, installing `swiftlint` only if absent on runner)
     - `actionlint` check
     - unconditional `ci-gate` aggregate job
     - `tag-contract-version` on `main` (`permissions: contents: write`, native
       `GITHUB_TOKEN`, zero external mirror).
4. Configure GitHub Branch Ruleset on `main` requiring linear history and
   `ci-gate`.
5. Merge via GitHub-backed Entire Trail, confirm green `.github/workflows/ci.yml`
   on `main`, and qualify:
   - `swift package resolve` and `xcodebuild -resolvePackageDependencies`
     against `https://github.com/bajor/unpolar-inference.git` with zero
     credentials (`OSS-01`)
   - `gh release create --draft` + `view` + `delete --yes` directly against
     `github.com/bajor/unpolar-inference` (0 stray tags left).

## Inline behavioral tests (`@task-M05`, `@REQ-OPEN-SOURCE`, `@REQ-BASAL-MODELS`)

- **B1 (Green GitHub Actions CI):** All blocking jobs (`check-fast-portable`,
  `hygiene`, `policy-gate`, `check-swift`, `actionlint`, `ci-gate`) pass on
  `github.com/bajor/unpolar-inference` `main`.
- **B2 (Protected-path environment gate):** A seeded PR editing a protected
  path (`tools/protected-paths.yaml` or `.github/workflows/ci.yml`) holds
  `policy-approval` in `waiting` on Environment `protected-paths` and
  `entire trail merge --dry-run --json` refuses merge until approved.
- **B3 (Zero-auth SwiftPM resolution):** Clean-clone `swift package resolve`
  and `xcodebuild -resolvePackageDependencies` resolve `DecisionKit` directly
  from `https://github.com/bajor/unpolar-inference.git`.
- **A1 (Zero Buildkite/mirror remnants):** `actionlint` passes and zero
  non-negated references to Buildkite, `et/unpolar/`, or
  `unpolar-inference-releases` remain in the repository.

## Seeded deviations

- Skip `policy-approval` when `.github/workflows/ci.yml` changes: **B2** fails.
- Leave `.buildkite/pipeline.yml` or `bajor/buildkite-pipelines` in
  `tools/inference`: **A1** fails.

## Stop conditions

Never weaken existing `066c` Swift Testing `@Test` coverage (`17/17` tests) or
bypass `protected-paths` verification.

## Acceptance

`github.com/bajor/unpolar-inference` runs green on GitHub Actions (`ci-gate`
required on `main`), resolves cleanly via public HTTPS SwiftPM with zero auth,
and supports native `gh release` directly on the same repository.
