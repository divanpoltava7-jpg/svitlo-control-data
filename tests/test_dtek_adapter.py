import unittest
from svitlo_data.dtek_adapter import REGISTRY, make_adapter

class DtekTests(unittest.TestCase):
    def test_registry(self):
        for operator, region in REGISTRY.items():
            hours = {str(i): "first" for i in range(1,25)}
            payload = {"regionId": region, "lastUpdated": "2026-12-09T01:41:10Z",
                       "lastUpdateStatus": {"ok": True, "status": "parsed"},
                       "fact": {"update": "08.12.2026 21:52", "data": {
                           "1796767200": {"GPV60.1": hours, "GPV1001.1": hours}}},
                       "attention": {"text": "Emergency notice"}}
            adapter = make_adapter(operator, payload)
            self.assertEqual(adapter["discover"](), ["60.1"])
            row = adapter["decode"]("2026-12-09", "60.1")
            self.assertEqual(row["operator"], operator)
            self.assertEqual(row["schedule"]["minutes"]["off"], 720)
            self.assertIsNone(row["source_updated_at"])
            self.assertFalse(row["schedule_freshness_verified"])
            self.assertEqual(row["attention"], "Emergency notice")
            with self.assertRaises(ValueError):
                adapter["decode"]("2026-12-09", "1001.1")
            payload["lastUpdateStatus"]["ok"] = False
            with self.assertRaises(ValueError):
                make_adapter(operator, payload)
