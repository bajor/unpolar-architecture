# Talk material

The talk material turns the registers into a submission and a talk: an
abstract for the Data Science Summit call for speakers
(<https://ml.dssconf.pl/cfp>) and an outline that maps each part of a 35 to
40 minute talk to lessons, failures and images.

## Sub-features

- `abstract` keeps the title, abstract, takeaways and track choice current.
- `outline` keeps the timed outline and its links to `L-NN`, `F-NN` and images.

## How to get to it (user POV)

- Open <https://entire.com/et/unpolar/unpolar-dss/files/talk/abstract.md> or
  <https://entire.com/et/unpolar/unpolar-dss/files/talk/outline.md>.

## Driving it with the skill helpers

Preconditions:

- The registers are updated for the range (`registers.md`).

- **Decide.** If the range added a failure or lesson that is stronger evidence
  for a section of the outline, or a new section, edit `talk/outline.md`.
  Otherwise leave the talk files unchanged and say so in the entry.
- **Abstract.** Change `talk/abstract.md` only when the thesis or a takeaway
  changes. Keep the format the call for speakers asks for, as recorded in that
  file.
- **Proof.** `python3 ~/unpolar-dss/scripts/check.py` exits 0, so every
  `L-NN`, `F-NN` and image the outline cites exists.

## Gotchas

- The conference prefers English, and the call for speakers wants topics not
  presented before. Record any earlier presentation of this material in the
  abstract.
- The talk is public. Check every quote and number against the Evidence rules
  in `SKILL.md` before it goes on a slide.
- Timings must add up to the slot: 35 to 40 minutes including questions for a
  live talk (as read on 2026-12-01).
