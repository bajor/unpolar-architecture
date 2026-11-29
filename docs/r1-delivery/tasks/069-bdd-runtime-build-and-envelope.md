---
id: "069-bdd"
trail: I
repository: et/unpolar/unpolar-inference
depends_on: ["069"]
verifies: "069"
status: Planned
---
# 069-bdd. Gherkin scenarios for 069: Runtime build and envelope

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [069](069-runtime-build-and-envelope.md) links a Metal-free
llama.cpp build whose digest the envelope names, and that PERF-08 refuses
every setting and build outside the envelope, under the
[follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 069](069-runtime-build-and-envelope.md) and the sources its Read
  first lists

## Behavior scenarios

Every scenario carries `@task-069`; B1 to B4 also carry `@REQ-EFFICIENCY`.

- **B1.** Given the built runtime for iOS and for macOS, when it starts,
  then it reports its registered backends, and none is a GPU backend.
- **B2.** Given envelopes with `load_mode` other than mmap,
  `use_extra_bufts` on, `n_rs_seq` other than 0 or `n_outputs_max` below
  `n_seq_max`, one per fixture, when `RuntimeSettings` are built from each,
  then each is refused (PERF-08).
- **B3.** Given a request for more than one sequence in one `llama_decode`,
  and a shape or thread count outside the envelope, when settings are built,
  then each is refused.
- **B4.** Given a linked runtime binary whose digest differs from the one
  `contract/profiles.yaml` records, when PERF-08 runs, then it fails.
- **B5.** Given a valid envelope, when `RuntimeSettings` are built for each
  profile, then every setting equals the envelope's value.

## Architecture scenarios

- **A1.** Given `contract/profiles.yaml` at the commit under test, when its
  build entry is read, then it names the pinned llama.cpp tag and, beside it,
  the digest of the binary the build produced.
- **A2.** Given the iOS and the macOS builds, when the linked binaries'
  dependencies are listed, then neither links Metal
  ([ADR-0037](../../adr/0037-inference-repository.md) decision 2).

## Seeded deviations

On disposable branches:

- Register the Metal backend in the macOS build: B1 fails.
- Accept `n_outputs_max` below `n_seq_max`: B2 fails.
- Skip the binary digest comparison: B4 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B5, A1, A2 and the deviations above.
