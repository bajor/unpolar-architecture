# BDD follow-up cards

**Amended on 2026-12-09 by [ADR-0064](../adr/0064-architecture-review-hardening.md):**
because no maintained Gherkin `.feature` runner is qualified for Swift 6
strict concurrency and sequential follow-up PRs double merge friction,
behavioral acceptance scenarios (`B*` and `A*` below) are written directly as
native **Swift Testing (`@Test`), Vitest and XCUITest** behavioral tests
inside each implementation PR (tagged with `@task-<ID>` and `REQ-*` in test
names/traits), replacing mandatory external Gherkin runners and blocking
sequential `-bdd` PRs. The scenario definitions inside the `-bdd` files
remain the behavioral test specifications to implement with each card.

**[user requirement, 2026-11-29 UTC]** Every active R1 implementation card is
followed by a card that writes behavior-driven development (BDD) tests in
Gherkin and runs them. Gherkin is the plain-text scenario language of Given, When and Then
steps. The scenarios show two things about the merged task: that it behaves as
the product and its card require, and that it is coherent with the
architecture. The follow-up of card `027` is card `027-bdd`.

**[design choice]** This page is the only statement of the follow-up rules. A
follow-up card names its source card, the scenarios specific to that card and
the deviations that must make them fail, and links here for the rest. The
[index](README.md) owns order and grouping, and each card's `depends_on` stays
the dependency authority ([agent protocol](agent-protocol.md)). BDD-01 in the
[gate catalog](../20-enforcement.md#203-gate-catalog) enforces the scenarios.

## Card shape

- ID `<source ID>-bdd` and file `tasks/<source ID>-bdd-<source slug>.md`, for
  example `tasks/027-bdd-native-redaction.md`.
- Frontmatter: the source's `trail`; `repository`, where the scenarios live,
  which is the source's repository except for P00, whose generic skill is
  verified as vendored and locked in `et/unpolar/unpolar` (task P03), and
  P01a, whose repository `unpolar-performance` has no Gherkin runner, so P01a-bdd drives a
  checkout of it from `et/unpolar/unpolar`;
  `depends_on` ([order](#order)); `verifies`, the source ID; and `status`.
- Sections: Read first; a Runner section in a follow-up that adds a runner,
  or a Dependencies section in one that waits for more than its source;
  Behavior scenarios; Architecture scenarios; Seeded deviations; and
  Acceptance. Each scenario is one Given, When, Then sentence with a label
  (B1, B2 and so on for behavior, A1, A2 for architecture), so a deviation can
  name the scenario it must fail.
- The redirect cards 006, 014, 024 and 026b get no follow-up. The follow-up of
  the card each was merged into (P01, P14, P17 and P09) covers its behavior.

## Order

**[design choice]** A follow-up depends on its source card. Every card that
depended on the source depends on the follow-up instead, so the next task
starts only after the merged task has passed its scenarios. This keeps the
index's sequential default; a follow-up adds no branch to the plan.

Exceptions:

1. No Gherkin runner exists before task P08 qualifies one, so cards P01 to P08
   keep their prerequisites. P08-bdd runs first, because it verifies the
   runner. The follow-ups of P00 to P07 then run in the original order: each
   depends on its source and on the follow-up of its source's prerequisite,
   P00-bdd depends on P08-bdd, and task 007 waits for P07-bdd.
2. Only its own follow-up waits for each of P03b, 036b, 066d, 066e, 066f,
   069a and 078d, and no card waits for those follow-ups. P03b-bdd depends on P08-bdd
   as well, for the runner. The performance report cards follow the same rule: only its
   own follow-up waits for each of P03c, 066g and 066h. P01a keeps its
   prerequisite P01 like the P01 to P08 cards; P03c depends on it, P01a-bdd
   depends on P08-bdd for the runner, and 066g and 066h depend on
   P01a-bdd. P03c-bdd depends on P01a-bdd.
3. Card 065-bdd verifies the released install and ends the backlog.

## Where scenarios live and which runner runs them

**[design choice]**

- In the product repository a scenario lives in the module that owns the
  behavior it verifies (OWN-01), in the scenario folder task P08 documents
  next to the changelog format, and runs on the runner qualified for its
  language under P08 step 1. A behavior of the `root` set, such as
  `tools/repo`, a hook or the `Makefile`, lives in the root set.
- A scenario drives the highest public interface that observes the behavior:
  a repository command (`make`, `tools/repo`) for a gate or a pipeline; the
  app and its extension through the accessibility tree, as SMK-01 and task
  P10 do, for a user journey; a module's public API for a domain rule; and a
  command line or HTTP interface, such as `decisions`, for an executable.
- A step that needs Swift or TypeScript uses native **Swift Testing (`@Test`)**,
  **Vitest**, or **XCUITest** (`ADR-0064`), eliminating the unqualified Swift 6
  Gherkin `.feature` runner blocker while keeping every `B*`/`A*` scenario
  verified in CI.
- The sites, inference and training repositories get their runner from their
  first follow-up (036a-bdd, 066c-bdd and 066b-bdd), qualified the same way,
  with its license and the maintainer's dependency approval recorded, and
  with their own `make check-scenarios`. Their later follow-ups reuse it.

## Tags

Each scenario carries:

- `@task-<source ID>`, for example `@task-027`. BDD-01 fails a `@task-` tag
  that names no active card.
- From task P07 on, the entry IDs of the source task's changelog entries, so
  that P08's link rule ties the scenario to the behavior it verifies. A
  repository without changelogs has no entry IDs to carry.
- The REQ IDs whose portion the scenario observes, taken only from the
  [REQ table](../02-product-business-architecture.md#stable-requirement-references).
  TRACE-01 counts them (task 016). A scenario that only reads documents
  observes no portion and carries none.
- `@device` when it needs a physical device, `@agent` when it needs a fresh
  agent session, and `@release` when it needs a release artifact, such as
  the sealed candidate or a TestFlight or Store build, or the owner's release
  authorization ([runs](#runs)).

## What the scenarios check

**[design choice]** Behavior scenarios show that the task does what was
intended:

1. Derive each scenario from the source card's Deliver and Acceptance
   sections, the [product intent](../02-product-business-architecture.md#20-product-intent-and-user-control)
   and the REQ portions the task delivers, never from the implementation or
   its own tests.
2. Cover the intended result, each failure path the card names and each stop
   condition with an observable outcome, that is, what must not happen.
3. One behavior per scenario, with a name that states the behavior and the
   outcome.

Architecture scenarios show that the task is coherent with the architecture,
for each rule below that the source card touches:

1. Ownership and dependencies: delivered files belong to the module the card
   names (OWN-01), imports follow
   [section 5.6](../05-monorepo.md#56-allowed-dependencies) (DEP-01), and
   Domain and Application stay pure (PURE-01).
2. Contracts: messages, types and states match
   [section 7](../07-module-catalog-contracts.md#important-boundaries) and the
   shared fixtures (CON-01).
3. Scope: nothing outside R1 enters the product closure, under the
   [agent protocol's scope rule](agent-protocol.md#authority-and-scope)
   (REL-01).
4. Privacy: the task's paths keep the agent protocol's
   [privacy rule](agent-protocol.md#implementation-and-checks) (item 3), and
   fixtures are synthetic.
5. One home: the rule the card implements exists once. A second
   implementation, list or copy of it fails a scenario wherever the
   repository can observe one.
6. Gates: each gate the card introduces or extends runs from its `make`
   target at the stages the catalog lists, and fails on the card's seeded
   violation.
7. Documents: the architecture sections the card changed state what the
   delivered code does, and pass the documentation checks.

## Scenario rules

- Use a fresh session that did not implement the source task. Write the
  scenarios from the card and the architecture first; then read the source's
  own tests and scenarios, and replace a duplicate with a citation.
- Drive a public interface or an external boundary, never an internal function
  or a mock of an internal collaborator (P08's `scenario-coverage` rule). A
  fake at an external boundary, such as the native bridge, the clock, a random
  source or the network, is allowed.
- Keep scenarios deterministic: inject time, identifiers and random draws. In
  plain scenarios the only network is task 020a's isolated fixture host. A
  behavior that only an external service shows, such as a Buildkite build,
  App Store Connect, TestFlight or the Store, is checked through its local
  equivalent where one exists, such as the pipeline file or the policy check;
  otherwise in a `@release` scenario run under the source card's
  authorization, such as installing a TestFlight or Store build; and
  otherwise once, as recorded evidence in the handoff.
- No failed, skipped, pending or undefined step, and no scenario that only
  mentions an ID.
- A behavior with no public observation point is reported in the handoff, not
  faked (P08).
- Write each scenario to stay true as later cards merge, because BDD-01 keeps
  running it. A state that holds only until a named later card, such as the
  empty site catalog before task 045a, is asserted in a form that stays true
  ("no fixture site is listed") or recorded once in the handoff. A later card
  that changes a verified behavior on purpose updates the scenario in its own
  change and names the card text that requires it, and that card's follow-up
  checks the update.
- Do not restate the source task's own tests. Where a source scenario or test
  already observes an outcome through the same public interface, cite it and
  prove it with a seeded deviation instead of writing a second one.
- A feature file is first-party source, so CMT-01 applies to it
  ([section 20.5](../20-enforcement.md#205-zero-comment-rule-cmt-01)): it
  holds no `#` comment line, and the feature and scenario names and the steps
  carry the intent.

## Runs

**[design choice]**

- Plain scenarios, those tagged none of `@device`, `@agent` and `@release`,
  run in `make check-scenarios` on the exact commit, from the pre-push hook
  (task P14) and in the Buildkite build (task P15). After the follow-up
  merges they keep running there as regression tests (BDD-01).
- `@device` scenarios run on the floor iPhone, iPad and Mac through task
  017a's executor and per-device locks. From task P15 on, its device-lab step
  reruns those of the affected closure that carry neither `@agent` nor
  `@release`. A missing device fails the run, and a simulator never stands in
  for a device.
- `@agent` scenarios start a fresh harness session on a disposable fixture
  branch, as the source card's qualification does. They run when the
  follow-up runs and again in any change that edits the skill or document
  they verify, not in every build, because each run is a model-backed session
  and model spend is the owner's setting. The record names the harness and
  its version, the skill's or document's revision and the fixture revision,
  and the reviewer who approves that change checks it; for a skill-only
  change that is the maintainer who unblocks it (SKL-02).
- `@release` scenarios run under the source card's authorization on the
  artifact they name, when the follow-up runs and again for each later
  release candidate under that release's authorization. No pull-request
  build or device-lab step runs them, and each run is recorded.

## Evidence

Record in the follow-up's handoff ([agent protocol](agent-protocol.md#handoff-evidence)):

- the source card and its merged commit;
- each scenario, its tags and its result on the exact commit;
- each seeded deviation, its disposable branch and the scenario that failed;
- each source scenario cited instead of a new one, each behavior with no
  observation point and each blocked run;
- the session that wrote the scenarios and the session that implemented the
  source task.

Every follow-up change carries `check-changelog`'s no-behavior-change
declaration (task P07) wherever that check runs, with the follow-up card as
its reason, because it adds scenarios and no behavior. `make check-scenarios`
then fails a file it changes outside the scenario folders, unless the file is
a protected path a maintainer approves, such as a runner's lock entry, or, in
the change that adds a runner, that runner's dependency entry in a package
manifest (BDD-01). From task P13 on, the run is recorded in
`verification/history/` like any other.

## When a scenario fails

A follow-up exists to find where a merged task differs from what was
intended, so a failing scenario is a finding against the source task, not a
test to adjust. The policy below decides who repairs what, and what the cards
that wait for the follow-up do meanwhile.

**[design choice]**

1. The follow-up does not merge while a scenario fails, and the cards that
   wait for it stay blocked; none starts early to work around it.
2. The follow-up's agent records each failure as an `entire trail finding` on
   the source task's change, with the scenario, the exact commit, the
   observed result and the card or architecture text the scenario checks.
3. When the code differs from that text, a session other than the
   follow-up's writes a fix change on the source task's trail. It repairs the
   owning module, adds the missed case at the source's own test level and
   meets the source card's acceptance again. The follow-up then rebases onto
   the fix and reruns every scenario.
4. When the text itself is wrong or ambiguous, the owner amends it first,
   through the protected-path review where it applies, and the scenario
   follows the amended text and cites the amendment.
5. A scenario that misread the text changes only after the owner records on
   the finding which text it misread, and its seeded deviations must still
   fail.
6. The finding is resolved only after the fix or amendment is pushed and the
   follow-up passes on the exact commit.
7. For a generic skill of `bajor/skills` (tasks P00 and P06), the finding is
   recorded on the follow-up's change, and the fix lands as a pull request in
   `bajor/skills`; a skill-only change here then updates the vendored copy
   and its lock (SKL-01, SKL-02) before the follow-up reruns.

Example: scenario B2 of 027-bdd fails because the redactor returns the raw
text after a detector error. The finding goes on task 027's change, a fix
change for 027 adds the detector-error case to 027's own tests, 027-bdd
reruns and passes, and only then may task 028 start.

## Stop conditions

- A follow-up adds scenarios, step definitions and fixtures only. It changes
  no product, plugin, engine or training source, no verification skill
  (SKL-02), and no gate, budget, tolerance or card acceptance. The first
  follow-up in the sites, inference and training repositories also adds that
  repository's runner and its `make check-scenarios`, and the follow-up that
  first needs a Swift or TypeScript step adds that runner.
- A follow-up never edits a scenario, marks a step pending or changes a
  fixture to make a run pass. A failing scenario changes only under items 4
  and 5 of [When a scenario fails](#when-a-scenario-fails), or under the
  later-card rule of the [scenario rules](#scenario-rules).
- A missing device, owner action, authorization or runner blocks the
  follow-up. Record it and stop; a blocked follow-up blocks the cards that
  wait for it.

## Acceptance

A follow-up is accepted when:

1. Each scenario its card lists exists with the tags above, or the handoff
   cites the source scenario that already observes it.
2. Every plain scenario passes in `make check-scenarios` on the exact commit,
   locally and, from task P15 on, in the Buildkite build; every `@device`
   scenario passes on the required floor devices (`floor-mobile` — iPad or
   iPhone, [ADR-0065](../adr/0065-single-mobile-floor-device.md) — plus
   `floor-mac`); and every `@agent` and
   `@release` scenario has a recorded passing run.
3. Each seeded deviation, applied on a disposable branch, fails the scenario
   the card names, and the unmodified commit passes.
4. Each scenario drives a public interface or an external boundary: the
   `scenario-coverage` skill reports none that asserts on an internal call or
   a mock, and outside the product repository a reviewer records the same
   check.
5. The change touches no path the stop conditions exclude.

## Example

**[design choice]** One scenario of card 027-bdd, as it would be written. It
also carries the entry IDs of task 027's changelog entries, left out here
because they do not exist yet:

```gherkin
@task-027 @REQ-PII-REDACTION
Feature: Redaction before storage

  Scenario: A redaction whose detector fails returns no text
    Given the detector fails for the next item
    And a synthetic English post that holds a fixture e-mail address
    When the redactor runs on the post
    Then it returns the metadata-only outcome
    And no log or error description holds the fixture address
```

Result: it passes on a correct build. On a disposable branch whose redactor
returns the raw text after a detector error, the first Then step fails, which
is that card's seeded deviation.
