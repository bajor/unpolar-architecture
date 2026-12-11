#!/usr/bin/env python3
"""Canonical per-device advisory OS lockfile wrapper for task 017a / 017b.

Matches the CLI contract in docs/24-github-actions-automation.md (#243):
  device_lock.py acquire --device <floor-mobile|floor-mac> -- <command...>

Keeps the locked file descriptor open in the child process via `pass_fds` (like
POSIX `flock(1)`) without calling `LOCK_UN`, so even if this wrapper receives
SIGTERM or SIGKILL the OS kernel retains the advisory lock until the child exits.
"""

from __future__ import annotations

import argparse
import contextlib
import enum
import fcntl
import os
import signal
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path

DEFAULT_LOCK_DIR = Path("/tmp/unpolar-device-locks")
LOCK_HELD_ENV = "UNPOLAR_DEVICE_LOCK_HELD"


class FloorDeviceClass(str, enum.Enum):
    FLOOR_MOBILE = "floor-mobile"
    FLOOR_MAC = "floor-mac"


def lock_file_path(device: FloorDeviceClass, lock_dir: Path = DEFAULT_LOCK_DIR) -> Path:
    """Return the canonical advisory lockfile path for a floor device class."""
    return lock_dir / f"{device.value}.lock"


def _held_devices_from_env() -> set[str]:
    raw = os.environ.get(LOCK_HELD_ENV, "")
    return {item.strip() for item in raw.split(",") if item.strip()}


@contextlib.contextmanager
def hold_device_lock(
    *,
    device: FloorDeviceClass,
    lock_dir: Path = DEFAULT_LOCK_DIR,
    non_blocking: bool = False,
) -> Iterator[int]:
    """Acquire an exclusive per-device flock for the current process scope.

    Re-entrant within the same process tree when `UNPOLAR_DEVICE_LOCK_HELD` already
    names `device` (for example, when a caller wraps a script with `device_lock.py`).
    """
    if device.value in _held_devices_from_env():
        yield -1
        return

    lock_dir.mkdir(parents=True, exist_ok=True)
    path = lock_file_path(device=device, lock_dir=lock_dir)
    flags = fcntl.LOCK_EX | (fcntl.LOCK_NB if non_blocking else 0)
    fd = os.open(path, os.O_CREAT | os.O_RDWR, 0o600)
    try:
        fcntl.flock(fd, flags)
    except BaseException:
        os.close(fd)
        raise
    try:
        os.ftruncate(fd, 0)
        os.lseek(fd, 0, os.SEEK_SET)
        os.write(fd, f"pid={os.getpid()} device={device.value}\n".encode())
        yield fd
    finally:
        # Close without LOCK_UN so any child inheriting `fd` via pass_fds keeps the lock.
        os.close(fd)


def run_with_device_lock(
    *,
    device: FloorDeviceClass,
    command: list[str],
    lock_dir: Path = DEFAULT_LOCK_DIR,
    non_blocking: bool = False,
) -> int:
    """Acquire an exclusive OS advisory lock for `device` and run `command`."""
    if not command:
        raise ValueError("Refusing to acquire device lock with an empty command.")
    try:
        with hold_device_lock(device=device, lock_dir=lock_dir, non_blocking=non_blocking) as lock_fd:
            child_env = dict(os.environ)
            held = _held_devices_from_env() | {device.value}
            child_env[LOCK_HELD_ENV] = ",".join(sorted(held))
            pass_fds: tuple[int, ...] = (lock_fd,) if lock_fd >= 0 else ()
            child = subprocess.Popen(command, env=child_env, pass_fds=pass_fds)

            def _forward_signal(signum: int, _frame: object) -> None:
                with contextlib.suppress(ProcessLookupError):
                    child.send_signal(signum)

            prev_term = signal.signal(signal.SIGTERM, _forward_signal)
            prev_int = signal.signal(signal.SIGINT, _forward_signal)
            try:
                return int(child.wait())
            finally:
                signal.signal(signal.SIGTERM, prev_term)
                signal.signal(signal.SIGINT, prev_int)
    except BlockingIOError:
        path = lock_file_path(device=device, lock_dir=lock_dir)
        print(
            f"device-lock: device `{device.value}` is busy (lock held at {path})",
            file=sys.stderr,
        )
        return 75


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="subcommand", required=True)

    acquire = subparsers.add_parser("acquire", help="Acquire an exclusive per-device OS lock.")
    acquire.add_argument(
        "--device",
        required=True,
        choices=[d.value for d in FloorDeviceClass],
        help="Required floor device class.",
    )
    acquire.add_argument(
        "--lock-dir",
        type=Path,
        default=DEFAULT_LOCK_DIR,
        help="Directory holding per-device lockfiles.",
    )
    acquire.add_argument(
        "--non-blocking",
        action="store_true",
        help="Fail immediately with exit code 75 if the lock is already held.",
    )
    acquire.add_argument(
        "command",
        nargs=argparse.REMAINDER,
        help="Command to run while holding the lock (preceded by `--`).",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    command = list(args.command)
    if command and command[0] == "--":
        command = command[1:]
    if not command:
        print("device-lock: missing command after `--`", file=sys.stderr)
        return 2
    return run_with_device_lock(
        device=FloorDeviceClass(args.device),
        command=command,
        lock_dir=args.lock_dir,
        non_blocking=bool(args.non_blocking),
    )


if __name__ == "__main__":
    raise SystemExit(main())
