import unittest
from svitlo_data.oe_adapter import REGISTRY, make_adapter
from svitlo_data.mass_audit import audit_all

class RegistryTests(unittest.TestCase):
    def test_all_regions(self):
        adapters = {}
        catalog = {"operators": []}
        for operator, (_, region) in REGISTRY.items():
            catalog["operators"].append({"region": region, "id": operator})
            payload = {"regionId": region, "lastUpdated": "2026-12-08T22:00:00Z",
                       "fact": {"data": {"1796767200": {"GPV1.1": {str(i): "yes" for i in range(1,25)}}}}}
            adapters[operator] = make_adapter(operator, payload)
        report = audit_all(catalog, adapters, ["2026-12-09"])
        self.assertEqual(report["summary"]["operators"], 12)
        self.assertEqual(report["summary"]["groups_discovered"], 12)
        self.assertEqual(report["summary"]["errors"], 0)
        self.assertFalse(report["production_ready"])
    def test_wrong_region(self):
        with self.assertRaises(ValueError):
            make_adapter("lvivoblenergo", {"regionId": "Poltava"})
