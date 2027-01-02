---
id: "O06"
trail: O
repository: github.com/bajor/unpolar-inference
depends_on: ["O03", "R3-DEC-02"]
status: Deferred
week: "T10, 2027-02-08"
release: R3
---
# O06. Find which ARM instructions the iOS build may use

**Question.** Which of `dotprod`, `i8mm` and `sme` does every admitted device
have, and what does the stock build compile in today?

## Read first

- [Section 34.5](../../34-inference-optimization.md#345-leads) lead 2 and [eLLM, T21](https://github.com/bajor/open-source-inference-engines/blob/main/analyses/lucienhuangfu--ellm.md#t21-flagi-kompilacji-pod-procesor-docelowy-fat-lto-i-jeden-codegen-unit)
- REQ-DEVICE-FLOOR: iPhone 15 Pro class and later, M1 and later iPads and Macs

## Predict

Which features `floor-mobile` (iPad Air M3 / iPhone Air) and `floor-mac` report, and which an M1 device lacks.

## Deliver

1. On each floor device, and on an M1 device if one is available, the values
   of `sysctl hw.optional.arm` for each feature, recorded with the device
   model and OS build.
2. The flags the stock XCFramework was built with, read from the build log
   or the binary, and whether `ggml-cpu`'s int8 paths are in it.
3. A rule for the build: the features every admitted device has, compiled
   in; any other feature only behind a run-time check.

## Where we test (`homelab` vs Apple device)

- **`homelab` (`linux-opt-host`, `x86_64` `AVX2`/`FMA`):** build-flag validation, binary symbol/disassembly checks, and `x86_64` parity tests. `homelab` **cannot** execute ARM64 `dotprod`, `i8mm`, or `sme` kernels.
- **Apple device (`floor-mobile` / `floor-mac`):** authoritative compilation, runtime ISA selection checks across admitted Apple Silicon targets, M1/M2/M3 measurements, and adoption gate.

## Acceptance

A record with the feature table and the build rule;
when no M1 device is available, that row says so and the rule assumes the
feature is missing.
