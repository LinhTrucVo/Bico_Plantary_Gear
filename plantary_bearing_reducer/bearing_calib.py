"""Parameters that exist only in the bearing variant (6908 output + 693 planet bearings)."""
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "common"))
from common_calib import *

OUT_BEARING_OD, OUT_BEARING_ID = OUT_SEAT_D + BEARING_6908_CONTOUR_COMP, OUT_SHAFT_NOM_D + BEARING_6908_HOLE_COMP   # 6908 (height OUT_BEARING_H is in common)
PLANET_BRG_NOM_ID = 3
PLANET_BRG_OD, PLANET_BRG_ID, PLANET_BRG_H = PLANET_BORE_NOM + BEARING_693_CONTOUR_COMP, PLANET_BRG_NOM_ID + BEARING_693_HOLE_COMP, 4                              # 693
PLANET_SPACER_OD, PLANET_SPACER_H = 5 + SPACER_CONTOUR_COMP, PLANET_GEAR_HEIGHT_MM - 2 * PLANET_BRG_H
PLANET_SPACER_ID = PLANET_BRG_NOM_ID + SPACER_HOLE_COMP
PIN_BRG_NOM_D = PLANET_BRG_NOM_ID
PIN_BRG_D = PIN_BRG_NOM_D + PIN_3_CONTOUR_COMP              # pin runs through the 693 bearings
BRG_SLEEVE_OD = CARRIER_PIN_D + PIN_SLEEVE_CONTOUR_COMP   # sleeve fills the common carrier hole
PIN_SLEEVE_ID = PIN_BRG_NOM_D + PIN_SLEEVE_HOLE_COMP         # sleeve bore around the 3 mm pin
BRG_SLEEVE_H = PIN_INSERT_DEPTH        # same depth as the pin inside the carrier hole

BRG_HALF = [(OUT_BEARING_ID / 2, OUT_Z0), (OUT_BEARING_OD / 2, OUT_Z0), (OUT_BEARING_OD / 2, OUT_Z0 + OUT_BEARING_H),
            (OUT_BEARING_ID / 2, OUT_Z0 + OUT_BEARING_H)]
