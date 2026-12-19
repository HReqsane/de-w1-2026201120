# DECISIONS.md — 2026201120

1. **Generator (`csv.DictReader`) vs tam `read_csv`:** Az RAM üçün axınlı emal seçildi.
2. **Parquet (`zstd`/`snappy`) vs JSONL:** Sıxılma və sütunlu oxuma üstünlüyünə görə Parquet seçildi.
3. **DuckDB `all_varchar=True` + `replace`:** Tip qarışıqlığı və vergül xətalarının qarşısını almaq üçün seçildi.
