#!/usr/bin/env python3
"""Draw the project's history charts as static SVG, plus the table behind them.

Usage: charts.py <arch-repo> <out-dir>

Writes into <out-dir>:
  commits-per-day.svg  every commit, counted by author date (UTC)
  adrs-live.svg        ADR files present at the end of each day
  markdown-lines.svg   lines in all Markdown files at the end of each day
  history.csv          the numbers behind the three charts (the table view)

"End of each day" is the last first-parent commit authored that day; days
without one repeat the day before. Author dates are used because rebases
rewrite committer dates. Standard library only.
"""
import csv
import math
import re
import subprocess
import sys
from collections import Counter
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from html import escape
from pathlib import Path

ADR_FILE = re.compile(r"^docs/adr/\d{4}-[^/]+\.md$")
WIDTH, HEIGHT = 960, 420
LEFT, RIGHT, TOP, BOTTOM = 72, 32, 84, 48
MAX_BAR_WIDTH = 24
BAR_RADIUS = 4
MAX_X_LABELS = 9
MAX_Y_TICKS = 5
COMPACT_FROM = 10_000
FONT = "system-ui, -apple-system, 'Segoe UI', Roboto, 'DejaVu Sans', sans-serif"
# Single-series tokens from the dataviz reference palette (light, then dark).
STYLE = """
.surface{fill:#ffffff}.title{fill:#191919}.sub,.tick{fill:#666666}.value{fill:#191919}
.grid{stroke:#e7e7e7}.base{stroke:#c2c2c2}.mark{fill:#257de0}.line{stroke:#257de0}.ring{stroke:#ffffff}
@media (prefers-color-scheme: dark){
.surface{fill:#191919}.title,.value{fill:#efefef}.sub,.tick{fill:#9c9c9c}
.grid{stroke:#303030}.base{stroke:#474747}.mark{fill:#338ced}.line{stroke:#338ced}.ring{stroke:#191919}}
"""


@dataclass(frozen=True)
class Day:
    day: date
    commits: int
    adrs: int
    markdown_lines: int


def git(repo: str, *args: str, stdin: str | None = None) -> str:
    return subprocess.run(["git", "-C", repo, *args], input=stdin, check=True, capture_output=True, text=True).stdout


def author_day(iso: str) -> date:
    return datetime.fromisoformat(iso).astimezone(UTC).date()


def end_of_day_commits(repo: str) -> dict[date, str]:
    # A rebased commit can carry an older author date than the commit before it.
    # Counting each commit on the latest day seen so far keeps a later day's
    # work out of an earlier day's snapshot.
    snapshots: dict[date, str] = {}
    latest = date.min
    for line in git(repo, "log", "--first-parent", "--reverse", "--format=%H %aI").splitlines():
        sha, iso = line.split()
        latest = max(latest, author_day(iso))
        snapshots[latest] = sha
    return snapshots


def markdown_blobs(repo: str, sha: str) -> list[tuple[str, str]]:
    entries = []
    for line in git(repo, "ls-tree", "-r", sha).splitlines():
        meta, path = line.split("\t", 1)
        _, kind, blob = meta.split()
        if kind == "blob" and path.endswith(".md"):
            entries.append((blob, path))
    return entries


def line_counts(repo: str, blobs: set[str]) -> dict[str, int]:
    ordered = sorted(blobs)
    output = subprocess.run(
        ["git", "-C", repo, "cat-file", "--batch"], input=("\n".join(ordered) + "\n").encode(),
        check=True, capture_output=True,
    ).stdout
    counts, offset = {}, 0
    for blob in ordered:
        header_end = output.index(b"\n", offset)
        size = int(output[offset:header_end].split()[2])
        body = output[header_end + 1 : header_end + 1 + size]
        counts[blob] = body.count(b"\n") + (0 if body.endswith(b"\n") or not body else 1)
        offset = header_end + 1 + size + 1
    return counts


def history(repo: str) -> list[Day]:
    commits = Counter(author_day(iso) for iso in git(repo, "log", "--format=%aI").split())
    snapshots = end_of_day_commits(repo)
    trees = {sha: markdown_blobs(repo, sha) for sha in set(snapshots.values())}
    lines = line_counts(repo, {blob for tree in trees.values() for blob, _ in tree})
    first, last = min(commits), max(commits)
    days, current = [], snapshots[min(snapshots)]  # a side-branch commit may predate the first snapshot
    for offset in range((last - first).days + 1):
        day = first + timedelta(days=offset)
        current = snapshots.get(day, current)
        tree = trees[current]
        adrs = sum(1 for _, path in tree if ADR_FILE.match(path))
        days.append(Day(day, commits[day], adrs, sum(lines[blob] for blob, _ in tree)))
    return days


def nice_step(maximum: int) -> int:
    raw = max(maximum, 1) / MAX_Y_TICKS
    magnitude = 10 ** max(0, math.floor(math.log10(raw)))  # integer steps only: range() needs ints
    return next(m * magnitude for m in (1, 2, 5, 10) if m * magnitude >= raw)


def tick_label(value: int, axis_max: int) -> str:
    if axis_max >= COMPACT_FROM and value:
        return f"{value / 1000:g}K"
    return f"{value:,}"


def frame(title: str, subtitle: str, y_max: int, days: list[Day]) -> tuple[list[str], int]:
    step = nice_step(y_max)
    axis_max = step * math.ceil(max(y_max, 1) / step)
    parts = [
        f'<rect class="surface" width="{WIDTH}" height="{HEIGHT}"/>',
        f'<text class="title" x="{LEFT}" y="34" font-size="20" font-weight="600">{escape(title)}</text>',
        f'<text class="sub" x="{LEFT}" y="58" font-size="13">{escape(subtitle)}</text>',
    ]
    for value in range(0, axis_max + 1, step):
        y = y_of(value, axis_max)
        css = "base" if value == 0 else "grid"
        parts.append(f'<line class="{css}" x1="{LEFT}" x2="{WIDTH - RIGHT}" y1="{y:.1f}" y2="{y:.1f}" stroke-width="1"/>')
        parts.append(f'<text class="tick" x="{LEFT - 10}" y="{y + 4:.1f}" font-size="12" text-anchor="end">'
                     f"{tick_label(value, axis_max)}</text>")
    parts += x_labels(days)
    return parts, axis_max


def y_of(value: float, axis_max: int) -> float:
    return HEIGHT - BOTTOM - (HEIGHT - TOP - BOTTOM) * value / axis_max


def x_center(index: int, count: int) -> float:
    band = (WIDTH - LEFT - RIGHT) / count
    return LEFT + band * (index + 0.5)


def x_labels(days: list[Day]) -> list[str]:
    every = math.ceil(len(days) / MAX_X_LABELS)
    return [
        f'<text class="tick" x="{x_center(i, len(days)):.1f}" y="{HEIGHT - BOTTOM + 22}" font-size="12" '
        f'text-anchor="middle">{d.day:%b} {d.day.day}</text>'
        for i, d in enumerate(days) if i % every == 0
    ]


def bar_path(x: float, width: float, top: float, bottom: float) -> str:
    r = min(BAR_RADIUS, width / 2, bottom - top)
    left, right = x - width / 2, x + width / 2
    return (f"M{left:.1f},{bottom:.1f} V{top + r:.1f} Q{left:.1f},{top:.1f} {left + r:.1f},{top:.1f} "
            f"H{right - r:.1f} Q{right:.1f},{top:.1f} {right:.1f},{top + r:.1f} V{bottom:.1f} Z")


def value_label(x: float, y: float, text: str) -> str:
    return f'<text class="value" x="{x:.1f}" y="{y - 10:.1f}" font-size="13" font-weight="600" text-anchor="middle">{text}</text>'


def bar_chart(days: list[Day], title: str, subtitle: str) -> str:
    parts, axis_max = frame(title, subtitle, max(d.commits for d in days), days)
    band = (WIDTH - LEFT - RIGHT) / len(days)
    width = min(MAX_BAR_WIDTH, band - 2)
    peak = max(range(len(days)), key=lambda i: days[i].commits)
    for i, d in enumerate(days):
        if d.commits == 0:
            continue
        x, top = x_center(i, len(days)), y_of(d.commits, axis_max)
        parts.append(f'<path class="mark" d="{bar_path(x, width, top, y_of(0, axis_max))}">'
                     f"<title>{d.day}: {d.commits} commits</title></path>")
        if i == peak:
            parts.append(value_label(x, top, str(d.commits)))
    return svg(parts, title)


def line_chart(days: list[Day], values: list[int], title: str, subtitle: str, unit: str) -> str:
    parts, axis_max = frame(title, subtitle, max(values), days)
    points = [(x_center(i, len(days)), y_of(v, axis_max)) for i, v in enumerate(values)]
    path = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
    parts.append(f'<polyline class="line" points="{path}" fill="none" stroke-width="2" '
                 'stroke-linejoin="round" stroke-linecap="round"/>')
    for (x, y), d, v in zip(points, days, values):
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="12" fill="transparent">'
                     f"<title>{d.day}: {v:,} {unit}</title></circle>")
    labelled = {len(values) - 1, max(range(len(values)), key=values.__getitem__)}
    for i in sorted(labelled):
        x, y = points[i]
        parts.append(f'<circle class="mark ring" cx="{x:.1f}" cy="{y:.1f}" r="5" stroke-width="2"/>')
        parts.append(value_label(x, y, f"{values[i]:,}"))
    return svg(parts, title)


def svg(parts: list[str], title: str) -> str:
    body = "\n".join(parts)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" '
            f'viewBox="0 0 {WIDTH} {HEIGHT}" font-family="{FONT}" role="img" aria-label="{escape(title)}">\n'
            f"<title>{escape(title)}</title>\n<style>{STYLE}</style>\n{body}\n</svg>\n")


def write_outputs(days: list[Day], out: Path, head: str) -> None:
    source = f"Author dates (UTC). Source: et/unpolar/unpolar-architecture at {head}."
    total = sum(d.commits for d in days)
    (out / "commits-per-day.svg").write_text(bar_chart(
        days, f"{total} commits in {len(days)} days", f"Commits per day. {source}"))
    (out / "adrs-live.svg").write_text(line_chart(
        days, [d.adrs for d in days], "Architecture decision records in the repository",
        f"ADR files present at the end of each day. {source}", "ADRs"))
    (out / "markdown-lines.svg").write_text(line_chart(
        days, [d.markdown_lines for d in days], "Lines of Markdown in the repository",
        f"All .md files at the end of each day. {source}", "lines"))
    with (out / "history.csv").open("w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["date", "commits", "adrs", "markdown_lines"])
        writer.writerows([d.day.isoformat(), d.commits, d.adrs, d.markdown_lines] for d in days)


def main(argv: list[str]) -> None:
    if len(argv) != 2:
        sys.exit(__doc__)
    repo, out = argv[0], Path(argv[1])
    out.mkdir(parents=True, exist_ok=True)
    head = git(repo, "rev-parse", "--short=7", "HEAD").strip()
    write_outputs(history(repo), out, head)
    print(f"wrote commits-per-day.svg, adrs-live.svg, markdown-lines.svg, history.csv to {out}")


if __name__ == "__main__":
    main(sys.argv[1:])
