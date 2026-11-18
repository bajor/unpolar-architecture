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
   Qualify task 005's approved foundation runtime/parser pins through the maintained
   bootstrap before running policy YAML. Do not wait for task 007 or implement a
   partial parser; the initial dependency lock also needs the maintainer block.
4. Establish the durable unconditional foundation pipeline and real documentation/
   repository checks. Install the single protected-path policy and maintainer block,
   including lockfiles (POL-01, PKG-01), before any product merge. The owner connects
   Buildkite, requires its observed check and confirms failed/blocked/missing runs
   prevent merge. Task 012 adds generated module jobs to this same pipeline; task
   013 expands its protection fixtures. Do not create a disposable second pipeline.
   Introduce the maintained changed-file operation needed by this policy now;
   task 009 extends it with registry closure selection, not a second diff algorithm.
5. Record ownership of the migration. Archive the old repository only after a
   validated product import is merged and the owner explicitly authorizes archival.

## Verification and evidence

Check a clean clone, licenses, moved links, exact source revision and absence of
private dependencies. At this stage no product build or full R1 gate pass exists;
record only the checks actually available. Validate pipeline YAML officially and
seed a failed check and protected lockfile change. Record the real exact-head build,
maintainer approval and merge dry-run evidence before accepting this first merge.

## Stop conditions

Missing approval, repository identity uncertainty or conflicting existing source
blocks creation/import. Do not alter capture, checkpoint-upload or auth settings.

## Acceptance

One canonical product skeleton has working foundation validation and protected-path
approval before its first merge. The migration is traceable; no product capability
or future gate is falsely claimed. Split oversized work before implementation,
but no prerequisite subtask may merge before these first-merge safeguards exist.
