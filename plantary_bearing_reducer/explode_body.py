import math
import FreeCAD as App
import Part
import Draft
from FreeCAD import Vector as V

D = "D:/learn/freeCAD/plantary_reducer/plantary_bearing_reducer/"
COMMON = "D:/learn/freeCAD/plantary_reducer/common/"
SHARED = {"nema17_motor.FCStd", "motor_plate.FCStd", "housing_ring.FCStd", "sun.FCStd"}
GAP = 30.0
A = 15.0
ANG = [90, 210, 330]


def load(fname):
    d = App.openDocument((COMMON if fname in SHARED else D) + fname)
    b = [o for o in d.Objects if o.TypeId == "PartDesign::Body"][0]
    sh = b.Shape.copy()
    App.closeDocument(d.Name)
    return sh


if "Exploded3D" in App.listDocuments():
    App.closeDocument("Exploded3D")
doc = App.newDocument("Exploded3D")
ctl = doc.addObject("App::FeaturePython", "Control")
ctl.Label = "Explode control"
ctl.addProperty("App::PropertyFloat", "Factor", "Explode", "0 = assembled, 1 = fully exploded (animated by the macro)")
ctl.addProperty("App::PropertyLength", "Gap", "Explode", "Distance between layers")
ctl.Factor = 1.0
ctl.Gap = GAP


def bind(o, base, k):
    o.setExpression("Placement.Base.z", "%r mm + %d * Control.Gap * Control.Factor" % (base, k))


# (label, file, color, global base z, layer index, planet-positions?)
items = [
    ("Motor NEMA17", "nema17_motor.FCStd", (0.25, 0.25, 0.28), 0.0, 0, False),
    ("1 Motor plate", "motor_plate.FCStd", (0.85, 0.85, 0.2), 0.0, 1, False),
    ("4 Housing ring", "housing_ring.FCStd", (0.3, 0.6, 0.9), 5.0, 2, False),
    ("2 Sun", "sun.FCStd", (0.9, 0.5, 0.1), 2.0, 3, False),
    ("3C Planet", "planet_bearing_1.FCStd", (0.4, 0.8, 0.4), 6.0, 4, True),
    ("8 Bearing 683", "bearing_683.FCStd", (0.7, 0.7, 0.75), 12.0, 5, True),
    ("10 Washer", "washer_shim.FCStd", (0.8, 0.6, 0.3), 16.0, 6, True),
    ("5 Carrier", "carrier.FCStd", (0.8, 0.3, 0.3), 16.5, 7, False),
    ("9 Pin 3x15", "pin_3x15.FCStd", (0.6, 0.6, 0.6), 6.0, 7, True),
    ("7 Bearing 6806", "bearing_6806.FCStd", (0.7, 0.7, 0.75), 22.0, 8, False),
    ("6 Housing cap", "housing_cap.FCStd", (0.3, 0.7, 0.9), 16.5, 9, False),
]
for label, fn, col, z0, k, planets in items:
    sh = load(fn)
    # motor is modelled with its face at z=0; every other part has its base at local z=0
    for i, ang in enumerate(ANG if planets else [None]):
        o = doc.addObject("Part::Feature", label.replace(" ", "_"))
        o.Label = label + ("" if ang is None else " #%d" % (i + 1))
        o.Shape = sh
        x = y = 0.0
        if ang is not None:
            x, y = A * math.cos(math.radians(ang)), A * math.sin(math.radians(ang))
        base = 0.0 if fn.startswith("nema") else z0
        o.Placement = App.Placement(V(x, y, base + k * GAP), App.Rotation())
        bind(o, base, k)
        if o.ViewObject:
            o.ViewObject.ShapeColor = col
doc.recompute()

# explode axis and layer labels
App.setActiveDocument(doc.Name)
top = 9 * GAP + 40
ax = Draft.make_line(V(0, 0, -50), V(0, 0, top))
ax.Label = "Explode axis"
if ax.ViewObject:
    ax.ViewObject.DrawStyle = "Dashed"
    ax.ViewObject.LineColor = (0.9, 0.2, 0.2)
names = ["Motor NEMA17 42x40", "1 Motor plate", "4 Housing ring", "2 Sun 12T", "3C Planet 18T x3 (+683 bearing)",
         "8 Bearing 683 x3", "10 Washer x3", "5 Carrier + 9 Pins x3", "7 Bearing 6806", "6 Housing cap"]
zl = [-20, 2.5, 10, 9, 8, 14, 16.2, 19, 25.5, 24]
for k, (n, zz) in enumerate(zip(names, zl)):
    t = Draft.make_text(["E.%02d  %s" % (k + 1, n)], placement=App.Placement(V(45, 0, zz + k * GAP),
                                                                             App.Rotation(V(1, 0, 0), 90)))
    t.Label = "Label E.%02d" % (k + 1)
    bind(t, zz, k)
    if t.ViewObject:
        t.ViewObject.FontSize = 4
doc.recompute()
solids = [o for o in doc.Objects if o.TypeId == "Part::Feature" and o.Shape.Solids]
bb = App.BoundBox()
for o in solids:
    bb.add(o.Shape.BoundBox)
bad = [o.Label for o in doc.Objects if "Invalid" in o.State or "Error" in o.State]
print("solids", len(solids), "valid", all(o.Shape.isValid() for o in solids), "bbox z", round(bb.ZMin, 1),
      round(bb.ZMax, 1), "xy", round(bb.XLength, 1), round(bb.YLength, 1), "bad", bad)
for o in solids:
    b = o.Shape.BoundBox
    print(o.Label, round(b.ZMin, 1), round(b.ZMax, 1))
doc.saveAs(D + "exploded_3d.FCStd")
try:
    import FreeCADGui as Gui
    Gui.ActiveDocument.ActiveView.viewIsometric()
    Gui.ActiveDocument.ActiveView.fitAll()
except Exception as e:
    print("VIEW", e)

