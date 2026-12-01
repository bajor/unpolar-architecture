# Evidence images

Evidence images give the talk author slide-ready pictures that come from the
repository itself: charts of the project's pace and growth, and the
architecture's own text diagrams rendered as images. SVG files are for viewing
in Entire; PNG files are for slides.

## Sub-features

- `charts` redraws the history charts and their data table.
- `chart-png` rasterizes each chart for slides.
- `diagram-png` renders one `text` diagram from an architecture document.
- `output-png` renders command output, e.g. a `git log --graph` excerpt.

## How to get to it (user POV)

- Open <https://entire.com/et/unpolar/unpolar-dss/files/assets/README.md>.
- Follow an image link in a journey entry or in `talk/outline.md`.

## Driving it with the skill helpers

Preconditions:

- The doctor reported `ok    browser: ...`.

- **Charts.** Run `python3 $S/charts.py . ~/unpolar-dss/assets/charts`. It
  prints `wrote commits-per-day.svg, adrs-live.svg, markdown-lines.svg,
  history.csv to ...`.
- **Chart PNGs.** For each of `commits-per-day`, `adrs-live` and
  `markdown-lines`, run
  `python3 $S/snap.py svg ~/unpolar-dss/assets/charts/<name>.svg ~/unpolar-dss/assets/charts/<name>.png`.
- **Diagram PNG.** Find the block number with
  `grep -n '^```text' <doc.md>`, then run
  `python3 $S/snap.py block <doc.md> <n> ~/unpolar-dss/assets/slides/<name>.png`.
  Add a row to `assets/README.md` naming the source file, block number and
  the architecture commit.
- **Output PNG.** Pipe the output:
  `git log --oneline --graph -20 | python3 $S/snap.py text - ~/unpolar-dss/assets/slides/<name>.png "<title>"`.
- **Proof.** Open each new PNG with the Read tool and check that nothing is
  clipped, overlapping or unreadable. Then link it from the entry and run
  `python3 ~/unpolar-dss/scripts/check.py`.

## Gotchas

- Charts count by author date, because rebases rewrite committer dates. On
  2026-12-01 committer dates put 80 commits on 2026-11-14; author dates put 23
  there.
- Regenerate every chart on every recording, so they all show the same head.
- Render a diagram only when it carries the story. Every image is a slide
  someone has to explain.
- Text images are sized from DejaVu Sans Mono metrics plus 4% slack, with
  tabs expanded and the title counted. A wider fallback font can still clip
  the right edge, which is one reason to look at every PNG before linking it.
