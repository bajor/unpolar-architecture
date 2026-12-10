---
id: "066c"
trail: I
repository: et/unpolar/unpolar-inference
depends_on: ["P00b"]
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

1. Populate existing `et/unpolar/unpolar-inference` (`visibility: public`,
   created 2026-12-10 — preserve existing repository/remotes) with Apache-2.0,
   its `AGENTS.md` and `CLAUDE.md`, a `Package.swift` with the empty `DecisionKit`
   targets (`DecisionContract`, `ModelAdmission`, `BasalRuntime`,
   `ModelPreparation`), the `decisions` executable and an empty `bench/`
   target skeleton (ready for `066d`/`066g`/`078`), untracked `.git/hooks/`
   wrappers (`pre-commit` / `pre-push`, installing into `pre-push.pre-entire`
   when Entire's `# Entire CLI hooks` shim is present and guarding
   `entire hooks git pre-push "$1"` with `[ -z "${ENTIRE_CHAINING_PRE_PUSH:-}" ]`
   so hooks never execute twice and `core.hooksPath` is never set to `.githooks`), a
   `Makefile` with `skills-sync REF=<commit>` (accepting the canonical
   `github.com/bajor/skills` -> `bajor/agents` GitHub redirect without failing
   remote checks on the alias), `check-skills` (`SKL-01`),
   `check-fast`, and `check`, its own `licenses.yaml`, and initial
   `skills.lock.json` locking the generic skills already published on
   `github.com/bajor/skills` `main` (including `create-verification-skill`,
   `maintain-verification-skill`, `test-unit-review`, and `tdd`;
   `simplicity-and-reuse` and Apple skills are locked in `066l` after
   `P00`/`P00a` land) plus `SKL-02` / `POL-01` protection for `skills.lock.json`
   and `.agents/skills/**`.
2. Configure its initial Buildkite pipeline on the existing `unpolar-inference`
   pipeline (`https://buildkite.com/bajor/unpolar-inference`, `provider: entire`,
   `Default cluster`, created 2026-12-10), targeting concrete `Default cluster`
   hosted queue keys (`macos-26-medium`) for hosted macOS steps (and `device-lab`
   `floor-mac` once `078`/`078a` add Metal `decisions check`), including
   the step that tags a contract version when a `contract/VERSION` raise merges
   to `main` (tasks `078`/`078a` wire the self-hosted `device-lab` queue and
   per-device concurrency locks after `017a`/`017b`).
3. Initialize the public HTTPS release mirror
   `github.com/bajor/unpolar-inference-releases` from the initial `main` commit
   of `et/unpolar/unpolar-inference` so both remotes share a fast-forward git
   history, and qualify `swift package resolve` and
   `xcodebuild -resolvePackageDependencies` against
   `github.com/bajor/unpolar-inference-releases` as the **primary** SwiftPM
   source for `DecisionKit` (so OSS clones `OSS-01` and hosted `macos-26-medium`
   runners work without Entire auth; keep `et/unpolar/unpolar-inference`
   `entire://` verified for local development,
   [ADR-0067](../../adr/0067-live-architecture-orchestrator-and-pre-r1-hardening.md)),
   verify read/write `gh release` access against `github.com/bajor/unpolar-inference-releases`,
   and include a Required Reason API `PrivacyInfo.xcprivacy` resource manifest
   (`C617.1`, `35F9.1`, `NSPrivacyTracking = false`) in `DecisionKit`.
4. Enforce the source-quality, skill-lock and hygiene gates of section 20.8
   from the first merge (`FMT-01`, `TYPE-01`, `LINT-01` inline suppression bans,
   `SIZE-01`, `HYG-01` via `bajor/buildkite-pipelines#v1.6.0` `--staged` / cached
   `gitleaks` from `P00b`, `LIC-01`, `SKL-01`, `SKL-02`, native Swift Testing
   `@Test` `BDD-01`), including `PURE-01` on `DecisionContract` and
   `ModelAdmission`.

## Verification and evidence

Seed an inline lint suppression (`LINT-01` per ADR-0064),
a 1,001-line file, a `Date()` call in `DecisionContract` and a committed weight
file; each must fail its gate. Record the first passing build URL and the
observed `swift package resolve` / `xcodebuild -resolvePackageDependencies`
qualification result. State that
the repository depends on neither the product nor the training repository.

## Stop conditions

Verify the existing `et/unpolar/unpolar-inference` repository and remotes (authorize creation only if missing, unlike R2 `066b`). Do not copy product code or contracts into it, and do not add an engine before task 067.

## Acceptance

The repository exists with a merge-authority build, its stage-I gates run from the first merge, and it can tag a contract version without any app release.
