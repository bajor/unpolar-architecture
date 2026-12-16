#!/usr/bin/env python3
"""Verify that unpolar-architecture points at an up-to-date unpolar-inference docs/engine (gate ENG-04).

The portable Rust engine's design lives only in github.com/bajor/unpolar-inference
docs/engine. This repository pins the documentation commit it was checked against
in engine-docs.lock.json. Checks:

  lock     engine-docs.lock.json names the repository, the path and a full commit SHA.
  commit   the pinned commit exists in the inference checkout, holds docs/engine/README.md,
           and is on origin/main (strict) or on any pushed branch (--branch-safe).
  pointer  section 37 links to docs/engine and stays a pointer: no code blocks and at
           most MAX_POINTER_LINES lines, so the design does not move back here.
  diff     when this change touches an engine-related architecture file, it also moves
           the pin, and docs/engine differs between the old and the new pinned commit.
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import os
import re
import subprocess
import sys
from pathlib import Path

LOCK_REL = "engine-docs.lock.json"
POINTER_REL = "docs/37-portable-inference-engine.md"
EXPECTED_REPOSITORY = "github.com/bajor/unpolar-inference"
EXPECTED_PATH = "docs/engine"
DOCS_URL_FRAGMENT = "github.com/bajor/unpolar-inference/blob/main/docs/engine"
UPSTREAM = "origin/main"
# Section 37 restates nothing; growing past this means design text is moving back here.
MAX_POINTER_LINES = 160
WATCHED_ARCHITECTURE_GLOBS = (
    "docs/37-portable-inference-engine.md",
    "docs/adr/0073-*.md",
    "docs/r2-delivery/tasks/PE-*.md",
    "docs/r2-delivery/tasks/PEG-*.md",
)
_SHA_RE = re.compile(r"^[0-9a-f]{40}$")
# A git hook run from a worktree exports these; they would redirect git calls
# on the inference checkout back into this repository.
_REPO_SCOPED_GIT_ENV = (
    "GIT_DIR",
    "GIT_WORK_TREE",
    "GIT_COMMON_DIR",
    "GIT_INDEX_FILE",
    "GIT_OBJECT_DIRECTORY",
    "GIT_ALTERNATE_OBJECT_DIRECTORIES",
    "GIT_PREFIX",
)


def git(cwd: Path, *args: str, clean_env: bool = False) -> subprocess.CompletedProcess[str]:
    env = None
    if clean_env:
        env = {k: v for k, v in os.environ.items() if k not in _REPO_SCOPED_GIT_ENV}
    return subprocess.run(
        ["git", *args], cwd=cwd, capture_output=True, text=True, check=False, env=env
    )


def is_watched(path: str) -> bool:
    return any(fnmatch.fnmatchcase(path, pattern) for pattern in WATCHED_ARCHITECTURE_GLOBS)


def parse_lock(text: str) -> tuple[dict | None, list[str]]:
    try:
        lock = json.loads(text)
    except json.JSONDecodeError as exc:
        return None, [f"{LOCK_REL} is invalid JSON: {exc}"]
    errors = []
    if lock.get("repository") != EXPECTED_REPOSITORY:
        errors.append(f"{LOCK_REL}: repository must be `{EXPECTED_REPOSITORY}`")
    if lock.get("path") != EXPECTED_PATH:
        errors.append(f"{LOCK_REL}: path must be `{EXPECTED_PATH}`")
    if not _SHA_RE.match(str(lock.get("commit", ""))):
        errors.append(f"{LOCK_REL}: commit must be a full 40-character lowercase SHA")
    return (lock if not errors else None), errors


def check_pointer(text: str) -> list[str]:
    errors = []
    if DOCS_URL_FRAGMENT not in text:
        errors.append(f"{POINTER_REL} must link to https://{DOCS_URL_FRAGMENT}")
    if "```" in text:
        errors.append(f"{POINTER_REL} must hold no code or diagram blocks; they belong in docs/engine")
    lines = len(text.splitlines())
    if lines > MAX_POINTER_LINES:
        errors.append(
            f"{POINTER_REL} has {lines} lines (> {MAX_POINTER_LINES}); "
            "move design text to unpolar-inference docs/engine"
        )
    return errors


def resolve_inference_root(arch_root: Path) -> Path:
    override = os.environ.get("UNPOLAR_INFERENCE_REPO")
    if override:
        return Path(override).resolve()
    sibling = (arch_root.parent / "unpolar-inference").resolve()
    if sibling.exists():
        return sibling
    common = git(arch_root, "rev-parse", "--git-common-dir").stdout.strip()
    if common:
        common_dir = Path(common) if Path(common).is_absolute() else arch_root / common
        candidate = (common_dir.resolve().parent.parent / "unpolar-inference").resolve()
        if candidate.exists():
            return candidate
    return sibling


def check_commit(inf_root: Path, sha: str, branch_safe: bool) -> list[str]:
    if git(inf_root, "cat-file", "-e", f"{sha}^{{commit}}", clean_env=True).returncode != 0:
        return [f"pinned commit {sha} is not in {inf_root}; push it, then fetch"]
    errors = []
    if git(inf_root, "cat-file", "-e", f"{sha}:{EXPECTED_PATH}/README.md", clean_env=True).returncode != 0:
        errors.append(f"pinned commit {sha} has no {EXPECTED_PATH}/README.md")
    if branch_safe:
        remote = git(inf_root, "branch", "-r", "--contains", sha, clean_env=True).stdout.strip()
        if not remote:
            errors.append(f"pinned commit {sha} is on no pushed branch of unpolar-inference")
    elif git(inf_root, "merge-base", "--is-ancestor", sha, UPSTREAM, clean_env=True).returncode != 0:
        errors.append(
            f"pinned commit {sha} is not on unpolar-inference {UPSTREAM}; merge the docs "
            f"pull request there first, then pin its merged commit"
        )
    return errors


def changed_paths(arch_root: Path) -> tuple[str | None, list[str]]:
    base = git(arch_root, "merge-base", "HEAD", UPSTREAM).stdout.strip()
    if not base:
        return None, []
    out = git(arch_root, "diff", "--name-only", "--no-renames", base).stdout
    untracked = git(arch_root, "ls-files", "--others", "--exclude-standard").stdout
    return base, sorted(set(out.split()) | set(untracked.split()))


def check_diff(arch_root: Path, inf_root: Path, new_sha: str) -> list[str]:
    base, changed = changed_paths(arch_root)
    watched = [p for p in changed if is_watched(p)]
    if base is None or not watched:
        return []
    if LOCK_REL not in changed:
        return [
            f"engine-related files changed ({', '.join(watched[:4])}) but {LOCK_REL} did not: "
            "update unpolar-inference docs/engine first, then pin that commit here"
        ]
    old = git(arch_root, "show", f"{base}:{LOCK_REL}")
    if old.returncode != 0:
        return []
    old_lock, _ = parse_lock(old.stdout)
    if old_lock is None:
        return []
    old_sha = old_lock["commit"]
    if old_sha == new_sha:
        return [f"{LOCK_REL} still pins {old_sha}; pin the commit that updated docs/engine"]
    diff = git(inf_root, "diff", "--quiet", old_sha, new_sha, "--", EXPECTED_PATH, clean_env=True)
    if diff.returncode == 0:
        return [f"docs/engine is identical at {old_sha} and {new_sha}; the documentation was not updated"]
    return []


def run(arch_root: Path, inf_root: Path, branch_safe: bool, fetch: bool) -> dict[str, list[str]]:
    results: dict[str, list[str]] = {}
    lock_path = arch_root / LOCK_REL
    if not lock_path.is_file():
        results["lock"] = [f"{LOCK_REL} is missing"]
        return results
    lock, results["lock"] = parse_lock(lock_path.read_text(encoding="utf-8"))
    pointer_path = arch_root / POINTER_REL
    results["pointer"] = (
        check_pointer(pointer_path.read_text(encoding="utf-8"))
        if pointer_path.is_file()
        else [f"{POINTER_REL} is missing"]
    )
    if lock is None:
        return results
    if not (inf_root / ".git").exists():
        results["commit"] = [
            f"unpolar-inference checkout not found at {inf_root} "
            "(clone it beside this repository or set UNPOLAR_INFERENCE_REPO)"
        ]
        return results
    if fetch:
        git(inf_root, "fetch", "--quiet", "origin", clean_env=True)
    results["commit"] = check_commit(inf_root, lock["commit"], branch_safe)
    results["diff"] = check_diff(arch_root, inf_root, lock["commit"]) if not results["commit"] else []
    return results


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--branch-safe", action="store_true", help="accept a pinned commit on any pushed branch")
    parser.add_argument("--inference-root", type=Path, default=None)
    parser.add_argument("--no-fetch", action="store_true", help="do not fetch the inference checkout")
    args = parser.parse_args()
    arch_root = Path(git(Path.cwd(), "rev-parse", "--show-toplevel").stdout.strip() or Path.cwd())
    inf_root = args.inference_root.resolve() if args.inference_root else resolve_inference_root(arch_root)
    results = run(arch_root, inf_root, branch_safe=args.branch_safe, fetch=not args.no_fetch)
    total = 0
    for name in ("lock", "pointer", "commit", "diff"):
        errs = results.get(name)
        if errs is None:
            continue
        total += len(errs)
        print(f"[{name}] {'OK' if not errs else 'FAIL'} (errors={len(errs)})")
        for err in errs:
            print(f"  ERROR: {err}")
    print(f"Overall: {'PASS' if total == 0 else 'FAIL'} (total_errors={total})")
    return 0 if total == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
