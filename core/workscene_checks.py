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


MESH_GROUP_CHECK = "C2 mesh group"


def check_mesh_group(groups, bound_meshes, expected_name):
    """C2: every bound mesh is in the group with the exact expected name and in
    no other group, and that group is visible, not pickable and not transformable.

    groups: list of dicts with keys name, show, pickable, transformable, members.
    bound_meshes: names of the meshes bound to the skeleton.
    With no bound meshes no group is required.
    """
    bound = sorted(set(bound_meshes))
    if not bound:
        return CheckResult(MESH_GROUP_CHECK, True,
                           "No bound meshes in the scene; no mesh group is required.")

    matching = [g for g in groups if g["name"] == expected_name]
    if not matching:
        message = 'Group "%s" not found.' % expected_name
        near = sorted({g["name"] for g in groups if g["name"].lower() == expected_name.lower()})
        if near:
            message += " Found %s instead (the name must match exactly)." % \
                       ", ".join('"%s"' % name for name in near)
        return CheckResult(MESH_GROUP_CHECK, False, message)
    if len(matching) > 1:
        return CheckResult(MESH_GROUP_CHECK, False,
                           'Found %d groups named "%s"; exactly one is required.'
                           % (len(matching), expected_name))

    group = matching[0]
    problems = []
    members = set(group["members"])
    missing = [name for name in bound if name not in members]
    if missing:
        problems.append('Bound meshes not in group "%s": %s' % (expected_name, ", ".join(missing)))
    elsewhere = {}
    for other in groups:
        if other is group:
            continue
        for name in bound:
            if name in other["members"]:
                elsewhere.setdefault(name, set()).add(other["name"])
    if elsewhere:
        listed = ", ".join("%s (%s)" % (name, ", ".join(sorted(elsewhere[name])))
                           for name in sorted(elsewhere))
        problems.append("Bound meshes also in other groups: %s" % listed)
    if not group["show"]:
        problems.append('Group "%s" must be visible (Show is off)' % expected_name)
    if group["pickable"]:
        problems.append('Group "%s" must not be pickable (Pickable is on)' % expected_name)
    if group["transformable"]:
        problems.append('Group "%s" must not be transformable (Transformable is on)' % expected_name)
    if problems:
        return CheckResult(MESH_GROUP_CHECK, False, "; ".join(problems) + ".")

    noun = "mesh is" if len(bound) == 1 else "meshes are"
    return CheckResult(MESH_GROUP_CHECK, True,
                       'All %d bound %s in group "%s" and in no other group; the group is '
                       'visible, not pickable and not transformable.' % (len(bound), noun, expected_name))
