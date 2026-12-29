#!/usr/bin/env python3
"""Health-checked runner for fresh independent pre-push reviews with automatic fallback.

Default reviewer priority (equivalent flagship model + medium reasoning effort, read-only):
  1. Codex (primary):
       codex review -c 'sandbox_mode="read-only"' -c 'model_reasoning_effort="medium"' <prompt>
       (uses host flagship model from ~/.codex/config.toml unless --codex-model is passed)
  2. Claude (fallback 1, on missing binary / rate limit / auth error / interruption / failure):
       claude --model opus --effort medium --strict-mcp-config -p <prompt>
  3. Antigravity CLI (fallback 2, if both Codex and Claude are unavailable or rate-limited):
       agy --model claude-opus-5-5-medium --mode plan -p <prompt>
       (retries once with --agy-secondary-model gemini-4-neon-medium on upstream rate limit)

While a reviewer runs, this watchdog monitors descendant processes and output streams
to detect and terminate failure modes promptly instead of hanging or burning turns:
- `dirty_worktree`: uncommitted changes present when `--allow-dirty` is not set (no fallback).
- `stop_hook_loop`: project `Stop` hook (`harness_hooks.py stop` in `unpolar`
  or `make check-fast` in `unpolar-inference`/`unpolar-sites`, excluding Bash
  tool subtrees under `shell-snapshots`) triggered more than
  `--stop-hook-max-runs` times (default: 1) — local gate failure, aborts without fallback.
- `stop_hook_hang`, `rate_limited`, `auth_error`, `interrupted`, `timeout`,
  `missing_binary`, `empty_output`, `failed`: cleanly terminates the child process
  group and automatically falls back to the next reviewer in `--order`.

Always terminates the entire process group on abort so no orphaned `make` or
`run-python-tests` children survive.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import threading
import time
from dataclasses import asdict, dataclass
from pathlib import Path

DEFAULT_REVIEW_ORDER: tuple[str, ...] = ("codex", "claude", "agy")
VALID_BACKENDS: frozenset[str] = frozenset(DEFAULT_REVIEW_ORDER)

DEFAULT_CODEX_MODEL: str | None = None
DEFAULT_CODEX_EFFORT = "medium"
DEFAULT_MODEL = "opus"
DEFAULT_EFFORT = "medium"
DEFAULT_AGY_MODEL = "claude-opus-5-5-medium"
DEFAULT_AGY_SECONDARY_MODEL = "gemini-4-neon-medium"

DEFAULT_TIMEOUT_SECONDS = 900
DEFAULT_STOP_HOOK_TIMEOUT_SECONDS = 540
DEFAULT_STOP_HOOK_MAX_RUNS = 1
DEFAULT_POLL_INTERVAL_SECONDS = 2.0

RATE_LIMIT_RE = re.compile(
    r"(?:you['’]ve\s+hit\s+your\s+limit|hit\s+your\s+limit|hit\s+your\s+usage\s+limit|"
    r"session\s+limit|usage\s+limit|rate\s+limit|too\s+many\s+requests|"
    r"resource_exhausted|quota\s+(?:exceeded|exhausted)|overloaded_error|\bhttp\s*429\b)",
    re.IGNORECASE,
)
AUTH_ERROR_RE = re.compile(
    r"(?:not\s+logged\s+in|please\s+log\s+in|authentication\s+failed|"
    r"invalid\s+api\s+key|oauth\s+token\s+expired|unauthorized|\bhttp\s*401\b)",
    re.IGNORECASE,
)
CODEX_INTERRUPTED_RE = re.compile(
    r"^\s*review\s+was\s+interrupted\.?\s+please\s+re-?run\s+/review",
    re.IGNORECASE | re.MULTILINE,
)
CODEX_ERROR_LIMIT_RE = re.compile(
    r"^\s*ERROR:\s*.*(?:you['’]ve\s+hit\s+your\s+limit|hit\s+your\s+limit|"
    r"hit\s+your\s+usage\s+limit|usage\s+limit|rate\s+limit|too\s+many\s+requests|"
    r"resource_exhausted|quota\s+(?:exceeded|exhausted)|\bhttp\s*429\b)",
    re.IGNORECASE | re.MULTILINE,
)
CODEX_ERROR_AUTH_RE = re.compile(
    r"^\s*ERROR:\s*.*(?:not\s+logged\s+in|please\s+log\s+in|authentication\s+failed|"
    r"invalid\s+api\s+key|oauth\s+token\s+expired|unauthorized|\bhttp\s*401\b)",
    re.IGNORECASE | re.MULTILINE,
)
MCP_TRANSPORT_NOISE_RE = re.compile(r"rmcp::transport::worker", re.IGNORECASE)

CLI_SHORT_ERROR_MAX_CHARS = 300
CLI_STDOUT_LIMIT_RE = re.compile(
    r"(?:you['’]ve\s+hit\s+your\s+limit|hit\s+your\s+limit|hit\s+your\s+usage\s+limit|"
    r"session\s+limit\s+reached|rate\s+limit\s+exceeded)",
    re.IGNORECASE,
)
CLI_STDOUT_AUTH_RE = re.compile(
    r"(?:not\s+logged\s+in|please\s+log\s+in|oauth\s+token\s+expired|invalid\s+api\s+key)",
    re.IGNORECASE,
)
STOP_HOOK_CMD_RE = re.compile(
    r"(?:\bpython[0-9.]*\s+[^\n]*harness_hooks\.py\s+stop\b|^\S*make\s+check-fast(?:\s|$))",
    re.IGNORECASE,
)
CLAUDE_BASH_TOOL_RE = re.compile(r"shell-snapshots/snapshot-", re.IGNORECASE)

NON_FALLBACK_STATUSES: frozenset[str] = frozenset({"invalid_cwd", "dirty_worktree", "stop_hook_loop"})


@dataclass(frozen=True)
class AttemptRecord:
    """Result of a single backend review attempt."""

    backend: str
    model: str
    effort: str
    status: str
    exit_code: int
    duration_seconds: float
    pid: int | None
    stop_hook_runs: int
    detail: str


@dataclass(frozen=True)
class HealthReport:
    """Structured health report emitted on completion or abort."""

    status: str
    exit_code: int
    duration_seconds: float
    claude_pid: int | None
    stop_hook_runs: int
    detail: str
    cwd: str
    model: str
    effort: str
    backend: str = "codex"
    attempts: tuple[AttemptRecord, ...] = ()


def _parse_ps_table() -> tuple[dict[int, tuple[int, str]], bool]:
    """Return (pid -> (ppid, command), ps_available) from `ps -eo pid=,ppid=,command=`."""
    proc = subprocess.run(
        ["ps", "-eo", "pid=,ppid=,command="],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        return {}, False
    table: dict[int, tuple[int, str]] = {}
    for line in proc.stdout.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        parts = stripped.split(None, 2)
        if len(parts) < 3:
            continue
        try:
            pid = int(parts[0])
            ppid = int(parts[1])
        except ValueError:
            continue
        table[pid] = (ppid, parts[2])
    return table, True


def find_descendant_stop_hooks(
    root_pid: int,
    ps_table: dict[int, tuple[int, str]] | None = None,
) -> tuple[dict[int, str], bool]:
    """Return ({pid: command}, ps_available) for active Stop-hook descendants of root_pid."""
    if ps_table is None:
        table, available = _parse_ps_table()
    else:
        table, available = ps_table, True
    if not available:
        return {}, False
    children_by_ppid: dict[int, list[int]] = {}
    for pid, (ppid, _cmd) in table.items():
        children_by_ppid.setdefault(ppid, []).append(pid)

    found: dict[int, str] = {}
    stack = list(children_by_ppid.get(root_pid, ()))
    visited: set[int] = set()
    while stack:
        pid = stack.pop()
        if pid in visited:
            continue
        visited.add(pid)
        cmd = table[pid][1]
        if CLAUDE_BASH_TOOL_RE.search(cmd):
            continue
        if STOP_HOOK_CMD_RE.search(cmd):
            found[pid] = cmd
            continue
        stack.extend(children_by_ppid.get(pid, ()))
    return found, True


def _strip_mcp_noise(text: str) -> str:
    """Drop unrelated MCP transport auth warnings (e.g. optional remote MCPs in codex config)."""
    if not text:
        return ""
    return "\n".join(ln for ln in text.splitlines() if not MCP_TRANSPORT_NOISE_RE.search(ln))


def classify_output_error(
    *,
    stderr_text: str,
    stdout_text: str = "",
    exit_code: int | None = None,
    backend: str = "claude",
) -> tuple[str, str] | None:
    """Return (status, reason) for rate-limit, interruption, or auth failures without false-flagging review prose."""
    label = backend.capitalize()
    clean_err = _strip_mcp_noise(stderr_text)
    stripped_out = _strip_mcp_noise(stdout_text).strip()

    if backend == "codex":
        # Codex echoes the prompt and tool transcript onto stderr/stdout; only match explicit
        # `ERROR:` lines or anchored interruption notices so reviewed diffs containing words like
        # "rate limit" or "unauthorized" never falsely abort a healthy Codex review.
        combined = f"{clean_err}\n{stripped_out}"
        if CODEX_ERROR_LIMIT_RE.search(combined):
            return "rate_limited", "Codex reported usage/rate limit via ERROR line."
        if CODEX_ERROR_AUTH_RE.search(combined):
            return "auth_error", "Codex reported authentication failure via ERROR line."
        if match := CODEX_INTERRUPTED_RE.search(combined):
            return "interrupted", f"Codex review was interrupted ({match.group(0).strip()!r})."
        if exit_code is not None and exit_code != 0:
            if match := RATE_LIMIT_RE.search(clean_err):
                return "rate_limited", f"Codex exited {exit_code} with rate/usage limit ({match.group(0)!r})."
            if match := AUTH_ERROR_RE.search(clean_err):
                return "auth_error", f"Codex exited {exit_code} with authentication error ({match.group(0)!r})."
        return None

    if match := RATE_LIMIT_RE.search(clean_err):
        return "rate_limited", f"{label} reported rate/usage limit on stderr ({match.group(0)!r})."
    if match := AUTH_ERROR_RE.search(clean_err):
        return "auth_error", f"{label} reported authentication error on stderr ({match.group(0)!r})."

    if exit_code is not None and exit_code != 0:
        if match := RATE_LIMIT_RE.search(stripped_out):
            return "rate_limited", f"{label} exited {exit_code} with rate/usage limit ({match.group(0)!r})."
        if match := AUTH_ERROR_RE.search(stripped_out):
            return "auth_error", f"{label} exited {exit_code} with authentication error ({match.group(0)!r})."
    elif exit_code == 0 and 0 < len(stripped_out) <= CLI_SHORT_ERROR_MAX_CHARS:
        if match := CLI_STDOUT_LIMIT_RE.search(stripped_out):
            return "rate_limited", f"{label} returned short rate/usage limit message ({match.group(0)!r})."
        if match := CLI_STDOUT_AUTH_RE.search(stripped_out):
            return "auth_error", f"{label} returned short authentication message ({match.group(0)!r})."
    return None


def build_backend_command(
    *,
    backend: str,
    prompt: str,
    codex_model: str | None = DEFAULT_CODEX_MODEL,
    codex_effort: str = DEFAULT_CODEX_EFFORT,
    claude_model: str = DEFAULT_MODEL,
    claude_effort: str = DEFAULT_EFFORT,
    agy_model: str = DEFAULT_AGY_MODEL,
) -> tuple[list[str], str, str, str]:
    """Return `(cmd, binary_name, effective_model_label, effective_effort_label)` for a backend."""
    if backend == "codex":
        cmd = [
            "codex",
            "review",
            "-c",
            'sandbox_mode="read-only"',
            "-c",
            f'model_reasoning_effort="{codex_effort}"',
        ]
        if codex_model:
            cmd.extend(["-c", f'model="{codex_model}"'])
        cmd.append(prompt)
        return cmd, "codex", codex_model or "config-default", codex_effort

    if backend == "claude":
        cmd = ["claude", "--model", claude_model, "--effort", claude_effort, "--strict-mcp-config", "-p", prompt]
        return cmd, "claude", claude_model, claude_effort

    if backend == "agy":
        cmd = ["agy", "--model", agy_model, "--mode", "plan", "-p", prompt]
        return cmd, "agy", agy_model, "medium"

    raise ValueError(f"Unsupported review backend: {backend!r}")


def _terminate_process_group(proc: subprocess.Popen[str]) -> None:
    """Terminate the entire child process group cleanly, escalating to SIGKILL."""
    try:
        pgid = os.getpgid(proc.pid)
    except OSError:
        return
    try:
        os.killpg(pgid, signal.SIGTERM)
    except OSError:
        return
    try:
        proc.wait(timeout=3.0)
    except subprocess.TimeoutExpired:
        pass
    try:
        os.killpg(pgid, signal.SIGKILL)
    except OSError:
        pass


def _is_git_worktree_dirty(cwd: Path) -> tuple[bool, str]:
    proc = subprocess.run(
        ["git", "status", "--porcelain"],
        cwd=cwd,
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        return False, ""
    output = proc.stdout.strip()
    return bool(output), output


def _drain_stream(stream: object, chunks: list[str], lock: threading.Lock) -> None:
    if stream is None or not hasattr(stream, "read"):
        return
    while True:
        chunk = stream.read(4096)
        if not chunk:
            break
        with lock:
            chunks.append(chunk)


def _write_report(report_path: Path | None, report: HealthReport) -> None:
    if report_path is None:
        return
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(asdict(report), indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _emit_and_return(report: HealthReport, *, stdout_text: str, stderr_text: str, report_path: Path | None) -> int:
    _write_report(report_path, report)
    if stdout_text:
        sys.stdout.write(stdout_text)
        if not stdout_text.endswith("\n"):
            sys.stdout.write("\n")
    if stderr_text:
        sys.stderr.write(stderr_text)
        if not stderr_text.endswith("\n"):
            sys.stderr.write("\n")
    tried = ",".join(f"{a.backend}:{a.status}" for a in report.attempts) if report.attempts else report.backend
    print(
        f"[review-health] backend={report.backend} model={report.model} effort={report.effort} "
        f"status={report.status} exit_code={report.exit_code} duration={report.duration_seconds:.1f}s "
        f"stop_hook_runs={report.stop_hook_runs} attempts=[{tried}] detail={report.detail}",
        file=sys.stderr,
    )
    return report.exit_code


def _run_single_backend(
    *,
    backend: str,
    cwd: Path,
    prompt: str,
    codex_model: str | None,
    codex_effort: str,
    claude_model: str,
    claude_effort: str,
    agy_model: str,
    timeout: float,
    stop_hook_timeout: float,
    stop_hook_max_runs: int,
    poll_interval: float,
) -> tuple[AttemptRecord, str, str]:
    """Execute one reviewer backend under active health monitoring."""
    cmd, binary, eff_model, eff_effort = build_backend_command(
        backend=backend,
        prompt=prompt,
        codex_model=codex_model,
        codex_effort=codex_effort,
        claude_model=claude_model,
        claude_effort=claude_effort,
        agy_model=agy_model,
    )
    if shutil.which(binary) is None:
        return (
            AttemptRecord(backend, eff_model, eff_effort, "missing_binary", 2, 0.0, None, 0, f"'{binary}' CLI not found on PATH."),
            "",
            "",
        )

    started = time.monotonic()
    proc = subprocess.Popen(
        cmd,
        cwd=cwd,
        stdin=subprocess.DEVNULL,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        start_new_session=True,
    )

    out_chunks: list[str] = []
    err_chunks: list[str] = []
    lock = threading.Lock()
    t_out = threading.Thread(target=_drain_stream, args=(proc.stdout, out_chunks, lock), daemon=True)
    t_err = threading.Thread(target=_drain_stream, args=(proc.stderr, err_chunks, lock), daemon=True)
    t_out.start()
    t_err.start()

    seen_stop_hooks: dict[int, float] = {}
    ps_unavailable = False
    abort_status: str | None = None
    abort_detail = ""

    try:
        while proc.poll() is None:
            now = time.monotonic()
            elapsed = now - started
            with lock:
                stderr_so_far = "".join(err_chunks)
            classified = classify_output_error(stderr_text=stderr_so_far, backend=backend)
            if classified is not None:
                abort_status, abort_detail = classified
                break

            if backend == "claude":
                active_hooks, ps_ok = find_descendant_stop_hooks(proc.pid)
                if not ps_ok:
                    ps_unavailable = True
                for hook_pid in active_hooks:
                    seen_stop_hooks.setdefault(hook_pid, now)
                if len(seen_stop_hooks) > stop_hook_max_runs:
                    abort_status = "stop_hook_loop"
                    abort_detail = (
                        f"Detected {len(seen_stop_hooks)} Stop-hook invocations (limit={stop_hook_max_runs}); "
                        "a failing project Stop hook (`make check-fast`) is looping a read-only review. "
                        "Fix local `make check-fast` until green before re-running review."
                    )
                    break
                for hook_pid in active_hooks:
                    hook_age = now - seen_stop_hooks[hook_pid]
                    if hook_age > stop_hook_timeout:
                        abort_status = "stop_hook_hang"
                        abort_detail = (
                            f"Stop hook PID {hook_pid} ran for {hook_age:.1f}s (limit={stop_hook_timeout:.0f}s); "
                            "terminated process group."
                        )
                        break
                if abort_status is not None:
                    break

            if elapsed > timeout:
                abort_status = "timeout"
                abort_detail = f"`{binary}` exceeded total wall-clock timeout of {timeout:.0f}s; terminated process group."
                break

            time.sleep(poll_interval)
    finally:
        # Always reap the isolated child process group on abort, normal exit, or KeyboardInterrupt/SIGTERM.
        _terminate_process_group(proc)
        try:
            proc.wait(timeout=2.0)
        except subprocess.TimeoutExpired:
            pass
        t_out.join(timeout=2.0)
        t_err.join(timeout=2.0)
    duration = time.monotonic() - started
    stdout_text = "".join(out_chunks)
    stderr_text = "".join(err_chunks)
    ps_note = " (ps unavailable; stop-hook monitoring inactive)" if ps_unavailable else ""

    if abort_status is not None:
        return (
            AttemptRecord(backend, eff_model, eff_effort, abort_status, 2, duration, proc.pid, len(seen_stop_hooks), abort_detail + ps_note),
            stdout_text,
            stderr_text,
        )

    rc = proc.returncode if proc.returncode is not None else 1
    post_classified = classify_output_error(
        stderr_text=stderr_text,
        stdout_text=stdout_text,
        exit_code=rc,
        backend=backend,
    )
    if post_classified is not None:
        status, detail = post_classified
        return (
            AttemptRecord(backend, eff_model, eff_effort, status, 2, duration, proc.pid, len(seen_stop_hooks), detail + ps_note),
            stdout_text,
            stderr_text,
        )

    if rc != 0:
        return (
            AttemptRecord(backend, eff_model, eff_effort, "failed", 2, duration, proc.pid, len(seen_stop_hooks), f"`{binary}` exited with code {rc}.{ps_note}"),
            stdout_text,
            stderr_text,
        )

    if not stdout_text.strip():
        return (
            AttemptRecord(backend, eff_model, eff_effort, "empty_output", 2, duration, proc.pid, len(seen_stop_hooks), f"`{binary}` exited 0 with empty stdout.{ps_note}"),
            stdout_text,
            stderr_text,
        )

    return (
        AttemptRecord(backend, eff_model, eff_effort, "ok", 0, duration, proc.pid, len(seen_stop_hooks), f"Review completed cleanly.{ps_note}"),
        stdout_text,
        stderr_text,
    )


def parse_review_order(raw: str) -> tuple[str, ...]:
    items = tuple(p.strip().lower() for p in raw.split(",") if p.strip())
    if not items:
        raise ValueError("Review order must contain at least one backend")
    unknown = [b for b in items if b not in VALID_BACKENDS]
    if unknown:
        raise ValueError(f"Unsupported review backend(s): {', '.join(unknown)} (valid: {', '.join(DEFAULT_REVIEW_ORDER)})")
    return items


def run_independent_review(
    *,
    cwd: Path,
    prompt: str,
    order: tuple[str, ...] = DEFAULT_REVIEW_ORDER,
    codex_model: str | None = DEFAULT_CODEX_MODEL,
    codex_effort: str = DEFAULT_CODEX_EFFORT,
    model: str = DEFAULT_MODEL,
    effort: str = DEFAULT_EFFORT,
    agy_model: str = DEFAULT_AGY_MODEL,
    agy_secondary_model: str | None = DEFAULT_AGY_SECONDARY_MODEL,
    timeout: float = DEFAULT_TIMEOUT_SECONDS,
    stop_hook_timeout: float = DEFAULT_STOP_HOOK_TIMEOUT_SECONDS,
    stop_hook_max_runs: int = DEFAULT_STOP_HOOK_MAX_RUNS,
    poll_interval: float = DEFAULT_POLL_INTERVAL_SECONDS,
    allow_dirty: bool = False,
    allow_fallback: bool = True,
    report_path: Path | None = None,
) -> int:
    """Execute independent review across `order` (default: codex -> claude -> agy) with automatic fallback."""
    resolved_cwd = cwd.resolve()
    primary = order[0]
    if not resolved_cwd.is_dir():
        return _emit_and_return(
            HealthReport("invalid_cwd", 2, 0.0, None, 0, f"Directory does not exist: {resolved_cwd}", str(resolved_cwd), model, effort, backend=primary),
            stdout_text="",
            stderr_text="",
            report_path=report_path,
        )

    if not allow_dirty:
        dirty, status_out = _is_git_worktree_dirty(resolved_cwd)
        if dirty:
            preview = "; ".join(status_out.splitlines()[:5])
            return _emit_and_return(
                HealthReport(
                    "dirty_worktree",
                    2,
                    0.0,
                    None,
                    0,
                    f"Uncommitted changes detected ({preview}); commit verified changes before review or pass --allow-dirty.",
                    str(resolved_cwd),
                    model,
                    effort,
                    backend=primary,
                ),
                stdout_text="",
                stderr_text="",
                report_path=report_path,
            )

    backends_to_try = order if allow_fallback else (order[0],)
    attempts: list[AttemptRecord] = []
    last_out = ""
    last_err = ""
    total_started = time.monotonic()

    for idx, backend in enumerate(backends_to_try):
        attempt, stdout_text, stderr_text = _run_single_backend(
            backend=backend,
            cwd=resolved_cwd,
            prompt=prompt,
            codex_model=codex_model,
            codex_effort=codex_effort,
            claude_model=model,
            claude_effort=effort,
            agy_model=agy_model,
            timeout=timeout,
            stop_hook_timeout=stop_hook_timeout,
            stop_hook_max_runs=stop_hook_max_runs,
            poll_interval=poll_interval,
        )
        attempts.append(attempt)
        last_out, last_err = stdout_text, stderr_text

        # If `agy` primary model (e.g. claude-opus-5-5-medium) hits rate limit, retry once with secondary agy model.
        if (
            backend == "agy"
            and attempt.status == "rate_limited"
            and allow_fallback
            and agy_secondary_model
            and agy_secondary_model != agy_model
        ):
            print(
                f"[review-health] agy model {agy_model} rate-limited; retrying fallback agy model {agy_secondary_model}...",
                file=sys.stderr,
            )
            attempt2, stdout_text2, stderr_text2 = _run_single_backend(
                backend="agy",
                cwd=resolved_cwd,
                prompt=prompt,
                codex_model=codex_model,
                codex_effort=codex_effort,
                claude_model=model,
                claude_effort=effort,
                agy_model=agy_secondary_model,
                timeout=timeout,
                stop_hook_timeout=stop_hook_timeout,
                stop_hook_max_runs=stop_hook_max_runs,
                poll_interval=poll_interval,
            )
            attempts.append(attempt2)
            attempt, last_out, last_err = attempt2, stdout_text2, stderr_text2

        if attempt.status == "ok":
            total_dur = time.monotonic() - total_started
            fallback_note = ""
            if len(attempts) > 1:
                prev = ", ".join(f"{a.backend}={a.status}" for a in attempts[:-1])
                fallback_note = f" (after fallback from {prev})"
            return _emit_and_return(
                HealthReport(
                    status="ok",
                    exit_code=0,
                    duration_seconds=total_dur,
                    claude_pid=attempt.pid,
                    stop_hook_runs=attempt.stop_hook_runs,
                    detail=attempt.detail + fallback_note,
                    cwd=str(resolved_cwd),
                    model=attempt.model,
                    effort=attempt.effort,
                    backend=attempt.backend,
                    attempts=tuple(attempts),
                ),
                stdout_text=last_out,
                stderr_text=last_err,
                report_path=report_path,
            )

        if attempt.status in NON_FALLBACK_STATUSES:
            break

        if idx < len(backends_to_try) - 1:
            nxt = backends_to_try[idx + 1]
            print(
                f"[review-health] {backend} unavailable ({attempt.status}: {attempt.detail}); falling back to {nxt}...",
                file=sys.stderr,
            )

    final_attempt = attempts[-1]
    total_dur = time.monotonic() - total_started
    summary_detail = (
        final_attempt.detail
        if len(attempts) == 1
        else "All configured reviewers failed: " + "; ".join(f"{a.backend}={a.status} ({a.detail})" for a in attempts)
    )
    return _emit_and_return(
        HealthReport(
            status=final_attempt.status,
            exit_code=2,
            duration_seconds=total_dur,
            claude_pid=final_attempt.pid,
            stop_hook_runs=sum(a.stop_hook_runs for a in attempts),
            detail=summary_detail,
            cwd=str(resolved_cwd),
            model=final_attempt.model,
            effort=final_attempt.effort,
            backend=final_attempt.backend,
            attempts=tuple(attempts),
        ),
        stdout_text=last_out,
        stderr_text=last_err,
        report_path=report_path,
    )


def run_claude_review(
    *,
    cwd: Path,
    prompt: str,
    model: str = DEFAULT_MODEL,
    effort: str = DEFAULT_EFFORT,
    timeout: float = DEFAULT_TIMEOUT_SECONDS,
    stop_hook_timeout: float = DEFAULT_STOP_HOOK_TIMEOUT_SECONDS,
    stop_hook_max_runs: int = DEFAULT_STOP_HOOK_MAX_RUNS,
    poll_interval: float = DEFAULT_POLL_INTERVAL_SECONDS,
    allow_dirty: bool = False,
    report_path: Path | None = None,
    order: tuple[str, ...] = DEFAULT_REVIEW_ORDER,
    codex_model: str | None = DEFAULT_CODEX_MODEL,
    codex_effort: str = DEFAULT_CODEX_EFFORT,
    agy_model: str = DEFAULT_AGY_MODEL,
    agy_secondary_model: str | None = DEFAULT_AGY_SECONDARY_MODEL,
    allow_fallback: bool = True,
) -> int:
    """Backwards-compatible entry point delegating to `run_independent_review` (codex -> claude -> agy)."""
    return run_independent_review(
        cwd=cwd,
        prompt=prompt,
        order=order,
        codex_model=codex_model,
        codex_effort=codex_effort,
        model=model,
        effort=effort,
        agy_model=agy_model,
        agy_secondary_model=agy_secondary_model,
        timeout=timeout,
        stop_hook_timeout=stop_hook_timeout,
        stop_hook_max_runs=stop_hook_max_runs,
        poll_interval=poll_interval,
        allow_dirty=allow_dirty,
        allow_fallback=allow_fallback,
        report_path=report_path,
    )


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="run_claude_review.py",
        description="Run independent pre-push review with automatic fallback (codex review -> claude -> agy).",
    )
    parser.add_argument("--cwd", type=Path, default=Path.cwd(), help="Target repository directory (default: CWD)")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--prompt", default=None, help="Review prompt text")
    group.add_argument("--prompt-file", type=Path, default=None, help="File containing review prompt text")
    parser.add_argument(
        "--order",
        default=",".join(DEFAULT_REVIEW_ORDER),
        help="Comma-separated reviewer fallback priority (default: codex,claude,agy)",
    )
    parser.add_argument("--codex-model", default=DEFAULT_CODEX_MODEL, help="Optional Codex model override (default: host ~/.codex/config.toml)")
    parser.add_argument("--codex-effort", default=DEFAULT_CODEX_EFFORT, help=f"Codex reasoning effort (default: {DEFAULT_CODEX_EFFORT})")
    parser.add_argument("--model", default=DEFAULT_MODEL, help=f"Claude fallback model (default: {DEFAULT_MODEL})")
    parser.add_argument("--effort", default=DEFAULT_EFFORT, help=f"Claude fallback effort level (default: {DEFAULT_EFFORT})")
    parser.add_argument("--agy-model", default=DEFAULT_AGY_MODEL, help=f"Antigravity CLI final fallback model (default: {DEFAULT_AGY_MODEL})")
    parser.add_argument(
        "--agy-secondary-model",
        default=DEFAULT_AGY_SECONDARY_MODEL,
        help=f"Secondary agy model if --agy-model hits rate limit (default: {DEFAULT_AGY_SECONDARY_MODEL}; 'none' disables)",
    )
    parser.add_argument("--no-fallback", action="store_true", help="Run only the first backend in --order without fallback")
    parser.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT_SECONDS, help=f"Per-backend timeout in seconds (default: {DEFAULT_TIMEOUT_SECONDS})")
    parser.add_argument(
        "--stop-hook-timeout",
        type=float,
        default=DEFAULT_STOP_HOOK_TIMEOUT_SECONDS,
        help=f"Single Stop-hook timeout in seconds (default: {DEFAULT_STOP_HOOK_TIMEOUT_SECONDS})",
    )
    parser.add_argument(
        "--stop-hook-max-runs",
        type=int,
        default=DEFAULT_STOP_HOOK_MAX_RUNS,
        help=f"Max Stop-hook invocations before aborting as stop_hook_loop (default: {DEFAULT_STOP_HOOK_MAX_RUNS})",
    )
    parser.add_argument("--poll-interval", type=float, default=DEFAULT_POLL_INTERVAL_SECONDS, help="Watchdog poll interval in seconds")
    parser.add_argument("--allow-dirty", action="store_true", help="Allow running with uncommitted changes")
    parser.add_argument("--report-json", type=Path, default=None, help="Optional path to write JSON health report")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    prompt = args.prompt if args.prompt is not None else args.prompt_file.read_text(encoding="utf-8")
    order = parse_review_order(args.order)
    sec_model = None if (args.agy_secondary_model or "").strip().lower() == "none" else args.agy_secondary_model
    return run_independent_review(
        cwd=args.cwd,
        prompt=prompt,
        order=order,
        codex_model=args.codex_model,
        codex_effort=args.codex_effort,
        model=args.model,
        effort=args.effort,
        agy_model=args.agy_model,
        agy_secondary_model=sec_model,
        timeout=args.timeout,
        stop_hook_timeout=args.stop_hook_timeout,
        stop_hook_max_runs=args.stop_hook_max_runs,
        poll_interval=args.poll_interval,
        allow_dirty=args.allow_dirty,
        allow_fallback=not args.no_fallback,
        report_path=args.report_json,
    )


if __name__ == "__main__":
    raise SystemExit(main())
