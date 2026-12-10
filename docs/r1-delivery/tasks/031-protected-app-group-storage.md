---
id: "031"
trail: D
repository: et/unpolar/unpolar
depends_on: ["030"]
status: Planned
---
# 031. Implement protected App Group storage

**[design choice]** Protect every sensitive persistence path, not only the main file.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Sensitive-by-default rules](../../31-privacy-consent-and-legal-notices.md#sensitive-by-default)
- [Persistence policy](../../09-data-architecture.md#persistence-and-egress-policy)
- [PRIV-03](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. Place sensitive R1 revisioned files (`ConsentRecord`, `UserPreferences`,
   `FilterRevision`, `DecisionSettings`, `DeviceSiteState`, `PreparationStamp`)
   in the platform App Group (`group.app.unpolar.shared` on iOS/iPadOS;
   `$(TeamIdentifierPrefix)app.unpolar.shared` via `Info.plist` on macOS).
   Apply `isExcludedFromBackup` (Time Machine exclusion verified on macOS) and
   (on iOS/iPadOS) `NSFileProtectionComplete` to files, directories and every
   temporary staging file used by atomic rename (ADR-0064 decision 10).
2. Define typed unavailable/locked/error outcomes. Do not fall back to app-private,
   caches, logs or a less-protected location when group access fails.
3. Verify the native app and extension use the same logical store via real
   cross-process read/write tests (never relying merely on non-nil
   `containerURL(forSecurityApplicationGroupIdentifier:)` on macOS). Keep
   platform configuration at the adapter boundary and sensitive descriptions
   non-printable.

## Verification and evidence

Inspect real file locations, flags and protection classes on `floor-mobile`
and `floor-mac` (ADR-0065). Exercise a locked/unavailable-data boundary and
reopened store. Check staging temp files and diagnostics, not just a mocked
setter invocation.

## Stop conditions

Do not claim iOS protection semantics on Mac or enforce FileVault through an app
setting. Missing group/backup semantics require platform qualification.

## Acceptance

All observed sensitive persistence uses the approved shared protected boundary and
unavailability cannot cause an insecure alternative write.
