"""Tests for verify_engine_docs_sync.py (gate ENG-04, architecture side). Each failure is seeded."""

from __future__ import annotations

import importlib.util
import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

_SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "verify_engine_docs_sync.py"
_SPEC = importlib.util.spec_from_file_location("verify_engine_docs_sync", _SCRIPT)
sync = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(sync)

POINTER_OK = "# 37. Portable inference engine\n\nSee https://github.com/bajor/unpolar-inference/blob/main/docs/engine/README.md\n"
_HOOK_GIT_ENV = ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR", "GIT_INDEX_FILE", "GIT_PREFIX")


def _git(cwd: Path, *args: str) -> str:
    env = {k: v for k, v in os.environ.items() if k not in _HOOK_GIT_ENV}
    return subprocess.run(
        ["git", *args], cwd=cwd, check=True, capture_output=True, text=True, env=env
    ).stdout.strip()


def _write(repo: Path, rel: str, content: str) -> None:
    path = repo / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def _commit(repo: Path, message: str) -> str:
    _git(repo, "add", "-A")
    _git(repo, "commit", "-m", message)
    return _git(repo, "rev-parse", "HEAD")


def _repo_with_origin(root: Path, name: str) -> Path:
    origin = root / f"{name}-origin.git"
    _git(root, "init", "--bare", "-b", "main", str(origin))
    work = root / name
    _git(root, "clone", str(origin), str(work))
    _git(work, "config", "user.name", "Sync Test")
    _git(work, "config", "user.email", "sync@unpolar.invalid")
    _git(work, "checkout", "-B", "main")
    return work


class EngineDocsSyncTests(unittest.TestCase):
    def setUp(self) -> None:
        patcher = mock.patch.dict(os.environ)
        patcher.start()
        self.addCleanup(patcher.stop)
        for var in _HOOK_GIT_ENV:
            os.environ.pop(var, None)
        self.tmp = Path(tempfile.mkdtemp(prefix="engine-docs-sync-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.inf = _repo_with_origin(self.tmp, "unpolar-inference")
        _write(self.inf, "docs/engine/README.md", "# Engine\n")
        self.docs_a = _commit(self.inf, "docs A")
        _write(self.inf, "Makefile", "all:\n")
        self.same_docs = _commit(self.inf, "no docs change")
        _git(self.inf, "push", "-q", "origin", "main")
        _git(self.inf, "checkout", "-q", "-b", "docs-b")
        _write(self.inf, "docs/engine/README.md", "# Engine\n\nUpdated.\n")
        self.docs_b = _commit(self.inf, "docs B")
        _git(self.inf, "push", "-q", "origin", "docs-b")
        self.arch = _repo_with_origin(self.tmp, "unpolar-architecture")
        self._lock(self.docs_a)
        _write(self.arch, sync.POINTER_REL, POINTER_OK)
        _commit(self.arch, "pin A")
        _git(self.arch, "push", "-q", "origin", "main")
        _git(self.arch, "checkout", "-q", "-b", "change")

    def _lock(self, sha: str) -> None:
        lock = {"repository": sync.EXPECTED_REPOSITORY, "path": sync.EXPECTED_PATH, "commit": sha}
        _write(self.arch, sync.LOCK_REL, json.dumps(lock))

    def _errors(self, branch_safe: bool = True) -> list[str]:
        results = sync.run(self.arch, self.inf, branch_safe=branch_safe, fetch=False)
        return [e for errs in results.values() for e in errs]

    def test_given_engine_change_with_new_pin_to_updated_docs_then_it_passes(self) -> None:
        _write(self.arch, sync.POINTER_REL, POINTER_OK + "\nOne more line.\n")
        self._lock(self.docs_b)
        self.assertEqual(self._errors(), [])

    def test_given_engine_change_without_moving_the_pin_then_it_fails(self) -> None:
        _write(self.arch, "docs/r2-delivery/tasks/PEG-02-x.md", "# PEG-02\n")
        errors = self._errors()
        self.assertTrue(any("did not" in e for e in errors), errors)

    def test_given_pin_moved_to_a_commit_with_identical_docs_then_it_fails(self) -> None:
        _write(self.arch, "docs/adr/0073-x.md", "# ADR\n")
        self._lock(self.same_docs)
        errors = self._errors()
        self.assertTrue(any("identical" in e for e in errors), errors)

    def test_given_strict_mode_and_pin_not_on_inference_main_then_it_fails(self) -> None:
        self._lock(self.docs_b)
        errors = self._errors(branch_safe=False)
        self.assertTrue(any("is not on unpolar-inference origin/main" in e for e in errors), errors)

    def test_given_unknown_pinned_commit_then_it_fails(self) -> None:
        self._lock("0" * 40)
        errors = self._errors()
        self.assertTrue(any("is not in" in e for e in errors), errors)

    def test_given_pointer_with_a_code_block_then_it_fails(self) -> None:
        errors = sync.check_pointer(POINTER_OK + "\n```text\na --> b\n```\n")
        self.assertTrue(any("no code or diagram blocks" in e for e in errors), errors)

    def test_given_pointer_without_the_docs_link_then_it_fails(self) -> None:
        errors = sync.check_pointer("# 37\n\nNothing here.\n")
        self.assertTrue(any("must link" in e for e in errors), errors)

    def test_given_malformed_lock_then_each_field_is_named(self) -> None:
        _, errors = sync.parse_lock(json.dumps({"repository": "x", "path": "y", "commit": "abc"}))
        self.assertEqual(len(errors), 3, errors)

    def test_given_unrelated_architecture_change_then_no_pin_move_is_needed(self) -> None:
        _write(self.arch, "docs/02-something.md", "# Two\n")
        self.assertEqual(self._errors(), [])


if __name__ == "__main__":
    unittest.main()
