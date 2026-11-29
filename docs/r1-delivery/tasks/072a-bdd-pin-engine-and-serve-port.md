---
id: "072a-bdd"
trail: I
repository: et/unpolar/unpolar
depends_on: ["072a"]
verifies: "072a"
status: Planned
---
# 072a-bdd. Gherkin scenarios for 072a: Pin the engine and serve the port

**[user requirement, 2026-11-29 UTC]** Show with Gherkin scenarios that the
merged task [072a](072a-pin-engine-and-serve-port.md) runs inference only
through the pinned engine, asks only the filters attached to the request's
site, and maps in the handler only what its own build prepared, under the
[follow-up protocol](../bdd-follow-ups.md).

## Read first

- [Follow-up protocol](../bdd-follow-ups.md)
- [Task 072a](072a-pin-engine-and-serve-port.md) and the sources its Read
  first lists

## Behavior scenarios

Every scenario carries `@task-072a`; B3 and B4 also carry
`@REQ-USER-FILTERS`, and B5 carries `@REQ-LOCAL-INFERENCE`.

- **B1.** Given a `Package.resolved` that pins DecisionKit at a revision
  that is not a tag, when `tools/repo check-pins` runs, then it fails naming
  the pin (MODEL-08).
- **B2.** Given each bundled default, when `check-models` and
  `check-artifact` run, then each runs the pinned `decisions check` on it
  and fails when that check fails.
- **B3.** Given a request for a site with three active attached filters and
  a fourth filter attached only to another site, when the handler serves the
  `InferencePort`, then a fake `DecisionEngine` at the pinned package's
  boundary receives exactly the three attached filters' questions per item,
  with the request's site, profile, artifact identity and context revision.
- **B4.** Given an item already decided, when the same item and question are
  requested again with the same model tuple, then the cached probability is
  returned without inference; with another tuple, then inference runs again.
- **B5.** Given build N prepared and build N+1 installed without launching
  the app, when a fixture page loads in Safari, then the page is unchanged,
  nothing is dimmed and the status asks the user to open the app; after the
  app is launched, classification resumes (SMK-01, MODEL-03).

## Architecture scenarios

- **A1.** Given an import of DecisionKit from a module other than
  `model-management`, and an import of `BasalRuntime` from its Domain, when
  DEP-01 runs, then each fails naming the import.
- **A2.** Given the product's SwiftPM graph, when it is listed, then
  llama.cpp reaches the app only through the pinned DecisionKit, and no
  product target holds llama.cpp, a format-2 rule or a contract check.
- **A3.** Given `perf/memory-ledger.yaml` with the `decision-engine`
  entries, when PERF-03 runs, then it adds the pinned engine peak, or the
  engine ledger's sum until that peak is measured, to the product's entries
  against the profile cap.
- **A4.** Given a change that moves the DecisionKit pin, when the
  protected-path policy runs on it, then the build waits for a maintainer
  ([section 20.4](../../20-enforcement.md#204-protected-paths)).

## Seeded deviations

On disposable branches:

- Ask every active filter instead of those attached to the site: B3 fails.
- Leave the model tuple hash out of the cache key: B4 fails.
- Prepare the artifact in the handler on `NeedsPreparation`: B5 fails.
- Import DecisionKit from `content-filtering`: A1 fails.

## Acceptance

The [protocol's acceptance](../bdd-follow-ups.md#acceptance) holds for B1 to
B5, A1 to A4 and the deviations above.
