import FreeCAD as App
from FreeCAD import Vector as V

OUT = r"D:\learn\freeCAD\plantary_reducer\common\motor_plate.FCStd"
R, T = 34.0, 5.0
HP = 31.0 / 2          # motor hole half-spacing
BP = 58.0 / 2          # heat-insert PCD radius
INS_DEPTH = 4.5

if "MotorPlate" in App.listDocuments():
    App.closeDocument("MotorPlate")
doc = App.newDocument("MotorPlate")
body = doc.addObject("PartDesign::Body", "MotorPlate_Body")
body.Label = "Tam de motor"
xy = [f for f in body.Origin.OriginFeatures if f.Role == "XY_Plane"][0]


def circle(sk, x, y, r):
    sk.addGeometry(__import__("Part").Circle(V(x, y, 0), V(0, 0, 1), r), False)


# Profile: outer disc, centre bore, 4x M3 motor holes (through)
sk = body.newObject("Sketcher::SketchObject", "PlateProfile")
sk.AttachmentSupport = [(xy, "")]
sk.MapMode = "FlatFace"
circle(sk, 0, 0, R)
circle(sk, 0, 0, 23 / 2)
for x, y in [(HP, HP), (-HP, HP), (-HP, -HP), (HP, -HP)]:
    circle(sk, x, y, 3.4 / 2)

pad = body.newObject("PartDesign::Pad", "Plate")
pad.Profile = sk
pad.Length = T

# Blind heat-insert holes from the top face, 4.5 deep
ins = body.newObject("Sketcher::SketchObject", "InsertSketch")
ins.AttachmentSupport = [(xy, "")]
ins.MapMode = "FlatFace"
ins.AttachmentOffset = App.Placement(V(0, 0, T), App.Rotation())
for x, y in [(BP, 0), (0, BP), (-BP, 0), (0, -BP)]:
    circle(ins, x, y, 4.2 / 2)

pocket = body.newObject("PartDesign::Pocket", "InsertHoles")
pocket.Profile = ins
pocket.Length = INS_DEPTH

doc.recompute()
s = body.Shape
print("valid:", s.isValid(), "volume:", round(s.Volume, 1), "bbox:", s.BoundBox)
doc.saveAs(OUT)
print("saved:", OUT)
