# core/config.py -- loads and validates config/workscene.json.
# Pure Python (no pyfbsdk).

import json
import os

REQUIRED_KEYS = ("expected_fps", "mesh_group_name")


class ConfigError(Exception):
    """The config file is missing, unreadable or invalid."""


def validate_config(data):
    if not isinstance(data, dict):
        raise ConfigError("config must be a JSON object, got %s" % type(data).__name__)
    missing = [key for key in REQUIRED_KEYS if key not in data]
    if missing:
        raise ConfigError("config is missing: %s" % ", ".join(missing))
    unknown = sorted(key for key in data if key not in REQUIRED_KEYS)
    if unknown:
        raise ConfigError("config has unknown keys (typo?): %s" % ", ".join(unknown))

    fps = data["expected_fps"]
    if isinstance(fps, bool) or not isinstance(fps, (int, float)) or fps <= 0:
        raise ConfigError("expected_fps must be a positive number, got %r" % (fps,))
    name = data["mesh_group_name"]
    if not isinstance(name, str) or not name.strip():
        raise ConfigError("mesh_group_name must be a non-empty string, got %r" % (name,))
    return {"expected_fps": fps, "mesh_group_name": name}


def load_config(path):
    if not path:
        raise ConfigError("no config path given")
    if not os.path.exists(path):
        raise ConfigError("config file not found: %s" % path)
    try:
        with open(path, encoding="utf-8-sig") as f:
            data = json.load(f)
    except ValueError as e:
        raise ConfigError("config file is not valid JSON (%s): %s" % (path, e))
    return validate_config(data)
