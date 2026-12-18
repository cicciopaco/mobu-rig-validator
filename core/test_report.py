# tests/test_report.py -- written BEFORE core/report.py.
# Run from the repo root:  python -m unittest discover -s tests -t .

import unittest

from core.results import CheckResult
from core.report import format_report


class TestFormatReport(unittest.TestCase):

    def test_pass_line(self):
        text = format_report([CheckResult("C3 take names", True, "No take name contains whitespace.")])
        self.assertIn("[PASS] C3 take names: No take name contains whitespace.", text)

    def test_fail_line(self):
        text = format_report([CheckResult("C3 take names", False, 'Take names contain whitespace: "Take 001"')])
        self.assertIn('[FAIL] C3 take names: Take names contain whitespace: "Take 001"', text)

    def test_summary_counts(self):
        results = [CheckResult("A", True, "ok"), CheckResult("B", False, "bad"), CheckResult("C", True, "ok")]
        self.assertIn("2 of 3 checks passed", format_report(results))

    def test_results_keep_their_order(self):
        text = format_report([CheckResult("B", True, "x"), CheckResult("A", True, "y")])
        self.assertLess(text.index("B:"), text.index("A:"))

    def test_no_results(self):
        self.assertIn("0 of 0 checks passed", format_report([]))


if __name__ == "__main__":
    unittest.main()
