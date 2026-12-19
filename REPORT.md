# Hesabat — Həftə 1 (2026201120)

- **(a) Format səmərəliliyi:** `convert_formats.py` çıxışındakı 3 ölçmənin ortasına əsasən fayl ölçüləri, yazma, tam oxunma və `amount_num` sütun oxunma vaxtlarını bura əlavə et.
- **(b) `store` sütununda vergül:** `Bakı, Nərimanov` dəyəri CSV-də dırnaq (`"Bakı, Nərimanov"`) daxilində saxlandığı üçün `csv.DictReader` / `pandas` / `DuckDB` sütunları sürüşdürmür.
- **(c) Ədədə çevrilməyən sətirlər:** `amount` sütunundakı vergüllü onluqlar `.replace(",", ".")` ilə normallaşdırılıb; emal olunmayan sətir sayını və ümumi məbləğə təsirini qeyd et.
