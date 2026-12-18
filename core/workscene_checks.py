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


FRAME_RATE_CHECK = "C1 frame rate"
FPS_TOLERANCE = 0.001


def check_frame_rate(actual_fps, expected_fps):
    """C1: the scene frame rate must equal the expected one (29.97 is not 30)."""
    if abs(actual_fps - expected_fps) <= FPS_TOLERANCE:
        return CheckResult(FRAME_RATE_CHECK, True, "Frame rate is %g fps." % expected_fps)
    return CheckResult(FRAME_RATE_CHECK, False,
                       "Frame rate is %g fps, expected %g fps." % (actual_fps, expected_fps))