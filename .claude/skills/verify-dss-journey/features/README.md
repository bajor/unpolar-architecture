# DSS journey verification map

This directory is the maintained source for verifying what the journey
repository (<https://entire.com/et/unpolar/unpolar-dss>) shows its reader: the
talk author preparing a Data Science Summit talk. Read this index, then use the
matching feature file as the recipe.

## Baseline preconditions

- unpolar-architecture is checked out, with the commits to push already made.
- The journey repository is checked out at `~/unpolar-dss` (or `$DSS_DIR`) and
  fast-forwarded to `origin/main`.
- `python3 .claude/skills/verify-dss-journey/scripts/doctor.py` exits 0 and
  prints the next range.

## Driving conventions

- Run every command from the root of unpolar-architecture unless a step says
  otherwise. `$S` stands for `.claude/skills/verify-dss-journey/scripts`.
- `<from>` and `<to>` are the full SHAs the doctor printed.
- Write to the journey repository only. Never edit unpolar-architecture while
  recording; the range would no longer match.
- Treat every command as literal.

## Proof and skip reporting

- The proof of a feature is the file in the journey repository plus
  `python3 ~/unpolar-dss/scripts/check.py --covers <to>` exiting 0.
- A step that cannot run (no browser, no `entire` login) is reported with the
  command and the unmet precondition, and the entry says which evidence is
  missing. Never fill the gap with estimates.

## Feature entry contract

Each feature file has an H1 and one paragraph, then exactly four H2 sections:
`Sub-features`, `How to get to it (user POV)`, `Driving it with the skill
helpers` (starting with `Preconditions:`) and `Gotchas`.

## Features

- [Journey entry](journey-entry.md): one entry per recorded range, listed in
  the journey index.
- [Registers](registers.md): the failures and lessons registers with their IDs.
- [Evidence images](evidence-images.md): charts from git history and slide
  images of text diagrams.
- [Topic notes](topic-notes.md): dated entries on one technical topic each,
  in the order the project learned them.
- [Talk material](talk-material.md): the abstract and the outline for the
  conference talk.
