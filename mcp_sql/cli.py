"""Runnable CLI example for SQLAnalyticsMCPServer."""

from __future__ import annotations

import json
from .server import SQLAnalyticsMCPServer


def main() -> None:
    srv = SQLAnalyticsMCPServer()
    srv.conn.execute("CREATE TABLE sales (region TEXT, revenue REAL)")
    srv.conn.executemany(
        "INSERT INTO sales VALUES (?, ?)",
        [("APAC", 1200.0), ("US", 2400.0), ("APAC", 800.0)],
    )
    print("Tables:", srv.list_tables())
    print("Schema:", srv.describe_table("sales"))
    res = srv.run_read_query("SELECT region, SUM(revenue) AS total FROM sales GROUP BY region ORDER BY total DESC")
    print("Query result:", json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
