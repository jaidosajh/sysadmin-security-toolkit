import sys
import unittest
from pathlib import Path
from datetime import datetime, timezone
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/python"))
from tls_monitor import assess

class TLSMonitorTests(unittest.TestCase):
    def test_thresholds(self):
        now = datetime(2026, 1, 1, tzinfo=timezone.utc)
        for expiry, expected in [("Jan  2 00:00:00 2026 GMT", "warning"),
                                 ("Mar  1 00:00:00 2026 GMT", "ok"),
                                 ("Dec 31 00:00:00 2025 GMT", "expired")]:
            with self.subTest(expiry=expiry):
                self.assertEqual(assess({"notAfter": expiry}, now, 30)["status"], expected)
