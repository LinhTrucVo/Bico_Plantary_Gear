import math
import FreeCAD as App
import Part
from FreeCAD import Vector as V

OUT = "D:\\learn\\freeCAD\\plantary_reducer\\plantary_oilite_reducer\\"
COMMON = "D:\\learn\\freeCAD\\plantary_reducer\\common\\"
W, L, C = 42.3, 40.0, 5.0      # square size, body length, corner cut
H = 31.0 / 2                   # M3 hole spacing / 2

if "Motor" in App.listDocuments():
    App.closeDocument("Motor")
doc = App.newDocument("Motor")
body = doc.addObject("PartDesign::Body", "Body")
body.Label = "NEMA17 42x40 (symbolic)"
xy = [f for f in body.Origin.OriginFeatures if f.Role == "XY_Plane"][0]


def sketch(name, z=0.0):
    sk = body.newObject("Sketcher::SketchObject", name)
    sk.AttachmentSupport = [(xy, "")]
    sk.MapMode = "FlatFace"
    sk.AttachmentOffset = App.Placement(V(0, 0, z), App.Rotation())
    return sk


def pad(name, sk, length, rev=False):
    f = body.newObject("PartDesign::Pad", name)
    f.Profile = sk
    f.Length = length
    f.Reversed = rev
    return f


h = W / 2
pts = [(-h + C, -h), (h - C, -h), (h, -h + C), (h, h - C), (h - C, h), (-h + C, h), (-h, h - C), (-h, -h + C)]
sk = sketch("BodyProfile")
for k in range(len(pts)):
    sk.addGeometry(Part.LineSegment(V(*pts[k], 0), V(*pts[(k + 1) % len(pts)], 0)), False)
for k in range(len(pts)):
    sk.addConstraint(__import__("Sketcher").Constraint("Coincident", k, 2, (k + 1) % len(pts), 1))
pad("MotorBody", sk, L, rev=True)          # z -40 .. 0, motor face at z=0

sk = sketch("PilotBoss")
sk.addGeometry(Part.Circle(V(), V(0, 0, 1), 11.0), False)
pad("Boss", sk, 2.0)                        # z 0 .. 2

r, flat = 2.5, 4.5
f = flat - r
t = math.asin(f / r)
sk = sketch("ShaftD")
sk.addGeometry(Part.ArcOfCircle(Part.Circle(V(), V(0, 0, 1), r), math.pi - t, 2 * math.pi + t), False)
sk.addGeometry(Part.LineSegment(V(r * math.cos(t), f, 0), V(-r * math.cos(t), f, 0)), False)
S = __import__("Sketcher")
sk.addConstraint(S.Constraint("Coincident", 0, 2, 1, 1))
sk.addConstraint(S.Constraint("Coincident", 0, 1, 1, 2))
pad("Shaft", sk, 24.0)                      # z 0 .. 24

sk = sketch("MountHoles")
for sx in (-1, 1):
    for sy in (-1, 1):
        sk.addGeometry(Part.Circle(V(sx * H, sy * H, 0), V(0, 0, 1), 1.5), False)
pk = body.newObject("PartDesign::Pocket", "M3Holes")
pk.Profile = sk
pk.Length = 4.5
pk.Reversed = False
doc.recompute()
s = body.Shape
bad = [o.Name for o in doc.Objects if "Invalid" in o.State or "Error" in o.State]
print("valid", s.isValid(), "vol", round(s.Volume, 1), "z", round(s.BoundBox.ZMin, 2), round(s.BoundBox.ZMax, 2),
      "xy", round(s.BoundBox.XLength, 2), round(s.BoundBox.YLength, 2), "errors", bad)
doc.saveAs(COMMON + "nema17_motor.FCStd")
