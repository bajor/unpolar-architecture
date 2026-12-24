---
name: verify-engine-arch-sync
description: Use before pushing any R2 change in unpolar-inference that touches docs/r2-engine-architecture.md, docs/r2-model-requirements.md, docs/diagrams/, Cargo.toml, crates/*/Cargo.toml, engine-build-config.yaml, or contract/hardware-tcb.yaml. Verifies that unpolar-inference remains the authoritative source of truth for the R2 engine architecture and that ../unpolar-performance/src/silnik-r2.html (with its SVG diagrams and R1-vs-R2 table) is synchronized and passes make check.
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
  - `engine-build-config.yaml`, `contract/hardware-tcb.yaml`, `Cargo.toml`,
    `crates/*/Cargo.toml`
- **Synchronized presentation site:** `github.com/bajor/unpolar-performance`:
  - `src/silnik-r2.html` (Polish architecture explanation, inline/generated SVG
    diagrams, R1-vs-R2 comparison table)
  - `data/meta.json` (`source_commits.unpolar-inference` — pinned only to
    merged `main` commits, never unmerged feature-branch SHAs)

## Steps

1. **Detect watched changes.** Compare `HEAD` against
   `../unpolar-performance/data/meta.json` `source_commits.unpolar-inference`
   (or merge-base on feature branches with `--branch-safe`). If no watched
   architecture file changed, report "verify-engine-arch-sync not applicable"
   and exit 0.
2. **Verify content parity.** Confirm that `../unpolar-performance/src/silnik-r2.html`
   accurately reflects every crate layer, backend adapter, tokenizer scope,
   Static Arena / TCB threshold, Rust type-level design contract, verification
   gate, and R1-vs-R2 row described in `docs/r2-engine-architecture.md`.
   If anything drifted, update `../unpolar-performance/src/silnik-r2.html` (and
   any affected chart in `data/charts.json`) following the `Editorial style`
   section of `unpolar-performance/AGENTS.md`.
3. **Validate the site.** Run `make -C ../unpolar-performance build && make -C ../unpolar-performance check`
   and confirm zero errors (links, readability rules, SVG captions, unit tests).
4. **Commit SHA pinning and non-deadlocking push order (`ADR-0085`).**
   Resolve `unpolar-performance` via `UNPOLAR_PERFORMANCE_DIR` (falling back to
   `git rev-parse --git-common-dir` sibling `../unpolar-performance` so
   worktrees work cleanly). On feature branches (`--branch-safe`), never write
   an unmerged feature-branch SHA into `unpolar-performance/data/meta.json`.
   On `main`, merge locally to `unpolar-inference` `main`, update
   `source_commits.unpolar-inference` and push `unpolar-performance` `main`
   first, then run strict `verify-engine-arch-sync` and push
   `unpolar-inference` `main`.

## Acceptance

Every watched change in `unpolar-inference` is mirrored accurately in
`../unpolar-performance/src/silnik-r2.html`, `make -C ../unpolar-performance check`
passes, and `data/meta.json` pins the merged `main` commit on `main`.
