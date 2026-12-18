# mobu_adapter/workscene_validator.py -- runs the work-scene checks on the open
# scene and reports the results. Check-only: never modifies the scene.
#
# No code runs at import. Call run(). Set OUTPUT_PATH first to also write the
# report to a text file.

from core.report import format_report
from core.workscene_checks import check_take_names
from mobu_adapter.workscene_adapter import read_take_names

# ---- settings (override before calling run()) ----
OUTPUT_PATH = None   # e.g. r"C:\ai_solutions\mobu-rig-validator\logs\workscene_report.txt"
# --------------------------------------------------


def run():
    results = [
        check_take_names(read_take_names()),
    ]
    text = format_report(results)
    print(text)
    if OUTPUT_PATH:
        with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
            f.write(text)
        print("Wrote %s" % OUTPUT_PATH)
    return results
