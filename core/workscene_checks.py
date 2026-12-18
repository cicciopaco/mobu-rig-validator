# core/workscene_checks.py -- work-scene checks as plain functions on plain data.
# Pure Python: must not import pyfbsdk. The scene adapter feeds these functions.

from core.results import CheckResult

TAKE_NAMES_CHECK = "C3 take names"


def check_take_names(names):
    """C3: no take name may contain whitespace ("Take 001" fails)."""
    offenders = sorted({name for name in names if any(ch.isspace() for ch in name)})
    if not offenders:
        return CheckResult(TAKE_NAMES_CHECK, True, "No take name contains whitespace.")
    listed = ", ".join('"%s"' % name for name in offenders)
    return CheckResult(TAKE_NAMES_CHECK, False, "Take names contain whitespace: %s" % listed)
