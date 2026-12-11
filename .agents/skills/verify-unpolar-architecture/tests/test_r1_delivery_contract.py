#!/usr/bin/env python3
"""Native behavioral tests for task 001 (001-bdd): executable R1 delivery contract.

Every test carries @task-001 and reads docs/ directly from the commit under test
(override via UNPOLAR_ARCH_ROOT for disposable deviation checks).
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path
from typing import Any

REPO_ROOT_DEFAULT = Path(__file__).resolve().parents[4]
GATE_ID_RE = re.compile(r"^[A-Z]+-\d+$")
EXPECTED_R1_MODEL_ASSETS = {"pico-t", "basal-omni-pico-Q8_0"}
COLLECTION_ONLY_REQS = {
    "REQ-PREMIUM-DATA-TRAINING",
    "REQ-COLLECTION-CHOICE",
    "REQ-MINUS-UNDO",
    "REQ-DATA-VISIBILITY",
    "REQ-PII-REDACTION",
}
EXPORT_TRAINING_ONLY_REQS = {
    "REQ-TRANSFER-CONSENT",
    "REQ-PERSONAL-OPTIN",
    "REQ-SYSTEM-LABELING",
    "REQ-MEASURED-RELEASE",
    "REQ-MODEL-COMPARISON",
    "REQ-PREMIUM-SAME-TOOLS",
    "REQ-PREMIUM-MODEL-HISTORY",
}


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


def parse_docs02_reqs(root: Path) -> set[str]:
    text = (root / "docs" / "02-product-business-architecture.md").read_text(encoding="utf-8")
    return {
        m.group(1)
        for line in text.splitlines()
        if (m := re.match(r"^\|\s*`?(REQ-[A-Z0-9-]+)`?\s*\|", line))
    }


def parse_section_254_r1_reqs(root: Path) -> set[str]:
    text = (root / "docs" / "25-roadmap.md").read_text(encoding="utf-8")
    sec254 = text.split("## 25.4 Releases after bootstrap", 1)[1].split("\n\n**Release names", 1)[0]
    for line in sec254.splitlines():
        if line.startswith("| R1 |"):
            cols = [c.strip() for c in line.strip("|").split("|")]
            return set(re.findall(r"\bREQ-[A-Z0-9-]+\b", cols[2]))
    raise AssertionError("Could not locate `| R1 |` row in docs/25-roadmap.md section 25.4")


def parse_section_203_gates(root: Path) -> dict[str, tuple[str, str]]:
    text = (root / "docs" / "20-enforcement.md").read_text(encoding="utf-8")
    sec203 = text.split("## 20.3 Gate catalog", 1)[1].split("## 20.4 Protected paths", 1)[0]
    gates: dict[str, tuple[str, str]] = {}
    for line in sec203.splitlines():
        m = re.match(
            r"^\|\s*([A-Z]+-\d+)\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|$",
            line,
        )
        if m:
            gates[m.group(1)] = (m.group(4).strip(), m.group(5).strip())
    return gates


def parse_active_r1_tasks(root: Path) -> dict[str, list[str]]:
    tasks_dir = root / "docs" / "r1-delivery" / "tasks"
    active_deps: dict[str, list[str]] = {}
    for path in sorted(tasks_dir.glob("*.md")):
        raw = path.read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---", raw, flags=re.DOTALL)
        if not m:
            continue
        fm: dict[str, str] = {}
        deps: list[str] = []
        for line in m.group(1).splitlines():
            if ":" in line and not line.lstrip().startswith("-"):
                k, v = line.split(":", 1)
                key, val = k.strip(), v.strip()
                if key == "depends_on":
                    inner = val.strip("[]").strip()
                    deps = [d.strip().strip('"').strip("'") for d in inner.split(",") if d.strip()]
                else:
                    fm[key] = val.strip('"').strip("'")
        if fm.get("status") in {"Planned", "Done"}:
            active_deps[fm["id"]] = deps
    return active_deps


def transitive_ancestors(task_id: str, deps_map: dict[str, list[str]]) -> set[str]:
    seen: set[str] = set()
    stack = list(deps_map.get(task_id, []))
    while stack:
        cur = stack.pop()
        if cur not in seen:
            seen.add(cur)
            stack.extend(deps_map.get(cur, []))
    return seen


def collect_contract_gates(contract: dict[str, Any]) -> set[str]:
    found: set[str] = set()
    for section in ("r1_core_obligations", "r1_group_i_obligations"):
        for item in contract.get(section, []):
            found.update(item.get("gates", []))
    for item in contract.get("excluded_r2_and_premium_obligations", []):
        found.update(item.get("r1_gates", []))
        found.update(item.get("future_gates", []))
    for item in contract.get("bootstrap_gate_introduction", []):
        if item.get("gate_id"):
            found.add(item["gate_id"])
    for token in contract.get("release_selection_policy", {}).get("r1_release", {}).get("enforced_by", []):
        if isinstance(token, str) and GATE_ID_RE.match(token):
            found.add(token)
    return found


class R1DeliveryContractSpecTests(unittest.TestCase):
    """@task-001 B1-B6 and A2 behavioral/contract checks reading docs/ directly."""

    def setUp(self) -> None:
        self.root = arch_root()
        self.contract_yaml_path = self.root / "docs" / "specs" / "r1-delivery-contract.yaml"
        self.contract_md_path = self.root / "docs" / "r1-delivery" / "r1-delivery-contract.md"
        self.contract = load_yaml(self.contract_yaml_path)

    def test_b1_r1_portions_name_owner_acceptance_gate_and_existing_task(self) -> None:
        """@task-001 B1: Given section 25.4 R1 portions, each names owner, acceptance, gate, and active task."""
        expected_r1_reqs = parse_section_254_r1_reqs(self.root)
        catalog_gates = parse_section_203_gates(self.root)
        active_tasks = parse_active_r1_tasks(self.root)
        modules = load_yaml(self.root / "docs" / "specs" / "modules.example.yaml")
        valid_modules = {m["id"] for m in modules.get("modules", [])}

        r1_entries = list(self.contract.get("r1_core_obligations", [])) + list(
            self.contract.get("r1_group_i_obligations", [])
        )
        by_req = {entry["req_id"]: entry for entry in r1_entries}
        self.assertEqual(set(by_req.keys()), expected_r1_reqs)

        for req_id in sorted(expected_r1_reqs):
            entry = by_req[req_id]
            self.assertIn(entry.get("owner_module"), valid_modules, f"{req_id}: invalid owner_module")
            self.assertTrue(str(entry.get("acceptance_case", "")).strip(), f"{req_id}: missing acceptance_case")
            gates = entry.get("gates") or []
            self.assertTrue(gates, f"{req_id}: must name at least one catalog gate")
            for gid in gates:
                self.assertIn(gid, catalog_gates, f"{req_id}: gate {gid} missing from section 20.3")
            tasks = entry.get("tasks") or []
            self.assertTrue(tasks, f"{req_id}: must name at least one task card")
            for tid in tasks:
                self.assertIn(tid, active_tasks, f"{req_id}: task {tid} missing or not active")

    def test_b2_contract_reqs_defined_in_docs02_and_never_redefined(self) -> None:
        """@task-001 B2: Given the contract, every REQ ID is defined in docs/02 and none is redefined."""
        defined_reqs = parse_docs02_reqs(self.root)
        yaml_text = self.contract_yaml_path.read_text(encoding="utf-8")
        md_text = self.contract_md_path.read_text(encoding="utf-8")
        referenced = set(re.findall(r"\bREQ-[A-Z0-9-]+\b", yaml_text + "\n" + md_text))
        self.assertTrue(referenced, "Contract must reference REQ IDs from docs/02")
        self.assertEqual(referenced - defined_reqs, set(), f"Undefined REQs: {referenced - defined_reqs}")

        redefined_md = [
            line for line in md_text.splitlines() if re.match(r"^\|\s*`?REQ-[A-Z0-9-]+`?\s*\|", line)
        ]
        self.assertEqual(redefined_md, [], "r1-delivery-contract.md must not redefine REQ rows")

        for section in ("r1_core_obligations", "r1_group_i_obligations", "excluded_r2_and_premium_obligations"):
            for entry in self.contract.get(section, []):
                self.assertNotIn("required_behavior", entry, f"{entry.get('req_id')} redefines required_behavior")
                self.assertNotIn("definition", entry, f"{entry.get('req_id')} redefines definition")

    def test_b3_bootstrap_checks_state_prerequisites_and_precede_consumers(self) -> None:
        """@task-001 B3: Given bootstrap checks, each states target/canary needs and precedes consumers via depends_on."""
        active_tasks = parse_active_r1_tasks(self.root)
        entries = self.contract.get("bootstrap_gate_introduction") or []
        self.assertTrue(entries, "bootstrap_gate_introduction must not be empty")

        expected_flags = {
            "host_only": (False, False),
            "real_target": (True, False),
            "physical_canary": (True, True),
        }
        for entry in entries:
            gid = entry["gate_id"]
            prereq = entry.get("prerequisites") or {}
            kind = prereq.get("kind")
            self.assertIn(kind, expected_flags, f"{gid}: invalid prerequisite kind {kind!r}")
            exp_target, exp_canary = expected_flags[kind]
            self.assertIs(prereq.get("needs_real_target"), exp_target, f"{gid}: mismatched needs_real_target")
            self.assertIs(prereq.get("needs_physical_canary"), exp_canary, f"{gid}: mismatched needs_physical_canary")

            intro = entry["introducing_card"]
            consumers = entry.get("consuming_cards") or []
            self.assertIn(intro, active_tasks, f"{gid}: introducing_card {intro} not active")
            self.assertTrue(consumers, f"{gid}: consuming_cards must not be empty")
            for consumer in consumers:
                self.assertIn(consumer, active_tasks, f"{gid}: consumer {consumer} not active")
                self.assertIn(
                    intro,
                    transitive_ancestors(consumer, active_tasks),
                    f"{gid}: introducing_card {intro} does not precede consumer {consumer} via depends_on",
                )

    def test_b4_export_and_training_portions_have_no_r1_task_or_gate(self) -> None:
        """@task-001 B4: Given export or training portions, none maps to an R1 task or R1 gate case."""
        excluded = self.contract.get("excluded_r2_and_premium_obligations") or []
        export_training = [e for e in excluded if e.get("category") in {"export", "training"}]
        categories_found = {e.get("category") for e in export_training}
        self.assertEqual(categories_found, {"export", "training"})

        for entry in export_training:
            self.assertEqual(entry.get("r1_tasks"), [], f"{entry['req_id']}: export/training mapped to R1 task")
            self.assertEqual(entry.get("r1_gates"), [], f"{entry['req_id']}: export/training mapped to R1 gate")
            self.assertNotEqual(entry.get("release"), "R1", f"{entry['req_id']}: export/training scheduled in R1")

        r1_reqs = {
            e["req_id"]
            for e in (
                list(self.contract.get("r1_core_obligations", []))
                + list(self.contract.get("r1_group_i_obligations", []))
            )
        }
        self.assertEqual(r1_reqs & EXPORT_TRAINING_ONLY_REQS, set())

    def test_b5_group_i_separate_from_collection_and_prebuilt_defaults_only(self) -> None:
        """@task-001 B5: Given group I obligations, they are separate from R2 collection and name only prebuilt defaults."""
        group_i = self.contract.get("r1_group_i_obligations") or []
        self.assertTrue(group_i, "r1_group_i_obligations must not be empty")
        self.assertEqual(
            set(self.contract.get("contract_meta", {}).get("shipped_r1_model_assets", [])),
            EXPECTED_R1_MODEL_ASSETS,
        )
        group_i_reqs = {entry["req_id"] for entry in group_i}
        self.assertEqual(group_i_reqs & COLLECTION_ONLY_REQS, set())
        for entry in group_i:
            self.assertEqual(
                set(entry.get("shipped_model_assets", [])),
                EXPECTED_R1_MODEL_ASSETS,
                f"{entry['req_id']}: unexpected R1 model assets",
            )

    def test_b6_sync_portion_maps_to_free_r2_and_cfg01(self) -> None:
        """@task-001 B6: Given sync portions, they map to R2 Free opt-in capture sync and CFG-01 (ADR-0063, ADR-0071)."""
        excluded = self.contract.get("excluded_r2_and_premium_obligations") or []
        sync_entries = [e for e in excluded if e.get("category") == "sync"]
        self.assertTrue(sync_entries, "Contract must explicitly record the excluded sync portion")
        for entry in sync_entries:
            self.assertEqual(entry.get("tier"), "Free")
            self.assertEqual(entry.get("release"), "R2")
            self.assertEqual(entry.get("target_track"), "COL-02")
            self.assertEqual(entry.get("r1_tasks"), [])
            self.assertEqual(entry.get("r1_gates"), [])
            self.assertIn("CFG-01", entry.get("future_gates", []))
            self.assertIn("ADR-0063", entry.get("governing_adrs", []))
            self.assertIn("ADR-0071", entry.get("governing_adrs", []))

        r1_entries = list(self.contract.get("r1_core_obligations", [])) + list(
            self.contract.get("r1_group_i_obligations", [])
        )
        for entry in r1_entries:
            self.assertNotIn("CFG-01", entry.get("gates", []), f"{entry['req_id']}: CFG-01 must not appear in R1")
            if entry["req_id"] == "REQ-CONFIG-SYNC":
                self.assertEqual(entry.get("portion"), "no iCloud sync")

    def test_a2_every_contract_gate_exists_in_section_203_with_command_and_stage(self) -> None:
        """@task-001 A2: Given every gate named in the contract, it exists in section 20.3 with command and stage."""
        catalog = parse_section_203_gates(self.root)
        named_gates = collect_contract_gates(self.contract)
        self.assertTrue(named_gates, "Contract must reference catalog gates")
        for gid in sorted(named_gates):
            self.assertIn(gid, catalog, f"Gate {gid} not found in docs/20-enforcement.md section 20.3")
            command, stage = catalog[gid]
            self.assertTrue(command and command != "—", f"Gate {gid} lacks a command in section 20.3")
            self.assertTrue(stage and stage != "—", f"Gate {gid} lacks an active stage in section 20.3")


class R1DeliveryContractDocsGateTests(unittest.TestCase):
    """@task-001 A1 full documentation-gate check."""

    def test_a1_verify_architecture_all_passes_with_zero_errors(self) -> None:
        """@task-001 A1: Given the commit under test, verify_architecture.py all reports zero link/anchor/REQ errors."""
        root = arch_root()
        script = (
            root
            / ".agents"
            / "skills"
            / "verify-unpolar-architecture"
            / "scripts"
            / "verify_architecture.py"
        )
        env = dict(os.environ)
        env["UNPOLAR_ARCH_IN_A1"] = "1"
        proc = subprocess.run(
            [sys.executable, str(script), "all", "--root", str(root), "--json"],
            capture_output=True,
            text=True,
            env=env,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, f"verify_architecture.py failed: {proc.stderr or proc.stdout}")
        payload = json.loads(proc.stdout)
        self.assertEqual(payload.get("total_errors"), 0, json.dumps(payload, indent=2))


if __name__ == "__main__":
    unittest.main()
