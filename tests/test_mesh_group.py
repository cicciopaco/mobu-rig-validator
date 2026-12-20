# tests/test_mesh_group.py -- written BEFORE check_mesh_group exists.
# Run from the repo root:  python -m unittest discover -s tests -t .
#
# Data model: groups = list of dicts with keys name, show, pickable,
# transformable, members (list of names). bound_meshes = list of mesh names.

import unittest

from core.results import CheckResult
from core.workscene_checks import check_mesh_group

NAME = "character mesh"
MESHES = ["Alpha_Surface", "Alpha_Joints"]


def group(name=NAME, show=True, pickable=False, transformable=False, members=None):
    return {"name": name, "show": show, "pickable": pickable,
            "transformable": transformable,
            "members": list(MESHES) if members is None else members}


class TestCheckMeshGroup(unittest.TestCase):

    def test_returns_a_check_result_with_the_check_id(self):
        result = check_mesh_group([group()], MESHES, NAME)
        self.assertIsInstance(result, CheckResult)
        self.assertEqual(result.check, "C2 mesh group")

    def test_good_scene_passes(self):
        result = check_mesh_group([group()], MESHES, NAME)
        self.assertTrue(result.passed)
        self.assertIn(NAME, result.message)

    def test_no_bound_meshes_needs_no_group(self):
        for groups in ([], [group(members=[])], [group(pickable=True, transformable=True)]):
            with self.subTest(groups=groups):
                result = check_mesh_group(groups, [], NAME)
                self.assertTrue(result.passed)
                self.assertIn("No bound meshes", result.message)

    def test_missing_group_fails(self):
        result = check_mesh_group([], MESHES, NAME)
        self.assertFalse(result.passed)
        self.assertIn('Group "character mesh" not found', result.message)

    def test_name_must_match_exactly_and_the_message_hints_at_the_case(self):
        result = check_mesh_group([group(name="Character Mesh")], MESHES, NAME)
        self.assertFalse(result.passed)
        self.assertIn('not found', result.message)
        self.assertIn('"Character Mesh"', result.message)

    def test_a_name_with_trailing_space_is_not_a_match(self):
        self.assertFalse(check_mesh_group([group(name="character mesh ")], MESHES, NAME).passed)

    def test_two_groups_with_the_name_fail(self):
        result = check_mesh_group([group(), group()], MESHES, NAME)
        self.assertFalse(result.passed)
        self.assertIn("2 groups", result.message)

    def test_meshes_missing_from_the_group_are_named_and_only_those(self):
        result = check_mesh_group([group(members=["Alpha_Surface"])], MESHES, NAME)
        self.assertFalse(result.passed)
        self.assertIn("Alpha_Joints", result.message)
        self.assertNotIn("Alpha_Surface", result.message)

    def test_missing_meshes_are_listed_in_alphabetical_order(self):
        result = check_mesh_group([group(members=[])], ["b_mesh", "a_mesh"], NAME)
        self.assertLess(result.message.index("a_mesh"), result.message.index("b_mesh"))

    def test_extra_members_that_are_not_bound_meshes_are_ignored(self):
        result = check_mesh_group([group(members=MESHES + ["some_prop"])], MESHES, NAME)
        self.assertTrue(result.passed)

    def test_a_bound_mesh_in_another_group_fails_and_the_group_is_named(self):
        other = group(name="proxy", members=["Alpha_Surface"])
        result = check_mesh_group([other, group()], MESHES, NAME)
        self.assertFalse(result.passed)
        self.assertIn("Alpha_Surface", result.message)
        self.assertIn("proxy", result.message)
        self.assertNotIn("Alpha_Joints", result.message)

    def test_every_other_group_of_a_mesh_is_listed_in_alphabetical_order(self):
        groups = [group(), group(name="selection", members=["Alpha_Surface"]),
                  group(name="proxy", members=["Alpha_Surface", "Alpha_Joints"])]
        result = check_mesh_group(groups, MESHES, NAME)
        self.assertLess(result.message.index("proxy"), result.message.index("selection"))
        self.assertLess(result.message.index("Alpha_Joints"), result.message.index("Alpha_Surface"))

    def test_a_model_that_is_not_a_bound_mesh_may_be_in_other_groups(self):
        other = group(name="proxy", members=["some_prop"])
        self.assertTrue(check_mesh_group([other, group()], MESHES, NAME).passed)

    def test_an_empty_other_group_is_fine(self):
        self.assertTrue(check_mesh_group([group(name="proxy", members=[]), group()], MESHES, NAME).passed)

    def test_missing_from_the_group_and_in_another_group_are_both_reported(self):
        groups = [group(name="proxy", members=["Alpha_Joints"]), group(members=["Alpha_Surface"])]
        result = check_mesh_group(groups, MESHES, NAME)
        self.assertFalse(result.passed)
        self.assertIn("not in group", result.message)
        self.assertIn("also in other groups", result.message)

    def test_problems_are_reported_in_a_fixed_order(self):
        groups = [group(name="proxy", members=["Alpha_Surface"]),
                  group(members=[], pickable=True)]
        text = check_mesh_group(groups, MESHES, NAME).message
        self.assertLess(text.index("not in group"), text.index("also in other groups"))
        self.assertLess(text.index("also in other groups"), text.index("pickable"))

    def test_each_wrong_flag_fails_and_is_named(self):
        cases = (("show", False, "visible"),
                 ("pickable", True, "pickable"),
                 ("transformable", True, "transformable"))
        for key, value, word in cases:
            with self.subTest(flag=key):
                result = check_mesh_group([group(**{key: value})], MESHES, NAME)
                self.assertFalse(result.passed)
                self.assertIn(word, result.message)

    def test_a_correct_flag_is_not_mentioned_as_a_problem(self):
        result = check_mesh_group([group(pickable=True)], MESHES, NAME)
        self.assertNotIn("transformable", result.message)
        self.assertNotIn("visible", result.message)

    def test_several_problems_are_reported_together(self):
        result = check_mesh_group([group(members=["Alpha_Surface"], pickable=True)], MESHES, NAME)
        self.assertIn("Alpha_Joints", result.message)
        self.assertIn("pickable", result.message)

    def test_the_broken_oracle_scene(self):
        # empty group, pickable and transformable, both meshes outside it
        broken = group(members=[], pickable=True, transformable=True)
        result = check_mesh_group([broken], MESHES, NAME)
        self.assertFalse(result.passed)
        for word in ("Alpha_Joints", "Alpha_Surface", "pickable", "transformable"):
            self.assertIn(word, result.message)

    def test_input_order_does_not_change_the_result(self):
        a = check_mesh_group([group(members=[])], ["b", "a"], NAME)
        b = check_mesh_group([group(members=[])], ["a", "b"], NAME)
        self.assertEqual(a, b)

    def test_inputs_are_not_modified(self):
        groups = [group(members=["Alpha_Surface"])]
        meshes = ["Alpha_Joints", "Alpha_Surface"]
        check_mesh_group(groups, meshes, NAME)
        self.assertEqual(groups, [group(members=["Alpha_Surface"])])
        self.assertEqual(meshes, ["Alpha_Joints", "Alpha_Surface"])


if __name__ == "__main__":
    unittest.main()
