import json
import os
import unittest

from az_gov_mcp import server


def tool_text(resp):
    return json.loads(resp["result"]["content"][0]["text"])


class Offline(unittest.TestCase):
    def test_initialize(self):
        r = server.handle({"jsonrpc": "2.0", "id": 1, "method": "initialize"})
        self.assertEqual(r["result"]["serverInfo"]["name"], "az-gov-mcp")

    def test_tools_list_has_all_eight(self):
        names = {t["name"] for t in server.handle({"id": 2, "method": "tools/list"})["result"]["tools"]}
        self.assertEqual(len(names), 8)
        self.assertIn("eqanun_madde", names)
        self.assertIn("olke_adi", names)

    def test_notification_gets_no_reply(self):
        self.assertIsNone(server.handle({"method": "notifications/initialized"}))

    def test_olke_adi_returns_single_entries(self):
        out = tool_text(server.handle({"id": 3, "method": "tools/call",
                                       "params": {"name": "olke_adi", "arguments": {"ad": "Keniya"}}}))
        self.assertGreaterEqual(out["tapilan"], 1)
        self.assertIn("Keniya", out["neticeler"][0]["tam_ad"])

    def test_foreign_host_refused(self):
        out = tool_text(server.handle({"id": 4, "method": "tools/call",
                                       "params": {"name": "mfa_metn", "arguments": {"url": "https://example.com/"}}}))
        self.assertIn("xeta", out)

    def test_unknown_tool(self):
        out = tool_text(server.handle({"id": 5, "method": "tools/call", "params": {"name": "nope"}}))
        self.assertIn("xeta", out)


@unittest.skipUnless(os.environ.get("AZ_GOV_MCP_LIVE"), "set AZ_GOV_MCP_LIVE=1 to hit e-qanun.az")
class Live(unittest.TestCase):
    def test_constitution_article_1(self):
        out = tool_text(server.handle({"id": 6, "method": "tools/call",
                                       "params": {"name": "eqanun_madde",
                                                  "arguments": {"framework_id": 897, "madde": "1"}}}))
        self.assertIn("metn", out)


if __name__ == "__main__":
    unittest.main()
