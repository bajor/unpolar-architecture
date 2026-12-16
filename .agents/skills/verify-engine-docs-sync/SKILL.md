---
name: verify-engine-docs-sync
description: Verify before pushing unpolar-architecture that the portable Rust engine's design is not restated here and that every engine-related architecture change points at an updated github.com/bajor/unpolar-inference docs/engine (gate ENG-04). Use before every push, PR or Entire trail change, and whenever section 37, ADR-0073 or a PE/PEG card changes.
---

# Verify engine docs sync (`unpolar-inference` docs/engine)

The portable Rust engine's design, decisions and diagrams live only in
`github.com/bajor/unpolar-inference/docs/engine` (owner requirement,
2026-12-16 UTC). This repository keeps the project-level decision
(ADR-0073, ADR-0074), the gates (section 20) and the delivery cards
(track PE), and pins the documentation commit it was checked against in
`engine-docs.lock.json`.

## Run

From the root of `unpolar-architecture`, with `unpolar-inference` cloned
beside it (or `UNPOLAR_INFERENCE_REPO=<path>`; worktrees are resolved
through `git rev-parse --git-common-dir`):

```sh
python3 .agents/skills/verify-engine-docs-sync/scripts/verify_engine_docs_sync.py --branch-safe
```

On `main`, run it without `--branch-safe`. `.githooks/pre-push` runs the
branch-safe form. Expected result: `Overall: PASS`.

## Checks

1. `lock`: `engine-docs.lock.json` names `github.com/bajor/unpolar-inference`,
   `docs/engine` and a full commit SHA.
2. `pointer`: section 37 links to the documentation and stays a pointer:
   no code or diagram blocks, at most 160 lines.
3. `commit`: the pinned commit exists in the inference checkout (fetched
   first) and holds `docs/engine/README.md`. Strict: it is on
   `unpolar-inference` `origin/main`. Branch-safe: it is on a pushed branch.
4. `diff`: if this change touches section 37, ADR-0073 or a PE or PEG card,
   it also moves the pin, and `docs/engine` differs between the old and
   the new pinned commit.

## Order of work

1. Change the design in `unpolar-inference` `docs/engine` (its own gate,
   `check-engine-docs`, requires that for every engine change), push, open
   its pull request.
2. Here, pin that commit in `engine-docs.lock.json` and change only what
   this repository owns (decision, gates, cards, pointer). Push with
   `--branch-safe`.
3. After the inference pull request merges, pin its merged commit on
   `main`, then merge this repository's pull request and run the strict
   check on `main`.

## Tests

```sh
python3 -m unittest discover -s .agents/skills/verify-engine-docs-sync/tests -p 'test_*.py'
```

Nine cases, each with a seeded failure: unmoved pin, a pin to identical
docs, a pin not on inference `main` in strict mode, an unknown commit, a
pointer with a code block or without the link, a malformed lock, and the
passing cases.
