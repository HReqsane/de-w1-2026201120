import csv
import tracemalloc
from collections import defaultdict
from pathlib import Path
from typing import Dict, Iterator, Tuple

SID = "2026201120"
CSV_PATH = Path(f"sales_{SID}.csv")


def iter_csv_rows(path: Path) -> Iterator[Dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as f:
        for row in csv.DictReader(f):
            yield row


def parse_amount(raw: object) -> Tuple[bool, float]:
    if raw is None:
        return False, 0.0
    text = str(raw).strip()
    if not text:
        return False, 0.0
    normalized = text.replace(" ", "").replace(",", ".")
    try:
        val = float(normalized)
        if val != val:  # NaN
            return False, 0.0
        return True, val
    except ValueError:
        return False, 0.0


def aggregate_generator(path: Path = CSV_PATH):
    totals: Dict[Tuple[str, str], float] = defaultdict(float)
    total_rows = 0
    bad_rows = 0

    for row in iter_csv_rows(path):
        total_rows += 1
        category = (row.get("category") or "").strip()
        store = (row.get("store") or "").strip()
        ok, amount = parse_amount(row.get("amount"))
        if not ok:
            bad_rows += 1
            continue
        totals[(category, store)] += amount

    return dict(totals), total_rows, bad_rows


if __name__ == "__main__":
    tracemalloc.start()
    totals, total_rows, bad_rows = aggregate_generator(CSV_PATH)
    _, peak_bytes = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    print(f"SID={SID} rows={total_rows} bad_amount_rows={bad_rows} groups={len(totals)} peak_MB={peak_bytes/1e6:.2f}")
    for (cat, store), total in sorted(totals.items())[:12]:
        print(f"  {cat} | {store} -> {total:.2f}")
