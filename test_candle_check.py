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


class ClosingTimesTests(unittest.TestCase):
    def test_full_sessions(self):
        for interval in (5, 15, 30, 60):
            with self.subTest(interval=interval):
                ends = [*range(555 + interval, 930, interval), 930]
                rows = [DATA.splitlines()[0]]
                for minute in ends:
                    rows.append(f"2026-12-14 {minute//60:02}:{minute%60:02},1,1,1,1,0")
                self.assertEqual(audit(StringIO("\n".join(rows)), interval, close_times=True), [])

    def test_truncated_final_bar(self):
        data = "\n".join(DATA.splitlines()[:1] + DATA.splitlines()[2:])
        self.assertEqual(audit(StringIO(data), 60, close_times=True),
                         ["2026-12-14: missing 15:30 IST"])

    def test_open_is_not_close(self):
        self.assertIn("line 2: outside session or off grid",
                      audit(StringIO(DATA), 60, close_times=True))

    def test_multiple_days(self):
        second = DATA.split("\n", 1)[1].replace("12-14", "12-15")
        self.assertEqual(audit(StringIO(DATA + second), 60), [])


class CommandTests(unittest.TestCase):
    def run_cli(self, *options):
        import subprocess
        import sys
        return subprocess.run([sys.executable, "candle_check.py", "sample.csv", *options],
                              cwd=Path(__file__).parent, capture_output=True, text=True)

    def test_json_success(self):
        import json
        result = self.run_cli("--minutes", "60", "--json")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout),
                         {"ok": True, "minutes": 60, "timestamp": "open", "issues": []})

    def test_json_findings(self):
        import json
        result = self.run_cli("--minutes", "60", "--json", "--close-times")
        self.assertEqual(result.returncode, 1)
        report = json.loads(result.stdout)
        self.assertFalse(report["ok"])
        self.assertIn("2026-12-14: missing 15:30 IST", report["issues"])

    def test_unsupported_interval(self):
        self.assertEqual(self.run_cli("--minutes", "10").returncode, 2)
