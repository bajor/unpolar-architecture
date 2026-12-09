---
id: "008"
trail: B
repository: et/unpolar/unpolar
depends_on: ["005-bdd"]
status: Planned
---
# 008. Implement registry ownership and R1 scope

**[design choice]** Make the live registry describe real source, not future modules.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Registry](../../05-monorepo.md#54-module-registry)
- [Colocation](../../04-component-architecture.md#mechanical-colocation-enforcement)
- [OWN-01 and REL-01](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. Extend task P02's `modules.yaml` and OWN-01 check. Keep protected
   `target_release: R1`, root-set ownership and only existing module paths and
   languages. Do not copy the full-R2 registry verbatim. Record product tier
   independently of release: REL-01 must reject collection/capture sync,
   export and training workflows in every free build, including R2
   (REQ-PREMIUM-DATA-TRAINING, ADR-0058).
2. Validate schema, stable IDs, unique ownership, path traversal, case aliases and
   symlink escapes. Include tools and documentation in the ownership policy.
3. Permit only implemented requirement portions and actual imports. Reject unknown
   IDs/dependencies, an R1 edge to `training-export` ([ADR-0043](../../adr/0043-icloud-sync-ships-in-r1.md)), any
   R1 `device-sync` or CloudKit dependency or iCloud entitlement ([ADR-0063](../../adr/0063-icloud-syncs-only-collected-data.md)) and any
   training module, which belongs to `et/unpolar/unpolar-training`
   ([ADR-0036](../../adr/0036-separate-training-repository.md)). Record the
   requirement portions that repository delivers, with the commit it pins,
   instead of claiming them here (TRACE-01).
4. Implement OSS-01's `tools/repo check-open-source`: require Apache-2.0 and reject
   private Premium repository/credential references in modules, locks and pipelines.

## Verification and evidence

Introduce the ownership/release checks through `make check-fast`. Use focused
fixtures for overlapping roots, unowned source, invalid paths and a forbidden
future dependency. Keep one passing minimal registry as a positive control.
Seed a wrong license and private repository reference; both fail OSS-01. Run
OSS-01 against task 018's existing app targets as well.

## Stop conditions

Unclear ownership is not permission to add a generic shared directory. Missing
schema semantics return to task 001 rather than an allow-all fallback.

## Acceptance

Each tracked path has one owner and the registry cannot admit a later-release
dependency into the R1 product closure unnoticed.
