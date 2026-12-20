"""Shared 2D exploded section view for both variants.

Every part is a section (wall outlines) on its own layer, shifted up by k x GAP.
Line language: solid thick = cut outline (layer colour), dashed = hidden holes / bores,
dash-dot = pitch circles and axes (red = main axis, green = planet axes, blue = screw axes),
dotted grey = layer reference lines.  Build inside the FreeCAD GUI so the styles are saved.
"""
import math
import Draft
import sketch_lib as L
from sketch_lib import Sk, text, poly, mirror, screw_rects, _style, DIA, V
from common_calib import *

GAP = 30.0
LX = 62                       # x of the leader-label column
RED, GREEN, BLUE, GREY = (0.9, 0.1, 0.1), (0.1, 0.6, 0.2), (0.15, 0.3, 0.9), (0.6, 0.6, 0.6)
C = {"motor": (0.2, 0.2, 0.25), "plate": (0.85, 0.6, 0.0), "ring": (0.1, 0.4, 0.9), "sun": (0.95, 0.4, 0.0),
     "planet": (0.1, 0.65, 0.2), "bush": (0.65, 0.4, 0.1), "pin": (0.35, 0.35, 0.4), "sleeve": (0.75, 0.1, 0.6),
     "carrier": (0.85, 0.1, 0.1), "brg": (0.0, 0.55, 0.6), "spacer": (0.5, 0.3, 0.8), "cap": (0.0, 0.6, 0.85),
     "screw": (0.4, 0.4, 0.4), "outsleeve": (0.35, 0.5, 0.65)}


def build(doc, EXO, variant, ns):
    globals().update({k: v for k, v in ns.items() if not k.startswith("__") and k not in ("doc", "build")})
    BR = a * math.cos(math.radians(30))
    RA = m * (zp + 2) / 2
    grp = doc.addObject("App::DocumentObjectGroup", "GB_Exploded")
    grp.Label = "Exploded view"
    axg = doc.addObject("App::DocumentObjectGroup", "GB_ExAxes")
    axg.Label = "Exploded axes and hidden lines"
    grp.addObject(axg)
    specs = []

    def dl(x0, z0, x1, z1, col, style, w=1.5, name="line"):
        ln = Draft.make_line(V(EXO + x0, z0, 0), V(EXO + x1, z1, 0))
        ln.Label = "GB:" + name
        axg.addObject(ln)
        _style(ln, DrawStyle=style, LineWidth=w, LineColor=col)

    def hid(k, xs, z0, z1, col):
        for x in xs:
            dl(x, z0 + k * GAP, x, z1 + k * GAP, col, "Dashed", 1.8, "hidden")

    def pitch(k, x, z0, z1, col):
        dl(x, z0 + k * GAP - 1.5, x, z1 + k * GAP + 1.5, col, "Dashdot", 1.2, "pitch")

    def box(s, x0, x1, z0, z1, o):
        poly(s, [(x0, z0 + o), (x1, z0 + o), (x1, z1 + o), (x0, z1 + o)])

    def walls(s, cx, ro, ri, z0, z1, o):
        for sg in (1, -1):
            c = sg * cx
            box(s, c - ro, c - ri, z0, z1, o)
            box(s, c + ri, c + ro, z0, z1, o)

    def add(label, col, draw, z0, z1, xr, tz, txt, bom, xl=None):
        k = len(specs)
        s = Sk(f"E_L{k}", f"E.{k + 1:02d} {label}", EXO, 0, grp)
        s.fs = 3.0
        _style(s.s, LineColor=col, PointColor=col, LineWidth=4)
        draw(s, k * GAP, k)
        specs.append(dict(k=k, label=label, col=col, z0=z0, z1=z1, xl=-(xl or xr), xr=xr, tz=tz, s=s, txt=txt, bom=bom))

    # ---- common lower stack ----
    def d_motor(s, o, k):
        poly(s, [(-mh, -MOTOR_L), (mh, -MOTOR_L), (mh, 0), (MOTOR_PILOT_D / 2, 0), (MOTOR_PILOT_D / 2, MOTOR_PILOT_H),
                 (STEPPER_SHAFT_D / 2, MOTOR_PILOT_H), (STEPPER_SHAFT_D / 2, STEPPER_SHAFT_LENGTH),
                 (-STEPPER_SHAFT_D / 2, STEPPER_SHAFT_LENGTH), (-STEPPER_SHAFT_D / 2, MOTOR_PILOT_H),
                 (-MOTOR_PILOT_D / 2, MOTOR_PILOT_H), (-MOTOR_PILOT_D / 2, 0), (-mh, 0)])
        hid(k, [sg * hp + d for sg in (1, -1) for d in (-1.5, 1.5)], -4.5, 0, C["motor"])

    add("Motor", C["motor"], d_motor, -MOTOR_L, STEPPER_SHAFT_LENGTH, mh, -MOTOR_L / 2,
        f"[12] Motor NEMA17 {MOTOR_W:g}x{MOTOR_W:g}x{MOTOR_L:g}, truc tron {DIA}{STEPPER_SHAFT_D} dai {STEPPER_SHAFT_LENGTH}",
        f"[12] Motor NEMA17 {MOTOR_W:g} x {MOTOR_L:g}, truc {DIA}5 dai {STEPPER_SHAFT_LENGTH}  x1")

    def d_plate(s, o, k):
        mirror(s, PLATE_HALF, o)
        hid(k, [sg * hp + d for sg in (1, -1) for d in (-THR_D / 2, THR_D / 2)], 0, CSK_Z, C["plate"])
        hid(k, [sg * hp + d for sg in (1, -1) for d in (-CSK_D / 2, CSK_D / 2)], CSK_Z, BT, C["plate"])
        hid(k, [sg * SCR_R + d for sg in (1, -1) for d in (-CAP_SCREW_CLEAR_D / 2, CAP_SCREW_CLEAR_D / 2)], SCR_Z, WT, C["plate"])

    add("Tam de motor", C["plate"], d_plate, 0, WT, SECTION_R, WT / 2,
        f"[1] Tam de motor {DIA}{PLATE_R * 2:g} cao {WT:g}: 4 lo chim motor, 4 lo ren vit nap",
        f"[1] Tam de motor {DIA}{PLATE_R * 2:g} x {WT:g}  x1")

    def d_ring(s, o, k):
        mirror(s, RING_HALF, o)
        pitch(k, m * zr / 2, FL, GEAR_TOP_Z, C["ring"])
        pitch(k, -m * zr / 2, FL, GEAR_TOP_Z, C["ring"])

    add("Ring 56T", C["ring"], d_ring, FL, GEAR_TOP_Z, RECESS_R, (FL + GEAR_TOP_Z) / 2,
        f"[4] Ring 56T m{m} {DIA}{RING_GEAR_OUT_DIA_MM} cao {RING_GEAR_HEIGHT_MM}", f"[4] Ring 56T m{m} {DIA}{RING_GEAR_OUT_DIA_MM} x {RING_GEAR_HEIGHT_MM}  x1")

    def d_sun(s, o, k):
        R2 = m * (zs + 2) / 2
        rb = SUN_GEAR_IN_DIA_MM / 2
        mirror(s, [(rb, SUN_HUB_Z0), (SUN_HUB_R, SUN_HUB_Z0), (SUN_HUB_R, PLANET_Z0), (R2, PLANET_Z0), (R2, SUN_Z1),
                   (rb, SUN_Z1)], o)
        pitch(k, m * zs / 2, PLANET_Z0, SUN_Z1, C["sun"])
        pitch(k, -m * zs / 2, PLANET_Z0, SUN_Z1, C["sun"])
        zc = SUN_HUB_Z0 + SUN_SET_SCREW_Z + k * GAP
        for dz in (-SUN_SET_SCREW_TAP_D / 2, SUN_SET_SCREW_TAP_D / 2):
            dl(rb, zc + dz, SUN_HUB_R, zc + dz, C["sun"], "Dashed", 1.8, "hidden")

    add("Sun 16T", C["sun"], d_sun, SUN_HUB_Z0, SUN_Z1, m * (zs + 2) / 2, PLANET_Z0 + 5,
        f"[2] Sun 16T m{m}, lo tron {DIA}{SUN_GEAR_IN_DIA_MM}, hub {DIA}{SUN_GEAR_HUB_DIA_MM} cao {SUN_GEAR_HUB_HEIGHT_MM}",
        f"[2] Sun 16T, lo {DIA}{SUN_GEAR_IN_DIA_MM}, hub {DIA}{SUN_GEAR_HUB_DIA_MM}  x1")

    def d_planet(s, o, k):
        rb = PLANET_GEAR_IN_DIA_MM / 2
        walls(s, BR, RA, rb, PLANET_Z0, GEAR_TOP_Z, o)
        for sg in (1, -1):
            pitch(k, sg * BR - m * zp / 2, PLANET_Z0, GEAR_TOP_Z, C["planet"])
            pitch(k, sg * BR + m * zp / 2, PLANET_Z0, GEAR_TOP_Z, C["planet"])

    add("Planet 20T x3", C["planet"], d_planet, PLANET_Z0, GEAR_TOP_Z, BR + RA, GEAR_TOP_Z - 2,
        f"[3] Planet 20T m{m} x3, lo {DIA}{PLANET_GEAR_IN_DIA_MM} (chieu 2 trong 3)",
        f"[3] Planet 20T m{m}, lo {DIA}{PLANET_GEAR_IN_DIA_MM} x {PLANET_GEAR_HEIGHT_MM}  x3")

    # ---- variant planet stack ----
    if variant == "oilite":
        def d_pb(s, o, k):
            walls(s, BR, PLANET_BUSH_OD / 2, PLANET_BUSH_ID / 2, PLANET_Z0, GEAR_TOP_Z, o)

        add("Ong lot planet", C["bush"], d_pb, PLANET_Z0, GEAR_TOP_Z, BR + PLANET_BUSH_OD / 2, PLANET_Z0 + 3,
            f"[11] Ong lot dong {DIA}{PLANET_BUSH_OD}/{DIA}{PLANET_BUSH_ID} x {PLANET_BUSH_H} x3",
            f"[11] Ong lot planet {DIA}{PLANET_BUSH_OD}/{PLANET_BUSH_ID} x {PLANET_BUSH_H}  x3")

        def d_pin(s, o, k):
            for sg in (1, -1):
                box(s, sg * BR - PIN_OIL_D / 2, sg * BR + PIN_OIL_D / 2, PLANET_Z0, PIN_END_Z, o)

        add("Chot thep x3", C["pin"], d_pin, PLANET_Z0, PIN_END_Z, BR + PIN_OIL_D / 2, PIN_END_Z - 3,
            f"[9] Chot thep {DIA}{PIN_OIL_D} x {PIN_L:g} x3 (ep {PIN_HOLE_DEPTH} mm vao carrier)",
            f"[9] Chot thep {DIA}{PIN_OIL_D} x {PIN_L:g}  x3")
    else:
        ro, ri = PLANET_BRG_OD / 2, PLANET_BRG_ID / 2
        zb = [PLANET_Z0, PLANET_Z0 + PLANET_BRG_H, PLANET_Z0 + PLANET_BRG_H + PLANET_SPACER_H]

        def d_b693(z):
            def f(s, o, k):
                walls(s, BR, ro, ri, z, z + PLANET_BRG_H, o)
            return f

        add("Vong bi 693 (duoi)", C["brg"], d_b693(zb[0]), zb[0], zb[0] + PLANET_BRG_H, BR + ro, zb[0] + 2,
            f"[B2] Vong bi 693 {DIA}{PLANET_BRG_OD}/{DIA}{PLANET_BRG_ID} x {PLANET_BRG_H} (duoi, x3)",
            f"[B2] Vong bi 693 {PLANET_BRG_ID}x{PLANET_BRG_OD}x{PLANET_BRG_H}  x6 (2 / planet)")

        def d_spc(s, o, k):
            walls(s, BR, PLANET_SPACER_OD / 2, ri, zb[1], zb[2], o)

        add("Ong cach", C["spacer"], d_spc, zb[1], zb[2], BR + PLANET_SPACER_OD / 2, zb[1] + 1,
            f"[B3] Ong cach {DIA}{PLANET_SPACER_OD}/{DIA}{PLANET_BRG_ID} x {PLANET_SPACER_H:g} x3",
            f"[B3] Ong cach {DIA}{PLANET_SPACER_OD}/{DIA}{PLANET_BRG_ID} x {PLANET_SPACER_H:g}  x3")
        add("Vong bi 693 (tren)", C["brg"], d_b693(zb[2]), zb[2], zb[2] + PLANET_BRG_H, BR + ro, zb[2] + 2,
            f"[B2] Vong bi 693 {DIA}{PLANET_BRG_OD}/{DIA}{PLANET_BRG_ID} x {PLANET_BRG_H} (tren, x3)", "")

        def d_pin(s, o, k):
            for sg in (1, -1):
                box(s, sg * BR - PIN_BRG_D / 2, sg * BR + PIN_BRG_D / 2, PLANET_Z0, PIN_END_Z, o)

        add("Chot thep x3", C["pin"], d_pin, PLANET_Z0, PIN_END_Z, BR + PIN_BRG_D / 2, PIN_END_Z - 3,
            f"[B4] Chot thep {DIA}{PIN_BRG_D} x {PIN_L:g} x3", f"[B4] Chot thep {DIA}{PIN_BRG_D} x {PIN_L:g}  x3")

        def d_sl(s, o, k):
            walls(s, BR, BRG_SLEEVE_OD / 2, PIN_SLEEVE_ID / 2, CARRIER_Z0, PIN_END_Z, o)

        add("Ong lot chot", C["sleeve"], d_sl, CARRIER_Z0, PIN_END_Z, BR + BRG_SLEEVE_OD / 2, CARRIER_Z0 + 2,
            f"[B5] Ong lot chot {DIA}{BRG_SLEEVE_OD:g}/{DIA}{PIN_SLEEVE_ID:g} x {BRG_SLEEVE_H:g} x3 (ep vao carrier)",
            f"[B5] Ong lot chot {DIA}{BRG_SLEEVE_OD:g}/{DIA}{PIN_SLEEVE_ID:g} x {BRG_SLEEVE_H:g}  x3")

    # ---- carrier ----
    def d_carrier(s, o, k):
        mirror(s, CARRIER_HALF, o)
        hid(k, [sg * BR + d for sg in (1, -1) for d in (-CARRIER_PIN_HOLE / 2, CARRIER_PIN_HOLE / 2)],
            CARRIER_Z0, PIN_END_Z, C["carrier"])
        hid(k, [sg * (SHAFT_HOLE_PCD / 2) + d for sg in (1, -1) for d in (-SHAFT_HOLE_D / 2, SHAFT_HOLE_D / 2)],
            OUT_TOP_Z - SHAFT_HOLE_DEPTH, OUT_TOP_Z, C["carrier"])
        pitch(k, 0, CARRIER_Z0, OUT_TOP_Z, C["carrier"])

    add("Carrier", C["carrier"], d_carrier, CARRIER_Z0, OUT_TOP_Z, CARRIER_DISC_D / 2, CARRIER_Z0 + 2.5,
        f"[5] Carrier (chung) {DIA}{CARRIER_DISC_D}x{CARRIER_DISC_T}, truc {DIA}{OUT_SHAFT_D:g}, 3 lo chot {DIA}{CARRIER_PIN_HOLE:g}",
        f"[5] Carrier {DIA}{CARRIER_DISC_D}, truc {DIA}{OUT_SHAFT_D:g}  x1 (chung)")

    # ---- output ----
    if variant == "oilite":
        def d_bush(s, o, k):
            mirror(s, ns["BUSH_HALF"], o)

        add("Ong lot dong", C["bush"], d_bush, OUT_Z0, OUT_Z0 + OUT_BUSH_H, OUT_BUSH_OD / 2, OUT_Z0 + 3,
            f"[7] Ong lot dong {DIA}{OUT_BUSH_OD}/{DIA}{OUT_BUSH_ID} x {OUT_BUSH_H}",
            f"[7] Ong lot dong {OUT_BUSH_ID}x{OUT_BUSH_OD}x{OUT_BUSH_H}  x1")

        def d_osl(s, o, k):
            mirror(s, ns["SLEEVE_HALF"], o)

        add("Ong nhua 62/39", C["outsleeve"], d_osl, OUT_Z0, OUT_Z0 + SLEEVE_H, SLEEVE_OD / 2, OUT_Z0 + 3,
            f"[7S] Ong nhua in {DIA}{SLEEVE_OD}/{DIA}{SLEEVE_ID} x {SLEEVE_H}",
            f"[7S] Ong nhua in {DIA}{SLEEVE_OD}/{SLEEVE_ID} x {SLEEVE_H}  x1")
    else:
        def d_6007(s, o, k):
            mirror(s, ns["BRG_HALF"], o)

        add("Vong bi 6007", C["brg"], d_6007, OUT_Z0, OUT_Z0 + OUT_BEARING_H, OUT_BEARING_OD / 2, OUT_Z0 + 3,
            f"[B1] Vong bi 6007 {OUT_BEARING_ID}x{OUT_BEARING_OD}x{OUT_BEARING_H} (cao {OUT_SEAT_H} trong ghe nap, du 1 mm)",
            f"[B1] Vong bi 6007 {OUT_BEARING_ID}x{OUT_BEARING_OD}x{OUT_BEARING_H}  x1")

    # ---- cap + screws ----
    def d_cap(s, o, k):
        mirror(s, CAP_HALF, o)
        hid(k, [sg * SCR_R + d for sg in (1, -1) for d in (-CAP_SCREW_CLEAR_D / 2, CAP_SCREW_CLEAR_D / 2)],
            CAP_Z0, HEAD_Z, C["cap"])

    add("Nap", C["cap"], d_cap, CAP_Z0, OUT_TOP_Z, SECTION_R, CAP_Z0 + 6,
        f"[6] Nap (chung) {DIA}{CAP_R * 2:g}, ghe {DIA}{CAP_BORE_D} sau {OUT_SEAT_H}, 4 lo vit {DIA}{CAP_SCREW_CLEAR_D}",
        f"[6] Nap {DIA}{CAP_R * 2:g} x {CAP_T:g}  x1 (chung)")

    def d_screw(s, o, k):
        screw_rects(s, o)

    add("Vit M3 x4", C["screw"], d_screw, SCR_Z, OUT_TOP_Z, SCR_R + CAP_SCREW_HEAD_D / 2, HEAD_Z + 1.5,
        f"Vit M3 dai {HEAD_Z - SCR_Z:.0f} x4 (PCD {CAP_SCREW_PCD}, xuyen tam de, dai oc M3 o day)",
        f"Vit M3 x {HEAD_Z - SCR_Z:.0f}  x4", xl=SCR_R + CAP_SCREW_HEAD_D / 2)

    n = len(specs)
    top = max(sp["z1"] for sp in specs[-1:]) + (n - 1) * GAP

    # ---- labels, height dims, gap dims ----
    for sp in specs:
        k, s, col = sp["k"], sp["s"], sp["col"]
        ref = f"E.{k + 1:02d}"
        lb = s.note(ref, sp["txt"], (sp["xr"], sp["tz"] + k * GAP), (LX, sp["tz"] + k * GAP))
        _style(lb, TextColor=col, LineColor=col)
        d = s.dim((sp["xl"] - 3, sp["z0"] + k * GAP), (sp["xl"] - 3, sp["z1"] + k * GAP),
                  (sp["xl"] - 10, sp["z0"] + k * GAP), f"H.{k + 1:02d}")
        _style(d, LineColor=col, TextColor=col)
        dl(-LX - 25, k * GAP, LX + 25, k * GAP, GREY, "Dotted", 1.0, "layer ref")
    for k in range(n - 1):
        g = specs[0]["s"].dim((-95, k * GAP), (-95, (k + 1) * GAP), (-103, 0), f"G.{k + 1:02d}")
        _style(g, LineColor=GREY, TextColor=GREY)
    t = specs[0]["s"].dim((-125, -MOTOR_L), (-125, top), (-133, 0), "T")
    _style(t, LineColor=RED, TextColor=RED)

    # ---- axes ----
    for x, col in ((0, RED), (BR, GREEN), (-BR, GREEN), (SCR_R, BLUE), (-SCR_R, BLUE)):
        dl(x, -MOTOR_L - 8, x, top + 12, col, "Dashdot", 1.5, "axis")

    title_y = top + 30
    text(grp, [f"[E] EXPLODED VIEW - HOP SO PLANETARY {1 + zr / zs:g}:1 ({variant}) + NEMA17 - MAT CAT THEO TRUC",
               f"Moi lop mot mau, cach nhau {GAP:g} mm theo z"], EXO - 110, title_y, 8)
    text(grp, [
        "CHU THICH NET VE",
        "- Net lien dam day, mau theo chi tiet = duong bao mat cat.",
        "- Net dut (mau chi tiet) = lo / lo ren / lo vit (khuat).",
        "- Net cham gach = vong chia banh rang va truc chi tiet.",
        "- Truc do = truc chinh; truc xanh la = 3 planet (chieu 210/330 deg);",
        "  truc xanh duong = 4 vit nap.",
        "- Net cham xam = mat chuan cua lop (z = k x 30 mm).",
        "- H.xx = chieu cao chi tiet; G.xx = khoang dich 30 mm giua cac lop; T = tong chieu cao.",
    ], EXO - 110, -MOTOR_L - 25, 3.0)
    bom = ["DANH SACH CHI TIET (tu duoi len)"] + [f"E.{sp['k'] + 1:02d}  {sp['bom']}" for sp in specs if sp["bom"]]
    text(grp, bom, EXO + 60, -MOTOR_L - 25, 3.0)
    return specs
