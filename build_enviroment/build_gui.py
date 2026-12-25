"""Runs INSIDE the FreeCAD GUI: rebuilds every 3D body, both native Assemblies and all three 2D sketch files
(plus both exploded_3d files when EXPLODED == "included", i.e. build_all.py --exploded-included; with "only"
(--exploded-only) just the two exploded_3d files).
Use build_all.py instead of calling this directly.  Colours / line styles are only saved when built in the GUI."""
import os
import sys
import traceback
import FreeCAD as App

HERE = os.path.dirname(os.path.abspath(globals().get("__file__", "build_enviroment/build_gui.py")))
ROOT = os.path.dirname(HERE).replace("\\", "/")
COMMON, OIL, BRG = ROOT + "/common", ROOT + "/plantary_oilite_reducer", ROOT + "/plantary_bearing_reducer"
for p in (COMMON, OIL, BRG):
    if p not in sys.path:
        sys.path.append(p)

CACHED = ("sketch_lib", "assembly_lib", "gear_profile", "common_calib", "oilite_calib", "bearing_calib")
EXPLODED = globals().get("EXPLODED", "") or ""
LOG = HERE.replace("\\", "/") + "/build.log"


def log(msg):
    print(msg)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(msg + "\n")


def fresh():
    for n in CACHED:
        sys.modules.pop(n, None)


def run(path, ns=None):
    with open(path, encoding="utf-8-sig") as f:
        src = f.read()
    ns = dict(ns) if ns is not None else {}
    ns.setdefault("__name__", "__main__")
    ns["__file__"] = path   # scripts locate the repo from their own file, not from a fixed drive path
    exec(compile(src, path, "exec"), ns)


def close_docs(pred):
    for n in list(App.listDocuments()):
        if pred(n):
            App.closeDocument(n)


def show_all(doc_name):
    d = App.getDocument(doc_name)
    for o in d.Objects:
        try:
            o.Visibility = True
        except Exception:
            pass


def step_bodies():
    fresh()
    before = set(App.listDocuments())
    run(COMMON + "/parts_bodies.py")
    close_docs(lambda n: n not in before)


def step_explode(variant):
    fresh()
    close_docs(lambda n: n == "Exploded3D")
    run(COMMON + "/explode_body.py", {"__name__": "__main__", "VARIANT": variant})


def step_assembly(variant):
    fresh()
    import FreeCADGui as Gui
    if Gui.Control.activeDialog():
        Gui.Control.closeDialog()
    close_docs(lambda n: n == "assembly_" + variant)
    import assembly_lib
    assembly_lib.build(variant)


def step_2d(name, rel):
    fresh()
    close_docs(lambda n: n == name)
    run(ROOT + "/" + rel)
    show_all(name)


STEPS = [
    ("3D bodies", step_bodies),
    ("assembly oilite", lambda: step_assembly("oilite")),
    ("assembly bearing", lambda: step_assembly("bearing")),
    ("2D common", lambda: step_2d("common_2d_sketch", "common/common_2d_sketch.py")),
    ("2D oilite", lambda: step_2d("oilite_2d_sketch", "plantary_oilite_reducer/oilite_2d_sketch.py")),
    ("2D bearing", lambda: step_2d("bearing_2d_sketch", "plantary_bearing_reducer/bearing_2d_sketch.py")),
]
WEIGHTS = {"3D bodies": 30, "exploded 3D oilite": 8, "exploded 3D bearing": 8, "assembly oilite": 12, "assembly bearing": 12}
if EXPLODED == "only":
    STEPS = [("exploded 3D oilite", lambda: step_explode("oilite")),
             ("exploded 3D bearing", lambda: step_explode("bearing"))]
elif EXPLODED == "included":
    STEPS[1:1] = [("exploded 3D oilite", lambda: step_explode("oilite")),
                  ("exploded 3D bearing", lambda: step_explode("bearing"))]


def main():
    open(LOG, "w").close()
    close_docs(lambda n: App.getDocument(n).FileName.replace("\\", "/").startswith(ROOT))
    failed = []
    total, done = float(sum(WEIGHTS.get(n, 5) for n, _ in STEPS)), 0
    for name, fn in STEPS:
        w = WEIGHTS.get(name, 5)   # rough relative duration
        log("== [%3d%%] %s" % (100 * done / total, name))
        done += w
        try:
            fn()
            log("   ok")
        except Exception:
            failed.append(name)
            log("   FAILED\n" + traceback.format_exc())
    for root, _, files in os.walk(ROOT):
        for f in files:
            if f.endswith(".FCBak"):
                os.remove(os.path.join(root, f))
    log("== [100%] finished")
    log("BUILD_RESULT " + ("FAILED: " + ", ".join(failed) if failed else "OK"))
    return not failed


main()
