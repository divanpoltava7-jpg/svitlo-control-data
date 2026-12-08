import unittest
from svitlo_data.normalize import normalize_day

DAY = "2026-12-08"
OFF = [{"start": a, "end": b, "state": "off"} for a,b in [
    ("04:30","06:30"), ("10:30","14:00"), ("16:30","20:00"), ("22:30","24:00")]]

class NormalizeTests(unittest.TestCase):
    def test_reference(self):
        self.assertEqual(normalize_day(DAY, OFF, complete_off_only=True)["minutes"],
                         {"on":810,"off":630,"unknown":0})
    def test_unknown(self):
        self.assertEqual(normalize_day(DAY, OFF)["minutes"], {"on":0,"off":630,"unknown":810})
    def test_empty(self):
        self.assertEqual(normalize_day(DAY, [])["minutes"]["unknown"], 1440)
    def test_overlap(self):
        with self.assertRaises(ValueError):
            normalize_day(DAY, OFF + OFF)
    def test_midnight(self):
        self.assertEqual(normalize_day(DAY, OFF)["intervals"][-1]["end_utc"], "2026-12-08T22:00:00+00:00")
    def test_dst(self):
        self.assertEqual(normalize_day("2026-03-29", [])["minutes"]["unknown"], 1380)
        self.assertEqual(normalize_day("2026-10-25", [])["minutes"]["unknown"], 1500)
    def test_invalid(self):
        for row in [{"start":"24:00","end":"01:00","state":"off"}, {"start":"01:00","end":"02:00","state":"maybe"}]:
            with self.assertRaises(ValueError):
                normalize_day(DAY, [row])
