---
id: "050b"
trail: I
repository: et/unpolar/unpolar
depends_on: ["075"]
status: Planned
---
# 050b. Harden X and Instagram inference, dimming and global-disablement isolation

**[design choice]** Verify end-to-end cross-site isolation once inference,
filters and dim/reveal are wired (tasks 072a to 075), keeping task 050 strictly
for pre-inference extraction and observation isolation.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Task 050](050-x-lifecycle-failures.md) and [task 075](075-dim-reveal-and-presentation.md)
- [R1 plugins](../../adr/0062-r1-bundles-x-and-instagram.md)
- [Activation and scheduling](../../30-inference-placement.md#active-tab-scheduling)
- [Reveal precedence](../../02-product-business-architecture.md#stable-requirement-references)

## Deliver

1. Reproduce background/native termination and app-side withdrawal or
   disablement during pending inference across X and Instagram. Assert that a
   stale reply never dims another item, recycled DOM node, site or activation
   session.
2. With both X and Instagram open on isolated fixtures (task 020a) and an
   active filter on each canonical domain (`x.com`, `instagram.com`), prove
   bidirectional isolation: turning off, denying Safari access to, or degrading
   one site stops its work while the other continues to infer and dim when its
   tab is active.
3. Prove that global disablement or consent withdrawal immediately reveals
   dimmed items on both sites, invalidates pending presentation and prevents
   new inference.
4. Prove identical source-local item IDs on X and Instagram cannot collide in
   the decision cache or dim/reveal state.

## Verification and evidence

Native Swift Testing, Vitest and XCUITest behavioral checks (`@task-050b`,
`@REQ-REVEAL-PRECEDENCE`, `@REQ-SITE-CHOICE`, `@REQ-AGENCY`,
`@REQ-LOCAL-INFERENCE`), SITE-01, SMK-01 and PERF-06 on distinct X and
Instagram fixtures with identical local item IDs.

## Stop conditions

Do not add global retry loops, retain raw page snapshots for diagnostics or
build collection for these cases.

## Acceptance

Pending inference, active filters, dim/reveal and global disablement are
isolated across X, Instagram, recycled nodes and tabs; late or withdrawn work
never crosses items, sites or sessions.
