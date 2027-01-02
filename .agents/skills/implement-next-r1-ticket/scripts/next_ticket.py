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


def resolve_paths(root: Path, release: str = "R1") -> tuple[Path, Path, Path, Path]:
    if release == "R1":
        rel_dir = "r1-delivery"
    else:
        # R2, R3, and the OPT cross-view share docs/r2-delivery/{README,HANDOFF}.md
        # as the single authoritative post-R1 STOP and handoff source.
        rel_dir = "r2-delivery"
    return (
        root,
        root / "docs" / rel_dir / "tasks",
        root / "docs" / rel_dir / "README.md",
        root / "docs" / rel_dir / "HANDOFF.md",
    )


R2_RESEARCH_OPT_IDS = ("O01", "O02", "O03", "O04", "O13")


def load_release_tasks(root: Path, release: str) -> tuple[dict[str, dict[str, Any]], dict[str, dict[str, Any]]]:
    """Return (target_tasks, all_known_tasks) for R1, R2, R3, or OPT selection."""
    r1_tasks = load_tasks(root, root / "docs" / "r1-delivery" / "tasks")
    if release == "R1":
        # Partition by explicit release so R3 cards stored in r1-delivery/tasks/ (e.g. 077, 077-bdd)
        # never leak into R1 validation or selection even after R3 activates them to Planned.
        r1_only = {tid: t for tid, t in r1_tasks.items() if t.get("release") in (None, "", "R1")}
        return r1_only, r1_only
    r2_dir_tasks = load_tasks(root, root / "docs" / "r2-delivery" / "tasks")
    opt_dir = root / "docs" / "optimization-delivery" / "tasks"
    opt_tasks = load_tasks(root, opt_dir) if opt_dir.is_dir() else {}
    all_known = {**r1_tasks, **r2_dir_tasks, **opt_tasks}
    if release == "OPT":
        target = {oid: t for oid, t in opt_tasks.items() if t.get("status") != "Withdrawn"}
        return target, all_known
    if release == "R2":
        target = {
            tid: t
            for tid, t in {**r2_dir_tasks, **opt_tasks}.items()
            if t.get("release") == "R2" and t.get("status") != "Withdrawn"
        }
        return target, all_known
    if release == "R3":
        target = {
            tid: t
            for tid, t in all_known.items()
            if t.get("release") == "R3" and t.get("status") != "Withdrawn"
        }
        return target, all_known
    raise ValueError(f"Unsupported release: {release!r}")

STOP_STATUS = "STOP"
UNBLOCKING_STATUSES = {"Done"}
ACTIVE_STATUSES = {"Planned", "Done", "Blocked", STOP_STATUS}
VALID_HANDOFF_STATES = {"idle", "in_progress", "blocked", "stopped"}
EXIT_STOP_HALTED = 3

TASK_LINE_RE = re.compile(
    r"^\s*(?:-\s+|\|\s*)(?P<prefix>(?:(?!\((?:\.\./optimization-delivery/)?tasks/).)*?)\[[^\]]+\]\((?:\.\./optimization-delivery/)?tasks/(?P<basename>[^)#]+)\)(?P<rest>.*)$"
)
README_BANNER_RE = re.compile(
    r"^\s*(?:[-*>#]+\s*)?(?:\*\*)?(?:\[(?i:stop)\]|STOP)(?:\*\*)?(?:(?:\s*[:—-]|\s+).*)?$"
)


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


def _slice_ordered_tasks_section(text: str) -> str:
    if "## Ordered tasks" in text:
        text = text.split("## Ordered tasks", 1)[1]
    if "## Deferred to R2" in text:
        text = text.split("## Deferred to R2", 1)[0]
    return text


def _has_readme_stop_marker(prefix: str, rest: str) -> bool:
    return bool(
        re.search(r"\[STOP\]|\bSTOP\b|\*\*STOP\*\*", prefix)
        or re.search(r"\[stop\]", prefix, flags=re.I)
        or re.search(r"\[stop\]", rest, flags=re.I)
        or re.search(r"\*\*STOP\*\*", rest)
    )


def load_readme_order_and_stops(
    readme_path: Path,
    tasks: dict[str, dict[str, Any]],
    *,
    all_known_tasks: dict[str, dict[str, Any]] | None = None,
) -> tuple[list[str], list[dict[str, Any]]]:
    """Parse topological order and STOP markers from `## Ordered tasks` outside fences."""
    text = _slice_ordered_tasks_section(readme_path.read_text(encoding="utf-8"))
    known = all_known_tasks if all_known_tasks is not None else tasks
    by_basename = {t["basename"]: tid for tid, t in known.items()}
    order: list[str] = []
    seen: set[str] = set()
    stops: list[dict[str, Any]] = []
    in_fence = False
    for line in text.splitlines():
        if re.match(r"^\s*(```|~~~)", line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m_task = TASK_LINE_RE.match(line)
        if m_task:
            basename = m_task.group("basename")
            tid = by_basename.get(basename)
            if tid and tid in tasks and tid not in seen and tasks[tid].get("status") in ACTIVE_STATUSES:
                seen.add(tid)
                order.append(tid)
            if _has_readme_stop_marker(m_task.group("prefix"), m_task.group("rest")):
                stops.append(
                    {
                        "source": "readme",
                        "id": tid,
                        "file": known[tid]["file"] if tid else basename,
                        "line": line.strip(),
                    }
                )
        elif README_BANNER_RE.match(line):
            stops.append({"source": "readme_banner", "id": None, "line": line.strip()})
    return order, stops


def load_readme_order(readme_path: Path, tasks: dict[str, dict[str, Any]]) -> list[str]:
    order, _ = load_readme_order_and_stops(readme_path=readme_path, tasks=tasks)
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


def validate_dag(
    tasks: dict[str, dict[str, Any]],
    readme_order: list[str],
    *,
    all_known_tasks: dict[str, dict[str, Any]] | None = None,
    check_readme_order: bool = True,
    allow_deferred_prereqs: bool = False,
) -> list[str]:
    errors: list[str] = []
    known = all_known_tasks if all_known_tasks is not None else tasks
    allowed_dep_statuses = ACTIVE_STATUSES | ({"Deferred"} if allow_deferred_prereqs else set())
    readme_set = set(readme_order)
    for tid, task in tasks.items():
        status = task.get("status")
        if check_readme_order and status in ACTIVE_STATUSES and tid not in readme_set:
            errors.append(f"Active card {tid} ({status}) missing from README.md")
        if status not in ACTIVE_STATUSES:
            # Deferred/Withdrawn/Merged cards may point to cross-release R2 tasks (e.g. P2-01-bdd)
            # or retain historical links outside the active R1 subgraph.
            continue
        for dep in task["depends_on"]:
            if dep not in known:
                errors.append(f"Active card {tid} depends on unknown task {dep!r}")
                continue
            dep_status = known[dep].get("status")
            if status == "Planned" and dep_status not in allowed_dep_statuses:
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
    if check_readme_order:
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


def detect_stop_triggers(
    tasks: dict[str, dict[str, Any]],
    readme_stops: list[dict[str, Any]],
    handoff: dict[str, Any],
) -> list[dict[str, Any]]:
    """Collect any STOP signals across task cards, README.md, and HANDOFF.md."""
    triggers: list[dict[str, Any]] = []
    for tid, task in sorted(tasks.items()):
        if str(task.get("status", "")).strip().upper() == STOP_STATUS:
            triggers.append(
                {
                    "source": "task_card",
                    "id": tid,
                    "file": task["file"],
                    "stopped_at": task.get("stopped_at"),
                    "stopped_reason": task.get("stopped_reason"),
                }
            )
    triggers.extend(readme_stops)
    handoff_state = str(handoff.get("state", "")).strip().lower()
    if handoff_state in {"stopped", "stop"}:
        triggers.append(
            {
                "source": "handoff",
                "state": handoff.get("state"),
                "active_task": handoff.get("active_task"),
                "stop_reason": handoff.get("stop_reason"),
            }
        )
    return triggers


def validate_stop_consistency(
    handoff: dict[str, Any],
    tasks: dict[str, dict[str, Any]],
    readme_stops: list[dict[str, Any]],
    *,
    readme_label: str = "docs/r1-delivery/README.md",
) -> list[str]:
    """Validate that any STOP state is recorded consistently across card, README, and HANDOFF."""
    errors: list[str] = []
    handoff_state = str(handoff.get("state", "")).strip()
    active_task = handoff.get("active_task")
    if handoff_state == "stopped":
        if active_task and str(active_task) in tasks and tasks[str(active_task)].get("status") != STOP_STATUS:
            errors.append(
                f"HANDOFF.md state is 'stopped' for active_task {active_task}, whose card status is {tasks[str(active_task)].get('status')!r} (expected 'STOP')"
            )
        stop_reason = handoff.get("stop_reason")
        if not stop_reason or not str(stop_reason).strip():
            errors.append("HANDOFF.md state is 'stopped' but missing non-empty `stop_reason`")

    readme_stop_ids = {entry["id"] for entry in readme_stops if entry.get("source") == "readme" and entry.get("id")}
    for tid, task in sorted(tasks.items()):
        raw_status = str(task.get("status", "")).strip()
        if raw_status.upper() == STOP_STATUS and raw_status != STOP_STATUS:
            errors.append(f"Card {tid} has status {raw_status!r}; use exact `status: STOP`")
        if raw_status != STOP_STATUS:
            continue
        for field in ("stopped_at", "stopped_reason"):
            val = task.get(field)
            if not val or not str(val).strip():
                errors.append(f"STOP card {tid} is missing required metadata `{field}`")
        if tid not in readme_stop_ids:
            errors.append(f"STOP card {tid} is missing `[STOP]` marker on its line in {readme_label}")
        if handoff_state != "stopped":
            errors.append(f"STOP card {tid} requires HANDOFF.md `state: stopped` (got {handoff_state!r})")

    for entry in readme_stops:
        if entry.get("source") == "readme_banner":
            errors.append(
                f"Standalone STOP banner in {readme_label} (`{entry.get('line')}`) must be attached to a card with `status: STOP` and HANDOFF.md `state: stopped`"
            )
        elif entry.get("source") == "readme":
            eid = entry.get("id")
            if not eid or eid not in tasks or tasks[eid].get("status") != STOP_STATUS:
                errors.append(
                    f"{readme_label} STOP marker (`{entry.get('line')}`) references card {eid!r} whose status is not 'STOP'"
                )
    return errors


def validate_handoff_and_done(
    handoff: dict[str, Any],
    tasks: dict[str, dict[str, Any]],
    readme_stops: list[dict[str, Any]] | None = None,
    *,
    all_known_tasks: dict[str, dict[str, Any]] | None = None,
    readme_label: str = "docs/r1-delivery/README.md",
    require_handoff: bool = True,
) -> list[str]:
    errors: list[str] = []
    known = all_known_tasks if all_known_tasks is not None else tasks
    if not handoff.get("present"):
        if require_handoff:
            errors.append("HANDOFF.md is missing")
            return errors
    else:
        state = str(handoff.get("state", "")).strip()
        if state not in VALID_HANDOFF_STATES:
            errors.append(f"HANDOFF.md has invalid state {state!r}")
        active_task = handoff.get("active_task")
        if state in {"in_progress", "blocked", "stopped"}:
            if not active_task or str(active_task) not in tasks:
                errors.append(f"HANDOFF.md state {state!r} names unknown or missing active_task {active_task!r}")
            elif tasks[str(active_task)].get("status") == "Done":
                errors.append(
                    f"HANDOFF.md state is {state!r} for active_task {active_task}, which already has status 'Done'"
                )
        elif active_task is not None:
            errors.append(f"HANDOFF.md state is 'idle' but active_task is {active_task!r} (expected null)")

    errors.extend(
        validate_stop_consistency(
            handoff=handoff,
            tasks=tasks,
            readme_stops=readme_stops or [],
            readme_label=readme_label,
        )
    )

    for tid, task in sorted(tasks.items()):
        if task.get("status") != "Done":
            continue
        for dep in task["depends_on"]:
            if known.get(dep, {}).get("status") != "Done":
                errors.append(f"Done card {tid} has non-Done prerequisite {dep!r}")
        for field in ("completed_at", "completed_commit", "completed_ref"):
            val = task.get(field)
            if not val or not str(val).strip():
                errors.append(f"Done card {tid} is missing required metadata `{field}`")
    return errors


def attach_bdd(
    task: dict[str, Any],
    tasks: dict[str, dict[str, Any]],
    all_known_tasks: dict[str, dict[str, Any]] | None = None,
) -> dict[str, Any]:
    known = all_known_tasks if all_known_tasks is not None else tasks
    bdd_id = f"{task['id']}-bdd"
    bdd = known.get(bdd_id)
    out = dict(task)
    out["bdd_file"] = bdd["file"] if bdd else None
    out["bdd_status"] = bdd.get("status") if bdd else None
    out["owner_gate"] = bool(task.get("owner_gate", False))
    out["unmet_dependencies"] = [
        d for d in task["depends_on"] if known.get(d, {}).get("status") not in UNBLOCKING_STATUSES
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


def _select_ticket(
    args: argparse.Namespace,
    tasks: dict[str, dict[str, Any]],
    handoff: dict[str, Any],
    ready: list[dict[str, Any]],
    errors: list[str],
    all_known_tasks: dict[str, dict[str, Any]] | None = None,
) -> tuple[dict[str, Any] | None, str, int | None]:
    if args.task_id:
        requested = tasks.get(args.task_id)
        if not requested:
            print(f"Unknown task ID: {args.task_id}", file=sys.stderr)
            return None, "unknown_task_id", 2
        if requested.get("status") != "Planned":
            errors.append(
                f"Requested task {args.task_id} is not Planned (status={requested.get('status')!r})"
            )
        return attach_bdd(requested, tasks, all_known_tasks=all_known_tasks), "explicit_task_id", None

    default_reason = "longest_critical_path_ready" if args.critical_path else "first_ready_in_readme_order"
    state = handoff.get("state")
    active_task = handoff.get("active_task")
    if state in {"in_progress", "blocked"} and active_task in tasks:
        active_card = tasks[str(active_task)]
        if active_card.get("status") == "Done":
            return None, "invalid_handoff_active_task_already_done", None
        if args.group and (state == "blocked" or str(active_card.get("trail", "")).upper() != args.group.upper()):
            reason = (
                "parallel_group_ready_while_other_task_blocked"
                if state == "blocked"
                else "group_filter_while_other_task_in_progress"
            )
            return (ready[0], reason, None) if ready else (None, "no_ready_tickets", None)
        reason = (
            "resume_in_progress_handoff"
            if state == "in_progress"
            else "blocked_handoff_requires_resolution_or_parallel_override"
        )
        return attach_bdd(active_card, tasks, all_known_tasks=all_known_tasks), reason, None
    if state in {"in_progress", "blocked"}:
        return None, "invalid_handoff_missing_or_unknown_active_task", None
    if ready:
        return ready[0], default_reason, None
    return None, "no_ready_tickets", None


def _print_human_report(
    counts: dict[str, int],
    handoff: dict[str, Any],
    errors: list[str],
    stop_triggers: list[dict[str, Any]],
    ready: list[dict[str, Any]],
    recommended: dict[str, Any] | None,
    selection_reason: str,
    release: str = "R1",
) -> None:
    print(f"{release} status counts: {counts}")
    print(f"Handoff state: {handoff.get('state', 'idle')} (active_task={handoff.get('active_task')}, last_completed={handoff.get('last_completed')})")
    if errors:
        print("DAG errors:")
        for err in errors:
            print(f"  - {err}")
    if stop_triggers:
        print(f"\nSTOP: {release} delivery pipeline is HALTED. Do NOT select or implement any ticket.")
        for trig in stop_triggers:
            tid = trig.get("id") or trig.get("active_task") or "-"
            detail = trig.get("stopped_reason") or trig.get("stop_reason") or trig.get("line") or trig.get("state") or ""
            print(f"  - [{trig['source']}] id={tid}: {detail}")
        print(f"Resolve the fatal wall and manually clear STOP before resuming {release} delivery.")
        return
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


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT, help="Architecture repository root path.")
    parser.add_argument(
        "--release",
        choices=["R1", "R2", "R3", "OPT"],
        default="R1",
        help="Target delivery release (R1, R2, R3, or standalone OPT experiments; default: R1).",
    )
    parser.add_argument("--json", action="store_true", help="Print JSON output.")
    parser.add_argument("--check", action="store_true", help="Validate DAG invariants and exit non-zero on error.")
    parser.add_argument("--group", help="Filter ready tickets by trail group letter (e.g. P, I, A, ENG, FV).")
    parser.add_argument("--id", dest="task_id", help="Inspect a specific task ID.")
    parser.add_argument(
        "--critical-path",
        action="store_true",
        help="Sort ready tickets by longest remaining path to a leaf before README order.",
    )
    args = parser.parse_args()

    root, _, readme_path, handoff_path = resolve_paths(args.root.resolve(), release=args.release)
    tasks, all_known_tasks = load_release_tasks(root=root, release=args.release)
    readme_order, readme_stops = load_readme_order_and_stops(
        readme_path=readme_path,
        tasks=tasks,
        all_known_tasks=all_known_tasks,
    )
    handoff = load_handoff(handoff_path)
    # R2, R3, and OPT share docs/r2-delivery/HANDOFF.md and README.md. When the shared
    # handoff or README STOP marker tracks a valid task outside the selected view's
    # subset (e.g. an active R2 task during `--release R3 --check`), isolate validation
    # so a valid handoff or STOP never breaks sibling checks.
    if args.release in {"R2", "R3", "OPT"}:
        active_id = str(handoff.get("active_task") or "").strip()
        if active_id and active_id not in tasks and active_id in all_known_tasks:
            owner_rel = all_known_tasks[active_id].get("release")
            if owner_rel in {"R2", "R3"}:
                handoff = {
                    "present": handoff.get("present", True),
                    "state": "idle",
                    "active_task": None,
                    "last_completed": handoff.get("last_completed"),
                }
        readme_stops = [
            entry
            for entry in readme_stops
            if entry.get("source") != "readme"
            or entry.get("id") in tasks
            or entry.get("id") not in all_known_tasks
        ]
    readme_label = str(readme_path.relative_to(root))
    allow_deferred_prereqs = (
        args.release in {"R2", "R3", "OPT"}
        and bool(tasks)
        and all(t.get("status") == "Deferred" for t in tasks.values())
    )
    errors = validate_dag(
        tasks,
        readme_order,
        all_known_tasks=all_known_tasks,
        check_readme_order=(args.release == "R1"),
        allow_deferred_prereqs=allow_deferred_prereqs,
    )
    errors.extend(
        validate_handoff_and_done(
            handoff=handoff,
            tasks=tasks,
            readme_stops=readme_stops,
            all_known_tasks=all_known_tasks,
            readme_label=readme_label,
            require_handoff=(args.release in {"R1", "R2"}),
        )
    )
    stop_triggers = detect_stop_triggers(tasks=tasks, readme_stops=readme_stops, handoff=handoff)

    counts: dict[str, int] = {}
    for t in tasks.values():
        s = str(t.get("status", "unknown"))
        counts[s] = counts.get(s, 0) + 1

    if args.check:
        if errors:
            for err in errors:
                print(f"ERROR: {err}", file=sys.stderr)
            return 1
        stop_note = ""
        if stop_triggers:
            labels = ", ".join(str(t.get("id") or t["source"]) for t in stop_triggers)
            stop_note = f" [STOP active: {labels}]"
        print(f"OK: {len(tasks)} cards validated, 0 errors ({counts}){stop_note}")
        return 0

    halted = bool(stop_triggers)
    if halted:
        ready: list[dict[str, Any]] = []
        recommended: dict[str, Any] | None = None
        selection_reason = "pipeline_halted_stop"
    else:
        order_index = {tid: idx for idx, tid in enumerate(readme_order)}
        ready = []
        for tid, task in tasks.items():
            if task.get("status") != "Planned":
                continue
            if args.group and str(task.get("trail", "")).upper() != args.group.upper():
                continue
            enriched = attach_bdd(task, tasks, all_known_tasks=all_known_tasks)
            if not enriched["unmet_dependencies"]:
                ready.append(enriched)
        if args.critical_path:
            depths = compute_critical_depths(tasks)
            ready.sort(key=lambda t: (-depths.get(t["id"], 0), order_index.get(t["id"], 10**6), t["id"]))
        else:
            ready.sort(key=lambda t: (order_index.get(t["id"], 10**6), t["id"]))
        recommended, selection_reason, early_exit = _select_ticket(
            args=args,
            tasks=tasks,
            handoff=handoff,
            ready=ready,
            errors=errors,
            all_known_tasks=all_known_tasks,
        )
        if early_exit is not None:
            return early_exit

    payload = {
        "errors": errors,
        "halted": halted,
        "stop_triggers": stop_triggers,
        "counts": counts,
        "handoff": handoff,
        "selection_reason": selection_reason,
        "next_ticket": recommended,
        "ready": ready,
    }
    exit_code = EXIT_STOP_HALTED if halted else (1 if errors else 0)
    if args.json:
        print(json.dumps(payload, indent=2, sort_keys=False))
        return exit_code

    _print_human_report(
        counts=counts,
        handoff=handoff,
        errors=errors,
        stop_triggers=stop_triggers,
        ready=ready,
        recommended=recommended,
        selection_reason=selection_reason,
        release=args.release,
    )
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
