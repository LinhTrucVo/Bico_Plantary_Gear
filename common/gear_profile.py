"""Involute gear profile with FDM backlash compensation, shared by the 3D builders and the 2D sketches.

Every flank is offset by `thin` mm: an external gear shrinks inward, an internal ring cavity grows outward.
Each tooth becomes 2*thin thinner, so a mesh gains about 4*thin of circumferential backlash.
`tip_cut` shortens every tooth tip radially (external: smaller tip circle, internal: tips point less inward).
"""
import math
import Part
from fcgear import fcgear, involute


def _geom(e):
    kind = type(e.Curve).__name__
    if kind == "Line":
        return Part.LineSegment(e.Vertexes[0].Point, e.Vertexes[-1].Point)
    if kind == "Circle":
        return Part.ArcOfCircle(e.Curve, e.FirstParameter, e.LastParameter)
    return e.toNurbs().Edges[0].Curve


def gear_geometry(module, teeth, pressure_angle_deg, internal=False, thin=0.0, tip_cut=0.0):
    """Closed gear outline as a list of sketch-ready Part geometry (centred on the origin)."""
    w = fcgear.FCWireBuilder()
    fn = involute.CreateInternalGear if internal else involute.CreateExternalGear
    add = (0.6 if internal else 1.0) - tip_cut / module
    fn(w, module, teeth, math.radians(pressure_angle_deg), addCoeff=add)
    geoms = [g.toBSpline() if isinstance(g, Part.BezierCurve) else g for g in w.wire]
    if not thin:
        return geoms
    wire = Part.Wire(Part.__sortEdges__([g.toShape() for g in geoms]))
    off = wire.makeOffset2D(thin if internal else -thin, 0, False, False, False)
    return [_geom(e) for e in off.Edges]
