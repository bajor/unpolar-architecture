---
id: "P01"
trail: P
repository: et/unpolar/unpolar
depends_on: ["P00"]
owner_gate: true
status: Planned
---
# P01. Create the monorepo, sync architecture and protect the first merge

**[user requirement, 2026-11-18; amended 2026-12-10 by ADR-0067]** Pin the
live `et/unpolar/unpolar-architecture` orchestrator in `et/unpolar/unpolar`
before other product-repository work. The first merge already has CI and human
protection, and `unpolar-architecture` stays permanently alive without archival.

## Read first

- [Agent protocol](../agent-protocol.md)
- [Repository set](../../05-monorepo.md#51-repository-set)
- [Layout](../../05-monorepo.md#53-layout)
- [Protected-path block](../../24-buildkite-automation.md#244-protected-path-block)
- [Entire integration](../../24-buildkite-automation.md#247-entire-integration)

## Dependencies

- [P00 simplicity and reuse verification](P00-simplicity-and-reuse-verification.md):
  use its pinned upstream skill before creating this task's trail.
- This task replaces task 006 (independent of Group A's task 005 product-contract
  approval, which joins the product DAG at task 008).
- The owner's explicit authorization to verify/populate `et/unpolar/unpolar` and
  pin `et/unpolar/unpolar-architecture`, recorded on the change.

## Deliver

1. Verify whether `et/unpolar/unpolar` exists. Preserve existing work and
   remotes; do not create a competing repository.
2. Pin the full commit SHA of `et/unpolar/unpolar-architecture` `main` in
   protected `architecture.lock.json` (`ADR-0067`).
3. Add `tools/repo sync-architecture` to copy the read-only reference snapshot
   (`docs/`, including `docs/specs/`) into `docs/architecture/` for offline
   `TRACE-01` and `WEB-01` checks (`GEN-01` fails if edited directly or out of
   sync with `architecture.lock.json`). `unpolar-architecture` stays permanently
   live as the project-wide orchestrator and is **never archived** (`ADR-0067`).
4. Add root `AGENTS.md` and `CLAUDE.md` from the `agents/unpolar/` templates,
   Apache-2.0 `LICENSE` and a `Makefile` with `bootstrap`, `check-fast` and
   `check`. `make bootstrap` generates/installs untracked executable pre-commit
   (`make check-fast`) and pre-push (`make check`) wrappers in `.git/hooks/`
   (or `.git/hooks/pre-push.pre-entire` when Entire's `# Entire CLI hooks` shim
   is active, never pointing `core.hooksPath` at tracked `.githooks/` so Entire
   CLI hook updates cannot dirty protected `.githooks/**` files) and guards
   `entire hooks git pre-push "$1"` with `[ -z "${ENTIRE_CHAINING_PRE_PUSH:-}" ]`
   so validation always runs cleanly and Entire never executes twice per push.
   Task P14 extends them.
5. Select the minimal Python, make and Buildkite runtime pins and the one
   maintained YAML parser of section 5.3. Record the owner's dependency approval
   and qualify the pins through `make bootstrap`. Task 007 later adds the
   Apple and browser toolchain to the same bootstrap.
6. Add real documentation checks to `make check-fast`: relative links and
   anchors in every Markdown file, every REQ ID defined in the
   `docs/architecture/02` table, JSON/YAML under `docs/architecture/specs/`
   parsing, and `sync-architecture --check` (`GEN-01`). Add the maintained
   changed-file operation; task 009 extends it.
7. Configure the `unpolar` Buildkite pipeline connected to `et/unpolar/unpolar`,
   with unconditional foundation checks and the protected-path policy and
   maintainer block, including `architecture.lock.json` and every lockfile
   (POL-01, PKG-01). **[verified]** On 2026-12-10 the `unpolar` pipeline
   (`https://buildkite.com/bajor/unpolar`, `provider: entire`, `Default cluster`)
   was provisioned in the `bajor` organization — preserve and configure it
   rather than recreating it. Target the active `Default cluster` hosted queue
   keys (`linux-small`, `linux-medium`, `linux-large`, `macos-medium`,
   `macos-26-medium`, etc.) for initial hosted steps while `017b` later adds
   the self-hosted `device-lab` queue and `017c` adds the isolated `release`
   signing queue; note that `bk` CLI OAuth
   tokens expire after ~1 h while Buildkite ↔ Entire push builds trigger
   automatically without CLI auth. Validate pipeline YAML via Buildkite MCP
   `validate_pipeline` (or `buildkite-agent pipeline validate` / Buildkite REST
   API when MCP is unavailable in the environment). The owner makes the observed
   check required and confirms that failed, blocked and missing runs prevent
   merge. Task 012 adds generated jobs to this pipeline.
8. Confirm `et/unpolar/unpolar-architecture` remains live on `main` (do **not**
   archive `unpolar-architecture`, [ADR-0067](../../adr/0067-live-architecture-orchestrator-and-pre-r1-hardening.md)).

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

- `et/unpolar/unpolar` exists once, `architecture.lock.json` pins
  `unpolar-architecture`, `docs/architecture/` matches the pinned read-only
  snapshot, and `unpolar-architecture` stays live (never archived).
- A seeded broken relative link and a seeded undefined REQ ID each fail
  `make check-fast` and the Buildkite check, and the pre-commit hook refuses
  the commit that stages them.
- A seeded lockfile change leaves the build blocked until a maintainer unblocks
  it, and `entire trail merge --dry-run --json` reports the change unmergeable
  while the check fails or is blocked.
- No product capability, R1 readiness or later gate is claimed.
