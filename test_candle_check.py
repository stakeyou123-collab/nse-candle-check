import unittest
from io import StringIO
from pathlib import Path
from candle_check import audit, grid

DATA = Path(__file__).with_name("sample.csv").read_text()


class AuditTests(unittest.TestCase):
    def test_counts(self):
        self.assertEqual([len(grid(n)) for n in (5, 15, 30, 60)], [75, 25, 13, 7])

    def test_complete(self):
        self.assertEqual(audit(StringIO(DATA), 60), [])

    def test_utc(self):
        self.assertEqual(audit(StringIO(DATA.replace("09:15", "03:45+00:00")), 60), [])

    def test_missing(self):
        self.assertEqual(audit(StringIO(DATA.rsplit("2026", 1)[0]), 60),
                         ["2026-12-14: missing 15:15 IST"])

    def test_errors(self):
        for old, new, label in [
            ("10:15", "09:15", "duplicate"), ("10:15", "09:16", "off grid"),
            ("102", "95", "OHLC"), ("200", "-1", "volume"),
            ("200", "NaN", "nonfinite"), ("09:15", "12:15", "out of order")]:
            with self.subTest(label=label):
                self.assertIn(label, " ".join(audit(StringIO(DATA.replace(old, new)), 60)))

    def test_bad_header(self):
        with self.assertRaises(ValueError):
            audit(StringIO("price"))
