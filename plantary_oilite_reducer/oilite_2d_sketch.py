"""Builds oilite_2d_sketch.FCStd: oilite-only drawings (bushings, pin)."""
import sys
import math
import FreeCAD as App
import Part
import Sketcher
import Draft
COMMON = r"D:\learn\freeCAD\plantary_reducer\common"
sys.path.insert(0, COMMON)
sys.path.insert(0, r"D:\learn\freeCAD\plantary_reducer\plantary_oilite_reducer")
from oilite_calib import *
import sketch_lib as L
from sketch_lib import *
from sketch_lib import _style, _poly
doc = App.newDocument("oilite_2d_sketch")
L.init(doc)

# Bought-in / auxiliary parts.
tube_part(7, "Bushing40", "Ong lot dong 40x44x12 (oilite, x1)", OUT_BUSH_OD, OUT_BUSH_ID, OUT_BUSH_H, 1, "Ong lot dong", 10.5)
tube_part(11, "PlanetBushing", "Ong lot planet 8x6x10 (oilite, x3)", PLANET_BUSH_OD, PLANET_BUSH_ID, PLANET_BUSH_H, 3,
          "Ong lot planet", 11.5)
pin_part(9, "Pin6", f"Chot thep 6x{PIN_L:g} (oilite, x3)", PIN_OIL_D, 3, 12.5, PIN_OIL_HOLE,
         f"Chot thep {DIA}{PIN_OIL_D} x {PIN_L:g}; {PIN_INSERT_DEPTH:g} mm ep vao carrier lo {DIA}{PIN_OIL_HOLE:g}")
tube_part("7S", "Sleeve60", "Ong lot nhua in 60/44x12 (oilite, x1)", SLEEVE_OD, SLEEVE_ID, SLEEVE_H, 1,
          "Ong lot nhua in (bu khoang 60-44)", 13.5)


finish(doc, r"D:\learn\freeCAD\plantary_reducer\plantary_oilite_reducer\oilite_2d_sketch.FCStd")
