---
type: ADR
status: Proposed
supersedes: "0023 (device coverage only)"
---
# ADR-0026: Run only on devices at or above the tested floor

## Context

[ADR-0023](0023-device-coverage-and-model-caps.md) let every device the
deployment target supports install and run unpolar. On 2026-11-11 the product
owner reversed that: unpolar ships only for devices that match the tested
devices (iPhone Air, iPad Air M3, MacBook Air M4) or are stronger, because
weaker hardware is untested and may not work. Broader support may come later,
once that hardware can be tested.

App Store facts that limit how this can be enforced:

- **[verified 2026-11-11]** Apple's
  [`UIRequiredDeviceCapabilities`](https://developer.apple.com/documentation/bundleresources/information-property-list/uirequireddevicecapabilities)
  list has two performance keys: `iphone-ipad-minimum-performance-a12` and
  `iphone-performance-gaming-tier` ("equivalent to the iPhone 15 Pro and iPhone
  15 Pro Max"). There is no memory key and no iPad M3 or iPhone Air level. "For
  app updates, you can only maintain or relax capability requirements."
- **[verified, Apple forum]** How the gaming tier treats iPads is not
  documented; an Apple DTS engineer wrote that the performance tiers "relate to
  the GPU" ([thread 795707](https://developer.apple.com/forums/thread/795707)).
- **[verified, secondary]** Since 2026-09-01 the Mac App Store accepts
  arm64-only updates for apps that require macOS 13 or later
  ([9to5Mac](https://9to5mac.com/2026/09/01/apple-tells-mac-app-store-developers-they-can-now-drop-intel-support/)).

So the store can exclude Intel Macs and pre-iPhone 15 Pro iPhones, but not
iPhone 17, iPad Air M2, iPad mini (A17 Pro) or MacBook Air M1 to M3.

## Decision

**[design choice]** Three layers, defined once in
[section 29.5](../29-device-performance.md#295-device-floor):

1. **In-app check (authoritative).** A pure `DeviceFloor` decision classifies
   the device from its model identifier (Mac: chip name) and physical memory
   against `device_floor` in `perf/budgets.yaml`. Below the floor, the
   extension handler never loads a model, pages stay unfiltered, and the app
   says the device is not supported yet. No purchase is offered there.
2. **Store settings (fewer below-floor installs).** macOS ships arm64-only.
   iOS and iPadOS add `iphone-performance-gaming-tier` only if App Store
   Connect's device list for an uploaded build still includes iPad Air M3 and
   later; otherwise no performance key. This is decided before the first
   submission because the key can be relaxed later but never added.
3. **Release check.** The archive's capability keys and macOS architectures
   equal `device_floor.store` exactly.

The caps, envelope and model profiles of ADR-0023 are unchanged.

## Consequences

- Models are sized for the floor devices only; there is no weaker-device
  degradation path and no informational device rows.
- Some below-floor devices can install the app and then see the unsupported
  screen. **[assumption]** App Review accepts this when the App Store
  description lists the supported devices; to be checked with the first
  TestFlight external review. A paid upfront price would lead to refunds, so
  pricing is a product decision.
- Adding a device class later needs that device in the lab, a
  `handler-limit-probe` and `device-perf` run, and a protected change to
  `device_floor`, which can be shipped as an app update.

## Verification

Gate DEV-01 in [section 20](../20-enforcement.md): `DeviceFloor` unit tests
with fixture devices, and release verification of the archive
([section 22.5](../22-apple-verification.md#225-release-evidence-and-acceptance)).
