"""Shared 2D drawing helpers (sketch builder, part layout, tubes/pins).  Call init(doc) first."""
import math
import FreeCAD as App
import Part
import Sketcher
import Draft
from fcgear import fcgear, involute
from common_calib import *
from gear_profile import gear_geometry

DIA = "\u00d8"
V = App.Vector
doc = None


def init(d):
    global doc
    doc = d
    App.setActiveDocument(d.Name)


def finish(d, out):
    d.recompute()
    sk = [o for o in d.Objects if o.Name.startswith("GB_") and o.TypeId.startswith("Sketcher")]
    bad = [(o.Label, o.solve()) for o in sk]
    bad = [b for b in bad if b[1] != 0]
    errs = [o.Label for o in d.Objects if o.Label.startswith("GB:") and "Invalid" in o.State]
    print("SKETCHES", len(sk))
    print("ANNOTATIONS", len([o for o in d.Objects if o.Label.startswith("GB:")]))
    print("PROBLEMS", bad, errs)
    d.saveAs(out)
    print("SAVED", out, len(d.Objects))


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
    out = []
    for g in gear_geometry(m, z, P["pa"], internal, CLEARANCE_TOOTH_WIDTH, CLEARANCE_TOOTH_HEIGHT):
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
        return d

    def note(self, ref, txt, target, pos):
        sign = -1 if pos[0] > target[0] else 1
        lb = Draft.make_label(target_point=self._a(target), placement=self._a(pos), label_type="Custom",
                              custom_text=f"{ref}  {txt}", direction="Horizontal", distance=2 * sign * self.fs)
        lb.Label = "GB:note " + ref
        self.g.addObject(lb)
        _style(lb, FontSize=1.6 * self.fs, ArrowSizeStart=0.5 * self.fs, ArrowTypeStart="Dot")
        return lb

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

    def lug_key(self, ang, grow=0.0, hidden=True):
        """Anti-slide key outline: lug-rim arc + body-circle arc + flat chord (see lug_key_profile)."""
        g = lug_key_profile(ang, grow)
        (cx, cy), la, ba = g["lug_c"], g["lug_arc"], g["body_arc"]
        i = self.s.addGeometry(Part.ArcOfCircle(Part.Circle(V(cx, cy, 0), V(0, 0, 1), g["lug_r"]), la[0], la[1]), hidden)
        j = self.s.addGeometry(Part.ArcOfCircle(Part.Circle(V(0, 0, 0), V(0, 0, 1), g["body_r"]), ba[0], ba[1]), hidden)
        k = self.line(*g["p_in"], *g["p_out"], hidden)
        self.c += [Sketcher.Constraint("Coincident", i, 2, j, 2), Sketcher.Constraint("Coincident", j, 1, k, 1),
                   Sketcher.Constraint("Coincident", k, 2, i, 1)]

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

    def lug_outline(self, body_r, lug_d=None, scr_r=None, n=4):
        """Round body of radius body_r with n round lugs (diameter lug_d) at radius scr_r, as trimmed arcs."""
        lug_d = LUG_D if lug_d is None else lug_d
        scr_r = SCR_R if scr_r is None else scr_r
        lr = lug_d / 2
        th = math.acos((body_r ** 2 + scr_r ** 2 - lr ** 2) / (2 * body_r * scr_r))
        be = math.atan2(body_r * math.sin(th), body_r * math.cos(th) - scr_r)
        step = 2 * math.pi / n
        for k in range(n):
            phi = k * step
            self.s.addGeometry(Part.ArcOfCircle(Part.Circle(V(), V(0, 0, 1), body_r), phi + th, phi + step - th), False)
            lug = Part.ArcOfCircle(Part.Circle(V(scr_r, 0, 0), V(0, 0, 1), lr), -be, be)
            lug.rotate(App.Placement(V(), App.Rotation(V(0, 0, 1), math.degrees(phi))))
            self.s.addGeometry(lug, False)

    def done(self):
        if self.c:
            self.s.addConstraint(self.c)


GRID_COLS = 4
COL_PITCH = 200
ROW_PITCH = 420
_slot = [0]


def part(idx, key, title, front, top, side, info="", col=None, extra=()):
    """Parts are placed on a grid in call order: GRID_COLS per row, rows going down."""
    g = doc.addObject("App::DocumentObjectGroup", f"GB_{idx}_{key}")
    g.Label = f"{idx} {title}"
    ox = (_slot[0] % GRID_COLS) * COL_PITCH
    oy = -(_slot[0] // GRID_COLS) * ROW_PITCH
    _slot[0] += 1
    text(g, [f"[{idx}] {title.upper()}"] + ([info] if info else []), ox - 34, oy + 165, 4)
    views = (("Front", "FRONT - hinh chieu dung", front, 0, 0, (-34, -45)),
             ("Top", "TOP - hinh chieu bang", top, 0, 110, (-34, 152)),
             ("Side", "SIDE - hinh chieu canh", side, 100, 0, (66, -45))) + tuple(extra)
    for view, vt, fn, dx, dy, tp in views:
        if fn:
            sk = Sk(f"{idx}_{key}_{view}", f"{idx} {title} - {view}", ox + dx, oy + dy, g)
            fn(sk)
            sk.done()
            text(g, vt, ox + tp[0], oy + tp[1], 2.2)


def _poly(s, pts, closed=False):
    for k in range(len(pts) - (0 if closed else 1)):
        p, q = pts[k], pts[(k + 1) % len(pts)]
        s.line(p[0], p[1], q[0], q[1], False)


def poly(s, pts):
    _poly(s, pts, True)


def mirror(s, pts, off):
    for sg in (1, -1):
        poly(s, [(sg * x, y + off) for x, y in pts])


def screw_rects(s, dz=0.0):
    for sg in (1, -1):
        c = sg * SCR_R
        s.rect(c - 1.5, SCR_Z + dz, 3, HEAD_Z - SCR_Z, dims=False)
        s.rect(c - CAP_SCREW_HEAD_D / 2, HEAD_Z + dz, CAP_SCREW_HEAD_D, CAP_SCREW_HEAD_H, dims=False)


# ---------- hardware helpers ----------
def tube_front(tag):
    def f(s, od, idm, h, ref):
        s.rect(-od / 2, 0, od, h)
        s.vlines([-idm / 2, idm / 2], 0, h)
        s.dim((-od / 2, 0), (od / 2, 0), (0, -4), f"{ref}.2", DIA)
        s.dim((-od / 2, 0), (-od / 2, h), (-od / 2 - 6, 0), f"{ref}.3")
        s.dim((-idm / 2, h), (idm / 2, h), (0, h + 4), f"{ref}.4", DIA)
    return f


def tube_part(idx, key, title, od, idm, h, qty, text_top, col):
    ref = str(idx)

    def top(s):
        s.circle(0, 0, od)
        s.circle(0, 0, idm)
        s.notes([(f"{ref}.1", f"{text_top} {DIA}{od:g}/{DIA}{idm:g} x {h:g}, SL {qty}", (od / 2, 0))], od / 2 + 14, 10, 6)
        s.dim((-od / 2, 0), (od / 2, 0), (0, -od / 2 - 5), f"{ref}.5", DIA)

    def front(s, side=False):
        if side:
            s.rect(-od / 2, 0, od, h)
            s.vlines([-idm / 2, idm / 2], 0, h)
        else:
            tube_front(None)(s, od, idm, h, ref)

    part(idx, key, title, front, top, lambda s: front(s, True), col=col)


def pin_part(idx, key, title, d, qty, col, hole_d, note):
    ref = str(idx)

    def top(s):
        s.circle(0, 0, d)
        s.notes([(f"{ref}.1", f"{note}", (d / 2, 0))], 24, 14, 5)

    def front(s, side=False):
        s.rect(-d / 2, 0, d, PIN_L)
        if side:
            return
        s.dim((-d / 2, 0), (d / 2, 0), (0, -3), f"{ref}.2", DIA)
        s.dim((-d / 2, 0), (-d / 2, PIN_L), (-d / 2 - 6, 0), f"{ref}.3")
        s.dim((d / 2, PIN_L - PIN_INSERT_DEPTH), (d / 2, PIN_L), (d / 2 + 6, 0), f"{ref}.4")

    part(idx, key, title, front, top, lambda s: front(s, True), col=col)


