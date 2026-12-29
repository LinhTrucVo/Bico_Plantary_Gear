"""Native FreeCAD Assembly (Assembly workbench) of the gearbox, with a native Exploded View.

Run inside the FreeCAD GUI (build_gui.py does it):  build("oilite") / build("bearing")
Output: <variant folder>/assembly_<variant>.FCStd

How it is made (see docs/assembly_native.md):
  * every part = App::Link to the Body of its own .FCStd file (external link, nothing is copied)
  * the motor is grounded, every other part is attached to it with a Fixed joint whose Offset1 is the assembled position
  * one "Move" per layer (z shift = layer * GAP) inside "Exploded Views / Exploded View"
"""
import math
import os
import sys
import FreeCAD as App
import FreeCADGui as Gui
import Part
from FreeCAD import Vector as V

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + os.sep
COMMON = ROOT + "common/"
GAP = 30.0
ANG = [90, 210, 330]
SHARED = {"nema17_motor.FCStd", "motor_plate.FCStd", "ring_56T.FCStd", "sun_16T.FCStd", "planet_20T.FCStd",
          "housing_cap.FCStd", "cap_washer.FCStd", "carrier.FCStd", "nut_m3.FCStd", "ring_key.FCStd", "shaft_flat_key.FCStd",
          "plate_washer.FCStd"}


def _import_calibs():
    for p in (COMMON, ROOT + "plantary_oilite_reducer/", ROOT + "plantary_bearing_reducer/"):
        if p not in sys.path:
            sys.path.append(p)
    for m in ("common_calib", "oilite_calib", "bearing_calib"):
        sys.modules.pop(m, None)
    ns = {}
    for m in ("common_calib", "oilite_calib", "bearing_calib"):
        mod = __import__(m)
        ns.update({k: v for k, v in vars(mod).items() if not k.startswith("__")})
    return ns


def part_table(variant, c):
    """(label, file, colour, z of the part origin, layer, 'planets' | None).  Same layers as the old exploded_3d."""
    lo = [
        ("Motor NEMA17", "nema17_motor.FCStd", (0.3, 0.3, 0.33), 0.0, 0, None),
        ("1 Motor plate", "motor_plate.FCStd", (1.0, 0.85, 0.1), 0.0, 1, None),
        ("4 Ring 56T", "ring_56T.FCStd", (0.2, 0.45, 0.95), c["PLATE_FLOOR_T"], 2, None),
        ("2 Sun 16T", "sun_16T.FCStd", (1.0, 0.5, 0.0), c["SUN_HUB_Z0"], 3, None),
        ("3 Planet 20T", "planet_20T.FCStd", (0.2, 0.75, 0.3), c["PLANET_Z0"], 4, "planets"),
    ]
    if variant == "oilite":
        mid = [
            ("11 Bushing 8x6x10", "bushing_8x6x10.FCStd", (0.8, 0.6, 0.2), c["PLANET_Z0"], 5, "planets"),
            ("9 Pin 6x%g" % c["PIN_L"], "pin_6x%g.FCStd" % c["PIN_L"], (0.8, 0.8, 0.85), c["PLANET_Z0"], 6, "planets"),
            ("5 Carrier", "carrier.FCStd", (0.9, 0.2, 0.2), c["CARRIER_Z0"], 6, None),
            ("7 Bushing 40x44x12", "bushing_40x44x12.FCStd", (0.8, 0.6, 0.2), c["OUT_Z0"], "top2", None),
            ("7S Sleeve 60x44x12", "sleeve_60x44x12.FCStd", (0.35, 0.8, 0.8), c["OUT_Z0"], "top", None),
        ]
    else:
        pz, ph, bh = c["PLANET_Z0"], c["PLANET_GEAR_HEIGHT_MM"], c["PLANET_BRG_H"]
        mid = [
            ("B2 Bearing 693 low", "bearing_693.FCStd", (0.55, 0.65, 0.8), pz, 5, "planets"),
            ("B3 Spacer 5x3x2", "spacer_5x3x2.FCStd", (0.95, 0.6, 0.75), pz + bh, 6, "planets"),
            ("B2 Bearing 693 high", "bearing_693.FCStd", (0.55, 0.65, 0.8), pz + ph - bh, 7, "planets"),
            ("B4 Pin 3x%g" % c["PIN_L"], "pin_3x%g.FCStd" % c["PIN_L"], (0.8, 0.8, 0.85), pz, 8, "planets"),
            ("B5 Pin sleeve 3x6x%g" % c["BRG_SLEEVE_H"], "pin_sleeve_3x6x%g.FCStd" % c["BRG_SLEEVE_H"], (0.6, 0.4, 0.2), c["CARRIER_Z0"], 8, "planets"),
            ("5 Carrier", "carrier.FCStd", (0.9, 0.2, 0.2), c["CARRIER_Z0"], 8, None),
            ("B1 Bearing 6908", "bearing_6908.FCStd", (0.55, 0.65, 0.8), c["OUT_Z0"], "top", None),
        ]
    last = max(i[4] for i in mid if i[4] not in ("top", "top2")) + 1
    cap_k = last + 2 + (variant == "oilite")
    cap = [("6W Cap washer", "cap_washer.FCStd", (0.45, 0.75, 0.9), c["WASHER_Z0"], last, None),
           ("6 Cap", "housing_cap.FCStd", (0.6, 0.35, 0.85), c["CAP_Z0"], cap_k, None)]
    # exploded order: carrier -> washer -> bearing / bushing + sleeve -> cap -> screws
    mid = [i[:4] + (last + 1 + (i[4] == "top2"),) + i[5:] if i[4] in ("top", "top2") else i for i in mid]
    return lo + mid + cap, cap_k + 1


def build(variant):
    c = _import_calibs()
    d = ROOT + ("plantary_oilite_reducer/" if variant == "oilite" else "plantary_bearing_reducer/")
    out = d + "assembly_%s.FCStd" % variant
    name = "assembly_%s" % variant
    if name in App.listDocuments():
        App.closeDocument(name)
    Gui.activateWorkbench("AssemblyWorkbench")
    import JointObject
    import UtilsAssembly
    import CommandCreateView

    doc = App.newDocument(name)
    doc.saveAs(out)                      # must be saved first, otherwise external links are refused
    asm = doc.addObject("Assembly::AssemblyObject", "Assembly")
    asm.Label = "Planetary gearbox (%s)" % variant
    jg = asm.newObject("Assembly::JointGroup", "Joints")

    bodies = {}

    def body(fname):
        if fname not in bodies:
            fd = App.openDocument((COMMON if fname in SHARED else d) + fname)
            bodies[fname] = [o for o in fd.Objects if o.TypeId == "PartDesign::Body"][0]
        return bodies[fname]

    items, screw_layer = part_table(variant, c)
    a_ = math.radians(c["RING_KEY_ANGLE"])
    key_xy = (c["RING_KEY_CR"] * math.cos(a_), c["RING_KEY_CR"] * math.sin(a_))
    A, SCR_R = c["PIN_PCD_R"], c["CAP_SCREW_PCD"] / 2
    motor = None
    parts = []                           # (link, layer, assembled position, colour)
    for label, fname, col, z0, k, pos in items:
        xy = [(A * math.cos(math.radians(g)), A * math.sin(math.radians(g))) for g in ANG] if pos else [(0.0, 0.0)]
        for i, (x, y) in enumerate(xy):
            lk = asm.newObject("App::Link", label.replace(" ", "_") + ("" if pos is None else "_%d" % (i + 1)))
            lk.LinkedObject = body(fname)
            lk.Label = label + ("" if pos is None else " #%d" % (i + 1))
            base = 0.0 if fname.startswith("nema") else z0
            parts.append((lk, k, V(x, y, base), col))
            if fname.startswith("nema"):
                motor = lk

    # plate washer is for stacked stages only; exploded between the plate and the ring (1.35: below the M3x8 heads)
    carrier_layer = next(i[4] for i in items if i[1] == "carrier.FCStd")
    # loose parts: ring pin, D-flat keys (optional, for D shafts) in the sun bore and the carrier bore
    for name, label, fname, k, p, col in (
            ("Plate_washer", "1W Plate washer (stacked stage only)", "plate_washer.FCStd", 1.35,
             V(0, 0, c["PLATE_WASHER_Z0"]), (0.95, 0.75, 0.2)),
            ("Ring_key", "14 Ring key pin", "ring_key.FCStd", 1.6, V(key_xy[0], key_xy[1], c["PLATE_FLOOR_T"]), (0.9, 0.9, 0.2)),
            ("Shaft_key_sun", "15 Shaft flat key (sun)", "shaft_flat_key.FCStd", 3.5, V(0, 0, c["SUN_HUB_Z0"]), (0.9, 0.4, 0.7)),
            ("Shaft_key_out", "15 Shaft flat key (carrier)", "shaft_flat_key.FCStd", carrier_layer + 0.5,
             V(0, 0, c["CARRIER_TOP_Z"] - c["SHAFT_KEY_L"]), (0.9, 0.4, 0.7))):
        lk = asm.newObject("App::Link", name)
        lk.LinkedObject = body(fname)
        lk.Label = label
        parts.append((lk, k, p, col))
        if lk.LinkedObject.ViewObject:
            lk.LinkedObject.ViewObject.ShapeColor = col
            lk.LinkedObject.Document.save()

    # M3x35 cap screws: head down to the cap top, shank into the plate wall
    shaft = Part.makeCylinder(1.5, c["CAP_SCREW_L"], V(0, 0, -c["CAP_SCREW_HEAD_H"] - c["CAP_SCREW_L"]))
    screw = shaft.fuse(Part.makeCylinder(2.5, c["CAP_SCREW_HEAD_H"], V(0, 0, -c["CAP_SCREW_HEAD_H"])))
    s0 = asm.newObject("Part::Feature", "Screw_M3x35_1")
    s0.Label = "Screw M3x35 #1"
    s0.Shape = screw
    for i in range(4):
        x, y = SCR_R * math.cos(math.radians(90 * i)), SCR_R * math.sin(math.radians(90 * i))
        if i == 0:
            lk = s0
        else:
            lk = asm.newObject("App::Link", "Screw_M3x35_%d" % (i + 1))
            lk.LinkedObject = s0
            lk.Label = "Screw M3x35 #%d" % (i + 1)
        parts.append((lk, screw_layer, V(x, y, c["OUT_TOP_Z"]), (0.05, 0.05, 0.05)))
    doc.recompute()

    # M3 hex nuts seated in the pockets under the plate lugs, vertex pointing radially (layer -1: they drop below the plate)
    NUT_COL = (0.75, 0.75, 0.78)
    NUT_DROP = 5.0
    nb = body("nut_m3.FCStd")
    for i in range(4):
        x, y = SCR_R * math.cos(math.radians(90 * i)), SCR_R * math.sin(math.radians(90 * i))
        lk = asm.newObject("App::Link", "Nut_M3_%d" % (i + 1))
        lk.LinkedObject = nb
        lk.Label = "Nut M3 #%d" % (i + 1)
        parts.append((lk, -NUT_DROP / GAP, App.Placement(V(x, y, 0.0), App.Rotation(V(0, 0, 1), 90 * i)), NUT_COL))
    doc.recompute()

    # M3x8 motor screws: plate -> motor, head sunk in the boss counterbore (head top flush with the boss top)
    ms = Part.makeCylinder(1.5, c["MOTOR_SCREW_L"], V(0, 0, -3.0 - c["MOTOR_SCREW_L"])).fuse(Part.makeCylinder(2.75, 3.0, V(0, 0, -3.0)))
    HPm = c["MOTOR_HOLE_PITCH"] / 2
    m0 = asm.newObject("Part::Feature", "Screw_M3x8_1")
    m0.Label = "Screw M3x8 #1"
    m0.Shape = ms
    for i, (x, y) in enumerate([(HPm, HPm), (-HPm, HPm), (-HPm, -HPm), (HPm, -HPm)]):
        if i == 0:
            lk = m0
        else:
            lk = asm.newObject("App::Link", "Screw_M3x8_%d" % (i + 1))
            lk.LinkedObject = m0
            lk.Label = "Screw M3x8 #%d" % (i + 1)
        parts.append((lk, 1.5, V(x, y, c["PLATE_BOSS_TOP_Z"]), (0.05, 0.05, 0.05)))
    doc.recompute()

    # joints: motor grounded, everything else Fixed to the motor at its assembled position
    g = jg.newObject("App::FeaturePython", "GroundedJoint")
    JointObject.GroundedJoint(g, motor)
    JointObject.ViewProviderGroundedJoint(g.ViewObject)
    for lk, k, pos, col in parts:
        if lk is motor:
            continue
        j = jg.newObject("App::FeaturePython", "Fixed_" + lk.Name)
        JointObject.Joint(j, 0)           # 0 = Fixed
        JointObject.ViewProviderJoint(j.ViewObject)
        j.Proxy.setJointConnectors(j, [[motor, ["", ""]], [lk, ["", ""]]])
        j.Offset1 = pos if isinstance(pos, App.Placement) else App.Placement(pos, App.Rotation())
    doc.recompute()
    asm.solve()
    # Colours live on the source Bodies (saved in their own files): a Link then shows them after every reload.
    # (A per-Link material override is NOT restored correctly when the file is re-opened.)
    done = set()
    for (label, fname, col, *_r) in items:
        if fname not in done and bodies[fname].ViewObject:
            bodies[fname].ViewObject.ShapeColor = col
            bodies[fname].Document.save()
            done.add(fname)
    if s0.ViewObject:
        s0.ViewObject.ShapeColor = (0.05, 0.05, 0.05)
    if nb.ViewObject:
        nb.ViewObject.ShapeColor = NUT_COL
        nb.Document.save()
    if m0.ViewObject:
        m0.ViewObject.ShapeColor = (0.05, 0.05, 0.05)
    for o in jg.Group:                    # hide the joint coordinate-system gizmos
        if o.ViewObject:
            o.ViewObject.Visibility = False

    # exploded view: one Move per layer, same layers / gap as the old macro
    vg = UtilsAssembly.getViewGroup(asm)
    ev = vg.newObject("App::FeaturePython", "Exploded View")
    CommandCreateView.ExplodedView(ev)
    CommandCreateView.ViewProviderExplodedView(ev.ViewObject)
    moves = []
    for k in sorted({p[1] for p in parts if p[1] != 0}):
        mv = asm.newObject("App::FeaturePython", "Move_layer_%02d" % int(k * 10))
        CommandCreateView.ExplodedViewStep(mv, 0)
        CommandCreateView.ViewProviderExplodedViewStep(mv.ViewObject)
        mv.MovementTransform = App.Placement(V(0, 0, -5.0 if k == -1 else k * GAP), App.Rotation())
        mv.References = [asm, [p[0].Name + "." for p in parts if p[1] == k]]
        moves.append(mv)
    ev.Group = moves
    for mv in moves:
        mv.Visibility = False
    doc.recompute()

    bad = [o.Label for o in doc.Objects if "Invalid" in o.State or "Error" in o.State]
    bb = App.BoundBox()
    for lk, *_ in parts:
        bb.add(lk.Shape.BoundBox)
    zs = sorted(round(lk.Placement.Base.z, 2) for lk, *_ in parts)
    doc.save()
    print("%s: parts %d, joints %d, moves %d, bbox z %.1f..%.1f, bad %s" % (
        variant, len(parts), len(asm.Joints), len(moves), bb.ZMin, bb.ZMax, bad))
    return doc, asm, ev
