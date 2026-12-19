import time
import tracemalloc
from pathlib import Path
from typing import Dict, Tuple
import duckdb
import pandas as pd

from src.process_generator import aggregate_generator

SID = "2026201120"
CSV_PATH = Path(f"sales_{SID}.csv")


def run_pandas_chunksize(path: Path, chunksize: int = 50_000) -> Tuple[Dict[Tuple[str, str], float], int]:
    totals: Dict[Tuple[str, str], float] = {}
    bad_rows = 0
    for chunk in pd.read_csv(path, dtype=str, chunksize=chunksize):
        amt = pd.to_numeric(
            chunk["amount"].fillna("").str.strip().str.replace(",", ".", regex=False),
            errors="coerce",
        )
        bad_rows += int(amt.isna().sum())
        valid = chunk.assign(_amt=amt).dropna(subset=["_amt"])
        grouped = (
            valid.groupby([valid["category"].str.strip(), valid["store"].str.strip()])["_amt"]
            .sum()
        )
        for (cat, store), val in grouped.items():
            key = (cat, store)
            totals[key] = totals.get(key, 0.0) + float(val)
    return totals, bad_rows


def run_duckdb(path: Path) -> Dict[Tuple[str, str], float]:
    sql = f"""
        SELECT
            trim(category) AS category,
            trim(store) AS store,
            SUM(TRY_CAST(replace(trim(CAST(amount AS VARCHAR)), ',', '.') AS DOUBLE)) AS total_amt
        FROM read_csv('{path.as_posix()}', header=True, all_varchar=True)
        GROUP BY 1, 2
    """
    rows = duckdb.sql(sql).fetchall()
    return {(r[0], r[1]): float(r[2] or 0.0) for r in rows}


def profile(fn):
    tracemalloc.start()
    t0 = time.perf_counter()
    out = fn()
    elapsed = time.perf_counter() - t0
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return out, elapsed, peak / (1024 * 1024)


def main() -> None:
    (gen_map, gen_rows, gen_bad), gen_t, gen_m = profile(lambda: aggregate_generator(CSV_PATH))
    (chk_map, chk_bad), chk_t, chk_m = profile(lambda: run_pandas_chunksize(CSV_PATH))
    duck_map, duck_t, duck_m = profile(lambda: run_duckdb(CSV_PATH))

    print(f"generator | time={gen_t:.3f}s | peak_MB={gen_m:.2f} | rows={gen_rows} | bad={gen_bad}")
    print(f"chunksize | time={chk_t:.3f}s | peak_MB={chk_m:.2f} | bad={chk_bad}")
    print(f"duckdb    | time={duck_t:.3f}s | peak_MB={duck_m:.2f}")

    keys = set(gen_map) | set(chk_map) | set(duck_map)
    max_diff_gc = max(abs(gen_map.get(k, 0.0) - chk_map.get(k, 0.0)) for k in keys)
    max_diff_gd = max(abs(gen_map.get(k, 0.0) - duck_map.get(k, 0.0)) for k in keys)
    print(f"max_diff_gen_vs_chunk={max_diff_gc:.6f} | max_diff_gen_vs_duckdb={max_diff_gd:.6f}")


if __name__ == "__main__":
    main()
