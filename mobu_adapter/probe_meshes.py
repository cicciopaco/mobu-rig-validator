# mobu_adapter/probe_meshes.py -- READ-ONLY listing for check C2 (mesh group).
# Shows how the open scene exposes groups and meshes, and which attributes
# might tell us whether a mesh is bound to the skeleton. It never changes
# anything in the scene.
#
# No code runs at import. Call run(). Set OUTPUT_PATH first to also write a file.

from pyfbsdk import FBSystem

# ---- settings (override before calling run()) ----
OUTPUT_PATH = None
SKIP_CLASSES = ("FBModelSkeleton", "FBModelNull", "FBModelMarker")   # not meshes
# attributes we look at on every mesh (read, never called, except CALLABLE_OK)
MESH_ATTRS = ["Show", "Visibility", "SkeletonDeformable", "IsDeformable",
              "Deformers", "Geometry", "Parent"]
CALLABLE_OK = ("IsDeformable",)      # zero-argument query methods we may call
GROUP_ATTRS = ["Show", "Pickable", "Transformable"]
KEYWORDS = ("deform", "skin", "skel", "cluster", "bound", "bind", "weight")
# --------------------------------------------------

_lines = []


def out(text=""):
    print(text)
    _lines.append(text)


def label(obj):
    try:
        return str(getattr(obj, "LongName", getattr(obj, "Name", "?")))
    except Exception as e:
        return "<unreadable: %s>" % e


def read_attr(obj, name):
    """Describe one attribute without changing anything."""
    if not hasattr(obj, name):
        return "<no such attribute>"
    try:
        value = getattr(obj, name)
    except Exception as e:
        return "<unreadable: %s>" % e
    try:
        if hasattr(value, "Data"):
            data = value.Data
            return label(data) if hasattr(data, "LongName") else repr(data)
        if callable(value):
            if name in CALLABLE_OK:
                return "%s()" % name + " -> " + repr(value())
            return "<callable, not called>"
        if hasattr(value, "__len__") and hasattr(value, "__getitem__"):
            return "[" + ", ".join(label(v) for v in value) + "]"
        return label(value) if hasattr(value, "LongName") else repr(value)
    except Exception as e:
        return "<unreadable: %s>" % e


def all_models(scene):
    result = []

    def visit(model):
        result.append(model)
        for child in model.Children:
            visit(child)

    for top in scene.RootModel.Children:
        visit(top)
    return result


def section_groups(scene, groups):
    out("=== groups (%d) ===" % len(groups))
    for group in groups:
        out("")
        out("group: %s" % label(group))
        for name in GROUP_ATTRS:
            out("  %s = %s" % (name, read_attr(group, name)))
        members = list(group.Items) if hasattr(group, "Items") else []
        out("  members (%d): %s" % (len(members),
            ", ".join("%s (%s)" % (label(m), type(m).__name__) for m in members)))


def section_meshes(meshes, groups):
    out("")
    out("=== models that are not skeleton, null or marker (%d) ===" % len(meshes))
    membership = {}
    for group in groups:
        for member in (list(group.Items) if hasattr(group, "Items") else []):
            membership.setdefault(label(member), []).append(label(group))
    for mesh in meshes:
        out("")
        out("model: %s (%s)" % (label(mesh), type(mesh).__name__))
        out("  in groups: %s" % (membership.get(label(mesh)) or "none"))
        for name in MESH_ATTRS:
            out("  %s = %s" % (name, read_attr(mesh, name)))
        hits = sorted(n for n in dir(mesh) if not n.startswith("_")
                      and any(k in n.lower() for k in KEYWORDS))
        out("  attributes matching %s: %s" % (list(KEYWORDS), ", ".join(hits) or "(none)"))
        prop_hits = []
        for prop in mesh.PropertyList:
            try:
                pname = prop.GetName()
            except Exception:
                continue
            if any(k in pname.lower() for k in KEYWORDS):
                prop_hits.append(pname)
        out("  properties matching those words: %s" % (", ".join(sorted(prop_hits)) or "(none)"))


def section_clusters(scene):
    out("")
    out("=== components whose name mentions 'cluster' ===")
    counts = {}
    for component in scene.Components:
        if "cluster" in label(component).lower():
            counts[type(component).__name__] = counts.get(type(component).__name__, 0) + 1
    out(", ".join("%s x%d" % (k, counts[k]) for k in sorted(counts)) or "(none)")


def run():
    del _lines[:]
    scene = FBSystem().Scene
    groups = list(scene.Groups)
    meshes = [m for m in all_models(scene) if type(m).__name__ not in SKIP_CLASSES]
    section_groups(scene, groups)
    section_meshes(meshes, groups)
    section_clusters(scene)
    if OUTPUT_PATH:
        with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
            f.write("\n".join(_lines))
        print("Wrote %s" % OUTPUT_PATH)
