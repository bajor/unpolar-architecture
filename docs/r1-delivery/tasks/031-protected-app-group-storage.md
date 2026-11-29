---
id: "031"
trail: D
repository: et/unpolar/unpolar
depends_on: ["030-bdd"]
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

1. Place sensitive stores in the shared App Group on every platform. Apply the
   specified protection/backup exclusion to files, directories, journals, sidecars
   and any temporary path the selected storage mechanism actually uses.
2. Define typed unavailable/locked/error outcomes. Do not fall back to app-private,
   caches, logs or a less-protected location when group access fails.
3. Verify the native app and extension use the same logical store. Keep platform
   configuration at the adapter boundary and sensitive descriptions non-printable.

## Verification and evidence

Inspect real file locations, flags and protection classes on iOS/iPadOS and macOS.
Exercise a locked/unavailable-data boundary and reopened store. Check side files
and diagnostics, not just a mocked setter invocation or the primary database.

## Stop conditions

Do not claim iOS protection semantics on Mac or enforce FileVault through an app
setting. Missing group/backup semantics require platform qualification.

## Acceptance

All observed sensitive persistence uses the approved shared protected boundary and
unavailability cannot cause an insecure alternative write.
