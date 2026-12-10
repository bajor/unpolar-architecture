---
id: "063-bdd"
trail: H
repository: et/unpolar/unpolar
depends_on: []
verifies: "063"
status: Merged
merged_into: "063"
---
# 063-bdd. Gherkin scenarios for 063: R1 release-scope validation

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `063` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` scenarios below directly as native Swift Testing (`@Test`), Vitest or XCUITest tests inside card `063`'s PR rather than as a separate blocking `-bdd` PR.

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
release validation the merged task [063](063-sealed-release-pipeline.md)
added is bound to one immutable R1 payload, and rejects a mismatched,
incomplete or out-of-scope candidate before publication is authorized,
under the [follow-up protocol](../bdd-follow-ups.md). Signing access through
task 017a's isolated release worker is a precondition; without it the
follow-up is blocked.

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 063](063-sealed-release-pipeline.md) and the sources its Read first
  lists
- [Release payload](../../24-buildkite-automation.md#241-pipelines)

## Behavior scenarios

Every scenario carries `@task-063`.

- **B1.** Given a payload whose `target_release` differs from the
  registry's, and separately one whose value differs from `UNPOLAR_RELEASE`,
  when `make release-verify` runs on each, then it fails naming both values.
- **B2.** Given a device result that names another payload's digest, when
  `perf-summary` runs, then it fails naming the result.
- **B3.** Given a registry shortened so that a mandatory R1 capability has
  no module, and separately a catalog or sealed extension missing `x` or
  `instagram`, when release validation runs, then it fails naming the missing
  R1 case or plugin instead of selecting no work.
- **B4.** Given a payload that holds a `feedback-collection`,
  `training-export`, `device-sync`, training or Premium dependency, a CloudKit
  framework or an iCloud entitlement, any `optional_host_permissions` entry in
  the extension manifest, or a model asset other than the platform's scheduled
  prebuilt default, when `tools/repo check-release` inspects it, then it fails
  naming the module, entitlement, manifest key or asset, while the decision
  runtime and the prebuilt defaults pass (REL-01, SITE-01,
  [ADR-0055](../../adr/0055-inference-only-until-dss-2027.md),
  [ADR-0063](../../adr/0063-icloud-syncs-only-collected-data.md),
  [ADR-0064](../../adr/0064-architecture-review-hardening.md)).
- **B5.** Given the sealed payload, and a copy with a fixture host added to
  its manifest, when task 020a's fixture-host and resource exclusion runs on
  both, then the payload passes and the copy fails naming the host.

## Architecture scenarios

- **A1.** Given the repository's `.buildkite/` pipeline files, when they are
  listed, then R1 release validation runs inside task P17's
  `unpolar-ios-delivery` and `unpolar-macos-delivery` pipelines, and no
  second release pipeline or upload route exists.
- **A2.** Given the sealed payload's dependencies and build inputs, when
  FREE-01 and OSS-01 run on them, then they find no StoreKit or Premium API,
  no private Premium reference and no input from the training repository
  (REQ-FREE, REQ-OPEN-SOURCE).
- **A3.** Given PERF-09's release cases run against the sealed candidate,
  when their results are checked, then every result names the sealed
  payload's digest, and a result from task 020a's test build is rejected
  (`@device`, `@release`).

## Seeded deviations

On disposable branches:

- Let `perf-summary` accept a result with another digest: B2 fails.
- Let release validation pass when a module is missing: B3 fails.
- Let `tools/repo check-release` ignore training dependencies: B4 fails.
- Let `tools/repo check-release` accept `feedback-collection`, `device-sync`,
  an iCloud entitlement or `optional_host_permissions`: B4 fails.
- Skip the fixture-host exclusion for the sealed payload: B5 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B5, A1 to A3 and the deviations above. The check that a later step fetches
only the sealed payload is P17-bdd B1's, which the handoff cites.
