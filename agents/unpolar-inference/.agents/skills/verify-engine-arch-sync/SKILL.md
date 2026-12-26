---
name: verify-engine-arch-sync
description: Use before pushing any R2 change in unpolar-inference that touches docs/r2-engine-architecture.md, docs/r2-model-requirements.md, docs/diagrams/, Cargo.toml, crates/*/Cargo.toml, engine-build-config.yaml, or formal/hardware-tcb.yaml. Extends verify-performance-sync and sync_manifest.py to verify that unpolar-inference remains the authoritative source of truth for the R2 engine architecture and that every page and monochrome SVG diagram mapped in ../unpolar-performance/data/sync-manifest.json is synchronized (via sync-engine-architecture -> bro-visual-review with bro-model) and passes make check.
---

# verify-engine-arch-sync (draft)

Draft for `github.com/bajor/unpolar-inference`, R2 start onward. Rules come
from [ADR-0084](https://github.com/bajor/unpolar-architecture/blob/main/docs/adr/0084-r2-engine-first-type-design-and-hardening.md)
and gate `ARCH-SYNC-01`. Card `ARCH-SYNC-R2-01` qualifies this skill at the
start of R2 using `create-verification-skill` and wires it into `.githooks/pre-push`.

## Source of truth

- **Authoritative source:** `github.com/bajor/unpolar-inference`:
  - `docs/r2-engine-architecture.md` (layer topology, crate boundaries, Static
    Arena + TCB, Rust type-level design, verification stack, R1-vs-R2 table,
    R2/R3/R4 scope)
  - `docs/r2-model-requirements.md`
  - `docs/diagrams/**`
  - `engine-build-config.yaml`, `formal/hardware-tcb.yaml`, `Cargo.toml`,
    `crates/*/Cargo.toml`
- **Synchronized presentation site:** `github.com/bajor/unpolar-performance`:
  - `data/sync-manifest.json` (declarative map of pages and `src/diagrams/*.svg`
    depending on `unpolar-inference`, including `src/silnik-r2.html`,
    `src/bezpieczenstwo-r2.html`, `src/architektura-systemu.html`, and
    `src/fizyka-optymalizacji.html`)
  - `data/meta.json` (`source_commits.unpolar-inference` — pinned only to
    merged `main` commits, never unmerged feature-branch SHAs)

## Steps

1. **Detect watched changes.** Compare `HEAD` against
   `../unpolar-performance/data/meta.json` `source_commits.unpolar-inference`
   (or merge-base on feature branches with `--branch-safe`). If no watched
   architecture file changed, report "verify-engine-arch-sync not applicable"
   and exit 0.
2. **Verify content and SVG diagram parity.** Read
   `../unpolar-performance/data/sync-manifest.json` to find every page and
   monochrome SVG diagram mapped to the changed source files. Confirm they
   accurately reflect every crate layer, backend adapter, tokenizer scope,
   Static Arena / TCB threshold, Rust type-level design contract, verification
   gate, and R1-vs-R2 row described in `docs/r2-engine-architecture.md`.
   If anything drifted, update `../unpolar-performance` using its
   `sync-engine-architecture` and `bro-visual-review` skills (applying
   `bro-model` for clear Polish prose and validating monochrome SVGs per
   `references/svg-spec.md`).
3. **Validate the site.** Run `make -C ../unpolar-performance build && make -C ../unpolar-performance check`
   and confirm zero errors (links, readability rules, monochrome SVG linter,
   sync manifest integrity, unit tests).
4. **Commit SHA pinning, CI skip flag, and GitHub Ruleset merge order (`ADR-0085`).**
   Resolve `unpolar-performance` via `UNPOLAR_PERFORMANCE_REPO` (falling back to
   `git rev-parse --git-common-dir` sibling `../unpolar-performance` so
   worktrees work cleanly). Support `--allow-missing-sibling-in-ci` for
   stateless CI containers (`CI=true`) while failing closed locally when the
   sibling checkout is missing. On feature branches (`--branch-safe`), never
   write an unmerged feature-branch SHA into `unpolar-performance/data/meta.json`.
   Follow the non-deadlocking Ruleset merge order: merge the PR into
   `unpolar-inference` `main` via `entire trail merge` / `gh pr merge --rebase`
   -> pull `unpolar-inference` `main` -> update
   `source_commits.unpolar-inference` + `data/sync-manifest.json` and push
   `unpolar-performance` `main` -> run strict `verify-engine-arch-sync` on
   `unpolar-inference` `main`.

## Acceptance

Every watched change in `unpolar-inference` is mirrored accurately in every
mapped page and conceptual SVG diagram of `../unpolar-performance` per
`data/sync-manifest.json`, `make -C ../unpolar-performance check` passes, and
`data/meta.json` pins the merged `main` commit on `main`.
