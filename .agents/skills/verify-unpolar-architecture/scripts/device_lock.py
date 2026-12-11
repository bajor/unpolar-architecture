#!/usr/bin/env python3
"""Canonical per-device advisory OS lockfile wrapper for task 017a / 017b.

Matches the CLI contract in docs/24-github-actions-automation.md (#243):
  device_lock.py acquire --device <floor-mobile|floor-mac> -- <command...>
"""

from __future__ import annotations

import argparse
import enum
import fcntl
import os
import subprocess
import sys
from pathlib import Path

DEFAULT_LOCK_DIR = Path("/tmp/unpolar-device-locks")


class FloorDeviceClass(str, enum.Enum):
    FLOOR_MOBILE = "floor-mobile"
    FLOOR_MAC = "floor-mac"


def lock_file_path(device: FloorDeviceClass, lock_dir: Path = DEFAULT_LOCK_DIR) -> Path:
    """Return the canonical advisory lockfile path for a floor device class."""
    return lock_dir / f"{device.value}.lock"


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
    lock_dir.mkdir(parents=True, exist_ok=True)
    path = lock_file_path(device=device, lock_dir=lock_dir)
    flags = fcntl.LOCK_EX | (fcntl.LOCK_NB if non_blocking else 0)

    with open(path, "a+", encoding="utf-8") as lock_handle:
        try:
            fcntl.flock(lock_handle.fileno(), flags)
        except BlockingIOError:
            print(
                f"device-lock: device `{device.value}` is busy (lock held at {path})",
                file=sys.stderr,
            )
            return 75
        try:
            lock_handle.seek(0)
            lock_handle.truncate()
            lock_handle.write(f"pid={os.getpid()} device={device.value}\n")
            lock_handle.flush()
            completed = subprocess.run(command, check=False)
            return int(completed.returncode)
        finally:
            fcntl.flock(lock_handle.fileno(), fcntl.LOCK_UN)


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
