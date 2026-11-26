"""One line per probe JSONL: the checks of 33.1 rule 6 and the key rows."""
import json
import sys
from pathlib import Path

MB = 1_000_000


def summarize(path: Path, expected_rows: int | None = None) -> dict:
    events = []
    for line in path.read_text(errors="replace").splitlines():
        line = line.strip()
        if line.startswith("{"):
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    by = lambda name: [e for e in events if e.get("event") == name]
    peak = max((e.get("ledger_phys_footprint_peak", 0) for e in events), default=0)
    loaded = by("fixtures-loaded")
    step = {}
    for name in ("start", "backend-ready", "model-loaded", "fixtures-loaded", "tokenized-only",
                 "context-created", "item-complete", "end"):
        rows = by(name)
        if rows:
            step[name] = round(rows[0].get("ledger_phys_footprint_peak", 0) / MB, 2)
    decoded = by("decoded")
    first_decode_peak = round(decoded[0].get("ledger_phys_footprint_peak", 0) / MB, 2) if decoded else None
    items = by("item-complete")
    truncated = len(by("truncated"))
    failures = [e for e in events if "failed" in e.get("event", "")]
    checks = {e["event"]: e for e in events if e.get("event") in ("tokenizer-check", "code-check")}
    limit = next((e.get("limit_bytes_remaining") for e in events if e.get("limit_bytes_remaining")), 0)
    return dict(
        case=events[0].get("case") if events else path.stem,
        rows_loaded=loaded[0].get("count") if loaded else 0,
        rows_expected=expected_rows, decoded=len(decoded),
        peak_mb=round(peak / MB, 2), steps=step, first_decode_peak_mb=first_decode_peak,
        item_ms=[round(i.get("item_ms", 0), 1) for i in items],
        filters=[i.get("filters") for i in items], truncated=truncated,
        failures=[f.get("event") for f in failures],
        limit_bytes_remaining=limit,
        tokenizer_check=checks.get("tokenizer-check", {}).get("mismatches",
                        checks.get("tokenizer-check", {}).get("equal")),
        code_check=checks.get("code-check", {}).get("mismatches",
                   checks.get("code-check", {}).get("equal")),
        n_ctx=events[0].get("n_ctx") if events else None,
        n_ubatch=events[0].get("n_ubatch") if events else None,
        pid=events[0].get("pid") if events else None,
    )


if __name__ == "__main__":
    rows = []
    for argument in sys.argv[1:]:
        path = Path(argument)
        expected = None
        name = path.stem
        if "-f" in name and name.split("-f")[1][:1].isdigit():
            expected = int(name.split("-f")[1].split("-")[0])
        rows.append(summarize(path, expected))
    print(f"{'case':30} {'rows':>7} {'dec':>4} {'peak_MB':>8} {'load':>7} {'ctx':>7} {'1st_dec':>8} {'item_ms':>22} {'fail':>5}")
    for row in rows:
        steps = row["steps"]
        print(f"{row['case'][:30]:30} {str(row['rows_loaded'])+'/'+str(row['rows_expected']):>7} "
              f"{row['decoded']:4} {row['peak_mb']:8} {steps.get('model-loaded','-'):>7} "
              f"{steps.get('context-created','-'):>7} {str(row['first_decode_peak_mb']):>8} "
              f"{str(row['item_ms'])[:22]:>22} {len(row['failures']):5}")
    Path(sys.argv[1]).parent.joinpath("summary.json").write_text(json.dumps(rows, indent=1))
