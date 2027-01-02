#!/usr/bin/env python3
"""Unit and seeded-break regression tests for R2 audit hardening, MOD-01 modularity, and R2/OPT delivery tooling."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[4]
NEXT_TICKET = REPO_ROOT / ".agents" / "skills" / "implement-next-r1-ticket" / "scripts" / "next_ticket.py"
LINEAR_PLAN = REPO_ROOT / ".agents" / "skills" / "implement-next-r1-ticket" / "scripts" / "linear_plan.py"
SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"

sys.path.insert(0, str(SCRIPTS_DIR))
import r2_checks  # noqa: E402
import verify_architecture  # noqa: E402


def _copy_arch_subset(dst: Path) -> None:
    """Copy minimal docs/ tree into a disposable temp directory for mutation tests."""
    for rel in (
        "docs/specs",
        "docs/r1-delivery",
        "docs/r2-delivery",
        "docs/optimization-delivery",
        "docs/measurements",
        "docs/20-enforcement.md",
        "agents/unpolar-inference/.agents/skills",
    ):
        src = REPO_ROOT / rel
        target = dst / rel
        if src.is_dir():
            shutil.copytree(src, target)
        elif src.is_file():
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, target)


def _set_card_frontmatter(path: Path, updates: dict[str, str]) -> None:
    raw = path.read_text(encoding="utf-8")
    header, body = raw.split("\n---\n", 1)
    lines = header.splitlines()
    for key, val in updates.items():
        prefix = f"{key}:"
        replaced = False
        for i, line in enumerate(lines):
            if line.startswith(prefix):
                lines[i] = f"{key}: {val}"
                replaced = True
                break
        if not replaced:
            lines.append(f"{key}: {val}")
    path.write_text("\n".join(lines) + "\n---\n" + body, encoding="utf-8")


class R2ToolingAndLifecycleTests(unittest.TestCase):
    """Verify next_ticket.py R2/OPT selection, cross-release Done prereqs, and linear_plan.py R2 optimization mapping."""

    def test_r2_and_opt_check_pass_on_live_repo(self) -> None:
        for rel in ("R1", "R2", "R3", "OPT"):
            proc = subprocess.run(
                [sys.executable, str(NEXT_TICKET), "--root", str(REPO_ROOT), "--release", rel, "--check"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, f"--release {rel} --check failed: {proc.stderr or proc.stdout}")

    def test_r2_active_lifecycle_with_done_r1_prereq_and_explicit_id(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _copy_arch_subset(root)
            # Mark 065a Done, activate all 7 R2 performance-research cards to Planned, and mark R2-01 Done.
            _set_card_frontmatter(
                root / "docs/r1-delivery/tasks/065a-r1-full-device-performance-baseline-before-r2.md",
                {
                    "status": "Done",
                    "completed_at": "2027-01-01",
                    "completed_commit": '"0123456789abcdef0123456789abcdef01234567"',
                    "completed_ref": '"https://github.com/bajor/unpolar/pull/999"',
                },
            )
            for tasks_dir in (root / "docs/r2-delivery/tasks", root / "docs/optimization-delivery/tasks"):
                for p in tasks_dir.glob("*.md"):
                    raw = p.read_text(encoding="utf-8")
                    fm = raw.split("\n---\n", 1)[0]
                    if "\nrelease: R2" in fm and "\nstatus: Deferred" in fm:
                        _set_card_frontmatter(p, {"status": "Planned"})
            _set_card_frontmatter(
                root / "docs/r2-delivery/tasks/R2-01-open-source-inference-engines-review.md",
                {
                    "status": "Done",
                    "completed_at": "2027-01-02",
                    "completed_commit": '"fedcba9876543210fedcba9876543210fedcba98"',
                    "completed_ref": '"https://github.com/bajor/unpolar-architecture/pull/1000"',
                },
            )

            # --check must pass with Done R2-01 depending on cross-release R1 Done 065a.
            chk = subprocess.run(
                [sys.executable, str(NEXT_TICKET), "--root", str(root), "--release", "R2", "--check"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(chk.returncode, 0, f"R2 active lifecycle --check failed: {chk.stderr or chk.stdout}")

            # Explicit --id O01 must resolve cross-release Done 065a cleanly (zero unmet_dependencies).
            sel = subprocess.run(
                [sys.executable, str(NEXT_TICKET), "--root", str(root), "--release", "R2", "--id", "O01", "--json"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(sel.returncode, 0, f"R2 --id O01 failed: {sel.stderr or sel.stdout}")
            data = json.loads(sel.stdout)
            self.assertEqual(data["next_ticket"]["id"], "O01")
            self.assertEqual(data["next_ticket"]["unmet_dependencies"], [])

            # Shared r2-delivery/HANDOFF.md tracking active R2 card O01 must not break `--release R3 --check`.
            r2_handoff = root / "docs/r2-delivery/HANDOFF.md"
            r2_handoff.write_text(
                r2_handoff.read_text(encoding="utf-8").replace(
                    "state: idle\nactive_task: null",
                    'state: in_progress\nactive_task: "O01"',
                ),
                encoding="utf-8",
            )
            chk_r3 = subprocess.run(
                [sys.executable, str(NEXT_TICKET), "--root", str(root), "--release", "R3", "--check"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(chk_r3.returncode, 0, f"R3 --check failed during active R2 handoff: {chk_r3.stderr or chk_r3.stdout}")

    def test_r3_card_077_planned_does_not_leak_into_r1_checks(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _copy_arch_subset(root)
            _set_card_frontmatter(root / "docs/r1-delivery/tasks/077-model-import-and-rollback.md", {"status": "Planned"})
            _set_card_frontmatter(root / "docs/r1-delivery/tasks/077-bdd-model-import-and-rollback.md", {"status": "Planned"})
            chk_r1 = subprocess.run(
                [sys.executable, str(NEXT_TICKET), "--root", str(root), "--release", "R1", "--check"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(chk_r1.returncode, 0, f"R1 --check failed when R3 card 077 became Planned: {chk_r1.stderr or chk_r1.stdout}")

    def test_r2_stop_marker_on_o01_halts_pipeline(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _copy_arch_subset(root)
            _set_card_frontmatter(
                root / "docs/optimization-delivery/tasks/O01-baseline-and-cost-model.md",
                {
                    "status": "STOP",
                    "stopped_at": "2027-02-01",
                    "stopped_reason": '"Seeded R2 STOP test on O01"',
                },
            )
            r2_readme = root / "docs/r2-delivery/README.md"
            readme_lines = r2_readme.read_text(encoding="utf-8").splitlines()
            patched = False
            for idx, line in enumerate(readme_lines):
                if "O01-baseline-and-cost-model.md" in line:
                    readme_lines[idx] = line.replace("[O01", "**[STOP]** [O01", 1)
                    patched = True
                    break
            self.assertTrue(patched, "Expected O01 link in docs/r2-delivery/README.md")
            r2_readme.write_text("\n".join(readme_lines) + "\n", encoding="utf-8")
            r2_handoff = root / "docs/r2-delivery/HANDOFF.md"
            r2_handoff.write_text(
                r2_handoff.read_text(encoding="utf-8").replace(
                    "state: idle\nactive_task: null\nlast_completed: null\nstop_reason: null",
                    'state: stopped\nactive_task: "O01"\nlast_completed: null\nstop_reason: "Seeded R2 STOP test on O01"',
                ),
                encoding="utf-8",
            )
            chk = subprocess.run(
                [sys.executable, str(NEXT_TICKET), "--root", str(root), "--release", "R2", "--check"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(chk.returncode, 0, f"R2 STOP check failed: {chk.stderr or chk.stdout}")
            for sibling_rel in ("R3", "OPT"):
                chk_sib = subprocess.run(
                    [sys.executable, str(NEXT_TICKET), "--root", str(root), "--release", sibling_rel, "--check"],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(
                    chk_sib.returncode,
                    0,
                    f"{sibling_rel} --check failed when O01 has valid R2 STOP: {chk_sib.stderr or chk_sib.stdout}",
                )
            sel = subprocess.run(
                [sys.executable, str(NEXT_TICKET), "--root", str(root), "--release", "R2", "--json"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(sel.returncode, 3, f"Expected exit 3 on R2 STOP, got {sel.returncode}: {sel.stdout}")
            self.assertTrue(json.loads(sel.stdout)["halted"])

    def test_linear_plan_models_three_releases_and_adr0101_gates(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(LINEAR_PLAN), "--root", str(REPO_ROOT)],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        issues: dict[str, dict[str, Any]] = {item["id"]: item for item in json.loads(proc.stdout)}
        projects = {item["project"] for item in issues.values()}
        self.assertEqual(
            projects,
            {
                "R1 — inference",
                "R2 — performance research",
                "R3 — decision and optimizations",
            },
        )
        for r2id in ("O01", "O02", "O03", "O04", "O13", "R2-01", "R2-03", "R2-02"):
            self.assertIn(r2id, issues, f"Missing {r2id} in linear_plan.py output")
            self.assertEqual(issues[r2id]["project"], "R2 — performance research")
        for dep in ("O01", "O02", "O03", "O04", "O13", "R2-01", "R2-03"):
            self.assertIn(dep, issues["R2-02"]["blocked_by"])
        self.assertIn("owner-gate", issues["R2-02"]["labels"])

        for r3id in (
            "R3-DEC-01",
            "R3-DEC-02",
            "O05",
            "O06",
            "O07",
            "O08",
            "O10",
            "O11",
            "O12a",
            "O12b",
            "O12c",
            "O12d",
            "O12",
            "O14",
            "O15",
            "ENG-01",
            "ENG-05",
            "CLASS-R2-01",
            "OPT-GUARD-R2-01",
            "RULESET-R2-01",
            "DEV-REACH-R2-01",
            "REL-R2-01",
            "BYOM-01",
            "077",
            "ANE-01",
        ):
            self.assertIn(r3id, issues, f"Missing {r3id} in linear_plan.py output")
            self.assertEqual(issues[r3id]["project"], "R3 — decision and optimizations")
        self.assertIn("R2-02", issues["R3-DEC-01"]["blocked_by"])
        self.assertIn("owner-gate", issues["R3-DEC-01"]["labels"])
        self.assertIn("R3-DEC-01", issues["R3-DEC-02"]["blocked_by"])
        self.assertIn("R3-DEC-02", issues["ENG-01"]["blocked_by"])
        self.assertIn("O15", issues["BYOM-01"]["blocked_by"])
        self.assertIn("CLASS-R2-01", issues["ENG-05"]["blocked_by"])
        self.assertIn("CLASS-R2-01", issues["OPT-GUARD-R2-01"]["blocked_by"])
        self.assertIn("DEV-REACH-R2-01", issues["CLASS-R2-01"]["blocked_by"])
        for withdrawn_id in (
            "R3-00a",
            "R3-01",
            "R3-08",
            "R4-01",
            "R4-08",
            "R7-01",
            "R8-01",
            "R8-SEC-01",
            "L0-01",
            "L1-01",
            "D-01",
            "ENG-R6-01",
            "O09",
            "066b",
        ):
            self.assertNotIn(withdrawn_id, issues, f"Withdrawn card {withdrawn_id} leaked into linear_plan.py")


class R2ModularityAndAntiRegressionTests(unittest.TestCase):
    """Seeded-break proofs ensuring MOD-01 and R2 anti-regression checks fail on degradation."""

    def test_live_r2_checks_pass_cleanly(self) -> None:
        errs = r2_checks.check_r2_specs(root=REPO_ROOT, load_yaml=verify_architecture.ruby_load_yaml)
        self.assertEqual(errs, [], f"Live R2 checks failed: {errs}")

    def test_seeded_r2_reports_only_and_roster_mismatch_fail(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _copy_arch_subset(root)
            contract = root / "docs/specs/r2-delivery-contract.yaml"
            txt = contract.read_text(encoding="utf-8")
            mutated = txt.replace(
                "no_runtime_code_changes: true",
                "no_runtime_code_changes: false",
            ).replace("    - O02\n", "    - O05\n")
            self.assertNotEqual(mutated, txt)
            contract.write_text(mutated, encoding="utf-8")
            errs = r2_checks.check_r2_specs(root=root, load_yaml=verify_architecture.ruby_load_yaml)
            self.assertTrue(any("no_runtime_code_changes" in e for e in errs), errs)
            self.assertTrue(any("active_r2_cards" in e and "disagrees" in e for e in errs), errs)

    def test_seeded_mod01_forbidden_edge_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _copy_arch_subset(root)
            cfg = root / "docs/specs/engine-build-config.example.yaml"
            text = cfg.read_text(encoding="utf-8")
            # Seed a modularity violation: allow unpolar-tokenizer -> ggml-sys.
            mutated = text.replace(
                "    unpolar-tokenizer: [unpolar-core]",
                "    unpolar-tokenizer: [unpolar-core, ggml-sys]",
            )
            self.assertNotEqual(mutated, text)
            cfg.write_text(mutated, encoding="utf-8")
            errs = r2_checks.check_r2_specs(root=root, load_yaml=verify_architecture.ruby_load_yaml)
            self.assertTrue(any("MOD-01" in e and "unpolar-tokenizer" in e for e in errs), f"Expected MOD-01 error, got {errs}")

    def test_seeded_dev_cli_isolation_breach_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _copy_arch_subset(root)
            cfg = root / "docs/specs/engine-build-config.example.yaml"
            text = cfg.read_text(encoding="utf-8")
            mutated = (
                text.replace(
                    "    unpolar-admission: [unpolar-core]",
                    "    unpolar-admission: [unpolar-core, unpolar-dev-cli, tokenizers]",
                )
                .replace(
                    "      default: [unpolar-core, unpolar-admission, unpolar-arena]",
                    "      default: [unpolar-core, unpolar-admission, unpolar-arena, ggml-sys]",
                )
                .replace(
                    "      feature_metal: [unpolar-ggml-runtime, backend-ggml-metal]",
                    "      feature_metal: [unpolar-ggml-runtime]",
                )
                .replace(
                    "        external_dev_only: [tokenizers]",
                    "        external_dev_only: [tokenizers, backend-ggml-cdua]",
                )
                .replace(
                    "      feature_ggml_spi: [unpolar-core, unpolar-ggml-spi]",
                    "      feature_ggml_spi: [unpolar-core, unpolar-ggml-spi, undeclared-crate]\n      feature_illegal_oracle:\n        workspace: [unpolar-core]\n        external_dev_only: [tokenizers]",
                )
                .replace(
                    "    unpolar-testkit:",
                    "    unclassified-dev-helper:\n      default: [unpolar-core]\n    unpolar-testkit:",
                )
                .replace(
                    "    unpolar-ffi: [unpolar-core,",
                    "    unpolar-ffi: [unclassified-dev-helper, unpolar-core,",
                )
                .replace(
                    "      feature_runtime: [unpolar-tokenizer, unpolar-ggml-runtime, backend-ggml-cpu]",
                    "      feature_runtime: [unpolar-tokenizer, unpolar-ggml-runtime, backend-ggml-cpu, tokenizers]\n      feature_extra_bogus: [undeclared-crate]\n      feature_self_cycle: [unpolar-dev-cli]",
                )
                .replace(
                    "      feature_strict_alloc_audit: [unpolar-core, unpolar-arena]",
                    "      feature_strict_alloc_audit: [unpolar-core, unpolar-arena, unpolar-ggml-runtime]",
                )
            )
            self.assertNotEqual(mutated, text)
            cfg.write_text(mutated, encoding="utf-8")
            errs = r2_checks.check_r2_specs(root=root, load_yaml=verify_architecture.ruby_load_yaml)
            self.assertTrue(any("unpolar-admission" in e and "unpolar-dev-cli" in e for e in errs), errs)
            self.assertTrue(any("unpolar-admission" in e and "tokenizers" in e for e in errs), errs)
            self.assertTrue(any("unpolar-ffi" in e and "unclassified-dev-helper" in e for e in errs), errs)
            self.assertTrue(any("dev_only_crate_dependencies keys" in e for e in errs), errs)
            self.assertTrue(any("unpolar-testkit.feature_illegal_oracle" in e and "external_dev_only is allowed ONLY" in e for e in errs), errs)
            self.assertTrue(any("unpolar-dev-cli.default" in e for e in errs), errs)
            self.assertTrue(any("feature_runtime" in e and "tokenizers" in e for e in errs), errs)
            self.assertTrue(any("feature_hf_oracle" in e and "backend-ggml-cdua" in e for e in errs), errs)
            self.assertTrue(any("unpolar-testkit.feature_ggml_spi" in e and "undeclared-crate" in e for e in errs), errs)
            self.assertTrue(any("unpolar-dev-cli.feature_extra_bogus" in e and "undeclared-crate" in e for e in errs), errs)
            self.assertTrue(any("dependency cycle detected" in e and "unpolar-dev-cli -> unpolar-dev-cli" in e for e in errs), errs)
            self.assertTrue(any("feature_metal" in e and "backend-ggml-metal" in e for e in errs), errs)
            self.assertTrue(any("feature_strict_alloc_audit" in e and "transitively reaches" in e for e in errs), errs)

        # Malformed non-string list element (YAML mapping inside feature_runtime), dev-only crate targeting CLI binary,
        # and malformed registry shapes (mapping or list-containing-mapping in dev_only_binaries) must fail MOD-01 cleanly without TypeError:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _copy_arch_subset(root)
            cfg = root / "docs/specs/engine-build-config.example.yaml"
            text = cfg.read_text(encoding="utf-8")
            mutated = text.replace(
                "      feature_runtime: [unpolar-tokenizer, unpolar-ggml-runtime, backend-ggml-cpu]",
                "      feature_runtime: [unpolar-tokenizer, {bad: map}, unpolar-dev-cli]",
            ).replace(
                "      feature_ggml_spi: [unpolar-core, unpolar-ggml-spi]",
                "      feature_ggml_spi: [unpolar-core, unpolar-ggml-spi, unpolar-dev-cli]",
            )
            self.assertNotEqual(mutated, text)
            cfg.write_text(mutated, encoding="utf-8")
            errs = r2_checks.check_r2_specs(root=root, load_yaml=verify_architecture.ruby_load_yaml)
            self.assertTrue(any("feature_runtime" in e and "crate-name strings" in e for e in errs), errs)
            self.assertTrue(any("unpolar-testkit.feature_ggml_spi" in e and "dev-only binary crate" in e for e in errs), errs)
            self.assertTrue(any("dependency cycle detected" in e and "unpolar-dev-cli -> unpolar-dev-cli" in e for e in errs), errs)

        for bad_reg_value in ("{unpolar-dev-cli: false}", "[{bad: map}]"):
            with tempfile.TemporaryDirectory() as td:
                root = Path(td)
                _copy_arch_subset(root)
                cfg = root / "docs/specs/engine-build-config.example.yaml"
                text = cfg.read_text(encoding="utf-8")
                mutated = text.replace(
                    "  dev_only_binaries: [unpolar-dev-cli]",
                    f"  dev_only_binaries: {bad_reg_value}",
                )
                self.assertNotEqual(mutated, text)
                cfg.write_text(mutated, encoding="utf-8")
                errs = r2_checks.check_r2_specs(root=root, load_yaml=verify_architecture.ruby_load_yaml)
                self.assertTrue(any("dev_only_binaries" in e and "list of strings" in e for e in errs), errs)

        # External-crate-spoofed-as-workspace AND prod+dev dual-classification proofs:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _copy_arch_subset(root)
            cfg = root / "docs/specs/engine-build-config.example.yaml"
            text = cfg.read_text(encoding="utf-8")
            mutated = text.replace(
                "    unpolar-core: []",
                "    tokenizers: []\n    unpolar-dev-cli: []\n    unpolar-core: []",
            ).replace(
                "      feature_ggml_spi: [unpolar-core, unpolar-ggml-spi]",
                "      feature_ggml_spi: [unpolar-core, unpolar-ggml-spi, tokenizers]",
            )
            self.assertNotEqual(mutated, text)
            cfg.write_text(mutated, encoding="utf-8")
            errs = r2_checks.check_r2_specs(root=root, load_yaml=verify_architecture.ruby_load_yaml)
            self.assertTrue(
                any("external-only crate(s)" in e and "tokenizers" in e for e in errs),
                errs,
            )
            self.assertTrue(
                any("both production allowed_crate_dependencies and dev-only registries" in e and "unpolar-dev-cli" in e for e in errs),
                errs,
            )

        # Indirect transitive closure & undeclared workspace node proof:
        # 1. unpolar-tokenizer -> unpolar-ggml-runtime leaks ggml-sys to feature_tokenizer
        # 2. unpolar-admission -> unpolar-testkit (with testkit.default -> unpolar-ggml-spi) + undeclared backend-ggml-cuda
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _copy_arch_subset(root)
            cfg = root / "docs/specs/engine-build-config.example.yaml"
            text = cfg.read_text(encoding="utf-8")
            mutated = (
                text.replace(
                    "    unpolar-tokenizer: [unpolar-core]",
                    "    unpolar-tokenizer: [unpolar-core, unpolar-ggml-runtime]",
                )
                .replace(
                    "    unpolar-admission: [unpolar-core]",
                    "    unpolar-admission: [unpolar-core, unpolar-testkit, backend-ggml-cuda]",
                )
                .replace(
                    "      default: [unpolar-core]  # ZERO ggml-sys/CMake",
                    "      default: [unpolar-core, unpolar-ggml-spi]  # ZERO ggml-sys/CMake",
                )
            )
            self.assertNotEqual(mutated, text)
            cfg.write_text(mutated, encoding="utf-8")
            errs = r2_checks.check_r2_specs(root=root, load_yaml=verify_architecture.ruby_load_yaml)
            self.assertTrue(
                any("unpolar-dev-cli.feature_tokenizer transitively reaches forbidden native crate" in e for e in errs),
                errs,
            )
            self.assertTrue(
                any("unpolar-admission" in e and "unpolar-testkit" in e for e in errs),
                errs,
            )
            self.assertTrue(
                any("unpolar-admission" in e and "undeclared workspace crate" in e and "backend-ggml-cuda" in e for e in errs),
                errs,
            )
            self.assertTrue(
                any("unpolar-dev-cli.default reaches undeclared crate" in e and "backend-ggml-cuda" in e for e in errs),
                errs,
            )
            self.assertTrue(
                any("unpolar-dev-cli.default transitively reaches forbidden native crate" in e for e in errs),
                errs,
            )

    def test_seeded_stale_tcb_path_and_sync_commit_drift_fail(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _copy_arch_subset(root)
            fv03 = root / "docs/r2-delivery/tasks/FV-03-uvocab-kani-fuzz-dti-tla-tcb01-and-engine-skill.md"
            fv03.write_text(fv03.read_text(encoding="utf-8") + "\nStale ref: contract/hardware-tcb.yaml and sync_commit.\n", encoding="utf-8")
            errs = r2_checks.check_r2_specs(root=root, load_yaml=verify_architecture.ruby_load_yaml)
            self.assertTrue(any("contract/hardware-tcb.yaml" in e for e in errs), errs)
            self.assertTrue(any("sync_commit" in e for e in errs), errs)

    def test_seeded_device_reachability_invariants_fail(self) -> None:
        # 1. Simulator substitution disabled
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _copy_arch_subset(root)
            dr = root / "docs/specs/device-reachability.example.yaml"
            dr.write_text(
                dr.read_text(encoding="utf-8").replace(
                    "forbid_simulator_or_emulator_substitution: true",
                    "forbid_simulator_or_emulator_substitution: false",
                ),
                encoding="utf-8",
            )
            errs = r2_checks.check_r2_specs(root=root, load_yaml=verify_architecture.ruby_load_yaml)
            self.assertTrue(any("forbid_simulator_or_emulator_substitution" in e for e in errs), errs)

        # 2. Missing status code + verify_execution_host_match disabled
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _copy_arch_subset(root)
            dr = root / "docs/specs/device-reachability.example.yaml"
            txt = dr.read_text(encoding="utf-8")
            txt = txt.replace("code: wrong_execution_host", "code: bogus_code")
            txt = txt.replace("verify_execution_host_match: true", "verify_execution_host_match: false")
            dr.write_text(txt, encoding="utf-8")
            errs = r2_checks.check_r2_specs(root=root, load_yaml=verify_architecture.ruby_load_yaml)
            self.assertTrue(any("wrong_execution_host" in e for e in errs), errs)
            self.assertTrue(any("verify_execution_host_match" in e for e in errs), errs)

        # 3. Incomplete reachability_matrix (missing target in host row)
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _copy_arch_subset(root)
            dr = root / "docs/specs/device-reachability.example.yaml"
            txt = dr.read_text(encoding="utf-8")
            mutated = txt.replace(
                "    floor-mobile-second:\n      mode: direct_attached\n      transport: \"usb_or_localNetwork_devicectl\"\n      requires_bridge: null",
                "",
                1,
            )
            self.assertNotEqual(mutated, txt)
            dr.write_text(mutated, encoding="utf-8")
            errs = r2_checks.check_r2_specs(root=root, load_yaml=verify_architecture.ruby_load_yaml)
            self.assertTrue(any("missing targets" in e and "floor-mobile-second" in e for e in errs), errs)

        # 4. Active R3 card with withdrawn floor-windows execution_host or required_devices fails
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _copy_arch_subset(root)
            r3_dec = root / "docs/r2-delivery/tasks/R3-DEC-01-rust-engine-decision-gate.md"
            _set_card_frontmatter(
                r3_dec,
                {
                    "execution_host": '"floor-windows"',
                    "required_devices": '["linux-opt-host", "floor-windows"]',
                },
            )
            errs = r2_checks.check_r2_specs(root=root, load_yaml=verify_architecture.ruby_load_yaml)
            self.assertTrue(any("R3-DEC-01" in e and "execution_host" in e for e in errs), errs)
            self.assertTrue(any("R3-DEC-01" in e and "floor-windows" in e and "required_devices" in e for e in errs), errs)

    def test_seeded_classification_parity_missing_spec_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _copy_arch_subset(root)
            (root / "docs/specs/engine-classification-parity.example.yaml").unlink()
            errs = r2_checks.check_r2_specs(root=root, load_yaml=verify_architecture.ruby_load_yaml)
            self.assertTrue(any("missing required CLASS-01" in e for e in errs), errs)

    def test_seeded_classification_parity_bounds_and_null_fail(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _copy_arch_subset(root)
            cp = root / "docs/specs/engine-classification-parity.example.yaml"
            txt = cp.read_text(encoding="utf-8")
            txt = txt.replace("max_flip_rate_pct_same_device: 0.5", "max_flip_rate_pct_same_device: 0.6")
            txt = txt.replace("max_abs_calibrated_prob_diff: 0.01", "max_abs_calibrated_prob_diff: null")
            txt = txt.replace("min_delta_f1_vs_r1_ref: -0.01", "min_delta_f1_vs_r1_ref: -0.05")
            cp.write_text(txt, encoding="utf-8")
            errs = r2_checks.check_r2_specs(root=root, load_yaml=verify_architecture.ruby_load_yaml)
            self.assertTrue(any("parity bounds invalid" in e for e in errs), errs)
            self.assertTrue(any("ground_truth_non_inferiority" in e for e in errs), errs)

    def test_seeded_classification_parity_ci_gate_and_opt_guard_fail(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _copy_arch_subset(root)
            ci = root / "docs/specs/inference-ci.example.yml"
            ci.write_text(
                ci.read_text(encoding="utf-8").replace('              "linux-classification-parity",\n', ""),
                encoding="utf-8",
            )
            og = root / "docs/specs/opt-trial-guard.example.yaml"
            og_txt = og.read_text(encoding="utf-8")
            og_txt = og_txt.replace('    - "formal/engine-classification-parity.yaml"\n', "")
            og_txt = og_txt.replace("gates: [TEST-01, TOK-02, DEC-01, DEAD-01, MODEL-05, CLASS-01]", "gates: [TEST-01, TOK-02, DEC-01, DEAD-01, MODEL-05]")
            og.write_text(og_txt, encoding="utf-8")
            errs = r2_checks.check_r2_specs(root=root, load_yaml=verify_architecture.ruby_load_yaml)
            self.assertTrue(any("ci-gate" in e and "linux-classification-parity" in e for e in errs), errs)
            self.assertTrue(any("formal/engine-classification-parity.yaml" in e for e in errs), errs)
            self.assertTrue(any("tier2_functional_and_parity.gates missing `CLASS-01`" in e for e in errs), errs)

    def test_seeded_classification_parity_invariants_and_dag_fail(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _copy_arch_subset(root)
            cp = root / "docs/specs/engine-classification-parity.example.yaml"
            txt = cp.read_text(encoding="utf-8")
            txt = txt.replace("forbid_chaining_against_previous_step: true", "forbid_chaining_against_previous_step: false")
            txt = txt.replace("require_per_language_pass: true", "require_per_language_pass: false")
            txt = txt.replace('id: "SEED-CLASS-07"', 'id: "SEED-BOGUS"')
            cp.write_text(txt, encoding="utf-8")
            cls_card = root / "docs/r2-delivery/tasks/CLASS-R2-01-formal-engine-classification-parity-skill-and-gate.md"
            cls_card.write_text(
                cls_card.read_text(encoding="utf-8").replace(', "DEV-REACH-R2-01"', ""),
                encoding="utf-8",
            )
            errs = r2_checks.check_r2_specs(root=root, load_yaml=verify_architecture.ruby_load_yaml)
            self.assertTrue(any("reference_anchor" in e for e in errs), errs)
            self.assertTrue(any("per-language" in e for e in errs), errs)
            self.assertTrue(any("SEED-CLASS-07" in e for e in errs), errs)
            self.assertTrue(any("DEV-REACH-R2-01" in e for e in errs), errs)

    def test_seeded_ci_regressions_fail(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _copy_arch_subset(root)
            ci = root / "docs/specs/inference-ci.example.yml"
            txt = ci.read_text(encoding="utf-8")
            mutated = txt.replace("cargo xtask check-modularity", "# removed")
            ci.write_text(mutated, encoding="utf-8")
            errs = r2_checks.check_r2_specs(root=root, load_yaml=verify_architecture.ruby_load_yaml)
            self.assertTrue(any("check-modularity" in e for e in errs), errs)

    def test_seeded_release_dev_telemetry_exposure_fails(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _copy_arch_subset(root)
            cfg = root / "docs/specs/engine-build-config.example.yaml"
            txt = cfg.read_text(encoding="utf-8")
            mutated = txt.replace("[debug-tap, dev-telemetry, strict-alloc-audit]", "[debug-tap]")
            self.assertNotEqual(mutated, txt)
            cfg.write_text(mutated, encoding="utf-8")
            abi = root / "docs/specs/unpolar-ffi-abi.md"
            abi_txt = abi.read_text(encoding="utf-8")
            abi.write_text(abi_txt.replace("timings_out != NULL", "timings_out_ignored"), encoding="utf-8")
            errs = r2_checks.check_r2_specs(root=root, load_yaml=verify_architecture.ruby_load_yaml)
            self.assertTrue(any("forbidden_release_features" in e and "dev-telemetry" in e for e in errs), errs)
            self.assertTrue(any("forbidden_release_features" in e and "strict-alloc-audit" in e for e in errs), errs)
            self.assertTrue(any("timings_out != NULL" in e for e in errs), errs)


if __name__ == "__main__":
    unittest.main()
