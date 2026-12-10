#!/usr/bin/env python3
"""Select and validate the next R1 delivery ticket from unpolar-architecture."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any


DEFAULT_ROOT = Path(__file__).resolve().parents[4]


def resolve_paths(root: Path) -> tuple[Path, Path, Path, Path]:
    return (
        root,
        root / "docs" / "r1-delivery" / "tasks",
        root / "docs" / "r1-delivery" / "README.md",
        root / "docs" / "r1-delivery" / "HANDOFF.md",
    )

UNBLOCKING_STATUSES = {"Done"}
ACTIVE_STATUSES = {"Planned", "Done", "Blocked"}


def parse_scalar(raw: str) -> Any:
    val = raw.strip()
    if not val:
        return ""
    if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
        return val[1:-1]
    if val in {"null", "~"}:
        return None
    if val == "true":
        return True
    if val == "false":
        return False
    if val.startswith("[") and val.endswith("]"):
        inner = val[1:-1].strip()
        if not inner:
            return []
        return [parse_scalar(part) for part in inner.split(",") if part.strip()]
    return val


def parse_yaml_block(text: str) -> dict[str, Any]:
    data: dict[str, Any] = {}
    current_list_key: str | None = None
    for raw_line in text.splitlines():
        line = raw_line.rstrip()
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped.startswith("- ") and current_list_key is not None:
            item = parse_scalar(stripped[2:])
            data.setdefault(current_list_key, []).append(item)
            continue
        current_list_key = None
        if ":" in stripped:
            key, rest = stripped.split(":", 1)
            key = key.strip()
            rest = rest.strip()
            if not rest:
                data[key] = []
                current_list_key = key
            else:
                data[key] = parse_scalar(rest)
    return data


def load_tasks(root: Path, tasks_dir: Path) -> dict[str, dict[str, Any]]:
    tasks: dict[str, dict[str, Any]] = {}
    for path in sorted(tasks_dir.glob("*.md")):
        content = path.read_text(encoding="utf-8")
        m = re.match(r"^---\n(.*?)\n---\n(.*)$", content, flags=re.S)
        if not m:
            raise ValueError(f"Missing YAML frontmatter in {path}")
        fm = parse_yaml_block(m.group(1))
        task_id = str(fm.get("id", "")).strip()
        if not task_id:
            raise ValueError(f"Missing 'id' in frontmatter of {path}")
        title_match = re.search(r"^#\s+(.+)$", m.group(2), flags=re.M)
        title = title_match.group(1).strip() if title_match else path.stem
        deps = fm.get("depends_on") or []
        if isinstance(deps, str):
            deps = [deps] if deps else []
        tasks[task_id] = {
            **fm,
            "id": task_id,
            "depends_on": [str(d) for d in deps],
            "title": title,
            "file": str(path.relative_to(root)),
            "basename": path.name,
        }
    return tasks


def load_readme_order(readme_path: Path, tasks: dict[str, dict[str, Any]]) -> list[str]:
    text = readme_path.read_text(encoding="utf-8")
    if "## Ordered tasks" in text:
        text = text.split("## Ordered tasks", 1)[1]
    if "## Deferred until after the talk" in text:
        text = text.split("## Deferred until after the talk", 1)[0]
    by_basename = {t["basename"]: tid for tid, t in tasks.items()}
    order: list[str] = []
    seen: set[str] = set()
    for match in re.finditer(r"^\s*-\s+\[[^\]]+\]\(tasks/([^)#]+)\)", text, flags=re.M):
        basename = match.group(1)
        tid = by_basename.get(basename)
        if tid and tid not in seen and tasks[tid].get("status") in ACTIVE_STATUSES:
            seen.add(tid)
            order.append(tid)
    return order


def load_handoff(handoff_path: Path) -> dict[str, Any]:
    if not handoff_path.exists():
        return {"present": False, "state": "idle", "active_task": None}
    text = handoff_path.read_text(encoding="utf-8")
    m = re.search(r"<!--\s*handoff-state\n(.*?)\n-->", text, flags=re.S)
    if not m:
        return {"present": True, "state": "idle", "active_task": None}
    parsed = parse_yaml_block(m.group(1))
    parsed["present"] = True
    return parsed


def validate_dag(tasks: dict[str, dict[str, Any]], readme_order: list[str]) -> list[str]:
    errors: list[str] = []
    readme_set = set(readme_order)
    for tid, task in tasks.items():
        status = task.get("status")
        if status in ACTIVE_STATUSES and tid not in readme_set:
            errors.append(f"Active card {tid} ({status}) missing from README.md")
        if status not in ACTIVE_STATUSES:
            # Deferred/Withdrawn/Merged cards may point to cross-release R2 tasks (e.g. P2-01-bdd)
            # or retain historical links outside the active R1 subgraph.
            continue
        for dep in task["depends_on"]:
            if dep not in tasks:
                errors.append(f"Active card {tid} depends on unknown task {dep!r}")
                continue
            dep_status = tasks[dep].get("status")
            if status == "Planned" and dep_status not in ACTIVE_STATUSES:
                errors.append(f"Planned card {tid} depends on {dep} whose status is {dep_status!r}")

    state: dict[str, str] = {}

    def dfs(node: str, stack: list[str]) -> None:
        state[node] = "visiting"
        for dep in tasks[node]["depends_on"]:
            if dep not in tasks:
                continue
            if tasks[dep].get("status") not in ACTIVE_STATUSES:
                continue
            if state.get(dep) == "visiting":
                cycle = " -> ".join(stack[stack.index(dep) :] + [dep])
                errors.append(f"Cycle detected: {cycle}")
            elif dep not in state:
                dfs(dep, stack + [dep])
        state[node] = "visited"

    order_pos = {tid: idx for idx, tid in enumerate(readme_order)}
    for tid, task in sorted(tasks.items()):
        if task.get("status") not in ACTIVE_STATUSES or tid not in order_pos:
            continue
        for dep in task["depends_on"]:
            if dep in order_pos and order_pos[dep] >= order_pos[tid]:
                errors.append(
                    f"Topological inversion in README.md: {tid} (pos {order_pos[tid]}) depends on {dep} (pos {order_pos[dep]})"
                )

    for tid, task in sorted(tasks.items()):
        if task.get("status") in ACTIVE_STATUSES and tid not in state:
            dfs(tid, [tid])
    return errors


def validate_handoff_and_done(handoff: dict[str, Any], tasks: dict[str, dict[str, Any]]) -> list[str]:
    errors: list[str] = []
    if not handoff.get("present"):
        errors.append("HANDOFF.md is missing")
        return errors
    state = str(handoff.get("state", "")).strip()
    if state not in {"idle", "in_progress", "blocked"}:
        errors.append(f"HANDOFF.md has invalid state {state!r}")
    active_task = handoff.get("active_task")
    if state in {"in_progress", "blocked"}:
        if not active_task or str(active_task) not in tasks:
            errors.append(f"HANDOFF.md state {state!r} names unknown or missing active_task {active_task!r}")
        else:
            active_card = tasks[str(active_task)]
            if active_card.get("status") == "Done":
                errors.append(
                    f"HANDOFF.md state is {state!r} for active_task {active_task}, which already has status 'Done'"
                )
    elif active_task is not None:
        errors.append(f"HANDOFF.md state is 'idle' but active_task is {active_task!r} (expected null)")

    for tid, task in sorted(tasks.items()):
        if task.get("status") != "Done":
            continue
        for dep in task["depends_on"]:
            if tasks.get(dep, {}).get("status") != "Done":
                errors.append(f"Done card {tid} has non-Done prerequisite {dep!r}")
        for field in ("completed_at", "completed_commit", "completed_ref"):
            val = task.get(field)
            if not val or not str(val).strip():
                errors.append(f"Done card {tid} is missing required metadata `{field}`")
    return errors


def attach_bdd(task: dict[str, Any], tasks: dict[str, dict[str, Any]]) -> dict[str, Any]:
    bdd_id = f"{task['id']}-bdd"
    bdd = tasks.get(bdd_id)
    out = dict(task)
    out["bdd_file"] = bdd["file"] if bdd else None
    out["bdd_status"] = bdd.get("status") if bdd else None
    out["owner_gate"] = bool(task.get("owner_gate", False))
    out["unmet_dependencies"] = [
        d for d in task["depends_on"] if tasks.get(d, {}).get("status") not in UNBLOCKING_STATUSES
    ]
    return out


def compute_critical_depths(tasks: dict[str, dict[str, Any]]) -> dict[str, int]:
    """Longest remaining path length (in Planned nodes) from each Planned node to a leaf."""
    planned_ids = {tid for tid, t in tasks.items() if t.get("status") == "Planned"}
    children: dict[str, list[str]] = {tid: [] for tid in planned_ids}
    for tid in planned_ids:
        for dep in tasks[tid]["depends_on"]:
            if dep in planned_ids:
                children[dep].append(tid)
    memo: dict[str, int] = {}

    def depth(tid: str) -> int:
        if tid in memo:
            return memo[tid]
        memo[tid] = 1 + max((depth(ch) for ch in children.get(tid, [])), default=0)
        return memo[tid]

    return {tid: depth(tid) for tid in planned_ids}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT, help="Architecture repository root path.")
    parser.add_argument("--json", action="store_true", help="Print JSON output.")
    parser.add_argument("--check", action="store_true", help="Validate R1 DAG invariants and exit non-zero on error.")
    parser.add_argument("--group", help="Filter ready tickets by trail group letter (e.g. P, I, A).")
    parser.add_argument("--id", dest="task_id", help="Inspect a specific task ID.")
    parser.add_argument(
        "--critical-path",
        action="store_true",
        help="Sort ready tickets by longest remaining path to a leaf before README order.",
    )
    args = parser.parse_args()

    root, tasks_dir, readme_path, handoff_path = resolve_paths(args.root.resolve())
    tasks = load_tasks(root, tasks_dir)
    readme_order = load_readme_order(readme_path, tasks)
    handoff = load_handoff(handoff_path)
    errors = validate_dag(tasks, readme_order)
    errors.extend(validate_handoff_and_done(handoff, tasks))

    if args.check:
        if errors:
            for err in errors:
                print(f"ERROR: {err}", file=sys.stderr)
            return 1
        counts = {}
        for t in tasks.values():
            s = str(t.get("status", "unknown"))
            counts[s] = counts.get(s, 0) + 1
        print(f"OK: {len(tasks)} cards validated, 0 errors ({counts})")
        return 0

    order_index = {tid: idx for idx, tid in enumerate(readme_order)}
    counts: dict[str, int] = {}
    for t in tasks.values():
        s = str(t.get("status", "unknown"))
        counts[s] = counts.get(s, 0) + 1

    ready: list[dict[str, Any]] = []
    for tid, task in tasks.items():
        if task.get("status") != "Planned":
            continue
        if args.group and str(task.get("trail", "")).upper() != args.group.upper():
            continue
        enriched = attach_bdd(task, tasks)
        if not enriched["unmet_dependencies"]:
            ready.append(enriched)

    if args.critical_path:
        depths = compute_critical_depths(tasks)
        ready.sort(key=lambda t: (-depths.get(t["id"], 0), order_index.get(t["id"], 10**6), t["id"]))
    else:
        ready.sort(key=lambda t: (order_index.get(t["id"], 10**6), t["id"]))

    recommended: dict[str, Any] | None = None
    selection_reason = "longest_critical_path_ready" if args.critical_path else "first_ready_in_readme_order"
    if args.task_id:
        requested = tasks.get(args.task_id)
        if not requested:
            print(f"Unknown task ID: {args.task_id}", file=sys.stderr)
            return 2
        if requested.get("status") != "Planned":
            errors.append(
                f"Requested task {args.task_id} is not Planned (status={requested.get('status')!r})"
            )
        recommended = attach_bdd(requested, tasks)
        selection_reason = "explicit_task_id"
    elif handoff.get("state") == "in_progress" and handoff.get("active_task") in tasks:
        active_id = str(handoff["active_task"])
        active_card = tasks[active_id]
        if active_card.get("status") == "Done":
            recommended = None
            selection_reason = "invalid_handoff_active_task_already_done"
        elif args.group and str(active_card.get("trail", "")).upper() != args.group.upper():
            if ready:
                recommended = ready[0]
                selection_reason = "group_filter_while_other_task_in_progress"
            else:
                selection_reason = "no_ready_tickets"
        else:
            recommended = attach_bdd(active_card, tasks)
            selection_reason = "resume_in_progress_handoff"
    elif handoff.get("state") == "blocked" and handoff.get("active_task") in tasks:
        active_id = str(handoff["active_task"])
        active_card = tasks[active_id]
        if active_card.get("status") == "Done":
            recommended = None
            selection_reason = "invalid_handoff_active_task_already_done"
        elif args.group:
            if ready:
                recommended = ready[0]
                selection_reason = "parallel_group_ready_while_other_task_blocked"
            else:
                selection_reason = "no_ready_tickets"
        else:
            recommended = attach_bdd(active_card, tasks)
            selection_reason = "blocked_handoff_requires_resolution_or_parallel_override"
    elif handoff.get("state") in {"in_progress", "blocked"}:
        recommended = None
        selection_reason = "invalid_handoff_missing_or_unknown_active_task"
    elif ready:
        recommended = ready[0]
    else:
        selection_reason = "no_ready_tickets"

    payload = {
        "errors": errors,
        "counts": counts,
        "handoff": handoff,
        "selection_reason": selection_reason,
        "next_ticket": recommended,
        "ready": ready,
    }

    if args.json:
        print(json.dumps(payload, indent=2, sort_keys=False))
        return 1 if errors else 0

    print(f"R1 status counts: {counts}")
    print(f"Handoff state: {handoff.get('state', 'idle')} (active_task={handoff.get('active_task')}, last_completed={handoff.get('last_completed')})")
    if errors:
        print("DAG errors:")
        for err in errors:
            print(f"  - {err}")
    print(f"\nReady tickets ({len(ready)}):")
    for item in ready:
        gate_suffix = " [owner_gate]" if item.get("owner_gate") else ""
        print(f"  - {item['id']} [{item.get('trail')}] ({item.get('repository')}){gate_suffix}: {item['title']}")
    if recommended:
        rec_gate = " [owner_gate]" if recommended.get("owner_gate") else ""
        print(f"\nRecommended ({selection_reason}): {recommended['id']}{rec_gate} -> {recommended['file']}")
    elif errors:
        print(f"\nNo recommendation ({selection_reason}; resolve errors above).")
    else:
        print("\nNo ready Planned tickets remaining.")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
