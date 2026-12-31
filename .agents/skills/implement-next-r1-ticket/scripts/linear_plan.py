#!/usr/bin/env python3
"""Derive the Linear mirror of the R1–R8 delivery cards from their frontmatter."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from next_ticket import DEFAULT_ROOT, load_handoff, load_tasks  # noqa: E402

BLOB_URL = "https://github.com/bajor/unpolar-architecture/blob/main/"
TEAM = "UNP"
R1_PROJECT = "R1 — inference"
R2_PROJECT = "R2 — own Rust engine"
R3_PROJECT = "R3 — engine optimization (Apple-first, open-source catalog)"
R4_PROJECT = "R4 — Chrome & Firefox (desktop + Android) limits, builds and optimization"
R5_PROJECT = "R5 — BYOM, ANE and imported sites"
R6_PROJECT = "R6 — open model tuning and CUDA"
R7_PROJECT = "R7 — local opt-in collection, AI attribution and fine-tuning"
R8_PROJECT = "R8 — optional one-time paid automated personalized training"
MIRRORED_STATUSES = {"Planned", "Done", "Blocked", "STOP", "Deferred"}
STATE_BY_STATUS = {
    "Done": "Done",
    "Planned": "Todo",
    "Blocked": "Todo",
    "STOP": "Todo",
    "Deferred": "Backlog",
}
STATUS_LABELS = {"Blocked": "blocked", "STOP": "STOP"}
HANDOFF_STATE = {"in_progress": "In Progress", "blocked": "Todo", "stopped": "Todo"}
HANDOFF_LABEL = {"blocked": "blocked", "stopped": "STOP"}
R1_MILESTONES = {
    "M": "M · GitHub migration",
    "P": "P · Monorepo, verification and delivery",
    "A": "A · Architecture prerequisites",
    "B": "B · Repository foundation",
    "C": "C · Platform foundations",
    "D": "D · Storage and consent state",
    "E": "E · Sites, controls and app shell",
    "F": "F · X and Instagram",
    "I": "I · Inference, filters and models",
    "J": "J · Primitive imported sites and AI instructions",
    "H": "H · Release",
}
R2_MILESTONES = {
    "R2": "OPS · R2 start gates and perf matrix",
    "ENG": "ENG · Own Rust engine",
    "FV": "FV · Formal verification, Static Arena and TCB",
    "O": "OPT · Post-cutover R2 optimization",
    "R2-REL": "REL · R2 release sign-off",
}
R3_MILESTONES = {
    "R3-CORE": "R3-CORE · Optimization catalog gate, Linux CPU/GDN/memory/threading and Apple closure",
    "R3-BACKENDS": "R3-BACKENDS · macOS Metal optimizations",
}
R4_MILESTONES = {
    "R4-PLAT": "R4-PLAT · Chrome & Firefox limits study, desktop/Android engine, Vulkan/Android opt and closure",
    "R4-EXT": "R4-EXT · Chrome & Firefox MV3 extensions, unpolar-host, Android app and E2E",
}
R5_MILESTONES = {
    "BYOM": "BYOM · Custom model import",
    "I": "BYOM · Custom model import",
    "FV": "FV · Product formal verification (BYOM)",
    "ANE": "ANE · Core ML / ANE fallback",
    "J": "J · Imported sites",
}
R6_MILESTONES = {
    "ENG": "ENG · Windows and Linux CUDA builds",
    "L0": "L0 · Training, first loop",
    "L1": "L1 · Training, sweeps",
    "D": "D · Public models",
    "I": "TRN · Training repository",
}
R7_MILESTONES = {
    "R7-COL": "R7-COL · Local opt-in collection and self-export",
    "R7-FT": "R7-FT · AI pair attribution and generalization guard",
}
R8_MILESTONES = {
    "R8-SEC": "R8-SEC · Security analyses, zero-retention controls & adversarial audit",
    "R8-SVC": "R8-SVC · Design gate & ephemeral paid training automation service",
    "R8-APP": "R8-APP · In-app one-time purchase, consented upload & model delivery",
}
LINK_RE = re.compile(r"\]\((?!https?:|mailto:)([^)\s]+)\)")


R2_OPT_MIRRORED_IDS = {"O12a", "O12b", "O12c", "O12d", "O12", "O14", "O15"}


def load_cards(root: Path) -> dict[str, dict[str, Any]]:
    cards: dict[str, dict[str, Any]] = {}
    for release in ("r1", "r2"):
        for card in load_tasks(root, root / "docs" / f"{release}-delivery" / "tasks").values():
            cards[card["id"]] = {**card, "source": release}
    opt_dir = root / "docs" / "optimization-delivery" / "tasks"
    if opt_dir.is_dir():
        for card in load_tasks(root, opt_dir).values():
            if card["id"] in R2_OPT_MIRRORED_IDS:
                cards[card["id"]] = {**card, "source": "opt", "release": "R2"}
    return cards


def is_mirrored(card: dict[str, Any]) -> bool:
    return card["status"] in MIRRORED_STATUSES and not card["id"].endswith("-bdd")


def project_of(card: dict[str, Any]) -> str:
    rel = card.get("release")
    if rel == "R8":
        return R8_PROJECT
    if rel == "R7":
        return R7_PROJECT
    if rel == "R6":
        return R6_PROJECT
    if rel == "R5":
        return R5_PROJECT
    if rel == "R4":
        return R4_PROJECT
    if rel == "R3":
        return R3_PROJECT
    if rel == "R2":
        return R2_PROJECT
    if card["source"] == "r1" and card["status"] != "Deferred":
        return R1_PROJECT
    raise ValueError(f"Card {card['id']!r} ({card['status']}) lacks an explicit release in {{R2, R3, R4, R5, R6, R7, R8}}")


def milestone_of(card: dict[str, Any]) -> str:
    trail = str(card.get("trail", ""))
    rel = card.get("release")
    if rel == "R8":
        return R8_MILESTONES[trail]
    if rel == "R7":
        return R7_MILESTONES[trail]
    if rel == "R6":
        return R6_MILESTONES[trail]
    if rel == "R5":
        return R5_MILESTONES[trail]
    if rel == "R4":
        return R4_MILESTONES[trail]
    if rel == "R3":
        return R3_MILESTONES[trail]
    if rel == "R2":
        return R2_MILESTONES[trail]
    if card["source"] == "r1" and card["status"] != "Deferred":
        return R1_MILESTONES[trail]
    raise ValueError(f"Card {card['id']!r} ({card['status']}) lacks an explicit release for milestone mapping")


def resolve_dependency(dep: str, cards: dict[str, dict[str, Any]]) -> str | None:
    seen: set[str] = set()
    while dep in cards and dep not in seen:
        seen.add(dep)
        card = cards[dep]
        if is_mirrored(card):
            return dep
        target = card.get("merged_into") or (dep[: -len("-bdd")] if dep.endswith("-bdd") else None)
        if not target or card["status"] == "Withdrawn":
            return None
        dep = str(target)
    return None


def absolutize(text: str, card_file: str) -> str:
    base = Path(card_file).parent

    def repl(match: re.Match[str]) -> str:
        target = match.group(1)
        if target.startswith("#"):
            return f"]({BLOB_URL}{card_file}{target})"
        path, _, anchor = target.partition("#")
        resolved = Path(*_normalize((base / path).parts))
        return f"]({BLOB_URL}{resolved}{'#' + anchor if anchor else ''})"

    return LINK_RE.sub(repl, text)


def _normalize(parts: tuple[str, ...]) -> list[str]:
    out: list[str] = []
    for part in parts:
        if part == "..":
            out.pop()
        elif part != ".":
            out.append(part)
    return out


def summary_of(root: Path, card: dict[str, Any]) -> str:
    body = (root / card["file"]).read_text(encoding="utf-8").split("\n---\n", 1)[1]
    paragraphs = [p.strip() for p in body.split("\n\n") if p.strip()]
    lead = next((p for p in paragraphs if not p.startswith("#")), "")
    return absolutize(" ".join(lead.split()), card["file"])


def short_title(card: dict[str, Any]) -> str:
    title = re.sub(rf"^{re.escape(card['id'])}\.\s*", "", card["title"])
    return f"[{card['id']}] {title}"


def facts_of(card: dict[str, Any], deps: list[str], bdd: dict[str, Any] | None) -> list[str]:
    facts = [
        f"- **Card:** [{card['file']}]({BLOB_URL}{card['file']})",
        f"- **Repository:** `{card.get('repository', '')}`",
        f"- **Architecture status:** `{card['status']}`",
        f"- **Depends on:** {', '.join(f'`{d}`' for d in deps) or 'none'}",
    ]
    if bdd:
        facts.append(f"- **Inline spec:** [{bdd['id']}]({BLOB_URL}{bdd['file']})")
    if card.get("owner_gate") is True:
        facts.append("- **Owner gate:** yes, needs the owner's authorization")
    if card.get("completed_commit"):
        facts.append(
            f"- **Completed:** {card.get('completed_at')} · `{card['completed_commit']}` · {card.get('completed_ref')}"
        )
    return facts


def description_of(root: Path, card: dict[str, Any], deps: list[str], bdd: dict[str, Any] | None) -> str:
    rel = card.get("release") or "R1"
    if rel == "R1":
        updater = "The `implement-next-r1-ticket` skill updates this issue."
    elif rel == "R2":
        updater = "The delivery skill (`next_ticket.py --release R2`) updates this issue once R2 activates."
    else:
        updater = f"This {rel} card is Deferred and has no active automated ticket selector yet."
    return "\n\n".join(
        [
            summary_of(root, card),
            "\n".join(facts_of(card, deps, bdd)),
            f"The card in `unpolar-architecture` is the source of truth. {updater}",
        ]
    )


def repo_label(card: dict[str, Any]) -> str:
    return "repo:" + str(card.get("repository", "")).rsplit("/", 1)[-1]


def state_and_labels(card: dict[str, Any], handoff: dict[str, Any]) -> tuple[str, list[str]]:
    state = STATE_BY_STATUS[card["status"]]
    labels = [repo_label(card)]
    if card.get("owner_gate") is True:
        labels.append("owner-gate")
    flag = STATUS_LABELS.get(card["status"])
    if handoff.get("active_task") == card["id"] and card["status"] != "Done":
        handoff_state = str(handoff.get("state", ""))
        state = HANDOFF_STATE.get(handoff_state, state)
        flag = HANDOFF_LABEL.get(handoff_state, flag)
    if flag:
        labels.append(flag)
    return state, labels


def plan_issue(root: Path, card: dict[str, Any], cards: dict[str, dict[str, Any]], handoff: dict[str, Any]) -> dict[str, Any]:
    deps = sorted({d for d in (resolve_dependency(x, cards) for x in card["depends_on"]) if d})
    bdd = cards.get(f"{card['id']}-bdd")
    state, labels = state_and_labels(card, handoff)
    return {
        "id": card["id"],
        "title": short_title(card),
        "team": TEAM,
        "project": project_of(card),
        "milestone": milestone_of(card),
        "state": state,
        "labels": labels,
        "blocked_by": deps,
        "url": BLOB_URL + card["file"],
        "description": description_of(root, card, deps, bdd),
    }


def build_plan(root: Path, only: set[str] | None) -> list[dict[str, Any]]:
    cards = load_cards(root)
    r1_handoff = load_handoff(root / "docs" / "r1-delivery" / "HANDOFF.md")
    r2_handoff = load_handoff(root / "docs" / "r2-delivery" / "HANDOFF.md")

    def handoff_for(card: dict[str, Any]) -> dict[str, Any]:
        if card.get("release") == "R2" or card.get("source") in {"r2", "opt"}:
            return r2_handoff
        return r1_handoff

    return [
        plan_issue(root, card, cards, handoff_for(card))
        for card in cards.values()
        if is_mirrored(card) and (only is None or card["id"] in only)
    ]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    parser.add_argument("--id", action="append", help="Limit the plan to these card IDs.")
    args = parser.parse_args()
    plan = build_plan(root=args.root, only=set(args.id) if args.id else None)
    if args.id and len(plan) != len(set(args.id)):
        missing = set(args.id) - {issue["id"] for issue in plan}
        print(f"Not a mirrored card: {', '.join(sorted(missing))}", file=sys.stderr)
        return 1
    json.dump(plan, sys.stdout, ensure_ascii=False, indent=2)
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
