"""Parameters that exist only in the oilite variant (bronze bushing output)."""
import sys
sys.path.insert(0, r"D:\learn\freeCAD\plantary_reducer\common")
from common_calib import *

OUT_BUSH_OD, OUT_BUSH_ID, OUT_BUSH_H = 44, OUT_SHAFT_NOM_D, 12     # output bronze bushing 40x44x12
SLEEVE_OD = OUT_SEAT_D + SLEEVE_CONTOUR_COMP   # printed sleeve OD (slides into the cap bore)
SLEEVE_ID = OUT_BUSH_OD + SLEEVE_HOLE_COMP
SLEEVE_H = OUT_BUSH_H
assert OUT_BUSH_H == OUT_SEAT_H
PLANET_BUSH_OD, PLANET_BUSH_ID, PLANET_BUSH_H = PLANET_BORE_NOM, 6, 10     # planet bushing
PIN_OIL_D = CARRIER_PIN_D              # oilite-variant pin
PIN_OIL_HOLE = CARRIER_PIN_HOLE
assert PLANET_BUSH_ID == PIN_OIL_D

BUSH_HALF = [(OUT_BUSH_ID / 2, OUT_Z0), (OUT_BUSH_OD / 2, OUT_Z0), (OUT_BUSH_OD / 2, OUT_Z0 + OUT_BUSH_H),
             (OUT_BUSH_ID / 2, OUT_Z0 + OUT_BUSH_H)]
SLEEVE_HALF = [(SLEEVE_ID / 2, OUT_Z0), (SLEEVE_OD / 2, OUT_Z0), (SLEEVE_OD / 2, OUT_Z0 + SLEEVE_H),
               (SLEEVE_ID / 2, OUT_Z0 + SLEEVE_H)]
