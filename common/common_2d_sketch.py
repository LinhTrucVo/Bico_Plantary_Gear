"""Builds common_2d_sketch.FCStd: 2D drawings of the parts shared by both variants.
Run: freecadcmd.exe common_2d_sketch.py"""
import sys
import math
import FreeCAD as App
import Part
import Sketcher
import Draft
import os
COMMON = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, COMMON)
import sketch_lib as L
from sketch_lib import *
from sketch_lib import _style, _poly
doc = App.newDocument("common_2d_sketch")
L.init(doc)

def _hole_profile(s, c):
    """Motor hole centred at x=c: thread-clearance below, countersink above (opens at boss top)."""
    r, Rr = THR_D / 2, CSK_D / 2
    s.line(c - r, 0, c - r, CSK_Z, False)
    s.line(c + r, 0, c + r, CSK_Z, False)
    s.line(c - Rr, CSK_Z, c - r, CSK_Z, False)
    s.line(c + r, CSK_Z, c + Rr, CSK_Z, False)
    s.line(c - Rr, CSK_Z, c - Rr, BT, False)
    s.line(c + Rr, CSK_Z, c + Rr, BT, False)
    s.line(c, -2, c, WT + 2, True)


def _hole_dims(s, c, tag, sg=1):
    r, Rr = THR_D / 2, CSK_D / 2
    s.dim((c - Rr, BT), (c + Rr, BT), (c, BT + 7), f"1.{tag}.1", DIA)
    s.dim((c - r, 0), (c + r, 0), (c, -4), f"1.{tag}.2", DIA)
    s.dim((c + sg * Rr, CSK_Z), (c + sg * Rr, BT), (c + sg * (Rr + 12), BT - 1.5), f"1.{tag}.3")
    s.dim((c + sg * r, 0), (c + sg * r, CSK_Z), (c + sg * (Rr + 6), 0.5), f"1.{tag}.4")


def _keyed_circle(s, r, key_d, out=False):
    """Circle of radius r with the round pin groove (diameter key_d): inward (ring) or outward (plate), two trimmed arcs."""
    c, kr = RING_KEY_CR, key_d / 2
    th = math.acos((r ** 2 + c ** 2 - kr ** 2) / (2 * r * c))
    be = math.atan2(r * math.sin(th), r * math.cos(th) - c)
    a = math.radians(RING_KEY_ANGLE)
    z = V(0, 0, 1)
    s.s.addGeometry(Part.ArcOfCircle(Part.Circle(V(), z, r), a + th, a + 2 * math.pi - th), False)
    s.s.addGeometry(Part.ArcOfCircle(Part.Circle(V(c * math.cos(a), c * math.sin(a), 0), z, kr), *((a - be, a + be) if out else (a + be, a + 2 * math.pi - be))), False)


def _key_tip(key_d, out=False):
    """Deepest point of the pin groove (leader target)."""
    q, a = RING_KEY_CR + (key_d / 2 if out else -key_d / 2), math.radians(RING_KEY_ANGLE)
    return q * math.cos(a), q * math.sin(a)


def plate_top(s):
    s.lug_outline(PLATE_R)
    _keyed_circle(s, RECESS_D / 2, PLATE_KEY_GROOVE_D, out=True)
    s.circle(0, 0, PLATE_BOSS_D)
    s.circle(0, 0, PLATE_BORE_D)
    for k, (x, y) in enumerate([(hp, hp), (-hp, hp), (-hp, -hp), (hp, -hp)]):
        s.circle(x, y, THR_D, pos=(k == 0), dim=(k == 0))
        s.circle(x, y, CSK_D, dim=(k == 0))
    h23 = NEMA23_HOLE_PITCH / 2
    for k, (x, y) in enumerate([(h23, h23), (-h23, h23), (-h23, -h23), (h23, -h23)]):
        s.circle(x, y, THR_D, pos=(k == 0), dim=(k == 0))
        s.circle(x, y, CSK_D, dim=(k == 0))
    for k, (x, y) in enumerate([(SCR_R, 0), (0, SCR_R), (-SCR_R, 0), (0, -SCR_R)]):
        s.circle(x, y, CAP_SCREW_CLEAR_D, pos=(k == 0), dim=(k == 0))
    for ang in PLATE_WASHER_ANGLES:
        r0 = math.sqrt(BORE_R ** 2 - (PLATE_WASHER_SEAT_W / 2) ** 2)
        _rrect(s, r0, PLATE_WASHER_SEAT_R, PLATE_WASHER_SEAT_W, ang)
    for ang in LUG_KEY_ANGLES:
        s.lug_key(ang, PLATE_HOLE_COMP / 2, hidden=False)
    for x, y in [(SCR_R, 0), (0, SCR_R), (-SCR_R, 0), (0, -SCR_R)]:
        rc, a0 = NUT_POCKET_AF / math.sqrt(3), math.atan2(y, x)
        for k in range(6):
            p0, p1 = a0 + math.radians(60 * k), a0 + math.radians(60 * (k + 1))
            s.line(x + rc * math.cos(p0), y + rc * math.sin(p0), x + rc * math.cos(p1), y + rc * math.sin(p1), True)
    for y in (hp, 0):
        s.line(-RING_SEAT_R - 8, y, RING_SEAT_R + 8, y, True)
    text(s.g, "A", s.ox - RING_SEAT_R - 14, s.oy + hp - 1, 2.2)
    text(s.g, "A", s.ox + SECTION_R + 2, s.oy + hp - 1, 2.2)
    text(s.g, "B", s.ox - RING_SEAT_R - 14, s.oy - 1, 2.2)
    text(s.g, "B", s.ox + SECTION_R + 2, s.oy - 1, 2.2)
    s.notes([
        ("1.32", f"1 ranh tru tron {DIA}{PLATE_KEY_GROOVE_D:g} sau xuong {PLATE_KEY_H:g} (toi day lo z{FL:g}), goc {RING_KEY_ANGLE} do, cho chot roi [14]", _key_tip(PLATE_KEY_GROOVE_D, True)),
        ("1.01", f"Tam de motor {DIA}{P['od']:g} (tai ban kinh {LUG_D / 2:g} tai 4 vit, rong {2 * SECTION_R:g}) x {WT:g}, in PETG, SL 1", (37.5 * 0.7, 37.5 * 0.7)),
        ("1.35", f"4x lo bat NEMA23 {DIA}{THR_D}, luoi {NEMA23_HOLE_PITCH:g}x{NEMA23_HOLE_PITCH:g}, khoet dau vit {DIA}{CSK_D} tu mat tren xuong z{NEMA23_CSK_Z:g} (chim {CSK_H} duoi day lo ring)", (h23 + 2, h23)),
        ("1.02", f"Lo giua {DIA}{RECESS_D:g} dat vanh rang [4], day lo z{FL:g}..z{WT:g}", (RING_SEAT_R * 0.866, RING_SEAT_R * 0.5)),
        ("1.05", f"4x lo bat motor {DIA}{THR_D} (duoi), luoi {MOTOR_HOLE_PITCH}x{MOTOR_HOLE_PITCH}", (hp + 1.2, hp + 1.2)),
        ("1.04", f"Lo thong {DIA}{PLATE_BORE_D:g} (40 + bu, R20 = truc carrier)", (BORE_R * 0.707, BORE_R * 0.707)),
        ("1.33", f"2x khia chong xoay o mep tai (goc {LUG_KEY_ANGLES[0]} va {LUG_KEY_ANGLES[1]} do): sau {LUG_KEY_H + PLATE_HOLE_COMP:g} tu mat tren, cat vao {LUG_KEY_DEPTH:g} (+{PLATE_HOLE_COMP / 2:g} khe)", (SCR_R + 4.5, 3)),
        ("1.34", "Khia 1.33: mat cong theo mep tai, mat phang chan nap xoay 1 chieu", (SCR_R + 4.5, 3)),
        ("1.07", f"4x lo xuyen {DIA}{CAP_SCREW_CLEAR_D} suot tam de (lap chong hop so) tren PCD {DIA}{CAP_SCREW_PCD} (bulong M3x35 + dai oc)", (SCR_R, 1.4)),
        ("1.31", f"4x lo luc giac an dai oc M3 duoi tai: {NUT_POCKET_AF:g} (hai canh) sau {NUT_POCKET_H:g}, mat duoi tam de", (SCR_R, -3.2)),
        ("1.06", f"4x khoet chim dau vit {DIA}{CSK_D} sau {CSK_H} (mat go)", (hp + 2.8, -hp)),
        ("1.03", f"Go tron {DIA}{PLATE_BOSS_D:g} cao den z{BT:g} (cach planet {CLEARANCE_BOSS_BELOW_PLANET:g}), chua 4 lo bat motor", (BOSS_R * 0.7, -BOSS_R * 0.7)),
        ("1.36", f"4x hoc tai vong dem [1W]: rong {PLATE_WASHER_SEAT_W:g}, toi R{PLATE_WASHER_SEAT_R:g}, sau tu mat go den go do z{PLATE_WASHER_Z0:g}, goc 0/90/180/270 do", (PLATE_WASHER_SEAT_R, 0)),
    ], 52, 40, 6)
    s.dim((-hp, -hp), (hp, -hp), (0, -47), "1.08")
    s.dim((-hp, -hp), (-hp, hp), (-52, 0), "1.09")
    s.dim((-RING_SEAT_R, 0), (RING_SEAT_R, 0), (0, -53), "1.10", DIA)


def plate_front(s, side=False):
    """Exterior elevation: outline solid, internal features dashed."""
    s.rect(-SECTION_R, 0, 2 * SECTION_R, WT)
    for x in (-RING_SEAT_R, RING_SEAT_R):
        s.dashed(x, FL, x, WT)
    for sg in (1, -1):
        s.dashed(sg * RING_SEAT_R, FL, sg * BOSS_R, FL)
        s.dashed(sg * BOSS_R, FL, sg * BOSS_R, BT)
        s.dashed(sg * BOSS_R, BT, sg * BORE_R, BT)
        s.dashed(sg * BORE_R, 0, sg * BORE_R, BT)
    r, Rr = THR_D / 2, CSK_D / 2
    for c in (hp, -hp):
        for x, y0, y1 in ((c - r, 0, CSK_Z), (c + r, 0, CSK_Z), (c - Rr, CSK_Z, BT), (c + Rr, CSK_Z, BT)):
            s.dashed(x, y0, x, y1)
        s.dashed(c - Rr, CSK_Z, c - r, CSK_Z, 0.6, 0.4)
        s.dashed(c + r, CSK_Z, c + Rr, CSK_Z, 0.6, 0.4)
    for c in (NEMA23_HOLE_PITCH / 2, -NEMA23_HOLE_PITCH / 2):
        for x, y0, y1 in ((c - r, 0, NEMA23_CSK_Z), (c + r, 0, NEMA23_CSK_Z), (c - Rr, NEMA23_CSK_Z, WT), (c + Rr, NEMA23_CSK_Z, WT)):
            s.dashed(x, y0, x, y1, 0.6, 0.4)
        s.dashed(c - Rr, NEMA23_CSK_Z, c - r, NEMA23_CSK_Z, 0.6, 0.4)
        s.dashed(c + r, NEMA23_CSK_Z, c + Rr, NEMA23_CSK_Z, 0.6, 0.4)
    for c in (SCR_R, -SCR_R, 0):
        s.dashed(c - CAP_SCREW_CLEAR_D / 2, SCR_Z, c - CAP_SCREW_CLEAR_D / 2, WT, 1.0, 0.6)
        s.dashed(c + CAP_SCREW_CLEAR_D / 2, SCR_Z, c + CAP_SCREW_CLEAR_D / 2, WT, 1.0, 0.6)
    if side:
        return
    s.dim((-SECTION_R, 0), (SECTION_R, 0), (0, -9), "1.11")
    s.dim((-SECTION_R, 0), (-SECTION_R, WT), (-48, 0), "1.12")
    s.dim((-RING_SEAT_R, WT), (RING_SEAT_R, WT), (0, WT + 9), "1.13", DIA)
    s.dim((RING_SEAT_R, FL), (RING_SEAT_R, WT), (47, 0), "1.14")
    s.dim((SECTION_R, 0), (SECTION_R, FL), (52, 0), "1.15")
    s.dim((BOSS_R, FL), (BOSS_R, BT), (BOSS_R + 3, FL + 0.5), "1.16")
    _hole_dims(s, -hp, "5", -1)
    s.notes([
        ("1.17", "Mat duoi: ap vao mat motor NEMA17", (-20, 0)),
        ("1.18", "Mat tren: nap [6] ep len, vanh rang nho 6 mm vao nap (net dut = khuat)", (-20, WT)),
    ], -34, -14, 5)


def plate_sec_aa(s):
    """Section A-A at y = hp (through the motor holes), chords of each circle."""
    xo = math.sqrt(PLATE_R ** 2 - hp ** 2)
    xi = math.sqrt(RING_SEAT_R ** 2 - hp ** 2)
    xb = math.sqrt(BOSS_R ** 2 - hp ** 2)
    r, Rr = THR_D / 2, CSK_D / 2
    s.line(-xo, 0, -hp - r, 0, False)
    s.line(-hp + r, 0, hp - r, 0, False)
    s.line(hp + r, 0, xo, 0, False)
    s.line(-xo, 0, -xo, WT, False)
    s.line(xo, 0, xo, WT, False)
    s.line(-xo, WT, -xi, WT, False)
    s.line(xi, WT, xo, WT, False)
    s.line(-xi, FL, -xi, WT, False)
    s.line(xi, FL, xi, WT, False)
    s.line(-xi, FL, -xb, FL, False)
    s.line(xb, FL, xi, FL, False)
    s.line(-xb, FL, -xb, BT, False)
    s.line(xb, FL, xb, BT, False)
    s.line(-xb, BT, -hp - Rr, BT, False)
    s.line(-hp + Rr, BT, hp - Rr, BT, False)
    s.line(hp + Rr, BT, xb, BT, False)
    _hole_profile(s, -hp)
    _hole_profile(s, hp)
    _hole_dims(s, -hp, "3", -1)
    s.dim((-hp, -6), (hp, -6), (0, -10), "1.19")
    s.dim((hp, -6), (xo, -6), (0, -14), "1.20")
    s.dim((xo, 0), (xo, WT), (xo + 8, 0), "1.21")
    s.dim((xb, FL), (xb, BT), (xb + 3, FL), "1.22")
    s.notes([("1.23", "Tai y = 31/2: tuong/go cat theo day cung, khong phai duong kinh that", (xi, WT))], -34, WT + 10, 5)


def plate_sec_bb(s):
    """Section B-B at y = 0 (through plate centre and two cap-screw holes)."""
    xo, xi = SECTION_R, RING_SEAT_R
    t = CAP_SCREW_CLEAR_D / 2
    s.line(-xo, 0, -BORE_R, 0, False)
    s.line(BORE_R, 0, xo, 0, False)
    s.line(-xo, 0, -xo, WT, False)
    s.line(xo, 0, xo, WT, False)
    for sg in (1, -1):
        s.line(sg * xi, WT, sg * (SCR_R - t), WT, False)
        s.line(sg * (SCR_R + t), WT, sg * xo, WT, False)
        s.line(sg * (SCR_R - t), SCR_Z, sg * (SCR_R - t), WT, False)
        s.line(sg * (SCR_R + t), SCR_Z, sg * (SCR_R + t), WT, False)
        s.line(sg * xi, FL, sg * xi, WT, False)
        s.line(sg * xi, FL, sg * BOSS_R, FL, False)
        s.line(sg * BOSS_R, FL, sg * BOSS_R, BT, False)
        s.line(sg * BOSS_R, BT, sg * PLATE_WASHER_SEAT_R, BT, False)
        s.line(sg * PLATE_WASHER_SEAT_R, PLATE_WASHER_Z0, sg * PLATE_WASHER_SEAT_R, BT, False)
        s.line(sg * PLATE_WASHER_SEAT_R, PLATE_WASHER_Z0, sg * BORE_R, PLATE_WASHER_Z0, False)
        s.line(sg * BORE_R, 0, sg * BORE_R, PLATE_WASHER_Z0, False)
    s.line(0, -2, 0, WT + 2, True)
    s.dim((-SECTION_R, 0), (-SECTION_R, PLATE_WASHER_Z0), (-SECTION_R - 8, 0), "1.37")
    s.dim((-PLATE_WASHER_SEAT_R, PLATE_WASHER_Z0), (PLATE_WASHER_SEAT_R, PLATE_WASHER_Z0), (0, -11), "1.38")
    s.dim((-BORE_R, 0), (BORE_R, 0), (0, -5), "1.24", DIA)
    s.dim((-xi, WT), (xi, WT), (0, WT + 8), "1.25", DIA)
    s.dim((-BOSS_R, BT), (BOSS_R, BT), (0, WT + 2), "1.26", DIA)
    s.dim((xo, 0), (xo, FL), (xo + 8, 0), "1.27")
    s.dim((xo, FL), (xo, WT), (xo + 16, 0), "1.28")
    s.dim((SCR_R - t, SCR_Z), (SCR_R + t, SCR_Z), (SCR_R, SCR_Z - 4), "1.29", DIA)
    s.dim((SCR_R + t, SCR_Z), (SCR_R + t, WT), (SCR_R + 8, SCR_Z), "1.30")

# ---------- 2. Sun gear ----------
SUN_HUB_R = SUN_GEAR_HUB_DIA_MM / 2
SUN_GEAR_Z0 = SUN_GEAR_HUB_HEIGHT_MM

def sun_top(s):
    s.gear(zs)
    s.circle(0, 0, SUN_GEAR_HUB_DIA_MM, hidden=True)
    s.circle(0, 0, SUN_GEAR_IN_DIA_MM)
    _rrect(s, SUN_GEAR_IN_DIA_MM / 2, SUN_GEAR_IN_DIA_MM / 2 + BORE_KEY_D + SUN_HOLE_COMP, BORE_KEY_W + SUN_HOLE_COMP, BORE_KEY_ANGLE)
    s.note("2.13", f"Ranh {BORE_KEY_W:g}x{BORE_KEY_D:g} suot lo truc, goc {BORE_KEY_ANGLE} do, cho chot mat vat [15]", (2.4, 2.4), (-14, 30))
    s.notes([
        ("2.01", f"Banh rang Sun z{zs}, m{m}, goc ap luc 20, {DIA}dinh {m * (zs + 2):g}, day {SUN_GEAR_HEIGHT_MM}, SL 1", (0, 7)),
        ("2.02", f"Vong chia {DIA}{m * zs:g} (net mo)", (-m * zs / 4, m * zs / 4)),
        ("2.03", f"Lo truc tron {DIA}{SUN_GEAR_IN_DIA_MM}, khong mat vat (ep / vit chan vao truc motor)", (0, -2.5)),
        ("2.04", f"Hub {DIA}{SUN_GEAR_HUB_DIA_MM} cao {SUN_GEAR_HUB_HEIGHT_MM} (duoi banh rang)", (SUN_HUB_R, 0)),
    ], 42, 24, 6)
    s.dim((-SUN_HUB_R, 0), (SUN_HUB_R, 0), (0, -17), "2.05", DIA)
    s.dim((-SUN_GEAR_IN_DIA_MM / 2, 0), (SUN_GEAR_IN_DIA_MM / 2, 0), (0, -12.5), "2.06", DIA)
    t = SUN_SET_SCREW_TAP_D
    for ang in SUN_SET_SCREW_ANGLES:
        c, sn = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        px, py = -sn, c
        for sg in (-1, 1):
            s.dashed(c * SUN_GEAR_IN_DIA_MM / 2 + px * sg * t / 2, sn * SUN_GEAR_IN_DIA_MM / 2 + py * sg * t / 2,
                     c * SUN_HUB_R + px * sg * t / 2, sn * SUN_HUB_R + py * sg * t / 2)
    s.notes([("2.07", f"2 lo ren M3 (khoan {t}) huong kinh, goc {SUN_SET_SCREW_ANGLES[0]} va {SUN_SET_SCREW_ANGLES[1]} do, cho vit chan M3 giu truc motor {DIA}{STEPPER_SHAFT_D}", (SUN_HUB_R, SUN_HUB_R))], 42, -26, 6)

def sun_front(s, side=False):
    L, ra = P["sun_len"], m * (zs + 2) / 2
    h = SUN_GEAR_HUB_HEIGHT_MM
    zc, t = SUN_SET_SCREW_Z, SUN_SET_SCREW_TAP_D
    s.rect(-SUN_HUB_R, 0, 2 * SUN_HUB_R, h)
    s.rect(-ra, h, 2 * ra, L - h)
    s.vlines([-m * zs / 2, m * zs / 2], h, L)
    s.vlines([-SUN_GEAR_IN_DIA_MM / 2, SUN_GEAR_IN_DIA_MM / 2], 0, L)
    for ang in SUN_SET_SCREW_ANGLES:                      # radial holes projected on the view plane
        c = math.cos(math.radians(ang))
        for dz in (-t / 2, t / 2):
            s.dashed(c * SUN_GEAR_IN_DIA_MM / 2, zc + dz, c * SUN_HUB_R, zc + dz)
    if side:
        return
    s.dim((-ra, 0), (ra, 0), (0, -5), "2.08", DIA)
    s.dim((-ra, 0), (-ra, L), (-14, 0), "2.09")
    s.dim((-SUN_HUB_R, 0), (-SUN_HUB_R, h), (-20, 0), "2.10")
    s.notes([
        ("2.11", f"{h} mm duoi = hub, nam trong lo tam de (khong an khop)", (-SUN_HUB_R, 2)),
        ("2.12", f"{SUN_GEAR_HEIGHT_MM} mm tren an khop voi Planet", (ra, h + 5)),
    ], 12, 22, 5)

# ---------- 3. Planet gear (x3) ----------
def planet_top(s):
    s.gear(zp)
    s.circle(0, 0, PLANET_GEAR_IN_DIA_MM)
    s.notes([
        ("3.01", f"Banh rang Planet z{zp}, m{m}, {DIA}dinh {m * (zp + 2):g}, SL 3", (0, 10)),
        ("3.02", f"Vong chia {DIA}{m * zp:g} (net mo)", (-m * zp / 4, m * zp / 4)),
        ("3.03", f"Lo xuyen {DIA}{PLANET_GEAR_IN_DIA_MM}, quay tren [11]/chot thep (xem ghi chu)", (0, -2)),
    ], 42, 24, 6)
    s.dim((-m * zp / 2, 0), (m * zp / 2, 0), (0, -16), "3.04", DIA)

def planet_front(s, side=False):
    W, ra = PLANET_GEAR_HEIGHT_MM, m * (zp + 2) / 2
    s.rect(-ra, 0, 2 * ra, W)
    s.vlines([-m * zp / 2, m * zp / 2], 0, W)
    s.vlines([-PLANET_GEAR_IN_DIA_MM / 2, PLANET_GEAR_IN_DIA_MM / 2], 0, W)
    if side:
        return
    s.dim((-ra, 0), (ra, 0), (0, -5), "3.05", DIA)
    s.dim((-ra, 0), (-ra, W), (-16, 0), "3.06")
    s.dim((-PLANET_GEAR_IN_DIA_MM / 2, W), (PLANET_GEAR_IN_DIA_MM / 2, W), (0, 14), "3.07", DIA)
    s.note("3.08", f"Khe {CARRIER_GAP:g} mm voi carrier, {CLEARANCE_BOSS_BELOW_PLANET:g} mm voi go tam de", (ra, W), (14, 20))

def _rrect(s, r0, r1, w, ang, dashed=False, cx=0.0, cy=0.0):
    c, sn = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    p = [(r0 * c - w / 2 * sn, r0 * sn + w / 2 * c), (r1 * c - w / 2 * sn, r1 * sn + w / 2 * c),
         (r1 * c + w / 2 * sn, r1 * sn - w / 2 * c), (r0 * c + w / 2 * sn, r0 * sn - w / 2 * c)]
    p = [(x + cx, y + cy) for x, y in p]
    for a, b in ((0, 1), (1, 2), (2, 3)):
        s.line(p[a][0], p[a][1], p[b][0], p[b][1], dashed)


def ring_top(s):
    _keyed_circle(s, RING_OD / 2, RING_KEY_GROOVE_D)
    s.gear(zr, internal=True)
    s.notes([
        ("4.09", f"1 ranh tru tron chong xoay {DIA}{RING_KEY_GROOVE_D:g} sau {RING_KEY_D:g} suot chieu cao {RING_GEAR_HEIGHT_MM}, goc {RING_KEY_ANGLE} do, cho chot roi [14]", _key_tip(RING_KEY_GROOVE_D)),
        ("4.01", f"Vanh ring ngoai {DIA}{RING_OD:g} x {RING_GEAR_HEIGHT_MM}, ring gear lien khoi, SL 1", (32.5 * 0.7, 32.5 * 0.7)),
        ("4.03", f"Lap khit vao lo {DIA}65 cua tam de [1] (khong bulong)", (RING_OUT_R, 0)),
        ("4.02", f"Ring gear trong z{zr}, m{m}, {DIA}dinh {m * (zr - 2):g}", (m * zr / 2 * 0.7, -m * zr / 2 * 0.7)),
    ], 42, 34, 6)
    s.dim((-RING_OUT_R, 0), (RING_OUT_R, 0), (0, -40), "4.04", DIA)

def ring_front(s, side=False):
    s.rect(-RING_OUT_R, 0, RING_OD, RING_GEAR_HEIGHT_MM)
    s.vlines([-m * zr / 2, m * zr / 2], 0, RING_GEAR_HEIGHT_MM)
    if side:
        return
    s.dim((-RING_OUT_R, 0), (RING_OUT_R, 0), (0, -5), "4.05", DIA)
    s.dim((-RING_OUT_R, 0), (-RING_OUT_R, RING_GEAR_HEIGHT_MM), (-40, 0), "4.06")
    s.notes([
        ("4.07", "Vung rang ring (an khop Planet)", (-m * zr / 2, 6)),
        ("4.08", "Mat duoi: lap len tam de [1]", (-30, 0)),
    ], -34, -14, 5)

def cap_top(s):
    s.lug_outline(CAP_R)
    s.circle(0, 0, 2 * LIP_R)
    s.circle(0, 0, CAP_RECESS_D, hidden=True)
    for k, (x, y) in enumerate(SCREW_XY):
        s.circle(x, y, CAP_SCREW_CLEAR_D, pos=(k == 0), dim=(k == 0))
        s.circle(x, y, CAP_SCREW_HEAD_D, dim=(k == 0))
    for ang in LUG_KEY_ANGLES:
        s.lug_key(ang, hidden=True)
    _rrect(s, CAP_RECESS_R, CAP_RECESS_R + STACK_KEY_D + CAP_HOLE_COMP, STACK_KEY_W + CAP_HOLE_COMP, STACK_KEY_ANGLE, True)
    s.notes([
        ("6.01", f"Nap {DIA}{P['od']:g} + 4 tai {DIA}{LUG_D} x {CAP_T:g}, in PETG, SL 1 (dung chung 2 phien ban)", (26.5, 26.5)),
        ("6.20", f"1 ranh {STACK_KEY_W:g}x{STACK_KEY_D:g} doc theo lo {DIA}{CAP_RECESS_D:g}, goc {STACK_KEY_ANGLE} do, cho khac cua vong dem [6W]", (CAP_RECESS_R * 0.707, CAP_RECESS_R * 0.707)),
        ("6.05", f"4x lo {DIA}{CAP_SCREW_CLEAR_D} xuyen, chim dau vit {DIA}{CAP_SCREW_HEAD_D} sau {CAP_SCREW_HEAD_H}, PCD {DIA}{CAP_SCREW_PCD}", (SCR_R, 1.7)),
        ("6.18", f"2x chot chong xoay o mep tai (goc {LUG_KEY_ANGLES[0]} va {LUG_KEY_ANGLES[1]} do), net khuat: nho xuong {LUG_KEY_H} duoi mat nap, day {LUG_KEY_DEPTH:g} tu mep", (SCR_R + 4.5, -3)),
        ("6.21", "Chot 6.18: mat cong lien tuc voi mep tai, mat phang chan xoay 1 chieu, cam vao khia 1.33 cua [1]", (SCR_R + 4.5, -3)),
        ("6.19", f"Vanh chan bearing rong {CAP_LIP_W:.2f} (R{LIP_R:g}..R{CAP_RECESS_R:g}) day {CAP_LIP_T:g} o mat tren nap, lo thong {DIA}{2 * LIP_R:g}", (0, -LIP_R)),
        ("6.02", f"Lo tron {DIA}{CAP_RECESS_D:g} (net khuat): chua vanh rang va vong dem nap [6W] + bearing, lap tu duoi len", (0, -CAP_RECESS_R)),
    ], 52, 36, 6)
    s.dim((-SCR_R, 0), (SCR_R, 0), (0, -48), "6.06", DIA)


def cap_front(s, side=False):
    """Axial section (solid) of the cap."""
    for sg in (1, -1):
        poly(s, [(sg * x, y) for x, y in CAP_HALF])
        c = sg * SCR_R
        hc, hh = CAP_SCREW_CLEAR_D / 2, CAP_SCREW_HEAD_D / 2
        s.line(c - hc, CAP_Z0, c - hc, HEAD_Z, False)
        s.line(c + hc, CAP_Z0, c + hc, HEAD_Z, False)
        s.line(c - hh, HEAD_Z, c - hc, HEAD_Z, False)
        s.line(c + hc, HEAD_Z, c + hh, HEAD_Z, False)
        s.line(c - hh, HEAD_Z, c - hh, OUT_TOP_Z, False)
        s.line(c + hh, HEAD_Z, c + hh, OUT_TOP_Z, False)
    if side:
        return
    s.dim((-SECTION_R, CAP_Z0), (SECTION_R, CAP_Z0), (0, CAP_Z0 - 5), "6.07")
    s.dim((-SECTION_R, CAP_Z0), (-SECTION_R, OUT_TOP_Z), (-SECTION_R - 8, 0), "6.08")
    s.dim((-LIP_R, OUT_TOP_Z), (LIP_R, OUT_TOP_Z), (0, OUT_TOP_Z + 5), "6.09", DIA)
    s.dim((SCR_R - CAP_SCREW_HEAD_D / 2, OUT_TOP_Z), (SCR_R + CAP_SCREW_HEAD_D / 2, OUT_TOP_Z), (SCR_R, OUT_TOP_Z + 9), "6.15", DIA)
    s.dim((SCR_R + CAP_SCREW_HEAD_D / 2, HEAD_Z), (SCR_R + CAP_SCREW_HEAD_D / 2, OUT_TOP_Z), (SCR_R + 12, 0), "6.16")


def washer_top(s):
    s.circle(0, 0, WASHER_OD)
    s.circle(0, 0, CAP_BORE_D, hidden=True)
    s.circle(0, 0, CAP_CAVITY_D, hidden=True)
    _rrect(s, WASHER_R, WASHER_R + STACK_KEY_D, STACK_KEY_W, STACK_KEY_ANGLE)
    _rrect(s, BORE_CAP_R, BORE_CAP_R + STACK_KEY_D + WASHER_HOLE_COMP, STACK_KEY_W + WASHER_HOLE_COMP, STACK_KEY_ANGLE, True)
    s.notes([
        ("6W.01", f"Vong dem nap {DIA}{WASHER_OD:g} x {WASHER_H:g}, in PETG, SL 1, long vao nap [6] tu duoi len, nam tren vanh rang", (WASHER_R * 0.5, WASHER_R * 0.866)),
        ("6W.11", f"Khac {STACK_KEY_W:g}x{STACK_KEY_D:g} ngoai OD (vao ranh nap [6]) va ranh {STACK_KEY_W:g}x{STACK_KEY_D:g} trong lo goi (cho khac ong lot [7S]), goc {STACK_KEY_ANGLE} do", (WASHER_R * 0.707, WASHER_R * 0.707)),
        ("6W.03", f"Hoc carrier {DIA}{CAP_CAVITY_D} cao {CAP_CAVITY_TOP_Z - GEAR_TOP_Z:g} (net khuat), bac do bearing {BORE_CAP_R - CAV_R:g} mm", (-CAV_R, 0)),
        ("6W.02", f"Lo goi {DIA}{CAP_BORE_D} (bearing 6908 hoac ong lot nhua) cao {OUT_SEAT_H}", (0, -BORE_CAP_R)),
    ], 42, 36, 6)


def washer_front(s, side=False):
    """Axial section (solid) of the cap washer."""
    for sg in (1, -1):
        poly(s, [(sg * x, y) for x, y in WASHER_HALF])
    if side:
        return
    s.dim((-WASHER_R, WASHER_Z0), (WASHER_R, WASHER_Z0), (0, WASHER_Z0 - 5), "6W.04", DIA)
    s.dim((-WASHER_R, WASHER_Z0), (-WASHER_R, BEARING_TOP_Z), (-WASHER_R - 8, 0), "6W.05")
    s.dim((-BORE_CAP_R, BEARING_TOP_Z), (BORE_CAP_R, BEARING_TOP_Z), (0, BEARING_TOP_Z + 5), "6W.06", DIA)
    s.dim((-CAV_R, CAP_CAVITY_TOP_Z), (CAV_R, CAP_CAVITY_TOP_Z), (0, CAP_CAVITY_TOP_Z - 3), "6W.07", DIA)
    s.dim((WASHER_R, WASHER_Z0), (WASHER_R, CAP_CAVITY_TOP_Z), (WASHER_R + 6, 0), "6W.08")
    s.dim((WASHER_R, CAP_CAVITY_TOP_Z), (WASHER_R, BEARING_TOP_Z), (WASHER_R + 12, 0), "6W.09")


def carrier_top(s, pin_hole=CARRIER_PIN_HOLE, tag="5"):
    s.circle(0, 0, CARRIER_DISC_D, pos=True)
    s.circle(0, 0, OUT_SHAFT_D)
    s.circle(0, 0, OUT_BORE_D, dim=False)
    for x, y, r in [(0.0, 0.0, OUT_BORE_D / 2)] + [(x, y, SHAFT_HOLE_D / 2) for x, y in HOLE_XY]:
        _rrect(s, r, r + BORE_KEY_D + CARRIER_HOLE_COMP, BORE_KEY_W + CARRIER_HOLE_COMP, BORE_KEY_ANGLE, False, x, y)
    s.note(f"{tag}.18", f"5 ranh {BORE_KEY_W:g}x{BORE_KEY_D:g} sau {OUT_BORE_DEPTH}, goc {BORE_KEY_ANGLE} do, o lo giua va 4 lo {DIA}{SHAFT_HOLE_D}", (13, 2), (42, -4))
    for k, (x, y) in enumerate(HOLE_XY):
        s.circle(x, y, SHAFT_HOLE_D, pos=(k == 0), dim=(k == 0))
    for k, ang in enumerate(pin_ang):
        x, y = PIN_PCD_R * math.cos(math.radians(ang)), PIN_PCD_R * math.sin(math.radians(ang))
        s.circle(round(x, 3), round(y, 3), pin_hole, hidden=True, dim=(k == 0))
    s.notes([
        (f"{tag}.01", f"Dia carrier {DIA}{CARRIER_DISC_D} x {CARRIER_DISC_T}, cach gear tren {CARRIER_GAP} mm, SL 1", (19.8, 19.8)),
        (f"{tag}.17", f"2x lo ngang goc {OUT_SCREW_ANGLES[0]} va {OUT_SCREW_ANGLES[1]} do, cach dinh truc {OUT_SCREW_Z}: ren M3 {DIA}{OUT_SCREW_TAP_D:g} dai {OUT_SCREW_L} tu lo giua, roi lo dau bulong {DIA}{OUT_SCREW_HEAD_D + CARRIER_HOLE_COMP:g} ra mat truc", (SHAFT_R * math.cos(math.radians(OUT_SCREW_ANGLES[0])), SHAFT_R * math.sin(math.radians(OUT_SCREW_ANGLES[0])))),
        (f"{tag}.03", f"{SHAFT_HOLE_N}x lo {DIA}{SHAFT_HOLE_D} sau {SHAFT_HOLE_DEPTH} tren PCD {DIA}{SHAFT_HOLE_PCD} (mat truc ra)", (SHAFT_HOLE_PCD / 2, 3)),
        (f"{tag}.16", f"Lo giua {DIA}{OUT_BORE_D:g} sau {OUT_BORE_DEPTH} cho truc {OUT_BORE_NOM_D} mm", (0, 2.5)),
        (f"{tag}.04", f"3x lo ep chot {DIA}{pin_hole:g} sau {PIN_HOLE_DEPTH} (mat duoi), chot/ong lot chi vao {PIN_INSERT_DEPTH:g}, R{PIN_PCD_R}", (15.59, -9)),
        (f"{tag}.02", f"Truc ra {DIA}{OUT_SHAFT_D:g} (= {OUT_SHAFT_NOM_D} - {SHAFT_CLEAR}) cao {CARRIER_TOP_Z - CARRIER_DISC_TOP_Z:g}, nho len tren mat nap {CARRIER_TOP_Z - OUT_TOP_Z:g}", (SHAFT_R * 0.707, -SHAFT_R * 0.707)),
    ], 42, 32, 6)
    s.dim((-SHAFT_HOLE_PCD / 2, -SHAFT_HOLE_PCD / 2 - 6), (SHAFT_HOLE_PCD / 2, -SHAFT_HOLE_PCD / 2 - 6), (0, -34), f"{tag}.05", DIA)
    s.dim((0, 0), (0, PIN_PCD_R), (-30, 0), f"{tag}.06")


def carrier_front(s, side=False, pin_hole=CARRIER_PIN_HOLE, tag="5"):
    z0, z1, z2 = CARRIER_Z0, CARRIER_DISC_TOP_Z, CARRIER_TOP_Z
    s.rect(-CARRIER_DISC_D / 2, z0, CARRIER_DISC_D, CARRIER_DISC_T)
    s.rect(-SHAFT_R, z1, OUT_SHAFT_D, z2 - z1)
    for ang in pin_ang:
        c = PIN_PCD_R * (math.sin if side else math.cos)(math.radians(ang))
        s.dashed(c - pin_hole / 2, z0, c - pin_hole / 2, z0 + PIN_HOLE_DEPTH, 1.0, 0.6)
        s.dashed(c + pin_hole / 2, z0, c + pin_hole / 2, z0 + PIN_HOLE_DEPTH, 1.0, 0.6)
    for c in (SHAFT_HOLE_PCD / 2, 0, -SHAFT_HOLE_PCD / 2):
        s.dashed(c - SHAFT_HOLE_D / 2, z2 - SHAFT_HOLE_DEPTH, c - SHAFT_HOLE_D / 2, z2, 1.0, 0.6)
        s.dashed(c + SHAFT_HOLE_D / 2, z2 - SHAFT_HOLE_DEPTH, c + SHAFT_HOLE_D / 2, z2, 1.0, 0.6)
    s.dashed(-OUT_BORE_D / 2, z2 - OUT_BORE_DEPTH, -OUT_BORE_D / 2, z2, 1.0, 0.6)
    s.dashed(OUT_BORE_D / 2, z2 - OUT_BORE_DEPTH, OUT_BORE_D / 2, z2, 1.0, 0.6)
    if not side:
        zc = z2 - OUT_SCREW_Z
        for sg in (1, -1):
            s.dashed(sg * OUT_SHAFT_D / 2, zc - OUT_SCREW_HEAD_D / 2, sg * OUT_SCREW_CB_R0, zc - OUT_SCREW_HEAD_D / 2, 1.0, 0.6)
            s.dashed(sg * OUT_SHAFT_D / 2, zc + OUT_SCREW_HEAD_D / 2, sg * OUT_SCREW_CB_R0, zc + OUT_SCREW_HEAD_D / 2, 1.0, 0.6)
    if side:
        return
    s.dim((-CARRIER_DISC_D / 2, z0), (CARRIER_DISC_D / 2, z0), (0, z0 - 5), f"{tag}.07", DIA)
    s.dim((-SHAFT_R, z2), (SHAFT_R, z2), (0, z2 + 4), f"{tag}.08", DIA)
    s.dim((-CARRIER_DISC_D / 2, z0), (-CARRIER_DISC_D / 2, z1), (-CARRIER_DISC_D / 2 - 6, 0), f"{tag}.09")
    s.dim((-SHAFT_R, z1), (-SHAFT_R, z2), (-SHAFT_R - 14, 0), f"{tag}.10")
    s.dim((CARRIER_DISC_D / 2, z0), (CARRIER_DISC_D / 2, z2), (CARRIER_DISC_D / 2 + 6, 0), f"{tag}.11")
    s.dim((SHAFT_HOLE_PCD / 2 - SHAFT_HOLE_D / 2, z2), (SHAFT_HOLE_PCD / 2 + SHAFT_HOLE_D / 2, z2),
          (SHAFT_HOLE_PCD / 2, z2 + 8), f"{tag}.12", DIA)
    s.dim((SHAFT_HOLE_PCD / 2 + SHAFT_HOLE_D / 2, z2 - SHAFT_HOLE_DEPTH), (SHAFT_HOLE_PCD / 2 + SHAFT_HOLE_D / 2, z2),
          (SHAFT_HOLE_PCD / 2 + 12, 0), f"{tag}.13")
    s.notes([
        (f"{tag}.14", "Mat duoi: 3 chot planet ep vao (net dut)", (-12, z0)),
        (f"{tag}.15", "Mat tren: 4 lo bat canh tay robot (net dut)", (-10, z2)),
    ], -40, z0 - 12, 5)



# Columns left -> right follow the stack from the motor face up; assembly last.
part(1, "MotorPlate", "Tam de motor", plate_front, plate_top, lambda s: plate_front(s, True), col=0,
     extra=(("SecAA", "MAT CAT A-A (y = 15.5, qua tam lo bat motor)", plate_sec_aa, 100, -100, (66, -60)),
            ("SecBB", "MAT CAT B-B (y = 0, qua tam tam de)", plate_sec_bb, 100, -170, (66, -130))))
part(4, "HousingRing", "Ring 56T", ring_front, ring_top, lambda s: ring_front(s, True), col=1)
part(2, "Sun", "Banh rang Sun 16T (lo tron)", sun_front, sun_top, lambda s: sun_front(s, True), col=2)
part(3, "Planet", "Banh rang Planet 20T x3 (lo 8)", planet_front, planet_top, lambda s: planet_front(s, True), col=4)
part(5, "Carrier", f"Carrier (dung chung, lo chot {CARRIER_PIN_HOLE:g})", carrier_front, carrier_top, lambda s: carrier_front(s, True), col=7)
part(6, "HousingCap", "Nap (dung chung)", cap_front, cap_top, lambda s: cap_front(s, True), col=8)
part("6W", "CapWasher", "Vong dem nap (dung chung)", washer_front, washer_top, lambda s: washer_front(s, True), col=6)

# ---------- 12. NEMA 17 motor (symbolic) ----------
def motor_top(s):
    poly(s, [(-mh + MOTOR_C, -mh), (mh - MOTOR_C, -mh), (mh, -mh + MOTOR_C), (mh, mh - MOTOR_C), (mh - MOTOR_C, mh),
             (-mh + MOTOR_C, mh), (-mh, mh - MOTOR_C), (-mh, -mh + MOTOR_C)])
    s.circle(0, 0, MOTOR_PILOT_D, hidden=True, dim=False)
    s.circle(0, 0, 5.0, dim=False)
    for sx in (-1, 1):
        for sy in (-1, 1):
            s.circle(sx * hp, sy * hp, 3.0, dim=False)
    s.notes([
        ("12.01", f"Than motor NEMA17 {MOTOR_W} x {MOTOR_W}, vat goc {MOTOR_C} (tuong truong)", (mh, 0)),
        ("12.02", f"4x lo ren M3 sau 4.5, luoi {MOTOR_HOLE_PITCH} x {MOTOR_HOLE_PITCH}", (hp, hp)),
        ("12.03", f"Go dinh tam {DIA}{MOTOR_PILOT_D} cao {MOTOR_PILOT_H}", (11, 0)),
        ("12.04", f"Truc tron {DIA}5, khong mat vat, dai {STEPPER_SHAFT_LENGTH} tu mat motor", (0, 2.25)),
    ], 30, 24, 6)
    s.dim((-mh, -mh), (mh, -mh), (0, -mh - 6), "12.05")
    s.dim((-hp, -hp), (hp, -hp), (0, -mh - 12), "12.06")


def motor_front(s, side=False):
    s.rect(-mh, -MOTOR_L, MOTOR_W, MOTOR_L)
    s.rect(-MOTOR_PILOT_D / 2, 0, MOTOR_PILOT_D, MOTOR_PILOT_H, dims=False)
    s.rect(-2.5, 0, 5, STEPPER_SHAFT_LENGTH, dims=False)
    if side:
        return
    s.vlines([-hp, hp], -4.5, 0)
    s.notes([
        ("12.07", "Mat motor (z = 0): mat chuan lap tam de [1]", (mh, 0)),
        ("12.08", "Lo ren M3 sau 4.5 (net khuat)", (hp, -2.5)),
    ], 30, -10, 8)
    s.dim((-mh, -MOTOR_L), (-mh, 0), (-28, 0), "12.09")
    s.dim((-2.5, 0), (-2.5, STEPPER_SHAFT_LENGTH), (-9, 0), "12.10")
    s.dim((MOTOR_PILOT_D / 2, 0), (MOTOR_PILOT_D / 2, MOTOR_PILOT_H), (27, 0), "12.11")
    s.dim((-mh, -MOTOR_L), (mh, -MOTOR_L), (0, -MOTOR_L + 5), "12.12")


part(12, "Motor", "Motor NEMA17 42x40 (tuong duong)", motor_front, motor_top, lambda s: motor_front(s, True),
     "Chi la khoi tuong duong de bo tri, khong co cuon day/ranh/day dien", col=9)


def nut_top(s):
    a, b = NUT_AC / 2, NUT_AF / 2
    poly(s, [(a, 0), (a / 2, b), (-a / 2, b), (-a, 0), (-a / 2, -b), (a / 2, -b)])
    s.circle(0, 0, NUT_BORE_D)
    s.notes([
        ("13.01", f"Dai oc luc giac M3: {NUT_AF:g} (hai canh) x {NUT_M3_H:g} day, SL 4, hang mua san", (a, 0)),
        ("13.02", f"Lo ren {DIA}{NUT_BORE_D:g}", (NUT_BORE_D / 2, 0)),
    ], 14, 10, 5)
    s.dim((a / 2, -b), (a / 2, b), (a + 4, 0), "13.03")
    s.dim((-a, 0), (a, 0), (0, -b - 4), "13.04")


def nut_front(s, side=False):
    w = NUT_AF if side else NUT_AC
    s.rect(-w / 2, 0, w, NUT_M3_H)
    s.dashed(-NUT_BORE_D / 2, 0, -NUT_BORE_D / 2, NUT_M3_H, 1.0, 0.6)
    s.dashed(NUT_BORE_D / 2, 0, NUT_BORE_D / 2, NUT_M3_H, 1.0, 0.6)
    if side:
        return
    s.dim((-w / 2, 0), (w / 2, 0), (0, -4), "13.05")
    s.dim((w / 2, 0), (w / 2, NUT_M3_H), (w / 2 + 4, 0), "13.06")


part(13, "NutM3", "Dai oc M3 (x4, duoi tai tam de)", nut_front, nut_top, lambda s: nut_front(s, True), col=10)


def ringkey_top(s):
    s.circle(0, 0, RING_PIN_D)
    s.notes([("14.1", f"Chot roi {DIA}{RING_PIN_D:g} x {PLATE_KEY_H:g}, in PETG, SL 1, nam giua ranh tam de [1] va ranh ring [4]", (RING_PIN_D / 2, 0))], 14, 10, 6)


def ringkey_front(s, side=False):
    s.rect(-RING_PIN_D / 2, 0, RING_PIN_D, PLATE_KEY_H)
    if side:
        return
    s.dim((-RING_PIN_D / 2, 0), (RING_PIN_D / 2, 0), (0, -4), "14.2", DIA)
    s.dim((-RING_PIN_D / 2, 0), (-RING_PIN_D / 2, PLATE_KEY_H), (-8, 0), "14.3")


def shaftkey_top(s):
    fx, r, hw = SHAFT_KEY_FLAT_X, SHAFT_KEY_R, BORE_KEY_W / 2
    a = math.radians(BORE_KEY_ANGLE)
    R_ = lambda u, t: (u * math.cos(a) - t * math.sin(a), u * math.sin(a) + t * math.cos(a))
    h, rim, tip = math.sqrt(r ** 2 - fx ** 2), math.sqrt(r ** 2 - hw ** 2), STEPPER_SHAFT_D / 2 + BORE_KEY_D
    for p, q in (((fx, -h), (fx, h)), ((rim, hw), (tip, hw)), ((tip, hw), (tip, -hw)), ((tip, -hw), (rim, -hw))):
        s.line(*R_(*p), *R_(*q), False)
    a0, a1 = math.asin(hw / r), math.acos(fx / r)
    for s0, s1 in ((a0, a1), (-a1, -a0)):
        s.s.addGeometry(Part.ArcOfCircle(Part.Circle(V(), V(0, 0, 1), r), a + s0, a + s1), False)
    s.notes([("15.1", f"Chot mat vat cho truc {DIA}{STEPPER_SHAFT_D} vat con {SHAFT_FLAT_SIZE:g}, in PETG, SL 2 (tuy chon: sun [2] va carrier [5])", R_(tip, 0)),
             ("15.2", f"Mat phang cach tam {SHAFT_KEY_FLAT_X:g}, cung R{r:g}, gan {BORE_KEY_W:g}x{BORE_KEY_D:g}, goc {BORE_KEY_ANGLE} do", R_(fx, 0))], 10, 8, 5)


def shaftkey_front(s, side=False):
    w = STEPPER_SHAFT_D / 2 + BORE_KEY_D - SHAFT_KEY_FLAT_X
    s.rect(-w / 2, 0, w, SHAFT_KEY_L)
    if side:
        return
    s.dim((-w / 2, 0), (-w / 2, SHAFT_KEY_L), (-6, 0), "15.3")


part(14, "RingKey", "Chot chong xoay ring (roi)", ringkey_front, ringkey_top, lambda s: ringkey_front(s, True), col=11)
part(15, "ShaftKey", "Chot mat vat (tuy chon)", shaftkey_front, shaftkey_top, lambda s: shaftkey_front(s, True), col=12)

# ---------- 1W. Plate washer (stacked stages only) ----------
def platewasher_top(s):
    r, hw = PLATE_WASHER_OD / 2, PLATE_WASHER_TAB_W / 2
    be = math.asin(hw / r)
    r0 = math.sqrt(r ** 2 - hw ** 2)
    for ang in PLATE_WASHER_ANGLES:
        a = math.radians(ang)
        s.s.addGeometry(Part.ArcOfCircle(Part.Circle(V(), V(0, 0, 1), r), a + be, a + math.pi / 2 - be), False)
        _rrect(s, r0, PLATE_WASHER_TAB_R, PLATE_WASHER_TAB_W, ang)
    s.circle(0, 0, PLATE_WASHER_BORE_D)
    s.notes([
        ("1W.01", f"Vong dem tam de {DIA}{PLATE_WASHER_OD:g} x {PLATE_WASHER_H:g}, in nam, SL 1, CHI dung cho tang xep chong", (r * 0.707, r * 0.707)),
        ("1W.02", f"4 tai rong {PLATE_WASHER_TAB_W:g}, toi R{PLATE_WASHER_TAB_R:g}, goc 0/90/180/270 do, ngoi len go do z{PLATE_WASHER_Z0:g} cua [1]", (PLATE_WASHER_TAB_R, 0)),
        ("1W.03", f"Lo giua {DIA}{PLATE_WASHER_BORE_D:g} (hub sun di qua)", (PLATE_WASHER_BORE_D / 2, 0)),
    ], 30, 16, 6)


def platewasher_front(s, side=False):
    r = PLATE_WASHER_TAB_R
    s.rect(-r, 0, 2 * r, PLATE_WASHER_H)
    s.vlines([-PLATE_WASHER_BORE_D / 2, PLATE_WASHER_BORE_D / 2], 0, PLATE_WASHER_H)
    if side:
        return
    s.dim((-r, 0), (r, 0), (0, -5), "1W.04")
    s.dim((-r, 0), (-r, PLATE_WASHER_H), (-r - 8, 0), "1W.05")
    s.dim((-PLATE_WASHER_BORE_D / 2, PLATE_WASHER_H), (PLATE_WASHER_BORE_D / 2, PLATE_WASHER_H), (0, PLATE_WASHER_H + 5), "1W.06", DIA)


part("1W", "PlateWasher", "Vong dem tam de (tang xep chong)", platewasher_front, platewasher_top, lambda s: platewasher_front(s, True), col=13)

finish(doc, os.path.join(COMMON, "common_2d_sketch.FCStd"))
