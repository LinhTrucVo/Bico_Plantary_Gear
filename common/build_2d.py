import sys
import FreeCAD as App

sys.path.append(r"C:\Program Files\FreeCAD 1.1\Mod\PartDesign")
OUT = r"D:\learn\freeCAD\plantary_reducer\common\2D_sketch.FCStd"
SRC = r"D:\learn\freeCAD\plantary_reducer\common\gearbox_sketches.py"

doc = App.newDocument("2D_sketch")
App.setActiveDocument(doc.Name)
g = {"__name__": "gb2d"}
with open(SRC, encoding="utf-8") as f:
    code = f.read()
exec(compile(code, SRC, "exec"), g)
doc.recompute()
doc.saveAs(OUT)
print("SAVED", OUT, len(doc.Objects))
