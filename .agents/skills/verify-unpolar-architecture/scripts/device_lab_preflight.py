#!/usr/bin/env python3
"""Local device-lab and devicectl preflight checker for task 017a (017a-bdd).

Separates pure readiness evaluation and privacy leak scanning from live Apple CLI
probes so behavioral tests (B1-B4, A1-A2) and seeded deviations run deterministically.
Acquires the shared per-device OS lockfiles (`device_lock.py`) around live floor-mobile
and floor-mac probes, matches `xcodebuild -showdestinations` strictly to the selected
floor-mobile device in memory, and never emits device identifiers, signing identities,
credentials, or machine-local paths into shared output.
"""

from __future__ import annotations

import argparse
import ctypes
import dataclasses
import datetime as dt
import enum
import glob
import hashlib
import importlib.util
import json
import plistlib
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

FLOOR_MOBILE_PRIORITY: tuple[str, ...] = ("iPhone18,4", "iPad15,3")
FLOOR_MOBILE_PRODUCT_TYPES: dict[str, dict[str, str]] = {
    "iPhone18,4": {"device_class": "floor-iphone", "marketing_name": "iPhone Air", "os_name": "iOS", "role": "default"},
    "iPad15,3": {"device_class": "floor-ipad", "marketing_name": "iPad Air M3", "os_name": "iPadOS", "role": "fallback"},
}
FLOOR_MAC_PRODUCT_TYPE = "Mac16,12"

LEAK_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("coredevice_uuid", re.compile(r"\b[0-9A-Fa-f]{8}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{4}-[0-9A-Fa-f]{12}\b")),
    ("apple_udid_24", re.compile(r"\b[0-9A-Fa-f]{8}-[0-9A-Fa-f]{16}\b")),
    ("apple_udid_40", re.compile(r"\b[0-9a-fA-F]{40}\b")),
    ("signing_identity", re.compile(r"(?:Apple Development|Apple Distribution|Developer ID Application):\s+[^(\n]+\([A-Z0-9]{10}\)")),
    ("team_id_paren", re.compile(r"\([A-Z0-9]{10}\)")),
    ("team_prefix_bundle", re.compile(r"\b[A-Z0-9]{10}\.(?:org|app|com)\.")),
    ("coredevice_hostname", re.compile(r"\b[A-Za-z0-9_-]+\.coredevice\.local\b")),
    ("machine_local_path", re.compile(r"(?:/Users/|/home/|/Volumes/)[^\s`'\")]+")),
    ("private_key_block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
]


def _load_device_lock_module() -> Any:
    script_path = Path(__file__).resolve().with_name("device_lock.py")
    spec = importlib.util.spec_from_file_location("unpolar_device_lock", script_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Unable to load device_lock module from {script_path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


device_lock = _load_device_lock_module()


class RowStatus(str, enum.Enum):
    READY = "ready"
    BLOCKED = "blocked"


@dataclasses.dataclass(frozen=True)
class SubCheck:
    status: RowStatus
    observed: str
    next_owner_action: str | None = None

    def to_dict(self) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "status": self.status.value,
            "observed": self.observed,
        }
        if self.next_owner_action is not None:
            payload["next_owner_action"] = self.next_owner_action
        return payload


def scan_for_leaks(text: str, *, allow_commit_shas: set[str] | None = None) -> list[str]:
    """Return any privacy or secret leak hits in shared text (A1)."""
    allowed = {s.lower() for s in (allow_commit_shas or set())}
    findings: list[str] = []
    for label, pattern in LEAK_PATTERNS:
        for match in pattern.finditer(text):
            hit = match.group(0)
            if label == "apple_udid_40" and hit.lower() in allowed:
                continue
            if label == "machine_local_path" and "<name>" in hit:
                continue
            findings.append(f"{label}: `{hit}`")
    return findings


def _is_physical_mobile_candidate(device: dict[str, Any]) -> bool:
    hw = device.get("hardwareProperties") or {}
    product_type = str(hw.get("productType") or "")
    platform = str(hw.get("platform") or "")
    reality = str(hw.get("reality") or "physical").lower()
    if reality != "physical":
        return False
    if "simulator" in platform.lower():
        return False
    return product_type in FLOOR_MOBILE_PRODUCT_TYPES


def ordered_physical_floor_mobile_candidates(devicectl_payload: dict[str, Any]) -> list[dict[str, Any]]:
    """Return paired physical floor-mobile candidates ordered iPhone Air first, iPad Air M3 fallback."""
    devices = (devicectl_payload.get("result") or {}).get("devices") or []
    candidates = [d for d in devices if _is_physical_mobile_candidate(device=d)]
    candidates.sort(
        key=lambda d: (
            FLOOR_MOBILE_PRIORITY.index(str((d.get("hardwareProperties") or {}).get("productType") or ""))
            if str((d.get("hardwareProperties") or {}).get("productType") or "") in FLOOR_MOBILE_PRIORITY
            else len(FLOOR_MOBILE_PRIORITY),
            0 if (d.get("connectionProperties") or {}).get("pairingState") == "paired" else 1,
        )
    )
    return [
        dev
        for dev in candidates
        if (dev.get("connectionProperties") or {}).get("pairingState") == "paired"
        and (dev.get("connectionProperties") or {}).get("tunnelState") != "unavailable"
    ]


def select_physical_floor_mobile(
    devicectl_payload: dict[str, Any],
    *,
    preferred_product_type: str | None = None,
) -> dict[str, Any] | None:
    """Select one available physical floor-mobile device (iPhone Air first, iPad Air M3 fallback); never a simulator."""
    paired = ordered_physical_floor_mobile_candidates(devicectl_payload=devicectl_payload)
    if preferred_product_type:
        for dev in paired:
            if (dev.get("hardwareProperties") or {}).get("productType") == preferred_product_type:
                return dev
    return paired[0] if paired else None


def parse_ios_destination_eligibility(
    *,
    showdestinations_stdout: str,
    selected_device_ids: set[str],
) -> tuple[bool, str | None]:
    """Check whether `xcodebuild -showdestinations` lists the selected floor-mobile device eligible.

    Matches strictly against `selected_device_ids` (UDID / CoreDevice identifier kept only in
    memory, never emitted) so an unrelated paired physical iPhone cannot mark an ineligible
    floor iPad as ready.
    """
    normalized_ids = {item.lower() for item in selected_device_ids if item}
    parts = showdestinations_stdout.split("Ineligible destinations", 1)
    avail = parts[0]
    inelig = parts[1] if len(parts) > 1 else ""

    if normalized_ids:
        for line in avail.splitlines():
            if "platform:iOS," not in line or "iOS Simulator" in line or "placeholder" in line.lower():
                continue
            m_id = re.search(r"\bid:([^,}\s]+)", line)
            if m_id and m_id.group(1).strip().lower() in normalized_ids:
                return True, None
        for line in inelig.splitlines():
            m_id = re.search(r"\bid:([^,}\s]+)", line)
            if m_id and m_id.group(1).strip().lower() in normalized_ids:
                m_err = re.search(r"error:([^}\n]+)", line)
                return False, m_err.group(1).strip() if m_err else "selected floor-mobile device ineligible"

    m_any_err = re.search(r"error:([^}\n]+)", inelig)
    return False, m_any_err.group(1).strip() if m_any_err else "selected floor-mobile device not listed in Available destinations"


def _evaluate_floor_mobile(
    *,
    devicectl_payload: dict[str, Any],
    ios_destination_probe: dict[str, Any],
    ios_signing_probe: dict[str, Any],
    log_collect_probe: dict[str, Any],
    ddi_probe: dict[str, Any],
    lock_state_probe: dict[str, Any],
    app_data_export_probe: dict[str, Any],
    selected_mobile_product_type: str | None = None,
) -> dict[str, Any]:
    dev = select_physical_floor_mobile(
        devicectl_payload=devicectl_payload,
        preferred_product_type=selected_mobile_product_type,
    )
    if dev is None:
        action = (
            "Connect and unlock the paired iPhone Air (iPhone18,4) or fallback iPad Air M3 (iPad15,3) "
            "via USB cable or same-LAN Wi-Fi with auto-lock disabled."
        )
        return {
            "device_id": "floor-mobile",
            "device_class": "floor-iphone",
            "is_simulator": False,
            "status": RowStatus.BLOCKED.value,
            "product_type": None,
            "marketing_name": None,
            "os_version": None,
            "os_build": None,
            "transport": None,
            "subchecks": {
                "connection": SubCheck(
                    status=RowStatus.BLOCKED,
                    observed="No paired, reachable physical floor-mobile device (iPhone18,4 or iPad15,3) found; simulators rejected.",
                    next_owner_action=action,
                ).to_dict()
            },
            "next_owner_actions": [action],
        }

    hw = dev.get("hardwareProperties") or {}
    dp = dev.get("deviceProperties") or {}
    cp = dev.get("connectionProperties") or {}
    product_type = str(hw.get("productType"))
    meta = FLOOR_MOBILE_PRODUCT_TYPES[product_type]
    device_name = meta["marketing_name"]
    os_name = meta["os_name"]
    transport = str(cp.get("transportType") or "unknown")
    os_ver = str(dp.get("osVersionNumber") or "unknown")
    os_build = str(dp.get("osBuildUpdate") or "unknown")

    subchecks: dict[str, SubCheck] = {}
    reachable_ok = bool(lock_state_probe.get("reachable", True))
    conn_ok = transport in {"localNetwork", "wired"} and reachable_ok
    subchecks["connection"] = SubCheck(
        status=RowStatus.READY if conn_ok else RowStatus.BLOCKED,
        observed=(
            f"physical {product_type} reachable via {transport} (tunnel={cp.get('tunnelState')})"
            if conn_ok
            else f"physical {product_type} unreachable via {transport} (CoreDevice tunnel failed; stale pairing cache)"
        ),
        next_owner_action=None if conn_ok else f"Connect paired {device_name} via USB cable or same-LAN local network.",
    )
    subchecks["pairing"] = SubCheck(
        status=RowStatus.READY if cp.get("pairingState") == "paired" else RowStatus.BLOCKED,
        observed=f"pairingState={cp.get('pairingState')}",
        next_owner_action=None if cp.get("pairingState") == "paired" else f"Pair and trust {device_name} with this lab Mac.",
    )
    dev_mode_ok = dp.get("developerModeStatus") == "enabled"
    subchecks["developer_mode"] = SubCheck(
        status=RowStatus.READY if dev_mode_ok else RowStatus.BLOCKED,
        observed=f"developerModeStatus={dp.get('developerModeStatus')}",
        next_owner_action=None if dev_mode_ok else f"Enable Developer Mode on {device_name} under Settings > Privacy & Security.",
    )
    unlocked_ok = bool(lock_state_probe.get("unlocked_since_boot")) and not bool(lock_state_probe.get("passcode_required"))
    subchecks["lock_state"] = SubCheck(
        status=RowStatus.READY if unlocked_ok else RowStatus.BLOCKED,
        observed=f"unlockedSinceBoot={lock_state_probe.get('unlocked_since_boot')}, passcodeRequired={lock_state_probe.get('passcode_required')}",
        next_owner_action=None if unlocked_ok else f"Unlock {device_name} and disable Auto-Lock during device-lab sessions.",
    )
    ddi_ok = bool(ddi_probe.get("is_usable")) and bool(ddi_probe.get("content_is_compatible"))
    xcode_dest_ok = bool(ios_destination_probe.get("eligible"))
    os_sdk_ok = ddi_ok and xcode_dest_ok
    subchecks["os_sdk_compatibility"] = SubCheck(
        status=RowStatus.READY if os_sdk_ok else RowStatus.BLOCKED,
        observed=(
            f"{os_name} {os_ver} ({os_build}); DDI usable={ddi_probe.get('is_usable')} "
            f"compatible={ddi_probe.get('content_is_compatible')}; "
            f"xcodebuild iOS destination eligible={xcode_dest_ok}"
            + (f" ({ios_destination_probe.get('error')})" if ios_destination_probe.get("error") else "")
        ),
        next_owner_action=None
        if os_sdk_ok
        else ios_destination_probe.get("next_owner_action")
        or "Install the matching iOS platform component in Xcode > Settings > Components and verify DDI compatibility.",
    )
    signing_ok = bool(ios_signing_probe.get("valid_dev_identities_count", 0) > 0 and ios_signing_probe.get("ios_profiles_count", 0) > 0)
    subchecks["development_signing"] = SubCheck(
        status=RowStatus.READY if signing_ok else RowStatus.BLOCKED,
        observed=(
            f"valid_dev_identities={ios_signing_probe.get('valid_dev_identities_count', 0)}, "
            f"ios_profiles={ios_signing_probe.get('ios_profiles_count', 0)}"
        ),
        next_owner_action=None
        if signing_ok
        else "Provide an Apple Development signing identity and iOS development provisioning profile on this Mac.",
    )
    log_ok = bool(log_collect_probe.get("ok"))
    subchecks["wireless_log_collect"] = SubCheck(
        status=RowStatus.READY if log_ok else RowStatus.BLOCKED,
        observed=str(log_collect_probe.get("observed") or "not run"),
        next_owner_action=None
        if log_ok
        else str(
            log_collect_probe.get("next_owner_action")
            or "Configure narrow NOPASSWD sudoers rule strictly for `/usr/bin/log collect --device-udid *` (or authorize fallback) without broadening root access."
        ),
    )
    export_ok = bool(app_data_export_probe.get("ok"))
    subchecks["app_data_container_export"] = SubCheck(
        status=RowStatus.READY if export_ok else RowStatus.BLOCKED,
        observed=str(app_data_export_probe.get("observed") or "not run"),
        next_owner_action=None
        if export_ok
        else "Verify containing-app Documents/export/ copy via `xcrun devicectl device copy from --domain-type appDataContainer`.",
    )

    blockers = [sc.next_owner_action for sc in subchecks.values() if sc.status == RowStatus.BLOCKED and sc.next_owner_action]
    return {
        "device_id": "floor-mobile",
        "device_class": meta["device_class"],
        "is_simulator": False,
        "status": RowStatus.READY.value if not blockers else RowStatus.BLOCKED.value,
        "product_type": product_type,
        "marketing_name": meta["marketing_name"],
        "os_version": os_ver,
        "os_build": os_build,
        "transport": transport,
        "subchecks": {name: sc.to_dict() for name, sc in subchecks.items()},
        "next_owner_actions": blockers,
    }


def _evaluate_floor_mac(mac_probe: dict[str, Any]) -> dict[str, Any]:
    subchecks: dict[str, SubCheck] = {}
    model_ok = mac_probe.get("model") == FLOOR_MAC_PRODUCT_TYPE
    subchecks["connection"] = SubCheck(
        status=RowStatus.READY if model_ok else RowStatus.BLOCKED,
        observed=f"local host model={mac_probe.get('model')}, memory_gib={mac_probe.get('memory_gib')}",
        next_owner_action=None if model_ok else f"Run local device-lab preflight on the required floor-mac ({FLOOR_MAC_PRODUCT_TYPE}).",
    )
    os_sdk_ok = bool(mac_probe.get("xcode_version")) and bool(mac_probe.get("macos_destination_eligible"))
    subchecks["os_sdk_compatibility"] = SubCheck(
        status=RowStatus.READY if os_sdk_ok else RowStatus.BLOCKED,
        observed=(
            f"macOS {mac_probe.get('os_version')} ({mac_probe.get('os_build')}); "
            f"{mac_probe.get('xcode_version')} ({mac_probe.get('xcode_build')}); "
            f"macos_sdk={mac_probe.get('macos_sdk')}; destination_eligible={mac_probe.get('macos_destination_eligible')}"
        ),
        next_owner_action=None if os_sdk_ok else "Install Xcode 26.x with macOS SDK and verify `xcodebuild -showdestinations`.",
    )
    gui_ok = mac_probe.get("gui_session") == "Aqua"
    subchecks["gui_session"] = SubCheck(
        status=RowStatus.READY if gui_ok else RowStatus.BLOCKED,
        observed=f"launchctl managername={mac_probe.get('gui_session')}",
        next_owner_action=None if gui_ok else "Log into an active Aqua GUI session on floor-mac.",
    )
    signing_ok = bool(mac_probe.get("valid_dev_identities_count", 0) > 0 and mac_probe.get("macos_profiles_count", 0) > 0)
    subchecks["development_signing"] = SubCheck(
        status=RowStatus.READY if signing_ok else RowStatus.BLOCKED,
        observed=(
            f"valid_dev_identities={mac_probe.get('valid_dev_identities_count', 0)}, "
            f"macos_profiles={mac_probe.get('macos_profiles_count', 0)}"
        ),
        next_owner_action=None
        if signing_ok
        else "Provide an Apple Development certificate and Mac Development provisioning profile on floor-mac.",
    )
    power_ok = bool(mac_probe.get("iops_power_ok")) and bool(mac_probe.get("caffeinate_ok"))
    subchecks["unprivileged_power_telemetry"] = SubCheck(
        status=RowStatus.READY if power_ok else RowStatus.BLOCKED,
        observed=f"IOPSCopyPowerSourcesInfo={mac_probe.get('iops_power_ok')}, caffeinate_dimsu={mac_probe.get('caffeinate_ok')}",
        next_owner_action=None if power_ok else "Verify unprivileged IOPSCopyPowerSourcesInfo and `caffeinate -dimsu` on floor-mac.",
    )
    kernel_ok = bool(mac_probe.get("kernel_footprint_ok")) and bool(mac_probe.get("privileges_unchanged"))
    subchecks["kernel_footprint_record"] = SubCheck(
        status=RowStatus.READY if kernel_ok else RowStatus.BLOCKED,
        observed=(
            f"ledger_phys_footprint_peak_readable={mac_probe.get('kernel_footprint_ok')}, "
            f"privileges_unchanged={mac_probe.get('privileges_unchanged')}"
        ),
        next_owner_action=None if kernel_ok else "Verify unprivileged task_info(TASK_VM_INFO) ledger_phys_footprint_peak canary on floor-mac.",
    )
    blockers = [sc.next_owner_action for sc in subchecks.values() if sc.status == RowStatus.BLOCKED and sc.next_owner_action]
    return {
        "device_id": "floor-mac",
        "device_class": "floor-mac",
        "is_simulator": False,
        "status": RowStatus.READY.value if not blockers else RowStatus.BLOCKED.value,
        "product_type": mac_probe.get("model"),
        "marketing_name": "MacBook Air M4 16 GB",
        "os_version": mac_probe.get("os_version"),
        "os_build": mac_probe.get("os_build"),
        "transport": "localHost",
        "subchecks": {name: sc.to_dict() for name, sc in subchecks.items()},
        "next_owner_actions": blockers,
    }


def evaluate_readiness(probes: dict[str, Any]) -> dict[str, Any]:
    """Pure evaluation from boundary probe snapshots to privacy-safe readiness report."""
    floor_mobile = _evaluate_floor_mobile(
        devicectl_payload=probes["devicectl"],
        ios_destination_probe=probes["ios_destination"],
        ios_signing_probe=probes["signing"],
        log_collect_probe=probes["wireless_log_collect"],
        ddi_probe=probes["ddi"],
        lock_state_probe=probes["lock_state"],
        app_data_export_probe=probes["app_data_export"],
        selected_mobile_product_type=probes.get("selected_mobile_product_type"),
    )
    floor_mac = _evaluate_floor_mac(mac_probe=probes["floor_mac"])
    all_ready = floor_mobile["status"] == RowStatus.READY.value and floor_mac["status"] == RowStatus.READY.value
    return {
        "schema_version": 1,
        "task_id": "017a",
        "observed_at_utc": probes.get("generated_at_utc") or dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "overall_status": RowStatus.READY.value if all_ready else RowStatus.BLOCKED.value,
        "required_local_devices": [floor_mobile, floor_mac],
        "delegated_ci_rows": {
            "github_actions_device_lab": {"owner_card": "017b"},
            "github_actions_release_signing": {"owner_card": "017c"},
        },
    }


def privilege_fingerprint() -> dict[str, str]:
    """Capture a privacy-safe digest of current user identity and sudo privileges."""
    uid_out = subprocess.run(["id"], capture_output=True, text=True, check=True).stdout.strip()
    sudo_proc = subprocess.run(["sudo", "-n", "-l"], capture_output=True, text=True, check=False)
    sudo_sig = hashlib.sha256((sudo_proc.stdout + "\n" + sudo_proc.stderr).encode("utf-8")).hexdigest()[:16]
    uid_sig = hashlib.sha256(uid_out.encode("utf-8")).hexdigest()[:16]
    return {"id_sha256_16": uid_sig, "sudo_l_sha256_16": sudo_sig, "sudo_l_rc": str(sudo_proc.returncode)}


def run_kernel_footprint_canary() -> dict[str, Any]:
    """Read unprivileged kernel phys_footprint + ledger_phys_footprint_peak via task_info."""
    c_src = (
        "#include <mach/mach.h>\n"
        "#include <mach/task_info.h>\n"
        "#include <stdio.h>\n"
        "int main(void) {\n"
        "  task_vm_info_data_t info;\n"
        "  mach_msg_type_number_t count = TASK_VM_INFO_COUNT;\n"
        "  if (task_info(mach_task_self(), TASK_VM_INFO, (task_info_t)&info, &count) != KERN_SUCCESS) return 1;\n"
        "  printf(\"%llu %llu\\n\", (unsigned long long)info.phys_footprint, (unsigned long long)info.ledger_phys_footprint_peak);\n"
        "  return 0;\n"
        "}\n"
    )
    with tempfile.TemporaryDirectory() as td:
        src = Path(td) / "fp_canary.c"
        binary = Path(td) / "fp_canary"
        src.write_text(c_src, encoding="utf-8")
        comp = subprocess.run(["clang", "-O2", str(src), "-o", str(binary)], capture_output=True, text=True, check=False)
        if comp.returncode != 0:
            return {"ok": False, "phys_footprint": 0, "ledger_phys_footprint_peak": 0}
        run = subprocess.run([str(binary)], capture_output=True, text=True, check=False)
        if run.returncode != 0:
            return {"ok": False, "phys_footprint": 0, "ledger_phys_footprint_peak": 0}
        parts = run.stdout.strip().split()
        if len(parts) != 2:
            return {"ok": False, "phys_footprint": 0, "ledger_phys_footprint_peak": 0}
        cur, peak = int(parts[0]), int(parts[1])
        return {"ok": cur > 0 and peak >= cur, "phys_footprint": cur, "ledger_phys_footprint_peak": peak}


def _probe_signing_counts() -> dict[str, int]:
    proc = subprocess.run(["security", "find-identity", "-v", "-p", "codesigning"], capture_output=True, text=True, check=False)
    dev_identities = sum(1 for line in proc.stdout.splitlines() if "Apple Development:" in line)
    ios_profiles = 0
    macos_profiles = 0
    prof_dir = Path.home() / "Library" / "Developer" / "Xcode" / "UserData" / "Provisioning Profiles"
    if prof_dir.is_dir():
        for fpath in glob.glob(str(prof_dir / "*")):
            cms = subprocess.run(["security", "cms", "-D", "-i", fpath], capture_output=True, check=False)
            if cms.returncode != 0:
                continue
            plist = plistlib.loads(cms.stdout)
            platforms = set(plist.get("Platform") or [])
            if "iOS" in platforms:
                ios_profiles += 1
            if "OSX" in platforms:
                macos_profiles += 1
    return {
        "valid_dev_identities_count": dev_identities,
        "ios_profiles_count": ios_profiles,
        "macos_profiles_count": macos_profiles,
    }


def _probe_xcode_destination_ios(*, selected_device_ids: set[str]) -> tuple[bool, str | None]:
    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        (td_path / "Sources").mkdir()
        (td_path / "Sources" / "main.swift").write_text("import Foundation\n", encoding="utf-8")
        (td_path / "project.yml").write_text(
            "name: PreflightCanary\n"
            "options:\n"
            "  bundleIdPrefix: org.unpolar\n"
            "targets:\n"
            "  CanaryiOS:\n"
            "    type: framework\n"
            "    platform: iOS\n"
            '    deploymentTarget: "26.0"\n'
            "    sources: [Sources]\n",
            encoding="utf-8",
        )
        gen = subprocess.run(["xcodegen", "generate"], cwd=td, capture_output=True, text=True, check=False)
        if gen.returncode != 0:
            return False, "xcodegen unavailable"
        proj = str(td_path / "PreflightCanary.xcodeproj")
        ios_p = subprocess.run(
            ["/usr/bin/xcodebuild", "-project", proj, "-scheme", "CanaryiOS", "-showdestinations"],
            capture_output=True,
            text=True,
            check=False,
        )
        return parse_ios_destination_eligibility(
            showdestinations_stdout=ios_p.stdout,
            selected_device_ids=selected_device_ids,
        )


def _probe_xcode_destination_macos() -> bool:
    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        (td_path / "Sources").mkdir()
        (td_path / "Sources" / "main.swift").write_text("import Foundation\n", encoding="utf-8")
        (td_path / "project.yml").write_text(
            "name: PreflightCanary\n"
            "options:\n"
            "  bundleIdPrefix: org.unpolar\n"
            "targets:\n"
            "  CanaryMac:\n"
            "    type: tool\n"
            "    platform: macOS\n"
            '    deploymentTarget: "26.0"\n'
            "    sources: [Sources]\n",
            encoding="utf-8",
        )
        gen = subprocess.run(["xcodegen", "generate"], cwd=td, capture_output=True, text=True, check=False)
        if gen.returncode != 0:
            return False
        proj = str(td_path / "PreflightCanary.xcodeproj")
        mac_p = subprocess.run(
            ["/usr/bin/xcodebuild", "-project", proj, "-scheme", "CanaryMac", "-showdestinations"],
            capture_output=True,
            text=True,
            check=False,
        )
        mac_avail = mac_p.stdout.split("Available destinations", 1)[-1].split("Ineligible destinations", 1)[0]
        return "platform:macOS" in mac_avail and "arch:arm64" in mac_avail


def _probe_power_telemetry() -> tuple[bool, bool]:
    iops_ok = False
    try:
        iokit = ctypes.cdll.LoadLibrary("/System/Library/Frameworks/IOKit.framework/IOKit")
        cf = ctypes.cdll.LoadLibrary("/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation")
        iokit.IOPSCopyPowerSourcesInfo.restype = ctypes.c_void_p
        iokit.IOPSCopyPowerSourcesList.argtypes = [ctypes.c_void_p]
        iokit.IOPSCopyPowerSourcesList.restype = ctypes.c_void_p
        cf.CFArrayGetCount.argtypes = [ctypes.c_void_p]
        cf.CFArrayGetCount.restype = ctypes.c_long
        cf.CFRelease.argtypes = [ctypes.c_void_p]
        info = iokit.IOPSCopyPowerSourcesInfo()
        lst = iokit.IOPSCopyPowerSourcesList(info)
        iops_ok = cf.CFArrayGetCount(lst) >= 1
        cf.CFRelease(lst)
        cf.CFRelease(info)
    except OSError:
        iops_ok = False
    caff = subprocess.run(["caffeinate", "-dimsu", "sleep", "0.1"], capture_output=True, check=False)
    return iops_ok, caff.returncode == 0


def _probe_live_floor_mobile(
    *,
    selected: dict[str, Any],
    td_path: Path,
) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any], dict[str, Any]]:
    identifier = str(selected.get("identifier") or "")
    udid = str((selected.get("hardwareProperties") or {}).get("udid") or "")
    lock_state_probe: dict[str, Any] = {"reachable": False, "unlocked_since_boot": False, "passcode_required": True}
    ddi_probe: dict[str, Any] = {"is_usable": False, "content_is_compatible": False}

    lock_json = td_path / "lock.json"
    lock_p = subprocess.run(
        ["xcrun", "devicectl", "device", "info", "lockState", "--device", identifier, "--json-output", str(lock_json)],
        capture_output=True,
        check=False,
    )
    if lock_p.returncode == 0 and lock_json.exists():
        lr = json.loads(lock_json.read_text(encoding="utf-8")).get("result") or {}
        lock_state_probe = {
            "reachable": True,
            "unlocked_since_boot": bool(lr.get("unlockedSinceBoot")),
            "passcode_required": bool(lr.get("passcodeRequired")),
        }

    ddi_json = td_path / "ddi.json"
    ddi_p = subprocess.run(
        ["xcrun", "devicectl", "device", "info", "ddiServices", "--device", identifier, "--json-output", str(ddi_json)],
        capture_output=True,
        check=False,
    )
    if ddi_p.returncode == 0 and ddi_json.exists():
        dm = (json.loads(ddi_json.read_text(encoding="utf-8")).get("result") or {}).get("ddiMetadata") or {}
        ddi_probe = {
            "is_usable": bool(dm.get("isUsable")),
            "content_is_compatible": bool(dm.get("contentIsCompatible")),
        }

    log_out = td_path / "canary.logarchive"
    log_p = subprocess.run(
        ["sudo", "-n", "/usr/bin/log", "collect", "--device-udid", udid, "--last", "1m", "--output", str(log_out)],
        capture_output=True,
        text=True,
        check=False,
    )
    transport = str((selected.get("connectionProperties") or {}).get("transportType") or "")
    if log_p.returncode == 0 and log_out.exists():
        log_collect_probe: dict[str, Any] = {"ok": True, "observed": "sudo -n /usr/bin/log collect --device-udid succeeded"}
    else:
        reason = (log_p.stderr or log_p.stdout or f"exit {log_p.returncode}").strip().splitlines()[0]
        auth_denied = log_p.returncode == 1 and "password is required" in reason.lower()
        if not auth_denied and transport == "localNetwork" and "device not configured" in reason.lower():
            crash_json = td_path / "crash_logs.json"
            crash_p = subprocess.run(
                [
                    "xcrun", "devicectl", "device", "info", "files",
                    "--device", identifier, "--domain-type", "systemCrashLogs",
                    "--json-output", str(crash_json),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            if crash_p.returncode == 0 and crash_json.exists():
                crash_files = json.loads(crash_json.read_text(encoding="utf-8")).get("result", {}).get("files") or []
                ips_count = sum(1 for f in crash_files if str(f.get("relativePath") or "").endswith(".ips"))
                log_collect_probe = {
                    "ok": True,
                    "observed": (
                        f"sudo -n /usr/bin/log collect --device-udid authorized (NOPASSWD verified; "
                        f"exited {log_p.returncode} `{reason}` over localNetwork — requires USB for log(1)); "
                        f"wireless fallback verified via unprivileged `devicectl --domain-type systemCrashLogs` "
                        f"({ips_count} .ips logs readable) + documented `devicectl device sysdiagnose` fallback"
                    ),
                }
            else:
                log_collect_probe = {
                    "ok": False,
                    "observed": f"sudo -n /usr/bin/log collect --device-udid exited {log_p.returncode}: {reason}; wireless systemCrashLogs fallback exited {crash_p.returncode}",
                    "next_owner_action": "Verify wireless CoreDevice systemCrashLogs / sysdiagnose access or connect USB cable for log collect.",
                }
        else:
            log_collect_probe = {
                "ok": False,
                "observed": f"sudo -n /usr/bin/log collect --device-udid exited {log_p.returncode}: {reason}",
                "next_owner_action": "Add a narrow NOPASSWD sudoers rule for `/usr/bin/log collect --device-udid *` (zero powermetrics or broader root access) so unattended wireless kernel log collection works.",
            }

    export_dst = td_path / "probe.jsonl"
    cp_p = subprocess.run(
        [
            "xcrun", "devicectl", "device", "copy", "from",
            "--device", identifier, "--domain-type", "appDataContainer",
            "--domain-identifier", "org.unpolar.HandlerMemoryProbe",
            "--source", "Documents/export/probe.jsonl", "--destination", str(export_dst),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    app_data_probe = {
        "ok": cp_p.returncode == 0 and export_dst.exists(),
        "observed": (
            f"appDataContainer Documents/export/probe.jsonl copied ({export_dst.stat().st_size} bytes)"
            if cp_p.returncode == 0 and export_dst.exists()
            else f"appDataContainer copy exited {cp_p.returncode}"
        ),
    }
    return lock_state_probe, ddi_probe, log_collect_probe, app_data_probe


def collect_live_probes(
    *,
    fake_devicectl_path: Path | None = None,
    lock_dir: Path = device_lock.DEFAULT_LOCK_DIR,
) -> dict[str, Any]:
    """Collect live local device-lab probe data under shared per-device OS locks."""
    priv_before = privilege_fingerprint()
    with tempfile.TemporaryDirectory() as td:
        td_path = Path(td)
        ddi_probe: dict[str, Any] = {"is_usable": False, "content_is_compatible": False}
        lock_state_probe: dict[str, Any] = {"reachable": False, "unlocked_since_boot": False, "passcode_required": True}
        log_collect_probe: dict[str, Any] = {"ok": False, "observed": "skipped (no physical floor-mobile)"}
        app_data_probe: dict[str, Any] = {"ok": False, "observed": "skipped (no physical floor-mobile)"}
        selected_device_ids: set[str] = set()

        # Acquire each per-device lock sequentially (never nested) so AB-BA deadlocks are impossible.
        with device_lock.hold_device_lock(device=device_lock.FloorDeviceClass.FLOOR_MOBILE, lock_dir=lock_dir):
            if fake_devicectl_path is not None:
                devicectl_payload = json.loads(fake_devicectl_path.read_text(encoding="utf-8"))
            else:
                dc_json = td_path / "devicectl.json"
                subprocess.run(["xcrun", "devicectl", "list", "devices", "--json-output", str(dc_json)], capture_output=True, check=False)
                devicectl_payload = json.loads(dc_json.read_text(encoding="utf-8")) if dc_json.exists() else {"result": {"devices": []}}

            candidates = ordered_physical_floor_mobile_candidates(devicectl_payload=devicectl_payload)
            selected_mobile_product_type: str | None = None
            ios_eligible, ios_error = False, "no paired physical floor-mobile device found"
            if fake_devicectl_path is not None:
                selected = candidates[0] if candidates else None
                if selected is not None:
                    selected_mobile_product_type = str((selected.get("hardwareProperties") or {}).get("productType") or "")
                    selected_device_ids = {
                        str(selected.get("identifier") or ""),
                        str((selected.get("hardwareProperties") or {}).get("udid") or ""),
                    }
                ios_eligible, ios_error = _probe_xcode_destination_ios(selected_device_ids=selected_device_ids)
            else:
                for idx, candidate in enumerate(candidates):
                    cand_td = td_path / f"cand-{idx}"
                    cand_td.mkdir(parents=True, exist_ok=True)
                    cand_ids = {
                        str(candidate.get("identifier") or ""),
                        str((candidate.get("hardwareProperties") or {}).get("udid") or ""),
                    }
                    c_lock, c_ddi, c_log, c_export = _probe_live_floor_mobile(selected=candidate, td_path=cand_td)
                    c_elig, c_err = _probe_xcode_destination_ios(selected_device_ids=cand_ids)
                    dev_mode_ok = (candidate.get("deviceProperties") or {}).get("developerModeStatus") == "enabled"
                    c_ready = (
                        dev_mode_ok
                        and bool(c_lock.get("reachable"))
                        and bool(c_lock.get("unlocked_since_boot"))
                        and not bool(c_lock.get("passcode_required"))
                        and bool(c_ddi.get("is_usable"))
                        and bool(c_ddi.get("content_is_compatible"))
                        and c_elig
                    )
                    if idx == 0 or c_ready or (c_lock.get("reachable") and not lock_state_probe.get("reachable")):
                        selected_mobile_product_type = str((candidate.get("hardwareProperties") or {}).get("productType") or "")
                        lock_state_probe, ddi_probe, log_collect_probe, app_data_probe = c_lock, c_ddi, c_log, c_export
                        ios_eligible, ios_error = c_elig, c_err
                    if c_ready:
                        break

        with device_lock.hold_device_lock(device=device_lock.FloorDeviceClass.FLOOR_MAC, lock_dir=lock_dir):
            macos_eligible = _probe_xcode_destination_macos()
            signing = _probe_signing_counts()
            iops_ok, caff_ok = _probe_power_telemetry()
            kernel_canary = run_kernel_footprint_canary()
            os_ver = subprocess.run(["sw_vers", "-productVersion"], capture_output=True, text=True, check=False).stdout.strip()
            os_build = subprocess.run(["sw_vers", "-buildVersion"], capture_output=True, text=True, check=False).stdout.strip()
            model = subprocess.run(["sysctl", "-n", "hw.model"], capture_output=True, text=True, check=False).stdout.strip()
            mem_raw = subprocess.run(["sysctl", "-n", "hw.memsize"], capture_output=True, text=True, check=False).stdout.strip()
            mem_gib = round(int(mem_raw) / (1024**3)) if mem_raw.isdigit() else 0
            gui = subprocess.run(["launchctl", "managername"], capture_output=True, text=True, check=False).stdout.strip()
            xv_lines = subprocess.run(["/usr/bin/xcodebuild", "-version"], capture_output=True, text=True, check=False).stdout.splitlines()
            xcode_ver = xv_lines[0].strip() if xv_lines else ""
            xcode_build = xv_lines[1].strip() if len(xv_lines) > 1 else ""
            sdks_out = subprocess.run(["/usr/bin/xcodebuild", "-showsdks"], capture_output=True, text=True, check=False).stdout
            m_mac_sdk = re.search(r"-sdk\s+(macosx[0-9.]+)", sdks_out)

        priv_after = privilege_fingerprint()

        return {
            "generated_at_utc": dt.datetime.now(dt.UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "devicectl": devicectl_payload,
            "selected_mobile_product_type": selected_mobile_product_type,
            "ddi": ddi_probe,
            "lock_state": lock_state_probe,
            "wireless_log_collect": log_collect_probe,
            "app_data_export": app_data_probe,
            "signing": signing,
            "ios_destination": {
                "eligible": ios_eligible,
                "error": ios_error,
                "next_owner_action": (
                    "Download and install the matching iOS platform component in Xcode > Settings > Components "
                    "so `xcodebuild` marks floor-mobile (iPhone Air or fallback iPad Air M3) eligible."
                    if not ios_eligible
                    else None
                ),
            },
            "floor_mac": {
                "model": model,
                "memory_gib": mem_gib,
                "os_version": os_ver,
                "os_build": os_build,
                "xcode_version": xcode_ver,
                "xcode_build": xcode_build,
                "macos_sdk": m_mac_sdk.group(1) if m_mac_sdk else "unknown",
                "macos_destination_eligible": macos_eligible,
                "gui_session": gui,
                "valid_dev_identities_count": signing["valid_dev_identities_count"],
                "macos_profiles_count": signing["macos_profiles_count"],
                "iops_power_ok": iops_ok,
                "caffeinate_ok": caff_ok,
                "kernel_footprint_ok": kernel_canary["ok"],
                "privileges_unchanged": priv_before == priv_after,
            },
        }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fake-devicectl", type=Path, help="Optional JSON file overriding `xcrun devicectl list devices` output.")
    parser.add_argument("--lock-dir", type=Path, default=device_lock.DEFAULT_LOCK_DIR, help="Directory holding shared per-device OS lockfiles.")
    parser.add_argument("--json", action="store_true", help="Emit privacy-safe JSON report to stdout.")
    args = parser.parse_args(argv)

    probes = collect_live_probes(fake_devicectl_path=args.fake_devicectl, lock_dir=args.lock_dir)
    report = evaluate_readiness(probes=probes)
    serialized = json.dumps(report, indent=2)
    leaks = scan_for_leaks(text=serialized)
    if leaks:
        print(f"PRIVACY LEAK DETECTED in preflight output: {leaks}", file=sys.stderr)
        return 3
    if args.json:
        print(serialized)
    else:
        print(f"overall_status={report['overall_status']}")
        for dev in report["required_local_devices"]:
            print(f"- {dev['device_id']}: {dev['status']} ({dev.get('marketing_name') or 'missing'})")
            for action in dev.get("next_owner_actions") or []:
                print(f"    next_owner_action: {action}")
    return 0 if report["overall_status"] == RowStatus.READY.value else 1


if __name__ == "__main__":
    raise SystemExit(main())
