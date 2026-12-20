# schema-check

Validator kontrak kolom CSV/TSV ringan berbasis Python standard library untuk Termux.

## Aturan & Exit Code
- FAIL (exit=2): kolom wajib hilang, pelanggaran nullable, tipe (int, float, bool, str), enum, regex, atau unique.
- WARN (exit=1): nilai numerik di luar batas min/max.
- OK (exit=0): seluruh baris memenuhi kontrak.

## Contoh
PYTHONPATH=src python -m schema_check.cli check data/sample.csv --schema config/schema.example.json --report-json reports/latest.json --report-md reports/latest.md
