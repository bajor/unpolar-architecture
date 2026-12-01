# Journey entry

A journey entry tells the talk author what one range of architecture commits
delivered, why, what it cost in agent tokens and what went wrong, with a source
for every claim. Entries chain: each starts where the previous one ended.

## Sub-features

- `entry-facts` gathers commits, file changes, ADRs, measurements, checkpoints
  and token usage for the range.
- `entry-intent` reads why the work was done from commit bodies and checkpoints.
- `entry-write` writes the entry in the format the journey `AGENTS.md` defines.
- `entry-index` lists the entry, in order, in `journey/README.md`.

## How to get to it (user POV)

- Open <https://entire.com/et/unpolar/unpolar-dss/files/journey/README.md> and
  choose the newest entry.
- In a checkout, open `journey/README.md`.

## Driving it with the skill helpers

Preconditions:

- The doctor printed `next range: <from>..<to>`.
- `$SCRATCH` is a scratch directory of this session, not a repository.

- **Facts.** Run
  `python3 $S/facts.py . <from>..<to> --tokens > "$SCRATCH/facts.md"`.
  The file starts with `## Facts:` and lists every commit of the range.
- **Intent.** Run `git log --format='%h %s%n%n%b' <from>..<to>` (use `<to>`
  alone when `<from>` is `root`), and for each checkpoint ID in the facts run
  `entire checkpoint explain <id> --short --no-pager`. Note the stated reasons,
  what was rejected and the review findings.
- **Write.** Create `~/unpolar-dss/journey/<YYYY-MM-DD>-<to7>.md` in the
  entry format of `~/unpolar-dss/AGENTS.md`, with the date the range's last
  commit was authored (UTC). Its `- Range:` line holds `<from>` and `<to>`
  exactly as the doctor printed them.
- **Index.** Append a link to the entry as the last item of
  `~/unpolar-dss/journey/README.md`.
- **Proof.** Run `python3 ~/unpolar-dss/scripts/check.py --covers <to>`. It
  prints `ok: <n> Markdown files, <m> journey entries` and exits 0.

## Gotchas

- An entry is a record, not a changelog: name what changed in the
  architecture's meaning and why. Do not list every commit; the facts sheet is
  scratch.
- The check fails when an entry's start differs from the previous entry's end.
  Never edit an older entry's range to make it pass.
- A range made only of review fixes is still recorded. Review findings are
  failure evidence (`registers.md`).
