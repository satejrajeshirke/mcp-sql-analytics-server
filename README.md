# MCP SQL Analytics Server

Read-only SQL analytics MCP server with schema inspection, query guardrails (blocking writes/DDL/multi-statement injection), and structured JSON results.

## Setup

```bash
cd mcp-sql-analytics-server
python -m unittest discover -s tests
```

## Runnable Example

```bash
python -m mcp_sql.cli
```
