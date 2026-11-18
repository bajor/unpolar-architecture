---
id: "P01"
trail: P
repository: et/unpolar/unpolar
depends_on: ["P00"]
status: Planned
---
# P01. Create the monorepo, import the architecture and protect the first merge

**[user requirement, 2026-11-18]** Merge `unpolar-architecture` into the product
repository before other product-repository work. The first merge already has
CI and human protection.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Repository set](../../05-monorepo.md#51-repository-set)
- [Layout](../../05-monorepo.md#53-layout)
- [Protected-path block](../../24-buildkite-automation.md#244-protected-path-block)
- [Entire integration](../../24-buildkite-automation.md#247-entire-integration)

## Dependencies

- [P00 simplicity and reuse verification](P00-simplicity-and-reuse-verification.md):
  use its pinned upstream skill before creating this task's trail.
- This task replaces task 006 and takes task 005's
  repository-creation approval and foundation pins, because tasks 001 to 005 now
  run after it, inside the monorepo.
- The owner's explicit authorization to create `et/unpolar/unpolar` and import
  the architecture while it is still under review, recorded on the change.

## Deliver

1. Verify whether `et/unpolar/unpolar` exists. Preserve existing work and
   remotes; do not create a competing repository.
2. Merge or close the open `unpolar-architecture` changes, or list each one as
   not imported. Pin the full commit of its `main` that is imported.
3. Copy that tree under `docs/architecture/`, including this backlog at
   `docs/architecture/r1-delivery/`, whose relative links stay valid there.
   Import a snapshot, not the history: moving the history into the product
   repository needs a merge commit or a long rewritten series, which the merge
   policy and review budget exclude. `docs/architecture/README.md` names the
   pinned commit; the history stays readable in the archived repository.
4. Add root `AGENTS.md` and `CLAUDE.md` from the `agents/unpolar/` templates,
   Apache-2.0 `LICENSE` and a `Makefile` with `bootstrap`, `check-fast` and
   `check`. `make bootstrap` installs executable pre-commit (`make check-fast`)
   and pre-push (`make check`) hooks from `.githooks/`, chained with Entire's
   capture hooks. Task P14 extends them.
5. Select the minimal Python, make and Buildkite runtime pins and the one
   maintained YAML parser of section 5.3. Record the owner's dependency approval
   and qualify the pins through `make bootstrap`. Task 007 later adds the
   Apple and browser toolchain to the same bootstrap.
6. Add real documentation checks to `make check-fast`: relative links and
   anchors in every Markdown file, every REQ ID defined in the
   `docs/architecture/02` table, and JSON/YAML under `docs/architecture/specs/`
   parsing. Add the maintained changed-file operation; task 009 extends it.
7. Create the `unpolar` Buildkite pipeline, connected to the Entire repository,
   with unconditional foundation checks and the protected-path policy and
   maintainer block, including every lockfile (POL-01, PKG-01). **[verified]** On
   2026-11-18 the `bajor` organization had no unpolar pipeline (Buildkite MCP
   `list_pipelines`). The owner
   makes the observed check required and confirms that failed, blocked and
   missing runs prevent merge. Task 012 adds generated jobs to this pipeline.
8. Archive `unpolar-architecture` with a pointer only after the import is
   merged and the owner authorizes archival.

## Verification and evidence

Compare the imported tree byte for byte with the pinned source tree. Check a
clean clone, licenses and the absence of private dependencies. Validate the
pipeline YAML with the Buildkite `validate_pipeline` tool. Record the exact-head
build URL, the maintainer approval and the merge dry-run result.

## Stop conditions

Missing authorization, an uncertain repository identity or conflicting existing
source blocks creation. Do not change capture, checkpoint-upload or auth
settings. A split subtask may not merge before the first-merge safeguards exist.

## Acceptance

- `et/unpolar/unpolar` exists once, and `docs/architecture/` equals the pinned
  source commit except for the path move.
- A seeded broken relative link and a seeded undefined REQ ID each fail
  `make check-fast` and the Buildkite check, and the pre-commit hook refuses
  the commit that stages them.
- A seeded lockfile change leaves the build blocked until a maintainer unblocks
  it, and `entire trail merge --dry-run --json` reports the change unmergeable
  while the check fails or is blocked.
- No product capability, R1 readiness or later gate is claimed.
