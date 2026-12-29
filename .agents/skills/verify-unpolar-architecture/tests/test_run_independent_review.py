#!/usr/bin/env python3
"""Unit tests for the independent pre-push review runner fallback chain (codex -> claude -> agy)."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[4]
SCRIPTS_DIR = ROOT / ".agents" / "skills" / "implement-next-r1-ticket" / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import run_claude_review as review_runner  # noqa: E402


class IndependentReviewFallbackTests(unittest.TestCase):
    def test_build_backend_commands_match_sanctioned_read_only_medium_effort_forms(self) -> None:
        codex_cmd, codex_bin, codex_model, codex_eff = review_runner.build_backend_command(
            backend="codex",
            prompt="audit diff",
        )
        self.assertEqual(codex_bin, "codex")
        self.assertEqual(codex_model, "config-default")
        self.assertEqual(codex_eff, "medium")
        self.assertEqual(
            codex_cmd,
            [
                "codex",
                "review",
                "-c",
                'sandbox_mode="read-only"',
                "-c",
                'model_reasoning_effort="medium"',
                "audit diff",
            ],
        )

        claude_cmd, claude_bin, claude_model, claude_eff = review_runner.build_backend_command(
            backend="claude",
            prompt="audit diff",
        )
        self.assertEqual(claude_bin, "claude")
        self.assertEqual(claude_model, "opus")
        self.assertEqual(claude_eff, "medium")
        self.assertEqual(
            claude_cmd,
            ["claude", "--model", "opus", "--effort", "medium", "--strict-mcp-config", "-p", "audit diff"],
        )

        agy_cmd, agy_bin, agy_model, _ = review_runner.build_backend_command(
            backend="agy",
            prompt="audit diff",
        )
        self.assertEqual(agy_bin, "agy")
        self.assertEqual(agy_model, "claude-opus-5-5-medium")
        self.assertEqual(
            agy_cmd,
            ["agy", "--model", "claude-opus-5-5-medium", "--mode", "plan", "-p", "audit diff"],
        )

    def test_codex_exit_zero_usage_limit_is_detected_and_mcp_noise_is_ignored(self) -> None:
        usage_limit_stdout = (
            "OpenAI Codex v0.167.0\n"
            "--------\n"
            "ERROR: You’ve hit your usage limit. Upgrade to Pro or try again at 11:33 AM.\n"
            "codex\n"
            "Review was interrupted. Please re-run /review and wait for it to complete.\n"
        )
        res = review_runner.classify_output_error(
            stderr_text="",
            stdout_text=usage_limit_stdout,
            exit_code=0,
            backend="codex",
        )
        self.assertIsNotNone(res)
        assert res is not None
        self.assertEqual(res[0], "rate_limited")

        # Unrelated MCP transport auth noise AND echoed prompt/diff prose mentioning
        # "rate limit" or "unauthorized" must NOT abort a healthy Codex review.
        mcp_and_diff_stderr = (
            "user\n"
            "Verify rate limit and unauthorized handling in diff.\n"
            '2026-12-29T07:22:06Z ERROR rmcp::transport::worker: worker quit with fatal: '
            'Transport channel closed, when AuthRequired(AuthRequiredError { error_description: "Authentication required" })\n'
            "+    assert status == 'rate_limited'\n"
        )
        res_clean = review_runner.classify_output_error(
            stderr_text=mcp_and_diff_stderr,
            stdout_text="VERDICT: PASS — 0 findings.",
            exit_code=0,
            backend="codex",
        )
        self.assertIsNone(res_clean)

        interrupted_only = "codex\nReview was interrupted. Please re-run /review and wait for it to complete.\n"
        res_int = review_runner.classify_output_error(
            stderr_text="",
            stdout_text=interrupted_only,
            exit_code=0,
            backend="codex",
        )
        self.assertIsNotNone(res_int)
        assert res_int is not None
        self.assertEqual(res_int[0], "interrupted")

    def test_dirty_worktree_and_no_fallback_and_parse_order(self) -> None:
        self.assertEqual(review_runner.parse_review_order("codex, claude, agy"), ("codex", "claude", "agy"))
        with self.assertRaises(ValueError):
            review_runner.parse_review_order("codex,unknown")

        with tempfile.TemporaryDirectory() as tmp:
            called: list[str] = []
            with (
                patch.object(review_runner, "_is_git_worktree_dirty", return_value=(True, " M file.py")),
                patch.object(review_runner, "_run_single_backend", side_effect=lambda **kw: called.append(str(kw["backend"]))),
            ):
                rc = review_runner.run_independent_review(cwd=Path(tmp), prompt="Review", allow_dirty=False)
            self.assertEqual(rc, 2)
            self.assertEqual(called, [])

            # --no-fallback stops after primary failure without invoking secondary backends
            called_nf: list[str] = []

            def fail_primary(**kw: object) -> tuple[review_runner.AttemptRecord, str, str]:
                b = str(kw["backend"])
                called_nf.append(b)
                return (
                    review_runner.AttemptRecord(b, "config-default", "medium", "rate_limited", 2, 0.1, None, 0, "limit"),
                    "",
                    "",
                )

            with patch.object(review_runner, "_run_single_backend", side_effect=fail_primary):
                rc_nf = review_runner.run_independent_review(
                    cwd=Path(tmp),
                    prompt="Review",
                    allow_dirty=True,
                    allow_fallback=False,
                )
            self.assertEqual(rc_nf, 2)
            self.assertEqual(called_nf, ["codex"])

    def test_fallback_chain_codex_rate_limited_then_claude_auth_error_then_agy_succeeds(self) -> None:
        calls: list[tuple[str, str]] = []

        def fake_run_single(**kwargs: object) -> tuple[review_runner.AttemptRecord, str, str]:
            backend = str(kwargs["backend"])
            agy_model = str(kwargs["agy_model"])
            calls.append((backend, agy_model))
            if backend == "codex":
                return (
                    review_runner.AttemptRecord("codex", "config-default", "medium", "rate_limited", 2, 1.2, 101, 0, "Codex hit usage limit."),
                    "",
                    "",
                )
            if backend == "claude":
                return (
                    review_runner.AttemptRecord("claude", "opus", "medium", "auth_error", 2, 0.4, 102, 0, "Claude not logged in."),
                    "",
                    "",
                )
            if backend == "agy" and agy_model == "claude-opus-5-5-medium":
                return (
                    review_runner.AttemptRecord("agy", agy_model, "medium", "rate_limited", 2, 0.8, 103, 0, "Anthropic quota on agy."),
                    "",
                    "",
                )
            return (
                review_runner.AttemptRecord("agy", agy_model, "medium", "ok", 0, 2.5, 104, 0, "Review completed cleanly."),
                "VERDICT: PASS\n",
                "",
            )

        with tempfile.TemporaryDirectory() as tmp:
            report_file = Path(tmp) / "report.json"
            with patch.object(review_runner, "_run_single_backend", side_effect=fake_run_single):
                rc = review_runner.run_independent_review(
                    cwd=Path(tmp),
                    prompt="Review commit",
                    allow_dirty=True,
                    report_path=report_file,
                )
            self.assertEqual(rc, 0)
            self.assertEqual(
                calls,
                [
                    ("codex", "claude-opus-5-5-medium"),
                    ("claude", "claude-opus-5-5-medium"),
                    ("agy", "claude-opus-5-5-medium"),
                    ("agy", "gemini-4-neon-medium"),
                ],
            )
            report = json.loads(report_file.read_text(encoding="utf-8"))
            self.assertEqual(report["status"], "ok")
            self.assertEqual(report["backend"], "agy")
            self.assertEqual(report["model"], "gemini-4-neon-medium")
            self.assertEqual(len(report["attempts"]), 4)

    def test_stop_hook_loop_aborts_without_falling_back_to_next_reviewer(self) -> None:
        calls: list[str] = []

        def fake_run_single(**kwargs: object) -> tuple[review_runner.AttemptRecord, str, str]:
            backend = str(kwargs["backend"])
            calls.append(backend)
            if backend == "codex":
                return (
                    review_runner.AttemptRecord("codex", "config-default", "medium", "missing_binary", 2, 0.0, None, 0, "missing"),
                    "",
                    "",
                )
            return (
                review_runner.AttemptRecord("claude", "opus", "medium", "stop_hook_loop", 2, 5.0, 200, 2, "Stop hook looped"),
                "",
                "",
            )

        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(review_runner, "_run_single_backend", side_effect=fake_run_single):
                rc = review_runner.run_independent_review(
                    cwd=Path(tmp),
                    prompt="Review commit",
                    allow_dirty=True,
                )
            self.assertEqual(rc, 2)
            self.assertEqual(calls, ["codex", "claude"])


if __name__ == "__main__":
    unittest.main()
