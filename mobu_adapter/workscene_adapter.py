# mobu_adapter/workscene_adapter.py -- reads plain data out of the open
# MotionBuilder scene for the work-scene checks. Read-only.
# Needs MotionBuilder (pyfbsdk); the checks themselves live in core/.

from pyfbsdk import FBSystem


def read_take_names():
    """Names of all takes in the open scene, in scene order."""
    return [str(take.Name) for take in FBSystem().Scene.Takes]
