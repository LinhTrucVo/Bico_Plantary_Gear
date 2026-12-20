"""Builds bearing_2d_sketch.FCStd: bearing-only drawings (6007, 693, spacer, pin, pin sleeve)."""
import sys
import math
import FreeCAD as App
import Part
import Sketcher
import Draft
COMMON = r"D:\learn\freeCAD\plantary_reducer\common"
sys.path.insert(0, COMMON)
sys.path.insert(0, r"D:\learn\freeCAD\plantary_reducer\plantary_bearing_reducer")
from bearing_calib import *
import sketch_lib as L
from sketch_lib import *
from sketch_lib import _style, _poly
doc = App.newDocument("bearing_2d_sketch")
L.init(doc)

# ---------- B. Bearing variant (only in plantary_bearing_reducer) ----------
bg = doc.addObject("App::DocumentObjectGroup", "GB_BearingVariant")
bg.Label = "Bien the bearing"
text(bg, ["BIEN THE BEARING - chi co trong plantary_bearing_reducer",
          "Tam de, gears, nap va carrier [5] dung chung voi oilite; chi khac chot, ong lot chot, vong bi 6007 va 693"],
     -34, 200, 5)
tube_part("B1", "Bearing6007", "Vong bi 6007 (35x62x14, x1)", OUT_BEARING_OD, OUT_BEARING_ID, OUT_BEARING_H, 1,
          "Vong bi 6007", 18.5)
tube_part("B2", "Bearing693", "Vong bi 693 (3x8x4, x6)", PLANET_BRG_OD, PLANET_BRG_ID, PLANET_BRG_H, 6, "Vong bi 693", 19.5)
tube_part("B3", "Spacer", "Ong cach giua 2 bi 693 (3/5 x 2, x3)", PLANET_SPACER_OD, PLANET_BRG_ID, PLANET_SPACER_H, 3,
          "Ong cach", 20.5)
pin_part("B4", "Pin3", "Chot thep 3x15 (bearing, x3)", PIN_BRG_D, 3, 21.5, CARRIER_PIN_HOLE,
         f"Chot thep {DIA}{PIN_BRG_D} x {PIN_L:g}; dau tren nam trong ong lot B5, cung mat voi dau chot oilite")
tube_part("B5", "PinSleeve", "Ong lot chot 3/6 x 4.5 (bearing, x3)", BRG_SLEEVE_OD, PIN_SLEEVE_ID, BRG_SLEEVE_H, 3,
          f"Ong lot chot, ep vao carrier [5] lo {DIA}{CARRIER_PIN_HOLE:g}", 22.5)

# ---------- Exploded view ----------
import exploded_lib
exploded_lib.build(doc, 1050, "bearing", globals())


finish(doc, r"D:\learn\freeCAD\plantary_reducer\plantary_bearing_reducer\bearing_2d_sketch.FCStd")
