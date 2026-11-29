---
id: "P16"
trail: P
repository: et/unpolar/unpolar
depends_on: ["P15-bdd"]
status: Planned
---
# P16. Assemble each release from component versions and changelogs

**[user requirement, 2026-11-18]** Assemble each release from all changed
components, including the training pipeline when changed. List their versions
and artifacts in one release manifest and combine their changelog entries into
the release notes.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Release payload](../../24-buildkite-automation.md#241-pipelines)
- [Versions](../../11-versioning-architecture.md)
- [Release evidence](../../22-apple-verification.md#225-release-evidence-and-acceptance)

## Dependencies

- P07: component changelogs and their format.

## Deliver

1. Define the component version rule next to the changelog format in
   `docs/architecture/11-versioning-architecture.md`, and the release step that
   moves `Unreleased` entries under the new version heading.
2. Extend `release-manifest.json` of section 24.1 to one manifest per release:
   the app and its version and build, every component in the release with its
   version, source commit and whether it changed since that app's previous
   release, and every artifact with its SHA-256. The manifest also records the
   DecisionKit tag and model import contract `VERSION` and the sites tag the
   release was built against, and the source of each bundled model artifact:
   the training-repository tag that produced a derived artifact such as
   `pico-t`, or the upstream repository, revision and digest of a model used as
   published, such as stock pico
   ([ADR-0036](../../adr/0036-separate-training-repository.md),
   [ADR-0037](../../adr/0037-inference-repository.md),
   [ADR-0038](../../adr/0038-site-plugins-repository.md)).
3. Add `tools/repo release-manifest` and `tools/repo release-notes`. Notes
   combine the new entries of the changed components, grouped by component.
   The same inputs give byte-identical output.
4. Task P17's delivery pipelines call both commands; they build nothing.

## Verification and evidence

Use fixtures: three components with two changed; a second release in which one
component did not change; an artifact without a digest; an artifact whose
pinned tag, contract version or model artifact source is missing.

## Stop conditions

Do not invent version numbers outside the documented rule or edit released
changelog sections to make notes fit.

## Acceptance

- The manifest lists all three fixture components with versions and marks
  exactly the two changed ones; the notes hold exactly their new entries.
- In the second release the unchanged component keeps its version and adds no
  notes.
- A missing artifact digest fails, and two runs on the same inputs give
  identical files.
- An artifact without its contract version or producing tag fails.
