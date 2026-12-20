"""Builds oilite_2d_sketch.FCStd: oilite-only drawings (assembly, bushings, pin, exploded view)."""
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

def asm_front(s):
    s.rect(-MOTOR_W / 2, -MOTOR_L, MOTOR_W, MOTOR_L, hidden=True, dims=False)
    s.rect(-MOTOR_PILOT_D / 2, 0, MOTOR_PILOT_D, MOTOR_PILOT_H, hidden=True, dims=False)
    s.rect(-2.5, 0, 5, STEPPER_SHAFT_LENGTH, hidden=True, dims=False)
    for sg in (1, -1):
        for pts in (PLATE_HALF, RING_HALF, CAP_HALF, CARRIER_HALF, BUSH_HALF, SLEEVE_HALF):
            poly(s, [(sg * x, y) for x, y in pts])
    s.rect(-SUN_HUB_R, SUN_HUB_Z0, 2 * SUN_HUB_R, PLANET_Z0 - SUN_HUB_Z0, dims=False)
    s.rect(-m * (zs + 2) / 2, PLANET_Z0, m * (zs + 2), SUN_Z1 - PLANET_Z0, dims=False)
    s.vlines([-2.5, 2.5], SUN_HUB_Z0, SUN_Z1)
    for sg in (1, -1):
        cx = sg * PL_X
        ra = m * (zp + 2) / 2
        s.rect(cx - ra, PLANET_Z0, 2 * ra, PLANET_GEAR_HEIGHT_MM, dims=False)
        s.vlines([cx - PLANET_BUSH_OD / 2, cx + PLANET_BUSH_OD / 2], PLANET_Z0, GEAR_TOP_Z)
        s.rect(cx - PIN_OIL_D / 2, PLANET_Z0, PIN_OIL_D, PIN_L, dims=False)
    screw_rects(s)
    s.notes([
        ("0.01", f"[5] Carrier: truc ra {DIA}{OUT_SHAFT_D:g} ngang mat nap z{OUT_TOP_Z:g}", (8, OUT_TOP_Z)),
        ("0.02", f"[7] Ong lot dong 35x39x15 + [7S] ong lot nhua {DIA}62/39 trong lo nap", (19.5, 33)),
        ("0.03", f"[6] Nap {DIA}75 z{CAP_Z0:g}..{OUT_TOP_Z:g}, nuot dau ring 6 mm", (35, 30)),
        ("0.04", f"[4] Ring 56T z{FL:g}..{GEAR_TOP_Z:g}", (30, 17)),
        ("0.05", f"[3] Planet 20T x3 z{PLANET_Z0:g}..{GEAR_TOP_Z:g} + [11] ong lot 8x6x10 + [9] chot {DIA}{PIN_OIL_D}", (PL_X + 7, 12)),
        ("0.06", f"[2] Sun 16T: hub z{SUN_HUB_Z0:g}..{PLANET_Z0:g}, rang z{PLANET_Z0:g}..{GEAR_TOP_Z:g}", (7, 15)),
        ("0.07", f"[1] Tam de: san {FL:g}, go {BT:g}, thanh {WT:g}", (30, 3)),
        ("0.08", f"Truc motor {DIA}5 dai {STEPPER_SHAFT_LENGTH} (net khuat)", (2.5, 10)),
        ("0.09", f"Motor NEMA17 {MOTOR_W} (tham chieu)", (MOTOR_W / 2, -10)),
        ("0.10", f"4x vit M3 dai ~{HEAD_Z - SCR_Z:.0f} (PCD {CAP_SCREW_PCD}, tu ren), dau {DIA}{CAP_SCREW_HEAD_D}", (SCR_R, 20)),
    ], 48, 52, 4.5)
    s.dim((-SECTION_R, 0), (-SECTION_R, WT), (-44, 0), "0.11")
    s.dim((-SECTION_R, 0), (-SECTION_R, OUT_TOP_Z), (-50, 0), "0.12")
    s.dim((-SECTION_R, 0), (SECTION_R, 0), (0, -16), "0.13", DIA)
    s.dim((SECTION_R, WT), (SECTION_R, OUT_TOP_Z), (SECTION_R + 6, 0), "0.14")
    s.dim((SECTION_R, 0), (SECTION_R, OUT_TOP_Z), (SECTION_R + 12, 0), "0.15")
    text(s.g, [
        "GHI CHU BAN VE LAP RAP [0] - phien ban oilite",
        "- Mat cat theo truc; z = 0 la mat motor. 2 planet 210/330 deg duoc chieu; planet 90 deg bi che.",
        f"- Khe 0.5 mm: go tam de - planet, planet - carrier, vong bi/ong lot - mat dia carrier. Dinh ring thua {PLATE_WALL_TOP_Z} -> nap 6 mm.",
        "- Chua the hien: ren/chi tiet vit M3; ban nay de REVIEW.",
    ], s.ox - 34, s.oy - 62, 1.8)


def asm_top(s):
    s.circle(0, 0, P["od"], dim=False)
    s.circle(0, 0, CAP_BORE_D, dim=False)
    s.circle(0, 0, OUT_SHAFT_D, dim=False)
    s.circle(0, 0, CAP_CAVITY_D, hidden=True, dim=False)
    s.gear(zr, internal=True)
    s.gear(zs)
    s.circle(0, 0, 5, dim=False)
    for ang in pin_ang:
        cx, cy = a * math.cos(math.radians(ang)), a * math.sin(math.radians(ang))
        s.gear(zp, cx, cy)
        s.circle(cx, cy, PIN_OIL_D, dim=False)
        s.circle(cx, cy, PLANET_BUSH_OD, hidden=True, dim=False)
    for x, y in SCREW_XY:
        s.circle(x, y, CAP_SCREW_CLEAR_D, dim=False)
    s.notes([
        ("0.16", "Sun 16T (dau vao)", (0, 7)),
        ("0.17", "Planet 20T x3, cach deu 120", (PL_X + 5, -7.5)),
        ("0.18", "Ring 56T co dinh", (28, 0)),
        ("0.19", f"Ti so i = 1 + {zr}/{zs} = {1 + zr / zs:g} : 1", (0, 0)),
        ("0.20", f"4x vit M3 tren PCD {DIA}{CAP_SCREW_PCD}", (SCR_R, 1.7)),
    ], 48, 38, 6)
    s.dim((0, 0), (0, a), (-30, 0), "0.21")



part(0, "Assembly", "Lap rap oilite (stack-up + an khop)", asm_front, asm_top, None,
     "Ma chu thich [phan.so] dung de ghi finding", col=0)


# Bought-in / auxiliary parts continue on the grid after the assembly.
tube_part(7, "Bushing35", "Ong lot dong 35x39x15 (oilite, x1)", OUT_BUSH_OD, OUT_BUSH_ID, OUT_BUSH_H, 1, "Ong lot dong", 10.5)
tube_part(11, "PlanetBushing", "Ong lot planet 8x6x10 (oilite, x3)", PLANET_BUSH_OD, PLANET_BUSH_ID, PLANET_BUSH_H, 3,
          "Ong lot planet", 11.5)
pin_part(9, "Pin6", "Chot thep 6x15 (oilite, x3)", PIN_OIL_D, 3, 12.5, PIN_OIL_HOLE,
         f"Chot thep {DIA}{PIN_OIL_D} x {PIN_L:g}; {PIN_HOLE_DEPTH} mm ep vao carrier lo {DIA}{PIN_OIL_HOLE:g}")
tube_part("7S", "Sleeve62", "Ong lot nhua in 62/39x15 (oilite, x1)", SLEEVE_OD, SLEEVE_ID, SLEEVE_H, 1,
          "Ong lot nhua in (bu khoang 62-39)", 13.5)


# ---------- Exploded view ----------
import exploded_lib
exploded_lib.build(doc, 1050, "oilite", globals())


finish(doc, r"D:\learn\freeCAD\plantary_reducer\plantary_oilite_reducer\oilite_2d_sketch.FCStd")
