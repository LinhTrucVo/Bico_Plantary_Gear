import math
import FreeCAD as App
import Part
from FreeCAD import Vector as V
from fcgear import fcgear, involute

M, PA = 1.0, math.radians(20.0)
OUT = "D:\\learn\\freeCAD\\plantary_reducer\\plantary_oilite_reducer\\"
COMMON = "D:\\learn\\freeCAD\\plantary_reducer\\common\\"
SHARED = {"sun.FCStd", "housing_ring.FCStd"}
PCD_R = 29.0          # PCD 58 radius (housing bolts / heat inserts)
ANG = [(PCD_R, 0), (0, PCD_R), (-PCD_R, 0), (0, -PCD_R)]


def gear_wire(z, internal=False):
    w = fcgear.FCWireBuilder()
    fn = involute.CreateInternalGear if internal else involute.CreateExternalGear
    fn(w, M, z, PA)
    return [g.toBSpline() if isinstance(g, Part.BezierCurve) else g for g in w.wire]


def new_doc(name):
    if name in App.listDocuments():
        App.closeDocument(name)
    return App.newDocument(name)


def new_body(doc, label):
    body = doc.addObject("PartDesign::Body", "Body")
    body.Label = label
    xy = [f for f in body.Origin.OriginFeatures if f.Role == "XY_Plane"][0]
    return body, xy


def sketch(body, xy, name, z=0.0):
    sk = body.newObject("Sketcher::SketchObject", name)
    sk.AttachmentSupport = [(xy, "")]
    sk.MapMode = "FlatFace"
    sk.AttachmentOffset = App.Placement(V(0, 0, z), App.Rotation())
    return sk


def circ(sk, x, y, r):
    sk.addGeometry(Part.Circle(V(x, y, 0), V(0, 0, 1), r), False)


def add(sk, geos):
    for g in geos:
        sk.addGeometry(g, False)


def feat(body, kind, name, sk, length):
    f = body.newObject("PartDesign::" + kind, name)
    f.Profile = sk
    f.Length = length
    return f


def finish(doc, body, fname, label):
    doc.recompute()
    s = body.Shape
    bad = [o.Name for o in doc.Objects if "Invalid" in o.State or "Error" in o.State]
    print(label, "valid:", s.isValid(), "vol:", round(s.Volume, 1),
          "z:", round(s.BoundBox.ZMin, 2), round(s.BoundBox.ZMax, 2), "errors:", bad)
    doc.saveAs((COMMON if fname in SHARED else OUT) + fname)


# ---------- Sun ----------
doc = new_doc("Sun")
body, xy = new_body(doc, "Sun gear")
sk = sketch(body, xy, "SunProfile")
add(sk, gear_wire(12))
a0 = math.atan2(1.5, 2.0)  # D-bore: r2.5 with flat at x=2.0
sk.addGeometry(Part.ArcOfCircle(Part.Circle(V(0, 0, 0), V(0, 0, 1), 2.5), a0, 2 * math.pi - a0), False)
sk.addGeometry(Part.LineSegment(V(2, 1.5, 0), V(2, -1.5, 0)), False)
feat(body, "Pad", "SunPad", sk, 14.0)
finish(doc, body, "sun.FCStd", "Sun")

# ---------- Planet (1 máº«u, in 3 cÃ¡i) ----------
doc = new_doc("Planet")
body, xy = new_body(doc, "Planet gear (x3)")
sk = sketch(body, xy, "PlanetProfile")
add(sk, gear_wire(18))
circ(sk, 0, 0, 2.0)                      # 4 mm bore, 3x4x10 bushing pressed in
feat(body, "Pad", "PlanetPad", sk, 10.0)
finish(doc, body, "planet.FCStd", "Planet")

# ---------- Sun, round bore (no flat) ----------
doc = new_doc("SunRound")
body, xy = new_body(doc, "Sun gear (round bore)")
sk = sketch(body, xy, "SunProfile")
add(sk, gear_wire(12))
circ(sk, 0, 0, 2.5)
feat(body, "Pad", "SunPad", sk, 14.0)
finish(doc, body, "sun_round.FCStd", "SunRound")

# ---------- Housing ring (lower half, ring gear) ----------
RING_H, SPIG_R, SPIG_H = 11.5, 25.3, 2.0
doc = new_doc("HousingRing")
body, xy = new_body(doc, "Housing ring")
sk = sketch(body, xy, "RingProfile")
circ(sk, 0, 0, 34)
for x, y in ANG:
    circ(sk, x, y, 3.4 / 2)
feat(body, "Pad", "RingPad", sk, RING_H)
g = sketch(body, xy, "RingGearCut", RING_H)
add(g, gear_wire(48, internal=True))
feat(body, "Pocket", "RingGearF", g, RING_H)
sp = sketch(body, xy, "SpigotSketch", RING_H)
circ(sp, 0, 0, SPIG_R)
circ(sp, 0, 0, 23.5)
feat(body, "Pad", "SpigotPad", sp, SPIG_H)
finish(doc, body, "housing_ring.FCStd", "HousingRing")

# ---------- Housing cap (bearing seat), z=0 at mating face ----------
CAP_H = 17.5
doc = new_doc("HousingCap")
body, xy = new_body(doc, "Housing cap")
sk = sketch(body, xy, "CapProfile")
circ(sk, 0, 0, 34)
circ(sk, 0, 0, 16)
for x, y in ANG:
    circ(sk, x, y, 3.4 / 2)
feat(body, "Pad", "CapPad", sk, CAP_H)
for name, z, r, depth in [("SpigotRecess", 0, 25.5, SPIG_H + 0.2)]:
    p = sketch(body, xy, name, z)
    circ(p, 0, 0, r)
    f = feat(body, "Pocket", name + "F", p, depth)
    f.Reversed = True
for name, z, r, depth in [("CarrierCut", 0, 23.5, 6.0), ("BushingSeat", 6.0, 16.95, 10.0)]:
    p = sketch(body, xy, name, z)
    circ(p, 0, 0, r)
    f = feat(body, "Pocket", name + "F", p, depth)
    f.Reversed = True
cb = sketch(body, xy, "BoltCounterbore", CAP_H)
for x, y in ANG:
    circ(cb, x, y, 3.0)
feat(body, "Pocket", "BoltCounterboreF", cb, 3.0)
finish(doc, body, "housing_cap.FCStd", "HousingCap")

# ---------- Carrier ----------
doc = new_doc("Carrier")
body, xy = new_body(doc, "Carrier")
p1 = sketch(body, xy, "PlateSketch", 0)
circ(p1, 0, 0, 22)
circ(p1, 0, 0, 3)
feat(body, "Pad", "PlatePad", p1, 5.0)
p2 = sketch(body, xy, "ShoulderSketch", 5)
circ(p2, 0, 0, 16.5)
circ(p2, 0, 0, 3)
feat(body, "Pad", "ShoulderPad", p2, 0.5)
p3 = sketch(body, xy, "HubSketch", 5.5)
circ(p3, 0, 0, 14.95)
circ(p3, 0, 0, 3)
feat(body, "Pad", "HubPad", p3, 15.5)
pins = sketch(body, xy, "PinHoleSketch", 0)
for ang in (90, 210, 330):
    r = math.radians(ang)
    circ(pins, 15 * math.cos(r), 15 * math.sin(r), 2.9 / 2)
pf = feat(body, "Pocket", "PinHoleF", pins, 4.5)
pf.Reversed = True
ip = 11 / math.sqrt(2)
ins = sketch(body, xy, "InsertSketch", 21)
for x, y in [(ip, ip), (-ip, ip), (-ip, -ip), (ip, -ip)]:
    circ(ins, x, y, 4.2 / 2)
feat(body, "Pocket", "InsertF", ins, 6.0)
finish(doc, body, "carrier.FCStd", "Carrier")


# ---------- Hardware (simplified, no balls/cage) ----------
def tube(name, label, fname, od, idia, length):
    d = new_doc(name)
    b, plane = new_body(d, label)
    s_ = sketch(b, plane, name + "Profile")
    circ(s_, 0, 0, od / 2)
    if idia:
        circ(s_, 0, 0, idia / 2)
    feat(b, "Pad", name + "Pad", s_, length)
    finish(d, b, fname, name)


tube("Bushing30", "Metal bushing 30x34x10", "bushing_30x34x10.FCStd", 34, 30, 10)
tube("ThrustWasher", "Thrust washer 30.2x36x0.5", "thrust_washer_30x36x0.5.FCStd", 36, 30.2, 0.5)
tube("Pin", "Steel pin 3x15", "pin_3x15.FCStd", 3, 0, 15)
tube("Washer", "Shim washer 3.2x5.5x0.4", "washer_shim.FCStd", 5.5, 3.2, 0.4)
tube("Bushing", "Bushing 3x4x10", "bushing_3x4x10.FCStd", 4, 3, 10)
