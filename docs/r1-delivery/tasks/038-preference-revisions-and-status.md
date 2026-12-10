---
id: "038"
trail: E
repository: et/unpolar/unpolar
depends_on: ["037"]
status: Planned
---
# 038. Implement preference revisions and site status

**[design choice]** Share one native state authority between app and popup.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Site settings](../../06-plugin-architecture.md#choosing-sites)
- [PreferencesTransition and SiteStatus](../../07-module-catalog-contracts.md#important-boundaries)
- [R1 delivery contract](001-r1-delivery-contract.md)

## Deliver

1. Implement pure global/per-site commands with expected revisions, catalog-derived
   IDs, the on-by-default rule (a site without a stored choice is on), `AdoptCatalog`
   and explicit conflicts ([ADR-0041](../../adr/0041-sites-on-by-default.md)).
   The collection choice and its `SetCollection` command wait for collection
   ([ADR-0055](../../adr/0055-inference-only-until-dss-2027.md)).
   Persist through the protected store.
2. Compute status from current consent, activation choices, available Safari access
   information and plugin health.
   Preserve unknown future IDs as inactive.
3. Report `SiteStatus` including `Paused(needsPreparation)` and
   `ModelUnavailable(reason)` from [section 7](../../07-module-catalog-contracts.md#important-boundaries)
   and [section 30.6](../../30-inference-placement.md#306-lifecycle-fallback-and-recovery)
   so a missing preparation stamp or governor pause is surfaced truthfully.

## Verification and evidence

Generate catalog additions/removals, superseded documents, unknown IDs and
concurrent commands. Show every new site starts on, a stored off survives every
catalog change and moves to a superseding bundled plugin, and stale revisions
cannot overwrite newer choices.
Verify status precedence against the approved native contract, including unknown access.

## Stop conditions

Do not use wall-clock last-write-wins or a second browser preference store.
Unspecified defaults return to task 001.

## Acceptance

One revisioned state determines R1 filtering activation and `SiteStatus`
(including `Paused(needsPreparation)` and `ModelUnavailable`) consistently for
both UIs, with explicit stale-write handling, every site on by default and no
lost explicit off.
