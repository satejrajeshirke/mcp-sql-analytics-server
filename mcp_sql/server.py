"""Read-only SQL analytics MCP server with schema inspection and query guardrails."""

from __future__ import annotations

import re
import sqlite3
from typing import Any, Dict, List


FORBIDDEN_SQL = re.compile(
    r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|CREATE|ATTACH|DETACH|PRAGMA|REPLACE|TRUNCATE)\b",
    re.IGNORECASE,
)


class SQLAnalyticsMCPServer:
    """Exposes MCP-style tools: list_tables, describe_table, run_read_query."""

    def __init__(self, db_path: str = ":memory:") -> None:
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row

    def list_tables(self) -> List[str]:
        rows = self.conn.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
        ).fetchall()
        return [r["name"] for r in rows]

    def describe_table(self, table_name: str) -> List[Dict[str, Any]]:
        if not re.match(r"^[a-zA-Z_][a-zA-Z0-9_]*$", table_name):
            raise ValueError("Invalid table name")
        rows = self.conn.execute(f"PRAGMA table_info({table_name})").fetchall()
        return [{"name": r["name"], "type": r["type"], "notnull": bool(r["notnull"])} for r in rows]

    def run_read_query(self, sql: str, limit: int = 100) -> Dict[str, Any]:
        cleaned = sql.strip().rstrip(";")
        if not cleaned.lower().startswith(("select", "with")):
            raise ValueError("Only SELECT / WITH read-only queries are allowed")
        if FORBIDDEN_SQL.search(cleaned):
            raise ValueError("Forbidden SQL keyword detected")
        if ";" in cleaned:
            raise ValueError("Multiple SQL statements are not allowed")

        wrapped = f"SELECT * FROM ({cleaned}) LIMIT {int(limit)}"
        cur = self.conn.execute(wrapped)
        columns = [d[0] for d in cur.description] if cur.description else []
        rows = [dict(r) for r in cur.fetchall()]
        return {"columns": columns, "row_count": len(rows), "rows": rows}
