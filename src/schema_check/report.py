from __future__ import annotations

from typing import Any


def render_markdown(res: dict[str, Any]) -> str:
    lines = [
        "# Schema Check Report",
        f"- File: `{res['file']}`",
        f"- Status: **{res['status']}** (exit={res['exit_code']})",
        f"- Rows: {res['rows']} | Errors: {res['errors_count']} | Warnings: {res['warnings_count']}",
    ]
    for e in res["errors"][:15]:
        lines.append(f"- ERROR `{e['rule']}` ({e.get('column', '-')}, line {e.get('line', '-')}): {e['message']}")
    for w in res["warnings"][:15]:
        lines.append(f"- WARN `{w['rule']}` ({w.get('column', '-')}, line {w.get('line', '-')}): {w['message']}")
    return "\n".join(lines) + "\n"
