import unittest
from svitlo_data.cek_adapter import make_adapter

class TestCek(unittest.TestCase):
    def test_decode(self):
        a = make_adapter({"1.1": {"today": {"date": "2026-12-09T00:00:00+02:00",
            "status": "ScheduleApplies", "slots": [
                {"start": 0, "end": 120, "type": "Definite"},
                {"start": 120, "end": 1440, "type": "NotPlanned"}]},
            "updatedOn": "2026-12-08T22:00:00+00:00"}})
        self.assertEqual(a["discover"](), ["1.1"])
        row = a["decode"]("2026-12-09", "1.1")
        self.assertEqual(row["operator"], "cek")
        self.assertEqual(row["schedule"]["minutes"]["off"], 120)
        self.assertFalse(row["schedule_freshness_verified"])
        with self.assertRaises(ValueError):
            a["decode"]("2026-12-10", "1.1")
    def test_wrong_group(self):
        with self.assertRaises(ValueError):
            make_adapter({"18.1": {}})
