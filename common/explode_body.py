"""Exploded 3D assembly for both variants.  Set VARIANT = "oilite" or "bearing" before exec, or run
via the wrapper explode_body.py inside each variant folder."""
import math
import FreeCAD as App
import Draft
from FreeCAD import Vector as V

import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + os.sep
COMMON = ROOT + "common/"
for _p in (COMMON, ROOT + "plantary_oilite_reducer/", ROOT + "plantary_bearing_reducer/"):
    if _p not in sys.path:
        sys.path.append(_p)
for _m in ("common_calib", "oilite_calib", "bearing_calib"):
    sys.modules.pop(_m, None)
from common_calib import *
from oilite_calib import *
from bearing_calib import *
D = ROOT + ("plantary_oilite_reducer/" if VARIANT == "oilite" else "plantary_bearing_reducer/")
SHARED = {"nema17_motor.FCStd", "motor_plate.FCStd", "ring_56T.FCStd", "sun_16T.FCStd", "planet_20T.FCStd",
          "housing_cap.FCStd", "cap_washer.FCStd", "carrier.FCStd", "nut_m3.FCStd", "ring_key.FCStd", "shaft_flat_key.FCStd",
          "plate_washer.FCStd"}
GAP = 30.0
A = PIN_PCD_R
ANG = [90, 210, 330]
SCR_R = CAP_SCREW_PCD / 2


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
ctl.addProperty("App::PropertyFloat", "Factor", "Explode", "0 = assembled, 1 = fully exploded")
ctl.addProperty("App::PropertyLength", "Gap", "Explode", "Distance between layers")
ctl.Factor = 1.0
ctl.Gap = GAP


def bind(o, base, k):
    o.setExpression("Placement.Base.z", "%r mm + %g * Control.Gap * Control.Factor" % (base, k))


# (label, file, colour, global base z, layer, positions)   positions: None | "planets" | "pins"
common_lo = [
    ("Motor NEMA17", "nema17_motor.FCStd", (0.3, 0.3, 0.33), 0.0, 0, None),
    ("1 Motor plate", "motor_plate.FCStd", (1.0, 0.85, 0.1), 0.0, 1, None),
    ("4 Ring 56T", "ring_56T.FCStd", (0.2, 0.45, 0.95), PLATE_FLOOR_T, 2, None),
    ("2 Sun 16T", "sun_16T.FCStd", (1.0, 0.5, 0.0), SUN_HUB_Z0, 3, None),
    ("3 Planet 20T", "planet_20T.FCStd", (0.2, 0.75, 0.3), PLANET_Z0, 4, "planets"),
]
if VARIANT == "oilite":
    mid = [
        ("11 Bushing 8x6x10", "bushing_8x6x10.FCStd", (0.8, 0.6, 0.2), PLANET_Z0, 5, "planets"),
        (f"9 Pin 6x{PIN_L:g}", "pin_6x%g.FCStd" % PIN_L, (0.8, 0.8, 0.85), PLANET_Z0, 6, "planets"),
        ("5 Carrier", "carrier.FCStd", (0.9, 0.2, 0.2), CARRIER_Z0, 6, None),
        ("7 Bushing 40x44x12", "bushing_40x44x12.FCStd", (0.8, 0.6, 0.2), OUT_Z0, "top2", None),
        ("7S Sleeve 60/44", "sleeve_60x44x12.FCStd", (0.35, 0.8, 0.8), OUT_Z0, "top", None),
    ]
    names = ["Motor NEMA17 42x40", "1 Motor plate", "4 Ring 56T", "2 Sun 16T", "3 Planet 20T x3",
             "11 Bushing 8x6x10 x3", f"5 Carrier + 9 Pin 6x{PIN_L:g} x3", "6W Cap washer", "7S Sleeve 60/44", "7 Bushing 40x44x12",
             "6 Cap", "Screws M3x35 x4"]
    zl = [-20, 2.5, 10, 9, 8, 11, 19, WASHER_Z0, OUT_Z0, OUT_Z0, CAP_Z0, OUT_TOP_Z]
else:
    mid = [
        ("B2 Bearing 693 (low)", "bearing_693.FCStd", (0.55, 0.65, 0.8), PLANET_Z0, 5, "planets"),
        ("B3 Spacer", "spacer_5x3x2.FCStd", (0.95, 0.6, 0.75), PLANET_Z0 + PLANET_BRG_H, 6, "planets"),
        ("B2 Bearing 693 (high)", "bearing_693.FCStd", (0.55, 0.65, 0.8), PLANET_Z0 + PLANET_GEAR_HEIGHT_MM - PLANET_BRG_H, 7, "planets"),
        (f"B4 Pin 3x{PIN_L:g}", "pin_3x%g.FCStd" % PIN_L, (0.8, 0.8, 0.85), PLANET_Z0, 8, "planets"),
        (f"B5 Pin sleeve 3/6x{BRG_SLEEVE_H:g}", "pin_sleeve_3x6x%g.FCStd" % BRG_SLEEVE_H, (0.6, 0.4, 0.2), CARRIER_Z0, 8, "planets"),
        ("5 Carrier", "carrier.FCStd", (0.9, 0.2, 0.2), CARRIER_Z0, 8, None),
        ("B1 Bearing 6908", "bearing_6908.FCStd", (0.55, 0.65, 0.8), OUT_Z0, "top", None),
    ]
    names = ["Motor NEMA17 42x40", "1 Motor plate", "4 Ring 56T", "2 Sun 16T", "3 Planet 20T x3",
             "B2 Bearing 693 x3", "B3 Spacer x3",              "B2 Bearing 693 x3", f"5 Carrier + B4 Pin 3x{PIN_L:g} + B5 sleeve x3",
             "6W Cap washer", "B1 Bearing 6908", "6 Cap", "Screws M3x35 x4"]
    zl = [-20, 2.5, 10, 9, 8, 10, 14, 16, 19, WASHER_Z0, OUT_Z0, CAP_Z0, OUT_TOP_Z]
last = max(it[4] for it in mid if it[4] not in ("top", "top2")) + 1
mid = [it[:4] + (last + 1 + (it[4] == "top2"),) + it[5:] if it[4] in ("top", "top2") else it for it in mid]
cap_k = last + 2 + (VARIANT == "oilite")
items = common_lo + mid + [("6W Cap washer", "cap_washer.FCStd", (0.45, 0.75, 0.9), WASHER_Z0, last, None),
                           ("6 Cap", "housing_cap.FCStd", (0.6, 0.35, 0.85), CAP_Z0, cap_k, None)]
SCREW_K = cap_k + 1
CARRIER_K = next(it[4] for it in mid if it[1] == "carrier.FCStd")
names, zl = names, zl
for label, fn, col, z0, k, pos in items:
    sh = load(fn)
    if pos == "planets":
        xy = [(A * math.cos(math.radians(g)), A * math.sin(math.radians(g))) for g in ANG]
    else:
        xy = [(0.0, 0.0)]
    for i, (x, y) in enumerate(xy):
        o = doc.addObject("Part::Feature", label.replace(" ", "_"))
        o.Label = label + ("" if pos is None else " #%d" % (i + 1))
        o.Shape = sh
        base = 0.0 if fn.startswith("nema") else z0
        o.Placement = App.Placement(V(x, y, base + k * GAP), App.Rotation())
        bind(o, base, k)
        if o.ViewObject:
            o.ViewObject.ShapeColor = col

a_ = math.radians(RING_KEY_ANGLE)
for lab, fn, x, y, z0, k, col in (
        # stacked stages only; exploded between the plate and the ring (1.35 keeps it below the M3x8 heads)
        ("1W Plate washer (stacked stage only)", "plate_washer.FCStd", 0, 0, PLATE_WASHER_Z0, 1.35, (0.95, 0.75, 0.2)),
        ("14 Ring key pin", "ring_key.FCStd", RING_KEY_CR * math.cos(a_), RING_KEY_CR * math.sin(a_), PLATE_FLOOR_T, 1.6, (0.9, 0.9, 0.2)),
        ("15 Shaft flat key (sun)", "shaft_flat_key.FCStd", 0, 0, SUN_HUB_Z0, 3.5, (0.9, 0.4, 0.7)),
        ("15 Shaft flat key (carrier)", "shaft_flat_key.FCStd", 0, 0, CARRIER_TOP_Z - SHAFT_KEY_L, CARRIER_K + 0.5, (0.9, 0.4, 0.7))):
    o = doc.addObject("Part::Feature", lab.replace(" ", "_"))
    o.Label = lab
    o.Shape = load(fn)
    o.Placement = App.Placement(V(x, y, z0 + k * GAP), App.Rotation())
    bind(o, z0, k)
    if o.ViewObject:
        o.ViewObject.ShapeColor = col

# M3x35 screws (head 5.0 x 3.1, shank 3) from the cap top down into the plate wall
import Part
screw = Part.makeCylinder(1.5, CAP_SCREW_L, V(0, 0, -CAP_SCREW_HEAD_H - CAP_SCREW_L)).fuse(Part.makeCylinder(2.5, CAP_SCREW_HEAD_H, V(0, 0, -CAP_SCREW_HEAD_H)))
for i in range(4):
    x, y = SCR_R * math.cos(math.radians(90 * i)), SCR_R * math.sin(math.radians(90 * i))
    o = doc.addObject("Part::Feature", "Screw_M3x35")
    o.Label = "Screw M3x35 #%d" % (i + 1)
    o.Shape = screw
    base = OUT_TOP_Z  # head top at z = cap top (head recess 3.1 deep -> head top flush)
    o.Placement = App.Placement(V(x, y, base + SCREW_K * GAP), App.Rotation())
    bind(o, base, SCREW_K)
    if o.ViewObject:
        o.ViewObject.ShapeColor = (0.05, 0.05, 0.05)
doc.recompute()

# M3 hex nuts in the pockets under the plate lugs (layer -1: drop below the plate)
nut = load("nut_m3.FCStd")
for i in range(4):
    x, y = SCR_R * math.cos(math.radians(90 * i)), SCR_R * math.sin(math.radians(90 * i))
    o = doc.addObject("Part::Feature", "Nut_M3")
    o.Label = "Nut M3 #%d" % (i + 1)
    o.Shape = nut
    o.Placement = App.Placement(V(x, y, -5.0), App.Rotation(V(0, 0, 1), 90 * i))
    o.setExpression("Placement.Base.z", "-5 mm * Control.Factor")
    if o.ViewObject:
        o.ViewObject.ShapeColor = (0.75, 0.75, 0.78)

# M3x8 motor screws: head sunk in the boss counterbore
mscrew = Part.makeCylinder(1.5, MOTOR_SCREW_L, V(0, 0, -3.0 - MOTOR_SCREW_L)).fuse(Part.makeCylinder(2.75, 3.0, V(0, 0, -3.0)))
for i, (x, y) in enumerate([(MOTOR_HOLE_PITCH / 2, MOTOR_HOLE_PITCH / 2), (-MOTOR_HOLE_PITCH / 2, MOTOR_HOLE_PITCH / 2),
                            (-MOTOR_HOLE_PITCH / 2, -MOTOR_HOLE_PITCH / 2), (MOTOR_HOLE_PITCH / 2, -MOTOR_HOLE_PITCH / 2)]):
    o = doc.addObject("Part::Feature", "Screw_M3x8")
    o.Label = "Screw M3x8 #%d" % (i + 1)
    o.Shape = mscrew
    o.Placement = App.Placement(V(x, y, PLATE_BOSS_TOP_Z + 1.5 * GAP), App.Rotation())
    bind(o, PLATE_BOSS_TOP_Z, 1.5)
    if o.ViewObject:
        o.ViewObject.ShapeColor = (0.05, 0.05, 0.05)
doc.recompute()

App.setActiveDocument(doc.Name)
top = (SCREW_K + 1) * GAP + 44
ax = Draft.make_line(V(0, 0, -50), V(0, 0, top))
ax.Label = "Explode axis"
if ax.ViewObject:
    ax.ViewObject.DrawStyle = "Dashed"
    ax.ViewObject.LineColor = (0.9, 0.2, 0.2)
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
      round(bb.ZMax, 1), "bad", bad)
doc.saveAs(D + "exploded_3d.FCStd")
