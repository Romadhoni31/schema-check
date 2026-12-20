from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .report import render_markdown
from .validator import validate_schema


def cmd_check(args: argparse.Namespace) -> int:
    schema = json.loads(Path(args.schema).expanduser().resolve().read_text(encoding="utf-8"))
    res = validate_schema(Path(args.file), schema, delimiter=args.delimiter)
    md = render_markdown(res)

    if args.report_json:
        rj = Path(args.report_json)
        rj.parent.mkdir(parents=True, exist_ok=True)
        rj.write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    if args.report_md:
        rm = Path(args.report_md)
        rm.parent.mkdir(parents=True, exist_ok=True)
        rm.write_text(md, encoding="utf-8")

    print(md)
    return int(res["exit_code"])


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="schema-check")
    sub = p.add_subparsers(dest="command", required=True)
    ck = sub.add_parser("check", help="Validasi CSV/TSV terhadap kontrak JSON")
    ck.add_argument("file")
    ck.add_argument("--schema", required=True)
    ck.add_argument("--delimiter")
    ck.add_argument("--report-json")
    ck.add_argument("--report-md")
    ck.set_defaults(func=cmd_check)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except (FileNotFoundError, json.JSONDecodeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
