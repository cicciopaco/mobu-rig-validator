# tests/test_values.py -- written BEFORE core/values.py exists.
# Run from the repo root:  python -m unittest discover -s tests -t .
#
# MotionBuilder sometimes returns a plain value and sometimes a property object
# that holds it in .Data. The adapter must accept both.

import unittest

from core.values import as_bool, unwrap


class Prop:
    """Stands in for a PYFBSDK property object."""
    def __init__(self, data):
        self.Data = data


class TestUnwrap(unittest.TestCase):

    def test_plain_values_are_returned_unchanged(self):
        for value in (True, False, 0, 30.0, "name", None):
            with self.subTest(value=value):
                self.assertEqual(unwrap(value), value)

    def test_property_objects_give_their_data(self):
        for value in (True, False, 72.0, "name"):
            with self.subTest(value=value):
                self.assertEqual(unwrap(Prop(value)), value)


class TestAsBool(unittest.TestCase):

    def test_plain_booleans(self):
        self.assertTrue(as_bool(True))
        self.assertFalse(as_bool(False))

    def test_property_objects_holding_booleans(self):
        self.assertTrue(as_bool(Prop(True)))
        self.assertFalse(as_bool(Prop(False)))

    def test_numbers_follow_python_truthiness(self):
        self.assertTrue(as_bool(1))
        self.assertFalse(as_bool(0))
        self.assertTrue(as_bool(Prop(1)))
        self.assertFalse(as_bool(Prop(0)))

    def test_none_is_false(self):
        self.assertFalse(as_bool(None))
        self.assertFalse(as_bool(Prop(None)))

    def test_result_is_always_a_real_bool(self):
        for value in (True, 1, Prop(True), Prop(1), None, Prop(0)):
            with self.subTest(value=value):
                self.assertIsInstance(as_bool(value), bool)


if __name__ == "__main__":
    unittest.main()
