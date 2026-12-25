#!/usr/bin/env python3
"""Native behavioral tests for task 003 (003-bdd): authoritative consent and site-state freshness.

Every test carries @task-003 and reads docs/ directly from the commit under test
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
REQUIRED_LIFECYCLE_IDS = {
    "macos_side_by_side_visible_safari",
    "new_tab_cached_background",
    "return_from_another_app",
    "native_or_background_termination",
}
REQUIRED_INTERLEAVING_IDS = {
    "before_dispatch",
    "during_processing",
    "before_presentation_or_commit",
}
REQUIRED_SEPARATED_CONCERN_IDS = {
    "stop_page_extraction",
    "prevent_stale_inference_or_dimming",
    "prevent_durable_write",
}
FORBIDDEN_MECHANISM_RE = re.compile(
    r"\b(?:constant\s+polling|setInterval|poll(?:ing)?\s+timer|app-to-page\s+push|always-running\s+(?:containing\s+)?app)\b",
    re.IGNORECASE,
)
OBSERVATION_023_RE = re.compile(
    r"(?:M-202\d-\d{2}-\d{2}|docs/measurements/|task\s+023\s+observation|observed\s+in\s+023)",
    re.IGNORECASE,
)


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


def parse_section_203_gate_rows(root: Path) -> dict[str, str]:
    text = (root / "docs" / "20-enforcement.md").read_text(encoding="utf-8")
    sec203 = text.split("## 20.3 Gate catalog", 1)[1].split("## 20.4 Protected paths", 1)[0]
    rows: dict[str, str] = {}
    for line in sec203.splitlines():
        m = re.match(r"^\|\s*([A-Z]+-\d+)\s*\|(.*)\|$", line)
        if m:
            rows[m.group(1)] = line
    return rows


def extract_markdown_section(path: Path, heading: str, next_heading: str) -> str:
    text = path.read_text(encoding="utf-8")
    if heading not in text:
        raise AssertionError(f"Heading {heading!r} not found in {path}")
    after = text.split(heading, 1)[1]
    return after.split(next_heading, 1)[0] if next_heading in after else after


def has_unnegated_pattern(text: str, pattern: re.Pattern[str]) -> bool:
    neg_re = re.compile(r"\b(?:no|not|never|zero|without|none|banned|forbidden|0)\b", re.IGNORECASE)
    for match in pattern.finditer(text):
        prefix = re.split(r"[.;!?\n]", text[max(0, match.start() - 60) : match.start()])[-1]
        if not neg_re.search(prefix):
            return True
    return False


class StateFreshnessContractSpecTests(unittest.TestCase):
    """@task-003 B1-B5 and A1-A2 behavioral/architecture checks reading docs/ directly."""

    def setUp(self) -> None:
        self.root = arch_root()
        self.contract_path = self.root / "docs" / "specs" / "state-freshness-contract.yaml"
        self.docs06_path = self.root / "docs" / "06-plugin-architecture.md"
        self.docs07_path = self.root / "docs" / "07-module-catalog-contracts.md"
        self.contract = load_yaml(path=self.contract_path)

    def test_b1_lifecycle_cases_name_bounded_mechanism_gate_and_023_experiment(self) -> None:
        """@task-003 B1: Given the 4 lifecycle cases, each names bounded mechanism, gate, and task 023 experiment."""
        gate_rows = parse_section_203_gate_rows(root=self.root)
        cases = self.contract.get("lifecycle_cases") or []
        by_id = {c["id"]: c for c in cases}
        self.assertEqual(set(by_id.keys()), REQUIRED_LIFECYCLE_IDS)

        activation_sec = extract_markdown_section(
            path=self.docs06_path,
            heading="### Activation on a page",
            next_heading="## SitePlugin contract",
        )
        for cid in sorted(REQUIRED_LIFECYCLE_IDS):
            case = by_id[cid]
            self.assertTrue(str(case.get("bounded_mechanism", "")).strip(), f"{cid}: missing bounded_mechanism")
            self.assertTrue(case.get("triggers"), f"{cid}: missing triggers")
            gates = case.get("gates") or []
            self.assertTrue(gates, f"{cid}: must name at least one gate")
            for gid in gates:
                self.assertIn(gid, gate_rows, f"{cid}: unknown gate {gid}")
            exp = case.get("closing_experiment") or {}
            self.assertEqual(exp.get("task"), "023", f"{cid}: closing_experiment must target task 023")
            self.assertTrue(exp.get("bdd_scenarios"), f"{cid}: missing 023-bdd scenario link")
            self.assertTrue(str(exp.get("description", "")).strip(), f"{cid}: missing experiment description")
            self.assertIn("023-bdd", activation_sec, "docs/06 must cite closing task 023-bdd experiments")

    def test_b2_interleavings_name_authority_page_behavior_and_native_decides_last(self) -> None:
        """@task-003 B2: Given all 3 disablement/withdrawal interleavings, native pre-decision check decides last."""
        interleavings = self.contract.get("interleavings") or []
        by_id = {item["id"]: item for item in interleavings}
        self.assertEqual(set(by_id.keys()), REQUIRED_INTERLEAVING_IDS)

        imm = self.contract.get("immediate_checks") or {}
        before_read = imm.get("before_reading_page") or {}
        before_present = imm.get("before_presenting_decision") or {}
        self.assertEqual(before_read.get("authority"), "native_handler")
        self.assertEqual(before_present.get("authority"), "native_handler")
        self.assertIs(before_present.get("native_check_decides_last"), True)

        for iid in sorted(REQUIRED_INTERLEAVING_IDS):
            item = by_id[iid]
            self.assertTrue(str(item.get("deciding_authority", "")).strip(), f"{iid}: missing deciding_authority")
            self.assertTrue(
                str(item.get("expected_page_behavior", "")).strip(),
                f"{iid}: missing expected_page_behavior",
            )
            self.assertIs(
                item.get("native_pre_decision_check_decides_last"),
                True,
                f"{iid}: native check before applying a decision or dim must decide last",
            )

        sec07 = extract_markdown_section(
            path=self.docs07_path,
            heading="### Authorization, revision ownership, and interleaving authority",
            next_heading="## Compatibility and substitution",
        )
        for phrase in ("Before dispatch", "During processing", "Before presentation or commit", "native decides last"):
            self.assertIn(phrase.lower(), sec07.lower(), f"docs/07 missing required interleaving text: {phrase}")

    def test_b3_cached_browser_state_cannot_authorize_reading_inference_or_presentation(self) -> None:
        """@task-003 B3: Given cached browser state, it authorizes no reading, inference, or presentation."""
        cache = self.contract.get("browser_cache_authority") or {}
        self.assertIs(cache.get("authoritative"), False)
        self.assertIs(cache.get("can_authorize_reading"), False)
        self.assertIs(cache.get("can_authorize_inference"), False)
        self.assertIs(cache.get("can_authorize_presentation"), False)

        ownership = self.contract.get("component_ownership") or {}
        self.assertIs((ownership.get("native_handler") or {}).get("authorizes_page_work"), True)
        for non_auth in ("containing_app", "popup", "background", "content_script"):
            self.assertIs(
                (ownership.get(non_auth) or {}).get("authorizes_page_work"),
                False,
                f"{non_auth} must not independently authorize page work",
            )

        activation_sec = extract_markdown_section(
            path=self.docs06_path,
            heading="### Activation on a page",
            next_heading="## SitePlugin contract",
        )
        self.assertIn("never authorizes reading, inference, or presentation", activation_sec)
        self.assertNotIn("background answers from the site states it reads from the native", activation_sec)

    def test_b4_refresh_mechanisms_forbid_push_constant_polling_and_always_running_app(self) -> None:
        """@task-003 B4: Given refresh mechanisms, none relies on app-to-page push, constant polling, or always-running app."""
        cases = self.contract.get("lifecycle_cases") or []
        self.assertTrue(cases)
        for case in cases:
            cid = case["id"]
            self.assertIs(case.get("uses_app_to_page_push"), False, f"{cid}: must not rely on app-to-page push")
            self.assertIs(case.get("uses_constant_polling"), False, f"{cid}: must not rely on constant polling")
            self.assertIs(
                case.get("requires_always_running_app"),
                False,
                f"{cid}: must not require always-running app",
            )
            mechanism_blob = " ".join(
                [str(case.get("bounded_mechanism", "")), " ".join(str(t) for t in case.get("triggers", []))]
            )
            self.assertFalse(
                has_unnegated_pattern(text=mechanism_blob, pattern=FORBIDDEN_MECHANISM_RE),
                f"{cid}: mechanism/triggers reference forbidden workaround: {mechanism_blob}",
            )

        counts = self.contract.get("message_counts") or {}
        self.assertEqual(counts.get("polling_timer_messages"), 0)
        self.assertEqual(counts.get("app_to_page_push_messages"), 0)

    def test_b5_extraction_and_stale_inference_or_dimming_have_distinct_mechanisms_and_gates(self) -> None:
        """@task-003 B5: Stopping page extraction, preventing stale inference/dimming, and durable writes are separate."""
        gate_rows = parse_section_203_gate_rows(root=self.root)
        concerns = self.contract.get("separated_concerns") or []
        by_id = {c["id"]: c for c in concerns}
        self.assertEqual(set(by_id.keys()), REQUIRED_SEPARATED_CONCERN_IDS)

        mechanisms: set[str] = set()
        for cid in sorted(REQUIRED_SEPARATED_CONCERN_IDS):
            entry = by_id[cid]
            mech = str(entry.get("mechanism", "")).strip()
            self.assertTrue(mech, f"{cid}: missing mechanism")
            mechanisms.add(mech)
            gates = entry.get("gates") or []
            self.assertTrue(gates, f"{cid}: missing gates")
            for gid in gates:
                self.assertIn(gid, gate_rows, f"{cid}: unknown gate {gid}")
            self.assertIs(entry.get("proves_other_concerns"), False, f"{cid}: must not claim to prove other concerns")
        self.assertEqual(len(mechanisms), len(REQUIRED_SEPARATED_CONCERN_IDS))

        extraction_gates = set(by_id["stop_page_extraction"]["gates"])
        inference_gates = set(by_id["prevent_stale_inference_or_dimming"]["gates"])
        durable_gates = set(by_id["prevent_durable_write"]["gates"])
        self.assertNotEqual(extraction_gates, inference_gates)
        self.assertNotEqual(extraction_gates, durable_gates)

    def test_a1_catalog_site01_legal01_perf06_message_counts_agree_with_contract(self) -> None:
        """@task-003 A1: SITE-01, LEGAL-01, and PERF-06 rows agree with the freshness contract message counts."""
        counts = self.contract.get("message_counts") or {}
        self.assertEqual(counts.get("page_load_js_handshake_max"), 1)
        self.assertEqual(counts.get("page_load_native_status_check_max"), 1)
        self.assertEqual(counts.get("visibility_focus_activation_native_status_check_max"), 1)
        self.assertEqual(counts.get("per_item_native_status_messages"), 0)
        self.assertEqual(counts.get("unauthorized_or_off_native_inference_messages"), 0)
        self.assertEqual(counts.get("unauthorized_or_off_extracted_items"), 0)
        self.assertEqual(counts.get("polling_timer_messages"), 0)
        self.assertEqual(counts.get("app_to_page_push_messages"), 0)

        gate_rows = parse_section_203_gate_rows(root=self.root)
        for gid in ("SITE-01", "LEGAL-01", "PERF-06"):
            self.assertIn(gid, gate_rows, f"Missing {gid} in docs/20-enforcement.md")
            row = gate_rows[gid]
            self.assertIn("state-freshness-contract.yaml", row, f"{gid}: must link state-freshness-contract.yaml")
            self.assertIn("`0` per-item", row, f"{gid}: must assert 0 per-item status messages")
            self.assertIn("`1` coalesced", row, f"{gid}: must assert at most 1 coalesced GetSiteStatus check")
            self.assertIn("`0` `ItemBatch`/`Warmup`/`Window`", row, f"{gid}: must assert 0 inference messages when unauthorized/off")
            self.assertIn("`0` polling timers", row, f"{gid}: must assert 0 polling timers")

        self.assertIn("`1` JS↔JS `GetPageState`", gate_rows["SITE-01"])
        self.assertIn("`1` JS↔JS `GetPageState`", gate_rows["LEGAL-01"])
        self.assertIn("page-load `GetPageState` handshake", gate_rows["PERF-06"])

    def test_a2_safari_assumptions_for_023_are_unverified_or_cite_023_observation(self) -> None:
        """@task-003 A2: Every Safari assumption for task 023 is marked unverified or cites a task 023 observation."""
        assumptions = self.contract.get("safari_assumptions_for_023") or []
        self.assertGreaterEqual(len(assumptions), 5)
        for item in assumptions:
            aid = item.get("id", "<unknown>")
            status = item.get("status")
            obs = item.get("observation_ref")
            self.assertEqual(item.get("verified_by_task"), "023", f"{aid}: must target task 023")
            if status == "unverified":
                self.assertIsNone(obs, f"{aid}: unverified assumption must not claim an observation_ref")
            elif status in {"verified", "refuted", "partial"}:
                self.assertTrue(
                    isinstance(obs, str) and bool(OBSERVATION_023_RE.search(obs)),
                    f"{aid}: {status} Safari assumption must cite a task 023 observation",
                )
                if status == "partial":
                    missing = item.get("missing")
                    self.assertTrue(
                        isinstance(missing, list) and len(missing) > 0,
                        f"{aid}: partial Safari assumption must list explicit missing observations",
                    )
                if status == "refuted":
                    fallback = item.get("fallback_if_refuted")
                    self.assertTrue(
                        isinstance(fallback, str) and len(fallback.strip()) > 0,
                        f"{aid}: refuted Safari assumption must name an active fallback",
                    )
            else:
                self.fail(f"{aid}: invalid assumption status {status!r}")

        activation_sec = extract_markdown_section(
            path=self.docs06_path,
            heading="### Activation on a page",
            next_heading="## SitePlugin contract",
        )
        assumption_lines = [
            line for line in activation_sec.splitlines() if line.lstrip().startswith("- **[")
        ]
        self.assertGreaterEqual(len(assumption_lines), len(assumptions))
        for line in assumption_lines:
            lower = line.lower()
            if "[verified" in lower or "[refuted" in lower or "[partial" in lower:
                self.assertRegex(
                    line,
                    OBSERVATION_023_RE,
                    f"docs/06 marks Safari assumption resolved without citing task 023 observation: {line}",
                )
            else:
                self.assertIn(
                    "[assumption: unverified until task 023]",
                    line,
                    f"docs/06 Safari assumption must be explicitly marked unverified until task 023: {line}",
                )


class StateFreshnessContractDocsGateTests(unittest.TestCase):
    """@task-003 A3 full documentation-gate check."""

    def test_a3_verify_architecture_all_passes_with_zero_errors(self) -> None:
        """@task-003 A3: Given the commit under test, verify_architecture.py all reports zero broken links/anchors/REQs."""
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
