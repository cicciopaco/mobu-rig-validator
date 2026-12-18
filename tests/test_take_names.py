# tests/test_take_names.py -- written BEFORE the implementation (WORKFLOW rule 3).
# Run from the repo root:  python -m unittest discover -s tests -t .

import unittest

from core.results import CheckResult
from core.workscene_checks import check_take_names


class TestCheckTakeNames(unittest.TestCase):

    def test_returns_a_check_result_with_the_check_id(self):
        result = check_take_names(["T-Pose"])
        self.assertIsInstance(result, CheckResult)
        self.assertEqual(result.check, "C3 take names")

    def test_names_without_whitespace_pass(self):
        for names in (["T-Pose"], ["Walk_01", "Run-02", "idle.loop", "Jump01"]):
            with self.subTest(names=names):
                self.assertTrue(check_take_names(names).passed)

    def test_default_take_name_fails(self):
        result = check_take_names(["Take 001"])
        self.assertFalse(result.passed)
        self.assertIn("Take 001", result.message)

    def test_message_lists_only_the_offending_names(self):
        result = check_take_names(["Walk_01", "Run 02", "Idle"])
        self.assertFalse(result.passed)
        self.assertIn("Run 02", result.message)
        self.assertNotIn("Walk_01", result.message)
        self.assertNotIn("Idle", result.message)

    def test_every_offender_is_listed(self):
        result = check_take_names(["a b", "c", "d e"])
        self.assertIn("a b", result.message)
        self.assertIn("d e", result.message)

    def test_any_kind_of_whitespace_fails(self):
        for name in ("Walk\t01", "Walk\u00a001", "Walk\n01", " Walk", "Walk ", "Walk  01"):
            with self.subTest(name=repr(name)):
                self.assertFalse(check_take_names([name]).passed)

    def test_offenders_are_listed_in_alphabetical_order(self):
        result = check_take_names(["b c", "a b"])
        self.assertLess(result.message.index("a b"), result.message.index("b c"))

    def test_same_input_gives_the_same_result(self):
        names = ["b c", "ok", "a b"]
        self.assertEqual(check_take_names(names), check_take_names(list(names)))

    def test_input_is_not_modified(self):
        names = ["b c", "a b"]
        check_take_names(names)
        self.assertEqual(names, ["b c", "a b"])

    def test_empty_list_passes(self):
        # MotionBuilder scenes always have a take, so this cannot happen in
        # practice; the check must simply not crash or report a false failure.
        self.assertTrue(check_take_names([]).passed)


if __name__ == "__main__":
    unittest.main()
