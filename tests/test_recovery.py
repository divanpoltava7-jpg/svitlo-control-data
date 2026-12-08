import unittest
import tempfile
from pathlib import Path
from datetime import datetime, timedelta, timezone
from svitlo_data.recovery import recover

KEY = ("poltavaoblenergo", "3.2", "2026-12-08")
NOW = datetime(2026, 12, 8, 10, tzinfo=timezone.utc)

class RecoveryTests(unittest.TestCase):
    def test_restart_and_expiry(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "snapshot.json"
            candidate = dict(identity=KEY, fetched_at=NOW.isoformat(),
                valid_until=(NOW+timedelta(hours=3)).isoformat(),
                provenance_verified=True, coverage_verified=True,
                schedule={"intervals":[]})
            def run(current, minutes):
                return recover(p, current, identity=KEY,
                    now=NOW+timedelta(minutes=minutes), max_fetch_age=timedelta(hours=1))
            self.assertEqual(run(candidate,0)["source"], "current")
            self.assertEqual(run(None,20)["source"], "fallback")
            self.assertEqual(run(dict(candidate, fetched_at="invalid"),30)["source"], "fallback")
            self.assertIsNone(run(None,61)["schedule"])
            self.assertEqual(run(None,61)["status"], "stale")
            self.assertEqual(run(dict(candidate, fetched_at=(NOW+timedelta(minutes=62)).isoformat()),62)["source"], "current")
