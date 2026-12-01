#!/usr/bin/env python3
"""Print the facts of one unpolar-architecture commit range as Markdown.

Usage: facts.py <arch-repo> <from>..<to> [--tokens]

<from> is a commit, or the word `root` for the whole history up to <to>.
--tokens sums the Entire checkpoint token usage of the range, with one
`entire checkpoint explain --json` call per checkpoint.

The output is raw material for a journey entry, not the entry itself:
the "Hints" column is a keyword guess that the writer confirms or drops.
"""
import json
import re
import subprocess
import sys
from collections import Counter
from dataclasses import dataclass
from datetime import UTC, datetime

ROOT = "root"
FIELD_SEP, RECORD_SEP = "\x1f", "\x1e"
LOG_FORMAT = RECORD_SEP + FIELD_SEP.join(
    ["%H", "%aI", "%s", "%b", "%(trailers:key=Entire-Checkpoint,valueonly,separator=%x2C)", ""]
)
ADR_PATH = re.compile(r"^docs/adr/(\d{4})-[^/]+\.md$")
MEASUREMENT_PATH = re.compile(r"^docs/measurements/([^/]+)/")
REVIEW_SUBJECT = re.compile(r"^Fix what|\breview\b", re.IGNORECASE)
# "Rejected:" opens a line in this repo's commit bodies when an approach is turned down;
# a bare "rejected" also appears in "none was rejected" after reviews, so it is not matched.
REVERSAL_WORDS = re.compile(r"^Rejected\b|\b(revert\w*|supersed\w*|no longer)\b", re.IGNORECASE | re.MULTILINE)
EXPLAIN_TIMEOUT_SECONDS = 60
TOKEN_FIELDS = ("output_tokens", "cache_read_tokens", "cache_creation_tokens", "input_tokens", "api_call_count")
SHORT_SHA = 7


@dataclass(frozen=True)
class Commit:
    sha: str
    authored: datetime  # UTC
    subject: str
    body: str
    checkpoints: tuple[str, ...]
    files: tuple[tuple[str, str], ...]  # (git status letter, path)


def git(repo: str, *args: str) -> str:
    return subprocess.run(["git", "-C", repo, *args], check=True, capture_output=True, text=True).stdout


def parse_range(spec: str) -> tuple[str, str]:
    start, sep, end = spec.partition("..")
    if not sep or not start or not end:
        sys.exit(f"range must look like <from>..<to> or root..<to>, got {spec!r}")
    return start, end


def read_commits(repo: str, start: str, end: str) -> list[Commit]:
    revisions = end if start == ROOT else f"{start}..{end}"
    raw = git(repo, "log", "--reverse", "--no-renames", "--name-status", f"--format={LOG_FORMAT}", revisions)
    return [parse_record(record) for record in raw.split(RECORD_SEP) if record.strip()]


def parse_record(record: str) -> Commit:
    sha, authored, subject, body, trailers, name_status = record.split(FIELD_SEP)
    files = tuple(
        (line.split("\t")[0], line.split("\t")[-1]) for line in name_status.strip().splitlines() if "\t" in line
    )
    return Commit(
        sha=sha,
        authored=datetime.fromisoformat(authored).astimezone(UTC),
        subject=subject,
        body=body,
        checkpoints=tuple(value.strip() for value in trailers.split(",") if value.strip()),
        files=files,
    )


def hints(commit: Commit) -> list[str]:
    added = [path for status, path in commit.files if status == "A"]
    found = []
    if REVIEW_SUBJECT.search(commit.subject):
        found.append("review-fix")
    if any(ADR_PATH.match(path) for path in added):
        found.append("decision")
    if any(MEASUREMENT_PATH.match(path) for path in added):
        found.append("measurement")
    if REVERSAL_WORDS.search(commit.subject + "\n" + commit.body):
        found.append("reversal?")
    return found


def first_heading(repo: str, end: str, path: str) -> str:
    try:
        text = git(repo, "show", f"{end}:{path}")
    except subprocess.CalledProcessError:
        return f"{path} (deleted later in the range)"
    return next((line[2:].strip() for line in text.splitlines() if line.startswith("# ")), path)


def checkpoint_usage(repo: str, checkpoint: str) -> dict | None:
    """Return the checkpoint's JSON, or None when it cannot be read; the caller lists it as missing."""
    try:
        result = subprocess.run(
            ["entire", "checkpoint", "explain", checkpoint, "--json"],
            check=False, cwd=repo, capture_output=True, text=True, timeout=EXPLAIN_TIMEOUT_SECONDS,
        )
        return json.loads(result.stdout) if result.returncode == 0 else None
    except (subprocess.TimeoutExpired, FileNotFoundError, json.JSONDecodeError):
        return None


def add_usage(totals: Counter, usage: dict) -> None:
    for name in TOKEN_FIELDS:
        totals[name] += usage.get(name, 0)
        totals[f"subagent_{name}"] += (usage.get("subagent_tokens") or {}).get(name, 0)


def token_summary(repo: str, checkpoints: list[str]) -> list[str]:
    totals, models, missing = Counter(), Counter(), []
    for checkpoint in checkpoints:
        explained = checkpoint_usage(repo, checkpoint)
        if explained is None:
            missing.append(checkpoint)
            continue
        for session in explained.get("sessions") or []:
            add_usage(totals, session.get("token_usage") or {})
            models[f"{session.get('agent')} {session.get('model')}"] += 1
    lines = [f"- Token data: {len(checkpoints) - len(missing)} of {len(checkpoints)} checkpoints"]
    for name in TOKEN_FIELDS:
        lines.append(f"  - {name}: {totals[name]:,} (subagents {totals['subagent_' + name]:,})")
    lines.append("  - Sessions by agent and model: " + (", ".join(f"{k} x{v}" for k, v in models.items()) or "none"))
    if missing:
        lines.append("  - No local checkpoint data: " + ", ".join(missing))
    return lines


def summary(repo: str, start: str, end: str, commits: list[Commit]) -> list[str]:
    statuses = Counter(status for commit in commits for status, _ in commit.files)
    added = [path for commit in commits for status, path in commit.files if status == "A"]
    adrs = sorted({path for path in added if ADR_PATH.match(path)})
    measurements = sorted({match.group(1) for path in added if (match := MEASUREMENT_PATH.match(path))})
    checkpoints = sorted({c for commit in commits for c in commit.checkpoints})
    first, last = commits[0].authored, commits[-1].authored
    start_sha = start if start == ROOT else git(repo, "rev-parse", start).strip()
    return [
        f"- Range: `{start_sha}` to `{git(repo, 'rev-parse', end).strip()}`",
        f"- Commits: {len(commits)}, authored {first:%Y-%m-%d %H:%M} to {last:%Y-%m-%d %H:%M} UTC",
        f"- File changes: {statuses['A']} added, {statuses['M']} modified, {statuses['D']} deleted",
        "- New ADRs: " + ("; ".join(first_heading(repo, end, p) for p in adrs) or "none"),
        "- New measurement folders: " + (", ".join(measurements) or "none"),
        f"- Checkpoints referenced: {len(checkpoints)}",
    ]


def commit_table(commits: list[Commit]) -> list[str]:
    rows = ["| Commit | Authored (UTC) | Hints | Checkpoints | Subject |", "|---|---|---|---|---|"]
    for commit in commits:
        rows.append(
            f"| `{commit.sha[:SHORT_SHA]}` | {commit.authored:%Y-%m-%d %H:%M} | {', '.join(hints(commit))} "
            f"| {len(commit.checkpoints)} | {commit.subject.replace('|', '/')} |"
        )
    return rows


def main(argv: list[str]) -> None:
    if len(argv) not in (2, 3) or (len(argv) == 3 and argv[2] != "--tokens"):
        sys.exit(__doc__)
    repo, (start, end) = argv[0], parse_range(argv[1])
    commits = read_commits(repo, start, end)
    if not commits:
        sys.exit(f"no commits in {argv[1]}")
    lines = [f"## Facts: {start[:SHORT_SHA]}..{end[:SHORT_SHA]}", ""] + summary(repo, start, end, commits)
    if len(argv) == 3:
        lines += token_summary(repo, sorted({c for commit in commits for c in commit.checkpoints}))
    print("\n".join(lines + [""] + commit_table(commits)))


if __name__ == "__main__":
    main(sys.argv[1:])
