# Stage A2: READ-ONLY skeleton and hierarchy listing for a MotionBuilder scene.
# Does not modify the scene. Run in the MotionBuilder Python editor.

import re
from pyfbsdk import FBSystem

try:
    from pyfbsdk import FBVector3d
except ImportError:
    FBVector3d = None

try:
    from pyfbsdk import FBModelTransformationType
except ImportError:
    FBModelTransformationType = None

# ---- settings ----
LIST_API_NAMES = True      # print attribute names of the first joint found
DECIMALS = 4
DETAIL_CLASSES = {"FBModelSkeleton", "FBModelNull", "FBMOdel"}   # classes that get transform columns
OUTPUT_PATH = None         # e.g. r"C:\Projects\mobu-rig-validator\private\skeleton_before.txt"
# ------------------

_lines = []
_notes = set()
_class_counts = {}

def out(text=""):
    print(text)
    _lines.append(text)

def note(text):
    # print each problem only once
    if text not in _notes:
        _notes.add(text)
        out("NOTE: " + text)

def clean(text):
    return re.sub(r"[^\x20-\x7E]", "", str(text))

def num(x):
    x = round(float(x), DECIMALS)
    if x == 0:
        x = 0.0   # normalizes -0.0
    return "%.*f" % (DECIMALS, x)

def vec3(v):
    try:
        return "(%s, %s, %s)" % (num(v[0]), num(v[1]), num(v[2]))
    except Exception as e:
        return "<unreadable: %s>" % clean(e)

def find_prop(obj, name):
    for prop in obj.PropertyList:
        try:
            if prop.GetName() == name:
                return prop
        except Exception:
            pass
    return None

def local_vec(obj, prop_name):
    prop = find_prop(obj, prop_name)
    if prop is None:
        note("property '%s' not found on some objects" % prop_name)
        return "<missing>"
    try:
        return vec3(prop.Data)
    except Exception as e:
        return "<unreadable: %s>" % clean(e)

def rotation_order(obj):
    prop = find_prop(obj, "RotationOrder")
    if prop is None:
        note("property 'RotationOrder' not found on some objects")
        return "<missing>"
    try:
        return clean(prop.Data)
    except Exception as e:
        return "<unreadable: %s>" % clean(e)

def global_vec(obj, which):
    # which: "kModelTranslation" or "kModelRotation"
    if not hasattr(obj, "GetVector"):
        note("GetVector not found on model objects")
        return "<no GetVector>"
    if FBVector3d is None or FBModelTransformationType is None:
        note("FBVector3d or FBModelTransformationType not importable")
        return "<no types>"
    kind = getattr(FBModelTransformationType, which, None)
    if kind is None:
        note("FBModelTransformationType.%s not found" % which)
        return "<no enum>"
    try:
        v = FBVector3d()
        obj.GetVector(v, kind, True)
        return vec3(v)
    except Exception as e:
        return "<unreadable: %s>" % clean(e)

def model_name(m):
    return clean(getattr(m, "LongName", getattr(m, "Name", "?")))

def children_of(m):
    if not hasattr(m, "Children"):
        note("'Children' not found on some objects")
        return []
    kids = list(m.Children)
    kids.sort(key=model_name)   # stable order whatever the API order is
    return kids

def parent_name(m):
    if not hasattr(m, "Parent"):
        note("'Parent' not found on some objects")
        return "<no Parent>"
    p = m.Parent
    return model_name(p) if p is not None else "<none>"

_first_detail = [None]

def visit(m, depth, path):
    cls = type(m).__name__
    _class_counts[cls] = _class_counts.get(cls, 0) + 1
    name = model_name(m)
    full_path = path + "/" + name
    if cls in DETAIL_CLASSES:
        if _first_detail[0] is None:
            _first_detail[0] = m
        out(" | ".join([
            str(depth), full_path, cls, parent_name(m),
            "T" + local_vec(m, "Lcl Translation"),
            "R" + local_vec(m, "Lcl Rotation"),
            "S" + local_vec(m, "Lcl Scaling"),
            "gT" + global_vec(m, "kModelTranslation"),
            "gR" + global_vec(m, "kModelRotation"),
            "order=" + rotation_order(m),
        ]))
    else:
        out(" | ".join([str(depth), full_path, cls, parent_name(m), "(no transform details)"]))
    for child in children_of(m):
        visit(child, depth + 1, full_path)

def main():
    scene = FBSystem().Scene
    if not hasattr(scene, "RootModel"):
        out("Scene has no 'RootModel'; cannot traverse the hierarchy.")
        return
    root = scene.RootModel
    out("columns: depth | path | class | parent | local T/R/S | global T/R | rotation order")
    for top in children_of(root):
        visit(top, 0, "")

    out("")
    out("Class counts: " + ", ".join("%s=%d" % (k, _class_counts[k]) for k in sorted(_class_counts)))

    if LIST_API_NAMES and _first_detail[0] is not None:
        names = sorted(n for n in dir(_first_detail[0]) if not n.startswith("_"))
        out("")
        out("--- API names on first joint/null (%s) ---" % type(_first_detail[0]).__name__)
        out(", ".join(names))

    if OUTPUT_PATH:
        with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
            f.write("\n".join(_lines))
        print("Wrote %s" % OUTPUT_PATH)
