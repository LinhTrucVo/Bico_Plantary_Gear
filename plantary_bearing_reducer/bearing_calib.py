"""Parameters that exist only in the bearing variant (6908 output + 693 planet bearings)."""
import sys
sys.path.insert(0, r"D:\learn\freeCAD\plantary_reducer\common")
from common_calib import *

OUT_BEARING_OD, OUT_BEARING_ID = OUT_SEAT_D, OUT_SHAFT_NOM_D   # 6908 (height OUT_BEARING_H is in common)
PLANET_BRG_OD, PLANET_BRG_ID, PLANET_BRG_H = PLANET_BORE_NOM, 3, 4                              # 693
PLANET_SPACER_OD, PLANET_SPACER_H = 5 + SPACER_CONTOUR_COMP, PLANET_GEAR_HEIGHT_MM - 2 * PLANET_BRG_H
PLANET_SPACER_ID = PLANET_BRG_ID + SPACER_HOLE_COMP
PIN_BRG_D = PLANET_BRG_ID              # pin runs through the 693 bearings
BRG_SLEEVE_OD = CARRIER_PIN_D + PIN_SLEEVE_CONTOUR_COMP   # sleeve fills the common carrier hole
PIN_SLEEVE_ID = PIN_BRG_D + PIN_SLEEVE_HOLE_COMP         # sleeve bore around the 3 mm pin
BRG_SLEEVE_H = PIN_HOLE_DEPTH          # only as deep as the carrier hole

BRG_HALF = [(OUT_BEARING_ID / 2, OUT_Z0), (OUT_BEARING_OD / 2, OUT_Z0), (OUT_BEARING_OD / 2, OUT_Z0 + OUT_BEARING_H),
            (OUT_BEARING_ID / 2, OUT_Z0 + OUT_BEARING_H)]
