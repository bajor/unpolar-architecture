---
id: "012"
trail: B
repository: et/unpolar/unpolar
depends_on: ["009", "010", "011", "P15"]
status: Planned
---
# 012. Generate release-aware Buildkite checks

**[design choice]** Generate only current checks while preserving final R1 coverage.

## Read first

- [Agent protocol](../agent-protocol.md#bootstrap-without-false-passes)
- [Pipeline selection](../../24-buildkite-automation.md#242-how-selection-works)
- [Gate scope](../../20-enforcement.md#203-gate-catalog)

## Deliver

1. Implement step generation from the live registry, affected closure and approved
   applicability cases. Labels identify the gates actually executed.
   Extend task P01's already-connected pipeline; keep its unconditional validation,
   POL-01/PKG-01 block and task P15's evidence steps active while adding
   generated module jobs.
2. Run current repository checks unconditionally as specified (`make check-fast-portable`,
   `make check-fast-swift` with Swift/Apple `if_changed`, `make check-all-portable`,
   and `make check-all-macos` targets); introduce target jobs (`make module-check`
   with `artifact_paths: "build/results/<module>/**/*"` on all test-emitting
   module groups, `tools/repo policy-gate`, fan-in `check-behavioral-evidence`
   running `tools/repo download-behavioral-artifacts` (failing loudly on real
   artifact download errors and requiring `build/smoke/**/*` whenever
   `apple-platform` (`platform-apple-{shared,ios,macos}` modules) ran for the commit) + `tools/repo check-behavioral-coverage
   --verify-results` on exact `BUILDKITE_COMMIT`, and host PR `DEC-01`)
   when real target/check implementations exist, and
   provision the scheduled `.buildkite/nightly.yml` (`unpolar-nightly`) pipeline
   shell that tasks 025 and P11/061b plug `MUT-01`, `FORM-01` and `STYLE-01`
   into. Do not copy R2 Premium steps.
3. Fail stale generated files, missing applicable stage-B checks and attempts to
   lower protected scope with `UNPOLAR_RELEASE`. Final release validation must
   reject an incomplete R1 even if missing modules would otherwise select no work.

## Verification and evidence

Validate every changed pipeline with the official schema validator. Seed stale
steps, missing gate selection and a scope mismatch; compare local/CI closures.
Record a real foundation build without labeling it a complete R1 release pass.

## Stop conditions

An empty suite, success stub or disabled required job is not bootstrap staging.
Resolve a selection-policy ambiguity in task 001's authoritative rule first.

## Acceptance

Generated CI and local validation agree, cannot silently omit current checks,
and do not pull future export or training work into R1.
