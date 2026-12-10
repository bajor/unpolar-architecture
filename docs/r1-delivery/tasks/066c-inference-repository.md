---
id: "066c"
trail: I
repository: et/unpolar/unpolar-inference
depends_on: []
status: Planned
---
# 066c. Create the inference repository and its pipeline

**[design choice]** The decision engine is its own repository with its own gates, so that the app and the training repository pin it instead of reaching into each other.

## Read first

- [Agent protocol](../agent-protocol.md)
- [ADR-0037](../../adr/0037-inference-repository.md) and [the repository set](../../05-monorepo.md#51-repository-set)
- [The inference repository's gates](../../20-enforcement.md#208-the-inference-repository)
- [Queues and hardware](../../24-buildkite-automation.md#243-queues-and-hardware)
- Its agent template, `agents/unpolar-inference/AGENTS.md` in the architecture
  repository, which becomes that repository's root `AGENTS.md`

## Deliver

1. Create `et/unpolar/unpolar-inference` with Apache-2.0, its `AGENTS.md` and
   `CLAUDE.md`, a `Package.swift` with the empty `DecisionKit` targets
   (`DecisionContract`, `ModelAdmission`, `BasalRuntime`, `ModelPreparation`)
   and the `decisions` executable, hooks, a `Makefile`, its own
   `licenses.yaml` and its locked generic skills.
2. Add its Buildkite pipeline on the `macos` queue, with access to the
   `device-lab` queue under the same per-device concurrency groups and OS locks
   as the product's device steps, and the step that tags a contract version
   when a `contract/VERSION` raise merges to `main`.
3. Qualify `swift package resolve` and `xcodebuild -resolvePackageDependencies`
   against `et/unpolar/unpolar-inference` over `entire://` under both the
   local developer environment and Xcode/Buildkite `macos` sanitized `PATH`
   ([ADR-0067](../../adr/0067-live-architecture-orchestrator-and-pre-r1-hardening.md));
   record whether `078b` must also mirror release tags read-only to the approved
   public GitHub release repository `github.com/bajor/unpolar-inference-releases`
   (or use `tools/repo fetch-engine`).
4. Enforce the source-quality and hygiene gates of section 20.8 from the first
   merge (`LINT-01` inline suppression bans, `SIZE-01`, `HYG-01`, `LIC-01`,
   native Swift Testing `@Test` `BDD-01`), including `PURE-01` on
   `DecisionContract` and `ModelAdmission`.

## Verification and evidence

Seed an inline lint suppression (`LINT-01` per ADR-0064),
a 1,001-line file, a `Date()` call in `DecisionContract` and a committed weight
file; each must fail its gate. Record the first passing build URL and the
observed `swift package resolve` / `xcodebuild -resolvePackageDependencies`
qualification result. State that
the repository depends on neither the product nor the training repository.

## Stop conditions

This task needs the owner's explicit authorization to create a repository, like task P01. Do not copy product code or contracts into it, and do not add an engine before task 067.

## Acceptance

The repository exists with a merge-authority build, its stage-I gates run from the first merge, and it can tag a contract version without any app release.
