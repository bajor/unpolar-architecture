---
name: verify-unpolar-architecture
description: Verify unpolar-architecture consistency, links, specs, REQs, R1 task DAG, and pre-implementation R1 walls before pushing or opening an Entire trail change. Use before every push, after editing ADRs/docs/specs/tasks, or when checking whether R1 can be implemented without hitting an unresolvable wall.
---

# Verify unpolar-architecture

Self-contained verification skill for the live `unpolar-architecture` orchestrator
repository ([ADR-0067](../../../docs/adr/0067-live-architecture-orchestrator-and-pre-r1-hardening.md)).
Combines deterministic static checks (`scripts/verify_architecture.py`) with a
qualitative diff review against the R1 implementation backlog.

## Launch

Run from the root of `unpolar-architecture` (or pass `--root <repo-copy>` when
testing a disposable copy):

```sh
python3 .agents/skills/verify-unpolar-architecture/scripts/verify_architecture.py all \
  --evidence-dir /tmp/verify-unpolar-architecture-proof
```

No background daemon, network call, or credential is needed. To verify individual
subsystems instead of `all`, pass `doctor`, `links`, `specs`, `dag`, or `r1-walls`.
To verify backlog scheduling readiness alongside the architecture checks, also run:

```sh
python3 .agents/skills/implement-next-r1-ticket/scripts/next_ticket.py --check
```

## Doctor

Check that Python 3, Ruby YAML (`ruby -ryaml`), `git`, core architecture files,
and `.agents/skills/implement-next-r1-ticket/scripts/next_ticket.py` are present:

```sh
python3 .agents/skills/verify-unpolar-architecture/scripts/verify_architecture.py doctor
```

Expected: `[doctor] OK (errors=0)`. If `ruby` is missing, YAML parsing under
`docs/specs/` fails; fix the environment before treating a `specs` pass as real.
If `actionlint` is unavailable in the local environment, note that GitHub
Actions semantic lint could not run locally while Ruby YAML syntax still ran
(and CI runs `actionlint` unconditionally).

## Drive

Run the automated suite first, then inspect the changed diff qualitatively for
semantic walls that syntax checks cannot catch. Walk the feature specs in
[features/README.md](features/README.md):

1. **Links, anchors, formatting, line limits:**
   [features/links-and-anchors.md](features/links-and-anchors.md) ->
   `python3 .agents/skills/verify-unpolar-architecture/scripts/verify_architecture.py links`
2. **Specs, REQs, and schema invariants:**
   [features/specs-and-reqs.md](features/specs-and-reqs.md) ->
   `python3 .agents/skills/verify-unpolar-architecture/scripts/verify_architecture.py specs`
3. **R1 backlog DAG and topological order:**
   [features/r1-backlog-dag.md](features/r1-backlog-dag.md) ->
   `python3 .agents/skills/verify-unpolar-architecture/scripts/verify_architecture.py dag`
   and `python3 .agents/skills/implement-next-r1-ticket/scripts/next_ticket.py --check`
4. **R1 pre-implementation walls and ADR coherence:**
   [features/adr-coherence-and-walls.md](features/adr-coherence-and-walls.md) ->
   `python3 .agents/skills/verify-unpolar-architecture/scripts/verify_architecture.py r1-walls`

After `all` exits `0`, review `git diff origin/main...HEAD` (or `git diff`)
against three qualitative wall checks:

- **Producer before consumer:** every config key, Swift type, JSON field, or
  GitHub Actions runner/environment introduced or renamed in `docs/` or `docs/specs/` has a `Planned`
  or `Merged` R1 task whose `depends_on` edges ensure the consumer runs after it.
- **No accidental R2–R8 leakage in R1:** no `Planned` R1 card requires
  R3 Apple engine optimization (`OPT-01`), R4 cross-platform/non-Safari builds
  (`PLAT-01`), R5 custom model import (`BYOM-01`–`BYOM-07` / `077`) or Core ML
  ANE (`ANE-01`), R6 fine-tuning or training loops, R7 local pair collection
  (`LCOL-01`), or R8 paid automation (`PAID-01`/`EPH-01`), and no card of any
  release requires subscriptions, background developer collection, CloudKit
  sync, or in-app training (imported site documents `080`–`082a`, `SITE-02`,
  and `URL-01` are active in R1 per `ADR-0098`; ADR-0055 / ADR-0067 / ADR-0068
  / ADR-0081 / ADR-0087 / ADR-0088 / ADR-0089 / ADR-0091 / ADR-0098).
- **No external tooling or archival traps:** no `Planned` card requires `make check-scenarios`,
  Gherkin `.feature` runners, Buildkite, `et/unpolar/*` git origins, paid/unprovisioned CI hardware, or archiving `unpolar-architecture`.

## Evidence

Pass `--evidence-dir <dir>` to `all` (recommended:
`/tmp/verify-unpolar-architecture-proof`). Wait until after the final edit on
the branch so the recorded report reflects the pushed commit. Every suite logs
one summary line plus a JSON report at `<dir>/report.json`:

- `[doctor] OK (errors=0)`
- `[links] OK (errors=0)`
- `[specs] OK (errors=0)`
- `[dag] OK (errors=0)`
- `[r1-walls] OK (errors=0)`
- `next_ticket.py --check`: `OK: <N> cards validated, 0 errors (...)`

When opening or updating a trail change or PR, record the command run, its
exit code, observed error counts, `<dir>/report.json` summary, and any unavailable
remote/optional check (such as local `actionlint` when not installed).

## Cleanup

This skill edits nothing inside the repository and launches no background
processes. If you ran a disposable negative test copy (e.g. under
`/tmp/verify-unpolar-neg-test`), remove only the temporary repository copy when
finished and leave `/tmp/verify-unpolar-architecture-proof` intact as push evidence:

```sh
rm -rf /tmp/verify-unpolar-neg-test
```

## Helpers

- [`scripts/verify_architecture.py`](scripts/verify_architecture.py): Python 3 +
  Ruby stdlib verifier supporting `doctor`, `links`, `specs`, `dag`, `r1-walls`,
  and `all`, with `--root` and `--evidence-dir`.
- [`features/README.md`](features/README.md): index of all verified invariants
  and feature specs.
- [`../implement-next-r1-ticket/scripts/next_ticket.py`](../implement-next-r1-ticket/scripts/next_ticket.py):
  companion DAG & readiness validator invoked by the `dag` check and `--check`.
