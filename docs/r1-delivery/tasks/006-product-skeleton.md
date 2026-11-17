---
id: "006"
trail: B
repository: et/unpolar/unpolar
depends_on: ["005"]
status: Planned
---
# 006. Create the approved product repository skeleton

**[design choice]** Start from the approved specification, not the full V1 example.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Repository set](../../05-monorepo.md#51-repository-set)
- [Layout](../../05-monorepo.md#53-layout)
- [Bootstrap](../../25-roadmap.md#252-prs)

## Deliver

1. Verify task 005's approval and whether the target repository already exists.
   Preserve any existing work and remotes; do not create a competing repository.
2. Import the approved architecture and this backlog under `docs/architecture/`.
   Pin the imported source revision and preserve licenses and relative links.
3. Add root instruction entry points and the minimal documented command/layout
   skeleton. Do not add empty future feature implementations or success stubs.
4. Record ownership of the migration. Archive the old repository only after a
   validated product import is merged and the owner explicitly authorizes archival.

## Verification and evidence

Check a clean clone, licenses, moved links, exact source revision and absence of
private dependencies. At this stage no product build or full R1 gate pass exists;
record only the checks actually available.

## Stop conditions

Missing approval, repository identity uncertainty or conflicting existing source
blocks creation/import. Do not alter capture, checkpoint-upload or auth settings.

## Acceptance

One canonical product skeleton contains the approved architecture and task cards;
the migration is traceable and no product capability is falsely claimed.
