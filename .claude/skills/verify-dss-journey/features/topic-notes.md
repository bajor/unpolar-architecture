# Topic notes

A topic note collects what the project learned about one technical subject as
dated entries, in the order the project learned it, so the talk author can
show how the understanding changed and when. The first note is
<https://entire.com/et/unpolar/unpolar-dss/files/notes/on-device-memory.md>.

## Sub-features

- `note-append` adds a dated entry to a note when a recorded range teaches
  something new about its topic.
- `note-create` starts a note, with an H1 and a scope paragraph, for a topic
  that has no note yet.
- `note-index` lists every note in `notes/README.md`.

## How to get to it (user POV)

- Open <https://entire.com/et/unpolar/unpolar-dss/files/notes/README.md> and
  choose a topic.
- Follow a `Details` link from a failure or lesson item.

## Driving it with the skill helpers

Preconditions:

- The entry for the range is written (`journey-entry.md`), so its file name
  is known.

- **Find topics.** Read the facts sheet for new measurement folders, commits
  hinted `measurement`, and commit bodies that correct or withdraw an earlier
  claim. List the notes with `ls ~/unpolar-dss/notes/` and pick the note each
  finding belongs to.
- **Append.** Add a section `## <YYYY-MM-DD>: <what was learned>` at its date
  position, normally the end. The heading date is when the project learned it:
  a measurement's capture date, otherwise the author date (UTC) of the commit
  that recorded it. The first line under the heading is
  `- Recorded: <today, UTC> in [<entry title>](../journey/<entry file>)`,
  then `- Source:` and the tagged facts, as the journey `AGENTS.md` defines.
- **Start a note.** Create `~/unpolar-dss/notes/<topic-slug>.md` with an H1
  and one scope paragraph, and add a link to it in `notes/README.md`.
- **Proof.** `python3 ~/unpolar-dss/scripts/check.py` exits 0. It fails on an
  entry heading without a valid date, entries out of date order, a missing
  `Recorded` line or one dated before the heading, and a note missing from
  the index.

## Gotchas

- Entries are never rewritten. A correction is a new dated entry that says
  what the earlier one got wrong; the note then shows the correction as part
  of the story.
- The two dates differ for history recorded late. On 2026-12-01 every entry
  of the memory note was recorded weeks after it was learned.
- A note explains a topic; a failure item says what went wrong. Link between
  them instead of copying paragraphs.
