# core/report.py -- turns check results into text. Pure Python (no pyfbsdk).


def format_report(results):
    lines = []
    for result in results:
        status = "PASS" if result.passed else "FAIL"
        lines.append("[%s] %s: %s" % (status, result.check, result.message))
    passed = sum(1 for result in results if result.passed)
    lines.append("")
    lines.append("%d of %d checks passed" % (passed, len(results)))
    return "\n".join(lines)
