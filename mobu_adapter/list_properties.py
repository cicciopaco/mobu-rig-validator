# Stage A: READ-ONLY property listing for a MotionBuilder scene.
# Does not modify the scene. Run in the MotionBuilder Python editor.

from pyfbsdk import FBSystem

try:
    from pyfbsdk import FBCharacterExtension
except ImportError:
    FBCharacterExtension = None

# ---- settings ----
LIST_API_NAMES = True      # also print the attribute names of the first object of each kind
MAX_VALUE_LEN = 300        # truncate long values
OUTPUT_PATH = None        # e.g. r"C:\Projects\mobu-rig-validator\private\stage_a.txt"
EXCLUDE_CONSTRAINT_TYPES = {"FBCharacter", "FBCharacterSolver"}   # matched against the Python class name
# ------------------

_lines = []

def out(text=""):
    print(text)
    _lines.append(text)

def short(text):
    text = str(text)
    return text if len(text) <= MAX_VALUE_LEN else text[:MAX_VALUE_LEN] + "...<truncated>"

def prop_name(prop):
    try:
        return prop.GetName()
    except Exception:
        return "<name unavailable>"

def prop_type(prop):
    try:
        return prop.GetPropertyTypeName()
    except Exception:
        return type(prop).__name__

def prop_value(prop):
    # Try plain data first, then an object-list style read.
    try:
        return short(prop.Data)
    except Exception:
        pass
    try:
        items = []
        for i in range(len(prop)):
            item = prop[i]
            items.append(getattr(item, "LongName", str(item)))
        return "[objects] " + short(items)
    except Exception as e:
        return "<unreadable: %s>" % e

def dump_properties(obj, label):
    out("")
    out("=== %s: %s  (%s) ===" % (label, getattr(obj, "LongName", "?"), type(obj).__name__))
    for prop in obj.PropertyList:
        out("  %s | %s | %s" % (prop_name(prop), prop_type(prop), prop_value(prop)))

def dump_constraint_references(con):
    needed = ("ReferenceGroupGetCount", "ReferenceGroupGetName",
              "ReferenceGetCount", "ReferenceGet")
    missing = [n for n in needed if not hasattr(con, n)]
    if missing:
        out("  [references] API not found on this object: %s" % ", ".join(missing))
        return
    try:
        for g in range(con.ReferenceGroupGetCount()):
            names = []
            for i in range(con.ReferenceGetCount(g)):
                ref = con.ReferenceGet(g, i)
                names.append(getattr(ref, "LongName", str(ref)))
            out("  [reference group] %s -> %s" % (con.ReferenceGroupGetName(g), short(names)))
    except Exception as e:
        out("  [references] failed: %s" % e)

def dump_api_names(obj, label):
    names = sorted(n for n in dir(obj) if not n.startswith("_"))
    out("")
    out("--- API names on first %s (%s) ---" % (label, type(obj).__name__))
    out(", ".join(names))

def find_extensions(scene):
    if hasattr(scene, "CharacterExtensions"):
        return list(scene.CharacterExtensions)
    if FBCharacterExtension is not None:
        return [c for c in scene.Components if isinstance(c, FBCharacterExtension)]
    out("Could not find a way to list character extensions.")
    return []

def main():
    scene = FBSystem().Scene
    characters = list(scene.Characters)
    all_constraints = list(scene.Constraints)
    constraints = [c for c in all_constraints if type(c).__name__ not in EXCLUDE_CONSTRAINT_TYPES]
    skipped = [c for c in all_constraints if type(c).__name__ in EXCLUDE_CONSTRAINT_TYPES]
    extensions = find_extensions(scene)

    out("Characters: %d | Constraints: %d (skipped %d) | Character extensions: %d"
        % (len(characters), len(constraints), len(skipped), len(extensions)))
    for c in skipped:
        out("  skipped constraint: %s (%s)" % (getattr(c, "LongName", "?"), type(c).__name__))

    for ch in characters:
        dump_properties(ch, "CHARACTER")
    for con in constraints:
        dump_properties(con, "CONSTRAINT")
        dump_constraint_references(con)
    for ext in extensions:
        dump_properties(ext, "EXTENSION")

    if LIST_API_NAMES:
        if characters:
            dump_api_names(characters[0], "character")
        if constraints:
            dump_api_names(constraints[0], "constraint")
        if extensions:
            dump_api_names(extensions[0], "extension")

    if OUTPUT_PATH:
        with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
            f.write("\n".join(_lines))
        print("Wrote %s" % OUTPUT_PATH)

