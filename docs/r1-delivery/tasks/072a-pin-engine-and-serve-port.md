---
id: "072a"
trail: I
repository: et/unpolar/unpolar
depends_on: ["050-bdd", "072-bdd"]
status: Planned
---
# 072a. Pin the engine and serve decisions through the port

**[design choice]** The app plugs the engine in by one protected pin and one adapter, prepares models in the containing app, and maps in the handler only what its own build prepared.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Release scope](../../25-roadmap.md#254-releases-after-bootstrap), [ADR-0034](../../adr/0034-inference-ships-in-r1.md) and [ADR-0037](../../adr/0037-inference-repository.md)
- [Shared design](../../30-inference-placement.md#302-shared-design) and [lifecycle and recovery](../../30-inference-placement.md#306-lifecycle-fallback-and-recovery)
- [Allowed dependencies](../../05-monorepo.md#56-allowed-dependencies)
- [Memory ledger](../../29-device-performance.md#294-memory-ledger-and-weight-mapping)

## Deliver

1. Pin `DecisionKit` to a tag of the inference repository in
   `Package.resolved`, add `tools/repo check-pins`, and make
   `check-models` and `check-artifact` run the pinned `decisions check` on
   every bundled default. Add the `decision-engine` entries to
   `perf/memory-ledger.yaml` so PERF-03 adds the pinned engine peak.
2. In `model-management`, provide `content-filtering`'s `InferencePort`
   exactly as [section 7](../../07-module-catalog-contracts.md#important-boundaries)
   defines it, `InferenceRequest(items, siteId, domain, filterRevision,
   profile, artifactSet, contextRevision) -> ItemDecision[]`, over the pinned
   `DecisionEngine` on one serial executor in the handler, so the site, the
   profile, the artifact identity and the context revision reach inference
   explicitly and only the active filter of the request's domain is asked, up to three questions per
   item on iPhone and iPad and up to nine on the Mac
   ([ADR-0045](../../adr/0045-one-filter-per-domain.md),
   [ADR-0066](../../adr/0066-three-ios-nine-macos-questions.md)),
   and key
   the probability cache by item digest, question digest (the question and
   the answer texts in their order) and model tuple hash, never the cover
   decision. Follow the handler rules of
   [active-tab scheduling](../../30-inference-placement.md#active-tab-scheduling):
   skip items of an earlier activation token and answer cached items
   without the executor. Keep the cache as one least-recently-used list
   bounded by the user's number of entries and by 2.0 MB; answer cached
   and older-token items on arrival, check each item's deadline and the
   window before its decode, answer `Window` messages at once, and return
   `deferred` the items a further decode would make late ([section 29.9.1](../../29-device-performance.md#2991-per-post-wait-deadline-window-and-decision-cache), [ADR-0057](../../adr/0057-five-seconds-per-post.md)).
3. Prepare in the containing app at launch through `ModelPreparation`, writing
   to the App Group container; in the handler compare the stamp with the
   build's constants before mapping, and on `NeedsPreparation` map nothing,
   dim nothing and show the status that asks the user to open the app.

## Verification and evidence

DEP-01 fails an import of DecisionKit from any module but `model-management`, and an import of `BasalRuntime` from its `Domain`. MODEL-08's product fixture: a pin at an untagged revision fails. MODEL-03's update journey in SMK-01 installs build N, prepares, installs build N+1 without launching the app, sees pages unchanged and the status ask to open the app, then resumes after a launch. PERF-06 counts prompts and re-classifications per fixture.

## Stop conditions

Do not copy, vendor or reimplement an engine, a format-2 rule or a contract check here, and do not move the pin in the same change as a feature. The handler never prepares an artifact itself: the first load of a session cost 4.9 s **[measured, M-2026-11-11]**.

## Acceptance

The app runs inference only through the pinned engine, the pin is protected and checked, and the handler maps only artifacts its own build prepared.
