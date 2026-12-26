#!/usr/bin/env python3
"""R2 cross-spec, hardware-TCB, and R2–R6 DAG invariant checks for verify_architecture.py."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Callable


RELEASE_ORDER = {"R1": 1, "R2": 2, "R3": 3, "R4": 4, "R5": 5, "R6": 6}


def check_r2_specs(root: Path, load_yaml: Callable[[Path], Any]) -> list[str]:
    """Validate R2 cross-spec invariants (engine-perf-matrix, engine-build-config, hardware-tcb, r2-delivery-contract)."""
    errors: list[str] = []
    specs_dir = root / "docs" / "specs"
    build_path = specs_dir / "engine-build-config.example.yaml"
    matrix_path = specs_dir / "engine-perf-matrix.example.yaml"
    tcb_path = specs_dir / "hardware-tcb.example.yaml"
    r2_contract_path = specs_dir / "r2-delivery-contract.yaml"

    if build_path.exists() and matrix_path.exists():
        build = load_yaml(build_path)
        matrix = load_yaml(matrix_path)
        profiles = build.get("profiles") or {}
        for cfg in matrix.get("configurations") or []:
            cid = cfg.get("id", "<unknown>")
            prof_name = cfg.get("profile")
            backend = cfg.get("backend")
            tok = cfg.get("tokenizer")
            if prof_name not in profiles:
                errors.append(
                    f"docs/specs/engine-perf-matrix.example.yaml ({cid}): unknown profile `{prof_name}` "
                    "(not in engine-build-config.example.yaml)"
                )
                continue
            prof = profiles[prof_name]
            enabled_backends = {
                b.get("name") for b in (prof.get("backends") or {}).get("enabled") or [] if isinstance(b, dict)
            }
            if backend not in enabled_backends:
                errors.append(
                    f"docs/specs/engine-perf-matrix.example.yaml ({cid}): backend `{backend}` "
                    f"not in `{prof_name}` enabled backends {sorted(enabled_backends)}"
                )
            tok_engines = set((prof.get("tokenizers") or {}).get("engines") or [])
            if tok not in tok_engines:
                errors.append(
                    f"docs/specs/engine-perf-matrix.example.yaml ({cid}): tokenizer `{tok}` "
                    f"not in `{prof_name}` engines {sorted(tok_engines)}"
                )

    schema_path = specs_dir / "perf-matrix-record.schema.json"
    if matrix_path.exists() and schema_path.exists():
        matrix = load_yaml(matrix_path)
        schema = json.loads(schema_path.read_text(encoding="utf-8"))
        defs = schema.get("$defs") or {}
        metric_props = set((defs.get("metrics") or {}).get("properties") or {})
        phase_props = {f"phase_timings_us.{k}" for k in ((defs.get("phaseTimingsUs") or {}).get("properties") or {})}
        alloc_props = {f"native_alloc_stability.{k}" for k in ((defs.get("nativeAllocStability") or {}).get("properties") or {})}
        opt_props = {f"backend_options.{k}" for k in ((defs.get("backendOptions") or {}).get("properties") or {})}
        allowed_metric_keys = metric_props | phase_props | alloc_props | opt_props
        for mkey in matrix.get("metrics") or []:
            if mkey not in allowed_metric_keys:
                errors.append(
                    f"docs/specs/engine-perf-matrix.example.yaml: metric `{mkey}` "
                    "does not exist in docs/specs/perf-matrix-record.schema.json"
                )

    if tcb_path.exists():
        tcb = load_yaml(tcb_path)
        for prof_name, pdata in (tcb.get("profiles") or {}).items():
            axioms = pdata.get("tcb_axioms_mib") or {}
            total = pdata.get("total_tcb_mib")
            if isinstance(total, (int, float)) and axioms:
                summed = round(sum(float(v.get("max_mib", 0.0)) for v in axioms.values() if isinstance(v, dict)), 2)
                if abs(summed - float(total)) > 0.01:
                    errors.append(
                        f"docs/specs/hardware-tcb.example.yaml ({prof_name}): total_tcb_mib={total} "
                        f"disagrees with sum(tcb_axioms_mib.*.max_mib)={summed}"
                    )
            for key, entry in axioms.items():
                if not isinstance(entry, dict):
                    continue
                if entry.get("measured_mib") is not None:
                    cites = entry.get("cites")
                    if not isinstance(cites, str) or not (root / cites).exists():
                        errors.append(
                            f"docs/specs/hardware-tcb.example.yaml ({prof_name}.{key}): "
                            f"non-null measured_mib cites missing path `{cites}` (BUDGET-03)"
                        )

    if r2_contract_path.exists():
        contract = load_yaml(r2_contract_path)
        known_ids: set[str] = set()
        for d in (
            root / "docs" / "r1-delivery" / "tasks",
            root / "docs" / "r2-delivery" / "tasks",
            root / "docs" / "optimization-delivery" / "tasks",
        ):
            if d.is_dir():
                for p in d.glob("*.md"):
                    m = re.search(r"^id:\s*[\"']?([^\"'\n]+)[\"']?", p.read_text(encoding="utf-8"), flags=re.M)
                    if m:
                        known_ids.add(m.group(1).strip())
        for group, ids in (contract.get("active_r2_cards") or {}).items():
            for cid in ids or []:
                if cid not in known_ids:
                    errors.append(
                        f"docs/specs/r2-delivery-contract.yaml (active_r2_cards.{group}): unknown card `{cid}`"
                    )

    return errors


def check_r2_dag_and_readme(
    root: Path,
    r1_tasks: dict[str, dict[str, Any]],
    r2_tasks: dict[str, dict[str, Any]],
    opt_tasks: dict[str, dict[str, Any]],
) -> list[str]:
    """Validate R2/R3/R4 DAG release boundaries, non-Withdrawn/non-Merged deps, and README parity."""
    errors: list[str] = []
    all_cards = {**r1_tasks, **r2_tasks, **opt_tasks}
    r2_readme = root / "docs" / "r2-delivery" / "README.md"
    readme_text = r2_readme.read_text(encoding="utf-8") if r2_readme.exists() else ""

    for cid, cdata in sorted(r2_tasks.items()):
        status = cdata.get("status")
        if status == "Withdrawn":
            continue
        rel = cdata.get("release")
        repo = str(cdata.get("repository", ""))
        if rel == "R2":
            if repo and not repo.startswith("github.com/bajor/"):
                errors.append(f"docs/r2-delivery/tasks/{cdata['file']} ({cid}): repository `{repo}` must use github.com/bajor/")
            if f"(tasks/{cdata['file']})" not in readme_text:
                errors.append(f"R2 card `{cid}` (`{cdata['file']}`) missing link in docs/r2-delivery/README.md")
        for dep in cdata["deps"]:
            dep_card = all_cards.get(dep)
            if not dep_card:
                continue
            dep_status = dep_card.get("status")
            if dep_status in {"Withdrawn", "Merged"}:
                errors.append(f"Card `{cid}` ({status}) depends on `{dep_status}` card `{dep}`")
            if rel in RELEASE_ORDER:
                dep_rel = dep_card.get("release") or ("R1" if dep in r1_tasks and dep_status != "Deferred" else None)
                if dep_rel in RELEASE_ORDER and RELEASE_ORDER[dep_rel] > RELEASE_ORDER[rel]:
                    errors.append(f"Card `{cid}` (release {rel}) depends on higher-release card `{dep}` ({dep_rel})")

    for cid, cdata in sorted(r1_tasks.items()):
        if cdata.get("status") != "Deferred":
            continue
        for dep in cdata["deps"]:
            dep_card = all_cards.get(dep)
            if dep_card and dep_card.get("status") in {"Withdrawn", "Merged"}:
                errors.append(f"Deferred R1-dir card `{cid}` depends on `{dep_card.get('status')}` card `{dep}`")

    return errors
