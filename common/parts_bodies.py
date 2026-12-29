"""Builds every 3D part body from the macros at the top of gearbox_sketches.py.

Run:  freecadcmd.exe common\parts_bodies.py
Local z = 0 is each part's own base; the assembly z of that base is printed in BASE_Z.
"""
import math
import FreeCAD as App
import Part
import Sketcher
from FreeCAD import Vector as V
from fcgear import fcgear, involute

import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + os.sep
COMMON, OIL, BRG = ROOT + "common" + os.sep, ROOT + "plantary_oilite_reducer" + os.sep, ROOT + "plantary_bearing_reducer" + os.sep

import sys
sys.path[:0] = [COMMON.rstrip(os.sep), OIL.rstrip(os.sep), BRG.rstrip(os.sep)]
from common_calib import *
from oilite_calib import *
from bearing_calib import *
from gear_profile import gear_geometry

M, PA = GEAR_MODULE, math.radians(20.0)
PLATE_OD = RING_GEAR_OUT_DIA_MM + 2 * RING_WALL_MM
HP = MOTOR_HOLE_PITCH / 2
SCR_R = CAP_SCREW_PCD / 2
CAP_Z0 = PLATE_WALL_TOP_Z
CAP_T = OUT_TOP_Z - CAP_Z0
SHAFT_TOP = CARRIER_TOP_Z - CARRIER_Z0
SCREWS = [(SCR_R * math.cos(math.radians(90 * k)), SCR_R * math.sin(math.radians(90 * k))) for k in range(CAP_SCREW_N)]
TOPHOLES = [(SHAFT_HOLE_PCD / 2 * math.cos(math.radians(90 * k)),
             SHAFT_HOLE_PCD / 2 * math.sin(math.radians(90 * k))) for k in range(SHAFT_HOLE_N)]
PINS = [(PIN_PCD_R * math.cos(math.radians(g)), PIN_PCD_R * math.sin(math.radians(g))) for g in (90, 210, 330)]
BASE_Z = {"motor": 0, "plate": 0, "ring": PLATE_FLOOR_T, "sun": SUN_HUB_Z0, "planet": PLANET_Z0,
          "carrier": CARRIER_Z0, "cap": CAP_Z0, "washer": GEAR_TOP_Z, "out": OUT_Z0}


def gear_wire(z, internal=False):
    return gear_geometry(M, z, 20.0, internal, CLEARANCE_TOOTH_WIDTH, CLEARANCE_TOOTH_HEIGHT)


def new_body(name, label):
    if name in App.listDocuments():
        App.closeDocument(name)
    doc = App.newDocument(name)
    body = doc.addObject("PartDesign::Body", "Body")
    body.Label = label
    return doc, body, [f for f in body.Origin.OriginFeatures if f.Role == "XY_Plane"][0]


def sketch(body, xy, name, z=0.0):
    sk = body.newObject("Sketcher::SketchObject", name)
    sk.AttachmentSupport = [(xy, "")]
    sk.MapMode = "FlatFace"
    sk.AttachmentOffset = App.Placement(V(0, 0, z), App.Rotation())
    return sk


def circ(sk, x, y, d):
    sk.addGeometry(Part.Circle(V(x, y, 0), V(0, 0, 1), d / 2), False)


def lug_key(sk, ang, grow=0.0):
    """Closed anti-slide key profile: lug-rim arc + body-circle arc + flat chord (see lug_key_profile)."""
    g = lug_key_profile(ang, grow)
    (cx, cy), la, ba = g["lug_c"], g["lug_arc"], g["body_arc"]
    n = sk.GeometryCount
    sk.addGeometry(Part.ArcOfCircle(Part.Circle(V(cx, cy, 0), V(0, 0, 1), g["lug_r"]), la[0], la[1]), False)
    sk.addGeometry(Part.ArcOfCircle(Part.Circle(V(0, 0, 0), V(0, 0, 1), g["body_r"]), ba[0], ba[1]), False)
    sk.addGeometry(Part.LineSegment(V(*g["p_in"], 0), V(*g["p_out"], 0)), False)
    sk.addConstraint(Sketcher.Constraint("Coincident", n, 2, n + 1, 2))
    sk.addConstraint(Sketcher.Constraint("Coincident", n + 1, 1, n + 2, 1))
    sk.addConstraint(Sketcher.Constraint("Coincident", n + 2, 2, n, 1))


def hexagon(sk, x, y, af, rot=0.0):
    rc = af / math.sqrt(3)
    pts = [(x + rc * math.cos(math.radians(rot + 60 * k)), y + rc * math.sin(math.radians(rot + 60 * k))) for k in range(6)]
    for k in range(6):
        sk.addGeometry(Part.LineSegment(V(*pts[k], 0), V(*pts[(k + 1) % 6], 0)), False)
    for k in range(6):
        sk.addConstraint(Sketcher.Constraint("Coincident", sk.GeometryCount - 6 + k, 2, sk.GeometryCount - 6 + (k + 1) % 6, 1))


def radial_rect(sk, r0, r1, w, ang, cx=0.0, cy=0.0):
    """Rectangle spanning radius r0..r1, width w, centred on the ray at angle ang (deg)."""
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    pts = [(r0 * c - w / 2 * s, r0 * s + w / 2 * c), (r1 * c - w / 2 * s, r1 * s + w / 2 * c),
           (r1 * c + w / 2 * s, r1 * s - w / 2 * c), (r0 * c + w / 2 * s, r0 * s - w / 2 * c)]
    pts = [(x + cx, y + cy) for x, y in pts]
    n = sk.GeometryCount
    for k in range(4):
        sk.addGeometry(Part.LineSegment(V(*pts[k], 0), V(*pts[(k + 1) % 4], 0)), False)
    for k in range(4):
        sk.addConstraint(Sketcher.Constraint("Coincident", n + k, 2, n + (k + 1) % 4, 1))


def d_bore(sk, d=SUN_GEAR_IN_DIA_MM, flat=4.5):
    r, f = d / 2, flat - d / 2
    t = math.asin(f / r)
    sk.addGeometry(Part.ArcOfCircle(Part.Circle(V(), V(0, 0, 1), r), math.pi - t, 2 * math.pi + t), False)
    sk.addGeometry(Part.LineSegment(V(r * math.cos(t), f, 0), V(-r * math.cos(t), f, 0)), False)
    sk.addConstraint(Sketcher.Constraint("Coincident", sk.GeometryCount - 2, 2, sk.GeometryCount - 1, 1))
    sk.addConstraint(Sketcher.Constraint("Coincident", sk.GeometryCount - 2, 1, sk.GeometryCount - 1, 2))


def feat(body, kind, name, sk, length, up=False):
    """Pad grows along +z; Pocket cuts toward -z unless up=True (then +z)."""
    f = body.newObject("PartDesign::" + kind, name)
    f.Profile = sk
    f.Length = length
    if up:
        f.Reversed = True
    return f


def save(doc, body, path, label):
    doc.recompute()
    s = body.Shape
    bad = [o.Name for o in doc.Objects if "Invalid" in o.State or "Error" in o.State]
    print(f"{label:22s} valid={s.isValid()} solids={len(s.Solids)} vol={s.Volume:9.1f} "
          f"z={s.BoundBox.ZMin:.2f}..{s.BoundBox.ZMax:.2f} xy={s.BoundBox.XLength:.1f}x{s.BoundBox.YLength:.1f} err={bad}")
    doc.saveAs(path)


def tube(name, label, path, od, idm, h, key=False, groove=0.0):
    """key: radial rib on the OD; groove: inner-bore groove, value = hole compensation."""
    doc, b, xy = new_body(name, label)
    sk = sketch(b, xy, name + "Profile")
    circ(sk, 0, 0, od)
    if idm:
        circ(sk, 0, 0, idm)
    feat(b, "Pad", name + "Pad", sk, h)
    if key:
        sk = sketch(b, xy, name + "Key")
        radial_rect(sk, od / 2 - 0.5, od / 2 + STACK_KEY_D, STACK_KEY_W, STACK_KEY_ANGLE)
        feat(b, "Pad", name + "KeyPad", sk, h)
    if groove:
        sk = sketch(b, xy, name + "Groove", h)
        radial_rect(sk, idm / 2 - 0.5, idm / 2 + STACK_KEY_D + groove, STACK_KEY_W + groove, STACK_KEY_ANGLE)
        feat(b, "Pocket", name + "GrooveF", sk, h)
    save(doc, b, path, name)


# ---------- Motor (z = 0 is the motor face) ----------
def build_motor():
    W, L, C = STEPPER_SIZE_MM + 0.3, 40.0, 5.0
    doc, b, xy = new_body("Motor", "NEMA17 42x40 (symbolic)")
    h = W / 2
    pts = [(-h + C, -h), (h - C, -h), (h, -h + C), (h, h - C), (h - C, h), (-h + C, h), (-h, h - C), (-h, -h + C)]
    sk = sketch(b, xy, "BodyProfile")
    for k in range(len(pts)):
        sk.addGeometry(Part.LineSegment(V(*pts[k], 0), V(*pts[(k + 1) % len(pts)], 0)), False)
    for k in range(len(pts)):
        sk.addConstraint(Sketcher.Constraint("Coincident", k, 2, (k + 1) % len(pts), 1))
    feat(b, "Pad", "MotorBody", sk, L).Reversed = True
    sk = sketch(b, xy, "PilotBoss")
    circ(sk, 0, 0, MOTOR_PILOT_D)
    feat(b, "Pad", "Boss", sk, MOTOR_PILOT_H)
    sk = sketch(b, xy, "ShaftD")
    circ(sk, 0, 0, STEPPER_SHAFT_D)
    feat(b, "Pad", "Shaft", sk, STEPPER_SHAFT_LENGTH)
    sk = sketch(b, xy, "MountHoles")
    for sx in (-1, 1):
        for sy in (-1, 1):
            circ(sk, sx * HP, sy * HP, 3.0)
    feat(b, "Pocket", "M3Holes", sk, 4.5)
    save(doc, b, COMMON + "nema17_motor.FCStd", "Motor")


# ---------- Motor plate ----------
def build_plate():
    doc, b, xy = new_body("MotorPlate", "Tam de motor")
    FL, BT, WT = PLATE_FLOOR_T, PLATE_BOSS_TOP_Z, PLATE_WALL_TOP_Z
    sk = sketch(b, xy, "Floor")
    circ(sk, 0, 0, PLATE_OD)
    circ(sk, 0, 0, PLATE_BORE_D)
    feat(b, "Pad", "FloorPad", sk, FL)
    sk = sketch(b, xy, "Wall", FL)
    circ(sk, 0, 0, PLATE_OD)
    circ(sk, 0, 0, RECESS_D)
    feat(b, "Pad", "WallPad", sk, WT - FL)
    sk = sketch(b, xy, "Lugs", 0)
    for x, y in SCREWS:
        circ(sk, x, y, LUG_D)
    feat(b, "Pad", "LugPad", sk, WT)
    sk = sketch(b, xy, "Boss", FL)
    circ(sk, 0, 0, PLATE_BOSS_D)
    circ(sk, 0, 0, PLATE_BORE_D)
    feat(b, "Pad", "BossPad", sk, BT - FL)
    pos = [(HP, HP), (-HP, HP), (-HP, -HP), (HP, -HP)]
    sk = sketch(b, xy, "MotorHoles", 0)
    for x, y in pos:
        circ(sk, x, y, MOTOR_THR_D)
    feat(b, "Pocket", "MotorHolesF", sk, BT - MOTOR_CSK_H, up=True)
    sk = sketch(b, xy, "Countersinks", BT)
    for x, y in pos:
        circ(sk, x, y, MOTOR_CSK_D)
    feat(b, "Pocket", "CountersinkF", sk, MOTOR_CSK_H)
    # NEMA23 flange: the hole circle (r 33.3) crosses the ring wall, so the head pocket is cut from the wall top down
    h23 = NEMA23_HOLE_PITCH / 2
    pos23 = [(h23, h23), (-h23, h23), (-h23, -h23), (h23, -h23)]
    sk = sketch(b, xy, "Nema23Holes", 0)
    for x, y in pos23:
        circ(sk, x, y, MOTOR_THR_D)
    feat(b, "Pocket", "Nema23HolesF", sk, NEMA23_CSK_Z, up=True)
    sk = sketch(b, xy, "Nema23Heads", WT)
    for x, y in pos23:
        circ(sk, x, y, MOTOR_CSK_D)
    feat(b, "Pocket", "Nema23HeadsF", sk, WT - NEMA23_CSK_Z)
    sk = sketch(b, xy, "CapScrewHoles", WT)
    for x, y in SCREWS:
        circ(sk, x, y, CAP_SCREW_CLEAR_D)
    feat(b, "Pocket", "CapScrewHolesF", sk, WT)
    sk = sketch(b, xy, "NutPockets", 0)
    for x, y in SCREWS:
        hexagon(sk, x, y, NUT_POCKET_AF, math.degrees(math.atan2(y, x)))
    feat(b, "Pocket", "NutPocketsF", sk, NUT_POCKET_H, up=True)
    sk = sketch(b, xy, "RingKeyGroove", WT)
    circ(sk, RING_KEY_CR * math.cos(math.radians(RING_KEY_ANGLE)), RING_KEY_CR * math.sin(math.radians(RING_KEY_ANGLE)), PLATE_KEY_GROOVE_D)
    feat(b, "Pocket", "RingKeyGrooveF", sk, PLATE_KEY_H)
    sk = sketch(b, xy, "PlateWasherSeat", BT)
    for ang in PLATE_WASHER_ANGLES:
        radial_rect(sk, PLATE_BORE_D / 2 - 1, PLATE_WASHER_SEAT_R, PLATE_WASHER_SEAT_W, ang)
    feat(b, "Pocket", "PlateWasherSeatF", sk, BT - PLATE_WASHER_Z0)
    sk = sketch(b, xy, "LugSlots", WT)
    for ang in LUG_KEY_ANGLES:
        lug_key(sk, ang, PLATE_HOLE_COMP / 2)
    feat(b, "Pocket", "LugSlotsF", sk, LUG_KEY_H + PLATE_HOLE_COMP)
    save(doc, b, COMMON + "motor_plate.FCStd", "Motor plate")


# ---------- Plate washer (stacked stages only): disc + 4 ears resting in the plate notches ----------
def build_plate_washer():
    doc, b, xy = new_body("PlateWasher", "Plate washer")
    sk = sketch(b, xy, "Disc")
    circ(sk, 0, 0, PLATE_WASHER_OD)
    circ(sk, 0, 0, PLATE_WASHER_BORE_D)
    feat(b, "Pad", "DiscPad", sk, PLATE_WASHER_H)
    sk = sketch(b, xy, "Ears")
    for ang in PLATE_WASHER_ANGLES:
        radial_rect(sk, PLATE_WASHER_OD / 2 - 1, PLATE_WASHER_TAB_R, PLATE_WASHER_TAB_W, ang)
    feat(b, "Pad", "EarsPad", sk, PLATE_WASHER_H)
    save(doc, b, COMMON + "plate_washer.FCStd", "Plate washer")


# ---------- M3 hex nut (vertex on +x; thread drawn as a plain hole) ----------
def build_nut():
    doc, b, xy = new_body("NutM3", "M3 hex nut")
    sk = sketch(b, xy, "Hex")
    hexagon(sk, 0, 0, NUT_AF, 0)
    circ(sk, 0, 0, NUT_BORE_D)
    feat(b, "Pad", "HexPad", sk, NUT_M3_H)
    save(doc, b, COMMON + "nut_m3.FCStd", "M3 nut")


# ---------- Gears ----------
def build_gears():
    for name, round_bore in (("sun_16T", True),):
        doc, b, xy = new_body("Sun", "Sun gear 16T")
        sk = sketch(b, xy, "Hub")
        circ(sk, 0, 0, SUN_GEAR_HUB_DIA_MM)
        circ(sk, 0, 0, SUN_GEAR_IN_DIA_MM)
        feat(b, "Pad", "HubPad", sk, SUN_GEAR_HUB_HEIGHT_MM)
        sk = sketch(b, xy, "Gear", SUN_GEAR_HUB_HEIGHT_MM)
        for g in gear_wire(SUN_GEAR_NUM):
            sk.addGeometry(g, False)
        circ(sk, 0, 0, SUN_GEAR_IN_DIA_MM)
        feat(b, "Pad", "GearPad", sk, SUN_GEAR_HEIGHT_MM)
        pl = [f for f in b.Origin.OriginFeatures if f.Role == "YZ_Plane"][0]
        for ang in SUN_SET_SCREW_ANGLES:
            sk = b.newObject("Sketcher::SketchObject", "SetScrew%d" % ang)
            sk.AttachmentSupport = [(pl, "")]
            sk.MapMode = "FlatFace"
            sk.AttachmentOffset = App.Placement(V(), App.Rotation(V(0, 1, 0), ang))   # sketch normal -> angle ang
            sk.addGeometry(Part.Circle(V(0, SUN_SET_SCREW_Z, 0), V(0, 0, 1), SUN_SET_SCREW_TAP_D / 2), False)
            pk = feat(b, "Pocket", "SetScrewHole%d" % ang, sk, SUN_GEAR_HUB_DIA_MM / 2 + 1)
            pk.Reversed = True                                                       # from the axis outwards
            doc.recompute()
            q = V(math.cos(math.radians(ang)), math.sin(math.radians(ang)), 0) * 4.0
            z = V(0, 0, SUN_SET_SCREW_Z)
            assert not b.Shape.isInside(q + z, 1e-6, True) and b.Shape.isInside(q * -1 + z, 1e-6, True), ("sun set screw", ang)
        sk = sketch(b, xy, "BoreKeyGroove", SUN_GEAR_TOTAL_HEIGHT_MM)
        r = SUN_GEAR_IN_DIA_MM / 2
        radial_rect(sk, r - 0.5, r + BORE_KEY_D + SUN_HOLE_COMP, BORE_KEY_W + SUN_HOLE_COMP, BORE_KEY_ANGLE)
        feat(b, "Pocket", "BoreKeyGrooveF", sk, SUN_GEAR_TOTAL_HEIGHT_MM)
        save(doc, b, COMMON + name + ".FCStd", name)
    doc, b, xy = new_body("Planet", "Planet gear 20T")
    sk = sketch(b, xy, "Planet")
    for g in gear_wire(PLANET_GEAR_NUM):
        sk.addGeometry(g, False)
    circ(sk, 0, 0, PLANET_GEAR_IN_DIA_MM)
    feat(b, "Pad", "PlanetPad", sk, PLANET_GEAR_HEIGHT_MM)
    save(doc, b, COMMON + "planet_20T.FCStd", "Planet")
    doc, b, xy = new_body("Ring", "Ring gear 56T")
    sk = sketch(b, xy, "RingOuter")
    circ(sk, 0, 0, RING_OD)
    feat(b, "Pad", "RingPad", sk, RING_GEAR_HEIGHT_MM)
    sk = sketch(b, xy, "RingGearCut", RING_GEAR_HEIGHT_MM)
    for g in gear_wire(RING_GEAR_NUM, internal=True):
        sk.addGeometry(g, False)
    feat(b, "Pocket", "RingGearF", sk, RING_GEAR_HEIGHT_MM)
    sk = sketch(b, xy, "RingKey")
    circ(sk, RING_KEY_CR * math.cos(math.radians(RING_KEY_ANGLE)), RING_KEY_CR * math.sin(math.radians(RING_KEY_ANGLE)), RING_KEY_GROOVE_D)
    feat(b, "Pocket", "RingKeyF", sk, RING_GEAR_HEIGHT_MM, up=True)
    save(doc, b, COMMON + "ring_56T.FCStd", "Ring")


# ---------- Cap ----------
def build_cap():
    doc, b, xy = new_body("Cap", "Cap")
    sk = sketch(b, xy, "CapDisc")
    circ(sk, 0, 0, PLATE_OD)
    feat(b, "Pad", "CapPad", sk, CAP_T)
    sk = sketch(b, xy, "CapLugs", 0)
    for x, y in SCREWS:
        circ(sk, x, y, LUG_D)
    feat(b, "Pad", "CapLugPad", sk, CAP_T)
    sk = sketch(b, xy, "Bore")
    circ(sk, 0, 0, CAP_RECESS_D)
    feat(b, "Pocket", "BoreF", sk, CAP_T, up=True)
    sk = sketch(b, xy, "Lip", CAP_T)
    circ(sk, 0, 0, CAP_RECESS_D + 2)
    circ(sk, 0, 0, 2 * LIP_R)
    feat(b, "Pad", "LipPad", sk, CAP_LIP_T, up=True)
    sk = sketch(b, xy, "ScrewClearance", CAP_T)
    for x, y in SCREWS:
        circ(sk, x, y, CAP_SCREW_CLEAR_D)
    feat(b, "Pocket", "ScrewClearanceF", sk, CAP_T)
    sk = sketch(b, xy, "ScrewHeads", CAP_T)
    for x, y in SCREWS:
        circ(sk, x, y, CAP_SCREW_HEAD_D)
    feat(b, "Pocket", "ScrewHeadsF", sk, CAP_SCREW_HEAD_H)
    sk = sketch(b, xy, "LugKeys", 0)
    for ang in LUG_KEY_ANGLES:
        lug_key(sk, ang)
    feat(b, "Pad", "LugKeysPad", sk, LUG_KEY_H, up=True)
    sk = sketch(b, xy, "WasherGroove", 0)
    radial_rect(sk, CAP_RECESS_R - 0.5, CAP_RECESS_R + STACK_KEY_D + CAP_HOLE_COMP, STACK_KEY_W + CAP_HOLE_COMP, STACK_KEY_ANGLE)
    feat(b, "Pocket", "WasherGrooveF", sk, BEARING_TOP_Z - CAP_Z0, up=True)
    save(doc, b, COMMON + "housing_cap.FCStd", "Cap")


# ---------- Cap washer: ring stop + carrier cavity + bearing seat ----------
def build_washer():
    doc, b, xy = new_body("CapWasher", "Cap washer")
    sk = sketch(b, xy, "Disc")
    circ(sk, 0, 0, WASHER_OD)
    feat(b, "Pad", "DiscPad", sk, WASHER_H)
    z2 = CAP_CAVITY_TOP_Z - WASHER_Z0
    sk = sketch(b, xy, "Cavity")
    circ(sk, 0, 0, CAP_CAVITY_D)
    feat(b, "Pocket", "CavityF", sk, z2, up=True)
    sk = sketch(b, xy, "Seat", z2)
    circ(sk, 0, 0, CAP_BORE_D)
    feat(b, "Pocket", "SeatF", sk, WASHER_H - z2, up=True)
    sk = sketch(b, xy, "Key")
    radial_rect(sk, WASHER_R - 0.5, WASHER_R + STACK_KEY_D, STACK_KEY_W, STACK_KEY_ANGLE)
    feat(b, "Pad", "KeyPad", sk, WASHER_H)
    sk = sketch(b, xy, "SleeveGroove", z2)
    radial_rect(sk, BORE_CAP_R - 0.5, BORE_CAP_R + STACK_KEY_D + WASHER_HOLE_COMP, STACK_KEY_W + WASHER_HOLE_COMP, STACK_KEY_ANGLE)
    feat(b, "Pocket", "SleeveGrooveF", sk, WASHER_H - z2, up=True)
    save(doc, b, COMMON + "cap_washer.FCStd", "Cap washer")


# ---------- Carrier (per variant pin-hole diameter) ----------
def build_carrier(path, pin_d):
    doc, b, xy = new_body("Carrier", "Carrier")
    sk = sketch(b, xy, "Disc")
    circ(sk, 0, 0, CARRIER_DISC_D)
    feat(b, "Pad", "DiscPad", sk, CARRIER_DISC_T)
    sk = sketch(b, xy, "Shaft", CARRIER_DISC_T)
    circ(sk, 0, 0, OUT_SHAFT_D)
    feat(b, "Pad", "ShaftPad", sk, SHAFT_TOP - CARRIER_DISC_T)
    sk = sketch(b, xy, "PinHoles")
    for x, y in PINS:
        circ(sk, x, y, pin_d - PIN_PRESS)
    feat(b, "Pocket", "PinHolesF", sk, PIN_HOLE_DEPTH, up=True)
    sk = sketch(b, xy, "TopHoles", SHAFT_TOP)
    for x, y in TOPHOLES:
        circ(sk, x, y, SHAFT_HOLE_D)
    feat(b, "Pocket", "TopHolesF", sk, SHAFT_HOLE_DEPTH)
    sk = sketch(b, xy, "OutBore", SHAFT_TOP)
    circ(sk, 0, 0, OUT_BORE_D)
    feat(b, "Pocket", "OutBoreF", sk, OUT_BORE_DEPTH)
    sk = sketch(b, xy, "KeyGrooves", SHAFT_TOP)
    for x, y, r in [(0.0, 0.0, OUT_BORE_D / 2)] + [(x, y, SHAFT_HOLE_D / 2) for x, y in TOPHOLES]:
        radial_rect(sk, r - 0.5, r + BORE_KEY_D + CARRIER_HOLE_COMP, BORE_KEY_W + CARRIER_HOLE_COMP, BORE_KEY_ANGLE, x, y)
    assert OUT_BORE_DEPTH == SHAFT_HOLE_DEPTH
    feat(b, "Pocket", "KeyGroovesF", sk, OUT_BORE_DEPTH)
    zc = SHAFT_TOP - OUT_SCREW_Z
    pl = [f for f in b.Origin.OriginFeatures if f.Role == "YZ_Plane"][0]
    for ang in OUT_SCREW_ANGLES:
        d = V(math.cos(math.radians(ang)), math.sin(math.radians(ang)), 0)
        for tag, dia, r0, r1 in (("Tap", OUT_SCREW_TAP_D, 0, OUT_SCREW_CB_R0), ("Cb", OUT_SCREW_HEAD_D + CARRIER_HOLE_COMP, OUT_SCREW_CB_R0, OUT_SHAFT_D / 2 + 1)):
            done = False
            for off, sgn in ((r0, 1), (r0, -1), (-r0, 1), (-r0, -1)):
                for rev in (False, True):
                    sk = b.newObject("Sketcher::SketchObject", "Screw%s%d" % (tag, ang))
                    sk.AttachmentSupport = [(pl, "")]
                    sk.MapMode = "FlatFace"
                    sk.AttachmentOffset = App.Placement(V(), App.Rotation(V(0, 1, 0), sgn * ang)).multiply(App.Placement(V(0, 0, off), App.Rotation()))
                    sk.addGeometry(Part.Circle(V(0, zc, 0), V(0, 0, 1), dia / 2), False)
                    pk = feat(b, "Pocket", "Screw%sHole%d" % (tag, ang), sk, r1 - r0)
                    pk.Reversed = rev
                    doc.recompute()
                    mid = (r0 + r1) / 2
                    ok = (b.Shape.isInside(d * mid + V(0, 0, zc), 1e-6, True) is False
                          and b.Shape.isInside(d * -(mid) + V(0, 0, zc), 1e-6, True) is True)
                    if ok and pk.isValid():
                        done = True
                        break
                    b.removeObject(pk)
                    doc.removeObject(sk.Name)
                    doc.recompute()
                if done:
                    break
            assert done, ("carrier screw hole", tag, ang)
    save(doc, b, path, "Carrier " + path.split("\\")[-2])


# ---------- Loose D-flat key: fills the flat of a D motor / driven shaft, its rib sits in the bore groove ----------
def build_shaft_key():
    doc, b, xy = new_body("ShaftKey", "Shaft flat key")
    sk = sketch(b, xy, "Profile")
    fx, r, hw = SHAFT_KEY_FLAT_X, SHAFT_KEY_R, SHAFT_KEY_RIB_W / 2
    rot = App.Rotation(V(0, 0, 1), BORE_KEY_ANGLE)
    P_ = lambda u, t: rot.multVec(V(u, t, 0))
    a0, a1, base = math.asin(hw / r), math.acos(fx / r), math.radians(BORE_KEY_ANGLE)
    tip = STEPPER_SHAFT_D / 2 + BORE_KEY_D
    rim = math.sqrt(r ** 2 - hw ** 2)
    h = math.sqrt(r ** 2 - fx ** 2)
    circle = Part.Circle(V(), V(0, 0, 1), r)
    geo = [Part.LineSegment(P_(fx, -h), P_(fx, h)), Part.ArcOfCircle(circle, base + a0, base + a1),
           Part.LineSegment(P_(rim, hw), P_(tip, hw)), Part.LineSegment(P_(tip, hw), P_(tip, -hw)),
           Part.LineSegment(P_(tip, -hw), P_(rim, -hw)), Part.ArcOfCircle(circle, base - a1, base - a0)]
    for g in geo:
        sk.addGeometry(g, False)
    feat(b, "Pad", "KeyPad", sk, SHAFT_KEY_L)
    save(doc, b, COMMON + "shaft_flat_key.FCStd", "Shaft flat key")


build_motor()
build_plate()
build_plate_washer()
build_shaft_key()
build_nut()
build_gears()
build_cap()
build_washer()
build_carrier(COMMON + "carrier.FCStd", CARRIER_PIN_D)
tube("RingKey", "Ring anti-rotation pin", COMMON + "ring_key.FCStd", RING_PIN_D, 0, PLATE_KEY_H)
tube("OutBushing", "Bushing 40x44x12", OIL + "bushing_40x44x12.FCStd", OUT_BUSH_OD, OUT_BUSH_ID, OUT_BUSH_H, key=True)
tube("OutSleeve", "Printed sleeve 60/44x12", OIL + "sleeve_60x44x12.FCStd", SLEEVE_OD, SLEEVE_ID, SLEEVE_H, key=True, groove=SLEEVE_HOLE_COMP)
tube("PlanetBushing", "Bushing 8x6x10", OIL + "bushing_8x6x10.FCStd", PLANET_BUSH_OD, PLANET_BUSH_ID, PLANET_BUSH_H)
tube("Pin6", "Pin 6", OIL + f"pin_6x{PIN_L:g}.FCStd", PIN_OIL_D, 0, PIN_L)
tube("Bearing6908", "Bearing 6908", BRG + "bearing_6908.FCStd", OUT_BEARING_OD, OUT_BEARING_ID, OUT_BEARING_H)
tube("Bearing693", "Bearing 693", BRG + "bearing_693.FCStd", PLANET_BRG_OD, PLANET_BRG_ID, PLANET_BRG_H)
tube("Spacer", "Spacer 3/5x2", BRG + "spacer_5x3x2.FCStd", PLANET_SPACER_OD, PLANET_SPACER_ID, PLANET_SPACER_H)
tube("Pin3", "Pin 3", BRG + f"pin_3x{PIN_L:g}.FCStd", PIN_BRG_D, 0, PIN_L)
tube("PinSleeve", f"Pin sleeve 3/6x{BRG_SLEEVE_H:g}", BRG + f"pin_sleeve_3x6x{BRG_SLEEVE_H:g}.FCStd", BRG_SLEEVE_OD, PIN_SLEEVE_ID, BRG_SLEEVE_H)
print("BASE_Z", BASE_Z, "PIN_L", PIN_L, "OUT_TOP_Z", OUT_TOP_Z)
