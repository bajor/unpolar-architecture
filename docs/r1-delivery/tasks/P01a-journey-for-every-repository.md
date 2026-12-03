---
id: "P01a"
trail: P
repository: et/unpolar/unpolar-dss
depends_on: ["P01"]
status: Planned
---
# P01a. Let the journey record each repository's performance

**[user requirement, 2026-12-03 UTC]** The journey repository
`et/unpolar/unpolar-dss` records only performance from the product,
inference and training repositories: the path their performance took, where
it got worse and where it got better in inference time, memory and CPU use,
every speed and performance value, and every training metric. Nothing else
from those repositories enters it: no commit counts, code size, gate
results, review findings or agent cost. Every value is a result the
performance skills already wrote, never a new measurement (JRN-01). This
replaces the requirement of 2026-12-01 UTC that every repository record a
row of objective metrics of every kind.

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

- **Performance record**: what a chain cites. `check.py` maps each
  repository to its sources; no repository declares them:
  - `unpolar`: the `perf-check` records under `performance/measurements/`
    (PERF-09, [task P09](P09-device-performance-history.md));
  - `unpolar-inference` and `unpolar-training`: the `metrics-history`
    entries under `docs/measurements/history/` (HIST-01, tasks
    [069a](069a-inference-metrics-history.md) and
    [066f](066f-training-metrics-history.md));
  - `unpolar` and `unpolar-inference`: a dated measurement record that a
    value of `perf/budgets.yaml` or `contract/profiles.yaml` cites
    (BUDGET-03).

  A value that no record in the checkout holds, such as PERF-04's byte
  sizes, PERF-07's host timings or a nightly or release run kept only in
  Buildkite, is not in the journey: the pre-push hook can cite only what the
  checkout holds.
- **Value**: a statistic of a metric that its record compares with a
  baseline, a budget or a threshold, such as a p95 latency or a kernel peak;
  not a raw sample, a version or a digest.
- **Training metric**: a value of the training repository's metrics
  history. A trained model's measured quality ([section
  8.9](../../08-ml-architecture.md#89-measurement-against-the-original)) is
  not one: HIST-01 keeps it out of the history, and it is computed on a
  user's marks.
- **Baseline**: the baseline the record names (task P09, step 2); for a
  history entry, the newest earlier entry of the same history with the same
  host or device class, OS, tool versions and workload, after rule 5 of
  [section
  29.8](../../29-device-performance.md#298-validation-protocol-and-pass-or-fail).
- **Direction**: lower is better for time, memory, CPU time, energy, bytes,
  counts of work, terminations and relaunches, and divergence; higher is
  better for throughput. The journey's `AGENTS.md` lists each metric with
  its direction; a metric it does not list, such as a thermal state, has
  none.
- **Regression** and **improvement**: a value worse, or better, in its
  direction than its baseline by more than the threshold its record
  applies: `max_regression_pct` for a `perf-check` record, the threshold
  each history value records (tasks 066f and 069a). Example: with a
  threshold of 10%, a p95 latency of 120 ms against 100 ms is a regression
  (+20.0%), 95 ms is within the threshold (-5.0%) and 85 ms is an
  improvement (-15.0%). A value whose metric has no direction, whose
  baseline is 0 or not a number, or whose record applies no threshold is
  `unclassified`: its delta is recorded, and it is never called a regression
  or an improvement.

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

1. **One performance chain per repository.** A new entry is
   `journey/<YYYY-MM-DD>-<repo>-<to7>.md`, its Range line names the
   repository, and `journey/README.md` lists entries by repository.
   `scripts/check.py --covers <repo> <sha>` and `--last-end <repo>` read one
   repository's chain; without a repository they keep meaning
   `unpolar-architecture`. That chain is not a performance chain: its
   existing entries, registers and notes keep their format and pass
   unchanged, it gets no metrics rows, and its skill keeps its own git and
   token helpers. When the owner archives that repository (task P01), its
   chain closes with one entry saying so.
2. **Metrics rows.** `metrics/<repo>.csv` holds one row for every value of
   every `perf-check` record or history entry the range added, failing runs
   included, never a selection. A helper writes the rows; no one edits them
   by hand. The columns are fixed, and no repository adds one:
   - the row ID `<repo>:<to7>:<n>`, unique across the journey, the range's
     first and last commit, and the last commit's author date (UTC);
   - the record's path and the commit it measured;
   - the device or host class, never a device identifier, the workload or
     command, the metric, its unit and its direction;
   - the value, its baseline value and baseline record, the delta in percent
     and the threshold the record applies;
   - the record's own outcome (pass, fail, blocked, not applicable, or none
     for a history entry) and the verdict: regression, improvement, within
     threshold, unclassified, or new baseline when the record starts one or
     no comparable earlier value exists.

   A range that added no record has one row, `no record` with its reason,
   such as an evidence-only range. A value that could not be measured is
   `blocked` with its reason.
3. **Performance entry format.** Add it, with the list of metric
   directions, to the journey's `AGENTS.md`, and say there that the R1
   chains record performance only while the architecture chain keeps its
   format. Under the Range and record-count lines an entry has these
   sections and no other:
   - `## Path`: at most 5 tagged bullets on what the range did to
     performance and why, citing commits and row IDs, naming any pin the
     range moved (the sites package or the inference tag) and every
     budget-cited measurement record it added; or "None".
   - `## Regressions` and `## Improvements`: one bullet per row with that
     verdict, citing the row ID and the commit or pin move it is attributed
     to, tagged **[verified]** when a record measured that commit and
     **[interpretation]** otherwise; or "None".
   - `## Failed and blocked`: each record whose own outcome is fail or
     blocked, failing runs before a fix included; or "None".
   - `## Evidence`: the charts and slide images added or regenerated.

   A register item or topic-note entry that a performance entry adds cites
   at least one of its row IDs. The check reads structure and citations,
   not meaning, so the skill writes Path, register items and notes from the
   cited rows only.
4. **Shared helpers.** This repository's `scripts/` holds the helpers every
   performance chain calls, each taking `--repo`: a facts helper that lists
   the range's commits, pin moves and the records it added; the metrics
   helper; a charts helper drawing each metric per device or host class and
   workload across the chain, with regressions and improvements marked; and
   the slide-image helper `snap.py`, copied from the architecture skill at
   `e7727dc`. The architecture skill keeps its own copy until that
   repository is archived (task P01); no other repository carries one.
5. **Check.** For a performance chain `check.py` also fails when an entry
   has a section outside the format or no metrics rows; a row has a column
   outside the format, or neither a source nor `no record` or `blocked` with
   a reason; a verdict does not follow from the row's value, baseline,
   direction and threshold; a regression or improvement row is not listed in
   its section, or a bullet there cites a row with another verdict; or a
   register item or note entry it added cites none of its rows. With
   `--source <checkout>` it also fails when a `perf-check` record or history
   entry the range added has no rows, a cited record is missing or holds
   other values, or Path does not name a budget-cited measurement record
   the range added.

## Verification and evidence

Fixture journeys with two performance chains: a gap in one chain fails only
that repository; an entry without rows fails; an entry with a `## Cost`
section fails; a row with a `tokens` column fails; a regression row missing
from `## Regressions` fails; an improvement bullet citing a regression row
fails; a verdict that its value, baseline, direction and threshold
contradict fails; a lesson citing none of the entry's rows fails; `blocked`
and `no record` with a reason pass. The existing architecture entries pass
unchanged.

## Stop conditions

No estimate, and no value without the record that holds it; a value that
cannot be read is `blocked`. No measurement by the journey and no threshold
it invents. No column, section or register item outside performance. No
value from a user's data or a user's model and no device identifier: the
talk is public. No rewrite of existing entries or register IDs (the
journey's rule 5). No product code.

## Acceptance

- `check.py --covers <sha>` and `--covers unpolar-architecture <sha>` pass
  for the architecture's last recorded commit, and `--covers <other repo>
  <unrecorded commit>` fails naming the repository.
- A performance entry with a section, or a row with a column, outside the
  format fails, naming it; so do a regression row the entry does not list
  and a register item citing none of the entry's rows.
- With `--source`, a record the range added without rows, and a row whose
  value differs from its record, each fail.
- The helpers run with `--repo` from another repository's checkout and write
  only into the journey repository.
