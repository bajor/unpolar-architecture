---
id: "061"
trail: H
repository: et/unpolar/unpolar
depends_on: ["060-bdd"]
status: Planned
---
# 061. Finish the user guide and agent verification runbook

**[design choice]** Document the actual R1 behavior and a reproducible access path.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Local verification skill](../../23-feature-maps-and-formal-verification.md#232-local-verification-skill)
- [Application-specific skills](../../21-skills.md#215-application-specific-skills-monorepo-only)
- [R1 scope](../../25-roadmap.md#254-releases-after-bootstrap)

## Deliver

1. Document clean installation, agreement, Safari enablement/access, site choice,
   minus/undo, paired/incomplete samples, row removal, optional retention,
   statistics and withdrawal. Explain the default-off policy and erasure delays.
   Document the R1 inference scope as shipped
   ([ADR-0034](../../adr/0034-inference-ships-in-r1.md)): writing the
   one filter of each domain, with its 2 to 5 answers and the ones that
   hide, replacing it, and trying and switching it off and its threshold, the starter
   templates, dim and reveal with the covering filter's name, the statement
   that results can be wrong, choosing, importing and rolling back each
   platform's model, and adding, switching and removing an imported site.
   Document iCloud sync as shipped ([ADR-0043](../../adr/0043-icloud-sync-ships-in-r1.md)): on by default after the
   agreement, the off switch, what syncs and what stays on each device, and
   the configuration history with restore and its deletion.
2. Explain device and private iCloud storage, backup exclusion and platform protection limits
   accurately. Do not present redaction as anonymity or R1 as the full future V1.
3. Consolidate the existing feature runbook into the local `verify-unpolar` skill:
   explicit destinations, synthetic fixtures, reset procedure and observable results.
   Edit the skill in a skill-only change (SKL-02, task P03a).

## Verification and evidence

Have an independent actor follow the guide from a clean installation. Record
every missing step, repair it and repeat the affected journey. Run documentation
link/format checks; use no private accounts, identifiers or user text in examples.

## Stop conditions

Do not let a bot rewrite expected behavior to match a failure. Unsupported
functionality must be labeled unsupported, not documented as an available control.

## Acceptance

A reader can reproduce and verify the shipped R1 collection, privacy, filter,
model, imported-site and sync controls from the guide without hidden setup, and
the guide claims no export or training capability.
