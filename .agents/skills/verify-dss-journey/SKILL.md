---
name: verify-dss-journey
description: "Verification skill for unpolar-architecture. Run it before every push of this repository, and whenever the user asks to record the project's progress, failures or lessons. It records the pushed commit range in the unpolar-dss repository (https://entire.com/et/unpolar/unpolar-dss) as progress, decisions, failures, lessons and dated topic notes with evidence (charts from git history, slide images of text diagrams, Entire token usage), then proves the record is complete and continuous with that repository's check. The material is the source for a Data Science Summit talk (https://ml.dssconf.pl)."
---

# Verify the DSS journey record

This skill keeps a continuous, evidence-backed record of how unpolar's
architecture was built: what each push delivered, which decisions were
reversed and why, what failed, and what the project learned. The record lives
in a separate repository so that the architecture repository stays the
product's documentation, and so that the talk material can grow without
touching it.

- Journey repository: <https://entire.com/et/unpolar/unpolar-dss>
  (clone URL `entire://aws-eu-central-1.entire.io/et/unpolar/unpolar-dss`,
  private, project `unpolar`).
- Talk target: Data Science Summit, <https://ml.dssconf.pl>, call for speakers
  at <https://ml.dssconf.pl/cfp>.
- Entry format and content rules: `AGENTS.md` in the journey repository. That
  file is their one home; this skill does not restate them.
- Feature map: [features/README.md](features/README.md).

It is a verification skill: the push gate in the owner's instructions
(section 7, "Verification skills przed publikacją") finds it before every
push. A push without a journey entry for its range fails this skill.

## When to run

- Before `git push` of unpolar-architecture, after the final commit and any
  rebase. The range to record is `<last recorded commit>..HEAD`; the doctor
  prints it.
- When the user asks to record progress, failures, lessons or talk material.
- Skip only when the doctor prints `next range: none` (HEAD is recorded).

## Launch

There is no server. The instance is the journey checkout, by default
`~/unpolar-dss` (override with `DSS_DIR`).

1. If the checkout is missing, run
   `entire repo clone /et/unpolar/unpolar-dss ~/unpolar-dss`.
2. Run `git -C ~/unpolar-dss pull --ff-only`. It must fast-forward or report
   "Already up to date". Until the journey's first push the remote has no
   `main`, and pull reports "no such ref was fetched"; that is expected only
   then.
3. Ready means the doctor exits 0.

Isolation: one checkout serves one recording at a time. If the checkout has
uncommitted changes you did not make, stop and ask the user; another session
may be recording.

## Doctor

Run from the root of unpolar-architecture:

```sh
python3 .agents/skills/verify-dss-journey/scripts/doctor.py
```

It changes nothing. It prints one `ok` or `FAIL` line per check (Python
version, both checkouts and their origins, `entire` login, headless browser)
and the range the next entry must cover, then exits 1 on any `FAIL`. Run it
first, and again whenever something looks off.

## Drive

Record one push in this order. Each step's commands, proof and traps are in
the linked feature file.

1. Doctor. Note the printed `next range: <from>..<to>`.
2. Gather facts and intent, then write the entry and add it to the index:
   [journey entry](features/journey-entry.md).
3. Add new failures and lessons, or new evidence to existing ones:
   [registers](features/registers.md).
4. Add a dated entry to every topic note the range taught something new, or
   start a note for a new topic: [topic notes](features/topic-notes.md).
5. Regenerate the charts and render any new slide images:
   [evidence images](features/evidence-images.md).
6. Update the talk outline when the story changed:
   [talk material](features/talk-material.md).
7. Verify:
   `python3 ~/unpolar-dss/scripts/check.py --covers "$(git rev-parse HEAD)"`
   must print `ok: ...` and exit 0. Fix every finding; never weaken the check.
8. Commit in the journey repository with the subject
   `Record <from7>..<to7>: <what the range was about>`.
9. Push unpolar-architecture. Only after that push succeeds, run
   `git -C ~/unpolar-dss push origin main`, so an entry never names a commit
   the architecture remote lacks. If the architecture push is rejected, rebase,
   then repeat from step 1: the range end changed, so amend the entry.

## Evidence

Proof standards for every entry and register item:

- Each claim carries a tag, as in the architecture repository:
  **[verified]** with its source, **[measured]** from command output,
  **[interpretation]** for a judgment. A source is a commit SHA, an Entire
  checkpoint ID, a file path at a named commit, a measurement folder or a
  command shown next to its result.
- Numbers come from helper or command output in this run. Never estimate.
  Token totals state their coverage ("N of M checkpoints").
- Quote at most 25 words from a commit body or checkpoint intent. Never copy
  transcripts, e-mail addresses, credentials or tokens. The journey
  repository is private, but the talk is public.
- Images are committed under `assets/` of the journey repository: SVG for the
  Entire viewer, PNG for slides. Look at every new PNG (open the image in your
  agent harness) before linking it.
- The proof of a run is the journey commit itself: the entry, the register
  changes and the assets, plus `check.py --covers` exiting 0.

## Cleanup

- Delete your scratch files (the facts sheet). `snap.py` removes its temporary
  browser profile and waits for the browser to exit, so no process remains.
- Never delete or rewrite files under `journey/`, `assets/`, `lessons.md` or
  `failures.md` to tidy up. They are the evidence. Correct a wrong claim with a
  new commit that says what changed.
- After cleanup, confirm the proof survived:
  `git -C ~/unpolar-dss show --stat HEAD` lists the entry and its assets.

## Helpers

All helpers use the Python standard library only and live in `scripts/`.

| Helper | Invocation | Output |
|---|---|---|
| `doctor.py` | `python3 .agents/skills/verify-dss-journey/scripts/doctor.py` | readiness lines and the next range; exit 1 on failure |
| `facts.py` | `python3 .agents/skills/verify-dss-journey/scripts/facts.py . <from>..<to> --tokens` | Markdown fact sheet: commits, file changes, new ADRs and measurements, checkpoints, token usage, hints |
| `charts.py` | `python3 .agents/skills/verify-dss-journey/scripts/charts.py . ~/unpolar-dss/assets/charts` | three SVG charts and `history.csv` |
| `snap.py` | `python3 .agents/skills/verify-dss-journey/scripts/snap.py svg\|block\|text ...` | PNG slide images; run without arguments for usage |
| `check.py` | `python3 ~/unpolar-dss/scripts/check.py [--covers <sha>\|--last-end]` | the journey repository's own gate; lives there |

## Gotchas

- Pushes made without this skill are not lost: the next run's range starts at
  the last recorded commit and covers them.
- If the doctor's range ends with `(history rewritten ...)`, the last
  recorded commit is no longer an ancestor of HEAD. Record that range anyway:
  `<old>..<new>` lists the commits HEAD has and the old one lacks. Record the
  rewrite in `failures.md`. If the doctor fails because the old commit is not
  in this clone, ask the user before going on.
- `facts.py` hints mark review fixes by subject and new ADRs and
  measurements by path. No hint marks a reversed decision: keyword guesses
  caught 9 of the 18 known reversals with 5 false alarms in 8 non-reversals
  (measured 2026-12-01), so read every commit body of the range instead.
- Checkpoint token data exists only for checkpoints stored on this machine.
  On 2026-12-01 that was 33 of the 180 checkpoints the history references.
- Use `entire checkpoint explain <id> --short`. `--full` and `--transcript`
  dump whole transcripts: slow, costly to read and a privacy risk.
- `snap.py` passes `--no-sandbox` because Ubuntu 23.10+ blocks the user
  namespaces Chromium's sandbox needs. It only ever opens local files it wrote.
