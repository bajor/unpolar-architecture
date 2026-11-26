---
id: "P04"
trail: P
repository: et/unpolar/unpolar
depends_on: ["P03a"]
status: Planned
---
# P04. Add architecture-drift skills to the feature and contract components

**[user requirement, 2026-11-18]** Use `create-verification-skill` to add an
architecture-drift check in each R1 component folder. This task covers the four
feature components this repository lays out and `shared-contracts`; task P05
covers the rest.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Allowed dependencies](../../05-monorepo.md#56-allowed-dependencies)
- [Ownership and volatility](../../04-component-architecture.md#ownership-and-volatility)
- [Pure transitions](../../27-functional-core-verification.md#271-pure-transitions-and-explicit-effects)
- [Gate catalog](../../20-enforcement.md#203-gate-catalog)

## Dependencies

- P02: component folders and OWN-01.
- P03: vendored `create-verification-skill` and component-folder discovery.
- P03a: SKL-02. Add each new skill's path to `verification_skills`.

## Deliver

1. Follow `create-verification-skill` once for each of `consent`,
   `filter-settings`, `content-filtering`, `feedback-collection` and
   `shared-contracts`. Write
   `<component path>/.agents/skills/<module ID>-architecture-drift/SKILL.md`.
   The generator assumes a running app; here the surface it drives is the
   repository: `make` targets, `tools/repo`, Entire Graph and the component's
   architecture sections. Each skill states this.
2. Each skill links, rather than copies, the rules for its component: owned
   responsibility, allowed layers and dependencies, purity, R1 release scope
   (REL-01) and component rules, such as no plugin code, no decision runtime
   and no training code in this repository, since the site plugins with the
   site-document engine, the engine and the training framework are their own
   repositories ([section 6](../../06-plugin-architecture.md#the-site-document-engine),
   [ADR-0036](../../adr/0036-separate-training-repository.md),
   [ADR-0037](../../adr/0037-inference-repository.md),
   [ADR-0038](../../adr/0038-site-plugins-repository.md)).
3. Each skill runs the mechanical gates that exist for the component (OWN-01
   now) and reviews the diff for rules no gate covers yet. It reports pass,
   fail or blocked per rule, with file, line and architecture link.
4. Add two rules to the root `AGENTS.md`: a new component lands with its drift
   skill, and a task that adds a mechanical gate for a component (for example
   tasks 008, 010, 017 and 019) adds that gate to the component's drift skill
   in a skill-only follow-up change (SKL-02, task P03a) before it is accepted.

## Verification and evidence

For each component, on a disposable branch, seed one drift: a `consent` file
importing `filter-settings` UI, a `filter-settings` Domain file reading the
clock, plugin extraction code added under `content-filtering`, a `feedback-collection` capture
that stores unredacted text, a contract fixture without its schema. Run each skill in a fresh session and
inspect the commands it actually ran, not only its summary.

## Stop conditions

Do not edit the vendored generator to fit this use; propose an upstream change.
An architecture rule that is unclear for a component goes back to its owning
section, not into the skill as a new rule.

## Acceptance

- Each of the five folders holds one drift skill, discovered by a fresh session
  working in that folder.
- Each seeded drift is reported with file, rule and architecture link, and the
  same skill reports pass on the unchanged component.
- Each report separates mechanically checked rules from reviewed rules and never
  reports pass for a rule it did not check.
