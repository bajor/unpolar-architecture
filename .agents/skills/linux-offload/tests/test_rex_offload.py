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

    def test_collect_dirty_paths_respects_gitignore_on_file_to_dir_replacement(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=root, check=True)
            subprocess.run(["git", "config", "user.name", "Test"], cwd=root, check=True)
            (root / "keep.txt").write_text("v1\n", encoding="utf-8")
            (root / "drop.txt").write_text("bye\n", encoding="utf-8")
            (root / "slot").write_text("file\n", encoding="utf-8")
            subprocess.run(["git", "add", "."], cwd=root, check=True)
            subprocess.run(["git", "commit", "-qm", "init"], cwd=root, check=True)

            (root / "keep.txt").write_text("v2\n", encoding="utf-8")
            (root / "added.txt").write_text("new\n", encoding="utf-8")
            (root / "drop.txt").unlink()
            (root / "slot").unlink()
            (root / "slot").mkdir()
            (root / "slot" / ".gitignore").write_text(".env\n", encoding="utf-8")
            (root / "slot" / ".env").write_text("SECRET=1\n", encoding="utf-8")
            (root / "slot" / "nested.txt").write_text("inside\n", encoding="utf-8")

            changed, deleted = rex_offload.collect_dirty_paths(root)
            self.assertEqual(changed, [b"added.txt", b"keep.txt", b"slot/.gitignore", b"slot/nested.txt"])
            self.assertEqual(deleted, [b"drop.txt", b"slot"])

    def test_build_remote_script_security_tilde_expansion_and_fidelity(self) -> None:
        cfg = rex_offload.OffloadConfig(
            host="linux-host",
            repo_root=Path("/tmp/repo"),
            repo_name="unpolar-inference",
            origin_url="https://github.com/bajor/unpolar-inference.git",
            remote_repos_root="~/custom",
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
        self.assertIn("umask 077", script)
        self.assertIn("flock 9", script)
        self.assertIn("git clean -ffdx -q", script)
        self.assertIn("-e node_modules", script)
        self.assertIn("-e target", script)
        self.assertIn("-e .venv", script)
        self.assertIn("deleted.z", script)
        self.assertIn('"+HEAD:refs/offload/head"', script)
        self.assertNotIn("eval echo", script)
        self.assertIn("cargo test --workspace", script)

        # Verify literal tilde expansion resolves to $HOME/custom without duplicating '~'.
        tilde_cmd = (
            'HOME=/home/review; REPOS_ROOT="~/custom"; '
            'case "$REPOS_ROOT" in '
            '"~") RESOLVED="$HOME" ;; '
            "'~/'*) RESOLVED=\"$HOME/${REPOS_ROOT#'~/'}\" ;; "
            '*) RESOLVED="$REPOS_ROOT" ;; esac; printf "%s" "$RESOLVED"'
        )
        probe = subprocess.run(["sh", "-c", tilde_cmd], text=True, capture_output=True, check=True)
        self.assertEqual(probe.stdout, "/home/review/custom")

    def test_main_runs_locally_when_already_on_linux_and_preserves_cmd_env(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            with (
                mock.patch.object(rex_offload.sys, "platform", "linux"),
                mock.patch.dict(rex_offload.os.environ, {"UNPOLAR_OFFLOAD_CMD": "printf '%s' \"$HOME\""}, clear=False),
                mock.patch.object(rex_offload.subprocess, "run") as m_run,
                mock.patch.object(rex_offload, "resolve_repo_metadata", return_value=(root, "demo", "")),
            ):
                m_run.return_value = subprocess.CompletedProcess(args=["sh"], returncode=0)
                rc = rex_offload.main(["--repo-dir", str(root), "--cmd-env", "UNPOLAR_OFFLOAD_CMD"])
            self.assertEqual(rc, 0)
            m_run.assert_called_once_with(["sh", "-c", 'printf \'%s\' "$HOME"'], cwd=root, check=False)

    def test_main_fails_closed_when_host_env_unset_on_macos(self) -> None:
        with (
            mock.patch.object(rex_offload.sys, "platform", "darwin"),
            mock.patch.dict(rex_offload.os.environ, {}, clear=True),
        ):
            rc = rex_offload.main(["--check"])
        self.assertEqual(rc, 2)

    def test_preflight_tools_include_flock_and_tar(self) -> None:
        self.assertIn("flock", rex_offload.PREFLIGHT_TOOLS)
        self.assertIn("tar", rex_offload.PREFLIGHT_TOOLS)

    def test_mac_preflight_rejects_invalid_thresholds_and_local_rust(self) -> None:
        self.assertEqual(rex_offload.run_mac_preflight(critical_free_gib=float("nan")), 2)
        self.assertEqual(rex_offload.run_mac_preflight(max_age_hours=-1.0), 2)
        self.assertEqual(rex_offload.run_mac_preflight(min_free_gib=4.0, critical_free_gib=5.0), 2)
        with (
            mock.patch.object(rex_offload.sys, "platform", "darwin"),
            mock.patch.object(
                rex_offload.shutil,
                "which",
                side_effect=lambda name: "/usr/bin/cargo" if name == "cargo" else None,
            ),
        ):
            self.assertEqual(rex_offload.run_mac_preflight(), 1)

    def test_mac_preflight_respects_12h_cutoff_for_npm_and_deep_dirs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            home = root / "home"
            apple_root = root / "apple"
            old_dir = apple_root / "builds/old-build"
            fresh_dir = apple_root / "builds/fresh-build"
            fresh_npm = home / ".npm/_cacache/fresh-entry"
            old_npm = home / ".npm/_cacache/old-entry"
            for d in (old_dir, fresh_dir, fresh_npm, old_npm):
                d.mkdir(parents=True)
            (old_dir / "a.bin").write_text("old", encoding="utf-8")
            (fresh_dir / "b.bin").write_text("new", encoding="utf-8")
            (fresh_npm / "f").write_text("fresh", encoding="utf-8")
            (old_npm / "o").write_text("old", encoding="utf-8")
            old_ts = time.time() - 13 * 3600
            for p in (old_dir / "a.bin", old_dir, old_npm / "o", old_npm, fresh_dir):
                os.utime(p, (old_ts, old_ts))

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
            self.assertFalse(old_npm.exists())
            self.assertTrue(fresh_dir.exists())
            self.assertTrue(fresh_npm.exists())

    def test_mac_preflight_fails_when_still_below_critical_floor(self) -> None:
        with (
            tempfile.TemporaryDirectory() as tmp,
            mock.patch.object(rex_offload.sys, "platform", "darwin"),
            mock.patch.object(rex_offload.shutil, "which", return_value=None),
            mock.patch.object(rex_offload, "free_gib", return_value=3.0),
        ):
            rc = rex_offload.run_mac_preflight(home=Path(tmp))
        self.assertEqual(rc, 1)

    def test_pick_or_create_session_ignores_owned_offload_sessions(self) -> None:
        ls_out = '{"sessions":[{"session_id":"s1","label":"rex-offload-aaa"}]}'
        new_out = '{"session_id":"s2"}'
        with mock.patch.object(
            rex_offload,
            "run_cmd",
            side_effect=[
                subprocess.CompletedProcess(args=[], returncode=0, stdout=ls_out, stderr=""),
                subprocess.CompletedProcess(args=[], returncode=0, stdout=new_out, stderr=""),
            ],
        ):
            sid, created = rex_offload.pick_or_create_session("linux-host")
        self.assertEqual((sid, created), ("s2", True))

    def test_execute_offload_keeps_owned_session_for_cp_and_cleans_up_on_error(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cfg = rex_offload.OffloadConfig(
                host="linux-host",
                repo_root=root,
                repo_name="demo",
                origin_url="https://example.com/demo.git",
                remote_repos_root="$HOME/repos",
                sync=True,
                command=("echo", "ok"),
            )
            calls: list[tuple[str, str | None]] = []
            cmd_calls: list[list[str]] = []

            def fake_remote(
                host: str,
                script: str,
                label: str = "rex-offload",
                session_id: str | None = None,
            ) -> tuple[int, str]:
                calls.append((label, session_id))
                return 0, ""

            def fake_run_cmd(args: list[str], cwd: Path | None = None, check: bool = False) -> subprocess.CompletedProcess[str]:
                cmd_calls.append(args)
                if args[:3] == ["rex", "cp", "-s"]:
                    return subprocess.CompletedProcess(args=args, returncode=1, stdout="", stderr="cp failed")
                return subprocess.CompletedProcess(args=args, returncode=0, stdout="{}", stderr="")

            with (
                mock.patch.object(rex_offload, "run_cmd", side_effect=fake_run_cmd),
                mock.patch.object(rex_offload, "pick_or_create_session", return_value=("s-owned", True)),
                mock.patch.object(rex_offload, "stage_sync_payload", return_value=("a" * 40, False, True, False)),
                mock.patch.object(rex_offload, "run_remote_script", side_effect=fake_remote),
                mock.patch.object(rex_offload.os, "chmod"),
            ):
                rc = rex_offload.execute_offload(cfg)
            self.assertEqual(rc, 1)
            self.assertEqual(calls, [("rex-offload-mkdir", "s-owned"), ("rex-offload-cleanup", "s-owned")])
            self.assertIn(["rex", "-S", "linux-host", "kill", "s-owned"], cmd_calls)
            self.assertTrue(any(c[:4] == ["rex", "cp", "-s", "s-owned"] for c in cmd_calls))


if __name__ == "__main__":
    unittest.main()
