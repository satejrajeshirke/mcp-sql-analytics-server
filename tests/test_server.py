import unittest

from mcp_sql import SQLAnalyticsMCPServer


class TestSQLAnalyticsMCPServer(unittest.TestCase):
    def setUp(self) -> None:
        self.srv = SQLAnalyticsMCPServer()
        self.srv.conn.execute("CREATE TABLE users (id INTEGER, plan TEXT)")
        self.srv.conn.executemany("INSERT INTO users VALUES (?, ?)", [(1, "pro"), (2, "free")])

    def test_schema_and_read_query(self):
        self.assertEqual(self.srv.list_tables(), ["users"])
        res = self.srv.run_read_query("SELECT plan, COUNT(*) AS cnt FROM users GROUP BY plan")
        self.assertEqual(res["row_count"], 2)

    def test_blocks_write_queries(self):
        with self.assertRaises(ValueError):
            self.srv.run_read_query("DROP TABLE users")
        with self.assertRaises(ValueError):
            self.srv.run_read_query("SELECT 1; DELETE FROM users")


if __name__ == "__main__":
    unittest.main()
