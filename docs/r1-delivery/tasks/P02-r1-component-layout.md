---
id: "P02"
trail: P
repository: et/unpolar/unpolar
depends_on: ["P01"]
status: Planned
---
# P02. Lay out the R1 components and their owners

**[user requirement, 2026-11-18]** Lay out the R1 components according to the
architecture, so later tasks can give each one its own checks and changelog.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Layout](../../05-monorepo.md#53-layout)
- [Module registry](../../05-monorepo.md#54-module-registry)
- [Ownership and volatility](../../04-component-architecture.md#ownership-and-volatility)
- [R1 scope](../../25-roadmap.md#254-releases-after-bootstrap)

## Dependencies

- P01: the repository, `make check-fast` and the protected pipeline.

## Deliver

1. Create these component folders, each with a nested `AGENTS.md` that states
   its purpose, owned paths and governing architecture sections, from the
   `agents/unpolar/` templates where one exists. Add no source files, empty
   targets or success stubs.

   | Module ID | Path | Kind |
   |---|---|---|
   | `consent` | `features/consent/` | feature |
   | `filter-settings` | `features/filter-settings/` | feature |
   | `content-filtering` | `features/content-filtering/` (the plugin host; plugins come from `et/unpolar/unpolar-sites`) | feature |
   | `feedback-collection` | `features/feedback-collection/` | feature |
   | `platform-apple` | `platform/apple/` (files both apps share) | platform |
   | `platform-apple-ios` | `platform/apple/ios/` (iPhone and iPad app and its extension) | platform |
   | `platform-apple-macos` | `platform/apple/macos/` (Mac app and its extension) | platform |
   | `platform-web-extension` | `platform/web-extension/` | platform |
   | `shared-contracts` | `shared/contracts/` | shared |
   | `perf` | `perf/` | perf |

2. Record the iOS and macOS app split in `docs/architecture/05-monorepo.md`
   section 5.3. Later tasks give each app its own changelog, UX and visual
   verification and delivery pipeline, so each needs its own owned path.
3. There is no training module here: `local-training` owns the training
   pipeline (R3) and the one-time derivation trim that produces the iOS
   default in `et/unpolar/unpolar-training`
   ([ADR-0034](../../adr/0034-inference-ships-in-r1.md) item 4,
   [ADR-0036](../../adr/0036-separate-training-repository.md)). R1 ships no
   training or export code (REL-01, section 25.4). There is no decision
   runtime or plugin module either: the engine is
   `et/unpolar/unpolar-inference` and the site plugins are
   `et/unpolar/unpolar-sites`, both pinned later
   ([ADR-0037](../../adr/0037-inference-repository.md),
   [ADR-0038](../../adr/0038-site-plugins-repository.md)). Do not lay out
   `model-management`
   (group I) or `device-sync` (group K, [ADR-0043](../../adr/0043-icloud-sync-ships-in-r1.md)).
4. Add `modules.yaml` with protected `target_release: R1` and one entry per
   folder above, with empty `depends_on` and `requirements` until code exists.
   `docs/architecture/` stays in the `docs` module; `tools/repo/` and the other
   root files stay in the `root` set of section 5.4.
5. Implement OWN-01 in `tools/repo` and run it in `make check-fast`. Task 008
   extends this registry with schema, release-scope and OSS-01 validation.

## Verification and evidence

Run `make check-fast` on the clean layout. Seed one file outside every module
and outside the `root` set, and one path claimed by two modules; both fail with
the file and rule ID. Record the `modules.yaml` diff and the check output.

## Stop conditions

Unclear ownership is not permission to add a generic shared folder. A component
the architecture does not name needs an architecture change first.

## Acceptance

- Every folder in the table exists with its `AGENTS.md`, and `modules.yaml`
  lists exactly these modules with `target_release: R1`.
- OWN-01 fails on the two seeded cases, locally and in Buildkite, and passes on
  the clean layout.
- The platform folders contain no source code, and no folder holds training code.
