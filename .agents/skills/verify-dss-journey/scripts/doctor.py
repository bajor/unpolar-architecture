#!/usr/bin/env python3
"""Read-only check: is this machine ready to record a journey entry?

Usage: doctor.py [<arch-repo>]   (default: the repository holding this script)

Reads $DSS_DIR (default ~/unpolar-dss). Prints one line per check and the
range the next entry must cover, then exits 1 if any check failed.
Changes nothing: no fetch, no pull, no writes.
"""
import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

DSS_REMOTE_SUFFIX = "/et/unpolar/unpolar-dss"
ARCH_REMOTE_SUFFIX = "/et/unpolar/unpolar-architecture"
MIN_PYTHON = (3, 11)  # datetime.UTC
COMMAND_TIMEOUT_SECONDS = 60
SCRIPTS = Path(__file__).resolve().parent


def run(*args: str, cwd: str | None = None) -> tuple[int, str]:
    try:
        done = subprocess.run(
            args, check=False, cwd=cwd, capture_output=True, text=True, timeout=COMMAND_TIMEOUT_SECONDS
        )
    except (FileNotFoundError, subprocess.TimeoutExpired) as error:
        return 1, str(error)
    return done.returncode, (done.stdout or done.stderr).strip()


def check_repo(path: str, remote_suffix: str) -> tuple[bool, str]:
    code, remote = run("git", "-C", path, "remote", "get-url", "origin")
    if code != 0:
        return False, f"{path} is not a git checkout"
    if not remote.removesuffix(".git").endswith(remote_suffix):
        return False, f"{path} origin is {remote}, expected ...{remote_suffix}"
    _, status = run("git", "-C", path, "status", "--short", "--branch")
    lines = status.splitlines()
    dirty = len(lines) - 1
    return True, f"{path}: {lines[0] if lines else '?'}, {dirty} uncommitted path(s)"


def check_entire() -> tuple[bool, str]:
    code, out = run("entire", "auth", "status", "--json")
    if code != 0:
        return False, f"entire auth status failed: {out[:200]}"
    logged_in = json.loads(out).get("logged_in", False)
    return logged_in, "entire: logged in" if logged_in else "entire: not logged in (ask the user; never log in yourself)"


def check_browser() -> tuple[bool, str]:
    spec = importlib.util.spec_from_file_location("snap", SCRIPTS / "snap.py")
    if spec is None or spec.loader is None:
        return False, f"cannot load {SCRIPTS / 'snap.py'}"
    snap = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(snap)
    try:
        browser = snap.find_browser()
    except SystemExit as error:
        return False, str(error)
    code, version = run(browser, "--version")
    return code == 0, f"browser: {browser} ({version})"


def next_range(arch: str, dss: str) -> tuple[bool, str]:
    code, last_end = run(sys.executable, str(Path(dss) / "scripts" / "check.py"), "--last-end", cwd=dss)
    if code != 0:
        return False, f"cannot read the last recorded commit: {last_end}"
    _, head = run("git", "-C", arch, "rev-parse", "HEAD")
    if last_end == "root":
        return True, f"next range: root..{head} (no entries yet)"
    if last_end == head:
        return True, f"next range: none, {head[:7]} is already recorded"
    if run("git", "-C", arch, "cat-file", "-e", f"{last_end}^{{commit}}")[0] != 0:
        return False, f"last recorded {last_end[:7]} is not in this clone; fetch it or ask the user"
    rewritten = run("git", "-C", arch, "merge-base", "--is-ancestor", last_end, head)[0] != 0
    note = " (history rewritten: record it in failures.md, see Gotchas)" if rewritten else ""
    return True, f"next range: {last_end}..{head}{note}"


def main(argv: list[str]) -> None:
    arch = argv[0] if argv else run("git", "-C", str(SCRIPTS), "rev-parse", "--show-toplevel")[1]
    dss = os.environ.get("DSS_DIR", str(Path.home() / "unpolar-dss"))
    checks = [
        (sys.version_info >= MIN_PYTHON, f"python {sys.version.split()[0]} (need {MIN_PYTHON[0]}.{MIN_PYTHON[1]}+)"),
        check_repo(arch, ARCH_REMOTE_SUFFIX),
        check_repo(dss, DSS_REMOTE_SUFFIX),
        check_entire(),
        check_browser(),
    ]
    checks.append(next_range(arch, dss) if checks[2][0] else (False, "next range: needs the unpolar-dss checkout"))
    for ok, message in checks:
        print(("ok    " if ok else "FAIL  ") + message)
    sys.exit(0 if all(ok for ok, _ in checks) else 1)


if __name__ == "__main__":
    main(sys.argv[1:])
