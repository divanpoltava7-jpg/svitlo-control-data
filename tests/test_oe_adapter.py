import unittest
from datetime import datetime
from svitlo_data.normalize import KYIV
from svitlo_data.oe_adapter import decode

DAY = "2026-12-09"

def fixture():
    key = str(int(datetime(2026, 12, 9, tzinfo=KYIV).timestamp()))
    return {"regionId": "Poltava", "lastUpdated": "2026-12-08T22:00:00Z",
            "fact": {"data": {key: {
                f"GPV{q}.{s}": {str(h): "yes" for h in range(1, 25)}
                for q in range(1, 7) for s in (1, 2)
            }}}}

class AdapterTests(unittest.TestCase):
    def test_all_groups(self):
        p = fixture()
        for q in range(1, 7):
            for s in (1, 2):
                group = f"{q}.{s}"
                result = decode(p, DAY, group)
                self.assertEqual(result["group"], group)
                self.assertEqual(result["schedule"]["minutes"]["on"], 1440)
                self.assertFalse(result["schedule_freshness_verified"])

    def test_half_hours(self):
        p = fixture()
        hours = next(iter(p["fact"]["data"].values()))["GPV3.2"]
        for h, code in enumerate(("no", "first", "second", "mfirst", "msecond"), 1):
            hours[str(h)] = code
        result = decode(p, DAY, "3.2")
        self.assertEqual(result["schedule"]["minutes"], {"on": 1260, "off": 120, "unknown": 60})
        self.assertEqual(len(result["warnings"]), 2)
        self.assertFalse(result["schedule_freshness_verified"])

    def test_incomplete(self):
        p = fixture()
        del next(iter(p["fact"]["data"].values()))["GPV3.2"]["24"]
        with self.assertRaises(ValueError):
            decode(p, DAY, "3.2")

    def test_unknown_code(self):
        p = fixture()
        next(iter(p["fact"]["data"].values()))["GPV3.2"]["1"] = "unexpected"
        with self.assertRaises((ValueError, KeyError)):
            decode(p, DAY, "3.2")

    def test_wrong_day_and_region(self):
        p = fixture()
        with self.assertRaises(ValueError):
            decode(p, "2026-12-10", "3.2")
        p["regionId"] = "Other"
        with self.assertRaises(ValueError):
            decode(p, DAY, "3.2")
