"""Unit tests for linux-offload rex_offload.py (ADR-0100)."""

from __future__ import annotations

import importlib.util
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

SCRIPT_PATH = Path(__file__).resolve().parents[1] / "scripts" / "rex_offload.py"
SPEC = importlib.util.spec_from_file_location("rex_offload", SCRIPT_PATH)
assert SPEC is not None and SPEC.loader is not None
rex_offload = importlib.util.module_from_spec(SPEC)
sys.modules["rex_offload"] = rex_offload
SPEC.loader.exec_module(rex_offload)


class TestRexOffload(unittest.TestCase):
    def test_config_rejects_empty_or_invalid_host(self) -> None:
        with self.assertRaises(ValueError):
            rex_offload.OffloadConfig(
                host="",
                repo_root=Path("/tmp"),
                repo_name="unpolar-sites",
                origin_url="https://github.com/bajor/unpolar-sites.git",
                remote_repos_root="$HOME/repos",
                sync=True,
                command=("make", "check"),
            )
        with self.assertRaises(ValueError):
            rex_offload.OffloadConfig(
                host="bad host; rm -rf /",
                repo_root=Path("/tmp"),
                repo_name="unpolar-sites",
                origin_url="",
                remote_repos_root="$HOME/repos",
                sync=True,
                command=("make", "check"),
            )

    def test_collect_dirty_paths_handles_added_modified_and_deleted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=root, check=True)
            subprocess.run(["git", "config", "user.name", "Test"], cwd=root, check=True)
            (root / "keep.txt").write_text("v1\n", encoding="utf-8")
            (root / "drop.txt").write_text("bye\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=root, check=True)
            subprocess.run(["git", "commit", "-qm", "init"], cwd=root, check=True)

            (root / "keep.txt").write_text("v2\n", encoding="utf-8")
            (root / "added.txt").write_text("new\n", encoding="utf-8")
            (root / "drop.txt").unlink()

            changed, deleted = rex_offload.collect_dirty_paths(root)
            self.assertEqual(changed, ["added.txt", "keep.txt"])
            self.assertEqual(deleted, ["drop.txt"])

    def test_build_remote_script_preserves_warm_caches_and_sets_in_offload(self) -> None:
        cfg = rex_offload.OffloadConfig(
            host="linux-host",
            repo_root=Path("/tmp/repo"),
            repo_name="unpolar-inference",
            origin_url="https://github.com/bajor/unpolar-inference.git",
            remote_repos_root="$HOME/repos",
            sync=True,
            command=("cargo", "test", "--workspace"),
        )
        script = rex_offload.build_remote_script(
            cfg=cfg,
            remote_tmp="/tmp/unpolar-offload-abc",
            head_sha="a" * 40,
            has_bundle=True,
            has_delta=True,
            has_deleted=True,
        )
        self.assertIn("export UNPOLAR_IN_OFFLOAD=1", script)
        self.assertIn("flock 9", script)
        self.assertIn("-e node_modules", script)
        self.assertIn("-e target", script)
        self.assertIn("-e .venv", script)
        self.assertIn("delta.bundle", script)
        self.assertIn("delta.tar.gz", script)
        self.assertIn("cargo test --workspace", script)

    def test_main_runs_locally_when_already_on_linux(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            with (
                mock.patch.object(rex_offload.sys, "platform", "linux"),
                mock.patch.object(rex_offload.subprocess, "run") as m_run,
                mock.patch.object(rex_offload, "resolve_repo_metadata", return_value=(root, "demo", "")),
            ):
                m_run.return_value = subprocess.CompletedProcess(args=["echo"], returncode=0)
                rc = rex_offload.main(["--repo-dir", str(root), "--", "echo", "hi"])
            self.assertEqual(rc, 0)
            m_run.assert_called_once_with(["echo", "hi"], cwd=root, check=False)

    def test_main_fails_closed_when_host_env_unset_on_macos(self) -> None:
        with (
            mock.patch.object(rex_offload.sys, "platform", "darwin"),
            mock.patch.dict(rex_offload.os.environ, {}, clear=True),
        ):
            rc = rex_offload.main(["--check"])
        self.assertEqual(rc, 2)

    def test_mac_preflight_rejects_local_rust_on_darwin(self) -> None:
        with (
            mock.patch.object(rex_offload.sys, "platform", "darwin"),
            mock.patch.object(rex_offload.shutil, "which", side_effect=lambda name: "/usr/bin/cargo" if name == "cargo" else None),
        ):
            rc = rex_offload.run_mac_preflight()
        self.assertEqual(rc, 1)

    def test_mac_preflight_prunes_only_stale_artifacts_when_low_space(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            home = root / "home"
            apple_root = root / "apple"
            old_dir = apple_root / "builds/old-build"
            fresh_dir = apple_root / "builds/fresh-build"
            old_dir.mkdir(parents=True)
            fresh_dir.mkdir(parents=True)
            old_file = old_dir / "a.bin"
            fresh_file = fresh_dir / "b.bin"
            old_file.write_text("old", encoding="utf-8")
            fresh_file.write_text("new", encoding="utf-8")
            old_ts = time.time() - 13 * 3600
            os.utime(old_file, (old_ts, old_ts))
            os.utime(old_dir, (old_ts, old_ts))

            free_vals = iter([10.0, 25.0, 25.0, 25.0])
            with (
                mock.patch.object(rex_offload.sys, "platform", "darwin"),
                mock.patch.object(rex_offload.shutil, "which", return_value=None),
                mock.patch.object(rex_offload, "free_gib", side_effect=lambda _: next(free_vals)),
            ):
                rc = rex_offload.run_mac_preflight(
                    min_free_gib=15.0,
                    critical_free_gib=5.0,
                    max_age_hours=12.0,
                    home=home,
                    apple_dev_root=apple_root,
                )
            self.assertEqual(rc, 0)
            self.assertFalse(old_dir.exists())
            self.assertTrue(fresh_dir.exists())

    def test_mac_preflight_fails_when_still_below_critical_floor(self) -> None:
        with (
            tempfile.TemporaryDirectory() as tmp,
            mock.patch.object(rex_offload.sys, "platform", "darwin"),
            mock.patch.object(rex_offload.shutil, "which", return_value=None),
            mock.patch.object(rex_offload, "free_gib", return_value=3.0),
        ):
            rc = rex_offload.run_mac_preflight(home=Path(tmp))
        self.assertEqual(rc, 1)


if __name__ == "__main__":
    unittest.main()
