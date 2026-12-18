# mobu_adapter/workscene_validator.py -- runs the work-scene checks on the open
# scene and reports the results. Check-only: never modifies the scene.
#
# No code runs at import. Set CONFIG_PATH (required) and optionally OUTPUT_PATH,
# then call run().

from core.config import load_config
from core.report import format_report
from core.workscene_checks import check_frame_rate, check_mesh_group, check_take_names
from mobu_adapter.workscene_adapter import (read_bound_meshes, read_frame_rate,
                                            read_groups, read_take_names)

# ---- settings (override before calling run()) ----
CONFIG_PATH = None   # e.g. r"C:\ai_solutions\mobu-rig-validator\config\workscene.json"
OUTPUT_PATH = None   # e.g. r"C:\ai_solutions\mobu-rig-validator\logs\workscene_report.txt"
# --------------------------------------------------


def run():
    config = load_config(CONFIG_PATH)     # raises ConfigError with a clear message
    results = [
        check_frame_rate(read_frame_rate(), config["expected_fps"]),
        check_mesh_group(read_groups(), read_bound_meshes(), config["mesh_group_name"]),
        check_take_names(read_take_names()),
    ]
    text = format_report(results)
    print(text)
    if OUTPUT_PATH:
        with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
            f.write(text)
        print("Wrote %s" % OUTPUT_PATH)
    return results
