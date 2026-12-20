# mobu_adapter/workscene_adapter.py -- reads plain data out of the open
# MotionBuilder scene for the work-scene checks. Read-only.
# Needs MotionBuilder (pyfbsdk); the checks themselves live in core/.

from pyfbsdk import FBPlayerControl, FBSystem

from core.values import as_bool

NOT_MESH_CLASSES = ("FBModelSkeleton", "FBModelNull", "FBModelMarker")


def read_take_names():
    """Names of all takes in the open scene, in scene order."""
    return [str(take.Name) for take in FBSystem().Scene.Takes]


def read_frame_rate():
    """Transport frame rate as a number (a 72 fps scene returns 72.0)."""
    return float(FBPlayerControl().GetTransportFpsValue())


def _all_models(scene):
    result = []

    def visit(model):
        result.append(model)
        for child in model.Children:
            visit(child)

    for top in scene.RootModel.Children:
        visit(top)
    return result


def read_groups():
    """Every group as plain data: name, show, pickable, transformable, members."""
    groups = []
    for group in FBSystem().Scene.Groups:
        groups.append({
            "name": str(group.LongName),
            "show": as_bool(group.Show),
            "pickable": as_bool(group.Pickable),
            "transformable": as_bool(group.Transformable),
            "members": [str(member.LongName) for member in group.Items],
        })
    return groups


def read_bound_meshes():
    """Names of the models that are deformed by the skeleton (SkeletonDeformable)."""
    names = []
    for model in _all_models(FBSystem().Scene):
        if type(model).__name__ in NOT_MESH_CLASSES:
            continue
        flag = getattr(model, "SkeletonDeformable", None)
        if as_bool(flag):
            names.append(str(model.LongName))
    return names
