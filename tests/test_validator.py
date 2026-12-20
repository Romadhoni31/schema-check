import tempfile
import unittest
from pathlib import Path

from schema_check.validator import validate_schema


class SchemaCheckTests(unittest.TestCase):
    def test_ok_and_fail_cases(self):
        schema = {
            "columns": {
                "id": {"type": "int", "nullable": False, "unique": True, "min": 1},
                "status": {"enum": ["OK", "WARN", "FAIL"]},
                "qty": {"type": "float", "min": 0, "max": 100},
            }
        }
        with tempfile.TemporaryDirectory() as td:
            ok_csv = Path(td) / "ok.csv"
            ok_csv.write_text("id,status,qty\n1,OK,10.5\n2,WARN,0\n", encoding="utf-8")
            res_ok = validate_schema(ok_csv, schema)
            self.assertEqual(res_ok["exit_code"], 0)

            warn_csv = Path(td) / "warn.csv"
            warn_csv.write_text("id,status,qty\n1,OK,250\n", encoding="utf-8")
            res_warn = validate_schema(warn_csv, schema)
            self.assertEqual(res_warn["exit_code"], 1)

            fail_csv = Path(td) / "fail.csv"
            fail_csv.write_text("id,status,qty\n1,BAD,10\n1,OK,10\n", encoding="utf-8")
            res_fail = validate_schema(fail_csv, schema)
            self.assertEqual(res_fail["exit_code"], 2)


if __name__ == "__main__":
    unittest.main()
