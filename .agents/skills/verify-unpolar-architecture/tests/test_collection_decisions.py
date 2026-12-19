#!/usr/bin/env python3
"""Native behavioral tests for task 026c (026c-bdd): R1 storage bounds and EN/PL starter library.

Every test carries @task-026c and reads docs/ directly from the commit under test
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
EXPECTED_STORAGE_CHAR_LIMIT = 1200
EXPECTED_ITEM_TEXT_BYTE_CAP = 2400
EXPECTED_MEASUREMENT_PATH = "docs/architecture/measurements/2026-12-09-review-measurements/index.md"
EXPECTED_STARTER_TEMPLATE_COUNT = 3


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


def extract_section(path: Path, heading: str) -> str:
    text = path.read_text(encoding="utf-8")
    if heading not in text:
        raise AssertionError(f"Heading {heading!r} not found in {path}")
    after = text.split(heading, 1)[1]
    return after.split("\n## ", 1)[0]


def resolve_local_doc_path(root: Path, ref: str) -> Path:
    rel = "docs/" + ref[len("docs/architecture/") :] if ref.startswith("docs/architecture/") else ref
    return (root / rel).resolve()


def parse_answer_list(raw: str) -> tuple[list[str], list[str]]:
    answers: list[str] = []
    dimmed: list[str] = []
    for m in re.finditer(r"`([^`]+)`(\s*\[dim\])?", raw):
        label = m.group(1).strip()
        answers.append(label)
        if m.group(2):
            dimmed.append(label)
    return answers, dimmed


def parse_starter_templates(sec_307: str) -> tuple[float, list[dict[str, Any]]]:
    m_thr = re.search(r"threshold\s+`([0-9]+(?:\.[0-9]+)?)`", sec_307)
    if not m_thr:
        raise AssertionError("Could not find starter library threshold in section 30.7")
    threshold = float(m_thr.group(1))

    items = re.findall(r"^\s+\d+\.\s+(.+(?:\n\s{4,}.+)*)", sec_307, flags=re.MULTILINE)
    templates: list[dict[str, Any]] = []
    for raw_item in items:
        flat = re.sub(r"\s+", " ", raw_item).strip()
        m = re.search(
            r'EN:\s*\*"([^"]+)"\*;\s*(?:answers:\s*)?([^;]+);\s*PL:\s*\*"([^"]+)"\*;\s*(?:answers:\s*)?([^)]+)\)',
            flat,
        )
        if not m:
            raise AssertionError(f"Could not parse EN/PL starter template entry: {flat}")
        en_answers, en_dim = parse_answer_list(m.group(2))
        pl_answers, pl_dim = parse_answer_list(m.group(4))
        templates.append(
            {
                "en_question": m.group(1),
                "en_answers": en_answers,
                "en_dim": en_dim,
                "pl_question": m.group(3),
                "pl_answers": pl_answers,
                "pl_dim": pl_dim,
            }
        )
    return threshold, templates


class CollectionDecisionsSpecTests(unittest.TestCase):
    """@task-026c B1-B3 and A2 checks reading docs/ and docs/specs/ directly."""

    def setUp(self) -> None:
        self.root = arch_root()
        self.budgets = load_yaml(self.root / "docs" / "specs" / "budgets.example.yaml")
        self.schema = json.loads(
            (self.root / "docs" / "specs" / "secure-delivery.schema.json").read_text(encoding="utf-8")
        )

    def test_b1_storage_window_agreement_citation_and_schema(self) -> None:
        """@task-026c B1: budgets.example.yaml and docs/09 agree on 1200/2400 citing M-2026-12-09 and schema permits both."""
        cap = self.budgets.get("capture_profile") or {}
        char_entry = cap.get("storage_char_limit")
        byte_entry = cap.get("item_text_byte_cap")
        self.assertIsInstance(char_entry, dict, "capture_profile.storage_char_limit must be {value, cites}")
        self.assertIsInstance(byte_entry, dict, "capture_profile.item_text_byte_cap must be {value, cites}")
        self.assertEqual(char_entry.get("value"), EXPECTED_STORAGE_CHAR_LIMIT)
        self.assertEqual(byte_entry.get("value"), EXPECTED_ITEM_TEXT_BYTE_CAP)
        self.assertEqual(char_entry.get("cites"), EXPECTED_MEASUREMENT_PATH)
        self.assertEqual(byte_entry.get("cites"), EXPECTED_MEASUREMENT_PATH)

        cap_sec = extract_section(self.root / "docs" / "09-data-architecture.md", "## Capture window")
        m_char = re.search(r"\bstorage_char_limit:\s*(\d+)\b", cap_sec)
        m_byte = re.search(r"\bitem_text_byte_cap:\s*(\d+)\b", cap_sec)
        self.assertIsNotNone(m_char, "docs/09 Capture window missing storage_char_limit")
        self.assertIsNotNone(m_byte, "docs/09 Capture window missing item_text_byte_cap")
        self.assertEqual(int(m_char.group(1)), char_entry["value"])
        self.assertEqual(int(m_byte.group(1)), byte_entry["value"])
        self.assertIn("M-2026-12-09", cap_sec)
        self.assertIn("measurements/2026-12-09-review-measurements/index.md", cap_sec)

        ds_props = self.schema["$defs"]["dataset"]["properties"]
        for key, val in (
            ("storage_char_limit", char_entry["value"]),
            ("item_text_byte_cap", byte_entry["value"]),
        ):
            prop = ds_props[key]
            self.assertEqual(prop.get("type"), "integer")
            self.assertGreaterEqual(val, prop["minimum"])
            self.assertLessEqual(val, prop["maximum"])

    def test_b2_starter_filter_templates_en_pl_valid_for_074(self) -> None:
        """@task-026c B2: Section 30.7 defines 3 EN/PL starter templates with 2-5 answers, dim defaults, and 0.05..0.95 threshold."""
        f_lim = self.budgets["filter_limits"]
        self.assertEqual(f_lim.get("question_chars_max"), 300)
        self.assertEqual(f_lim.get("answers_min"), 2)
        self.assertEqual(f_lim.get("answers_max"), 5)
        self.assertEqual(f_lim.get("answer_chars_max"), 60)
        self.assertEqual(f_lim.get("min_post_token_allowance"), 600)
        self.assertAlmostEqual(float(f_lim.get("threshold_default")), 0.80)
        self.assertAlmostEqual(float(f_lim.get("threshold_min")), 0.05)
        self.assertAlmostEqual(float(f_lim.get("threshold_max")), 0.95)

        fq_props = self.schema["$defs"]["filterQuestion"]["properties"]
        self.assertEqual(fq_props["question"]["maxLength"], f_lim["question_chars_max"])
        self.assertEqual(fq_props["answers"]["minItems"], f_lim["answers_min"])
        self.assertEqual(fq_props["answers"]["maxItems"], f_lim["answers_max"])
        self.assertEqual(fq_props["answers"]["items"]["maxLength"], f_lim["answer_chars_max"])
        self.assertAlmostEqual(float(fq_props["threshold"]["minimum"]), float(f_lim["threshold_min"]))
        self.assertAlmostEqual(float(fq_props["threshold"]["maximum"]), float(f_lim["threshold_max"]))

        sec_307 = extract_section(self.root / "docs" / "30-inference-placement.md", "## 30.7 Fitness for the task")
        threshold, templates = parse_starter_templates(sec_307)

        self.assertGreaterEqual(threshold, f_lim["threshold_min"])
        self.assertLessEqual(threshold, f_lim["threshold_max"])
        self.assertAlmostEqual(threshold, float(f_lim["threshold_default"]))
        self.assertEqual(len(templates), EXPECTED_STARTER_TEMPLATE_COUNT)

        for idx, tmpl in enumerate(templates, 1):
            for lang in ("en", "pl"):
                q = tmpl[f"{lang}_question"]
                answers = tmpl[f"{lang}_answers"]
                dim = tmpl[f"{lang}_dim"]
                self.assertTrue(1 <= len(q) <= f_lim["question_chars_max"], f"Template {idx} {lang} question length invalid")
                self.assertTrue(f_lim["answers_min"] <= len(answers) <= f_lim["answers_max"], f"Template {idx} {lang} answer count invalid")
                self.assertEqual(len(answers), len(set(answers)), f"Template {idx} {lang} answers must be unique")
                for ans in answers:
                    self.assertTrue(1 <= len(ans) <= f_lim["answer_chars_max"], f"Template {idx} {lang} answer {ans!r} too long")
                self.assertTrue(1 <= len(dim) < len(answers), f"Template {idx} {lang} must dim at least one and fewer than all answers")

    def test_b3_r1_walls_clean_and_no_r2_leaks(self) -> None:
        """@task-026c B3: r1-walls passes with zero schema/spec mismatches and zero R2-only leaks."""
        script = self.root / ".agents" / "skills" / "verify-unpolar-architecture" / "scripts" / "verify_architecture.py"
        proc = subprocess.run(
            [sys.executable, str(script), "r1-walls", "--root", str(self.root), "--json"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, f"r1-walls failed: {proc.stderr or proc.stdout}")
        payload = json.loads(proc.stdout)
        self.assertEqual(payload.get("total_errors"), 0, json.dumps(payload, indent=2))

        self.assertNotIn("storage_token_limit", json.dumps(self.budgets))
        redaction = self.budgets["budgets"]["floor-mobile"]["redaction_p95_ms_per_item"]
        self.assertIsNone(redaction.get("max"), "R2 redaction_p95_ms_per_item.max must remain null in R1")
        self.assertIsNone(redaction.get("timeout_ms"), "R2 redaction_p95_ms_per_item.timeout_ms must remain null in R1")

    def test_a2_recorded_r1_bounds_citations_resolve(self) -> None:
        """@task-026c A2: Every recorded R1 bound in budgets.example.yaml carries a citation resolving to an existing doc."""
        meas_dir = (self.root / "docs" / "measurements").resolve()
        adr_0057 = (self.root / "docs" / "adr" / "0057-five-seconds-per-post.md").resolve()

        top_meas = self.budgets.get("measurement")
        self.assertIsInstance(top_meas, str)
        top_resolved = resolve_local_doc_path(self.root, top_meas)
        self.assertTrue(top_resolved.is_relative_to(meas_dir) and top_resolved.is_file(), f"Invalid measurement {top_meas!r}")

        cap_prof = self.budgets.get("capture_profile") or {}
        for req_key in ("storage_char_limit", "item_text_byte_cap"):
            self.assertIn(req_key, cap_prof, f"capture_profile missing required key {req_key}")
        for key, entry in cap_prof.items():
            if key == "version":
                continue
            self.assertIsInstance(entry, dict, f"capture_profile.{key} must be a cited {{value, cites}} mapping")
            cites = entry.get("cites")
            self.assertIsInstance(cites, str, f"capture_profile.{key} missing cites")
            resolved = resolve_local_doc_path(self.root, cites)
            self.assertTrue(
                resolved.is_relative_to(meas_dir) and resolved.is_file(),
                f"capture_profile.{key} citation {cites!r} must resolve under docs/measurements/",
            )

        dec_rt = self.budgets.get("decision_runtime") or {}
        for key, entry in dec_rt.items():
            if isinstance(entry, (int, float)) and not isinstance(entry, bool):
                self.fail(f"decision_runtime.{key} is an uncited numeric bound")
            if isinstance(entry, dict) and entry.get("value") is not None:
                cites = entry.get("cites")
                self.assertIsInstance(cites, str, f"decision_runtime.{key} missing cites")
                resolved = resolve_local_doc_path(self.root, cites)
                allowed = resolved.is_relative_to(meas_dir) or (
                    key == "item_latency_p95_max_ms" and resolved == adr_0057
                )
                self.assertTrue(allowed and resolved.is_file(), f"decision_runtime.{key} invalid citation {cites!r}")

        feas_cites = (dec_rt.get("feasibility") or {}).get("cites") or []
        self.assertTrue(feas_cites, "decision_runtime.feasibility.cites must not be empty")
        for cite in feas_cites:
            resolved = resolve_local_doc_path(self.root, cite)
            self.assertTrue(
                resolved.is_relative_to(meas_dir) and resolved.is_file(),
                f"decision_runtime.feasibility citation {cite!r} must resolve under docs/measurements/",
            )


class CollectionDecisionsDocsGateTests(unittest.TestCase):
    """@task-026c A1 full documentation-gate check."""

    def test_a1_verify_architecture_all_passes_with_zero_errors(self) -> None:
        """@task-026c A1: Given the commit under test, verify_architecture.py all passes cleanly."""
        root = arch_root()
        script = root / ".agents" / "skills" / "verify-unpolar-architecture" / "scripts" / "verify_architecture.py"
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
