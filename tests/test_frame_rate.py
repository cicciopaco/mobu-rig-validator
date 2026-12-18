# tests/test_frame_rate.py -- written BEFORE check_frame_rate exists.
# Run from the repo root:  python -m unittest discover -s tests -t .

import unittest

from core.results import CheckResult
from core.workscene_checks import check_frame_rate


class TestCheckFrameRate(unittest.TestCase):

    def test_returns_a_check_result_with_the_check_id(self):
        result = check_frame_rate(30.0, 30)
        self.assertIsInstance(result, CheckResult)
        self.assertEqual(result.check, "C1 frame rate")

    def test_matching_rate_passes(self):
        for actual in (30, 30.0):
            with self.subTest(actual=actual):
                result = check_frame_rate(actual, 30)
                self.assertTrue(result.passed)
                self.assertIn("30 fps", result.message)

    def test_wrong_rates_fail_and_the_message_names_both_rates(self):
        for actual in (24.0, 29.97, 60.0, 72.0):
            with self.subTest(actual=actual):
                result = check_frame_rate(actual, 30)
                self.assertFalse(result.passed)
                self.assertIn("%g fps" % actual, result.message)
                self.assertIn("30 fps", result.message)

    def test_ntsc_rate_is_not_accepted_as_30(self):
        self.assertFalse(check_frame_rate(29.97, 30).passed)

    def test_message_does_not_show_a_pointless_decimal(self):
        self.assertIn("72 fps", check_frame_rate(72.0, 30).message)
        self.assertNotIn("72.0", check_frame_rate(72.0, 30).message)

    def test_tolerance_is_0_001(self):
        self.assertTrue(check_frame_rate(30.0005, 30).passed)
        self.assertTrue(check_frame_rate(29.9995, 30).passed)
        self.assertFalse(check_frame_rate(30.002, 30).passed)
        self.assertFalse(check_frame_rate(29.998, 30).passed)

    def test_expected_rate_comes_from_the_caller(self):
        self.assertTrue(check_frame_rate(24.0, 24).passed)
        self.assertFalse(check_frame_rate(30.0, 24).passed)


if __name__ == "__main__":
    unittest.main()
