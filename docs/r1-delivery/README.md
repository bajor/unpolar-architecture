# R1 delivery backlog

**[design choice, 2026-11-17 UTC]** This is an executable planning backlog,
not evidence of completed work or authorization to create the product repository,
change account settings, merge, archive a repository or submit an app.
All 69 tasks are planned. The source reviewed when drafting is architecture
commit `0de279a79b9e118512fb25a0dafd426f2ec1b4e5`.

The [release matrix](../25-roadmap.md#254-releases-after-bootstrap) owns scope;
the [requirements](../02-product-business-architecture.md#stable-requirement-references)
own REQ definitions; the [gate catalog](../20-enforcement.md#203-gate-catalog)
owns enforcement. Task IDs below are work identifiers, not requirements.
Where sources disagree, complete tasks 001 to 005 before encoding a choice.
Publishing this backlog does not resolve those disagreements.

## How to execute

1. Read the [agent protocol](agent-protocol.md), then the next task file.
2. Use each file's `depends_on` field as the dependency authority. The default
   is deliberately sequential: the preceding task must be accepted and merged
   through the authorized workflow. An implementation PR being open is not enough.
3. Produce one review-sized change per task. If it exceeds a 15-minute complete
   review, split it into explicitly linked subtasks before implementation; keep
   the original ID and update downstream prerequisites. Do not compress code or
   omit tests to fit. The cards are a starting decomposition, not a PR quota.
4. Record real change URLs, exact source revisions and check results in the task
   handoff. Do not mark a task accepted from a promise, checkpoint or screenshot.
5. Do not start a later task merely to work around a blocked prerequisite.

## Trail grouping

Letters are intent groups, not already-created Entire trail numbers. Reuse an
existing trail with the same intent; otherwise create its trail when work starts.
Each implementation task becomes its own repository branch change within the
group. Use the installed Entire help for publication and authorization rules.

| Group | Intent | Tasks | Target repository |
|---|---|---|---|
| A | Make the R1 contract implementable | 001 to 005 | `et/unpolar/unpolar-architecture`, existing architecture intent |
| B | Repository and verification foundation | 006 to 016 | `et/unpolar/unpolar` after approval |
| C | Apple/Safari foundations and qualification | 017 to 026 | `et/unpolar/unpolar` |
| D | Privacy-preserving local collection core | 027 to 036 | `et/unpolar/unpolar` |
| E | Consent and site controls end to end | 037 to 043 | `et/unpolar/unpolar` |
| F | Complete X collection path | 044 to 050 | `et/unpolar/unpolar` |
| G | YouTube and collected-data interface | 051 to 056 | `et/unpolar/unpolar` |
| H | Release evidence and authorized publication | 057 to 065 | `et/unpolar/unpolar` |

If a selected generic skill or shared CI check needs a change, make a small
prerequisite PR in its canonical GitHub repository and record its URL on the
blocked task. Do not fork it locally, rewrite a vendored copy or invent a tag.
Import this folder with the architecture in task 006; its relative links are
designed to remain valid under `docs/architecture/r1-delivery/`.

## Ordered tasks

### A. Architecture prerequisites

- [001 R1 delivery contract](tasks/001-r1-delivery-contract.md)
- [002 Undo, removal and statistics](tasks/002-undo-and-removal-semantics.md)
- [003 Consent and site-state freshness](tasks/003-authoritative-state-freshness.md)
- [004 Pending OK-sample ownership](tasks/004-pending-sample-ownership.md)
- [005 Capture contract and architecture approval](tasks/005-capture-contract-approval.md)

### B. Repository foundation

- [006 Approved product skeleton](tasks/006-product-skeleton.md)
- [007 Reproducible bootstrap](tasks/007-reproducible-bootstrap.md)
- [008 Registry and R1 scope](tasks/008-registry-and-release-scope.md)
- [009 Affected-change selection](tasks/009-affected-change-selection.md)
- [010 Source-quality gates](tasks/010-source-quality-gates.md)
- [011 Hygiene and licensing](tasks/011-hygiene-and-licensing.md)
- [012 Release-aware CI planning](tasks/012-release-aware-ci.md)
- [013 Protected paths and merge safeguards](tasks/013-protected-paths-and-merge-gates.md)
- [014 Local validation hooks](tasks/014-local-validation-hooks.md)
- [015 Skills and harness safeguards](tasks/015-skills-and-harness-safeguards.md)
- [016 Requirement traceability and test inventory](tasks/016-traceability-and-test-inventory.md)

### C. Platform foundations

Suffixed IDs insert prerequisites without renumbering existing cards. The index
gives reading order; `depends_on` remains the execution authority.

- [017 Swift targets and property testing](tasks/017-swift-targets-and-properties.md)
- [017a Device-lab and signing-worker readiness](tasks/017a-device-lab-readiness.md)
- [018 App and extension skeletons](tasks/018-apple-target-skeletons.md)
- [019 TypeScript workspace](tasks/019-typescript-workspace.md)
- [020 Message contracts](tasks/020-r1-message-contracts.md)
- [020a Isolated Safari fixture access](tasks/020a-safari-fixture-route.md)
- [021 Native bridge](tasks/021-native-bridge.md)
- [022 Apple build and smoke jobs](tasks/022-apple-build-and-smoke-jobs.md)
- [023 Safari lifecycle qualification](tasks/023-safari-lifecycle-qualification.md)
- [024 First-submission eligibility](tasks/024-store-device-eligibility.md)
- [025 Mutation and formal tooling](tasks/025-mutation-and-formal-tooling.md)
- [026 Collection measurement harness](tasks/026-collection-measurement-harness.md)
- [026a Pre-publication performance comparison](tasks/026a-prepublication-performance-comparison.md)
- [026b Create and qualify the R1 performance skill](tasks/026b-r1-performance-verification-skill.md)

Performance is checked from the first runnable app in task 018 under
[section 29.8.1](../29-device-performance.md#2981-r1-pre-publication-regression-check),
not first at the release task. Cards 026a/026b extend and qualify that procedure
and its product-local skill before collection-core work proceeds.

### D. Collection core

- [027 Native redaction](tasks/027-native-redaction.md)
- [028 Standalone capture tokenizer](tasks/028-standalone-capture-tokenizer.md)
- [029 Measured capture profile](tasks/029-measured-capture-profile.md)
- [030 Transactional store selection](tasks/030-transactional-store-selection.md)
- [031 Protected App Group storage](tasks/031-protected-app-group-storage.md)
- [032 Consent state and record](tasks/032-consent-state-and-record.md)
- [033 Feedback and pair transitions](tasks/033-feedback-and-pair-transitions.md)
- [034 Durable capture transaction](tasks/034-durable-capture-transaction.md)
- [035 Replay and concurrent recovery](tasks/035-replay-and-concurrent-recovery.md)
- [036 Atomic undo and removal](tasks/036-atomic-undo-and-removal.md)

### E. Controls

- [037 Site catalog generation](tasks/037-site-catalog-generation.md)
- [038 Preference revisions and status](tasks/038-preference-revisions-and-status.md)
- [039 Extension popup](tasks/039-extension-popup.md)
- [040 App site settings](tasks/040-app-site-settings.md)
- [041 Agreement and withdrawal UI](tasks/041-agreement-and-withdrawal-ui.md)
- [042 Page activation and refresh](tasks/042-page-activation-and-refresh.md)
- [043 Native write authorization](tasks/043-native-write-authorization.md)

### F. X

- [044 Bounded observation](tasks/044-bounded-browser-observation.md)
- [045 X extraction and identity](tasks/045-x-extraction-and-identity.md)
- [046 Minus and undo controls](tasks/046-minus-and-undo-controls.md)
- [047 OK-sample candidate pool](tasks/047-ok-sample-candidate-pool.md)
- [048 Pending-sample completion](tasks/048-pending-sample-completion.md)
- [049 X vertical journey](tasks/049-x-vertical-journey.md)
- [050 X failure behavior](tasks/050-x-lifecycle-failures.md)

### G. YouTube and data UI

- [051 YouTube titles](tasks/051-youtube-titles.md)
- [052 YouTube comments](tasks/052-youtube-comments.md)
- [053 YouTube and site isolation](tasks/053-youtube-and-site-isolation.md)
- [054 Collected-row list](tasks/054-collected-row-list.md)
- [055 Removal UI](tasks/055-removal-ui.md)
- [056 Local statistics](tasks/056-local-statistics.md)

### H. Release

- [057 Storage and privacy audit](tasks/057-storage-and-privacy-audit.md)
- [058 Update and migration recovery](tasks/058-update-and-migration-recovery.md)
- [059 Collection performance qualification](tasks/059-collection-performance-qualification.md)
- [060 Accessibility and compatibility](tasks/060-accessibility-and-compatibility.md)
- [061 User guide and verification runbook](tasks/061-user-guide-and-runbook.md)
- [062 Legal and store declarations](tasks/062-legal-and-store-declarations.md)
- [063 Sealed release pipeline](tasks/063-sealed-release-pipeline.md)
- [064 Exact-candidate review](tasks/064-exact-candidate-review.md)
- [065 Authorized release](tasks/065-authorized-release.md)

## R1 completion

Use the authoritative [R1 scope](../25-roadmap.md#254-releases-after-bootstrap)
and its [applicable gates](../20-enforcement.md#203-gate-catalog), not a second
definition here. Tasks 064 and 065 distinguish a verified candidate from an
actually authorized and completed release. Missing hardware, unresolved R1
behavior, unavailable mandatory checks or missing owner approval leave the
relevant task blocked. R2/R3 findings do not become R1 work by proximity.
