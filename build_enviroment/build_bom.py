"""Builds BOM.pdf: a bill-of-materials page, an overview page (both variants, assembled + exploded), then ONE PAGE PER PART (2D drawing + image of the 3D body).

    python build_enviroment\\build_bom.py                       # uses the current .FCStd files
    python build_enviroment\\build_bom.py --rebuild             # runs build_all.py first

Needs FreeCAD (GUI) because the 3D image is a real viewport screenshot.  If FreeCAD is already running with the
FreeCADMCP RPC server (port 9875) the work happens in that window, otherwise FreeCAD is started and closes by itself.
Environment: FREECAD_EXE, FREECAD_RPC.   Output: <project>\\BOM.pdf, log: build_enviroment\\bom.log.
Part list / part type / quantity: edit the PARTS table below.
"""
import os
import subprocess
import sys
import threading
import time
import traceback

HERE = os.path.dirname(os.path.abspath(globals().get("__file__", "build_enviroment/build_bom.py")))
ROOT = os.path.dirname(HERE)
OUT_PDF = os.path.join(ROOT, "BOM.pdf")
LOG = os.path.join(HERE, "bom.log")


def _prog(done, total, msg):
    """Append a progress line to bom.log; the launcher prints it live."""
    with open(LOG, "a", encoding="utf-8") as f:
        f.write("[%3d%%] %s\n" % (100 * done / total, msg))

# (id, 2D group in sketch file, 3D file, name, qty, type, variant)
COMMON_2D = "common/common_2d_sketch.FCStd"
OILITE_2D = "plantary_oilite_reducer/oilite_2d_sketch.FCStd"
BEARING_2D = "plantary_bearing_reducer/bearing_2d_sketch.FCStd"
sys.path[:0] = [os.path.join(ROOT, "common"), os.path.join(ROOT, "plantary_bearing_reducer")]
from common_calib import PIN_L
from bearing_calib import BRG_SLEEVE_H
PRINT, BUY = "In 3D (PLA/PETG)", "Mua sẵn"
PARTS = [
    ("1", COMMON_2D, "GB_1_MotorPlate", "common/motor_plate.FCStd", "Tấm đế motor", 1, PRINT, "Chung"),
    ("1W", COMMON_2D, "GB_1W_PlateWasher", "common/plate_washer.FCStd", "Vòng đệm tấm đế", 1, PRINT, "Chung"),
    ("2", COMMON_2D, "GB_2_Sun", "common/sun_16T.FCStd", "Bánh răng Sun 16T", 1, PRINT, "Chung"),
    ("3", COMMON_2D, "GB_3_Planet", "common/planet_20T.FCStd", "Bánh răng Planet 20T", 3, PRINT, "Chung"),
    ("4", COMMON_2D, "GB_4_HousingRing", "common/ring_56T.FCStd", "Vành răng Ring 56T", 1, PRINT, "Chung"),
    ("5", COMMON_2D, "GB_5_Carrier", "common/carrier.FCStd", "Carrier (giá hành tinh)", 1, PRINT, "Chung"),
    ("6", COMMON_2D, "GB_6_HousingCap", "common/housing_cap.FCStd", "Nắp", 1, PRINT, "Chung"),
    ("6W", COMMON_2D, "GB_6W_CapWasher", "common/cap_washer.FCStd", "Vòng đệm nắp", 1, PRINT, "Chung"),
    ("12", COMMON_2D, "GB_12_Motor", "common/nema17_motor.FCStd", "Motor NEMA17 42x40", 1, BUY, "Chung"),
    ("13", COMMON_2D, "GB_13_NutM3", "common/nut_m3.FCStd", "Đai ốc M3 (đáy tấm đế)", 4, BUY, "Chung"),
    ("14", COMMON_2D, "GB_14_RingKey", "common/ring_key.FCStd", "Chốt chống xoay ring", 1, PRINT, "Chung"),
    ("15", COMMON_2D, "GB_15_ShaftKey", "common/shaft_flat_key.FCStd", "Chốt mặt vát (tùy chọn, motor trục vát)", 2, PRINT, "Chung"),
    ("7", OILITE_2D, "GB_7_Bushing40", "plantary_oilite_reducer/bushing_40x44x12.FCStd", "Ống lót đồng 40x44x12", 1, BUY, "Oilite"),
    ("7S", OILITE_2D, "GB_7S_Sleeve60", "plantary_oilite_reducer/sleeve_60x44x12.FCStd", "Ống lót nhựa 60/44x12", 1, PRINT, "Oilite"),
    ("9", OILITE_2D, "GB_9_Pin6", f"plantary_oilite_reducer/pin_6x{PIN_L:g}.FCStd", f"Chốt thép Ø6x{PIN_L:g}", 3, BUY, "Oilite"),
    ("11", OILITE_2D, "GB_11_PlanetBushing", "plantary_oilite_reducer/bushing_8x6x10.FCStd", "Ống lót đồng planet 8x6x10", 3, BUY, "Oilite"),
    ("B1", BEARING_2D, "GB_B1_Bearing6908", "plantary_bearing_reducer/bearing_6908.FCStd", "Vòng bi 6908 (40x60x12)", 1, BUY, "Bearing"),
    ("B2", BEARING_2D, "GB_B2_Bearing693", "plantary_bearing_reducer/bearing_693.FCStd", "Vòng bi 693 (3x8x4)", 6, BUY, "Bearing"),
    ("B3", BEARING_2D, "GB_B3_Spacer", "plantary_bearing_reducer/spacer_5x3x2.FCStd", "Ống cách giữa 2 bi 693", 3, PRINT, "Bearing"),
    ("B4", BEARING_2D, "GB_B4_Pin3", f"plantary_bearing_reducer/pin_3x{PIN_L:g}.FCStd", f"Chốt thép Ø3x{PIN_L:g}", 3, BUY, "Bearing"),
    ("B5", BEARING_2D, "GB_B5_PinSleeve", f"plantary_bearing_reducer/pin_sleeve_3x6x{BRG_SLEEVE_H:g}.FCStd", f"Ống lót chốt 3/6x{BRG_SLEEVE_H:g}", 3, PRINT, "Bearing"),
]
OVERVIEW = [("oilite", "plantary_oilite_reducer/assembly_oilite.FCStd", "plantary_oilite_reducer/exploded_3d.FCStd"),
            ("bearing", "plantary_bearing_reducer/assembly_bearing.FCStd", "plantary_bearing_reducer/exploded_3d.FCStd")]
OVERVIEW_TITLES = [("oilite", "Oilite (ống lót đồng)"), ("bearing", "Bearing (vòng bi)")]
EXTRA_BOM = [("—", "Bulong M3 x35 (nắp → tấm đế, xuyên suốt)", 4, BUY, "Chung"),
             ("—", "Vít M3 x8 đầu trụ (tấm đế → motor)", 4, BUY, "Chung")]


try:
    import FreeCAD as App
    IN_FREECAD = True
except ImportError:
    IN_FREECAD = False


# ------------------------------------------------------------------ inside FreeCAD
def _open(path):
    path = os.path.normpath(path)
    for d in App.listDocuments().values():
        if os.path.normpath(d.FileName) == path:
            return d, False
    return App.openDocument(path), True


def _view(gdoc):
    import FreeCADGui as Gui
    for _ in range(40):
        v = gdoc.ActiveView
        if v is not None:
            return v
        Gui.updateGui()
        time.sleep(0.25)
    raise RuntimeError("no 3D view for " + gdoc.Document.Name)


def _shot(doc, png):
    """Isometric screenshot of the Body only; object visibility is restored afterwards."""
    import FreeCADGui as Gui
    App.setActiveDocument(doc.Name)
    gdoc = Gui.getDocument(doc.Name)
    Gui.ActiveDocument = gdoc
    body = next((o for o in doc.Objects if o.TypeId == "PartDesign::Body"), None)
    if body is None:
        body = [o for o in doc.Objects if hasattr(o, "Shape") and not o.InList][-1]
    old = {}
    for o in doc.Objects:
        vo = getattr(o, "ViewObject", None)
        if vo is not None and hasattr(vo, "Visibility"):
            old[o.Name] = vo.Visibility
            if o.TypeId.startswith(('Sketcher', 'App::Line', 'App::Plane', 'App::Origin', 'App::Point')):
                vo.Visibility = False
    old_col = body.ViewObject.ShapeColor
    body.ViewObject.ShapeColor = (0.62, 0.72, 0.86)
    view = _view(gdoc)
    view.viewIsometric()
    view.fitAll()
    Gui.updateGui()
    view.saveImage(png, 1600, 1200, "White")
    for n, v in old.items():
        doc.getObject(n).ViewObject.Visibility = v
    body.ViewObject.ShapeColor = old_col
    return body.Shape


def _crop(png):
    import matplotlib.image as mi
    import numpy as np
    im = mi.imread(png)
    mask = (im[..., :3] < 0.97).any(axis=2)
    ys, xs = np.where(mask)
    if len(xs) == 0:
        return im
    pad = 25
    return im[max(ys.min() - pad, 0):ys.max() + pad, max(xs.min() - pad, 0):xs.max() + pad]


def _fs(vo, default):
    try:
        return float(vo.FontSize)
    except Exception:
        return default


def _collect_2d(group):
    """Everything drawn for one part, in sheet coordinates: geometry segments, dimensions, texts, leaders."""
    import numpy as np
    solid, hidden, dims, texts, leaders = [], [], [], [], []
    for o in group.Group:
        if o.TypeId.startswith("Sketcher"):
            pl = o.Placement
            for i, g in enumerate(o.Geometry):
                try:
                    pts = g.toShape().discretize(Deflection=0.03)
                except Exception:
                    continue
                p = np.array([(q.x + pl.Base.x, q.y + pl.Base.y) for q in (pl.Rotation.multVec(v) for v in pts)])
                (hidden if o.getConstruction(i) else solid).append(p)
        elif o.Label.startswith("GB:dim"):
            vo = o.ViewObject
            dims.append((np.array(o.Start[:2]), np.array(o.End[:2]), np.array(o.Dimline[:2]),
                         getattr(vo, "Override", "") or "$dim", _fs(vo, 1.4)))
        elif o.Label.startswith("GB:note"):
            txt = list(o.CustomText) if o.CustomText else list(o.Text)
            leaders.append((np.array(o.TargetPoint[:2]), np.array(o.Placement.Base[:2]), " ".join(txt), _fs(o.ViewObject, 1.6)))
        elif o.Label.startswith("GB:text"):
            texts.append((np.array(o.Placement.Base[:2]), list(o.Text), _fs(o.ViewObject, 1.6)))
    return solid, hidden, dims, texts, leaders


def _extent(data):
    solid, hidden, dims, texts, leaders = data
    pts = [p for s in solid + hidden for p in s]
    ext = [(float(x), float(y)) for x, y in pts]
    for s, e, d, t, f in dims:
        ext += [tuple(s), tuple(e), tuple(d)]
    for tp, pos, t, f in leaders:
        ext += [tuple(tp), tuple(pos), (pos[0] + (0.62 * f * len(t) if pos[0] >= tp[0] else -0.62 * f * len(t)), pos[1])]
    for pos, lines, f in texts:
        ext += [tuple(pos), (pos[0] + 0.62 * f * max(len(l) for l in lines), pos[1] - 1.25 * f * len(lines))]
    xs, ys = zip(*ext)
    m = 6
    return min(xs) - m, max(xs) + m, min(ys) - m, max(ys) + m


def _page_2d(ax, data, box, W, H):
    import numpy as np
    from matplotlib.collections import LineCollection
    solid, hidden, dims, texts, leaders = data
    x0, x1, y0, y1 = box
    k = min(W / (x1 - x0), H / (y1 - y0))          # points per mm
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    ax.set_xlim(cx - W / k / 2, cx + W / k / 2)
    ax.set_ylim(cy - H / k / 2, cy + H / k / 2)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.add_collection(LineCollection(hidden, colors="#3b78b8", linewidths=0.45, linestyles=(0, (4, 2.5))))
    ax.add_collection(LineCollection(solid, colors="#111111", linewidths=0.8))
    arrow = dict(arrowstyle="<|-|>,head_length=0.35,head_width=0.12", color="#b00020", lw=0.45, shrinkA=0, shrinkB=0)
    for s, e, d, t, f in dims:
        v = e - s
        L = float(np.hypot(*v))
        if L < 1e-9:
            continue
        u = v / L
        n = np.array([-u[1], u[0]])
        off = float((d - s) @ n)
        p1, p2 = s + n * off, e + n * off
        ext_ = n * (1.0 if off >= 0 else -1.0)
        for a, b in ((s, p1), (e, p2)):
            ax.plot([a[0] + ext_[0] * 0.5 * (1 if abs(off) > 0.5 else 0), b[0] + ext_[0]],
                    [a[1] + ext_[1] * 0.5 * (1 if abs(off) > 0.5 else 0), b[1] + ext_[1]], color="#b00020", lw=0.3)
        ax.annotate("", xy=p1, xytext=p2, arrowprops=arrow)
        ang = float(np.degrees(np.arctan2(u[1], u[0])))
        if ang > 90 or ang <= -90:
            ang += 180
        ax.text((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2, t.replace("$dim", "%.1f" % L), color="#b00020", fontsize=f * k,
                rotation=ang, rotation_mode="anchor", ha="center", va="bottom")
    for tp, pos, t, f in leaders:
        ax.plot([tp[0], pos[0]], [tp[1], pos[1]], color="#555555", lw=0.3)
        ax.plot(tp[0], tp[1], "o", color="#555555", ms=1.2)
        right = pos[0] >= tp[0]
        ax.text(pos[0] + (0.8 if right else -0.8), pos[1], t, fontsize=f * k, color="#1b1b1b",
                ha="left" if right else "right", va="center")
    for pos, lines, f in texts:
        for i, l in enumerate(lines):
            ax.text(pos[0], pos[1] - i * 1.25 * f, l, fontsize=f * k, ha="left", va="baseline", color="#000000")


def _close_unmodified(prefix=""):
    """Documents loaded earlier only as assembly links have no 3D view; close them so they reopen fresh (unsaved ones are kept)."""
    for d in list(App.listDocuments().values()):
        if d.Name.startswith(prefix) and d.FileName and not d.Restoring and not any('Touched' in o.State for o in d.Objects):
            try:
                App.closeDocument(d.Name)
            except Exception:
                pass


def _overview_shots(tmp):
    """{variant: [assembled.png (+ exploded.png)]}.  Assembled comes from the native assembly_<variant>.FCStd;
    exploded from the assembly's native Exploded View, applied only for the screenshot."""
    import FreeCADGui as Gui
    out = {}
    keep = []                                    # assembly docs stay open so their shared linked docs stay loaded
    for _v, asm_rel, _e in OVERVIEW:             # external links are not always auto-loaded: open every part file explicitly
        d0, op0 = _open(os.path.join(ROOT, asm_rel))
        for dd in (os.path.dirname(os.path.join(ROOT, asm_rel)), os.path.join(ROOT, "common")):
            for fn in sorted(os.listdir(dd)):
                if fn.endswith(".FCStd") and not any(s in fn for s in ("2d_sketch", "exploded", "assembly")):
                    _open(os.path.join(dd, fn))
        d0.recompute()
        for _ in range(10):
            Gui.updateGui()
            time.sleep(0.3)
        keep.append(d0.Name)
    for var, asm_rel, exp_rel in OVERVIEW:
        files = []
        doc, opened = _open(os.path.join(ROOT, asm_rel))
        App.setActiveDocument(doc.Name)
        gdoc = Gui.getDocument(doc.Name)
        Gui.ActiveDocument = gdoc
        view = _view(gdoc)
        for o in doc.Objects:
            vo = getattr(o, "ViewObject", None)
            if vo is None:
                continue
            if o.TypeId in ("App::Origin", "App::Line", "App::Plane", "App::Point"):
                vo.Visibility = False
            elif o.TypeId == "App::Link":
                vo.Visibility = True
        for _ in range(40):                      # external links resolve lazily; wait until all loaded
            doc.recompute()
            Gui.updateGui()
            if all(o.LinkedObject is not None for o in doc.Objects if o.TypeId == "App::Link"):
                break
            time.sleep(0.5)
        time.sleep(1.5)
        view.viewIsometric()
        view.fitAll()
        Gui.updateGui()
        png = os.path.join(tmp, "ov_%s_asm.png" % var)
        view.saveImage(png, 1600, 1200, "White")
        time.sleep(0.5)
        files.append(png)
        if True:                                 # native Exploded View of the assembly, applied only for the screenshot
            ev = next(o for o in doc.Objects if hasattr(getattr(o, "Proxy", None), "saveAssemblyAndExplode"))
            ev.Proxy.saveAssemblyAndExplode(ev)
            Gui.updateGui()
            time.sleep(1.5)
            view.viewIsometric()
            view.fitAll()
            Gui.updateGui()
            png = os.path.join(tmp, "ov_%s_exp.png" % var)
            view.saveImage(png, 1600, 1600, "White")
            time.sleep(0.5)
            files.append(png)
            ev.Proxy.restoreAssembly(ev)
            doc.recompute()
        out[var] = files
    return out


def _overview_page(fig, shots, page, total):
    fig.text(0.03, 0.965, "Hình tổng thể – 2 biến thể", fontsize=22, weight="bold", va="center")
    fig.text(0.97, 0.965, "Trang %d/%d" % (page, total), fontsize=10, ha="right", va="center", color="#444")
    fig.add_artist(__import__("matplotlib.lines", fromlist=["Line2D"]).Line2D([0.03, 0.97], [0.94, 0.94], color="k", lw=1.2))
    rows = len(next(iter(shots.values())))
    h = 0.82 / rows
    for c, (var, title) in enumerate(OVERVIEW_TITLES):
        for r, (tag, png) in enumerate(zip(("Đã ráp", "Bung"), shots[var])):
            ax = fig.add_axes([0.03 + c * 0.485, 0.94 - (r + 1) * h + 0.02, 0.46, h - 0.06])
            ax.imshow(_crop(png))
            ax.axis("off")
            ax.set_title("%s – %s" % (title, tag), fontsize=13, weight="bold")

def _bom_page(fig):
    ax = fig.add_axes([0.04, 0.04, 0.92, 0.9])
    ax.axis("off")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.text(0, 100, "BOM – Hộp số hành tinh NEMA17 (i = 1 + 56/16 = 4.5 : 1)", fontsize=20, weight="bold", va="top")
    ax.text(0, 95.5, "Đơn vị SI: mm, độ.  Máy in Sparkx i7, vòi 0.4 mm, lớp 0.2 mm.  "
            "Trang 2: hình tổng thể; mỗi chi tiết có 1 trang riêng phía sau.",
            fontsize=10, va="top", color="#444")
    cols = [0, 5, 14, 52, 60, 78]
    heads = ["Mã", "Trang", "Tên chi tiết", "SL", "Loại", "Biến thể / file 3D"]
    y = 88
    for c, h in zip(cols, heads):
        ax.text(c, y, h, fontsize=11, weight="bold", va="center")
    ax.plot([0, 100], [y - 1.8, y - 1.8], color="k", lw=1)
    y -= 4.5
    for i, p in enumerate(PARTS):
        row = [p[0], str(i + 3), p[4], str(p[5]), p[6], "%s – %s" % (p[7], os.path.basename(p[3]))]
        for c, t in zip(cols, row):
            ax.text(c, y, t, fontsize=9.5, va="center")
        y -= 3.4
    for x in EXTRA_BOM:
        for c, t in zip((0, 14, 52, 60, 78), (x[0], x[1], str(x[2]), x[3], x[4])):
            ax.text(c, y, t, fontsize=9.5, va="center", color="#444")
        y -= 3.8
    ax.plot([0, 100], [y + 1.5, y + 1.5], color="k", lw=0.6)
    ax.text(0, y - 1, "Ghi chú: Ring 4 vít M3 và ống lót chốt phụ thuộc biến thể – xem README.md.  "
            "Loại 'Mua sẵn' chỉ để tham chiếu kích thước.", fontsize=9, va="top", color="#444")


def build():
    import matplotlib
    matplotlib.use("Agg")
    from matplotlib.figure import Figure
    from matplotlib.backends.backend_pdf import PdfPages
    import tempfile

    _close_unmodified("assembly_")
    tmp = tempfile.mkdtemp(prefix="bom_")
    A3 = (16.54, 11.69)
    t0 = time.time()
    n = len(PARTS)
    total = n + 2
    _prog(0, total, "BOM page")
    with PdfPages(OUT_PDF) as pdf:
        fig = Figure(figsize=A3[::-1])
        _bom_page(fig)
        pdf.savefig(fig)
        _prog(1, total, "overview page (3D screenshots)")
        fig = Figure(figsize=A3[::-1])
        _overview_page(fig, _overview_shots(tmp), 2, n + 2)
        pdf.savefig(fig)
        _close_unmodified()                      # documents opened as assembly links have no 3D view
        _prog(2, total, "part pages")
        for i, (pid, f2d, grp, f3d, name, qty, kind, variant) in enumerate(PARTS):
            d2, o2 = _open(os.path.join(ROOT, f2d))
            group = d2.getObject(grp)
            if group is None:
                raise RuntimeError("group %s not found in %s" % (grp, f2d))
            d3, o3 = _open(os.path.join(ROOT, f3d))
            png = os.path.join(tmp, "%s.png" % pid)
            shape = _shot(d3, png)
            img = _crop(png)
            if img.shape[0] > 1000:                      # blank screenshot: view was not ready, retry
                for _ in range(3):
                    time.sleep(0.5)
                    shape = _shot(d3, png)
                    img = _crop(png)
                    if img.shape[0] <= 1000:
                        break
            bb, vol = shape.BoundBox, shape.Volume
            data = _collect_2d(group)
            box = _extent(data)
            kk = {}
            for land in (True, False):
                w, h = (0.67, 0.89) if land else (0.68, 0.90)
                W_, H_ = (A3[0], A3[1]) if land else (A3[1], A3[0])
                kk[land] = min(w * W_ * 72 / (box[1] - box[0]), h * H_ * 72 / (box[3] - box[2]))
            land = kk[True] >= kk[False]
            PW, PH = A3 if land else A3[::-1]
            fig = Figure(figsize=(PW, PH))
            fig.text(0.03, 0.965, "[%s]  %s" % (pid, name), fontsize=22, weight="bold", va="center")
            fig.text(0.97, 0.965, "Trang %d/%d" % (i + 3, n + 2), fontsize=10, ha="right", va="center", color="#444")
            fig.add_artist(__import__("matplotlib.lines", fromlist=["Line2D"]).Line2D([0.03, 0.97], [0.94, 0.94], color="k", lw=1.2))
            w, h = (0.67, 0.89) if land else (0.68, 0.90)
            ax2 = fig.add_axes([0.03, 0.04 if land else 0.03, w, h])
            _page_2d(ax2, data, box, w * PW * 72, h * PH * 72)
            ax3 = fig.add_axes([0.72, 0.50, 0.26, 0.42] if land else [0.72, 0.62, 0.26, 0.30])
            ax3.imshow(img)
            ax3.axis("off")
            ax3.set_title("Hình 3D (isometric)", fontsize=10, color="#444")
            axi = fig.add_axes([0.72, 0.05, 0.26, 0.42] if land else [0.72, 0.30, 0.26, 0.30])
            axi.axis("off")
            axi.set_xlim(0, 1)
            axi.set_ylim(0, 1)
            info = [("Mã chi tiết", pid), ("Tên", name), ("Số lượng / bộ", str(qty)), ("Loại", kind), ("Biến thể", variant),
                    ("File 3D", os.path.basename(f3d)),
                    ("Kích thước bao (mm)", "%.2f x %.2f x %.2f" % (bb.XLength, bb.YLength, bb.ZLength)),
                    ("Thể tích", "%.0f mm³" % vol)]
            if kind == PRINT:
                info.append(("Khối lượng PLA ≈", "%.1f g / chi tiết" % (vol * 1.24e-3)))
            y = 0.97
            for k_, v_ in info:
                axi.text(0.0, y, k_, fontsize=10, color="#444", va="top")
                axi.text(0.50, y, v_, fontsize=10, va="top", weight="bold")
                y -= 0.085 if land else 0.1
                axi.plot([0, 1], [y + 0.02, y + 0.02], color="#bbb", lw=0.4)
            pdf.savefig(fig)
            if o3:
                App.closeDocument(d3.Name)
            if o2:
                App.closeDocument(d2.Name)
            _prog(i + 3, total, "page %d/%d [%s] %s" % (i + 3, total, pid, name))
    for fn in os.listdir(tmp):
        os.remove(os.path.join(tmp, fn))
    os.rmdir(tmp)


def run_in_freecad():
    import io
    import contextlib
    buf = io.StringIO()
    ok = False
    with contextlib.redirect_stdout(buf):
        try:
            build()
            ok = True
        except Exception:
            traceback.print_exc(file=buf)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(buf.getvalue() + ("\nBOM_RESULT OK\n" if ok else "\nBOM_RESULT FAILED\n"))


# ------------------------------------------------------------------ launcher (plain python)
QUIT_WRAPPER = """
import FreeCAD, FreeCADGui
from PySide import QtCore
def _run():
    try:
        exec(compile(open(r"{script}", encoding="utf-8").read(), r"{script}", "exec"), {{"__name__": "__main__", "__file__": r"{script}"}})
    finally:
        FreeCADGui.getMainWindow().close()
QtCore.QTimer.singleShot(15000, _run)   # wait until the GUI is fully up (3 s crashed FreeCAD)
"""


def launch():
    import xmlrpc.client
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    exe = os.environ.get("FREECAD_EXE", r"C:\Program Files\FreeCAD 1.1\bin\FreeCAD.exe")
    rpc = os.environ.get("FREECAD_RPC", "http://localhost:9875")
    script = os.path.join(HERE, "build_bom.py")
    if "--rebuild" in sys.argv:
        cmd = [sys.executable, os.path.join(HERE, "build_all.py")]
        if subprocess.run(cmd).returncode != 0:
            sys.exit("build_all.py failed")
    if os.path.exists(LOG):
        os.remove(LOG)
    t0 = time.time()

    def tail(target):
        err = []

        def work():
            try:
                target()
            except SystemExit as e:
                err.append(e)
        th = threading.Thread(target=work)
        th.start()
        pos = 0
        while True:
            alive = th.is_alive()
            if os.path.exists(LOG):
                with open(LOG, encoding="utf-8", errors="replace") as f:
                    f.seek(pos)
                    new = f.read()
                    pos = f.tell()
                for line in new.splitlines():
                    if line.strip():
                        print("[%3.0fs] %s" % (time.time() - t0, line), flush=True)
            if not alive:
                break
            time.sleep(1)
        if err:
            raise err[0]

    def in_gui():
        res = proxy.execute_code('exec(compile(open(r"%s", encoding="utf-8").read(), r"%s", "exec"), '
                                 '{"__name__": "__main__", "__file__": r"%s"})' % (script, script, script))
        if not res.get("success"):
            sys.exit("RPC error: %s" % (res.get("error") or res.get("message")))

    def new_gui():
        if not os.path.exists(exe):
            sys.exit("FreeCAD not found: %s  (set FREECAD_EXE)" % exe)
        print("Starting FreeCAD (it closes itself when done; the GUI needs ~15 s to start) ...")
        wrapper = os.path.join(os.environ.get("TEMP", HERE), "bom_wrapper.py")
        with open(wrapper, "w", encoding="utf-8") as f:
            f.write(QUIT_WRAPPER.format(script=script))
        subprocess.run([exe, wrapper], check=False)

    try:
        proxy = xmlrpc.client.ServerProxy(rpc, allow_none=True)
        proxy.ping()
        running = True
    except (ConnectionError, OSError):
        running = False
    if running:
        print("FreeCAD is running -> building BOM in the open window ...")
        tail(in_gui)
    else:
        tail(new_gui)
    log = open(LOG, encoding="utf-8").read() if os.path.exists(LOG) else ""
    ok = "BOM_RESULT OK" in log
    print("DONE in %.0fs: %s" % (time.time() - t0, OUT_PDF if ok else "FAILED - see bom.log"))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    if IN_FREECAD:
        run_in_freecad()
    else:
        launch()
