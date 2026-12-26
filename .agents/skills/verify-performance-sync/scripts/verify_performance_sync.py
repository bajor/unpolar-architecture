#!/usr/bin/env python3
"""Verify that ../unpolar-performance is in sync with unpolar-architecture before pushing."""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, NamedTuple


class SyncState(NamedTuple):
    """Cached change-detection result between `meta.json`'s `source_commit` and `HEAD`."""

    src_commit: str | None
    watched_hits: list[str]
    errors: list[str]


PERF_WATCHED_PATHS = (
    "docs/29-device-performance.md",
    "docs/30-inference-placement.md",
    "docs/33-r1-experiments.md",
    "docs/34-inference-optimization.md",
    "docs/35-deterministic-inference.md",
    "docs/measurements/",
    "docs/specs/budgets.example.yaml",
    "docs/specs/decision-profiles.example.yaml",
    "docs/specs/device-lab-readiness.yaml",
    "docs/specs/engine-build-config.example.yaml",
    "docs/specs/engine-perf-matrix.example.yaml",
    "docs/specs/hardware-tcb.example.yaml",
    "docs/specs/memory-ledger.example.yaml",
    "docs/specs/perf-matrix-record.schema.json",
    "docs/specs/r2-delivery-contract.yaml",
    "docs/specs/supported-tokenizers.example.yaml",
    "docs/18-risks-and-unknowns.md",
    "docs/20-enforcement.md",
    "docs/31-privacy-consent-and-legal-notices.md",
    "docs/08-ml-architecture.md",
    "docs/optimization-delivery/",
    "docs/r2-delivery/",
    "docs/r1-delivery/tasks/065a-r1-full-device-performance-baseline-before-r2.md",
    "docs/adr/",
)

# Canonical GitHub architecture links only (ADR-0070, tightened in M04).
ARCH_FILE_LINK_RE = re.compile(
    r"https://github\.com/bajor/unpolar-architecture/blob/main/([^\"#?\s<>]+)"
)
LEGACY_ARCH_LINK_RE = re.compile(r"https://entire\.com/et/unpolar/", re.IGNORECASE)


# Git hook invocations (especially from a `git worktree`) export repository-scoped
# GIT_* variables that would redirect nested `git` calls inside `../unpolar-performance`
# (and its unit tests) back into the parent repository's `.git` directory.
SCRUBBED_GIT_ENV_VARS = (
    "GIT_DIR",
    "GIT_WORK_TREE",
    "GIT_COMMON_DIR",
    "GIT_INDEX_FILE",
    "GIT_OBJECT_DIRECTORY",
    "GIT_ALTERNATE_OBJECT_DIRECTORIES",
    "GIT_PREFIX",
)


def sanitized_subprocess_env(base_env: dict[str, str] | None = None) -> dict[str, str]:
    env = dict(os.environ if base_env is None else base_env)
    for var in SCRUBBED_GIT_ENV_VARS:
        env.pop(var, None)
    return env


def run_cmd(cmd: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        cwd=str(cwd),
        env=sanitized_subprocess_env(),
        capture_output=True,
        text=True,
        check=False,
    )


def ruby_load_yaml(path: Path) -> Any:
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
        raise RuntimeError(f"YAML parse error in {path}: {proc.stderr.strip()}")
    return json.loads(proc.stdout)


def matches_watched_path(rel_path: str) -> bool:
    norm = rel_path.lstrip("./")
    for pattern in PERF_WATCHED_PATHS:
        if pattern.endswith("/"):
            if norm.startswith(pattern):
                return True
        elif norm == pattern:
            return True
    return False


def format_num_variants(val: int) -> tuple[str, ...]:
    s = str(val)
    if val >= 1000 and len(s) == 4:
        thin = f"{s[0]}&#8239;{s[1:]}"
        nbsp = f"{s[0]} {s[1:]}"
        comma = f"{s[0]},{s[1:]}"
        return (s, thin, nbsp, comma)
    return (s,)


def format_float_variants(val: float) -> tuple[str, ...]:
    """Return English and Polish decimal renderings (e.g. 44, 44.00, 44,00, 153.5, 153,50)."""
    candidates: list[str] = []
    if float(val).is_integer():
        candidates.append(str(int(val)))
    for fmt in (f"{val:.1f}", f"{val:.2f}"):
        if fmt not in candidates:
            candidates.append(fmt)
        pl = fmt.replace(".", ",")
        if pl not in candidates:
            candidates.append(pl)
    return tuple(candidates)


def load_meta(perf_root: Path) -> dict[str, Any]:
    data = json.loads((perf_root / "data" / "meta.json").read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("expected a JSON object")
    return data


def check_doctor(arch_root: Path, perf_root: Path) -> list[str]:
    errors: list[str] = []
    for tool in ("python3", "ruby", "git", "make"):
        if shutil.which(tool) is None:
            errors.append(f"missing required executable `{tool}` on PATH")
    if shutil.which("ruby"):
        proc = run_cmd(["ruby", "-ryaml", "-e", "puts :ok"], arch_root)
        if proc.returncode != 0:
            errors.append(f"`ruby -ryaml` failed: {proc.stderr.strip()}")
    if not (arch_root / ".git").exists():
        errors.append(f"arch root `{arch_root}` is not a git repository")
    if not perf_root.exists():
        errors.append(
            f"unpolar-performance checkout not found at `{perf_root}` "
            "(set --perf-root or UNPOLAR_PERFORMANCE_REPO)"
        )
        return errors
    for rel in ("data/meta.json", "scripts/build.py", "scripts/check_site.py", "Makefile"):
        if not (perf_root / rel).exists():
            errors.append(f"{perf_root / rel}: missing required unpolar-performance file")
    meta_path = perf_root / "data" / "meta.json"
    if meta_path.exists():
        try:
            meta = load_meta(perf_root)
            if not isinstance(meta.get("source_commit"), str) or not meta["source_commit"].strip():
                errors.append(f"{meta_path}: missing non-empty `source_commit`")
            if not isinstance(meta.get("as_of"), str) or not meta["as_of"].strip():
                errors.append(f"{meta_path}: missing non-empty `as_of`")
            sc = meta.get("source_commits")
            if isinstance(sc, dict):
                arch_full = sc.get("unpolar-architecture")
                arch_short = str(meta.get("source_commit", "")).strip()
                if isinstance(arch_full, str) and arch_short and not arch_full.startswith(arch_short):
                    errors.append(
                        f"{meta_path}: `source_commits['unpolar-architecture']` ({arch_full}) "
                        f"does not start with `source_commit` ({arch_short})"
                    )
                inf_sha = sc.get("unpolar-inference")
                if inf_sha is not None and not (
                    isinstance(inf_sha, str) and re.fullmatch(r"[0-9a-f]{7,40}", inf_sha.strip())
                ):
                    errors.append(
                        f"{meta_path}: `source_commits['unpolar-inference']` must be a git hex SHA or null, got {inf_sha!r}"
                    )
        except (json.JSONDecodeError, ValueError, OSError) as exc:
            errors.append(f"{meta_path}: invalid JSON: {exc}")
    return errors


def current_branch_name(arch_root: Path) -> str:
    proc = run_cmd(cmd=["git", "symbolic-ref", "--short", "HEAD"], cwd=arch_root)
    if proc.returncode == 0 and proc.stdout.strip():
        return proc.stdout.strip()
    return "HEAD"


def _resolve_sync_base(arch_root: Path, perf_root: Path) -> tuple[str | None, list[str]]:
    meta_path = perf_root / "data" / "meta.json"
    if not meta_path.exists():
        return None, [f"missing `{meta_path}` (run doctor first)"]
    try:
        meta = load_meta(perf_root=perf_root)
    except (json.JSONDecodeError, ValueError, OSError) as exc:
        return None, [f"{meta_path}: invalid JSON: {exc}"]
    src_commit = str(meta.get("source_commit", "")).strip()
    if not src_commit:
        return None, [f"{meta_path}: empty `source_commit`"]
    verify_rev = run_cmd(cmd=["git", "rev-parse", "--verify", f"{src_commit}^{{commit}}"], cwd=arch_root)
    if verify_rev.returncode != 0:
        return src_commit, [f"`{src_commit}` from `{meta_path}` does not resolve in `{arch_root}`: {verify_rev.stderr.strip()}"]
    anc = run_cmd(cmd=["git", "merge-base", "--is-ancestor", src_commit, "HEAD"], cwd=arch_root)
    if anc.returncode != 0:
        return src_commit, [f"`{src_commit}` from `{meta_path}` is not an ancestor of `HEAD` in `{arch_root}`; sync or rebase before verifying performance parity"]
    return src_commit, []


def _collect_changed_paths(arch_root: Path, src_commit: str) -> tuple[set[str], list[str]]:
    changed: set[str] = set()
    diff_proc = run_cmd(cmd=["git", "diff", "--name-only", "-z", f"{src_commit}..HEAD"], cwd=arch_root)
    if diff_proc.returncode != 0:
        return changed, [f"git diff {src_commit}..HEAD failed: {diff_proc.stderr.strip()}"]
    changed.update(p for p in diff_proc.stdout.split("\0") if p)

    status_proc = run_cmd(cmd=["git", "status", "--porcelain", "-z"], cwd=arch_root)
    if status_proc.returncode != 0:
        return changed, [f"git status --porcelain failed: {status_proc.stderr.strip()}"]
    tokens = status_proc.stdout.split("\0")
    i = 0
    while i < len(tokens):
        tok = tokens[i]
        i += 1
        if len(tok) < 4:
            continue
        changed.add(tok[3:])
        if tok[0] in ("R", "C") or tok[1] in ("R", "C"):
            i += 1  # Skip original path token in `-z` rename/copy pairs.
    return changed, []


def detect_watched_changes(arch_root: Path, perf_root: Path) -> SyncState:
    """Return `SyncState(src_commit, watched_hits, errors)` since `unpolar-performance/data/meta.json`."""
    src_commit, base_errors = _resolve_sync_base(arch_root=arch_root, perf_root=perf_root)
    if base_errors or src_commit is None:
        return SyncState(src_commit=src_commit, watched_hits=[], errors=base_errors)
    changed, diff_errors = _collect_changed_paths(arch_root=arch_root, src_commit=src_commit)
    if diff_errors:
        return SyncState(src_commit=src_commit, watched_hits=[], errors=diff_errors)
    watched_hits = sorted(p for p in changed if matches_watched_path(p))
    return SyncState(src_commit=src_commit, watched_hits=watched_hits, errors=[])


def _manifest_guidance(perf_root: Path, hits: list[str]) -> str:
    manifest_path = perf_root / "data" / "sync-manifest.json"
    if not manifest_path.exists():
        return ""
    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return ""
    pages: list[str] = []
    diagrams: list[str] = []
    skills: list[str] = []
    hit_set = set(hits)
    for entry in manifest.get("entries", []):
        if not isinstance(entry, dict):
            continue
        sources = (entry.get("sources") or {}).get("unpolar-architecture", [])
        if any(src in hit_set for src in sources):
            page = entry.get("page")
            if isinstance(page, str) and page not in pages:
                pages.append(page)
            for diag in entry.get("diagrams", []):
                if isinstance(diag, str) and diag not in diagrams:
                    diagrams.append(diag)
            skill = entry.get("skill")
            if isinstance(skill, str) and skill not in skills:
                skills.append(skill)
    if not pages:
        return ""
    diag_part = f"; diagrams: {', '.join(diagrams)}" if diagrams else ""
    skill_part = ", ".join(skills) if skills else "refresh-limits"
    return f" Manifest matches pages: {', '.join(pages)}{diag_part} (run {skill_part} -> bro-visual-review with bro-model)."


def check_detect(
    perf_root: Path,
    sync_state: SyncState,
    feature_branch: bool = False,
    branch_name: str = "main",
) -> list[str]:
    if sync_state.errors:
        return sync_state.errors

    if feature_branch and sync_state.watched_hits:
        print(
            f"[detect] INFO: feature branch '{branch_name}' has {len(sync_state.watched_hits)} watched change(s) since {sync_state.src_commit} — "
            "deferring detect gate until post-merge on main; run refresh-limits / sync-engine-architecture after merge"
        )
        return []

    if sync_state.watched_hits:
        joined = ", ".join(sync_state.watched_hits[:10])
        suffix = f" (+{len(sync_state.watched_hits) - 10} more)" if len(sync_state.watched_hits) > 10 else ""
        manifest_hint = _manifest_guidance(perf_root=perf_root, hits=sync_state.watched_hits)
        return [
            f"{len(sync_state.watched_hits)} performance-related file(s) changed since `{sync_state.src_commit}` "
            f"(`{perf_root}/data/meta.json`): {joined}{suffix}.{manifest_hint} "
            "Update `unpolar-performance` using `.agents/skills/refresh-limits/SKILL.md` "
            "(and `sync-engine-architecture` for engine ADRs/topology) -> `bro-visual-review` (`bro-model` + monochrome SVG), "
            "run `make build && make check`, commit/push there (updating `data/meta.json` and `data/sync-manifest.json`), "
            "then re-run `verify_performance_sync.py all`."
        ]
    return []


def check_links(
    arch_root: Path,
    perf_root: Path,
    feature_branch: bool = False,
    branch_name: str = "main",
) -> list[str]:
    if feature_branch:
        print(
            f"[links] INFO: feature branch '{branch_name}' — deferring link check until post-merge on main "
            "(unpolar-performance also links non-watched docs)"
        )
        return []
    errors: list[str] = []
    src_dir = perf_root / "src"
    if not src_dir.exists():
        return [f"missing `{src_dir}`"]
    for html_path in sorted(src_dir.glob("*.html")):
        text = html_path.read_text(encoding="utf-8")
        if LEGACY_ARCH_LINK_RE.search(text):
            errors.append(
                f"{perf_root.name}/src/{html_path.name}: forbidden legacy `https://entire.com/et/unpolar/` architecture link (ADR-0070)"
            )
        for m in ARCH_FILE_LINK_RE.finditer(text):
            rel = m.group(1)
            if not (arch_root / rel).exists():
                errors.append(
                    f"{perf_root.name}/src/{html_path.name}: broken architecture file link `{rel}`"
                )
    plan_path = perf_root / "data" / "plan.json"
    if plan_path.exists():
        plan = json.loads(plan_path.read_text(encoding="utf-8"))
        for cid, rel in sorted(plan.get("cards", {}).items()):
            if not (arch_root / rel).exists():
                errors.append(
                    f"{perf_root.name}/data/plan.json: card `{cid}` points to missing `{rel}`"
                )
    manifest_path = perf_root / "data" / "sync-manifest.json"
    if manifest_path.exists():
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            for entry in manifest.get("entries", []):
                if not isinstance(entry, dict):
                    continue
                for rel in (entry.get("sources") or {}).get("unpolar-architecture", []):
                    if isinstance(rel, str) and not (arch_root / rel).exists():
                        errors.append(
                            f"{perf_root.name}/data/sync-manifest.json: broken architecture source path `{rel}`"
                        )
        except (json.JSONDecodeError, OSError) as exc:
            errors.append(f"{perf_root.name}/data/sync-manifest.json: invalid JSON: {exc}")
    return errors


def find_chart_row_limit(rows: list[dict[str, Any]], token: str) -> Any:
    for row in rows:
        title = str(row.get("title", ""))
        if token in title:
            return row.get("limit", {}).get("value")
    return None


def check_parity(
    arch_root: Path,
    perf_root: Path,
    feature_branch: bool = False,
    branch_name: str = "main",
) -> list[str]:
    if feature_branch:
        print(
            f"[parity] INFO: feature branch '{branch_name}' — "
            "deferring unmerged-branch parity check until post-merge on main"
        )
        return []
    errors: list[str] = []
    budgets_path = arch_root / "docs" / "specs" / "budgets.example.yaml"
    if not budgets_path.exists():
        return [f"missing `{budgets_path}`"]
    budgets = ruby_load_yaml(budgets_path)

    cap_prof = budgets.get("capture_profile", {})
    char_limit = cap_prof.get("storage_char_limit", {}).get("value")
    byte_cap = cap_prof.get("item_text_byte_cap", {}).get("value")
    if char_limit is None or byte_cap is None:
        errors.append(
            "docs/specs/budgets.example.yaml: `storage_char_limit.value` and "
            "`item_text_byte_cap.value` must not be null (ADR-0067)"
        )

    required_files = [
        perf_root / "src" / "kontekst.html",
        perf_root / "src" / "inne.html",
        perf_root / "src" / "pytania.html",
        perf_root / "src" / "czas.html",
        perf_root / "data" / "charts.json",
    ]
    missing_files = [p for p in required_files if not p.exists()]
    if missing_files:
        return [
            f"missing `{p}` (run doctor first or verify UNPOLAR_PERFORMANCE_REPO)"
            for p in missing_files
        ]

    kontekst = (perf_root / "src" / "kontekst.html").read_text(encoding="utf-8")
    inne = (perf_root / "src" / "inne.html").read_text(encoding="utf-8")
    pytania = (perf_root / "src" / "pytania.html").read_text(encoding="utf-8")
    czas = (perf_root / "src" / "czas.html").read_text(encoding="utf-8")
    charts = (perf_root / "data" / "charts.json").read_text(encoding="utf-8")
    charts_data = json.loads(charts)
    all_src = "\n".join(
        p.read_text(encoding="utf-8") for p in sorted((perf_root / "src").glob("*.html"))
    )
    corpus = all_src + "\n" + charts

    for fname, txt in (("src/kontekst.html", kontekst), ("src/inne.html", inne)):
        if "item_text_byte_cap: 1400" in txt:
            errors.append(f"{perf_root.name}/{fname}: stale `item_text_byte_cap: 1400` (expected 2400)")
        if "dla okna stanu to <strong>1&#8239;200 znaków / 1&#8239;400&#8239;B</strong>" in txt:
            errors.append(f"{perf_root.name}/{fname}: stale candidate `1 400 B` for storage window")
        if "wartość finalna pozostaje <code>null</code>" in txt:
            errors.append(f"{perf_root.name}/{fname}: falsely claims storage window remains `null`")

    if isinstance(char_limit, int) and isinstance(byte_cap, int):
        char_variants = format_num_variants(char_limit)
        byte_variants = format_num_variants(byte_cap)
        for fname, txt in (("src/kontekst.html", kontekst), ("src/inne.html", inne)):
            if not any(v in txt for v in char_variants):
                errors.append(
                    f"{perf_root.name}/{fname}: missing locked storage_char_limit `{char_limit}`"
                )
            if not any(v in txt for v in byte_variants):
                errors.append(
                    f"{perf_root.name}/{fname}: missing locked item_text_byte_cap `{byte_cap}`"
                )

    f_lim = budgets.get("filter_limits", {})
    q_ios = f_lim.get("questions_max_ios")
    q_mac = f_lim.get("questions_max_macos")
    q_corpus = kontekst + "\n" + pytania + "\n" + czas
    if not isinstance(q_ios, int) or not isinstance(q_mac, int):
        errors.append("docs/specs/budgets.example.yaml: missing integer `questions_max_ios`/`questions_max_macos`")
    else:
        if f"do {q_ios}" not in q_corpus and f"{q_ios} pyta" not in q_corpus:
            errors.append(f"{perf_root.name}/src: missing iOS/iPadOS max question cap `{q_ios}`")
        if f"do {q_mac}" not in q_corpus and f"{q_mac} pyta" not in q_corpus:
            errors.append(f"{perf_root.name}/src: missing macOS max question cap `{q_mac}`")

    profiles_path = arch_root / "docs" / "specs" / "decision-profiles.example.yaml"
    ios_artifact_cap = 572
    mac_artifact_cap = 858
    if profiles_path.exists():
        profiles_data = ruby_load_yaml(profiles_path).get("profiles", {})
        ios_prof = profiles_data.get("ios-decision", {})
        mac_prof = profiles_data.get("macos-decision", {})
        ios_artifact_cap = ios_prof.get("model_artifact_mib", ios_prof.get("model_artifact_mb"))
        mac_artifact_cap = mac_prof.get("model_artifact_mib", mac_prof.get("model_artifact_mb"))

    b_root = budgets.get("budgets", {})
    mob_budget = b_root.get("floor-mobile", {})
    mac_budget = b_root.get("floor-mac", {})
    mob_mem = (
        mob_budget.get("extension_peak_memory_mib")
        or mob_budget.get("extension_peak_memory_mb")
        or {}
    ).get("max")
    mac_mem = (
        mac_budget.get("xpc_service_peak_memory_mib")
        or mac_budget.get("extension_peak_memory_mib")
        or mac_budget.get("extension_peak_memory_mb")
        or {}
    ).get("max")
    lat_ms = budgets.get("decision_runtime", {}).get("item_latency_p95_max_ms", {}).get("value")

    mem_rows = charts_data.get("mem-budgets", {}).get("rows", [])
    model_rows = charts_data.get("model-file", {}).get("rows", [])
    mob_chart_limit = find_chart_row_limit(mem_rows, "iPad Air M3")
    mac_chart_limit = find_chart_row_limit(mem_rows, "Mac M4")
    ios_chart_limit = find_chart_row_limit(model_rows, "iOS:")
    mac_art_chart_limit = find_chart_row_limit(model_rows, "Mac:")

    for label, expected, actual in (
        ("mobile peak memory cap", mob_mem, mob_chart_limit),
        ("macOS peak memory cap", mac_mem, mac_chart_limit),
        ("iOS model artifact cap", ios_artifact_cap, ios_chart_limit),
        ("macOS model artifact cap", mac_artifact_cap, mac_art_chart_limit),
    ):
        if not isinstance(expected, int) or actual != expected:
            errors.append(
                f"{perf_root.name}/data/charts.json: {label} mismatch (expected `{expected}`, got `{actual}`)"
            )

    if not isinstance(lat_ms, int):
        errors.append("docs/specs/budgets.example.yaml: missing integer `item_latency_p95_max_ms`")
    else:
        lat_variants = [f"{v} ms" for v in format_num_variants(lat_ms)] + [
            f"{v}&#8239;ms" for v in format_num_variants(lat_ms)
        ]
        if not any(v in corpus for v in lat_variants):
            errors.append(
                f"{perf_root.name}: missing unit-qualified item latency p95 cap `{lat_ms} ms` in charts/src"
            )

    errors.extend(_check_r2_parity(arch_root=arch_root, perf_root=perf_root, charts_data=charts_data))
    return errors


def _has_mib_value(text: str, val: float) -> bool:
    for v in format_float_variants(val):
        pat = rf"(?<![\d.,]){re.escape(v)}(?:\s|&#8239;)MiB\b"
        if re.search(pat, text):
            return True
    return False


def _check_r2_parity(
    arch_root: Path,
    perf_root: Path,
    charts_data: dict[str, Any],
) -> list[str]:
    """Verify R2 hardware-TCB, arena-tcb-split chart, and engine-perf-matrix parity."""
    errors: list[str] = []
    silnik_path = perf_root / "src" / "silnik-r2.html"
    bezp_path = perf_root / "src" / "bezpieczenstwo-r2.html"
    for p in (silnik_path, bezp_path):
        if not p.exists():
            errors.append(f"missing R2 page `{p}`")
    if errors:
        return errors

    silnik = silnik_path.read_text(encoding="utf-8")
    bezp = bezp_path.read_text(encoding="utf-8")
    r2_corpus = silnik + "\n" + bezp

    for fname, txt in (("src/silnik-r2.html", silnik), ("src/bezpieczenstwo-r2.html", bezp)):
        if "unpolar_ffi_abi_version" in txt:
            errors.append(
                f"{perf_root.name}/{fname}: stale `unpolar_ffi_abi_version` (canonical C symbol is `unpolar_abi_version`)"
            )

    tcb_path = arch_root / "docs" / "specs" / "hardware-tcb.example.yaml"
    if not tcb_path.exists():
        errors.append(f"missing `{tcb_path}`")
    else:
        tcb = ruby_load_yaml(tcb_path)
        ios = (tcb.get("profiles") or {}).get("ios-decision") or {}
        mac = (tcb.get("profiles") or {}).get("macos-decision") or {}

        ios_cap = ios.get("profile_cap_mib")
        ios_gate = ios.get("real_load_gate_mib")
        ios_jetsam = ios.get("jetsam_limit_mib")
        ios_tcb = ios.get("total_tcb_mib")
        ios_reserve = ios.get("product_reserve_mib")
        mac_tcb = mac.get("total_tcb_mib")

        for key_label, val in (
            ("ios-decision.profile_cap_mib", ios_cap),
            ("ios-decision.real_load_gate_mib", ios_gate),
            ("ios-decision.jetsam_limit_mib", ios_jetsam),
            ("ios-decision.total_tcb_mib", ios_tcb),
            ("ios-decision.product_reserve_mib", ios_reserve),
            ("macos-decision.total_tcb_mib", mac_tcb),
        ):
            if not isinstance(val, (int, float)) or isinstance(val, bool):
                errors.append(f"docs/specs/hardware-tcb.example.yaml: missing numeric `{key_label}`")

        axioms = ios.get("tcb_axioms_mib") or {}
        ios_measured_vals = [
            float(v["measured_mib"])
            for v in axioms.values()
            if isinstance(v, dict)
            and isinstance(v.get("measured_mib"), (int, float))
            and not isinstance(v.get("measured_mib"), bool)
        ]
        ios_measured_sum = round(sum(ios_measured_vals), 2) if ios_measured_vals else None
        if ios_measured_sum is None:
            errors.append("docs/specs/hardware-tcb.example.yaml: missing numeric `ios-decision.tcb_axioms_mib.*.measured_mib`")

        for label, val, txt in (
            ("ios-decision real_load_gate_mib", ios_gate, bezp),
            ("ios-decision total_tcb_mib", ios_tcb, bezp),
            ("macos-decision total_tcb_mib", mac_tcb, bezp),
        ):
            if isinstance(val, (int, float)) and not isinstance(val, bool) and not _has_mib_value(txt, float(val)):
                errors.append(
                    f"{perf_root.name}/src/bezpieczenstwo-r2.html: missing R2 {label} `{val} MiB`"
                )

        arena_chart = charts_data.get("arena-tcb-split")
        if not isinstance(arena_chart, dict):
            errors.append(f"{perf_root.name}/data/charts.json: missing R2 `arena-tcb-split` chart")
        else:
            mark_vals = {
                float(m["value"])
                for m in arena_chart.get("marks") or []
                if isinstance(m, dict) and isinstance(m.get("value"), (int, float))
            }
            for label, expected in (
                ("real_load_gate_mib", ios_gate),
                ("profile_cap_mib", ios_cap),
                ("jetsam_limit_mib", ios_jetsam),
            ):
                if isinstance(expected, (int, float)) and not isinstance(expected, bool) and float(expected) not in mark_vals:
                    errors.append(
                        f"{perf_root.name}/data/charts.json (arena-tcb-split.marks): "
                        f"missing ios-decision {label} `{expected}` (got {sorted(mark_vals)})"
                    )
            rows = arena_chart.get("rows") or []
            if len(rows) < 2:
                errors.append(
                    f"{perf_root.name}/data/charts.json (arena-tcb-split.rows): "
                    f"expected at least 2 rows (budget + measured), got {len(rows)}"
                )
            else:
                budget_parts = [
                    float(p["value"])
                    for p in (rows[0].get("parts") or [])
                    if isinstance(p, dict) and isinstance(p.get("value"), (int, float))
                ]
                measured_parts = [
                    float(p["value"])
                    for p in (rows[1].get("parts") or [])
                    if isinstance(p, dict) and isinstance(p.get("value"), (int, float))
                ]
                if isinstance(ios_tcb, (int, float)) and not any(abs(v - float(ios_tcb)) < 0.01 for v in budget_parts):
                    errors.append(
                        f"{perf_root.name}/data/charts.json (arena-tcb-split.rows[0]): "
                        f"missing ios-decision total_tcb_mib `{ios_tcb}`"
                    )
                if isinstance(ios_reserve, (int, float)) and not any(
                    abs(v - float(ios_reserve)) < 0.01 for v in budget_parts
                ):
                    errors.append(
                        f"{perf_root.name}/data/charts.json (arena-tcb-split.rows[0]): "
                        f"missing ios-decision product_reserve_mib `{ios_reserve}`"
                    )
                if ios_measured_sum is not None and not any(
                    abs(v - ios_measured_sum) < 0.01 for v in measured_parts
                ):
                    errors.append(
                        f"{perf_root.name}/data/charts.json (arena-tcb-split.rows[1]): "
                        f"measured TCB sum mismatch (expected `{ios_measured_sum}`, parts={measured_parts})"
                    )

    matrix_path = arch_root / "docs" / "specs" / "engine-perf-matrix.example.yaml"
    if not matrix_path.exists():
        errors.append(f"missing `{matrix_path}`")
    else:
        matrix = ruby_load_yaml(matrix_path)
        n_iter = (matrix.get("benchmark_protocol") or {}).get("measured_iterations")
        if not isinstance(n_iter, int) or isinstance(n_iter, bool):
            errors.append(
                "docs/specs/engine-perf-matrix.example.yaml: missing integer `benchmark_protocol.measured_iterations`"
            )
        elif f"N &ge; {n_iter}" not in r2_corpus and f"N >= {n_iter}" not in r2_corpus:
            errors.append(
                f"{perf_root.name}/src/*-r2.html: missing R2 benchmark_protocol measured_iterations `N >= {n_iter}`"
            )
        if any(str(m).startswith("phase_timings_us.") for m in (matrix.get("metrics") or [])):
            if "PhaseTimingsUs" not in r2_corpus:
                errors.append(f"{perf_root.name}/src/*-r2.html: missing R2 `PhaseTimingsUs` telemetry reference")

    return errors


def check_site(perf_root: Path, feature_branch: bool = False) -> list[str]:
    if not perf_root.exists():
        return [f"missing `{perf_root}` (run doctor first)"]
    errors: list[str] = []
    mk = run_cmd(["make", "check"], perf_root)
    if mk.returncode != 0:
        msg = (mk.stdout + "\n" + mk.stderr).strip()
        errors.append(f"`make check` in `{perf_root}` failed (exit {mk.returncode}): {msg}")
    st = run_cmd(["git", "status", "--porcelain"], perf_root)
    if st.returncode != 0:
        errors.append(f"`git status` in `{perf_root}` failed: {st.stderr.strip()}")
    elif st.stdout.strip():
        dirty = ", ".join(line.strip() for line in st.stdout.splitlines()[:8])
        msg = f"`{perf_root}` working tree is dirty: {dirty}"
        if feature_branch:
            print(f"[site] WARN: {msg}")
        else:
            errors.append(msg)
    ahead = run_cmd(["git", "rev-list", "--count", "origin/main..HEAD"], perf_root)
    if ahead.returncode != 0:
        ahead = run_cmd(["git", "rev-list", "--count", "@{u}..HEAD"], perf_root)
    if ahead.returncode == 0:
        try:
            count = int(ahead.stdout.strip())
        except ValueError:
            count = 0
        if count > 0:
            msg = f"`{perf_root}` has {count} unpushed commit(s) ahead of upstream"
            if feature_branch:
                print(f"[site] INFO: {msg}")
            else:
                errors.append(msg)
    return errors


def write_evidence(
    evidence_dir: Path, arch_root: Path, perf_root: Path, results: dict[str, list[str]]
) -> None:
    evidence_dir.mkdir(parents=True, exist_ok=True)
    head = run_cmd(["git", "rev-parse", "--short", "HEAD"], arch_root).stdout.strip()
    perf_head = (
        run_cmd(["git", "rev-parse", "--short", "HEAD"], perf_root).stdout.strip()
        if perf_root.exists()
        else "missing"
    )
    payload = {
        "generated_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "arch_root": str(arch_root),
        "arch_head": head,
        "perf_root": str(perf_root),
        "perf_head": perf_head,
        "total_errors": sum(len(v) for v in results.values()),
        "checks": {
            k: {"status": "OK" if not v else "FAIL", "error_count": len(v), "errors": v}
            for k, v in results.items()
        },
    }
    (evidence_dir / "report.json").write_text(
        json.dumps(payload, indent=2) + "\n", encoding="utf-8"
    )
    lines = [
        "# verify-performance-sync evidence",
        "",
        f"- Architecture HEAD: `{head}`",
        f"- Performance HEAD: `{perf_head}`",
        f"- Generated UTC: `{payload['generated_at_utc']}`",
        f"- Total errors: `{payload['total_errors']}`",
        "",
    ]
    for name, errs in results.items():
        status = "OK" if not errs else "FAIL"
        lines.append(f"- `{name}`: **{status}** ({len(errs)} errors)")
        for err in errs:
            lines.append(f"  - {err}")
    (evidence_dir / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def resolve_default_perf_root(arch_root: Path) -> Path:
    sibling = (arch_root.parent / "unpolar-performance").resolve()
    if sibling.exists():
        return sibling
    common_proc = run_cmd(["git", "rev-parse", "--git-common-dir"], arch_root)
    if common_proc.returncode == 0 and common_proc.stdout.strip():
        common_dir = Path(common_proc.stdout.strip())
        if not common_dir.is_absolute():
            common_dir = (arch_root / common_dir).resolve()
        else:
            common_dir = common_dir.resolve()
        worktree_sibling = (common_dir.parent.parent / "unpolar-performance").resolve()
        if worktree_sibling.exists():
            return worktree_sibling
    return sibling


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "command",
        choices=("doctor", "detect", "links", "parity", "site", "all"),
        help="Verification check to run",
    )
    parser.add_argument(
        "--arch-root",
        type=Path,
        default=Path(__file__).resolve().parents[4],
        help="Path to unpolar-architecture checkout",
    )
    parser.add_argument(
        "--perf-root",
        type=Path,
        default=None,
        help="Path to unpolar-performance checkout (default: ../unpolar-performance or UNPOLAR_PERFORMANCE_REPO)",
    )
    parser.add_argument(
        "--evidence-dir",
        type=Path,
        default=None,
        help="Directory to write report.json and summary.md evidence",
    )
    parser.add_argument(
        "--branch-safe",
        action="store_true",
        help="On non-main branches (HEAD != main), validate doctor, source_commit ancestry, and site make check (warning on dirty sibling tree / logging INFO on unpushed perf commits) while deferring watched-path detect, links, and parity until post-merge on main (runs strictly on main)",
    )
    parser.add_argument(
        "--allow-missing-sibling-in-ci",
        action="store_true",
        help="When running in CI (CI=true) without a sibling unpolar-performance checkout, exit 0 with an explicit skip diagnostic instead of failing (local runs still fail closed).",
    )
    args = parser.parse_args()
    arch_root = args.arch_root.resolve()
    if args.perf_root is not None:
        perf_root = args.perf_root.resolve()
    elif os.environ.get("UNPOLAR_PERFORMANCE_REPO"):
        perf_root = Path(os.environ["UNPOLAR_PERFORMANCE_REPO"]).expanduser().resolve()
    else:
        perf_root = resolve_default_perf_root(arch_root)

    if (
        args.allow_missing_sibling_in_ci
        and os.environ.get("CI", "").lower() in {"1", "true", "yes"}
        and not perf_root.exists()
    ):
        print(
            f"SKIP: no sibling unpolar-performance checkout at `{perf_root}` in CI "
            "(local-only pre-push gate per docs/20-enforcement.md section 20.2)."
        )
        return 0

    branch_name = current_branch_name(arch_root=arch_root)
    feature_branch = args.branch_safe and branch_name != "main"
    suites = ("doctor", "detect", "links", "parity", "site") if args.command == "all" else (args.command,)
    sync_state: SyncState | None = None
    results: dict[str, list[str]] = {}
    for suite in suites:
        if suite == "detect" and sync_state is None:
            sync_state = detect_watched_changes(arch_root=arch_root, perf_root=perf_root)
        if suite == "doctor":
            results[suite] = check_doctor(arch_root=arch_root, perf_root=perf_root)
        elif suite == "detect":
            assert sync_state is not None
            results[suite] = check_detect(
                perf_root=perf_root,
                sync_state=sync_state,
                feature_branch=feature_branch,
                branch_name=branch_name,
            )
        elif suite == "links":
            results[suite] = check_links(
                arch_root=arch_root,
                perf_root=perf_root,
                feature_branch=feature_branch,
                branch_name=branch_name,
            )
        elif suite == "parity":
            results[suite] = check_parity(
                arch_root=arch_root,
                perf_root=perf_root,
                feature_branch=feature_branch,
                branch_name=branch_name,
            )
        elif suite == "site":
            results[suite] = check_site(perf_root=perf_root, feature_branch=feature_branch)

        errs = results[suite]
        status = "OK" if not errs else "FAIL"
        print(f"[{suite}] {status} (errors={len(errs)})")
        for err in errs:
            print(f"  ERROR: {err}")

    if args.evidence_dir is not None:
        write_evidence(args.evidence_dir.resolve(), arch_root, perf_root, results)

    total = sum(len(v) for v in results.values())
    print(f"Overall: {'PASS' if total == 0 else 'FAIL'} (total_errors={total})")
    return 0 if total == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
