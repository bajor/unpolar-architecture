---
id: "P01a"
trail: P
repository: et/unpolar/unpolar-dss
depends_on: ["P01"]
status: Planned
---
# P01a. Let the journey record each repository's performance

**[user requirement, 2026-12-03 UTC]** The journey repository
`et/unpolar/unpolar-dss` records only performance from the R1 repositories:
the path their performance took, where it got worse and where it got better
in inference time, memory and CPU use, every speed and performance value,
and every training metric. No other value from them enters it: no commit
counts, code size, gate results, review findings or agent cost. Every value
is a result the performance skills already wrote, never a new measurement
(JRN-01). This replaces the requirement of 2026-12-01 UTC that every
repository record a row of objective metrics of every kind.

**[user requirement, 2026-12-03 UTC]** Each entry also tells the story
behind the numbers, so the owner can rebuild it later: what changed and in
which commits, and why performance got worse or better, with code fragments
and screenshots where they show it. Numbers alone are not enough. This
widens the requirement above from values to the commits and causes behind
them; the values it excludes stay out. The owner then dropped screenshots
where they cannot be made or add nothing, and asked that the output of the
performance tests run after each change be recorded instead.

**[design choice]** This card makes the journey accept one performance chain
per repository; cards P03c, 066g and 066h then give the product, inference
and training repositories their skills right after each is created. The
sites repository gets no chain: it writes no performance record, and the
plugins it publishes are measured in the product that pins them, by PERF-04's
byte caps on the built extension and by the `perf-check` workloads that run
them. Its follow-up and P03c wait for this card, and 066g and 066h wait for
its follow-up.

## Terms

**[design choice]**

- **Performance record**: a file whose values a chain cites. `check.py`
  maps each repository to its records; no repository declares them:
  - `unpolar`: every record under `performance/measurements/` (PERF-09 and
    PERF-10, [task P09](P09-device-performance-history.md));
  - `unpolar-inference` and `unpolar-training`: the `metrics-history`
    entries under `docs/measurements/history/` (HIST-01, tasks
    [069a](069a-inference-metrics-history.md) and
    [066f](066f-training-metrics-history.md)).
- **Budget-cited record**: a dated measurement record that a value of
  `perf/budgets.yaml` (`unpolar`) or `contract/profiles.yaml`
  (`unpolar-inference`) cites (BUDGET-03). It has no rows; the entry's Path
  names it.
- A value that no record in the checkout holds, such as PERF-04's byte
  sizes, PERF-07's host timings or a nightly or release run kept only in
  Buildkite, is not in the journey: the pre-push hook can cite only what the
  checkout holds.
- **Value**: a measured statistic of a metric, such as a p95 latency or a
  kernel peak; not a raw sample, a version, a digest, or a budget or
  envelope setting.
- **Record fields**: each value in a performance record carries `metric`,
  `statistic`, `unit`, `value`, `command`, `threshold_pct` and, where the
  record has a baseline, `baseline_record` and `baseline_value`; each
  record carries its `outcome` where its gate gives one. `command` is the
  command that reproduces the value at the measured commit, which HIST-01
  calls the value's source. `threshold_pct` is the metric's
  `max_regression_pct` budget in a `perf-check` record (section 29.8) and
  the measured noise band in a history entry (tasks 066f and 069a), or
  `none`. A `perf-check` record with a value past its threshold, either
  way, also carries `cause`: the commit or pin move its investigation
  attributes the change to, how it showed that, such as a rerun at the
  parent commit or a profile, what it found and the profile file it saved;
  or `unknown` with what it tried. This list is the one home of the fields;
  tasks P09, 066f and 069a write them, and this card's fixtures use them.
- **Training metric**: a value of the training repository's metrics
  history. A trained model's measured quality ([section
  8.9](../../08-ml-architecture.md#89-measurement-against-the-original)) is
  not one: HIST-01 keeps it out of the history, and its gating statistics
  are computed on a user's marked test pairs.
- **Baseline**: the `baseline_record` a value names. A history entry names
  the newest earlier entry on `main`'s ancestry of the same history with the
  same host or device class, OS, tool versions and workload, as task P09's
  step 2 picks a device baseline.
- **Direction**: whether a metric is better lower or higher. The journey's
  `AGENTS.md` lists each metric with its direction, starting with lower for
  time, memory, CPU time, energy, bytes, counts of work, terminations,
  relaunches and divergence, and higher for throughput. A metric not on the
  list, such as a thermal state, has none.
- **Verdict**, decided in this order:
  1. `none` for a `no record` or `blocked` row;
  2. `new baseline` when the value names no baseline;
  3. `unclassified` when the metric has no direction, the baseline is 0 or
     not a number, or the threshold is `none`; the delta is then empty;
  4. otherwise `regression` or `improvement` when the value is worse, or
     better, in its direction than its baseline by more than its
     `threshold_pct`, and `within threshold` when it is not. Example: with
     a threshold of 10%, a p95 latency of 120 ms against 100 ms is a
     regression (+20.0%), 95 ms is within the threshold (-5.0%) and 85 ms
     is an improvement (-15.0%).

## Read first

- [Agent protocol](../agent-protocol.md)
- [JRN-01](../../20-enforcement.md#203-gate-catalog)
- The journey's rules and gate as of its commit `adf6a45`:
  <https://entire.com/et/unpolar/unpolar-dss/files/AGENTS.md> and
  `scripts/check.py`
- The architecture repository's skill and helpers as of `e7727dc`:
  <https://entire.com/et/unpolar/unpolar-architecture/files/.agents/skills/verify-dss-journey/SKILL.md>
- What the performance records hold: [section
  29.7](../../29-device-performance.md#297-metrics-and-benchmarks) and tasks
  P09, 066f and 069a

## Dependencies

- P01: the product repository and its imported architecture. The
  `unpolar-architecture` repository keeps its pushes, and its chain, until the
  owner authorizes its archival there.

## Deliver

1. **One performance chain per repository.** A new entry of a performance
   chain is `journey/<YYYY-MM-DD>-<repo>-<to7>.md`, and `journey/README.md`
   lists entries by repository. `scripts/check.py --covers <repo> <sha>` and
   `--last-end <repo>` read one repository's chain; without a repository
   they keep meaning `unpolar-architecture`. That chain is not a performance
   chain: its entries keep their names and format, its existing entries,
   registers and notes pass unchanged, it gets no metrics rows, and its
   skill keeps its own git and token helpers. When the owner archives that
   repository (task P01), its chain closes with one entry saying so.
2. **Metrics rows.** `metrics/<repo>.csv` holds one row for every value of
   every performance record the range added, failing runs included, never a
   selection. A helper writes the rows from the record fields; no one edits
   them by hand. The columns are fixed, and no repository adds one:
   - the row ID `<repo>:<to7>:<n>`, unique across the journey, the range's
     first and last commit, and the last commit's author date (UTC);
   - the record's path and the commit it measured;
   - the device or host class, never a device identifier, the workload or
     command, the metric, its statistic, unit and direction;
   - the value, its baseline value and baseline record, the delta in
     percent and the threshold;
   - the record's outcome, or `none` when it has none, and the verdict.

   A range that added no record has one row, `no record` with its reason,
   such as an evidence-only range. A value that could not be measured is a
   `blocked` row with its reason.
3. **Performance entry format.** Add it, with the list of metric
   directions and the rules for excerpts and images, to the journey's
   `AGENTS.md`, and say there that the R1 chains record performance and the
   story behind it while the architecture chain keeps its format. Amend the
   journey's rule 3 there: in a performance entry, a SHA is a commit of the
   entry's repository. An entry starts with its H1 and two lines:
   `- Range:` with the repository and both full SHAs, or `root` and the
   last SHA for its first entry, and `- Records:` with the number of
   records and rows it cites. Then it has these sections, in this order,
   and no other:
   - `## Path`: at most 8 tagged bullets that tell, in the order it
     happened, what the range did to performance and why, citing commits
     and row IDs, naming any pin the range moved (the sites package or the
     inference tag) and every budget-cited record the range added; or
     "None".
   - `## Changes`: every commit of the range, oldest first: its short SHA,
     its subject and its Entire checkpoint ID when it has one; what it
     changed and why, from its message, diff and checkpoint, tagged
     **[verified]** with the SHA; and the row IDs of the records that
     measured it, or "no record measured it". Consecutive commits with one
     purpose may share a bullet that names each SHA.
   - `## Regressions` and `## Improvements`: one `###` write-up per group
     of rows that one explanation covers, or "None". A write-up starts
     with four lines:
     - `- Rows:` the row IDs it explains. Each row with the section's
       verdict is on the Rows line of exactly one write-up of that section,
       and a Rows line names no row with another verdict; the prose may
       cite any row.
     - `- Commits:` each commit the change is attributed to: a commit
       after the one the baseline measured and up to the measured one, in
       this range or an earlier one; an earlier commit links the entry
       whose Changes names it. For a pin move it is the commit that moved the
       pin, with both pinned versions. When no commit can be named, it is
       `unknown` with those two commits. A commit is tagged **[verified]**
       when a cited record's `cause` shows the attribution, or when it is
       the only commit between those two that is not evidence-only, so the
       delta spans it alone; and **[interpretation]** otherwise.
     - `- Why:` the cause, tagged **[verified]** when a cited record's
       `cause` shows it and **[interpretation]** when it is read from the
       diff; or `unknown` with what was tried.
     - `- Reproduce:` inline commands that rerun the delta: check out the
       commit the baseline measured and the measured commit, and run each
       cited value's `command` at both; for each commit Commits names, the
       same at that commit and its parent.

     Then, where they explain the cause, excerpts and images.
   - `## Failed and blocked`: each record whose outcome is fail or blocked,
     failing runs before a fix included, with the commit that fixed it if
     the range holds one, and each `blocked` row; or "None".
   - `## Evidence`: the charts and slide images added or regenerated.

   An **excerpt** is a fenced block of at most 20 contiguous lines, the
   length of one slide, copied unchanged from one source named on the line
   above it: a hunk of `git show <sha> -- <path>`, with its `+`, `-` and
   space prefixes, or the file `<path>` at `<sha>`, for a commit that
   Changes or Commits names; a performance record that a cited row names,
   which holds the test run's raw samples, statistics and outcome; or a
   profile file that a cited record's `cause` names. Its info string names
   its language, such as `diff` or `swift`, never `text`, so the 80-column
   rule for `text` diagrams does not apply to it. Every fenced block in a
   performance entry is an excerpt; Reproduce commands are inline. The
   journey's rules 1 and 4 change for excerpts: an excerpt may hold an em
   dash or more than 25 words, because it must match its source, and the
   check skips excerpts when it looks for em dashes and register IDs. An
   excerpt holds no **identifier**: an e-mail address, a path under
   `/Users/` or `/home/`, a UUID (8, 4, 4, 4 and 12 hex digits joined by
   dashes), or a device identifier of 8 hex digits, a dash and 16 hex
   digits. Commit SHAs and digests are allowed.

   An **image** is rendered by the journey's helpers from text the check
   reads: a chart from the metrics rows, or a slide image of an excerpt,
   which `snap.py text` renders from standard input. Its row in
   `assets/README.md` names the helper and that text. The journey copies no
   screenshot or profile view: pixels can show a device name or a user's
   data that no check can read. Example: a write-up attributing a 23%
   slower list scroll to commit `abc1234` shows the 12-line hunk of
   `abc1234` that made paging read the whole history, the five heaviest
   call paths of the record's profile file and the scroll chart; it passes.
   The same write-up with an Instruments screenshot fails: no
   `assets/README.md` row names a helper and text for that image.

   A register item or topic-note entry that a performance entry adds cites
   at least one of its row IDs. The check reads structure and citations,
   not meaning, so the skill writes the prose only from the cited rows, the
   commits' messages, diffs and checkpoints, and the records' `cause`.
4. **Shared helpers.** This repository's `scripts/` holds the helpers every
   performance chain calls, each taking `--repo`: a facts helper that lists
   the range's commits with their subjects, messages, changed paths and
   checkpoint IDs, its pin moves and the records it added; the metrics
   helper; a charts helper drawing each metric per device or host class and
   workload across the chain, with regressions and improvements marked and
   labelled with the commit each row measured; and the slide-image helper
   `snap.py`, which renders charts and excerpts, copied from the
   architecture skill at `e7727dc`. The architecture skill keeps its own
   copy until that repository is archived (task P01); no other repository
   carries one.
5. **Check.** For a performance chain `check.py` also fails when:
   - an entry has a header line or section outside the format or out of
     its order, a Path of more than 8 bullets, or no metrics rows;
   - a row has a column outside the format, or neither a record path nor
     `no record` or `blocked` with a reason, or a verdict that does not
     follow from the rules above;
   - a regression or improvement row is not on the Rows line of exactly
     one write-up of its section, a Rows line names a row with another
     verdict, or a write-up lacks one of its four lines;
   - an excerpt is longer than 20 lines, lacks its source line, has `text`
     as its info string or holds an identifier;
   - an image has no `assets/README.md` row naming its helper and text;
   - a register item or note entry it added cites none of its rows.

   With `--source <checkout>` it also fails when `## Changes` does not name
   a commit of the range; an excerpt is not a contiguous run of lines of
   its source; a Reproduce line lacks the commit the baseline measured, the
   measured commit, a commit that Commits names or a cited value's
   `command`; a performance record the range added has no rows; a cited
   record is missing or holds other values; or Path does not name a
   budget-cited record the range added.

## Verification and evidence

Fixture journeys with two performance chains, their records written with
the record fields:

- Fail: a gap in one chain, failing only that repository; an entry without
  rows; an entry with a `## Cost` section; a row with a `tokens` column; a
  regression row on no Rows line or on two; an improvement write-up whose
  Rows line names a regression row; a write-up without `- Rows:`,
  `- Why:` or `- Reproduce:`; a 21-line excerpt, an excerpt without its
  source line and excerpts holding a `/Users/<name>/` path or a UUID; an
  image without its `assets/README.md` row; a verdict the rules
  contradict; a lesson citing none of the entry's rows.
- Pass: `blocked` and `no record` rows with a reason; a write-up whose
  Commits and Why are `unknown`; an excerpt holding an em dash, a full
  commit SHA and an `F-16` string.
- Fail with `--source`: a record the range added without rows; a row whose
  value differs from its record; a commit missing from `## Changes`; an
  excerpt that is not in its source; a Reproduce line without the commit
  the baseline measured.
- The existing architecture entries pass unchanged.

## Stop conditions

No estimate, and no value without the record that holds it; a value that
cannot be read is `blocked`. No measurement by the journey and no threshold
it invents, and no cause it invents: a cause no record shows is
**[interpretation]** or `unknown`. No column, section or register item
outside performance and the commits behind it. No value, excerpt or image
from a user's data or a user's model, no device name or identifier, and no
screenshot: the talk is public. No rewrite of existing entries or register
IDs (the journey's rule 5). No product code.

## Acceptance

- `check.py --covers <sha>` and `--covers unpolar-architecture <sha>` pass
  for the architecture's last recorded commit, and `--covers <other repo>
  <unrecorded commit>` fails naming the repository.
- A performance entry with a section, or a row with a column, outside the
  format fails, naming it; so do a regression row the entry does not list
  and a register item citing none of the entry's rows.
- A regression write-up without its Why or Reproduce line, a row on two
  write-ups, an excerpt over 20 lines or holding an identifier, and an
  image without its `assets/README.md` row each fail, naming it; an
  excerpt holding an em dash and a commit SHA passes.
- With `--source`, a record the range added without rows, a row whose value
  differs from its record, a commit missing from `## Changes`, an excerpt
  that is not in its source and a Reproduce line without the commit the
  baseline measured each fail.
- The helpers run with `--repo` from another repository's checkout and write
  only into the journey repository.
