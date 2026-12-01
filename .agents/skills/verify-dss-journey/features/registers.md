# Registers

The registers give the talk author two stable lists to build slides from:
`failures.md` (what went wrong or was reversed) and `lessons.md` (what the
project learned). Each item has an ID, its evidence and the entries that
support it, so a slide can cite it.

## Sub-features

- `failure-add` adds a failure or reversal as `## F-NN`.
- `lesson-add` adds a lesson as `## L-NN`, citing the failures or progress it
  rests on.
- `register-evidence` adds new evidence to an existing item instead of a
  duplicate.

## How to get to it (user POV)

- Open <https://entire.com/et/unpolar/unpolar-dss/files/failures.md> or
  <https://entire.com/et/unpolar/unpolar-dss/files/lessons.md>.
- Follow an `F-NN` or `L-NN` link from a journey entry or the talk outline.

## Driving it with the skill helpers

Preconditions:

- The entry for the range is written (`journey-entry.md`).

- **Find candidates.** Read every commit body of the range for decisions
  it reverses, and the facts sheet rows hinted `review-fix`, the new
  measurement folders and the review commits' bodies.
  Confirm each candidate in the commit body or ADR before using it.
- **Reuse first.** Search both registers for the same cause:
  `grep -n "^## " ~/unpolar-dss/failures.md ~/unpolar-dss/lessons.md`. Add
  evidence to an existing item when the cause matches.
- **Add.** Give a new item the next free number. Fill the fields the journey
  `AGENTS.md` lists for that register.
- **Link.** In the entry, cite the IDs it adds or extends, e.g.
  `[F-03](../failures.md#f-03)`.
- **Proof.** `python3 ~/unpolar-dss/scripts/check.py` exits 0. It fails on an
  ID used but not defined, or defined twice.

## Gotchas

- A lesson without evidence is an opinion. Tag it **[interpretation]** or drop
  it.
- Do not renumber items. Slides and entries cite the IDs.
- A reversal is a failure only when the first decision was made without
  evidence that existed or could have existed then. Otherwise record it as
  learning, and say which new evidence changed the decision.
