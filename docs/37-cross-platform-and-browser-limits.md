---
type: Specification
status: Withdrawn
---
# 37. Cross-Platform Chrome and Firefox Limits and Native Builds (Withdrawn)

**Withdrawn on 2027-01-01 UTC by
[ADR-0101](adr/0101-post-r1-performance-research-r2-and-decision-driven-r3.md).**
All non-Apple product platforms (`Windows`, `Linux` product builds, `Android`,
`Chrome`, `Firefox`), former Release R4 (`R4-01`..`R4-08`), requirements
`REQ-CROSS-PLATFORM-LIMITS`, `REQ-PLATFORM-FLOOR`,
`REQ-MULTI-BROWSER-EXTENSION`, and gate `PLAT-01` are withdrawn.

`unpolar` targets **iOS/iPadOS and macOS Safari only**. Linux (`homelab` /
`linux-opt-host`) remains active strictly as a development, testing, CI, and
tooling host ([ADR-0100](adr/0100-mac-free-rust-and-rex-linux-offload.md)).

<a id="373-firefox-on-android-companion-app-loopback-security-and-store-limits"></a>

Historical ADRs ([ADR-0089](adr/0089-r3-cross-platform-browser-limits-and-builds-and-release-shift.md),
[ADR-0093](adr/0093-r3-add-firefox-desktop-and-android-companion.md),
[ADR-0095](adr/0095-swap-r3-r4-apple-first-opt-rulesets-and-device-reachability.md))
remain archived unchanged as historical records.
