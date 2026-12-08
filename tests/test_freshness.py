import unittest
from datetime import datetime, timedelta, timezone
from svitlo_data.freshness import assess_freshness

NOW = datetime(2026, 12, 8, 12, tzinfo=timezone.utc)

class FreshnessTests(unittest.TestCase):
    def check(self, **overrides):
        args = dict(now=NOW, fetched_at=NOW-timedelta(minutes=10),
                    valid_until=NOW+timedelta(hours=2),
                    max_fetch_age=timedelta(minutes=30), coverage_verified=True)
        args.update(overrides)
        return assess_freshness(**args)

    def test_fresh(self):
        self.assertEqual(self.check(), "fresh")

    def test_expired(self):
        self.assertEqual(self.check(valid_until=NOW), "stale")

    def test_old_fetch(self):
        self.assertEqual(self.check(fetched_at=NOW-timedelta(minutes=31)), "stale")

    def test_unknown_validity(self):
        self.assertEqual(self.check(valid_until=None), "unknown")

    def test_unverified(self):
        self.assertEqual(self.check(coverage_verified=False), "unknown")

    def test_future_fetch(self):
        self.assertEqual(self.check(fetched_at=NOW+timedelta(seconds=1)), "unknown")

    def test_naive(self):
        with self.assertRaises(ValueError):
            self.check(fetched_at=NOW.replace(tzinfo=None))

    def test_invalid_age(self):
        with self.assertRaises(ValueError):
            self.check(max_fetch_age=timedelta(0))
