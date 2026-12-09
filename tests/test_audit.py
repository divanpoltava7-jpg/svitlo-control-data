import unittest
from datetime import datetime
from svitlo_data.normalize import KYIV
from svitlo_data.audit import audit

class AuditTests(unittest.TestCase):
    def test_partial_pilot(self):
        catalog = {"operators": [{"region": "poltava", "id": "poltavaoblenergo"},
                                 {"region": "sumy", "id": "sumyoblenergo"}]}
        key = str(int(datetime(2026, 12, 9, tzinfo=KYIV).timestamp()))
        payload = {"regionId": "Poltava", "lastUpdated": "2026-12-08T22:00:00Z",
                   "fact": {"data": {key: {"GPV3.2": {str(h): "yes" for h in range(1,25)}}}}}
        report = audit(catalog, payload, "2026-12-09")
        self.assertTrue(report["test_only"])
        pilot, other = report["operators"]
        self.assertEqual(len(pilot["groups"]), 1)
        self.assertEqual(len(pilot["errors"]), 11)
        self.assertFalse(pilot["groups"][0]["schedule_freshness_verified"])
        self.assertEqual(other["status"], "not_connected")
        self.assertEqual(other["groups"], [])
