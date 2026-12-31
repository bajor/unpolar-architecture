#!/usr/bin/env python3
"""Native behavioral tests for task 017a (017a-bdd): local device-lab and devicectl readiness.

Every test carries @task-017a; B1 and B3 also carry @REQ-DEVICE-FLOOR.
- `DeviceLabReadinessSpecTests` contains plain, sandbox-safe behavioral/architecture tests
  run by `verify_architecture.py specs` locally and in GitHub Actions (zero `sudo` or
  physical hardware required).
- `DeviceLabReadinessDeviceTests` contains live `@device` tests run directly on the lab Mac
  with physical `floor-mobile` and `floor-mac` attached (failing if a floor device is missing).
"""

from __future__ import annotations

import importlib.util
import json
import os
import re
import signal
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from typing import Any

REPO_ROOT_DEFAULT = Path(__file__).resolve().parents[4]
SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"


def _load_preflight_module() -> Any:
    script_path = SCRIPTS_DIR / "device_lab_preflight.py"
    spec = importlib.util.spec_from_file_location("device_lab_preflight", script_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Unable to load module from {script_path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


preflight = _load_preflight_module()


def arch_root() -> Path:
    override = os.environ.get("UNPOLAR_ARCH_ROOT")
    return Path(override).resolve() if override else REPO_ROOT_DEFAULT


def load_yaml(path: Path) -> Any:
    proc = subprocess.run(
        [
            "ruby",
            "-ryaml",
            "-rjson",
            "-e",
            "puts JSON.generate(YAML.safe_load(File.read(ARGV[0]), aliases: true))",
            str(path),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        raise AssertionError(f"Failed to parse YAML {path}: {proc.stderr.strip()}")
    return json.loads(proc.stdout)


def parse_required_devices_from_section_295(root: Path) -> set[str]:
    text = (root / "docs" / "29-device-performance.md").read_text(encoding="utf-8")
    sec = text.split("## 29.5 Device coverage", 1)[1].split("## 29.6 Enforcement by layer", 1)[0]
    required_models: set[str] = set()
    for line in sec.splitlines():
        if line.startswith("|") and "**Required**" in line:
            for model in re.findall(r"`((?:iPad|iPhone|Mac)\d+,\d+)`", line):
                required_models.add(model)
    return required_models


def _ready_boundary_probes() -> dict[str, Any]:
    return {
        "generated_at_utc": "2026-12-31T00:00:00Z",
        "devicectl": {
            "result": {
                "devices": [
                    {
                        "hardwareProperties": {"productType": "iPad15,3", "platform": "iOS", "reality": "physical"},
                        "deviceProperties": {"osVersionNumber": "27.2.1", "osBuildUpdate": "24B156", "developerModeStatus": "enabled"},
                        "connectionProperties": {"pairingState": "paired", "tunnelState": "connected", "transportType": "localNetwork"},
                    },
                    {
                        "hardwareProperties": {"productType": "iPhone18,4", "platform": "iOS", "reality": "physical"},
                        "deviceProperties": {"osVersionNumber": "27.2.1", "osBuildUpdate": "24B156", "developerModeStatus": "enabled"},
                        "connectionProperties": {"pairingState": "paired", "tunnelState": "connected", "transportType": "localNetwork"},
                    },
                ]
            }
        },
        "ddi": {"is_usable": True, "content_is_compatible": True},
        "lock_state": {"reachable": True, "unlocked_since_boot": True, "passcode_required": False},
        "wireless_log_collect": {"ok": True, "observed": "authorized wireless fallback verified"},
        "app_data_export": {"ok": True, "observed": "appDataContainer export verified"},
        "signing": {"valid_dev_identities_count": 2, "ios_profiles_count": 4, "macos_profiles_count": 2},
        "ios_destination": {"eligible": True, "error": None, "next_owner_action": None},
        "floor_mac": {
            "model": "Mac16,12",
            "memory_gib": 16,
            "os_version": "26.5.2",
            "os_build": "25F84",
            "xcode_version": "Xcode 26.6",
            "xcode_build": "17F113",
            "macos_sdk": "macosx26.5",
            "macos_destination_eligible": True,
            "gui_session": "Aqua",
            "valid_dev_identities_count": 2,
            "macos_profiles_count": 2,
            "iops_power_ok": True,
            "caffeinate_ok": True,
            "kernel_footprint_ok": True,
            "privileges_unchanged": True,
        },
    }


class DeviceLabReadinessSpecTests(unittest.TestCase):
    """@task-017a plain portable B1-B3 and A1-A2 checks (sandbox-safe)."""

    def setUp(self) -> None:
        self.root = arch_root()
        self.spec_path = self.root / "docs" / "specs" / "device-lab-readiness.yaml"
        self.runbook_path = self.root / "docs" / "r1-delivery" / "device-lab-readiness.md"
        self.spec = load_yaml(path=self.spec_path)

    def test_b1_preflight_and_record_classify_required_local_rows_and_delegate_ci(self) -> None:
        """@task-017a @REQ-DEVICE-FLOOR B1: Given required floor devices, preflight classifies every required local row as ready or blocked with next_owner_action, matches the YAML schema, and delegates CI rows to 017b/017c."""
        ready_report = preflight.evaluate_readiness(probes=_ready_boundary_probes())
        self.assertEqual(ready_report["overall_status"], "ready")

        blocked_probes = _ready_boundary_probes()
        blocked_probes["ios_destination"] = {
            "eligible": False,
            "error": "iOS 26.5 is not installed",
            "next_owner_action": "Install iOS 26.5 in Xcode > Settings > Components.",
        }
        blocked_report = preflight.evaluate_readiness(probes=blocked_probes)
        self.assertEqual(blocked_report["overall_status"], "blocked")
        blocked_mobile = {d["device_id"]: d for d in blocked_report["required_local_devices"]}["floor-mobile"]
        self.assertEqual(blocked_mobile["status"], "blocked")
        self.assertEqual(blocked_mobile["subchecks"]["os_sdk_compatibility"]["status"], "blocked")
        self.assertTrue(blocked_mobile["subchecks"]["os_sdk_compatibility"].get("next_owner_action"))

        # Verify xcodebuild destination eligibility matches the selected floor-mobile ID specifically.
        mixed_stdout = (
            "Available destinations:\n"
            "  { platform:iOS, arch:arm64e, id:00000000-0000000000000001, name:Other iPhone }\n"
            "Ineligible destinations:\n"
            "  { platform:iOS, arch:arm64e, id:00000000-0000000000000002, name:Floor iPad, error:iOS 26.5 is not installed }\n"
        )
        elig_other, err_other = preflight.parse_ios_destination_eligibility(
            showdestinations_stdout=mixed_stdout,
            selected_device_ids={"00000000-0000000000000002"},
        )
        self.assertFalse(elig_other)
        self.assertIn("iOS 26.5", str(err_other))
        elig_match, _ = preflight.parse_ios_destination_eligibility(
            showdestinations_stdout=mixed_stdout,
            selected_device_ids={"00000000-0000000000000001"},
        )
        self.assertTrue(elig_match)

        # Verify recorded YAML matches the exact same unified schema and delegates CI rows.
        required_subchecks = {
            "floor-mobile": {"connection", "pairing", "developer_mode", "lock_state", "os_sdk_compatibility", "development_signing"},
            "floor-mac": {"connection", "os_sdk_compatibility", "gui_session", "development_signing", "unprivileged_power_telemetry", "kernel_footprint_record"},
        }
        for payload in (ready_report, self.spec):
            devices = {d["device_id"]: d for d in (payload.get("required_local_devices") or [])}
            self.assertEqual(set(devices.keys()), {"floor-mobile", "floor-mac"})
            for dev_id, expected_checks in required_subchecks.items():
                row = devices[dev_id]
                self.assertIn(row["status"], {"ready", "blocked"})
                subchecks = row.get("subchecks") or {}
                self.assertIsInstance(subchecks, dict)
                self.assertTrue(expected_checks.issubset(set(subchecks.keys())), f"{dev_id} missing subchecks")
            delegated = payload.get("delegated_ci_rows") or {}
            self.assertEqual((delegated.get("github_actions_device_lab") or {}).get("owner_card"), "017b")
            self.assertEqual((delegated.get("github_actions_release_signing") or {}).get("owner_card"), "017c")

        if self.spec.get("overall_status") == "ready":
            self.assertTrue(self.spec.get("acceptance_ready"))
            self.assertEqual((self.spec.get("disconnected_device_preflight_run") or {}).get("status"), "passed")

    def test_b2_shared_os_lockfile_prevents_concurrent_local_canaries_including_wrapper_kill(self) -> None:
        """@task-017a @device B2: Given a local canary holding a device's shared OS lockfile, a second concurrent local canary waits or fails, and killing the wrapper while the child still runs never releases the lock early."""
        lock_script = self.root / ".agents" / "skills" / "verify-unpolar-architecture" / "scripts" / "device_lock.py"
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            log_file = td_path / "intervals.jsonl"
            worker = (
                "import json, sys, time; "
                "t0 = time.monotonic(); "
                "time.sleep(0.25); "
                "t1 = time.monotonic(); "
                "open(sys.argv[1], 'a').write(json.dumps({'id': sys.argv[2], 'start': t0, 'end': t1}) + '\\n')"
            )
            p1 = subprocess.Popen([
                sys.executable, str(lock_script), "acquire",
                "--device", "floor-mobile", "--lock-dir", str(td_path),
                "--", sys.executable, "-c", worker, str(log_file), "canary-1",
            ])
            p2 = subprocess.Popen([
                sys.executable, str(lock_script), "acquire",
                "--device", "floor-mobile", "--lock-dir", str(td_path),
                "--", sys.executable, "-c", worker, str(log_file), "canary-2",
            ])
            self.assertEqual(p1.wait(timeout=10), 0)
            self.assertEqual(p2.wait(timeout=10), 0)

            intervals = [json.loads(line) for line in log_file.read_text(encoding="utf-8").splitlines() if line.strip()]
            self.assertEqual(len(intervals), 2)
            intervals.sort(key=lambda item: item["start"])
            self.assertLessEqual(intervals[0]["end"], intervals[1]["start"], f"Canaries overlapped: {intervals}")

            # Verify SIGKILL on wrapper keeps flock held via inherited fd until child finishes.
            started_flag = td_path / "child_started"
            finished_flag = td_path / "child_finished"
            stubborn_child = (
                "import pathlib, signal, sys, time; "
                "signal.signal(signal.SIGTERM, signal.SIG_IGN); "
                "pathlib.Path(sys.argv[1]).write_text('1'); "
                "time.sleep(0.5); "
                "pathlib.Path(sys.argv[2]).write_text('1')"
            )
            holder = subprocess.Popen([
                sys.executable, str(lock_script), "acquire",
                "--device", "floor-mac", "--lock-dir", str(td_path),
                "--", sys.executable, "-c", stubborn_child, str(started_flag), str(finished_flag),
            ])
            for _ in range(50):
                if started_flag.exists():
                    break
                time.sleep(0.02)
            self.assertTrue(started_flag.exists(), "Stubborn child never started")

            holder.send_signal(signal.SIGKILL)
            holder.wait(timeout=5)
            self.assertFalse(finished_flag.exists(), "Child finished before kill check")

            contender_env = dict(os.environ, UNPOLAR_DEVICE_LOCK_HELD="floor-mac,floor-mobile")
            contender = subprocess.run(
                [
                    sys.executable, str(lock_script), "acquire",
                    "--device", "floor-mac", "--lock-dir", str(td_path),
                    "--non-blocking", "--", sys.executable, "-c", "print('overlap')",
                ],
                capture_output=True,
                text=True,
                env=contender_env,
                check=False,
            )
            self.assertEqual(
                contender.returncode,
                75,
                f"Lock was released while orphaned child was still running (rc={contender.returncode})",
            )

            # Once the child finishes, the lock must be acquirable again.
            for _ in range(60):
                if finished_flag.exists():
                    break
                time.sleep(0.02)
            self.assertTrue(finished_flag.exists())
            reacquire_rc = -1
            for _ in range(25):
                after = subprocess.run(
                    [
                        sys.executable, str(lock_script), "acquire",
                        "--device", "floor-mac", "--lock-dir", str(td_path),
                        "--non-blocking", "--", sys.executable, "-c", "print('ok')",
                    ],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                reacquire_rc = after.returncode
                if reacquire_rc == 0:
                    break
                time.sleep(0.02)
            self.assertEqual(reacquire_rc, 0, "Lock was not released after child exited")

    def test_b3_missing_physical_mobile_floor_with_ipad_simulator_blocks_floor_mobile(self) -> None:
        """@task-017a @REQ-DEVICE-FLOOR B3: Given a fake device listing omitting physical floor-mobile and listing an iPad simulator, floor-mobile is blocked with next_owner_action and no simulator fills it."""
        fake_probes = _ready_boundary_probes()
        fake_probes["devicectl"] = {
            "result": {
                "devices": [
                    {
                        "hardwareProperties": {"productType": "iPad15,3", "platform": "iOS Simulator", "reality": "simulator"},
                        "deviceProperties": {"osVersionNumber": "26.2", "osBuildUpdate": "23C54", "developerModeStatus": "enabled"},
                        "connectionProperties": {"pairingState": "paired", "tunnelState": "connected", "transportType": "localHost"},
                    }
                ]
            }
        }
        report = preflight.evaluate_readiness(probes=fake_probes)
        by_id = {d["device_id"]: d for d in report["required_local_devices"]}
        mobile = by_id["floor-mobile"]
        self.assertEqual(mobile["status"], "blocked")
        self.assertFalse(mobile["is_simulator"])
        self.assertIsNone(mobile["product_type"])
        self.assertTrue(mobile["next_owner_actions"], "Blocked floor-mobile row must include next_owner_action")
        self.assertEqual(report["overall_status"], "blocked")

        # Also verify stale CoreDevice localNetwork cache with unreachable tunnel marks connection blocked.
        stale_probes = _ready_boundary_probes()
        stale_probes["lock_state"] = {"reachable": False, "unlocked_since_boot": False, "passcode_required": False}
        stale_report = preflight.evaluate_readiness(probes=stale_probes)
        stale_mobile = {d["device_id"]: d for d in stale_report["required_local_devices"]}["floor-mobile"]
        self.assertEqual(stale_mobile["subchecks"]["connection"]["status"], "blocked")
        self.assertEqual(stale_mobile["status"], "blocked")

    def test_a1_shared_records_contain_no_device_id_signing_identity_or_credential(self) -> None:
        """@task-017a A1: Given the preflight's shared records, none holds a device identifier, signing identity, credential, or machine-local path."""
        for path in (self.spec_path, self.runbook_path):
            content = path.read_text(encoding="utf-8")
            leaks = preflight.scan_for_leaks(text=content)
            self.assertEqual(leaks, [], f"Leak(s) detected in {path.relative_to(self.root)}: {leaks}")

        generated = json.dumps(preflight.evaluate_readiness(probes=_ready_boundary_probes()), indent=2)
        self.assertEqual(preflight.scan_for_leaks(text=generated), [])

    def test_a2_required_physical_devices_of_section_29_5_have_non_simulator_rows(self) -> None:
        """@task-017a A2: Given the required physical devices of section 29.5, every required device has a row and no row is a simulator."""
        required_models = parse_required_devices_from_section_295(root=self.root)
        self.assertEqual(required_models, {"iPhone18,4", "Mac16,12"})
        admitted_mobile = set(preflight.FLOOR_MOBILE_PRODUCT_TYPES)
        for payload in (self.spec, preflight.evaluate_readiness(probes=_ready_boundary_probes())):
            rows = payload.get("required_local_devices") or []
            by_id = {r.get("device_id"): r for r in rows}
            self.assertIn(by_id["floor-mobile"].get("product_type"), admitted_mobile)
            self.assertEqual(by_id["floor-mac"].get("product_type"), "Mac16,12")
            for row in rows:
                self.assertFalse(row.get("is_simulator"), f"Row {row.get('device_id')} must not be a simulator")
                self.assertNotIn("simulator", str(row.get("transport") or "").lower())

    def test_mobile_floor_priority_prefers_iphone_air_then_falls_back_to_ipad_air_m3(self) -> None:
        """@ADR-0099: When both iPhone Air and iPad Air M3 are paired, select iPhone Air first (single device); fall back to iPad Air M3 when iPhone Air is absent or unreachable."""
        both_report = preflight.evaluate_readiness(probes=_ready_boundary_probes())
        both_mobile = {d["device_id"]: d for d in both_report["required_local_devices"]}["floor-mobile"]
        self.assertEqual(both_mobile["product_type"], "iPhone18,4")
        self.assertEqual(both_mobile["device_class"], "floor-iphone")
        self.assertIn("iOS 27.2.1", both_mobile["subchecks"]["os_sdk_compatibility"]["observed"])

        ipad_only = _ready_boundary_probes()
        ipad_only["devicectl"]["result"]["devices"] = [
            d for d in ipad_only["devicectl"]["result"]["devices"]
            if d["hardwareProperties"]["productType"] == "iPad15,3"
        ]
        ipad_report = preflight.evaluate_readiness(probes=ipad_only)
        ipad_mobile = {d["device_id"]: d for d in ipad_report["required_local_devices"]}["floor-mobile"]
        self.assertEqual(ipad_mobile["product_type"], "iPad15,3")
        self.assertEqual(ipad_mobile["device_class"], "floor-ipad")
        self.assertIn("iPadOS 27.2.1", ipad_mobile["subchecks"]["os_sdk_compatibility"]["observed"])

        # Live fallback path: locked iPhone Air falls back to ready iPad Air M3 with isolated temp dirs.
        from unittest import mock

        probed_dirs: list[Path] = []

        def fake_probe_mobile(*, selected: dict[str, Any], td_path: Path):
            probed_dirs.append(td_path)
            ptype = selected["hardwareProperties"]["productType"]
            if ptype == "iPhone18,4":
                return (
                    {"reachable": True, "unlocked_since_boot": True, "passcode_required": True},
                    {"is_usable": True, "content_is_compatible": True},
                    {"ok": True, "observed": "ok"},
                    {"ok": True, "observed": "ok"},
                )
            return (
                {"reachable": True, "unlocked_since_boot": True, "passcode_required": False},
                {"is_usable": True, "content_is_compatible": True},
                {"ok": True, "observed": "ok"},
                {"ok": True, "observed": "ok"},
            )

        def fake_run(cmd: list[str], **kwargs: Any):
            if cmd[:4] == ["xcrun", "devicectl", "list", "devices"]:
                out_path = Path(cmd[cmd.index("--json-output") + 1])
                out_path.write_text(json.dumps(_ready_boundary_probes()["devicectl"]), encoding="utf-8")
                return subprocess.CompletedProcess(cmd, 0, "", "")
            return subprocess.CompletedProcess(cmd, 0, "", "")

        with tempfile.TemporaryDirectory() as lock_td:
            with (
                mock.patch.object(preflight.subprocess, "run", side_effect=fake_run),
                mock.patch.object(preflight, "_probe_live_floor_mobile", side_effect=fake_probe_mobile),
                mock.patch.object(preflight, "_probe_xcode_destination_ios", return_value=(True, None)),
                mock.patch.object(preflight, "_probe_xcode_destination_macos", return_value=True),
                mock.patch.object(preflight, "_probe_signing_counts", return_value={"valid_dev_identities_count": 1, "ios_profiles_count": 1, "macos_profiles_count": 1}),
                mock.patch.object(preflight, "_probe_power_telemetry", return_value=(True, True)),
                mock.patch.object(preflight, "run_kernel_footprint_canary", return_value={"ok": True}),
            ):
                probes = preflight.collect_live_probes(lock_dir=Path(lock_td))
        self.assertEqual(probes["selected_mobile_product_type"], "iPad15,3")
        self.assertEqual(len(probed_dirs), 2)
        self.assertNotEqual(probed_dirs[0], probed_dirs[1])


class DeviceLabReadinessDeviceTests(unittest.TestCase):
    """@task-017a @device live hardware checks (run explicitly on the lab Mac with floor devices)."""

    def test_b1_live_preflight_passes_when_floor_devices_connected_and_fails_if_missing(self) -> None:
        """@task-017a @REQ-DEVICE-FLOOR @device B1: Live preflight acquires shared per-device locks, verifies attached floor-mobile + floor-mac, emits zero A1 leaks, and fails if a required device is absent."""
        preflight_script = arch_root() / ".agents" / "skills" / "verify-unpolar-architecture" / "scripts" / "device_lab_preflight.py"
        proc = subprocess.run(
            [sys.executable, str(preflight_script), "--json"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, f"Live preflight failed (missing/blocked floor device): {proc.stdout}\n{proc.stderr}")
        self.assertEqual(preflight.scan_for_leaks(text=proc.stdout), [])
        report = json.loads(proc.stdout)
        self.assertEqual(report["overall_status"], "ready")
        by_id = {d["device_id"]: d for d in report["required_local_devices"]}
        self.assertEqual(by_id["floor-mobile"]["status"], "ready")
        self.assertEqual(by_id["floor-mac"]["status"], "ready")

    def test_b4_live_kernel_footprint_canary_preserves_privileges(self) -> None:
        """@task-017a @device B4: Given the approved agent user on the lab Mac, collecting a canary kernel record succeeds and user privileges are identical before and after."""
        priv_before = preflight.privilege_fingerprint()
        record = preflight.run_kernel_footprint_canary()
        priv_after = preflight.privilege_fingerprint()
        self.assertTrue(record["ok"], f"Kernel footprint canary failed: {record}")
        self.assertGreater(record["phys_footprint"], 0)
        self.assertGreaterEqual(record["ledger_phys_footprint_peak"], record["phys_footprint"])
        self.assertEqual(priv_before, priv_after, "User privileges changed across kernel record collection")


if __name__ == "__main__":
    suite_names = ["DeviceLabReadinessSpecTests"]
    if os.environ.get("UNPOLAR_RUN_DEVICE_TESTS") == "1":
        suite_names.append("DeviceLabReadinessDeviceTests")
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    for name in suite_names:
        suite.addTests(loader.loadTestsFromTestCase(globals()[name]))
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    raise SystemExit(0 if result.wasSuccessful() else 1)
