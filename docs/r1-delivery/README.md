# R1 delivery backlog

**[design choice, 2026-11-17 UTC]** This is an executable planning backlog,
not evidence of completed work or authorization to create the product repository,
change account settings, merge, archive a repository or submit an app.
All 118 active tasks are planned. Cards 006, 014, 024 and 026b are merged into
group P and remain only as redirects. The source reviewed when drafting is
architecture commit `0de279a79b9e118512fb25a0dafd426f2ec1b4e5`; group P was
added from commit `e08ce921743713c47750868bd38fe517172aa9e2`; group I was added
from commit `0d6e0f4`, when [ADR-0034](../adr/0034-inference-ships-in-r1.md)
moved inference into R1; group J was added on 2026-11-25 UTC, when
[ADR-0035](../adr/0035-imported-site-plugins.md) let the user import a site,
and cards 066a and 066b on the same day, when
[ADR-0036](../adr/0036-separate-training-repository.md) moved the training
framework into its own repository. Group I's cards were listed only in the
diagram until group J was added. On 2026-11-26 UTC cards 036a, 045a, 051a,
066c, 072a, 080a and 082a were added and others moved repository, when
[ADR-0037](../adr/0037-inference-repository.md) and
[ADR-0038](../adr/0038-site-plugins-repository.md) gave the decision engine
and the site plugins their own repositories. On 2026-11-27 UTC cards P03b,
036b, 066d and 066e added each repository's architecture-diagram
verification skill after its repository-creation card, and cards 066f and
069a added the training and inference metrics-history skills (DIAG-01,
HIST-01). Card 026c, added the same day, blocks group D until the owner
decides the redaction budget and fail-closed timeout the floor-iPhone
measurements left open, and the storage window the prompt-fit run bounds
([section 33.19](../33-r1-experiments.md#3319-the-run-of-2026-11-26)). Card
073a, added the same day, carries the per-site filter cap and its latency
metric gates (FILTER-02, PERF-10), when
[ADR-0039](../adr/0039-filters-attach-to-sites.md) scoped filters to
sites; on 2026-11-29 UTC cards 026c, 061, 072a, 073, 073a, 074, 075 and
081 changed when [ADR-0042](../adr/0042-site-filters-with-answer-choices.md)
gave each site its own ordered filters of 2 to 5 answers, and cards 061, 072a,
073, 073a, 074, 075, 079, 081 and 084 changed again the same day when
[ADR-0045](../adr/0045-one-filter-per-domain.md) replaced the per-site cap
with one filter per registrable domain. Card 010a, added on 2026-11-29 UTC, takes CMT-01 out of card 010 so
the zero-comment rule has its own pre-commit and Buildkite acceptance on the
shared `comments` check; card 011 now waits for it. Group K, cards 083 to
085, was added on 2026-11-29 UTC, when
[ADR-0043](../adr/0043-icloud-sync-ships-in-r1.md) moved iCloud sync into R1;
card 057 now waits for 085. On the same day cards 051, 051a, 052 and 053
were removed when [ADR-0044](../adr/0044-r1-bundles-only-x.md) took YouTube
out of R1; card 082a took over the cross-site isolation checks of 053.
Cards 026c and 027 changed the same day when
[ADR-0046](../adr/0046-redact-handles-and-names.md) added handles and names
to redaction: 026c now waits for the 33.18 re-run and also decides the
`redactor` entry, and 027 builds the handle and name finders.

**[user requirement, 2026-11-18 UTC]** Group P runs first. It creates the
generic simplicity and reuse skill first, then the monorepo, verification
workflow and delivery pipelines with inert apps;
the other groups then continue in their existing order. Group P encodes no R1
product behavior, so it does not wait for tasks 001 to 005. Each group P gate
applies to every trail created after the task that introduces it merges.

The [release matrix](../25-roadmap.md#254-releases-after-bootstrap) owns scope;
the [requirements](../02-product-business-architecture.md#stable-requirement-references)
own REQ definitions; the [gate catalog](../20-enforcement.md#203-gate-catalog)
owns enforcement. Task IDs below are work identifiers, not requirements.
Where sources disagree about R1 behavior, complete tasks 001 to 005 before
encoding a choice. Publishing this backlog does not resolve those disagreements.

## How to execute

1. Read the [agent protocol](agent-protocol.md), then the next task file.
2. Use each file's `depends_on` field as the dependency authority. The default
   is deliberately sequential: the preceding task must be accepted and merged
   through the authorized workflow. An implementation PR being open is not enough.
   The exceptions are the branches that start after P16 in another repository
   (036a, 066c) or with other hardware (P17); they run beside the main chain
   and join it where a card's `depends_on` names them.
   Each group P card also lists the earlier outputs it actually uses.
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
| P | Monorepo, verification workflow and delivery | P00 to P17, P03a and P03b, with 007, 017a and 018 moved here | P00 in `bajor/skills`; remaining tasks in `et/unpolar/unpolar` after authorization; P06 also needs a `bajor/skills` PR |
| A | Make the R1 contract implementable | 001 to 005 | `et/unpolar/unpolar`, in `docs/architecture/` |
| B | Repository and verification foundation | 008 to 013, with 010a, 015, 016 | `et/unpolar/unpolar` |
| C | Apple/Safari foundations and qualification | 017, 019 to 023, 025 to 026a | `et/unpolar/unpolar` |
| D | Privacy-preserving local collection core | 026c, 027 to 036 | `et/unpolar/unpolar` |
| E | Consent and site controls end to end | 036a, 036b, 037 to 043 | `et/unpolar/unpolar`; 036a and 036b in `et/unpolar/unpolar-sites` |
| F | Complete X collection path | 044 to 050, with 045a | `et/unpolar/unpolar`; 045 in `et/unpolar/unpolar-sites` |
| G | Collected-data interface | 054 to 056 | `et/unpolar/unpolar` |
| I | Local inference, user filters and model management | 066 to 079, with 066a to 066f, 069a, 072a and 073a | `et/unpolar/unpolar-inference` for 066, 066a, 066c, 066d, 067 to 070, 069a, 072 and 078; `et/unpolar/unpolar-training` for 066b, 066e, 066f and 071; `et/unpolar/unpolar` for 072a, 073, 073a, 074 to 077 and 079 |
| J | Imported sites | 080 to 082, with 080a and 082a | `et/unpolar/unpolar-sites` for 080 and 082; `et/unpolar/unpolar` for 080a, 081 and 082a |
| K | iCloud sync | 083 to 085 | `et/unpolar/unpolar` |
| H | Release evidence and authorized publication | 057 to 065 | `et/unpolar/unpolar` |

If a selected generic skill or shared CI check needs a change, make a small
prerequisite PR in its canonical GitHub repository and record its URL on the
blocked task. Do not fork it locally, rewrite a vendored copy or invent a tag.
Import this folder with the architecture in task P01; its relative links are
designed to remain valid under `docs/architecture/r1-delivery/`.

## Ordered tasks

```text
Legend: --> must merge before. Each box is one task card. (sites) and
        (inference) mark cards in et/unpolar/unpolar-sites and
        et/unpolar/unpolar-inference; 066b and 071 are in the training
        repository. Three branches start after P16 beside the main chain:
        P17, 036a and 066c.

[P00]
  |
  v
[P01]-->[P02]-->[P03]-->[P03a]-->[P04]-->[P05]-->[P06]-->[P07]-->[P08]
                                                                   |
   +---------------------------------------------------------------+
   v
[007]-->[017a]-->[018]-->[P09]-->[P10]-->[P11]-->[P12]-->[P13]
                                                           |
   +-------------------------------------------------------+
   v
[P14]-->[P15]-->[P16]-->[001] ... [005]-->[008] ... [056]
                  |                                      |
                  +-->[036a]-->[045]                     |
                  |   (sites)                            |
                  +-->[066c]-->[066] ... [072]-->[078]   |
                  |   (inference, with 066b, 071)        |
                  |       +------------------------------+
                  |       v
                  |  [072a] ... [079]-->[080a] ... [082a]
                  |                                  |
                  |       +--------------------------+
                  |       v
                  |  [083]-->[084]-->[085]
                  |                    |
                  |       +------------+
                  |       v
                  |  [057] ... [062]-->[063] ... [065]
                  |                      ^
                  +-->[P17]--------------+

Cross-branch edges, each named in the later card's depends_on: 037 waits for
036a, 045a for 045, 072a for 072, 074 for 073a, 079 for 078, 080 for 045,
080a for 080 and 082a for 082.

Not drawn: the skill cards P03b, 036b, 066d, 066e, 066f and 069a. Each
starts after the card its depends_on names (P03a, 036a, 066c, 066b, 066b
and 069) and no other card waits for one.
```

### P. Monorepo, verification workflow and delivery

Tasks P09, P10, P12 and P17 need a runnable app, the physical devices and
signing, so the toolchain (007), device-lab (017a) and app-shell (018) cards
move into this group before them. Merged duplicates: 006 into P01, 014 into
P14, 024 into P17, 026b into P09, and the skill sync of 015 into P03.
P17 is the one parallel branch: task 001 depends on P16, so a missing signing
route blocks only P17 and task 063, which depends on it.

- [P00 Simplicity and reuse verification skill](tasks/P00-simplicity-and-reuse-verification.md)
- [P01 Monorepo, architecture import and protected first merge](tasks/P01-monorepo-and-architecture-import.md)
- [P02 R1 component layout and owners](tasks/P02-r1-component-layout.md)
- [P03 Locked generic skills and discovery](tasks/P03-skill-lock-and-discovery.md)
- [P03a Verification skills cannot be changed by their own change](tasks/P03a-verification-skill-immutability.md)
- [P03b Architecture-diagram verification skill](tasks/P03b-architecture-diagram-skill.md)
- [P04 Drift skills for feature and contract components](tasks/P04-feature-drift-skills.md)
- [P05 Drift skills for platform and performance components](tasks/P05-platform-drift-skills.md)
- [P06 Root readability and complexity review](tasks/P06-readability-review-skill.md)
- [P07 Component changelogs](tasks/P07-component-changelogs.md)
- [P08 Changelog-to-scenario coverage](tasks/P08-changelog-scenario-coverage.md)
- [007 Reproducible bootstrap](tasks/007-reproducible-bootstrap.md)
- [017a Device-lab and signing-worker readiness](tasks/017a-device-lab-readiness.md)
- [018 App and extension skeletons](tasks/018-apple-target-skeletons.md)
- [P09 Device performance history](tasks/P09-device-performance-history.md)
- [P10 Per-app UX verification](tasks/P10-per-app-ux-verification.md)
- [P11 Typography tokens and visual-check](tasks/P11-typography-tokens-and-visual-check.md)
- [P12 Per-app visual review](tasks/P12-per-app-visual-review.md)
- [P13 Trail verification gate](tasks/P13-trail-verification-gate.md)
- [P14 Shared checks and hooks](tasks/P14-shared-checks-and-hooks.md)
- [P15 Buildkite evidence gates](tasks/P15-buildkite-evidence-gates.md)
- [P16 Release manifest and notes](tasks/P16-release-manifest-and-notes.md)
- [P17 iOS and macOS delivery pipelines](tasks/P17-ios-and-macos-delivery.md)

### A. Architecture prerequisites

These run in the product repository after group P and edit `docs/architecture/`.

- [001 R1 delivery contract](tasks/001-r1-delivery-contract.md)
- [002 Undo, removal and statistics](tasks/002-undo-and-removal-semantics.md)
- [003 Consent and site-state freshness](tasks/003-authoritative-state-freshness.md)
- [004 Pending OK-sample ownership](tasks/004-pending-sample-ownership.md)
- [005 Capture contract and architecture approval](tasks/005-capture-contract-approval.md)

### B. Repository foundation

- [008 Registry and R1 scope](tasks/008-registry-and-release-scope.md)
- [009 Affected-change selection](tasks/009-affected-change-selection.md)
- [010 Source-quality gates](tasks/010-source-quality-gates.md)
- [010a Zero-comment gate](tasks/010a-zero-comment-gate.md)
- [011 Hygiene and licensing](tasks/011-hygiene-and-licensing.md)
- [012 Release-aware CI planning](tasks/012-release-aware-ci.md)
- [013 Protected paths and merge safeguards](tasks/013-protected-paths-and-merge-gates.md)
- [015 Agent-harness safeguards](tasks/015-skills-and-harness-safeguards.md)
- [016 Requirement traceability and test inventory](tasks/016-traceability-and-test-inventory.md)

### C. Platform foundations

Suffixed IDs insert prerequisites without renumbering existing cards. The index
gives reading order; `depends_on` remains the execution authority.

- [017 Swift targets and property testing](tasks/017-swift-targets-and-properties.md)
- [019 TypeScript workspace](tasks/019-typescript-workspace.md)
- [020 Message contracts](tasks/020-r1-message-contracts.md)
- [020a Isolated Safari fixture access](tasks/020a-safari-fixture-route.md)
- [021 Native bridge](tasks/021-native-bridge.md)
- [022 Apple build and smoke jobs](tasks/022-apple-build-and-smoke-jobs.md)
- [023 Safari lifecycle qualification](tasks/023-safari-lifecycle-qualification.md)
- [025 Mutation and formal tooling](tasks/025-mutation-and-formal-tooling.md)
- [026 Collection measurement harness](tasks/026-collection-measurement-harness.md)
- [026a Pre-publication performance comparison](tasks/026a-prepublication-performance-comparison.md)

Performance is checked from the first runnable app in task 018 under
[section 29.8.1](../29-device-performance.md#2981-r1-pre-publication-regression-check),
not first at the release task. Task P09 adds the device history, the
every-trail rule and the root `perf-check` skill; card 026a extends the
comparisons to collection workloads before collection-core work proceeds.

### D. Collection core

- [026c Redaction budget, timeout and storage window](tasks/026c-collection-decisions.md)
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

- [036a Sites repository and the SitePlugin contract](tasks/036a-sites-repository.md), in the sites repository
- [036b Sites architecture-diagram skill](tasks/036b-sites-architecture-diagram-skill.md), in the sites repository
- [037 Site catalog generation](tasks/037-site-catalog-generation.md)
- [038 Preference revisions and status](tasks/038-preference-revisions-and-status.md)
- [039 Extension popup](tasks/039-extension-popup.md)
- [040 App site settings](tasks/040-app-site-settings.md)
- [041 Agreement and withdrawal UI](tasks/041-agreement-and-withdrawal-ui.md)
- [042 Page activation and refresh](tasks/042-page-activation-and-refresh.md)
- [043 Native write authorization](tasks/043-native-write-authorization.md)

### F. X

- [044 Bounded observation](tasks/044-bounded-browser-observation.md)
- [045 X extraction and identity](tasks/045-x-extraction-and-identity.md), in the sites repository
- [045a Bundle the X plugin](tasks/045a-bundle-x-plugin.md)
- [046 Minus and undo controls](tasks/046-minus-and-undo-controls.md)
- [047 OK-sample candidate pool](tasks/047-ok-sample-candidate-pool.md)
- [048 Pending-sample completion](tasks/048-pending-sample-completion.md)
- [049 X vertical journey](tasks/049-x-vertical-journey.md)
- [050 X failure behavior](tasks/050-x-lifecycle-failures.md)

### G. Data UI

- [054 Collected-row list](tasks/054-collected-row-list.md)
- [055 Removal UI](tasks/055-removal-ui.md)
- [056 Local statistics](tasks/056-local-statistics.md)

### I. Inference, filters and models

- [066c Inference repository and its pipeline](tasks/066c-inference-repository.md), in the inference repository
- [066d Inference architecture-diagram skill](tasks/066d-inference-architecture-diagram-skill.md), in the inference repository
- [066 Model artifact contract](tasks/066-model-artifact-contract.md), in the inference repository
- [066a Published and tagged model import contract](tasks/066a-published-model-import-contract.md), in the inference repository
- [066b Training repository and its pin](tasks/066b-training-repository-and-pin.md), in the training repository
- [066e Training architecture-diagram skill](tasks/066e-training-architecture-diagram-skill.md), in the training repository
- [066f Training metrics history](tasks/066f-training-metrics-history.md), in the training repository
- [067 Format-2 runtime and readout](tasks/067-format2-runtime-and-readout.md), in the inference repository
- [068 Tokenizer binding](tasks/068-tokenizer-binding.md), in the inference repository
- [069 Runtime build and envelope](tasks/069-runtime-build-and-envelope.md), in the inference repository
- [069a Inference metrics history](tasks/069a-inference-metrics-history.md), in the inference repository
- [070 Artifact preparation and the stamp](tasks/070-artifact-preparation-and-stamp.md), in the inference repository
- [071 iOS default and its divergence](tasks/071-ios-default-derivation.md), in the training repository
- [072 Engine decisions and state reuse](tasks/072-inference-port-and-state-reuse.md), in the inference repository
- [072a Pin the engine and serve the port](tasks/072a-pin-engine-and-serve-port.md)
- [073 Filters, their limits and the filter gate](tasks/073-filters-and-filter-gates.md)
- [073a One filter per domain and latency metric](tasks/073a-filter-cap-and-latency-metric.md)
- [074 Filter editor, starter library and Try it](tasks/074-filter-editor-and-try-it.md)
- [075 Dim and reveal under the user's control](tasks/075-dim-reveal-and-presentation.md)
- [076 Memory guard and governor](tasks/076-memory-guard-and-governor.md)
- [077 Model import, choice and rollback](tasks/077-model-import-and-rollback.md)
- [078 Qualifying tier of the decision-runtime spike](tasks/078-decision-runtime-qualification.md), in the inference repository
- [079 Inference performance and the scroll session](tasks/079-inference-performance-qualification.md)

### J. Imported sites

The format and the engine come after the X plugin in the sites
repository, because the engine implements the contract it establishes; the
app's import cards come after the inference path
([ADR-0035](../adr/0035-imported-site-plugins.md),
[ADR-0038](../adr/0038-site-plugins-repository.md)).

- [080 Site document format, validator and fixtures](tasks/080-site-document-contract.md), in the sites repository
- [080a Validate site documents in the app](tasks/080a-site-document-in-the-app.md)
- [081 Paste, preview and manage imported sites](tasks/081-site-import-and-list.md)
- [082 The site-document engine](tasks/082-site-document-engine.md), in the sites repository
- [082a Run imported sites through the pinned engine](tasks/082a-run-imported-sites.md)

### K. iCloud sync

Sync comes after the imported-site cards, because the configuration it
carries includes the imported documents, and before the release cards, which
audit it ([ADR-0043](../adr/0043-icloud-sync-ships-in-r1.md)).

- [083 Sync port, CloudKit adapter and the sync setting](tasks/083-sync-port-and-cloudkit.md)
- [084 Configuration merge, history and restore](tasks/084-configuration-merge-and-history.md)
- [085 Sync settings, configuration history UI and the two-device journeys](tasks/085-sync-settings-and-two-device-journeys.md)

### H. Release

- [057 Storage and privacy audit](tasks/057-storage-and-privacy-audit.md)
- [058 Update and migration recovery](tasks/058-update-and-migration-recovery.md)
- [059 Collection performance qualification](tasks/059-collection-performance-qualification.md)
- [060 Accessibility and compatibility](tasks/060-accessibility-and-compatibility.md)
- [061 User guide and verification runbook](tasks/061-user-guide-and-runbook.md)
- [062 Legal and store declarations](tasks/062-legal-and-store-declarations.md)
- [063 R1 release-scope validation](tasks/063-sealed-release-pipeline.md)
- [064 Exact-candidate review](tasks/064-exact-candidate-review.md)
- [065 Authorized release](tasks/065-authorized-release.md)

## R1 completion

Use the authoritative [R1 scope](../25-roadmap.md#254-releases-after-bootstrap)
and its [applicable gates](../20-enforcement.md#203-gate-catalog), not a second
definition here. Tasks 064 and 065 distinguish a verified candidate from an
actually authorized and completed release. Missing hardware, unresolved R1
behavior, unavailable mandatory checks or missing owner approval leave the
relevant task blocked. R3 findings do not become R1 work by proximity.
