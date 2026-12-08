import unittest
from svitlo_data.fallback import select_schedule

KEY = ("poltavaoblenergo", "3.2", "2026-12-08")

def candidate(freshness="fresh", **extra):
    return dict(identity=KEY, provenance_verified=True, coverage_verified=True,
                schedule={"intervals": []}, freshness=freshness) | extra

class FallbackTests(unittest.TestCase):
    def test_current(self):
        self.assertEqual(select_schedule(candidate(), candidate(), identity=KEY)["source"], "current")
    def test_fallback(self):
        self.assertEqual(select_schedule(None, candidate(), identity=KEY)["source"], "fallback")
    def test_stale(self):
        result = select_schedule(None, candidate("stale"), identity=KEY)
        self.assertIsNone(result["schedule"])
        self.assertIn("last_known_schedule", result)
    def test_wrong_identity(self):
        self.assertEqual(select_schedule(None, candidate(identity=("other","3.2",KEY[2])), identity=KEY)["status"], "unknown")
    def test_unverified(self):
        self.assertEqual(select_schedule(candidate(provenance_verified=False), candidate(coverage_verified=False), identity=KEY)["status"], "unknown")
    def test_unknown(self):
        self.assertEqual(select_schedule(None, candidate("unknown"), identity=KEY)["status"], "unknown")
