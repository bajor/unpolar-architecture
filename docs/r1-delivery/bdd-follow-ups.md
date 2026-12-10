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

**[amended 2026-12-09 and 2026-12-10 by ADR-0064]** Every active R1
implementation card carries an inline behavioral specification file
(`<ID>-bdd`, `status: Merged`, `merged_into: "<ID>"`). Its `B*` and `A*`
scenarios are implemented directly as native **Swift Testing (`@Test`), Vitest
and XCUITest** behavioral tests inside the source card's own PR — never as a
separate blocking Gherkin `.feature` PR. No external Gherkin runner is required
in R1.

## Order and execution

- Implementation cards depend directly on prerequisite implementation cards
  (`depends_on: ["<prev>"]`), never on `<prev>-bdd`.
- Each implementation PR implements the `B*` and `A*` scenarios listed in its
  paired `<ID>-bdd` file using native Swift Testing (`@Test`), Vitest or
  XCUITest, tagged with `@task-<ID>`, changelog entry IDs (from P07) and active
  `REQ-*` IDs in test names/traits (`BDD-01`, `TRACE-01`, `TINV-01`).
- `LINT-01` (suppression bans) applies instead of the retired `CMT-01` rule.
- `@device` tests run on the **two** required physical floor devices
  (`floor-mobile` — iPad or iPhone — plus `floor-mac`,
  [ADR-0065](../adr/0065-single-mobile-floor-device.md)), never requiring three
  devices simultaneously.
- No separate `verification/history/` commit is required (`P13` withdrawn by
  ADR-0064); CI build URLs and test runs serve as trail evidence.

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
- Keep native test files compliant with `LINT-01` (no inline lint/type
  suppressions; concise docstrings and safety comments permitted per ADR-0064).

## Runs

**[design choice]**

- Plain behavioral tests (not tagged `@device`, `@agent` or `@release`) run in
  `make check` (`swift test`, `vitest`, `XCUITest`) locally and in Buildkite.
- `@device` tests run on the two required physical floor devices (`floor-mobile`
  — iPad or iPhone, [ADR-0065](../adr/0065-single-mobile-floor-device.md) — plus
  `floor-mac`) through task 017a's executor and per-device locks on `main`,
  nightly, release and perf/engine branches (`ADR-0064`). A missing required
  device fails the run, and a simulator never stands in for a device.
- `@agent` checks start a fresh harness session on a disposable fixture branch
  when a skill or agent guide changes, not in every build.
- `@release` checks run under the source card's authorization on the release
  artifact they name.

## Evidence

Record in the follow-up's handoff ([agent protocol](agent-protocol.md#handoff-evidence)):

- the source card and its merged commit;
- each scenario, its tags and its result on the exact commit;
- each seeded deviation, its disposable branch and the scenario that failed;
- each source scenario cited instead of a new one, each behavior with no
  observation point and each blocked run;
- the session that wrote the scenarios and the session that implemented the
  source task.

Every implementation PR carries its own behavioral tests alongside the code it
delivers; no separate `no-behavior-change` follow-up PR or
`verification/history/` commit is required (`ADR-0064`).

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
