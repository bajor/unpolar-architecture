---
id: "071a"
trail: I
repository: et/unpolar/unpolar
depends_on: ["071", "078b", "022"]
status: Planned
---
# 071a. Fetch, verify and bundle platform default models (MODEL-02)

**[design choice]** Model weights never enter git (HYG-01) and are never
duplicated between the app, the extension and the App Group container
(ADR-0064 decision 11). One build-time fetch command and one embedded read-only
resource framework supply the exact platform default to both processes.

## Read first

- [Agent protocol](../agent-protocol.md)
- [ADR-0064](../../adr/0064-architecture-review-hardening.md) (decision 11)
- [Shared design and preparation](../../30-inference-placement.md#302-shared-design)
- [MODEL-01, MODEL-02 and HYG-01](../../20-enforcement.md#203-gate-catalog)
- [Artifact fetch in CI](../../24-buildkite-automation.md#246-settings)

## Deliver

1. Publish the verified R1 `pico-t` artifact produced in task 071 (plus its
   manifest, trimmed tokenizer and derivation record) at an immutable
   digest-pinned location (for example a release asset of `unpolar-inference`
   or project storage under the `licenses.yaml` register), and record its
   immutable URL and SHA-256 alongside stock `basal-omni-pico-Q8_0` in
   `perf/bundled-models.lock.json` (protected path under POL-01).
2. Implement `tools/repo fetch-artifact` (with local developer and Buildkite
   cache reuse) that downloads each pinned platform default from task `071`'s
   immutable `https://` host, verifies its SHA-256 digest and license register
   entry (`LIC-01`, noting stock `DecisionKit` + bundled platform default
   choice fulfills `@REQ-MODEL-CHOICE` in R1). (`decisions check` wiring moves
   to task `072a` once `DecisionKit` is pinned.)
3. Package the platform's single read-only model inside an embedded
   `UnpolarBundledModel.framework` with a compiled Mach-O `BundledModelMarker`
   binary stub (never a resource-only pseudobundle): configure `Embed & Sign` on
   the containing `.app` **only** (`Frameworks/` on iOS/iPadOS,
   `Contents/Frameworks/` on macOS), and configure `Do Not Embed` on
   `SafariExtension.appex` with `@rpath` (`LD_RUNPATH_SEARCH_PATHS` including
   `@executable_path/../../Frameworks` on iOS/iPadOS and
   `@executable_path/../../../../Frameworks` on macOS, preventing Apple
   submission rejection `ITMS-90206`), populated strictly per target at build
   time:
   - iOS/iPadOS archive carries **only** `pico-t` (<= 600 MB cap);
   - macOS archive carries **only** `basal-omni-pico-Q8_0` (<= 900 MB cap).
   Both the containing app (`ModelPreparation`, "Try it") and the sandboxed
   `SafariExtension.appex` resolve the single read-only GGUF path via
   `Bundle(for: BundledModelMarker.self)` and `mmap` it without copying weights
   to the App Group container.
4. Implement `make model-size-built` (`MODEL-02`) and add it to the Buildkite
   PR and release steps: inspect the built `.app` and `.appex` archives, fail
   if any target embeds the wrong platform's model, duplicates weights, nests a
   framework inside `.appex/Frameworks` (`ITMS-90206` guard), or exceeds the
   profile cap (600 MB iOS, 900 MB macOS).

## Verification and evidence

Native Swift Testing / shell checks (`@task-071a`, `@REQ-MODEL-ATOMIC`,
`@REQ-COMMERCIAL-USE`, `@REQ-DEVICE-FLOOR`, `@REQ-MODEL-CHOICE`, `MODEL-01`,
`MODEL-02`, `HYG-01`):
- `tools/repo fetch-artifact` fails on a tampered SHA-256 or unapproved model.
- `make model-size-built` passes on real iOS and macOS builds and fails when a
  seeded second copy or >600 MB / >900 MB file is placed in the bundle.
- On physical `floor-mobile` and `floor-mac`, both the containing app and the
  sandboxed `SafariWebExtensionHandler` open and `mmap` the exact same
  read-only GGUF from `UnpolarBundledModel.framework` with zero bytes copied
  into the App Group container.

## Stop conditions

Never commit GGUF weights to git (HYG-01). Never bundle both `pico` and
`pico-t` in one platform archive, and never copy bundled weights into the App
Group container.

## Acceptance

Every local and Buildkite build fetches digest-verified defaults reproducibly,
packages one read-only copy accessible to both `.app` and `.appex` under the
App Sandbox, and enforces MODEL-02 on built archives.
