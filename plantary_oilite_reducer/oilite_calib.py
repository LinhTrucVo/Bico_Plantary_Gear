"""Parameters that exist only in the oilite variant (bronze bushing output)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "common"))
from common_calib import *

OUT_BUSH_NOM_OD = 44
OUT_BUSH_OD, OUT_BUSH_ID, OUT_BUSH_H = OUT_BUSH_NOM_OD + BUSHING_40_CONTOUR_COMP, OUT_SHAFT_NOM_D + BUSHING_40_HOLE_COMP, 12     # output bronze bushing 40x44x12
SLEEVE_OD = OUT_SEAT_D + SLEEVE_CONTOUR_COMP   # printed sleeve OD (slides into the cap bore)
SLEEVE_ID = OUT_BUSH_NOM_OD + SLEEVE_HOLE_COMP
SLEEVE_H = OUT_BUSH_H
assert OUT_BUSH_H == OUT_SEAT_H
PLANET_BUSH_NOM_ID = 6
PLANET_BUSH_OD, PLANET_BUSH_ID, PLANET_BUSH_H = PLANET_BORE_NOM + PLANET_BUSHING_CONTOUR_COMP, PLANET_BUSH_NOM_ID + PLANET_BUSHING_HOLE_COMP, 10     # planet bushing
PIN_OIL_D = CARRIER_PIN_D + PIN_6_CONTOUR_COMP              # oilite-variant pin
PIN_OIL_HOLE = CARRIER_PIN_HOLE
assert PLANET_BUSH_NOM_ID == CARRIER_PIN_D

BUSH_HALF = [(OUT_BUSH_ID / 2, OUT_Z0), (OUT_BUSH_OD / 2, OUT_Z0), (OUT_BUSH_OD / 2, OUT_Z0 + OUT_BUSH_H),
             (OUT_BUSH_ID / 2, OUT_Z0 + OUT_BUSH_H)]
SLEEVE_HALF = [(SLEEVE_ID / 2, OUT_Z0), (SLEEVE_OD / 2, OUT_Z0), (SLEEVE_OD / 2, OUT_Z0 + SLEEVE_H),
               (SLEEVE_ID / 2, OUT_Z0 + SLEEVE_H)]
