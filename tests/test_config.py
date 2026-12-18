# tests/test_config.py -- written BEFORE core/config.py exists.
# Run from the repo root:  python -m unittest discover -s tests -t .

import json
import os
import tempfile
import unittest

from core.config import ConfigError, validate_config, load_config

GOOD = {"expected_fps": 30, "mesh_group_name": "Character Mesh"}


class TestValidateConfig(unittest.TestCase):

    def test_good_config_is_returned(self):
        self.assertEqual(validate_config(dict(GOOD)), GOOD)

    def test_fps_may_be_a_float(self):
        self.assertEqual(validate_config(dict(GOOD, expected_fps=29.97))["expected_fps"], 29.97)

    def test_group_name_keeps_its_exact_casing(self):
        self.assertEqual(validate_config(dict(GOOD))["mesh_group_name"], "Character Mesh")

    def test_missing_keys_are_named(self):
        for key in GOOD:
            with self.subTest(key=key):
                data = dict(GOOD)
                del data[key]
                with self.assertRaises(ConfigError) as ctx:
                    validate_config(data)
                self.assertIn(key, str(ctx.exception))

    def test_unknown_keys_are_rejected_to_catch_typos(self):
        with self.assertRaises(ConfigError) as ctx:
            validate_config(dict(GOOD, expected_fsp=30))
        self.assertIn("expected_fsp", str(ctx.exception))

    def test_fps_must_be_a_positive_number(self):
        for bad in ("30", None, True, 0, -30, [30]):
            with self.subTest(bad=bad):
                with self.assertRaises(ConfigError):
                    validate_config(dict(GOOD, expected_fps=bad))

    def test_group_name_must_be_a_non_empty_string(self):
        for bad in ("", "   ", None, 5, ["Character Mesh"]):
            with self.subTest(bad=bad):
                with self.assertRaises(ConfigError):
                    validate_config(dict(GOOD, mesh_group_name=bad))

    def test_config_must_be_an_object(self):
        for bad in ([], "text", 5, None):
            with self.subTest(bad=bad):
                with self.assertRaises(ConfigError):
                    validate_config(bad)

    def test_input_is_not_modified(self):
        data = dict(GOOD)
        validate_config(data)
        self.assertEqual(data, GOOD)


class TestLoadConfig(unittest.TestCase):

    def _write(self, text):
        folder = tempfile.mkdtemp()
        path = os.path.join(folder, "workscene.json")
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        return path

    def test_loads_a_good_file(self):
        self.assertEqual(load_config(self._write(json.dumps(GOOD))), GOOD)

    def test_file_with_a_byte_order_mark_loads(self):
        path = self._write("\ufeff" + json.dumps(GOOD))
        self.assertEqual(load_config(path), GOOD)

    def test_missing_file_names_the_path(self):
        missing = os.path.join(tempfile.mkdtemp(), "nope.json")
        with self.assertRaises(ConfigError) as ctx:
            load_config(missing)
        self.assertIn("nope.json", str(ctx.exception))

    def test_invalid_json_is_a_config_error(self):
        with self.assertRaises(ConfigError):
            load_config(self._write("{not json"))

    def test_no_path_is_a_config_error(self):
        with self.assertRaises(ConfigError):
            load_config(None)


if __name__ == "__main__":
    unittest.main()
