#!/usr/bin/env python3
"""Regression tests for DAG dangling-dependency checks and GIT_DIR subprocess isolation."""

from __future__ import annotations

import importlib.util
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from types import ModuleType

ARCH_ROOT = Path(__file__).resolve().parents[4]
_VERIFY_SCRIPTS_DIR = str(ARCH_ROOT / ".agents" / "skills" / "verify-unpolar-architecture" / "scripts")
if _VERIFY_SCRIPTS_DIR not in sys.path:
    sys.path.insert(0, _VERIFY_SCRIPTS_DIR)


def _load_module(name: str, path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Unable to load module {name} from {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


va = _load_module(
    "verify_architecture",
    ARCH_ROOT / ".agents" / "skills" / "verify-unpolar-architecture" / "scripts" / "verify_architecture.py",
)
vps = _load_module(
    "verify_performance_sync",
    ARCH_ROOT / ".agents" / "skills" / "verify-performance-sync" / "scripts" / "verify_performance_sync.py",
)


def _write_card(
    path: Path,
    card_id: str,
    status: str,
    deps: list[str],
    *,
    release: str | None = None,
    owner_gate: bool = False,
    repository: str = "github.com/bajor/unpolar-architecture",
) -> None:
    deps_yaml = ", ".join(f'"{d}"' for d in deps)
    extra = ""
    if release:
        extra += f"release: {release}\n"
    if owner_gate:
        extra += "owner_gate: true\n"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        f"---\n"
        f"type: Issue\n"
        f'id: "{card_id}"\n'
        f"repository: {repository}\n"
        f"{extra}"
        f"depends_on: [{deps_yaml}]\n"
        f"status: {status}\n"
        f"---\n"
        f"# {card_id}\n",
        encoding="utf-8",
    )


def _create_minimal_repo(tmp: Path) -> Path:
    root = tmp / "repo"
    shutil.copytree(
        ARCH_ROOT / ".agents" / "skills" / "implement-next-r1-ticket",
        root / ".agents" / "skills" / "implement-next-r1-ticket",
    )
    _write_card(root / "docs" / "r1-delivery" / "tasks" / "001-base.md", "001", "Done", [])
    (root / "docs" / "r1-delivery" / "README.md").write_text(
        "# R1\n\n## Ordered tasks\n\n- [001](tasks/001-base.md)\n",
        encoding="utf-8",
    )
    return root


class DagDanglingDependencyTests(unittest.TestCase):
    def test_given_live_repo_when_check_dag_runs_then_zero_errors(self) -> None:
        result = va.check_dag(ARCH_ROOT)
        self.assertEqual(result["status"], "ok", msg=result["errors"])
        self.assertEqual(result["errors"], [])
        self.assertGreater(result["r2_cards"], 0)

    def test_given_dangling_r2_dependency_when_check_dag_runs_then_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = _create_minimal_repo(Path(tmpdir))
            _write_card(
                root / "docs" / "r2-delivery" / "tasks" / "BYOM-02.md",
                "BYOM-02",
                "Deferred",
                ["MISSING-99-bdd"],
            )
            result = va.check_dag(root)
            self.assertEqual(result["status"], "fail")
            self.assertTrue(
                any("R2 card `BYOM-02` depends on unknown task `MISSING-99-bdd`" in e for e in result["errors"]),
                msg=result["errors"],
            )

    def test_given_dangling_deferred_r1_dependency_when_check_dag_runs_then_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = _create_minimal_repo(Path(tmpdir))
            _write_card(
                root / "docs" / "r1-delivery" / "tasks" / "099-deferred.md",
                "099",
                "Deferred",
                ["P2-01-bdd"],
            )
            result = va.check_dag(root)
            self.assertEqual(result["status"], "fail")
            self.assertTrue(
                any("R1 card `099` (Deferred) depends on unknown task `P2-01-bdd`" in e for e in result["errors"]),
                msg=result["errors"],
            )

    def test_given_r2_dependency_cycle_when_check_dag_runs_then_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = _create_minimal_repo(Path(tmpdir))
            _write_card(root / "docs" / "r2-delivery" / "tasks" / "A-01.md", "A-01", "Deferred", ["B-01"])
            _write_card(root / "docs" / "r2-delivery" / "tasks" / "B-01.md", "B-01", "Deferred", ["A-01"])
            result = va.check_dag(root)
            self.assertEqual(result["status"], "fail")
            self.assertTrue(
                any("R2 DAG cycle detected:" in e for e in result["errors"]),
                msg=result["errors"],
            )

    def test_given_optimization_card_on_deferred_r2_card_when_check_dag_runs_then_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = _create_minimal_repo(Path(tmpdir))
            _write_card(root / "docs" / "r2-delivery" / "tasks" / "ENG-05.md", "ENG-05", "Deferred", [], release="R3")
            _write_card(
                root / "docs" / "optimization-delivery" / "tasks" / "O12.md",
                "O12",
                "Planned",
                ["ENG-05"],
                release="R3",
            )
            result = va.check_dag(root)
            self.assertFalse(any("O12" in e for e in result["errors"]), msg=result["errors"])

    def test_given_optimization_card_on_withdrawn_r2_card_when_check_dag_runs_then_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = _create_minimal_repo(Path(tmpdir))
            _write_card(root / "docs" / "r2-delivery" / "tasks" / "ENG-05.md", "ENG-05", "Withdrawn", [], release="R3")
            _write_card(
                root / "docs" / "optimization-delivery" / "tasks" / "O12.md",
                "O12",
                "Planned",
                ["ENG-05"],
                release="R3",
            )
            result = va.check_dag(root)
            self.assertEqual(result["status"], "fail")
            self.assertTrue(
                any("Optimization card `O12` depends on withdrawn R2 card `ENG-05`" in e for e in result["errors"]),
                msg=result["errors"],
            )

    def test_given_release_outside_r1_r3_or_missing_adr0101_gates_when_check_r2_dag_runs_then_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = _create_minimal_repo(Path(tmpdir))
            r2_dir = root / "docs" / "r2-delivery" / "tasks"
            _write_card(r2_dir / "R4-01.md", "R4-01", "Deferred", [], release="R4")
            _write_card(r2_dir / "R2-01.md", "R2-01", "Deferred", [], release="R2")
            _write_card(r2_dir / "R2-02.md", "R2-02", "Deferred", ["R2-01"], release="R2", owner_gate=False)
            _write_card(r2_dir / "R3-DEC-01.md", "R3-DEC-01", "Deferred", [], release="R3", owner_gate=False)
            _write_card(r2_dir / "R3-DEC-02.md", "R3-DEC-02", "Deferred", [], release="R3")
            _write_card(r2_dir / "ENG-01.md", "ENG-01", "Deferred", [], release="R3")
            _write_card(r2_dir / "BYOM-01.md", "BYOM-01", "Deferred", [], release="R3")
            r2_tasks = va.parse_tasks_dir(r2_dir)
            r1_tasks = va.parse_tasks_dir(root / "docs" / "r1-delivery" / "tasks")
            errs = va.check_r2_dag_and_readme(root=root, r1_tasks=r1_tasks, r2_tasks=r2_tasks, opt_tasks={})
            self.assertTrue(any("R4-01" in e and "{R2, R3}" in e for e in errs), msg=errs)
            self.assertTrue(any("R2-02" in e and "owner_gate" in e for e in errs), msg=errs)
            self.assertTrue(any("R3-DEC-01" in e and "owner_gate" in e for e in errs), msg=errs)
            self.assertTrue(any("R3-DEC-01" in e and "R2-02" in e for e in errs), msg=errs)
            self.assertTrue(any("R3-DEC-02" in e and "R3-DEC-01" in e for e in errs), msg=errs)
            self.assertTrue(any("ENG-01" in e and "R3-DEC-02" in e for e in errs), msg=errs)
            self.assertTrue(any("BYOM-01" in e and "O15" in e for e in errs), msg=errs)

    def test_given_valid_adr0101_r2_r3_chain_when_check_r2_dag_runs_then_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = _create_minimal_repo(Path(tmpdir))
            r2_dir = root / "docs" / "r2-delivery" / "tasks"
            opt_dir = root / "docs" / "optimization-delivery" / "tasks"
            for oid in ("O01", "O02", "O03", "O04", "O13"):
                _write_card(opt_dir / f"{oid}.md", oid, "Deferred", ["001"], release="R2")
            _write_card(opt_dir / "O15.md", "O15", "Deferred", ["R3-DEC-02"], release="R3")
            _write_card(r2_dir / "R2-01.md", "R2-01", "Deferred", ["001"], release="R2")
            _write_card(
                r2_dir / "R2-03.md",
                "R2-03",
                "Deferred",
                ["001"],
                release="R2",
                repository="github.com/bajor/unpolar-inference",
            )
            _write_card(
                r2_dir / "R2-02.md",
                "R2-02",
                "Deferred",
                ["R2-01", "R2-03", "O01", "O02", "O03", "O04", "O13"],
                release="R2",
                owner_gate=True,
            )
            _write_card(r2_dir / "R3-DEC-01.md", "R3-DEC-01", "Deferred", ["R2-02"], release="R3", owner_gate=True)
            _write_card(r2_dir / "R3-DEC-02.md", "R3-DEC-02", "Deferred", ["R3-DEC-01"], release="R3")
            _write_card(r2_dir / "ENG-01.md", "ENG-01", "Deferred", ["R3-DEC-02"], release="R3")
            _write_card(r2_dir / "ENG-06.md", "ENG-06", "Deferred", ["R3-DEC-02"], release="R3")
            _write_card(r2_dir / "BYOM-01.md", "BYOM-01", "Deferred", ["O15"], release="R3")
            (root / "docs" / "r2-delivery" / "README.md").write_text(
                "# R2\n\n"
                "- [O01](../optimization-delivery/tasks/O01.md)\n"
                "- [O02](../optimization-delivery/tasks/O02.md)\n"
                "- [O03](../optimization-delivery/tasks/O03.md)\n"
                "- [O04](../optimization-delivery/tasks/O04.md)\n"
                "- [O13](../optimization-delivery/tasks/O13.md)\n"
                "- [R2-01](tasks/R2-01.md)\n"
                "- [R2-03](tasks/R2-03.md)\n"
                "- [R2-02](tasks/R2-02.md)\n",
                encoding="utf-8",
            )
            r1_tasks = va.parse_tasks_dir(root / "docs" / "r1-delivery" / "tasks")
            r2_tasks = va.parse_tasks_dir(r2_dir)
            opt_tasks = va.parse_tasks_dir(opt_dir)
            errs = va.check_r2_dag_and_readme(root=root, r1_tasks=r1_tasks, r2_tasks=r2_tasks, opt_tasks=opt_tasks)
            self.assertEqual(errs, [])

    def test_given_cross_directory_deferred_cycle_when_check_dag_runs_then_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            root = _create_minimal_repo(Path(tmpdir))
            _write_card(root / "docs" / "r2-delivery" / "tasks" / "BYOM-01.md", "BYOM-01", "Deferred", ["O15"], release="R3")
            _write_card(root / "docs" / "optimization-delivery" / "tasks" / "O14.md", "O14", "Deferred", ["BYOM-01"], release="R3")
            _write_card(root / "docs" / "optimization-delivery" / "tasks" / "O15.md", "O15", "Deferred", ["O14"], release="R3")
            result = va.check_dag(root)
            self.assertEqual(result["status"], "fail")
            self.assertTrue(
                any("Cross-backlog DAG cycle detected:" in e for e in result["errors"]),
                msg=result["errors"],
            )


class PerformanceSyncGitEnvIsolationTests(unittest.TestCase):
    def test_given_worktree_git_env_when_run_cmd_executes_then_git_vars_are_scrubbed(self) -> None:
        original = {k: os.environ.get(k) for k in vps.SCRUBBED_GIT_ENV_VARS}
        try:
            os.environ["GIT_DIR"] = "/nonexistent/outer/.git/worktrees/wt"
            os.environ["GIT_WORK_TREE"] = "/nonexistent/outer"
            os.environ["GIT_COMMON_DIR"] = "/nonexistent/outer/.git"
            with tempfile.TemporaryDirectory() as tmpdir:
                proc = vps.run_cmd(
                    [
                        sys.executable,
                        "-c",
                        "import os; print(','.join(k for k in sorted(os.environ) if k.startswith('GIT_')))",
                    ],
                    cwd=Path(tmpdir),
                )
                self.assertEqual(proc.returncode, 0, msg=proc.stderr)
                leaked = [k for k in proc.stdout.strip().split(",") if k in vps.SCRUBBED_GIT_ENV_VARS]
                self.assertEqual(leaked, [], msg=f"Leaked GIT_* env vars: {leaked}")
        finally:
            for k, val in original.items():
                if val is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = val

    def test_given_stale_r2_tcb_and_abi_symbol_when_r2_parity_runs_then_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            perf = Path(tmpdir) / "perf"
            (perf / "src").mkdir(parents=True)
            (perf / "src" / "silnik-r2.html").write_text(
                "<code>unpolar_ffi_abi_version()</code> PhaseTimingsUs N &ge; 20",
                encoding="utf-8",
            )
            # "144 MiB" must not falsely satisfy "44 MiB" (digit boundary guard).
            (perf / "src" / "bezpieczenstwo-r2.html").write_text(
                "limit 115 MiB oraz 144 MiB i 153,50 MiB",
                encoding="utf-8",
            )
            charts = {
                "arena-tcb-split": {
                    "marks": [{"value": 115}, {"value": 124}, {"value": 180}],
                    "rows": [
                        {"parts": [{"value": 60.25}, {"value": 99.0}, {"value": 2.0}]},
                        {"parts": [{"value": 60.25}, {"value": 41.61}, {"value": 2.0}]},
                    ],
                }
            }
            errs = vps._check_r2_parity(arch_root=ARCH_ROOT, perf_root=perf, charts_data=charts)
            self.assertTrue(any("unpolar_ffi_abi_version" in e for e in errs), msg=errs)
            self.assertTrue(any("ios-decision total_tcb_mib" in e for e in errs), msg=errs)

    def test_given_matching_r2_fixture_when_r2_parity_runs_then_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            arch = Path(tmpdir) / "arch"
            (arch / "docs" / "specs").mkdir(parents=True)
            (arch / "docs" / "specs" / "hardware-tcb.example.yaml").write_text(
                "profiles:\n"
                "  ios-decision:\n"
                "    profile_cap_mib: 124.0\n"
                "    real_load_gate_mib: 115.0\n"
                "    jetsam_limit_mib: 180.0\n"
                "    product_reserve_mib: 2.0\n"
                "    total_tcb_mib: 44.0\n"
                "    tcb_axioms_mib:\n"
                "      a: { max_mib: 44.0, measured_mib: 41.61 }\n"
                "  macos-decision:\n"
                "    total_tcb_mib: 153.5\n",
                encoding="utf-8",
            )
            (arch / "docs" / "specs" / "engine-perf-matrix.example.yaml").write_text(
                "benchmark_protocol:\n"
                "  measured_iterations: 20\n"
                "metrics:\n"
                "  - phase_timings_us.tokenize_us\n",
                encoding="utf-8",
            )
            perf = Path(tmpdir) / "perf"
            (perf / "src").mkdir(parents=True)
            (perf / "src" / "silnik-r2.html").write_text(
                "<code>unpolar_abi_version()</code> PhaseTimingsUs N &ge; 20",
                encoding="utf-8",
            )
            (perf / "src" / "bezpieczenstwo-r2.html").write_text(
                "124/115&#8239;MiB, 44,00&#8239;MiB, 153,50&#8239;MiB",
                encoding="utf-8",
            )
            charts = {
                "arena-tcb-split": {
                    "marks": [{"value": 115}, {"value": 124}, {"value": 180}],
                    "rows": [
                        {"parts": [{"value": 60.25}, {"value": 44.0}, {"value": 2.0}]},
                        {"parts": [{"value": 60.25}, {"value": 41.61}, {"value": 2.0}]},
                    ],
                }
            }
            self.assertEqual(vps._check_r2_parity(arch_root=arch, perf_root=perf, charts_data=charts), [])


if __name__ == "__main__":
    unittest.main()
