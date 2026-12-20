# Planetary gearbox 5:1 for NEMA 17 - 2D review sketches (Sketcher)
# Run inside FreeCAD (via MCP RPC or the Python console).
import math
import FreeCAD as App
import Part
import Sketcher
import Draft
from fcgear import fcgear, involute

# ---------- Macros (thong so chinh) ----------
STEPPER_SIZE_MM = 42
STEPPER_SHAFT_LENGTH = 15              # mm, from top motor surface to top of shaft
GEAR_MODULE = 1
SUN_GEAR_NUM = 16
SUN_GEAR_IN_DIA_MM = 5
SUN_GEAR_HUB_DIA_MM = 12
SUN_GEAR_HEIGHT_MM = 10
SUN_GEAR_HUB_HEIGHT_MM = 8
SUN_GEAR_TOTAL_HEIGHT_MM = SUN_GEAR_HEIGHT_MM + SUN_GEAR_HUB_HEIGHT_MM
PLANET_GEAR_NUM = 20
PLANET_GEAR_IN_DIA_MM = 8
PLANET_GEAR_HEIGHT_MM = 10
RING_GEAR_NUM = 56
RING_GEAR_OUT_DIA_MM = 65
RING_GEAR_HEIGHT_MM = 12
RING_WALL_MM = 5                       # from ring outer surface to motor plate outer surface

DIA = "\u00d8"

V = App.Vector
P = {
    "m": GEAR_MODULE, "pa": 20.0, "zs": SUN_GEAR_NUM, "zp": PLANET_GEAR_NUM, "zr": RING_GEAR_NUM, "n_planets": 3,
    "gear_w": PLANET_GEAR_HEIGHT_MM, "sun_len": SUN_GEAR_TOTAL_HEIGHT_MM,
    "od": RING_GEAR_OUT_DIA_MM + 2 * RING_WALL_MM, "plate_t": 5.0, "house_h": 26.0,
    "bolt_pcd": 58.0, "nema_hole": 31.0,
}
m, zs, zp, zr = P["m"], P["zs"], P["zp"], P["zr"]
a = m * (zs + zp) / 2  # center distance = 18
assert zs + 2 * zp == zr and (zs + zr) % P["n_planets"] == 0

DOC_FILE = "D:/learn/freeCAD/plantary_reducer/plantary_oilite_reducer/main.FCStd"
doc = next((d for d in App.listDocuments().values() if d.FileName == DOC_FILE), None) or App.ActiveDocument
App.setActiveDocument(doc.Name)

for o in sorted(doc.Objects, key=lambda o: -len(o.InList)):
    if o.Name.startswith("GB_") or o.Label.startswith("GB:"):
        doc.removeObject(o.Name)


def _style(obj, **props):
    vo = getattr(obj, "ViewObject", None)
    if vo is None:
        return
    for k, v in props.items():
        if hasattr(vo, k):
            try:
                setattr(vo, k, v)
            except Exception:
                pass


def text(group, lines, x, y, size=1.6):
    t = Draft.make_text(lines if isinstance(lines, list) else [lines], placement=V(x, y, 0))
    t.Label = "GB:text"
    group.addObject(t)
    _style(t, FontSize=size)
    return t


def gear_edges(z, internal=False, rot_deg=0.0):
    w = fcgear.FCWireBuilder()
    fn = involute.CreateInternalGear if internal else involute.CreateExternalGear
    fn(w, m, z, math.radians(P["pa"]))
    out = []
    for g in w.wire:
        if isinstance(g, Part.BezierCurve):
            g = g.toBSpline()
        if rot_deg:
            g.rotate(App.Placement(V(), App.Rotation(V(0, 0, 1), rot_deg)))
        out.append(g)
    return out


class Sk:
    def __init__(self, name, label, ox, oy, group):
        self.s = doc.addObject("Sketcher::SketchObject", "GB_" + name)
        self.s.Label = label
        self.s.Placement = App.Placement(V(ox, oy, 0), App.Rotation())
        group.addObject(self.s)
        self.c = []
        self.ox, self.oy, self.g = ox, oy, group
        self.fs = 1.0

    def _a(self, p):
        return V(self.ox + p[0], self.oy + p[1], 0)

    def dim(self, p1, p2, via, ref, pre=""):
        d = Draft.make_linear_dimension(self._a(p1), self._a(p2), self._a(via))
        d.Label = "GB:dim " + ref
        self.g.addObject(d)
        _style(d, FontSize=1.4 * self.fs, ArrowSizeStart=0.5 * self.fs, ArrowSizeEnd=0.5 * self.fs, ShowUnit=False,
               Decimals=1, Override=f"{ref}: {pre}$dim")

    def note(self, ref, txt, target, pos):
        sign = -1 if pos[0] > target[0] else 1
        lb = Draft.make_label(target_point=self._a(target), placement=self._a(pos), label_type="Custom",
                              custom_text=f"{ref}  {txt}", direction="Horizontal", distance=2 * sign * self.fs)
        lb.Label = "GB:note " + ref
        self.g.addObject(lb)
        _style(lb, FontSize=1.6 * self.fs, ArrowSizeStart=0.5 * self.fs, ArrowTypeStart="Dot")

    def notes(self, items, x, y0, step=5):
        for k, (ref, txt, target) in enumerate(items):
            self.note(ref, txt, target, (x, y0 - k * step))

    def _pos(self, i, pt, x, y):
        if x == 0:
            self.c.append(Sketcher.Constraint("PointOnObject", i, pt, -2))
        elif x > 0:
            self.c.append(Sketcher.Constraint("DistanceX", -1, 1, i, pt, x))
        else:
            self.c.append(Sketcher.Constraint("DistanceX", i, pt, -1, 1, -x))
        if y == 0:
            self.c.append(Sketcher.Constraint("PointOnObject", i, pt, -1))
        elif y > 0:
            self.c.append(Sketcher.Constraint("DistanceY", -1, 1, i, pt, y))
        else:
            self.c.append(Sketcher.Constraint("DistanceY", i, pt, -1, 1, -y))

    def circle(self, x, y, d, hidden=False, dim=True, pos=False):
        i = self.s.addGeometry(Part.Circle(V(x, y, 0), V(0, 0, 1), d / 2), hidden)
        if dim:
            self.c.append(Sketcher.Constraint("Diameter", i, d))
        if pos:
            self._pos(i, 3, x, y)
        return i

    def line(self, x0, y0, x1, y1, hidden=True):
        return self.s.addGeometry(Part.LineSegment(V(x0, y0, 0), V(x1, y1, 0)), hidden)

    def rect(self, x0, y0, w, h, hidden=False, dims=True):
        p = [V(x0, y0, 0), V(x0 + w, y0, 0), V(x0 + w, y0 + h, 0), V(x0, y0 + h, 0)]
        ids = [self.s.addGeometry(Part.LineSegment(p[k], p[(k + 1) % 4]), hidden) for k in range(4)]
        for k in range(4):
            self.c.append(Sketcher.Constraint("Coincident", ids[k], 2, ids[(k + 1) % 4], 1))
        sym = abs(x0 + w / 2) < 1e-9
        self.c += [Sketcher.Constraint("Horizontal", ids[2]),
                   Sketcher.Constraint("Vertical", ids[1]), Sketcher.Constraint("Vertical", ids[3])]
        if not sym:
            self.c.append(Sketcher.Constraint("Horizontal", ids[0]))
        if dims:
            self.c.append(Sketcher.Constraint("DistanceX", ids[0], w))
            self.c.append(Sketcher.Constraint("DistanceY", ids[1], h))
        if sym:
            self.c.append(Sketcher.Constraint("Symmetric", ids[0], 1, ids[0], 2, -2))
        if dims:
            self._pos_y(ids[0], 1, y0)
        return ids

    def _pos_y(self, i, pt, y):
        if y == 0:
            self.c.append(Sketcher.Constraint("PointOnObject", i, pt, -1))
        elif y > 0:
            self.c.append(Sketcher.Constraint("DistanceY", -1, 1, i, pt, y))
        else:
            self.c.append(Sketcher.Constraint("DistanceY", i, pt, -1, 1, -y))

    def dashed(self, x0, y0, x1, y1, on=1.5, off=1.0):
        """Visible dashed line made of short real segments (construction geometry is not drawn in 3D view)."""
        L = math.hypot(x1 - x0, y1 - y0)
        ux, uy = (x1 - x0) / L, (y1 - y0) / L
        d = 0.0
        while d < L - 1e-9:
            e = min(d + on, L)
            self.line(x0 + ux * d, y0 + uy * d, x0 + ux * e, y0 + uy * e, False)
            d = e + off

    def vlines(self, xs, y0, y1, hidden=True):

        for x in xs:
            self.line(x, y0, x, y1, hidden)

    def gear(self, z, cx=0.0, cy=0.0, internal=False, rot=0.0):
        for g in gear_edges(z, internal, rot):
            if cx or cy:
                g.translate(V(cx, cy, 0))
            self.s.addGeometry(g, False)
        self.circle(cx, cy, m * z, hidden=True, dim=(cx == 0 and cy == 0))

    def d_bore(self, d=5.0, flat=4.5):
        r, f = d / 2, flat - d / 2
        t = math.asin(f / r)
        arc = Part.ArcOfCircle(Part.Circle(V(), V(0, 0, 1), r), math.pi - t, 2 * math.pi + t)
        ia = self.s.addGeometry(arc, False)
        il = self.line(r * math.cos(t), f, -r * math.cos(t), f, False)
        self.c += [Sketcher.Constraint("Coincident", ia, 3, -1, 1),
                   Sketcher.Constraint("Coincident", ia, 2, il, 1),
                   Sketcher.Constraint("Coincident", ia, 1, il, 2),
                   Sketcher.Constraint("Horizontal", il),
                   Sketcher.Constraint("Radius", ia, r),
                   Sketcher.Constraint("DistanceY", -1, 1, il, 1, f)]

    def done(self):
        if self.c:
            self.s.addConstraint(self.c)


def part(idx, key, title, front, top, side, info="", col=None, extra=()):
    g = doc.addObject("App::DocumentObjectGroup", f"GB_{idx}_{key}")
    g.Label = f"{idx} {title}"
    ox = (idx if col is None else col) * 200
    text(g, [f"[{idx}] {title.upper()}"] + ([info] if info else []), ox - 34, 165, 4)
    views = (("Front", "FRONT - hinh chieu dung", front, 0, 0, (-34, -45)),
             ("Top", "TOP - hinh chieu bang", top, 0, 110, (-34, 152)),
             ("Side", "SIDE - hinh chieu canh", side, 100, 0, (66, -45))) + tuple(extra)
    for view, vt, fn, dx, dy, tp in views:
        if fn:
            sk = Sk(f"{idx}_{key}_{view}", f"{idx} {title} - {view}", ox + dx, dy, g)
            fn(sk)
            sk.done()
            text(g, vt, ox + tp[0], tp[1], 2.2)


R = P["od"] / 2
hp = P["nema_hole"] / 2
bp = P["bolt_pcd"] / 2
ins = 4.2  # M3 heat-set insert hole


# ---------- 1. Motor plate ----------
PLATE_R = P["od"] / 2
RING_SEAT_R = RING_GEAR_OUT_DIA_MM / 2
BASE_T = P["plate_t"]            # solid base with motor holes
WALL_H = RING_GEAR_HEIGHT_MM     # wall that seats the ring gear
PLATE_H = BASE_T + WALL_H
CSK_D, CSK_H, THR_D = 5.6, 3.1, 3.4
CSK_Z = BASE_T - CSK_H           # z of countersink floor
BORE_R = 11.5


def _poly(s, pts, closed=False):
    for k in range(len(pts) - (0 if closed else 1)):
        p, q = pts[k], pts[(k + 1) % len(pts)]
        s.line(p[0], p[1], q[0], q[1], False)


def _hole_profile(s, c):
    """Motor hole centred at x=c in section: lower thread-clearance hole, upper countersink."""
    r, R = THR_D / 2, CSK_D / 2
    s.line(c - r, 0, c - r, CSK_Z, False)
    s.line(c + r, 0, c + r, CSK_Z, False)
    s.line(c - R, CSK_Z, c - r, CSK_Z, False)
    s.line(c + r, CSK_Z, c + R, CSK_Z, False)
    s.line(c - R, CSK_Z, c - R, BASE_T, False)
    s.line(c + R, CSK_Z, c + R, BASE_T, False)
    s.line(c, -2, c, PLATE_H + 2, True)


def _hole_dims(s, c, tag, sg=1):
    r, R = THR_D / 2, CSK_D / 2
    s.dim((c - R, BASE_T), (c + R, BASE_T), (c, BASE_T + 4), f"1.{tag}.1", DIA)
    s.dim((c - r, 0), (c + r, 0), (c, -4), f"1.{tag}.2", DIA)
    s.dim((c + sg * R, CSK_Z), (c + sg * R, BASE_T), (c + sg * (R + 16), BASE_T - 1.5), f"1.{tag}.3")
    s.dim((c + sg * r, 0), (c + sg * r, CSK_Z), (c + sg * (R + 8), 0.5), f"1.{tag}.4")

def plate_top(s):
    s.circle(0, 0, P["od"], pos=True)
    s.circle(0, 0, RING_GEAR_OUT_DIA_MM)
    s.circle(0, 0, 23)
    for k, (x, y) in enumerate([(hp, hp), (-hp, hp), (-hp, -hp), (hp, -hp)]):
        s.circle(x, y, THR_D, pos=(k == 0), dim=(k == 0))
        s.circle(x, y, CSK_D, dim=(k == 0))
    for y in (hp, 0):
        s.line(-RING_SEAT_R - 8, y, RING_SEAT_R + 8, y, True)
    text(s.g, "A", s.ox - RING_SEAT_R - 14, s.oy + hp - 1, 2.2)
    text(s.g, "A", s.ox + RING_SEAT_R + 10, s.oy + hp - 1, 2.2)
    text(s.g, "B", s.ox - RING_SEAT_R - 14, s.oy - 1, 2.2)
    text(s.g, "B", s.ox + RING_SEAT_R + 10, s.oy - 1, 2.2)
    s.notes([
        ("1.01", f"Tam de motor {DIA}75 x {PLATE_H:g} (day {BASE_T:g} + thanh {WALL_H:g}), in PETG, SL 1", (37.5 * 0.7, 37.5 * 0.7)),
        ("1.02", f"Lo giua {DIA}65 sau {WALL_H:g} dat vanh rang [4] (thanh 5 mm)", (RING_SEAT_R * 0.7, RING_SEAT_R * 0.7)),
        ("1.03", f"Lo thong {DIA}23 cho go dinh tam motor {DIA}22", (8.13, 8.13)),
        ("1.04", f"4x lo bat motor M3 {DIA}3.4 xuyen (phan duoi, lot thanh xoan), luoi 31x31", (hp + 1.2, hp + 1.2)),
        ("1.05", f"4x khoet chim dau vit {DIA}5.6 sau 3.1 (mat tren), {DIA}5.6 > {DIA}3.4", (hp + 2.8, -hp)),
    ], 42, 32, 6)
    s.dim((-hp, -hp), (hp, -hp), (0, -38), "1.06")
    s.dim((hp - 2.8, -hp), (hp + 2.8, -hp), (hp, -hp - 6), "1.19", DIA)
    s.dim((hp - 1.7, hp), (hp + 1.7, hp), (hp, hp + 5), "1.20", DIA)
    s.dim((-hp, -hp), (-hp, hp), (-40, 0), "1.07")
    s.dim((-RING_SEAT_R, 0), (RING_SEAT_R, 0), (0, -43), "1.08", DIA)

def plate_front(s, side=False):
    """Exterior elevation: outline solid, internal features dashed (construction)."""
    s.rect(-PLATE_R, 0, P["od"], PLATE_H)
    for x in (-RING_SEAT_R, RING_SEAT_R):
        s.dashed(x, BASE_T, x, PLATE_H)
    for x in (-BORE_R, BORE_R):
        s.dashed(x, 0, x, BASE_T)
    s.dashed(-RING_SEAT_R, BASE_T, -BORE_R, BASE_T)
    s.dashed(BORE_R, BASE_T, RING_SEAT_R, BASE_T)
    r, R = THR_D / 2, CSK_D / 2
    for c in (hp, -hp):
        for x, y0, y1 in ((c - r, 0, CSK_Z), (c + r, 0, CSK_Z), (c - R, CSK_Z, BASE_T), (c + R, CSK_Z, BASE_T)):
            s.dashed(x, y0, x, y1)
        s.dashed(c - R, CSK_Z, c - r, CSK_Z, 0.6, 0.4)
        s.dashed(c + r, CSK_Z, c + R, CSK_Z, 0.6, 0.4)
    s.dim((-PLATE_R, 0), (PLATE_R, 0), (0, -5), "1.09", DIA)
    s.dim((-PLATE_R, 0), (-PLATE_R, PLATE_H), (-40, 0), "1.10")
    s.dim((-RING_SEAT_R, PLATE_H), (RING_SEAT_R, PLATE_H), (0, PLATE_H + 5), "1.11", DIA)
    s.dim((RING_SEAT_R, BASE_T), (RING_SEAT_R, PLATE_H), (40, 0), "1.12")
    s.dim((PLATE_R, 0), (PLATE_R, BASE_T), (46, 0), "1.21")
    if side:
        return
    _hole_dims(s, -hp, "5", -1)
    s.notes([
        ("1.13", "Mat duoi: ap vao mat motor NEMA17", (-20, 0)),
        ("1.14", "Mat tren: vanh rang [4] lap vao lo giua (net dut = chi tiet khuat)", (-20, PLATE_H)),
    ], -34, -14, 5)


def plate_sec_aa(s):
    """Section A-A at y = hp (through the motor holes): chord of the wall at x = sqrt(R^2 - hp^2)."""
    xo = math.sqrt(PLATE_R ** 2 - hp ** 2)
    xi = math.sqrt(RING_SEAT_R ** 2 - hp ** 2)
    r, R = THR_D / 2, CSK_D / 2
    s.line(-xo, 0, -hp - r, 0, False)
    s.line(-hp + r, 0, hp - r, 0, False)
    s.line(hp + r, 0, xo, 0, False)
    s.line(-xo, 0, -xo, PLATE_H, False)
    s.line(xo, 0, xo, PLATE_H, False)
    s.line(-xo, PLATE_H, -xi, PLATE_H, False)
    s.line(xi, PLATE_H, xo, PLATE_H, False)
    s.line(-xi, BASE_T, -xi, PLATE_H, False)
    s.line(xi, BASE_T, xi, PLATE_H, False)
    s.line(-xi, BASE_T, -hp - R, BASE_T, False)
    s.line(-hp + R, BASE_T, hp - R, BASE_T, False)
    s.line(hp + R, BASE_T, xi, BASE_T, False)
    _hole_profile(s, -hp)
    _hole_profile(s, hp)
    _hole_dims(s, -hp, "3", -1)
    s.dim((-hp, -6), (hp, -6), (0, -10), "1.22")
    s.dim((hp, -6), (xo, -6), (0, -14), "1.23")
    s.dim((xo, 0), (xo, PLATE_H), (xo + 8, 0), "1.24")
    s.dim((xi, BASE_T), (xi, PLATE_H), (xi + 3, 0), "1.25")
    s.notes([("1.26", f"Tai y = 31/2: tuong cat theo day cung, khong phai {DIA}65/{DIA}75", (xi, PLATE_H))], -34, PLATE_H + 10, 5)


def plate_sec_bb(s):
    """Section B-B at y = 0 (through the plate centre)."""
    xo, xi = PLATE_R, RING_SEAT_R
    s.line(-xo, 0, -BORE_R, 0, False)
    s.line(BORE_R, 0, xo, 0, False)
    s.line(-xo, 0, -xo, PLATE_H, False)
    s.line(xo, 0, xo, PLATE_H, False)
    s.line(-xo, PLATE_H, -xi, PLATE_H, False)
    s.line(xi, PLATE_H, xo, PLATE_H, False)
    s.line(-xi, BASE_T, -xi, PLATE_H, False)
    s.line(xi, BASE_T, xi, PLATE_H, False)
    s.line(-xi, BASE_T, -BORE_R, BASE_T, False)
    s.line(BORE_R, BASE_T, xi, BASE_T, False)
    s.line(-BORE_R, 0, -BORE_R, BASE_T, False)
    s.line(BORE_R, 0, BORE_R, BASE_T, False)
    s.line(0, -2, 0, PLATE_H + 2, True)
    s.dim((-BORE_R, 0), (BORE_R, 0), (0, -5), "1.27", DIA)
    s.dim((-xi, PLATE_H), (xi, PLATE_H), (0, PLATE_H + 5), "1.28", DIA)
    s.dim((-xo, PLATE_H), (-xi, PLATE_H), (-xo - 3, PLATE_H + 4), "1.29")
    s.dim((xo, 0), (xo, BASE_T), (xo + 8, 0), "1.30")
    s.dim((xo, BASE_T), (xo, PLATE_H), (xo + 16, 0), "1.31")

# ---------- 2. Sun gear ----------
SUN_HUB_R = SUN_GEAR_HUB_DIA_MM / 2
SUN_GEAR_Z0 = SUN_GEAR_HUB_HEIGHT_MM

def sun_top(s):
    s.gear(zs)
    s.circle(0, 0, SUN_GEAR_HUB_DIA_MM, hidden=True)
    s.d_bore()
    s.notes([
        ("2.01", f"Banh rang Sun z{zs}, m{m}, goc ap luc 20, {DIA}dinh {m * (zs + 2):g}, SL {SUN_GEAR_HEIGHT_MM}", (0, 7)),
        ("2.02", f"Vong chia {DIA}{m * zs:g} (net mo)", (-m * zs / 4, m * zs / 4)),
        ("2.03", f"Lo truc D {DIA}{SUN_GEAR_IN_DIA_MM}, mat vat 4.5 (ep vao truc motor)", (0, -2.5)),
        ("2.04", f"Hub {DIA}{SUN_GEAR_HUB_DIA_MM} cao {SUN_GEAR_HUB_HEIGHT_MM} (duoi banh rang)", (SUN_HUB_R, 0)),
    ], 42, 24, 6)
    s.dim((-SUN_HUB_R, 0), (SUN_HUB_R, 0), (0, -14), "2.05", DIA)
    s.dim((0, -2.5), (0, 2), (-14, 0), "2.06")

def sun_front(s, side=False):
    L, ra = P["sun_len"], m * (zs + 2) / 2
    h = SUN_GEAR_HUB_HEIGHT_MM
    s.rect(-SUN_HUB_R, 0, 2 * SUN_HUB_R, h)
    s.rect(-ra, h, 2 * ra, L - h)
    s.vlines([-m * zs / 2, m * zs / 2], h, L)
    s.vlines([-2.5, 2.0 if side else 2.5], 0, L)
    if side:
        s.note("2.07", "Mat vat D nhin canh (net khuat)", (2, 10), (12, 20))
        return
    s.dim((-ra, 0), (ra, 0), (0, -5), "2.08", DIA)
    s.dim((-ra, 0), (-ra, L), (-14, 0), "2.09")
    s.dim((-SUN_HUB_R, 0), (-SUN_HUB_R, h), (-20, 0), "2.10")
    s.notes([
        ("2.11", f"{h} mm duoi = hub, nam trong lo tam de (khong an khop)", (-SUN_HUB_R, 2)),
        ("2.12", f"{SUN_GEAR_HEIGHT_MM} mm tren an khop voi Planet", (ra, h + 5)),
    ], 12, 22, 5)

# ---------- 2B. Sun gear, round bore (no flat) ----------
def sun_round_top(s):
    s.gear(zs)
    s.circle(0, 0, 5.0)
    s.notes([
        ("2B.01", f"Sun z12 ban tron: lo tron {DIA}5, KHONG co mat vat D", (0, 7)),
        ("2B.02", f"Vong chia {DIA}12 (net mo)", (-5.2, 3)),
        ("2B.03", f"Lo truc tron {DIA}5 (co vit chan / keo)", (0, -2.5)),
    ], 42, 24, 6)
    s.dim((-7, 0), (7, 0), (0, -14), "2B.04", DIA)

def sun_round_front(s, side=False):
    L, ra = P["sun_len"], m * (zs + 2) / 2
    s.rect(-ra, 0, 2 * ra, L)
    s.vlines([-m * zs / 2, m * zs / 2], 0, L)
    s.vlines([-2.5, 2.5], 0, L)
    if side:
        return
    s.dim((-ra, 0), (ra, 0), (0, -5), "2B.05", DIA)
    s.dim((-ra, 0), (-ra, L), (-14, 0), "2B.06")
    s.dim((-2.5, L), (2.5, L), (0, L + 4), "2B.07", DIA)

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
    s.note("3.08", "Khe 0.5 mm voi carrier, 1 mm voi tam de", (ra, W), (14, 20))

# ---------- 4. Housing ring (lower half, ring gear) ----------
H = P["house_h"]

SPIG_D, SPIG_H, SPIG_FIT = 50.6, 2.0, 51.0   # register spigot on ring, recess in cap
RING_H = 11.5
CAP_H = 17.5
BOLTS = [(bp, 0), (0, bp), (-bp, 0), (0, -bp)]

def ring_top(s):
    s.circle(0, 0, P["od"], pos=True)
    s.gear(zr, internal=True)
    s.notes([
        ("4.01", f"Vanh ring ngoai {DIA}{RING_GEAR_OUT_DIA_MM} x {RING_GEAR_HEIGHT_MM}, ring gear lien khoi, SL 1", (32.5 * 0.7, 32.5 * 0.7)),
        ("4.02", f"Ring gear trong z{zr}, m{m}, {DIA}dinh {m * (zr - 2):g}", (m * zr / 2 * 0.7, -m * zr / 2 * 0.7)),
        ("4.03", f"Lap khit vao lo {DIA}65 cua tam de [1] (khong bulong)", (RING_SEAT_R, 0)),
    ], 42, 34, 6)
    s.dim((-RING_SEAT_R, 0), (RING_SEAT_R, 0), (0, -40), "4.04", DIA)

def ring_front(s, side=False):
    s.rect(-RING_SEAT_R, 0, RING_GEAR_OUT_DIA_MM, RING_GEAR_HEIGHT_MM)
    s.vlines([-m * zr / 2, m * zr / 2], 0, RING_GEAR_HEIGHT_MM)
    if side:
        return
    s.dim((-RING_SEAT_R, 0), (RING_SEAT_R, 0), (0, -5), "4.05", DIA)
    s.dim((-RING_SEAT_R, 0), (-RING_SEAT_R, RING_GEAR_HEIGHT_MM), (-40, 0), "4.06")
    s.notes([
        ("4.07", "Vung rang ring (an khop Planet)", (-m * zr / 2, 6)),
        ("4.08", "Mat duoi: lap len tam de [1]", (-30, 0)),
    ], -34, -14, 5)

# ---------- 6. Housing cap (bushing seat) ----------
def cap_top(s):
    s.circle(0, 0, P["od"], pos=True)
    s.circle(0, 0, 32)
    s.circle(0, 0, 33.9, hidden=True)
    s.circle(0, 0, 47, hidden=True)
    s.circle(0, 0, SPIG_FIT, hidden=True)
    for k, (x, y) in enumerate(BOLTS):
        s.circle(x, y, 3.4, pos=(k == 0), dim=(k == 0))
        s.circle(x, y, 6.0, dim=(k == 0))
    s.notes([
        ("6.01", f"Vo tren (nap) {DIA}68 x {CAP_H}", (29.44, 17)),
        ("6.02", f"Lo ep ong lot kim loai {DIA}33.9 (ep chat, dung sai FDM) sau 10 (net khuat)", (11.97, 11.97)),
        ("6.03", f"Vanh chan ong lot {DIA}32 day 1.5 (mat tren)", (16, 0)),
        ("6.04", f"Hoc thoat cho dia carrier {DIA}47 (net khuat)", (0, 23.5)),
        ("6.05", f"Hoc lot go dinh tam {DIA}51 sau {SPIG_H + 0.2} (net khuat)", (-25.5, 0)),
        ("6.06", f"4x lo vit M3 {DIA}3.4 xuyen, PCD {DIA}58", (bp, 1.7)),
        ("6.07", f"4x lo khoet dau vit {DIA}6 sau 3", (3, -bp)),
    ], 42, 34, 6)
    s.dim((-bp, 0), (bp, 0), (0, -40), "6.08", DIA)

cap_steps = [(23.5, 0, 6.0), (16.95, 6.0, 16.0), (16.0, 16.0, CAP_H)]  # inner radius, z0, z1

def cap_front(s, side=False):
    s.rect(-R, 0, P["od"], CAP_H)
    for sg in (1, -1):
        for r, z0, z1 in cap_steps:
            s.line(sg * r, z0, sg * r, z1)
        for (r0, _, z), (r1, _, _) in zip(cap_steps, cap_steps[1:]):
            s.line(sg * r0, z, sg * r1, z)
        s.line(sg * SPIG_FIT / 2, 0, sg * SPIG_FIT / 2, SPIG_H + 0.2)
        s.line(sg * SPIG_FIT / 2, SPIG_H + 0.2, sg * 23.5, SPIG_H + 0.2)
        s.vlines([sg * (bp - 1.7), sg * (bp + 1.7)], 0, CAP_H - 3)
        s.vlines([sg * (bp - 3), sg * (bp + 3)], CAP_H - 3, CAP_H)
        s.line(sg * (bp - 3), CAP_H - 3, sg * (bp + 3), CAP_H - 3)
    if side:
        return
    s.dim((-R, 0), (R, 0), (0, -5), "6.09", DIA)
    s.dim((-R, 0), (-R, CAP_H), (-40, 0), "6.10")
    s.dim((R, 0), (R, 6.0), (38, 0), "6.11")
    s.dim((R, 0), (R, 16.0), (44, 0), "6.12")
    s.dim((-23.5, 3.5), (23.5, 3.5), (0, 3.5), "6.13", DIA)
    s.dim((-16.95, 9), (16.95, 9), (0, 9), "6.14", DIA)
    s.dim((-16, CAP_H), (16, CAP_H), (0, CAP_H + 4), "6.15", DIA)
    s.dim((-SPIG_FIT / 2, 1), (SPIG_FIT / 2, 1), (0, 1), "6.16", DIA)
    s.notes([
        ("6.17", "Mat duoi: lap len vo duoi [4]", (-30, 0)),
    ], -34, -14, 5)

# ---------- 5. Carrier + output flange ----------
pin_ang = [90, 210, 330]
ip = 11 / math.sqrt(2)  # inserts on PCD 22 at 45 deg

def carrier_top(s):
    s.circle(0, 0, 44, pos=True)
    s.circle(0, 0, 33)
    s.circle(0, 0, 29.9)
    s.circle(0, 0, 6)
    for k, (x, y) in enumerate([(ip, ip), (-ip, ip), (-ip, -ip), (ip, -ip)]):
        s.circle(x, y, ins, pos=(k == 0), dim=(k == 0))
    for k, ang in enumerate(pin_ang):
        x, y = a * math.cos(math.radians(ang)), a * math.sin(math.radians(ang))
        s.circle(round(x, 3), round(y, 3), 2.9, hidden=True, dim=(k == 0))
    s.notes([
        ("5.01", f"Dia carrier {DIA}44 x 5, SL 1", (19.05, 11)),
        ("5.02", f"Vai {DIA}33 x 0.5 tua len vong chan [7B]", (16.5, 0)),
        ("5.03", f"Truc ra {DIA}29.9 cao 15.5 (dung sai FDM), quay trong ong lot kim loai [7] {DIA}30", (10.6, -10.6)),
        ("5.04", f"4x lo cay dai oc M3 {DIA}4.2 sau 6, PCD {DIA}22 (bat canh tay robot)", (ip + 2.1, ip)),
        ("5.05", f"Lo thong truc motor {DIA}6", (0, 3)),
        ("5.06", f"3x lo ep chot {DIA}2.9 sau 4.5 tu mat duoi, ban kinh 15", (12.99, -7.5)),
    ], 42, 30, 6)
    s.dim((-ip, -ip), (ip, -ip), (0, -30), "5.07")
    s.dim((0, 0), (0, a), (-30, 0), "5.08")

def carrier_front(s, side=False):
    s.rect(-22, 0, 44, 5)
    s.rect(-16.5, 5, 33, 0.5)
    s.rect(-14.95, 5.5, 29.9, 15.5)
    s.vlines([-3, 3], 0, 21)
    for ang in pin_ang:
        c = a * (math.sin if side else math.cos)(math.radians(ang))
        if abs(c) > 1e-6 or side:
            s.vlines([c - 1.45, c + 1.45], 0, 4.5)
    s.vlines([ip - 2.1, ip + 2.1, -ip - 2.1, -ip + 2.1], 15, 21)
    if side:
        return
    s.dim((-22, 0), (22, 0), (0, -5), "5.09", DIA)
    s.dim((-14.95, 21), (14.95, 21), (0, 24), "5.10", DIA)
    s.dim((-3, 21), (3, 21), (0, 28), "5.11", DIA)
    s.dim((-22, 0), (-22, 5), (-27, 0), "5.12")
    s.dim((-14.95, 5.5), (-14.95, 21), (-32, 0), "5.13")
    s.dim((22, 0), (22, 21), (28, 0), "5.14")
    s.notes([
        ("5.15", "Mat duoi: 3 chot Planet nhoi xuong", (-12, 0)),
        ("5.16", "Mat tren: mat bich ra, bat canh tay robot", (-10, 21)),
    ], -34, -14, 5)

# ---------- 0. Assembly ----------
def poly(s, pts):
    for k in range(len(pts)):
        x0, y0 = pts[k]
        x1, y1 = pts[(k + 1) % len(pts)]
        s.line(x0, y0, x1, y1, hidden=False)

def asm_front(s):
    ring_r = [(23, 5), (R, 5), (R, 16.5), (25.3, 16.5), (25.3, 18.5), (23.5, 18.5), (23.5, 16.5), (23, 16.5)]
    cap_r = [(R, 16.5), (25.5, 16.5), (25.5, 18.7), (23.5, 18.7), (23.5, 22.5), (16.95, 22.5), (16.95, 32.5),
             (16, 32.5), (16, 34), (R, 34)]
    plate_r = [(11.5, 0), (R, 0), (R, 5), (11.5, 5)]
    carrier_r = [(3, 16.5), (22, 16.5), (22, 21.5), (16.5, 21.5), (16.5, 22), (14.95, 22), (14.95, 37.5), (3, 37.5)]
    brg_r = [(15, 22.5), (17, 22.5), (17, 32.5), (15, 32.5)]       # metal bushing 30x34x10
    thr_r = [(15.1, 22), (18, 22), (18, 22.5), (15.1, 22.5)]       # thrust washer 30.2x36x0.5
    s.rect(-21.15, -12, 42.3, 12, hidden=True, dims=False)     # motor body (reference)
    s.rect(-11, 0, 22, 2, hidden=True, dims=False)             # pilot boss
    s.rect(-2.5, 0, 5, 24, hidden=True, dims=False)            # motor shaft
    for sg in (1, -1):
        for pts in (ring_r, cap_r, plate_r, carrier_r, brg_r, thr_r):
            poly(s, [(sg * x, y) for x, y in pts])
    s.rect(-7, 2, 14, P["sun_len"], dims=False)                # sun (z 2..16)
    s.vlines([-2.5, 2.5], 2, 16)
    for sg in (1, -1):
        cx = sg * a * math.cos(math.radians(30))
        s.rect(cx - 10, 6, 20, P["gear_w"], dims=False)        # planet outline (projected)
        s.vlines([cx - 9, cx + 9], 6, 16)                      # pitch circle
        s.vlines([cx - 2, cx + 2], 6, 16)                      # bore, bushing 3x4x10 pressed in
        s.vlines([cx - 1.5, cx + 1.5], 6, 16)
        s.rect(cx - 1.5, 6, 3, 15, dims=False)                 # steel pin
        s.rect(cx - 2.75, 16, 5.5, 0.4, dims=False)            # shim washer
    s.notes([
        ("0.01", "[5] Mat bich ra - bat canh tay robot", (8, 37.5)),
        ("0.02", "[7] Ong lot kim loai 30x34x10, ep vao vo tren [6]", (16, 27.5)),
        ("0.29", f"[7B] Vong chan doc truc {DIA}30.2/{DIA}36 x 0.5 (PTFE hoac dong)", (17, 22.25)),
        ("0.03", "[4] Vo duoi + Ring 48T / [6] Vo tren (duong chia z=16.5)", (31, 20)),
        ("0.04", "[5] Dia carrier", (20, 19)),
        ("0.05", f"[9] Chot thep {DIA}3 x 15, SL 3", (14.49, 18)),
        ("0.06", "[3] Planet 18T x3 (ep ong lot 3x4x10)", (20, 11)),
        ("0.07", "[2] Sun 12T tren truc motor", (5, 4)),
        ("0.08", "[1] Tam de motor", (30, 2.5)),
        ("0.09", f"Truc motor {DIA}5 dai 24 (net khuat)", (2.5, 22)),
        ("0.10", "Motor NEMA17 42.3 (tham chieu)", (21.15, -6)),
        ("0.20", "[10] Vong dem chinh ro 0.4 (ro doc 0.1)", (12.99, 16.2)),
        ("0.21", "[11] Ong lot 3x4x10 trong planet (net khuat)", (12.99 + 2, 14)),
        ("0.22", "Go dinh tam vo duoi/tren (khe 0.2)", (25.4, 17.5)),
        ("0.23", "Khe ~1 mm planet - tam de (xem ghi chu)", (20, 5.5)),
    ], 42, 46, 4.5)
    s.dim((-R, 0), (-R, 5), (-40, 0), "0.11")
    s.dim((-R, 0), (-R, 34), (-46, 0), "0.12")
    s.dim((-14.95, 0), (-14.95, 37.5), (-52, 0), "0.13")
    s.dim((-R, 0), (R, 0), (0, -16), "0.14", DIA)
    s.dim((R, 5), (R, 16.5), (40, 0), "0.24")
    s.dim((R, 16.5), (R, 34), (46, 0), "0.25")
    s.dim((R, 0), (R, 37.5), (52, 0), "0.26")
    text(s.g, [
        "GHI CHU MUC DO CHINH XAC CUA BAN VE LAP RAP [0]",
        "- Hinh chieu dung: mat cat theo truc, ve theo kich thuoc that cua cac part 3D (co ham, bac, go dinh tam,",
        "  khe ho). 2 planet o 210 / 330 deg duoc chieu len mat phang cat; planet 90 deg bi che nen khong ve.",
        f"- Hinh chieu bang: mat cat ngang giua planet, rang an khop pha 0 deg ca 3 planet (da kiem tra so hoc,",
        "  chong lan ~0.09 mm2 tren 3 cap, tuc khong co backlash - can moc 0.1 mm khi in FDM).",
        "- Chua the hien: ong lot [7]/[11] dang khoi dac, vit M3 (dai >= 30) + cay dai oc, chi tiet ren,",
        "  vat dem duoi planet, vat tu keo/dan.",
        "- Sai so ve: kich thuoc +-0.05 mm theo model 3D; dung sai FDM (hub 29.9, ham ong lot 33.9, lo planet 4.0) da bu san.",
        "- Cac [so.so] la ma finding: ghi lai de doi chieu. Ban nay chi de REVIEW, chua phai ban gia cong.",
    ], s.ox - 34, -62, 1.8)

def asm_top(s):
    s.circle(0, 0, P["od"], dim=False)
    s.circle(0, 0, 44, hidden=True, dim=False)
    s.gear(zr, internal=True)
    s.gear(zs)
    s.circle(0, 0, 5, dim=False)
    for ang in pin_ang:
        cx, cy = a * math.cos(math.radians(ang)), a * math.sin(math.radians(ang))
        s.gear(zp, cx, cy)
        s.circle(cx, cy, 3.0, dim=False)
        s.circle(cx, cy, 8.0, hidden=True, dim=False)
    for x, y in BOLTS:
        s.circle(x, y, 3.4, dim=False)
    s.notes([
        ("0.15", "Sun 12T (dau vao, quay theo motor)", (0, 7)),
        ("0.16", "Planet 18T x3, cach deu 120", (12.99 + 5, -7.5)),
        ("0.17", "Ring 48T co dinh trong vo", (23, 0)),
        ("0.18", "Ti so i = 1 + 48/12 = 5 : 1", (0, 0)),
        ("0.27", f"Chot thep {DIA}3 va ong lot {DIA}4 (net khuat)", (0, 19)),
        ("0.28", f"4x bu long M3 tren PCD {DIA}58 xuyen vo duoi + vo tren", (bp, 1.7)),
    ], 42, 36, 6)
    s.dim((0, 0), (0, a), (-30, 0), "0.19")

# ---------- 7-11. Hardware (mua san / chi tiet phu) ----------
def brg6806_top(s):
    s.circle(0, 0, 34)
    s.circle(0, 0, 30)
    s.notes([
        ("7.01", f"Ong lot kim loai 30x34x10 (dong thiet ke / oilite), {DIA}trong 30, {DIA}ngoai 34", (17, 0)),
        ("7.02", f"Truc ra carrier {DIA}29.9 quay ben trong (khe ~0.1, boi mo)", (0, -15)),
        ("7.03", f"Ep chat vao ham {DIA}33.9 cua vo tren [6]", (12, 12)),
    ], 42, 24, 6)
    s.dim((-17, 0), (17, 0), (0, -22), "7.04", DIA)

def brg6806_front(s, side=False):
    s.rect(-17, 0, 34, 10)
    s.vlines([-15, 15], 0, 10)
    if side:
        return
    s.dim((-17, 0), (17, 0), (0, -5), "7.05", DIA)
    s.dim((-17, 0), (-17, 10), (-24, 0), "7.06")
    s.dim((-15, 10), (15, 10), (0, 14), "7.07", DIA)

def thrust_top(s):
    s.circle(0, 0, 36)
    s.circle(0, 0, 30.2)
    s.notes([
        ("7B.01", f"Vong chan doc truc {DIA}30.2 / {DIA}36 x 0.5 (PTFE hoac dong), SL 1", (18, 0)),
        ("7B.02", "Nam giua vai carrier [5] va day ong lot [7] / mat vo tren [6]", (0, -16.5)),
    ], 42, 24, 6)
    s.dim((-18, 0), (18, 0), (0, -22), "7B.03", DIA)

def thrust_front(s, side=False):
    s.rect(-18, 0, 36, 0.5)
    s.vlines([-15.1, 15.1], 0, 0.5)
    if side:
        return
    s.dim((-18, 0), (18, 0), (0, -3), "7B.04", DIA)
    s.dim((18, 0), (18, 0.5), (22, 0), "7B.05")
    s.dim((-15.1, 0.5), (15.1, 0.5), (0, 4), "7B.06", DIA)

def pin_top(s):
    s.circle(0, 0, 3)
    s.notes([
        ("9.01", f"Chot thep {DIA}3 x 15 (h6, thep bong hoac inox), SL 3", (1.5, 0)),
        ("9.02", f"4.5 mm nam trong lo {DIA}2.9 cua carrier (ep chat, co the them keo)", (0, 1.5)),
    ], 24, 14, 5)
    s.dim((-1.5, 0), (1.5, 0), (0, -6), "9.03", DIA)

def pin_front(s, side=False):
    s.rect(-1.5, 0, 3, 15)
    if side:
        return
    s.dim((-1.5, 0), (1.5, 0), (0, -3), "9.04", DIA)
    s.dim((-1.5, 0), (-1.5, 15), (-8, 0), "9.05")
    s.dim((1.5, 10.5), (1.5, 15), (8, 0), "9.06")
    s.note("9.07", "Dau tren (4.5 mm) ep vao carrier, 0.5 mm la vong dem, phan con lai xuyen Planet", (1.5, 13), (14, 8))

def washer_top(s):
    s.circle(0, 0, 5.5)
    s.circle(0, 0, 3.2)
    s.notes([
        ("10.01", f"Vong dem chinh ro doc truc {DIA}3.2 / {DIA}5.5 x 0.4, SL 3 (+ du phong)", (2.75, 0)),
        ("10.02", "Nam giua Planet va dia carrier, de lai ro doc truc 0.1 mm", (0, 1.6)),
        ("10.03", "Xep 1-2 mieng hoac doi day 0.25 / 0.4 / 0.5 de chinh ro", (-1.9, -1.9)),
    ], 24, 14, 5)
    s.dim((-2.75, 0), (2.75, 0), (0, -6), "10.04", DIA)

def washer_front(s, side=False):
    s.rect(-2.75, 0, 5.5, 0.4)
    s.vlines([-1.6, 1.6], 0, 0.4)
    if side:
        return
    s.dim((-2.75, 0), (2.75, 0), (0, -3), "10.05", DIA)
    s.dim((2.75, 0), (2.75, 0.4), (7, 0), "10.06")

def bush_top(s):
    s.circle(0, 0, 4)
    s.circle(0, 0, 3)
    s.notes([
        ("11.01", f"Ong lot dong/oilite 3x4x10 (mua san), {DIA}trong 3, {DIA}ngoai 4, dai 10", (2, 0)),
        ("11.02", f"Ep suot lo {DIA}4 cua Planet [3], chot {DIA}3 quay ben trong", (0, 1.5)),
    ], 24, 14, 5)
    s.dim((-2, 0), (2, 0), (0, -6), "11.03", DIA)

def bush_front(s, side=False):
    s.rect(-2, 0, 4, 10)
    s.vlines([-1.5, 1.5], 0, 10)
    if side:
        return
    s.dim((-2, 0), (2, 0), (0, -3), "11.04", DIA)
    s.dim((-2, 0), (-2, 10), (-7, 0), "11.05")

# Columns left -> right follow the stack from the motor face up; assembly last.
part(1, "MotorPlate", "Tam de motor", plate_front, plate_top, lambda s: plate_front(s, True), col=0,
     extra=(("SecAA", "MAT CAT A-A (y = 15.5, qua tam lo bat motor)", plate_sec_aa, 100, -100, (66, -60)),
            ("SecBB", "MAT CAT B-B (y = 0, qua tam tam de)", plate_sec_bb, 100, -170, (66, -130))))
part(4, "HousingRing", "Vo duoi + Ring 48T", ring_front, ring_top, lambda s: ring_front(s, True), col=1)
part(2, "Sun", "Banh rang Sun 12T (lo D)", sun_front, sun_top, lambda s: sun_front(s, True), col=2)
part("2B", "SunRound", "Banh rang Sun 12T (lo tron, khong mat vat)", sun_round_front, sun_round_top,
     lambda s: sun_round_front(s, True), col=3)
part(3, "Planet", "Banh rang Planet 18T x3 (lo 4, ep ong lot)", planet_front, planet_top, lambda s: planet_front(s, True), col=4)
part(5, "Carrier", "Carrier + mat bich ra", carrier_front, carrier_top, lambda s: carrier_front(s, True), col=7)
part(6, "HousingCap", "Vo tren (nap, ong lot)", cap_front, cap_top, lambda s: cap_front(s, True), col=8)
part(0, "Assembly", "Lap rap (stack-up + an khop)", asm_front, asm_top, None,
     "Ma chu thich [phan.so] dung de ghi finding, vd: 4.03 doi ong lot", col=9)

# Dashed divider, then bought-in / auxiliary parts to its right.
DIV_X = 2000
hw = doc.addObject("App::DocumentObjectGroup", "GB_Hardware")
hw.Label = "Chi tiet phu"
ln = Draft.make_line(V(DIV_X, -70, 0), V(DIV_X, 190, 0))
ln.Label = "GB:divider"
hw.addObject(ln)
_style(ln, DrawStyle="Dashed", LineWidth=2, LineColor=(0.9, 0.2, 0.2))
text(hw, ["CHI TIET PHU / MUA SAN (ong lot, vong dem chinh ro, chot)"], DIV_X + 10, 185, 5)
part(7, "Bushing30", "Ong lot kim loai 30x34x10 (x1)", brg6806_front, brg6806_top, lambda s: brg6806_front(s, True), col=10.5)
part(9, "Pin", "Chot thep 3x15 (x3)", pin_front, pin_top, lambda s: pin_front(s, True), col=12.5)
part(10, "Washer", "Vong dem chinh ro doc truc 3.2x5.5x0.4 (x3)", washer_front, washer_top,
     lambda s: washer_front(s, True), col=13.5)
part(11, "Bushing", "Ong lot 3x4x10 (x3)", bush_front, bush_top, lambda s: bush_front(s, True), col=11.5)

# ---------- 12. NEMA 17 motor (symbolic) ----------
MW, ML, MC = 42.3, 40.0, 5.0
mh = MW / 2


def motor_top(s):
    poly(s, [(-mh + MC, -mh), (mh - MC, -mh), (mh, -mh + MC), (mh, mh - MC), (mh - MC, mh), (-mh + MC, mh),
             (-mh, mh - MC), (-mh, -mh + MC)])
    s.circle(0, 0, 22, hidden=True, dim=False)
    s.d_bore(5.0, 4.5)
    for sx in (-1, 1):
        for sy in (-1, 1):
            s.circle(sx * hp, sy * hp, 3.0, dim=False)
    s.notes([
        ("12.01", f"Than motor NEMA17 {MW} x {MW}, vat goc {MC} (tuong truong)", (mh, 0)),
        ("12.02", f"4x lo ren M3 sau 4.5, luoi 31 x 31", (hp, hp)),
        ("12.03", f"Go dinh tam {DIA}22 cao 2 (khop lo {DIA}23 cua tam de [1])", (11, 0)),
        ("12.04", f"Truc {DIA}5 co mat vat D (mat vat 4.5), dai 24", (0, 2.25)),
    ], 30, 24, 6)
    s.dim((-mh, -mh), (mh, -mh), (0, -mh - 6), "12.05")
    s.dim((-hp, -hp), (hp, -hp), (0, -mh - 12), "12.06")


def motor_front(s, side=False):
    s.rect(-mh, -ML, MW, ML)
    s.rect(-11, 0, 22, 2, dims=False)
    s.rect(-2.5, 0, 5, 24, dims=False)
    if side:
        return
    s.vlines([-hp, hp], -4.5, 0)
    s.notes([
        ("12.07", "Mat motor (z = 0): mat chuan lap tam de [1]", (mh, 0)),
        ("12.08", "Lo ren M3 sau 4.5 (net khuat)", (hp, -2.5)),
    ], 30, -10, 8)
    s.dim((-mh, -ML), (-mh, 0), (-28, 0), "12.09")
    s.dim((-2.5, 0), (-2.5, 24), (-9, 0), "12.10")
    s.dim((11, 0), (11, 2), (16, 0), "12.11")
    s.dim((-mh, -ML), (mh, -ML), (0, -ML - 6), "12.12")


part(12, "Motor", "Motor NEMA17 42x40 (tuong truong)", motor_front, motor_top, lambda s: motor_front(s, True),
     "Chi la khoi tuong truong de bo tri, khong co cuon day/ranh/day dien", col=15.5)
part("7B", "ThrustWasher", "Vong chan doc truc 30.2x36x0.5 (x1)", thrust_front, thrust_top,
     lambda s: thrust_front(s, True), col=16.5)

# ---------- B. Bien the BEARING (chi thuoc plantary_bearing_reducer, kich thuoc do tu model) ----------
BX = 3700
bg = doc.addObject("App::DocumentObjectGroup", "GB_BearingVariant")
bg.Label = "Bien the bearing"
bdiv = Draft.make_line(V(BX - 100, -70, 0), V(BX - 100, 190, 0))
bdiv.Label = "GB:divider"
bg.addObject(bdiv)
_style(bdiv, DrawStyle="Dashed", LineWidth=2, LineColor=(0.2, 0.4, 0.9))
text(bg, ["BIEN THE BEARING - chi co trong plantary_bearing_reducer", "Kich thuoc lay tu model bearing_6806 / bearing_683 / carrier / housing_cap / planet_bearing_1"],
     BX - 90, 185, 5)


def b6806_front(s, side=False):
    s.rect(-21, 0, 42, 7)
    if side:
        return
    s.dim((-21, 0), (21, 0), (0, -5), "B.01", DIA)
    s.dim((-21, 0), (-21, 7), (-16, 0), "B.02")
    s.note("B.03", "Vong bi 6806: OD 42 x day 7 (theo model)", (21, 7), (14, 14))


def b6806_top(s):
    s.circle(0, 0, 42)
    s.circle(0, 0, 30, dim=False)
    s.note("B.04", "Lo trong Ø30 (bearing 6806 tieu chuan)", (0, 0), (10, -12))


def b683_front(s, side=False):
    s.rect(-4, 0, 8, 4)
    if side:
        return
    s.dim((-4, 0), (4, 0), (0, -4), "B.05", DIA)
    s.dim((-4, 0), (-4, 4), (-7, 0), "B.06")


def b683_top(s):
    s.circle(0, 0, 8)
    s.circle(0, 0, 3, dim=False)
    s.note("B.07", "Bearing 683 OD Ø8 (theo model), lo Ø3 cho chot/truc", (0, 0), (8, -8))


def bcap_front(s, side=False):
    s.rect(-34, 0, 68, 14.5)
    if side:
        return
    s.dim((-34, 0), (34, 0), (0, -6), "B.08", DIA)
    s.dim((-34, 0), (-34, 14.5), (-14, 0), "B.09")
    s.note("B.10", "Vo tren ban bearing: cao 14.5 (oilite cao 17.5)", (34, 14.5), (14, 14))


def bcap_top(s):
    s.circle(0, 0, 68)
    s.circle(0, 0, 42, dim=False)
    s.note("B.11", "Goi bearing 6806 Ø42 (xem B.01)", (0, 0), (10, -12))


def bcarrier_front(s, side=False):
    s.rect(-22, 0, 44, 18)
    if side:
        return
    s.dim((-22, 0), (22, 0), (0, -6), "B.12", DIA)
    s.dim((-22, 0), (-22, 18), (-14, 0), "B.13")
    s.note("B.14", "Carrier ban bearing: cao 18 (oilite cao 21)", (22, 18), (14, 14))


def bcarrier_top(s):
    s.circle(0, 0, 44)
    s.circle(0, 0, 8, dim=False)
    s.note("B.15", "Lo trung tam Ø8 (ban truc chinh)", (0, 0), (10, -12))


def bplanet_front(s, side=False):
    ra = m * (zp + 2) / 2
    s.rect(-ra, 0, 2 * ra, 10)
    if side:
        return
    s.dim((-ra, 0), (ra, 0), (0, -5), "B.16", DIA)
    s.dim((-ra, 0), (-ra, 10), (-14, 0), "B.17")
    s.note("B.18", "Planet bearing: cao 10, co goi 683 o dinh (BearingTop)", (ra, 10), (12, 14))


def bplanet_top(s):
    s.gear(zp)
    s.circle(0, 0, 4.0, dim=False)
    s.note("B.19", "Lo Ø8 (goi 683 + chot Ø3 theo model planet_bearing_1)", (0, 0), (10, -12))


part("B1", "Bearing6806", "Vong bi 6806 (42 x 7, lo 30) (x1)", b6806_front, b6806_top,
     lambda s: b6806_front(s, True), col=18.5)
part("B2", "Bearing683", "Vong bi 683 (8 x 4) (x3)", b683_front, b683_top,
     lambda s: b683_front(s, True), col=19.5)
part("B3", "HousingCapBrg", "Vo tren - ban bearing (68 x 14.5)", bcap_front, bcap_top,
     lambda s: bcap_front(s, True), col=20.5)
part("B4", "CarrierBrg", "Carrier - ban bearing (44 x 18)", bcarrier_front, bcarrier_top,
     lambda s: bcarrier_front(s, True), col=21.5)
part("B5", "PlanetBrg", "Planet bearing 18T (x3)", bplanet_front, bplanet_top,
     lambda s: bplanet_front(s, True), col=22.5)

# ---------- Exploded view (vertical, 30 mm between layers) ----------
GAP = 30.0
BR = a * math.cos(math.radians(30))
ex = doc.addObject("App::DocumentObjectGroup", "GB_Exploded")
ex.Label = "Exploded view"
EXO = 3500
text(ex, ["[E] EXPLODED VIEW - HOP SO PLANETARY 5:1 + NEMA17", "Phan ra theo truc doc, moi lop cach nhau 30 mm"],
     EXO - 90, 385, 8)
es_layers = []


def layer(k, label, col):
    s = Sk(f"E_L{k}", f"E.{k + 1:02d} {label}", EXO, 0, ex)
    s.fs = 3.0
    _style(s.s, LineColor=col, LineWidth=4, PointColor=col)
    es_layers.append(s)
    return s


def mirror(s, pts, off):
    for sg in (1, -1):
        poly(s, [(sg * x, y + off) for x, y in pts])


ring_e = [(23, 5), (R, 5), (R, 16.5), (25.3, 16.5), (25.3, 18.5), (23.5, 18.5), (23.5, 16.5), (23, 16.5)]
cap_e = [(R, 16.5), (25.5, 16.5), (25.5, 18.7), (23.5, 18.7), (23.5, 22.5), (16.95, 22.5), (16.95, 32.5),
         (16, 32.5), (16, 34), (R, 34)]
plate_e = [(11.5, 0), (R, 0), (R, 5), (11.5, 5)]
carrier_e = [(3, 16.5), (22, 16.5), (22, 21.5), (16.5, 21.5), (16.5, 22), (14.95, 22), (14.95, 37.5), (3, 37.5)]
brg6806_e = [(15, 22.5), (17, 22.5), (17, 32.5), (15, 32.5)]
thr_e = [(15.1, 22), (18, 22), (18, 22.5), (15.1, 22.5)]
C_STEEL = (0.35, 0.35, 0.4)

s = layer(0, "Motor", (0.15, 0.15, 0.2))
s.rect(-mh, -ML, MW, ML, dims=False)
s.rect(-11, 0, 22, 2, dims=False)
s.rect(-2.5, 0, 5, 24, dims=False)
s.note("E.01", f"[12] Motor NEMA17 42x40, truc {DIA}5 dai 24", (mh, -20), (70, -20))
s = layer(1, "Tam de motor", (0.8, 0.65, 0.0))
mirror(s, plate_e, 1 * GAP)
s = layer(2, "Vo duoi + Ring", (0.1, 0.4, 0.9))
mirror(s, ring_e, 2 * GAP)
s = layer(3, "Sun", (0.95, 0.45, 0.0))
o = 3 * GAP
s.rect(-7, 2 + o, 14, P["sun_len"], dims=False)
s.vlines([-2.5, 2.5], 2 + o, 16 + o)
s = layer(4, "Planet x3", (0.1, 0.65, 0.2))
o = 4 * GAP
for sg in (1, -1):
    cx = sg * BR
    s.rect(cx - 10, 6 + o, 20, P["gear_w"], dims=False)
    s.vlines([cx - 9, cx + 9], 6 + o, 16 + o)
    s.vlines([cx - 2, cx + 2], 6 + o, 16 + o)
s = layer(5, "Ong lot 3x4x10", (0.8, 0.6, 0.1))
for sg in (1, -1):
    cx = sg * BR
    s.rect(cx - 2, 6 + 5 * GAP, 4, 10, dims=False)
    s.vlines([cx - 1.5, cx + 1.5], 6 + 5 * GAP, 16 + 5 * GAP)
s = layer(6, "Vong dem", (0.7, 0.4, 0.1))
for sg in (1, -1):
    s.rect(sg * BR - 2.75, 16 + 6 * GAP, 5.5, 0.4, dims=False)
s = layer(7, "Carrier + chot", (0.85, 0.1, 0.1))
mirror(s, carrier_e, 7 * GAP)
for sg in (1, -1):
    s.rect(sg * BR - 1.5, 6 + 7 * GAP, 3, 15, dims=False)
s = layer(8, "Vong chan", (0.7, 0.4, 0.1))
mirror(s, thr_e, 8 * GAP)
s = layer(9, "Ong lot kim loai", (0.8, 0.6, 0.1))
mirror(s, brg6806_e, 9 * GAP)
s = layer(10, "Vo tren", (0.0, 0.6, 0.8))
mirror(s, cap_e, 10 * GAP)

# Right-hand labels: one per layer, all aligned in a column
labels = [
    ("E.02", "[1] Tam de motor", (R, 2.5 + 1 * GAP), 1 * GAP + 2.5),
    ("E.03", "[4] Vo duoi + Ring 48T", (R, 10 + 2 * GAP), 2 * GAP + 10),
    ("E.04", "[2]/[2B] Sun 12T", (7, 9 + 3 * GAP), 3 * GAP + 9),
    ("E.05", "[3] Planet 18T x3", (BR + 10, 8 + 4 * GAP), 4 * GAP + 8),
    ("E.06", "[11] Ong lot 3x4x10 x3 (ep vao planet)", (BR + 2, 11 + 5 * GAP), 5 * GAP + 11),
    ("E.07", "[10] Vong dem chinh ro 0.4 x3", (BR + 2.75, 16.2 + 6 * GAP), 6 * GAP + 16.2),
    ("E.08", f"[5] Carrier + [9] 3 chot {DIA}3x15", (22, 19 + 7 * GAP), 7 * GAP + 19),
    ("E.09", f"[7B] Vong chan doc truc {DIA}30.2/{DIA}36 x 0.5", (17, 22.25 + 8 * GAP), 8 * GAP + 22.25),
    ("E.10", "[7] Ong lot kim loai 30x34x10", (16, 27.5 + 9 * GAP), 9 * GAP + 27.5),
    ("E.11", "[6] Vo tren + 4 bu long M3 dai >= 30 (khong ve)", (R, 26 + 10 * GAP), 10 * GAP + 26),
]
for (ref, txt, tg, yy), s in zip(labels, es_layers[1:]):
    s.note(ref, txt, tg, (70, yy))

for k in range(10):
    es_layers[k].dim((-60, k * GAP), (-60, (k + 1) * GAP), (-68, 0), f"E.{12 + k}")
es_layers[0].dim((-48, -ML), (-48, 10 * GAP + 34), (-100, 0), "E.22")

# Axes: main explode axis plus one dashed axis through each planet/pin
ax = doc.addObject("App::DocumentObjectGroup", "GB_ExAxes")
ax.Label = "Exploded axes"
ex.addObject(ax)
for xx in (0, BR, -BR):
    l = Draft.make_line(V(EXO + xx, -48, 0), V(EXO + xx, 10 * GAP + 44, 0))
    l.Label = "GB:axis"
    ax.addObject(l)
    _style(l, DrawStyle="Dashdot", LineWidth=1.5, LineColor=(0.9, 0.2, 0.2))
# Dotted guide of each layer's base, to show how far it moved
for k in range(1, 11):
    l = Draft.make_line(V(EXO - 75, k * GAP, 0), V(EXO + 75, k * GAP, 0))
    l.Label = "GB:guide"
    ax.addObject(l)
    _style(l, DrawStyle="Dotted", LineWidth=1, LineColor=(0.7, 0.7, 0.7))

text(ex, [
    "GHI CHU EXPLODED VIEW",
    "- Moi lop mot mau rieng; ma E.01..E.11 tu duoi len (E.01 = motor). Net dut do = truc.",
    "- Mat cat theo truc, x/y giu nguyen nhu khi lap rap; chi dich theo z: lop k dich k x 30 mm.",
    "- E.12..E.21 = khoang dich 30 mm giua cac mat chuan; E.22 = tong chieu cao.",
    "- Khe thuc giua cac chi tiet con phu thuoc be day tung part.",
    "- 2 planet 210/330 deg duoc chieu len mat cat; planet 90 deg bi che.",
    "- Chua ve: vit M3 + cay dai oc, ong lot dong [11], 4 vit bat motor.",
    "- Body 3D tuong ung: exploded_3d.FCStd.",
], EXO - 90, -68, 3.0)
for s in es_layers:
    s.done()

doc.recompute()
bad = [(o.Label, o.solve()) for o in doc.Objects if o.Name.startswith("GB_") and o.TypeId.startswith("Sketcher")]
bad = [b for b in bad if b[1] != 0]
errs = [o.Label for o in doc.Objects if o.Label.startswith("GB:") and "Invalid" in o.State]
print("SKETCHES", len([o for o in doc.Objects if o.Name.startswith("GB_") and o.TypeId.startswith("Sketcher")]))
print("ANNOTATIONS", len([o for o in doc.Objects if o.Label.startswith("GB:")]))
print("PROBLEMS", bad, errs)
try:
    import FreeCADGui as Gui
    v = Gui.getDocument(doc.Name).activeView()
    v.viewTop()
    v.fitAll()
except Exception as e:
    print("VIEW", e)
