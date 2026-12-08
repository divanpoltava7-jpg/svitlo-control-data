import tempfile
import unittest
from pathlib import Path
from svitlo_data.storage import load_snapshot, save_snapshot

class StorageTests(unittest.TestCase):
    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "cache" / "schedule.json"
            save_snapshot(p, {"operator": "Полтава", "intervals": []})
            self.assertEqual(load_snapshot(p)["operator"], "Полтава")
            save_snapshot(p, {"revision": 2})
            self.assertEqual(load_snapshot(p), {"revision": 2})
            self.assertEqual(list(p.parent.iterdir()), [p])

    def test_missing_corrupt_and_nonobject(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "schedule.json"
            self.assertIsNone(load_snapshot(p))
            for raw in ("{", "[]", "null"):
                p.write_text(raw)
                self.assertIsNone(load_snapshot(p))

    def test_invalid_update_preserves_previous(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "schedule.json"
            save_snapshot(p, {"revision": 1})
            with self.assertRaises(ValueError):
                save_snapshot(p, {"invalid": float("nan")})
            self.assertEqual(load_snapshot(p), {"revision": 1})
