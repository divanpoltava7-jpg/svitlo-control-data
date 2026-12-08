import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PHP = ROOT / "php/pilot_collector.php.php"

class PilotTests(unittest.TestCase):
    def test_pipeline(self):
        raw = subprocess.check_output([sys.executable, "-m", "svitlo_data.export"], cwd=ROOT)
        result = subprocess.run(["php", str(PHP)], input=raw, capture_output=True, check=True)
        data = json.loads(result.stdout)
        self.assertTrue(data["test_only"])
        self.assertFalse(data["schedule_freshness_verified"])
        self.assertEqual(data["schedule"]["minutes"], {"on":810,"off":630,"unknown":0})
        self.assertEqual(data["schedule"], json.loads(raw)["schedule"])

    def test_reject_live_and_invalid(self):
        raw = subprocess.check_output([sys.executable, "-m", "svitlo_data.export"], cwd=ROOT)
        data = json.loads(raw)
        for patch in ({"test_only":False},{"schema_version":2},{"group":"1.1"},
                      {"schedule_freshness_verified":True}):
            result = subprocess.run(["php", str(PHP)], input=json.dumps(data | patch).encode(), capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, b"")
        self.assertNotEqual(subprocess.run(["php", str(PHP)], input=b"{", capture_output=True).returncode, 0)
