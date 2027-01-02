#!/usr/bin/env python3
"""Verify unpolar-architecture links, specs, REQs, R1 backlog DAG, and pre-implementation walls."""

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
from typing import Any

from r2_checks import check_r2_dag_and_readme, check_r2_specs


IGNORED_DIRS = {".git", "node_modules", ".build", ".swiftpm"}
R2_ONLY_GATES = {
    "ARCH-SYNC-01",
    "BUILD-01",
    "DATA-01",
    "DEAD-01",
    "DEC-03",
    "MODEL-06",
    "MODEL-07",
    "MODEL-09",
    "TOK-02",
    "PRIV-01",
    "CON-02",
    "SEC-02",
    "CFG-01",
    "PAIR-01",
    "VIEW-01",
    "CAT-01",
    "TOOL-01",
    "RUN-01",
    "MEAS-01",
    "MEAS-02",
    "MEAS-03",
    "MOD-01",
    "PERF-13",
    "OPT-GUARD-01",
    "DEV-REACH-01",
    "FORM-02",
    "TCB-01",
    "OPEN-01", "LCOL-01", "ATTR-01", "MEAS-04", "PAID-01", "EPH-01", "PLAT-01", "OPT-01",
}
WITHDRAWN_ACTIVE_TASK_PATTERNS = [
    (re.compile(r"\bmake\s+check-scenarios\b"), "references retired `make check-scenarios` command"),
    (re.compile(r"(?<!no\s)(?<!without\s)(?<!not\s)\bGherkin\s+\.feature\b", re.I), "requires external Gherkin .feature runner"),
    (re.compile(r"(?<!never\s)(?<!do not\s)(?<!don't\s)(?<!not\s)\barchive\s+(?:this\s+repository|`?unpolar-architecture`?)", re.I), "implies archiving unpolar-architecture (violates ADR-0067)"),
    (re.compile(r"Do not create a separate site-plugins repository in R1", re.I), "retains retired ADR-0064 sites deferral (violates ADR-0068)"),
    (re.compile(r"features/content-filtering/sites"), "references retired in-monorepo `features/content-filtering/sites/` plugin directory (violates ADR-0068)"),
]
R1_RETIRED_SPEC_GATES = R2_ONLY_GATES | {"CMT-01", "JRN-01", "PERF-07"}
# Explicit REQs defined in docs/02 that are R2-or-later, optional in R1, or withdrawn by ADR-0081/0083.
# Verified against docs/02-product-business-architecture.md & ADR-0055/0063/0081/0083.
R2_ONLY_REQS = {
    "REQ-COLLECTION-CHOICE",
    "REQ-DATA-VISIBILITY",
    "REQ-DETERMINISTIC-INFERENCE",
    "REQ-ENCRYPTED-TRANSIT",
    "REQ-MEASURED-RELEASE",
    "REQ-MINUS-UNDO",
    "REQ-MODEL-COMPARISON",
    "REQ-OPEN-TRAINING",
    "REQ-PERSONAL-OPTIN",
    "REQ-PII-REDACTION",
    "REQ-PREMIUM-DATA-TRAINING",
    "REQ-PREMIUM-MODEL-HISTORY",
    "REQ-PREMIUM-SAME-TOOLS",
    "REQ-SYSTEM-LABELING",
    "REQ-TRANSFER-CONSENT",
    "REQ-USER-MODELS", "REQ-LOCAL-PAIR-COLLECTION", "REQ-AI-PAIR-ATTRIBUTION", "REQ-GENERALIZATION-GUARD",
    "REQ-PAID-AUTO-TRAINING", "REQ-PAID-PARITY-OPEN-PIPELINE", "REQ-EPHEMERAL-TRAINING-TRANSFER",
    "REQ-CROSS-PLATFORM-LIMITS", "REQ-PLATFORM-FLOOR", "REQ-MULTI-BROWSER-EXTENSION",
    "REQ-ENGINE-OPT-CATALOG",
}
IGNORED_SYNTHETIC_REQS = {
    "REQ-MISSING",
    "REQ-UNKNOWN",
    "REQ-EXAMPLE",
    "REQ-FAKE",
}


def github_slug(heading: str) -> str:
    """Compute GitHub-compatible Markdown heading anchor slug."""
    text = heading.strip().lower()
    # Remove inline markdown links [label](url) -> label
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    # Remove backticks and emphasis asterisks (preserve literal underscores in GitHub anchors)
    text = text.replace("`", "").replace("*", "")
    # Keep alphanumeric, underscore, spaces, and hyphens (GitHub strips punctuation like . , : / ( ) ')
    cleaned = re.sub(r"[^a-z0-9_\- ]", "", text)
    return cleaned.replace(" ", "-")


def strip_fenced_code(text: str) -> str:
    """Blank out fenced code blocks while preserving line numbers and inline code spans."""
    lines = text.splitlines()
    out: list[str] = []
    in_fence = False
    fence_char = ""
    for line in lines:
        stripped = line.lstrip()
        m_fence = re.match(r"^(```+|~~~+)", stripped)
        if m_fence:
            marker = m_fence.group(1)
            if not in_fence:
                in_fence = True
                fence_char = marker[0]
            elif stripped.startswith(fence_char * 3):
                in_fence = False
                fence_char = ""
            out.append("")
            continue
        if in_fence:
            out.append("")
            continue
        out.append(line)
    return "\n".join(out)


def strip_code_and_inline_code(text: str) -> str:
    """Blank out fenced code blocks and inline code spans while preserving line numbers."""
    lines = text.splitlines()
    out: list[str] = []
    in_fence = False
    fence_char = ""
    for line in lines:
        stripped = line.lstrip()
        m_fence = re.match(r"^(```+|~~~+)", stripped)
        if m_fence:
            marker = m_fence.group(1)
            if not in_fence:
                in_fence = True
                fence_char = marker[0]
            elif stripped.startswith(fence_char * 3):
                in_fence = False
                fence_char = ""
            out.append("")
            continue
        if in_fence:
            out.append("")
            continue
        # Replace inline code spans with spaces of same length to keep line context clean
        clean_line = re.sub(r"`[^`]*`", "", line)
        out.append(clean_line)
    return "\n".join(out)


def collect_headings(md_path: Path) -> set[str]:
    """Return all valid heading anchors (and explicit HTML anchor IDs) in a Markdown file."""
    text = md_path.read_text(encoding="utf-8")
    anchors: set[str] = set()
    counts: dict[str, int] = {}
    in_fence = False
    for line in text.splitlines():
        if re.match(r"^\s*(```|~~~)", line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m_h = re.match(r"^#{1,6}\s+(.+?)\s*#*$", line)
        if m_h:
            slug = github_slug(m_h.group(1))
            if slug:
                n = counts.get(slug, 0)
                counts[slug] = n + 1
                anchors.add(slug if n == 0 else f"{slug}-{n}")
        for m_id in re.finditer(r"""<a\s+[^>]*(?:id|name)=["']([^"']+)["']""", line):
            anchors.add(m_id.group(1))
    return anchors


def iter_markdown_files(root: Path) -> list[Path]:
    files: list[Path] = []
    for p in sorted(root.rglob("*.md")):
        if any(part in IGNORED_DIRS for part in p.parts):
            continue
        files.append(p)
    return files


def check_doctor(root: Path) -> dict[str, Any]:
    errors: list[str] = []
    checks: dict[str, Any] = {
        "python": sys.version.split()[0],
        "ruby": shutil.which("ruby"),
        "git": shutil.which("git"),
    }
    if not checks["ruby"]:
        errors.append("Missing required `ruby` executable for YAML parsing.")
    else:
        proc = subprocess.run(
            ["ruby", "-ryaml", "-e", "puts Psych::VERSION"],
            capture_output=True,
            text=True,
        )
        if proc.returncode != 0:
            errors.append(f"Ruby YAML library unavailable: {proc.stderr.strip()}")
        else:
            checks["ruby_psych"] = proc.stdout.strip()
    if not checks["git"]:
        errors.append("Missing `git` executable.")
    for req_file in [
        "AGENTS.md",
        "docs/02-product-business-architecture.md",
        "docs/20-enforcement.md",
        "docs/r1-delivery/README.md",
        ".agents/skills/implement-next-r1-ticket/scripts/next_ticket.py",
    ]:
        if not (root / req_file).exists():
            errors.append(f"Missing required repository file: {req_file}")
    hooks_path_proc = subprocess.run(
        ["git", "-C", str(root), "config", "--get", "core.hooksPath"],
        capture_output=True,
        text=True,
    )
    if hooks_path_proc.returncode == 0 and hooks_path_proc.stdout.strip().rstrip("/") == ".githooks":
        errors.append("git core.hooksPath is set to `.githooks` (unset `core.hooksPath` and use `.git/hooks/pre-push` wrapper per AGENTS.md)")
    githooks_dir = root / ".githooks"
    if githooks_dir.is_dir():
        for p in sorted(githooks_dir.iterdir()):
            if p.name.endswith(".pre-entire"):
                errors.append(f".githooks/{p.name}: untracked Entire backup left in tracked .githooks/ (unset core.hooksPath and restore .githooks/)")
            elif p.is_file() and "entire hooks git" in p.read_text(encoding="utf-8", errors="ignore"):
                errors.append(f".githooks/{p.name}: overwritten by Entire CLI stub (unset core.hooksPath and restore .githooks/)")
    return {"status": "ok" if not errors else "fail", "details": checks, "errors": errors}


def check_links(root: Path) -> dict[str, Any]:
    errors: list[str] = []
    heading_cache: dict[Path, set[str]] = {}
    link_count = 0
    md_files = iter_markdown_files(root)

    for md in md_files:
        raw = md.read_text(encoding="utf-8")
        cleaned = strip_code_and_inline_code(raw)
        rel_src = md.relative_to(root)
        for lineno, line in enumerate(cleaned.splitlines(), 1):
            for m in re.finditer(r"!?\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)", line):
                target = m.group(1)
                if re.match(r"^(file://|/Users/|/home/)", target):
                    errors.append(f"{rel_src}:{lineno}: forbidden local machine link `{target}`")
                    continue
                if re.match(r"^(https?://|mailto:|conversation://|<https?://)", target):
                    continue
                link_count += 1
                if target.startswith("#"):
                    dest_file = md.resolve()
                    anchor = target[1:]
                else:
                    if "#" in target:
                        rel_part, anchor = target.split("#", 1)
                    else:
                        rel_part, anchor = target, ""
                    dest_file = (md.parent / rel_part).resolve()
                if not dest_file.exists():
                    errors.append(f"{rel_src}:{lineno}: broken relative link `{target}`")
                    continue
                if anchor and dest_file.suffix.lower() == ".md":
                    if dest_file not in heading_cache:
                        heading_cache[dest_file] = collect_headings(dest_file)
                    if anchor not in heading_cache[dest_file]:
                        errors.append(f"{rel_src}:{lineno}: broken anchor `#{anchor}` in `{dest_file.relative_to(root)}` (from `{target}`)")
    return {
        "status": "ok" if not errors else "fail",
        "files_checked": len(md_files),
        "links_checked": link_count,
        "errors": errors,
    }


def extract_defined_reqs(docs02: Path) -> set[str]:
    text = docs02.read_text(encoding="utf-8")
    defined: set[str] = set()
    # Authoritative definitions live in docs/02 REQ table rows: `| REQ-FOO | ... |`
    for line in text.splitlines():
        m = re.match(r"^\|\s*`?(REQ-[A-Z0-9-]+)`?\s*\|", line)
        if m:
            defined.add(m.group(1))
    return defined


def ruby_load_yaml(path: Path) -> Any:
    proc = subprocess.run(
        [
            "ruby",
            "-ryaml",
            "-rjson",
            "-e",
            "data = YAML.safe_load(File.read(ARGV[0]), aliases: true); puts JSON.generate(data)",
            str(path),
        ],
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        raise ValueError(proc.stderr.strip() or f"Failed to parse YAML {path}")
    return json.loads(proc.stdout)


def check_specs(root: Path) -> dict[str, Any]:
    errors: list[str] = []
    docs02 = root / "docs" / "02-product-business-architecture.md"
    defined_reqs = extract_defined_reqs(docs02)
    if not defined_reqs:
        errors.append("Failed to parse any REQ-* definitions from docs/02-product-business-architecture.md.")

    # 1. Check JSON files under docs/specs and .agents/
    json_checked = 0
    for p in sorted(list((root / "docs" / "specs").rglob("*.json")) + list((root / ".agents").rglob("*.json"))):
        if any(part in IGNORED_DIRS for part in p.parts):
            continue
        json_checked += 1
        try:
            json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"{p.relative_to(root)}: invalid JSON ({exc})")

    # 2. Check YAML files under docs/specs/
    yaml_checked = 0
    for ext in ("*.yml", "*.yaml"):
        for p in sorted((root / "docs" / "specs").rglob(ext)):
            yaml_checked += 1
            try:
                ruby_load_yaml(p)
            except ValueError as exc:
                errors.append(f"{p.relative_to(root)}: invalid YAML ({exc})")

    # 2b. Validate R2 cross-spec invariants (engine-perf-matrix vs engine-build-config, hardware-tcb, r2-delivery-contract)
    errors.extend(check_r2_specs(root=root, load_yaml=ruby_load_yaml))

    # 3. Line limit <= 1000, zero Mermaid, text blocks <= 80 cols, REQ-* check across docs/
    md_files = iter_markdown_files(root)
    for md in md_files:
        rel = md.relative_to(root)
        text = md.read_text(encoding="utf-8")
        lines = text.splitlines()
        if len(lines) > 1000:
            errors.append(f"{rel}: {len(lines)} lines exceeds 1,000-line limit")

        in_text_block = False
        block_start = 0
        for lineno, line in enumerate(lines, 1):
            if re.match(r"^\s*```mermaid\b", line):
                errors.append(f"{rel}:{lineno}: forbidden `mermaid` diagram block (Entire renders it as source text)")
            elif re.match(r"^\s*```text\b", line):
                in_text_block = True
                block_start = lineno
            elif in_text_block and re.match(r"^\s*```\s*$", line):
                in_text_block = False
            elif in_text_block and len(line) > 80:
                errors.append(f"{rel}:{lineno} (text block L{block_start}): line length {len(line)} > 80 columns")

        if rel.parts[0] == "docs" or rel == Path("AGENTS.md") or rel.parts[0] == "agents":
            cleaned = strip_fenced_code(text)
            for lineno, line in enumerate(cleaned.splitlines(), 1):
                for req in re.findall(r"\b(REQ-[A-Z0-9-]+)\b", line):
                    if req in IGNORED_SYNTHETIC_REQS:
                        continue
                    if req not in defined_reqs:
                        errors.append(f"{rel}:{lineno}: undefined requirement ID `{req}` (not in docs/02 REQ table)")

    # 4. Run executable architecture contract behavioral checks (001-bdd, 003-bdd, 017a-bdd & 026c-bdd)
    tests_dir = root / ".agents" / "skills" / "verify-unpolar-architecture" / "tests"
    if os.environ.get("UNPOLAR_ARCH_IN_A1") != "1":
        env = dict(os.environ)
        env["UNPOLAR_ARCH_ROOT"] = str(root)
        env["UNPOLAR_ARCH_IN_A1"] = "1"
        for label, fname, target in (
            ("001-bdd contract", "test_r1_delivery_contract.py", "test_r1_delivery_contract.R1DeliveryContractSpecTests"),
            ("003-bdd freshness", "test_state_freshness_contract.py", "test_state_freshness_contract.StateFreshnessContractSpecTests"),
            ("017a-bdd device-lab", "test_device_lab_readiness.py", "test_device_lab_readiness.DeviceLabReadinessSpecTests"),
            ("026c-bdd state-window-and-starters", "test_r1_state_window_and_starters.py", "test_r1_state_window_and_starters.StateWindowAndStartersSpecTests"),
            ("r2-modularity-and-hardening", "test_r2_audit_hardening_and_modularity.py", "test_r2_audit_hardening_and_modularity"),
            ("independent-review-fallback", "test_run_independent_review.py", "test_run_independent_review"),
        ):
            test_file = tests_dir / fname
            if not test_file.exists():
                continue
            proc = subprocess.run(
                [sys.executable, "-m", "unittest", target],
                cwd=str(tests_dir),
                capture_output=True,
                text=True,
                env=env,
                check=False,
            )
            if proc.returncode != 0:
                errors.append(f"{label} tests failed:\n{(proc.stderr or proc.stdout).strip()}")

    return {
        "status": "ok" if not errors else "fail",
        "defined_reqs": len(defined_reqs),
        "json_checked": json_checked,
        "yaml_checked": yaml_checked,
        "md_checked": len(md_files),
        "errors": errors,
    }


def parse_tasks_dir(tasks_dir: Path) -> dict[str, dict[str, Any]]:
    tasks: dict[str, dict[str, Any]] = {}
    for p in sorted(tasks_dir.glob("*.md")):
        raw = p.read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n(.*)$", raw, flags=re.S)
        if not m:
            continue
        fm_raw = m.group(1)
        fm_lines = fm_raw.splitlines()
        fm: dict[str, Any] = {}
        deps: list[str] = []
        i = 0
        while i < len(fm_lines):
            line = fm_lines[i]
            if ":" in line and not line.lstrip().startswith("-"):
                k, v = line.split(":", 1)
                key = k.strip()
                val = v.strip()
                if key == "depends_on":
                    if val == "":
                        i += 1
                        while i < len(fm_lines) and re.match(r"^\s*-\s+", fm_lines[i]):
                            item = re.sub(r"^\s*-\s+", "", fm_lines[i]).strip().strip('"').strip("'")
                            if item:
                                deps.append(item)
                            i += 1
                        continue
                    raw_deps = val.strip("[]").strip()
                    if raw_deps:
                        deps = [d.strip().strip('"').strip("'") for d in raw_deps.split(",") if d.strip()]
                else:
                    fm[key] = val.strip('"').strip("'")
            i += 1
        tid = str(fm.get("id", p.stem))
        tasks[tid] = {
            **fm,
            "id": tid,
            "deps": deps,
            "path": p,
            "file": p.name,
            "body": m.group(2),
            "raw": raw,
        }
    return tasks


def check_dag(root: Path) -> dict[str, Any]:
    errors: list[str] = []
    tasks_dir = root / "docs" / "r1-delivery" / "tasks"
    readme_path = root / "docs" / "r1-delivery" / "README.md"
    tasks = parse_tasks_dir(tasks_dir)

    next_ticket_script = root / ".agents" / "skills" / "implement-next-r1-ticket" / "scripts" / "next_ticket.py"
    for rel_arg in ("R1", "R2", "R3", "OPT"):
        proc = subprocess.run(
            [sys.executable, str(next_ticket_script), "--root", str(root), "--release", rel_arg, "--check"],
            capture_output=True,
            text=True,
        )
        if proc.returncode != 0:
            errors.append(f"next_ticket.py --release {rel_arg} --check failed: {(proc.stderr or proc.stdout).strip()}")

    # Every mirrored R1/R2 card must map to a Linear project milestone (a new trail needs one).
    linear_plan_script = root / ".agents" / "skills" / "implement-next-r1-ticket" / "scripts" / "linear_plan.py"
    plan_proc = subprocess.run(
        [sys.executable, str(linear_plan_script), "--root", str(root)],
        capture_output=True,
        text=True,
    )
    if plan_proc.returncode != 0:
        errors.append(f"linear_plan.py failed (a card's trail may lack a Linear milestone): {(plan_proc.stderr or plan_proc.stdout).strip()[-400:]}")

    active_statuses = {"Planned", "Done", "Blocked", "STOP"}
    active = {
        k: v
        for k, v in tasks.items()
        if v.get("status") in active_statuses and v.get("release") in (None, "", "R1")
    }
    planned = {k: v for k, v in active.items() if v.get("status") == "Planned"}
    readme_text = readme_path.read_text(encoding="utf-8")
    ordered_section = readme_text
    if "## Ordered tasks" in ordered_section:
        ordered_section = ordered_section.split("## Ordered tasks", 1)[1]
    if "## Deferred to " in ordered_section:
        ordered_section = ordered_section.split("## Deferred to ", 1)[0]
    by_file = {v["file"]: k for k, v in tasks.items()}

    readme_active_order: list[str] = []
    pos: dict[str, int] = {}
    for m in re.finditer(r"\(tasks/([^)#]+)\)", ordered_section):
        tid = by_file.get(m.group(1))
        if tid and tid in active and tid not in pos:
            pos[tid] = len(readme_active_order)
            readme_active_order.append(tid)

    for tid in sorted(active):
        if tid not in pos:
            errors.append(f"Active `{active[tid].get('status')}` card `{tid}` missing from docs/r1-delivery/README.md")

    for tid in readme_active_order:
        for dep in active[tid]["deps"]:
            if dep not in active:
                errors.append(f"Active card `{tid}` depends on non-active task `{dep}`")
            elif pos.get(dep, 10**6) > pos[tid]:
                errors.append(f"README topological inversion: `{tid}` appears before prerequisite `{dep}`")

    for tid, tdata in sorted(planned.items()):
        bid = f"{tid}-bdd"
        if bid in tasks:
            brepo = tasks[bid].get("repository")
            prepo = tdata.get("repository")
            if brepo != prepo:
                errors.append(f"`{bid}` repository (`{brepo}`) disagrees with `{tid}` (`{prepo}`)")

    r2_dir = root / "docs" / "r2-delivery" / "tasks"
    r2_tasks = parse_tasks_dir(r2_dir) if r2_dir.is_dir() else {}

    opt_dir = root / "docs" / "optimization-delivery" / "tasks"
    opt_tasks = parse_tasks_dir(opt_dir) if opt_dir.is_dir() else {}

    all_card_ids = set(tasks) | set(r2_tasks) | set(opt_tasks)

    # Every R1 card (including Deferred/Merged/Withdrawn) must reference existing card IDs.
    for tid, tdata in sorted(tasks.items()):
        for dep in tdata["deps"]:
            if dep not in all_card_ids:
                errors.append(
                    f"R1 card `{tid}` ({tdata.get('status')}) depends on unknown task `{dep}`"
                )

    if r2_tasks:
        r2_state: dict[str, str] = {}

        def r2_dfs(node: str, stack: list[str]) -> None:
            r2_state[node] = "visiting"
            for dep in r2_tasks[node]["deps"]:
                if dep in r2_tasks:
                    if r2_state.get(dep) == "visiting":
                        cycle = " -> ".join(stack[stack.index(dep) :] + [dep])
                        errors.append(f"R2 DAG cycle detected: {cycle}")
                    elif dep not in r2_state:
                        r2_dfs(dep, stack + [dep])
                elif dep not in all_card_ids:
                    errors.append(f"R2 card `{node}` depends on unknown task `{dep}`")
            r2_state[node] = "visited"

        for r2id in sorted(r2_tasks):
            if r2id not in r2_state:
                r2_dfs(r2id, [r2id])

        # ADR-0101 invariant: no R2 research card may transitively depend on any R3 card.
        r2_research_cards = {
            cid: cdata
            for cid, cdata in {**r2_tasks, **opt_tasks}.items()
            if cdata.get("status") != "Withdrawn" and cdata.get("release") == "R2"
        }
        r3_card_ids = {
            cid
            for cid, cdata in {**tasks, **r2_tasks, **opt_tasks}.items()
            if cdata.get("status") != "Withdrawn" and cdata.get("release") == "R3"
        }
        for r2_id in sorted(r2_research_cards):
            seen_deps: set[str] = set()
            frontier = list(r2_research_cards[r2_id]["deps"])
            while frontier:
                cur = frontier.pop()
                if cur in seen_deps:
                    continue
                seen_deps.add(cur)
                if cur in r3_card_ids:
                    errors.append(
                        f"R2 research card `{r2_id}` transitively depends on R3 card `{cur}` (violates ADR-0101)"
                    )
                    break
                if cur in r2_tasks:
                    frontier.extend(r2_tasks[cur]["deps"])
                elif cur in opt_tasks:
                    frontier.extend(opt_tasks[cur]["deps"])

        errors.extend(check_r2_dag_and_readme(root=root, r1_tasks=tasks, r2_tasks=r2_tasks, opt_tasks=opt_tasks))

    if opt_tasks:
        opt_state: dict[str, str] = {}

        def opt_dfs(node: str, stack: list[str]) -> None:
            opt_state[node] = "visiting"
            for dep in opt_tasks[node]["deps"]:
                if dep in opt_tasks:
                    if opt_state.get(dep) == "visiting":
                        cycle = " -> ".join(stack[stack.index(dep) :] + [dep])
                        errors.append(f"Optimization DAG cycle detected: {cycle}")
                    elif dep not in opt_state:
                        opt_dfs(dep, stack + [dep])
                elif dep in tasks:
                    if tasks[dep].get("status") not in active_statuses:
                        errors.append(f"Optimization card `{node}` depends on non-active R1 card `{dep}`")
                elif dep in r2_tasks:
                    if r2_tasks[dep].get("status") == "Withdrawn":
                        errors.append(f"Optimization card `{node}` depends on withdrawn R2 card `{dep}`")
                else:
                    errors.append(f"Optimization card `{node}` depends on unknown task `{dep}`")
            opt_state[node] = "visited"

        for oid in sorted(opt_tasks):
            if opt_tasks[oid].get("status") == "Withdrawn":
                continue
            if oid not in opt_state:
                opt_dfs(oid, [oid])

    # Unified cross-directory cycle check across all non-Withdrawn/non-Merged cards (including Deferred).
    combined_cards = {
        cid: cdata
        for cid, cdata in {**tasks, **r2_tasks, **opt_tasks}.items()
        if cdata.get("status") not in {"Withdrawn", "Merged"}
    }
    comb_state: dict[str, str] = {}

    def comb_dfs(node: str, stack: list[str]) -> None:
        comb_state[node] = "visiting"
        for dep in combined_cards[node]["deps"]:
            if dep not in combined_cards:
                continue
            if comb_state.get(dep) == "visiting":
                cycle = " -> ".join(stack[stack.index(dep) :] + [dep])
                errors.append(f"Cross-backlog DAG cycle detected: {cycle}")
            elif dep not in comb_state:
                comb_dfs(dep, stack + [dep])
        comb_state[node] = "visited"

    for cid in sorted(combined_cards):
        if cid not in comb_state:
            comb_dfs(cid, [cid])

    return {
        "status": "ok" if not errors else "fail",
        "planned_count": len(planned),
        "total_cards": len(tasks),
        "r2_cards": len(r2_tasks),
        "errors": errors,
    }


def _resolve_budget_citation(root: Path, cites: Any, *, allow_adr_0057: bool = False) -> str | None:
    if not isinstance(cites, str) or not cites.strip():
        return "missing or empty citation"
    rel = cites.strip()
    local_rel = "docs/" + rel[len("docs/architecture/") :] if rel.startswith("docs/architecture/") else rel
    resolved = (root / local_rel).resolve()
    meas_dir = (root / "docs" / "measurements").resolve()
    if resolved.is_relative_to(meas_dir):
        return None if resolved.is_file() else f"citation `{rel}` does not exist at `{local_rel}`"
    adr_0057 = (root / "docs" / "adr" / "0057-five-seconds-per-post.md").resolve()
    if allow_adr_0057 and resolved == adr_0057:
        return None if resolved.is_file() else f"citation `{rel}` does not exist at `{local_rel}`"
    return f"citation `{rel}` must resolve under `docs/measurements/`"


def _check_budget_citations(root: Path, budgets: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if top_err := _resolve_budget_citation(root, budgets.get("measurement")):
        errors.append(f"docs/specs/budgets.example.yaml: top-level `measurement` {top_err}")
    cap_prof = budgets.get("capture_profile") or {}
    for req_key in ("storage_char_limit", "item_text_byte_cap"):
        if req_key not in cap_prof:
            errors.append(f"docs/specs/budgets.example.yaml: missing required `capture_profile.{req_key}` (ADR-0067 / 026c)")
    for key, entry in cap_prof.items():
        if key == "version":
            continue
        if not isinstance(entry, dict) or not isinstance(entry.get("value"), int) or isinstance(entry.get("value"), bool):
            errors.append(f"docs/specs/budgets.example.yaml: `capture_profile.{key}` must be a cited integer `{{value, cites}}` (ADR-0067 / 026c)")
            continue
        if err := _resolve_budget_citation(root, entry.get("cites")):
            errors.append(f"docs/specs/budgets.example.yaml: `capture_profile.{key}` {err}")
    dec_rt = budgets.get("decision_runtime") or {}
    lat = dec_rt.get("item_latency_p95_max_ms")
    lat_val = lat.get("value") if isinstance(lat, dict) else None
    if not isinstance(lat_val, int) or isinstance(lat_val, bool) or _resolve_budget_citation(root, lat.get("cites"), allow_adr_0057=True):
        errors.append("docs/specs/budgets.example.yaml: `decision_runtime.item_latency_p95_max_ms` must cite ADR-0057 or a measurement record")
    for key, entry in dec_rt.items():
        if key == "item_latency_p95_max_ms":
            continue
        if isinstance(entry, (int, float)) and not isinstance(entry, bool):
            errors.append(f"docs/specs/budgets.example.yaml: `decision_runtime.{key}` is an uncited number")
        elif isinstance(entry, dict) and entry.get("value") is not None and (err := _resolve_budget_citation(root, entry.get("cites"))):
            errors.append(f"docs/specs/budgets.example.yaml: `decision_runtime.{key}` {err}")
    feas_cites = (dec_rt.get("feasibility") or {}).get("cites") or []
    if not feas_cites:
        errors.append("docs/specs/budgets.example.yaml: `decision_runtime.feasibility.cites` must list measurement records")
    for cite in feas_cites:
        if err := _resolve_budget_citation(root, cite):
            errors.append(f"docs/specs/budgets.example.yaml: `decision_runtime.feasibility` {err}")
    return errors


def _check_budgets_and_schema_walls(root: Path) -> list[str]:
    errors: list[str] = []
    budgets_path = root / "docs" / "specs" / "budgets.example.yaml"
    schema_path = root / "docs" / "specs" / "secure-delivery.schema.json"
    if not (budgets_path.exists() and schema_path.exists()):
        return errors

    budgets = ruby_load_yaml(budgets_path)
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    budgets_str = json.dumps(budgets)
    schema_str = json.dumps(schema)

    if "storage_token_limit" in budgets_str or "storage_token_limit" in schema_str:
        errors.append("budgets/schema: retains R2-only `storage_token_limit` leak")
    errors.extend(_check_budget_citations(root, budgets))

    if "redaction_p95_ms_per_item" in budgets_str:
        errors.append("docs/specs/budgets.example.yaml: no release redacts on the device, so `redaction_p95_ms_per_item` must not exist (ADR-0081)")

    cap_prof = budgets.get("capture_profile") or {}
    bounds = {
        k: cap_prof[k]["value"]
        for k in ("storage_char_limit", "item_text_byte_cap")
        if isinstance(cap_prof.get(k), dict) and isinstance(cap_prof[k].get("value"), int) and not isinstance(cap_prof[k].get("value"), bool)
    }
    docs09 = root / "docs" / "09-data-architecture.md"
    if docs09.exists() and bounds:
        d09_txt = docs09.read_text(encoding="utf-8")
        cap_sec = d09_txt.split("## State window", 1)[1].split("\n## ", 1)[0] if "## State window" in d09_txt else ""
        for key, val in bounds.items():
            m = re.search(rf"\b{re.escape(key)}:\s*(\d+)\b", cap_sec)
            if not m or int(m.group(1)) != val:
                errors.append(f"docs/09-data-architecture.md#capture-window: `{key}` ({m.group(1) if m else 'missing'}) disagrees with budgets.example.yaml ({val})")

    if "dataset" in schema.get("$defs", {}):
        errors.append("docs/specs/secure-delivery.schema.json: no release exports a dataset, so `$defs.dataset` must not exist (ADR-0081)")

    f_lim = budgets.get("filter_limits") or {}
    if f_lim.get("questions_max_ios") != 3 or f_lim.get("questions_max_macos") != 9:
        errors.append("docs/specs/budgets.example.yaml: `filter_limits.questions_max_ios`/`questions_max_macos` must equal 3/9 (ADR-0066)")
    if "storage_window_tokens" in schema_str or "storage_tokenizer_sha256" in schema_str:
        errors.append("docs/specs/secure-delivery.schema.json: retains retired `storage_window_tokens`/`storage_tokenizer_sha256`")
    q_max = schema.get("$defs", {}).get("filterDefinition", {}).get("properties", {}).get("questions", {}).get("maxItems")
    if q_max != 9:
        errors.append(f"docs/specs/secure-delivery.schema.json: `questions.maxItems` is {q_max!r}, expected 9 (ADR-0066)")
    return errors


def check_r1_walls(root: Path) -> dict[str, Any]:
    errors: list[str] = []
    tasks = parse_tasks_dir(root / "docs" / "r1-delivery" / "tasks")
    active_statuses = {"Planned", "Done", "Blocked", "STOP"}
    planned = {
        k: v
        for k, v in tasks.items()
        if v.get("status") in active_statuses and v.get("release") in (None, "", "R1")
    }
    active_bdd = {f"{k}-bdd": tasks[f"{k}-bdd"] for k in planned if f"{k}-bdd" in tasks}

    # 1. R1 spec examples must not treat R2/Premium-only gates as active R1 checks
    for rel_spec in (
        "docs/specs/release.example.yml",
        "docs/specs/ci.example.yml",
        "docs/specs/sites-ci.example.yml",
        "docs/specs/nightly.example.yml",
    ):
        spec_path = root / rel_spec
        if spec_path.exists():
            data = ruby_load_yaml(spec_path)
            serialized = json.dumps(data)
            for gate in sorted(R1_RETIRED_SPEC_GATES):
                if re.search(rf"\b{re.escape(gate)}\b", serialized):
                    errors.append(f"{rel_spec}: retired or R2-only gate `{gate}` appears in active R1 spec example")

    # 1b. Runner sanity for GitHub Actions workflow spec examples
    ci_path = root / "docs" / "specs" / "ci.example.yml"
    if ci_path.exists():
        ci_data = ruby_load_yaml(ci_path)
        portable_job = (ci_data.get("jobs") or {}).get("repo-checks-portable") or {}
        if re.search(r"\bMODEL-0[14]\b", str(portable_job.get("name", ""))):
            errors.append("docs/specs/ci.example.yml: `repo-checks-portable` (ubuntu-latest) must not claim macOS `MODEL-01`/`MODEL-04`")
    nightly_path = root / "docs" / "specs" / "nightly.example.yml"
    if nightly_path.exists():
        nightly_data = ruby_load_yaml(nightly_path)
        for jid, job in (nightly_data.get("jobs") or {}).items():
            runs_on = job.get("runs-on")
            steps_txt = json.dumps(job.get("steps") or [])
            if "LANG=swift" in steps_txt and runs_on == "ubuntu-latest":
                errors.append(f"docs/specs/nightly.example.yml: Swift job `{jid}` cannot run on ubuntu-latest")

    # 2. budgets.example.yaml, docs/09 capture window & secure-delivery.schema.json alignment (ADR-0066, ADR-0067, 026c)
    errors.extend(_check_budgets_and_schema_walls(root))

    # 3. modules.example.yaml disjoint path ownership
    modules_path = root / "docs" / "specs" / "modules.example.yaml"
    if modules_path.exists():
        modules_data = ruby_load_yaml(modules_path)
        all_paths: list[tuple[str, str]] = []
        for mod in modules_data.get("modules", []):
            mid = mod.get("id", "<unknown>")
            mod_paths = list(mod.get("paths", []))
            if isinstance(mod.get("path"), str):
                mod_paths.append(mod["path"])
            for p in mod_paths:
                all_paths.append((mid, p.rstrip("/") + "/"))
        for i, (m1, p1) in enumerate(all_paths):
            for m2, p2 in all_paths[i + 1 :]:
                if p1.startswith(p2) or p2.startswith(p1):
                    errors.append(f"docs/specs/modules.example.yaml: overlapping module paths `{m1}:{p1}` and `{m2}:{p2}`")

    # 4. Active cards & inline -bdd specs: no withdrawn runners/archival/folded-sites instructions
    negation_re = re.compile(r"\b(?:never|do not|don't|not|no|without|zero|forbid|forbidden|absence|reject)\b", re.I)
    for tid, tdata in sorted({**planned, **active_bdd}.items()):
        rel = tdata["path"].relative_to(root)
        text = tdata["raw"]
        for pat, desc in WITHDRAWN_ACTIVE_TASK_PATTERNS:
            for m in pat.finditer(text):
                raw_prefix = text[max(0, m.start() - 60) : m.start()]
                sentence_prefix = re.split(r"(?:[.;!?]|\n\s*\n)", raw_prefix)[-1]
                if negation_re.search(re.sub(r"\s+", " ", sentence_prefix)):
                    continue
                errors.append(f"{rel} ({tid}): {desc}")
                break

    # 4b. ADR-0068 & ADR-0070: github.com/bajor/unpolar-sites active in R1 (X & Instagram only),
    # all active non-migration cards live on github.com/bajor/* with zero Buildkite or *-releases mirrors
    for sites_tid in ("036a", "036b", "036d", "036e", "036f", "036g", "045"):
        if sites_tid not in planned:
            errors.append(f"docs/r1-delivery/tasks/: R1 sites card `{sites_tid}` must be active (`Planned`), not Deferred/missing (ADR-0068)")
        elif planned[sites_tid].get("repository") != "github.com/bajor/unpolar-sites":
            errors.append(f"{planned[sites_tid]['path'].relative_to(root)} ({sites_tid}): expected `repository: github.com/bajor/unpolar-sites` (ADR-0068, ADR-0070)")
    for r1_sites_tid in ("080", "080a", "081", "082", "082a"):
        if r1_sites_tid not in planned:
            errors.append(f"docs/r1-delivery/tasks/: R1 imported-sites card `{r1_sites_tid}` must be active (`Planned` or `Done`), not Deferred/missing (ADR-0098)")

    # ADR-0070: active non-migration Planned cards must use GitHub hosting and GitHub Actions (no Buildkite / et/unpolar / *-releases)
    adr0070_forbidden = [
        (re.compile(r"\bbuildkite\b", re.I), "references retired Buildkite (violates ADR-0070)"),
        (re.compile(r"\bet/unpolar/"), "references retired `et/unpolar/` git origin (violates ADR-0070)"),
        (re.compile(r"\bunpolar-(?:inference|site|sites)-releases\b"), "references retired `*-releases` mirror repo (violates ADR-0070)"),
    ]
    migration_ids = {"M01", "M02", "M03", "M04", "M05", "M06"}
    for tid, tdata in sorted({**planned, **active_bdd}.items()):
        base_tid = tid[:-4] if tid.endswith("-bdd") else tid
        if tdata.get("status") == "Done" or base_tid in migration_ids:
            continue
        rel = tdata["path"].relative_to(root)
        repo_val = str(tdata.get("repository", ""))
        if repo_val and not repo_val.startswith("github.com/bajor/"):
            errors.append(f"{rel} ({tid}): repository `{repo_val}` must live under `github.com/bajor/` (ADR-0070)")
        text = tdata["raw"]
        for pat, desc in adr0070_forbidden:
            for m in pat.finditer(text):
                raw_prefix = text[max(0, m.start() - 60) : m.start()]
                sentence_prefix = re.split(r"(?:[.;!?]|\n\s*\n)", raw_prefix)[-1]
                if negation_re.search(re.sub(r"\s+", " ", sentence_prefix)):
                    continue
                errors.append(f"{rel} ({tid}): {desc}")
                break

    for spec_rel in ("docs/specs/modules.example.yaml", "docs/specs/ci.example.yml", "docs/specs/sites-ci.example.yml"):
        sp = root / spec_rel
        if sp.exists():
            sp_txt = sp.read_text(encoding="utf-8")
            if "features/content-filtering/sites" in sp_txt:
                errors.append(f"{spec_rel}: retains retired `features/content-filtering/sites/` path (violates ADR-0068)")
            if re.search(r"\bbuildkite\b", sp_txt, re.I):
                errors.append(f"{spec_rel}: retains retired Buildkite reference (violates ADR-0070)")

    skill_next_path = root / ".agents/skills/implement-next-r1-ticket/SKILL.md"
    if skill_next_path.exists():
        sk_txt = skill_next_path.read_text(encoding="utf-8")
        for req_repo in (
            "github.com/bajor/unpolar-sites",
            "github.com/bajor/unpolar-website",
            "github.com/bajor/github-workflows",
        ):
            if req_repo not in sk_txt:
                errors.append(f".agents/skills/implement-next-r1-ticket/SKILL.md: missing `{req_repo}` entry (ADR-0070)")

    # 5. Active docs/r1-delivery/, AGENTS.md, agents/**, and docs/20-enforcement.md walls
    for md_rel in [
        "AGENTS.md",
        ".agents/skills/implement-next-r1-ticket/SKILL.md",
        "docs/r1-delivery/README.md",
        "docs/r1-delivery/HANDOFF.md",
    ]:
        p = root / md_rel
        if p.exists():
            txt = p.read_text(encoding="utf-8")
            if "#scenario-rules" in txt or "#when-a-scenario-fails" in txt:
                errors.append(f"{md_rel}: links to renamed bdd-follow-ups anchor")

    wall_targets = [root / "docs" / "20-enforcement.md"] + sorted((root / "agents").rglob("*.md"))
    for p in wall_targets:
        if not p.exists():
            continue
        rel = p.relative_to(root)
        txt = p.read_text(encoding="utf-8")
        if re.search(r"\bmake\s+check-scenarios\b", txt):
            errors.append(f"{rel}: references retired `make check-scenarios` command")
        if re.search(r"\btethered over USB\b", txt, re.I):
            errors.append(f"{rel}: requires USB-only tethering (violates ADR-0065 USB or LAN)")
        if rel.parts[0] == "agents":
            if ("(Deferred to R2 by ADR-0064)" in txt or "> **Deferred to R2" in txt) and rel == Path("agents/unpolar-sites/AGENTS.md"):
                errors.append(f"{rel}: still marked Deferred to R2 (violates ADR-0068)")
            if "features/content-filtering/sites" in txt and rel in {
                Path("agents/unpolar/AGENTS.md"),
                Path("agents/unpolar-sites/AGENTS.md"),
            }:
                for m in re.finditer(r"features/content-filtering/sites", txt):
                    raw_prefix = txt[max(0, m.start() - 60) : m.start()]
                    sentence_prefix = re.split(r"(?:[.;!?]|\n\s*\n)", raw_prefix)[-1]
                    if not negation_re.search(re.sub(r"\s+", " ", sentence_prefix)):
                        errors.append(f"{rel}: references non-negated `features/content-filtering/sites` (violates ADR-0068)")
                        break
            if "verify_performance_sync.py" in txt and "--branch-safe" not in txt:
                errors.append(
                    f"{rel}: references `verify_performance_sync.py` without `--branch-safe` feature-branch rule"
                )
            if "perf/fixtures/pages/feed-v1.html" in txt:
                errors.append(
                    f"{rel}: references retired single fixture `perf/fixtures/pages/feed-v1.html` (ADR-0062)"
                )
            if "UIDevice.batteryLevel" in txt:
                errors.append(
                    f"{rel}: references unviable 2,100 s `UIDevice.batteryLevel` run on mobile (section 29.7)"
                )

    machine_path_re = re.compile(r"(?:/Users/|/home/|/Volumes/)[^\s`'\")]+")
    machine_scan_roots = [
        root / "AGENTS.md",
        root / "docs" / "r1-delivery" / "HANDOFF.md",
        root / "docs" / "r1-delivery" / "README.md",
        root / "docs" / "r1-delivery" / "agent-protocol.md",
        root / "docs" / "r2-delivery" / "HANDOFF.md",
        root / "docs" / "r2-delivery" / "README.md",
    ] + sorted((root / "docs" / "r1-delivery" / "tasks").glob("*.md")) + sorted((root / "docs" / "r2-delivery" / "tasks").glob("*.md")) + sorted((root / "agents").rglob("*.md"))
    for p in machine_scan_roots:
        if not p.exists():
            continue
        rel = p.relative_to(root)
        txt = p.read_text(encoding="utf-8")
        for m in machine_path_re.finditer(txt):
            hit = m.group(0)
            if "<name>" in hit:
                continue
            errors.append(f"{rel}: raw local machine path `{hit}` must not appear in shared task/agent docs")

    # 6. Every R1-applicable REQ from docs/02 must appear in at least one active card or inline -bdd spec
    defined_reqs = extract_defined_reqs(root / "docs" / "02-product-business-architecture.md")
    r1_reqs = sorted(defined_reqs - R2_ONLY_REQS)
    corpus = "\n".join(t["raw"] for t in {**planned, **active_bdd}.values())
    missing_reqs = [req for req in r1_reqs if not re.search(rf"\b{re.escape(req)}\b", corpus)]
    for req in missing_reqs:
        errors.append(f"R1 requirement `{req}` has zero active card / inline -bdd coverage in docs/r1-delivery/tasks/")

    return {
        "status": "ok" if not errors else "fail",
        "r1_reqs_checked": len(r1_reqs),
        "active_cards_checked": len(planned),
        "active_bdd_checked": len(active_bdd),
        "errors": errors,
    }


def write_evidence(evidence_dir: Path, results: dict[str, Any]) -> None:
    evidence_dir.mkdir(parents=True, exist_ok=True)
    (evidence_dir / "report.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    lines = [
        "# verify-unpolar-architecture Report",
        "",
        f"- **Generated (UTC):** `{results['generated_at_utc']}`",
        f"- **Repository root:** `{results['root']}`",
        f"- **Overall status:** `{results['overall_status']}`",
        "",
        "| Check | Status | Errors |",
        "|---|---|---|",
    ]
    for name, payload in results["checks"].items():
        lines.append(f"| `{name}` | `{payload['status']}` | `{len(payload['errors'])}` |")
    if results["total_errors"] > 0:
        lines.append("")
        lines.append("## Errors")
        lines.append("")
        for name, payload in results["checks"].items():
            for err in payload["errors"]:
                lines.append(f"- **[{name}]** {err}")
    (evidence_dir / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "command",
        choices=["doctor", "links", "specs", "dag", "r1-walls", "all"],
        help="Verification check suite to execute.",
    )
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[4], help="Repository root.")
    parser.add_argument("--json", action="store_true", help="Emit structured JSON report to stdout.")
    parser.add_argument("--evidence-dir", type=Path, help="Optional directory to write report.json and summary.md.")
    args = parser.parse_args()

    root = args.root.resolve()
    runners = {"doctor": check_doctor, "links": check_links, "specs": check_specs, "dag": check_dag, "r1-walls": check_r1_walls}
    selected = list(runners.keys()) if args.command == "all" else [args.command]
    checks_out = {name: runners[name](root) for name in selected}
    total_errors = sum(len(res["errors"]) for res in checks_out.values())
    report = {
        "generated_at_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "root": str(root),
        "command": args.command,
        "overall_status": "pass" if total_errors == 0 else "fail",
        "total_errors": total_errors,
        "checks": checks_out,
    }
    if args.evidence_dir:
        write_evidence(args.evidence_dir.resolve(), report)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        for name, payload in checks_out.items():
            print(f"[{name}] {payload['status'].upper()} (errors={len(payload['errors'])})")
            for err in payload["errors"]:
                print(f"  ERROR: {err}", file=sys.stderr)
        print(f"Overall: {report['overall_status'].upper()} (total_errors={total_errors})")
    return 0 if total_errors == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
