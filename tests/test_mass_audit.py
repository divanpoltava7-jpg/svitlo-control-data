import unittest
from svitlo_data.mass_audit import audit_all

class MassAuditTests(unittest.TestCase):
    def test_all_operators_and_dates(self):
        catalog = {"operators": [{"region": "a", "id": "a"}, {"region": "b", "id": "b"}, {"region": "b", "id": "c"}]}
        def adapter(op):
            return {"discover": lambda: ["1.1", "2.2", "1.1"],
                    "decode": lambda day, group: {"operator": op, "group": group}}
        report = audit_all(catalog, {"a": adapter("a"), "b": adapter("b")}, ["2026-12-09", "2026-12-10"])
        self.assertEqual(report["summary"], {"regions": 2, "operators": 3, "groups_discovered": 4, "errors": 0})
        self.assertEqual(len(report["operators"][1]["groups"][0]["days"]), 2)
        self.assertEqual(report["operators"][2]["status"], "not_connected")
        self.assertFalse(report["production_ready"])
    def test_identity_and_discovery_failure(self):
        catalog = {"operators": [{"region": "a", "id": "a"}, {"region": "b", "id": "b"}]}
        report = audit_all(catalog, {"a": {"discover": lambda: [], "decode": None},
                                    "b": {"discover": lambda: ["1"], "decode": lambda d,g: {"operator": "a", "group": g}}}, ["2026-12-09"])
        self.assertEqual(report["summary"]["errors"], 2)
        self.assertEqual(report["operators"][1]["groups"][0]["days"]["2026-12-09"]["quality"], "missing_or_invalid")
