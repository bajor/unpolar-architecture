#!/usr/bin/env python3
"""Native behavioral tests for task 017a (017a-bdd): local device-lab and devicectl readiness.

Every test carries @task-017a; B1 and B3 also carry @REQ-DEVICE-FLOOR.
Reads docs/ and exercises scripts/ directly from the commit under test
(override via UNPOLAR_ARCH_ROOT for disposable seeded-deviation checks).
"""

from __future__ import annotations

import importlib.util
import json
import os
import re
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


class DeviceLabReadinessSpecTests(unittest.TestCase):
    """@task-017a B1-B4 and A1-A2 behavioral/architecture checks."""

    def setUp(self) -> None:
        self.root = arch_root()
        self.spec_path = self.root / "docs" / "specs" / "device-lab-readiness.yaml"
        self.runbook_path = self.root / "docs" / "r1-delivery" / "device-lab-readiness.md"
        self.spec = load_yaml(path=self.spec_path)

    def test_b1_required_local_rows_recorded_as_ready_or_blocked_with_next_owner_action(self) -> None:
        """@task-017a @REQ-DEVICE-FLOOR @device B1: Given required floor devices, local preflight records each required row as ready or blocked with next_owner_action, and delegates CI rows to 017b/017c."""
        devices = {d["device_id"]: d for d in (self.spec.get("required_local_devices") or [])}
        self.assertEqual(set(devices.keys()), {"floor-mobile", "floor-mac"})

        required_subchecks = {
            "floor-mobile": {"connection", "pairing", "developer_mode", "lock_state", "os_sdk_compatibility", "development_signing"},
            "floor-mac": {"connection", "os_sdk_compatibility", "gui_session", "development_signing", "unprivileged_power_telemetry", "kernel_footprint_record"},
        }
        for dev_id, expected_checks in required_subchecks.items():
            row = devices[dev_id]
            self.assertIn(row["status"], {"ready", "blocked"})
            subchecks = row.get("subchecks") or {}
            self.assertTrue(expected_checks.issubset(set(subchecks.keys())), f"{dev_id} missing subchecks")
            blocked_count = 0
            for cname, cdata in subchecks.items():
                self.assertIn(cdata["status"], {"ready", "blocked"}, f"{dev_id}.{cname} invalid status")
                self.assertTrue(str(cdata.get("observed") or "").strip())
                if cdata["status"] == "blocked":
                    blocked_count += 1
                    self.assertTrue(str(cdata.get("next_owner_action") or "").strip(), f"{dev_id}.{cname} blocked without next_owner_action")
            if blocked_count > 0:
                self.assertEqual(row["status"], "blocked")
                self.assertTrue(len(row.get("next_owner_actions") or []) >= blocked_count)

        delegated = self.spec.get("delegated_ci_rows") or {}
        self.assertEqual((delegated.get("github_actions_device_lab") or {}).get("owner_card"), "017b")
        self.assertEqual((delegated.get("github_actions_release_signing") or {}).get("owner_card"), "017c")
        if self.spec.get("overall_status") == "ready":
            self.assertTrue(self.spec.get("acceptance_ready"))
            self.assertEqual((self.spec.get("disconnected_device_preflight_run") or {}).get("status"), "passed")

    def test_b2_shared_os_lockfile_prevents_concurrent_local_canaries(self) -> None:
        """@task-017a @device B2: Given a local canary holding a device's shared OS lockfile, a second concurrent local canary waits or fails and the two never overlap."""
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
            cmd1 = [
                sys.executable, str(lock_script), "acquire",
                "--device", "floor-mobile", "--lock-dir", str(td_path),
                "--", sys.executable, "-c", worker, str(log_file), "canary-1",
            ]
            cmd2 = [
                sys.executable, str(lock_script), "acquire",
                "--device", "floor-mobile", "--lock-dir", str(td_path),
                "--", sys.executable, "-c", worker, str(log_file), "canary-2",
            ]
            p1 = subprocess.Popen(cmd1)
            p2 = subprocess.Popen(cmd2)
            self.assertEqual(p1.wait(timeout=10), 0)
            self.assertEqual(p2.wait(timeout=10), 0)

            intervals = [json.loads(line) for line in log_file.read_text(encoding="utf-8").splitlines() if line.strip()]
            self.assertEqual(len(intervals), 2)
            intervals.sort(key=lambda item: item["start"])
            self.assertLessEqual(
                intervals[0]["end"],
                intervals[1]["start"],
                f"Concurrent local canaries overlapped: {intervals}",
            )

            # Verify non-blocking contention exits 75 while lock is held.
            holder = subprocess.Popen([
                sys.executable, str(lock_script), "acquire",
                "--device", "floor-mac", "--lock-dir", str(td_path),
                "--", sys.executable, "-c", "import time; time.sleep(0.4)",
            ])
            try:
                deadline = td_path / "floor-mac.lock"
                contender_rc = -1
                for _ in range(40):
                    if deadline.exists():
                        contender = subprocess.run(
                            [
                                sys.executable, str(lock_script), "acquire",
                                "--device", "floor-mac", "--lock-dir", str(td_path),
                                "--non-blocking", "--", sys.executable, "-c", "print('should-not-run')",
                            ],
                            capture_output=True,
                            text=True,
                            check=False,
                        )
                        contender_rc = contender.returncode
                        if contender_rc == 75:
                            break
                    time.sleep(0.02)
                self.assertEqual(contender_rc, 75, "Non-blocking contender did not fail with busy exit code 75")
            finally:
                holder.wait(timeout=10)

    def test_b3_missing_physical_mobile_floor_with_ipad_simulator_blocks_floor_mobile(self) -> None:
        """@task-017a @REQ-DEVICE-FLOOR B3: Given a fake device listing omitting physical floor-mobile and listing an iPad simulator, floor-mobile is blocked with next_owner_action and no simulator fills it."""
        fake_probes: dict[str, Any] = {
            "generated_at_utc": "2026-12-11T00:00:00Z",
            "devicectl": {
                "result": {
                    "devices": [
                        {
                            "hardwareProperties": {
                                "productType": "iPad15,3",
                                "platform": "iOS Simulator",
                                "reality": "simulator",
                            },
                            "deviceProperties": {
                                "osVersionNumber": "26.2",
                                "osBuildUpdate": "23C54",
                                "developerModeStatus": "enabled",
                            },
                            "connectionProperties": {
                                "pairingState": "paired",
                                "tunnelState": "connected",
                                "transportType": "localHost",
                            },
                        }
                    ]
                }
            },
            "ddi": {"is_usable": True, "content_is_compatible": True},
            "lock_state": {"unlocked_since_boot": True, "passcode_required": False},
            "wireless_log_collect": {"ok": True, "observed": "n/a"},
            "app_data_export": {"ok": True, "observed": "n/a"},
            "signing": {"valid_dev_identities_count": 1, "ios_profiles_count": 1, "macos_profiles_count": 1},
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
                "valid_dev_identities_count": 1,
                "macos_profiles_count": 1,
                "iops_power_ok": True,
                "caffeinate_ok": True,
                "kernel_footprint_ok": True,
                "privileges_unchanged": True,
            },
        }
        report = preflight.evaluate_readiness(probes=fake_probes)
        by_id = {d["device_id"]: d for d in report["devices"]}
        mobile = by_id["floor-mobile"]
        self.assertEqual(mobile["status"], "blocked")
        self.assertFalse(mobile["is_simulator"])
        self.assertIsNone(mobile["product_type"])
        self.assertTrue(mobile["next_owner_actions"], "Blocked floor-mobile row must include next_owner_action")
        self.assertEqual(report["overall_status"], "blocked")

        # Also verify stale CoreDevice localNetwork cache with unreachable tunnel marks connection blocked.
        stale_probes = json.loads(json.dumps(fake_probes))
        stale_probes["devicectl"]["result"]["devices"] = [
            {
                "hardwareProperties": {"productType": "iPad15,3", "platform": "iOS", "reality": "physical"},
                "deviceProperties": {"osVersionNumber": "27.2.1", "osBuildUpdate": "24B156", "developerModeStatus": "enabled"},
                "connectionProperties": {"pairingState": "paired", "tunnelState": "disconnected", "transportType": "localNetwork"},
            }
        ]
        stale_probes["lock_state"] = {"reachable": False, "unlocked_since_boot": False, "passcode_required": False}
        stale_report = preflight.evaluate_readiness(probes=stale_probes)
        stale_mobile = {d["device_id"]: d for d in stale_report["devices"]}["floor-mobile"]
        stale_conn = {c["name"]: c for c in stale_mobile["subchecks"]}["connection"]
        self.assertEqual(stale_conn["status"], "blocked")
        self.assertEqual(stale_mobile["status"], "blocked")

    def test_b4_kernel_footprint_canary_preserves_privileges(self) -> None:
        """@task-017a @device B4: Given the approved agent user on the lab Mac, collecting a canary kernel record succeeds and user privileges are identical before and after."""
        if sys.platform == "darwin":
            priv_before = preflight.privilege_fingerprint()
            record = preflight.run_kernel_footprint_canary()
            priv_after = preflight.privilege_fingerprint()
            self.assertTrue(record["ok"], f"Kernel footprint canary failed: {record}")
            self.assertGreater(record["phys_footprint"], 0)
            self.assertGreaterEqual(record["ledger_phys_footprint_peak"], record["phys_footprint"])
            self.assertEqual(priv_before, priv_after, "User privileges changed across kernel record collection")
        else:
            devices = {d["device_id"]: d for d in self.spec["required_local_devices"]}
            krow = devices["floor-mac"]["subchecks"]["kernel_footprint_record"]
            self.assertEqual(krow["status"], "ready")

    def test_a1_shared_records_contain_no_device_id_signing_identity_or_credential(self) -> None:
        """@task-017a A1: Given the preflight's shared records, none holds a device identifier, signing identity, credential, or machine-local path."""
        for path in (self.spec_path, self.runbook_path):
            content = path.read_text(encoding="utf-8")
            leaks = preflight.scan_for_leaks(text=content)
            self.assertEqual(leaks, [], f"Leak(s) detected in {path.relative_to(self.root)}: {leaks}")

    def test_a2_required_physical_devices_of_section_29_5_have_non_simulator_rows(self) -> None:
        """@task-017a A2: Given the required physical devices of section 29.5, every required device has a row and no row is a simulator."""
        required_models = parse_required_devices_from_section_295(root=self.root)
        self.assertEqual(required_models, {"iPad15,3", "Mac16,12"})
        rows = self.spec.get("required_local_devices") or []
        recorded_models = {r.get("product_type") for r in rows}
        self.assertTrue(required_models.issubset(recorded_models), f"Missing required models: {required_models - recorded_models}")
        for row in rows:
            self.assertFalse(row.get("is_simulator"), f"Row {row.get('device_id')} must not be a simulator")
            self.assertNotIn("simulator", str(row.get("transport") or "").lower())


if __name__ == "__main__":
    unittest.main()
