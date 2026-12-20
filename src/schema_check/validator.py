from __future__ import annotations

import csv
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


def _detect_delimiter(path: Path) -> str:
    return "\t" if path.suffix.lower() == ".tsv" else ","


def _check_type(val: str, expected: str) -> tuple[bool, float | None]:
    if expected == "str":
        return True, None
    if expected == "bool":
        return val.strip().lower() in {"true", "false", "1", "0", "yes", "no"}, None
    if expected == "int":
        try:
            n = int(val.strip())
            return True, float(n)
        except ValueError:
            return False, None
    if expected == "float":
        try:
            f = float(val.strip())
            if f != f or f in (float("inf"), float("-inf")):
                return False, None
            return True, f
        except ValueError:
            return False, None
    return True, None


def validate_schema(
    path: Path,
    schema: dict[str, Any],
    delimiter: str | None = None,
) -> dict[str, Any]:
    resolved = path.expanduser().resolve()
    if not resolved.is_file():
        raise FileNotFoundError(f"File tidak ditemukan: {resolved}")

    sep = delimiter or _detect_delimiter(resolved)
    col_rules: dict[str, dict[str, Any]] = schema.get("columns") or {}
    compiled_regex = {
        col: re.compile(rule["regex"])
        for col, rule in col_rules.items()
        if rule.get("regex")
    }

    errors: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []
    seen_unique: dict[str, set[str]] = {
        col: set() for col, rule in col_rules.items() if rule.get("unique")
    }

    headers: list[str] = []
    row_count = 0

    with resolved.open("r", encoding="utf-8-sig", newline="") as fh:
        reader = csv.reader(fh, delimiter=sep)
        for lineno, row in enumerate(reader, start=1):
            if lineno == 1:
                headers = [h.strip() for h in row]
                header_set = set(headers)
                for col, rule in col_rules.items():
                    if col not in header_set and not rule.get("optional", False):
                        errors.append({"rule": "missing_column", "column": col, "message": f"Kolom wajib '{col}' tidak ada"})
                continue

            row_count += 1
            idx_map = {headers[i]: row[i] for i in range(min(len(headers), len(row)))}

            for col, rule in col_rules.items():
                if col not in idx_map:
                    continue
                raw = idx_map[col]
                val = raw.strip()

                if val == "":
                    if not rule.get("nullable", True):
                        errors.append({"rule": "null_violation", "line": lineno, "column": col, "message": f"Baris {lineno} kolom '{col}' kosong"})
                    continue

                if col in seen_unique:
                    if val in seen_unique[col]:
                        errors.append({"rule": "unique_violation", "line": lineno, "column": col, "message": f"Baris {lineno} kolom '{col}' duplikat: '{val}'"})
                    else:
                        seen_unique[col].add(val)

                expected_type = rule.get("type", "str")
                ok_type, num_val = _check_type(val, expected_type)
                if not ok_type:
                    errors.append({"rule": "type_mismatch", "line": lineno, "column": col, "message": f"Baris {lineno} kolom '{col}' bukan {expected_type}: '{val}'"})
                    continue

                enum_vals = rule.get("enum")
                if enum_vals is not None and val not in set(str(x) for x in enum_vals):
                    errors.append({"rule": "enum_violation", "line": lineno, "column": col, "message": f"Baris {lineno} kolom '{col}' di luar enum: '{val}'"})

                rx = compiled_regex.get(col)
                if rx is not None and not rx.match(val):
                    errors.append({"rule": "regex_violation", "line": lineno, "column": col, "message": f"Baris {lineno} kolom '{col}' gagal regex: '{val}'"})

                if num_val is not None:
                    if "min" in rule and num_val < float(rule["min"]):
                        warnings.append({"rule": "below_min", "line": lineno, "column": col, "message": f"Baris {lineno} kolom '{col}' ({num_val}) < min ({rule['min']})"})
                    if "max" in rule and num_val > float(rule["max"]):
                        warnings.append({"rule": "above_max", "line": lineno, "column": col, "message": f"Baris {lineno} kolom '{col}' ({num_val}) > max ({rule['max']})"})

    if errors:
        status, exit_code = "FAIL", 2
    elif warnings:
        status, exit_code = "WARN", 1
    else:
        status, exit_code = "OK", 0

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "file": str(resolved),
        "status": status,
        "exit_code": exit_code,
        "rows": row_count,
        "errors_count": len(errors),
        "warnings_count": len(warnings),
        "errors": errors,
        "warnings": warnings,
    }
