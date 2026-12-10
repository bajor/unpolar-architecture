---
id: "008-bdd"
trail: B
repository: et/unpolar/unpolar
depends_on: []
verifies: "008"
status: Merged
merged_into: "008"
---
# 008-bdd. Gherkin scenarios for 008: Registry and R1 scope

**[inline behavioral spec, 2026-12-10 UTC]** Merged into card `008` per [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 16). Implement the `B*`/`A*` scenarios below directly as native Swift Testing (`@Test`), Vitest or XCUITest tests inside card `008`'s PR rather than as a separate blocking `-bdd` PR.

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [008](008-registry-and-release-scope.md) gives each tracked path
one owner and lets no later-release dependency into the R1 closure
unnoticed, under the [follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 008](008-registry-and-release-scope.md) and the sources its Read
  first lists

## Behavior scenarios

Every scenario carries `@task-008`; B5 also carries `@REQ-OPEN-SOURCE`. B1
to B4 and B6 run the registry checks of `make check-fast` on small fixture
registries.

- **B1.** Given a registry whose module paths overlap, and another with a
  source file no module owns, when OWN-01 runs, then each fails naming the
  file and the modules or the missing owner.
- **B2.** Given a path that leaves the repository, a path that differs from
  another only by case, and a symlink that escapes its module, when the
  registry check runs, then each fails naming the path and the rule.
- **B3.** Given an R1 module that depends on `training-export`, and a
  registry that declares a training module, when the registry check runs,
  then each fails naming the forbidden entry, and the same R1 module
  depending on Premium `device-sync` also fails (REL-01,
  [ADR-0059](../../adr/0059-r2-capture-sync-and-free-model-import.md)).
- **B4.** Given an unknown requirement ID, and a dependency on a module ID
  that does not exist, when the registry check runs, then each fails naming
  the ID.
- **B5.** Given a fixture with a license other than Apache-2.0, and another
  with a private Premium repository reference in a lock file, when
  `tools/repo check-open-source` runs, then OSS-01 fails naming the file; on
  the repository itself, including task 018's app targets, it passes.
- **B6.** Given the minimal valid registry, when the registry check runs,
  then it passes.

## Architecture scenarios

- **A1.** Given the registry, when its modules' `requirements` are compared
  with the portions the release matrix assigns to the training repository,
  then no module here lists one of them.
- **A2.** Given a diff that lowers `target_release` or edits a module's
  `requirements`, when the protected-path policy check runs on it, then it
  reports the field, so the build waits for a maintainer (POL-01).
- **A3.** Given a file under `tools/repo/` and one under `docs/architecture/`,
  when OWN-01 runs, then the first belongs to the `root` set and the second
  to the `docs` module.

## Seeded deviations

On disposable branches:

- Treat a case alias as a distinct path: B2 fails.
- Allow an R1 edge to `training-export`: B3 fails.
- Allow an R1 edge to Premium `device-sync`: B3 fails.
- Accept a license other than Apache-2.0: B5 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B6, A1 to A3 and the deviations above.
