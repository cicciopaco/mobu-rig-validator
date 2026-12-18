# core/results.py -- plain data returned by every work-scene check.
# Pure Python: must not import pyfbsdk.

from dataclasses import dataclass


@dataclass(frozen=True)
class CheckResult:
    check: str      # short check id and name, e.g. "C3 take names"
    passed: bool
    message: str    # human-readable; on failure it names what is wrong
