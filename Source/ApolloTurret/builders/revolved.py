"""A faceted cylinder or cone about the turning axis, and decals that follow its facets.

A decal must lie flat on one facet, so lines are split where they cross from one facet to the next and letters are
placed one by one.
"""
import math
from dataclasses import dataclass
from mathutils import Matrix, Vector
from common import AXIS_Y, offset_poly
from decals import BOLT, DETAILS, SEAMS, SEAM_W, THIN_W, Decals, RecessPiece, faceted

Waypoint = tuple[float, float]      # (degrees from the front, positive toward the gun's left; height fraction)


@dataclass
class Revolved:
    """Radius r0 at height z0 (t = 0) to r1 at z1 (t = 1), in segs flat facets about the turning axis, or about
    another axis that frame carries the turning axis onto. The first facet edge is at phase degrees: half a step
    puts a facet's middle at 0."""
    r0: float
    z0: float
    r1: float
    z1: float
    segs: int = 64
    phase: float = 0.0
    frame: Matrix | None = None

    @property
    def step(self) -> float:
        return 360.0 / self.segs

    @property
    def slant(self) -> float:
        return math.hypot(self.r1 - self.r0, self.z1 - self.z0)

    def radius(self, t: float) -> float:
        return self.r0 + (self.r1 - self.r0) * t

    def rim(self, deg: float, t: float) -> Vector:
        a = math.radians(deg - 90.0)
        r = self.radius(t)
        p = Vector((r * math.cos(a), AXIS_Y + r * math.sin(a), self.z0 + (self.z1 - self.z0) * t))
        return p if self.frame is None else self.frame @ p

    def ring(self, t: float) -> list[Vector]:
        """The vertex ring at height fraction t, counter-clockwise seen from above."""
        return [self.rim(self.edge(k), t) for k in range(self.segs)]

    def edge(self, k: int) -> float:
        """The angle of facet k's first edge."""
        return self.phase + k * self.step

    def facet(self, deg: float) -> int:
        return math.floor(round((deg - self.phase) / self.step, 9))

    def facet_normal(self, k: int) -> Vector:
        a, b = self.edge(k), self.edge(k + 1)
        return (self.rim(b, 0) - self.rim(a, 0)).cross(self.rim(a, 1) - self.rim(a, 0)).normalized()

    def tangent(self, deg: float) -> Vector:
        """Along the facet toward larger angles: the reading direction of lettering seen from outside."""
        a = self.edge(self.facet(deg))
        return (self.rim(a + self.step, 0) - self.rim(a, 0)).normalized()

    def point(self, deg: float, t: float) -> Vector:
        a = self.edge(self.facet(deg))
        return self.rim(a, t).lerp(self.rim(a + self.step, t), (deg - a) / self.step)

    def _leg(self, start: Waypoint, end: Waypoint) -> list[Waypoint]:
        """start to end with a point wherever the line crosses to the next facet."""
        (d0, t0), (d1, t1) = start, end
        lo, hi = min(d0, d1), max(d0, d1)
        cuts = [self.edge(k) for k in range(self.facet(lo) + 1, math.ceil(round((hi - self.phase) / self.step, 9)))]
        if d1 < d0:
            cuts.reverse()
        return [start] + [(d, t0 + (t1 - t0) * (d - d0) / (d1 - d0)) for d in cuts] + [end]

    def path(self, dec: Decals, waypoints: list[Waypoint], closed: bool = False, width: float = SEAM_W,
             material: str = SEAMS) -> None:
        """A panel line through the waypoints, one mitred run per plane: per facet, or one run on a flat ring."""
        pts = list(waypoints)
        if closed:
            mid = ((pts[0][0] + pts[1][0]) / 2, (pts[0][1] + pts[1][1]) / 2)
            pts = [mid] + pts[1:] + [pts[0], mid]
        pieces: list[tuple[Waypoint, Waypoint]] = []
        for start, end in zip(pts, pts[1:]):
            leg = self._leg(start, end)
            pieces += zip(leg, leg[1:])
        run: list[Vector] = []
        facet = None
        for p, q in pieces:
            k = self.facet((p[0] + q[0]) / 2)
            if run and k != facet and self.facet_normal(k).dot(self.facet_normal(facet)) < 1 - 1e-9:
                dec.seam(run, self.facet_normal(facet), width=width, material=material)
                run = []
            if not run:
                run = [self.point(*p)]
            facet = k
            run.append(self.point(*q))
        if run:
            dec.seam(run, self.facet_normal(facet), width=width, material=material)

    def bolt(self, dec: Decals, deg: float, t: float, size: float = BOLT, material: str = DETAILS) -> None:
        dec.bolt(self.point(deg, t), self.facet_normal(self.facet(deg)), size, material)

    def wrapped(self, dec: Decals, material: str, deg: float, t: float, size: tuple[float, float],
                box: tuple[float, float, float, float]) -> None:
        """An upright piece size (round, up the slope) metres centred on (deg, t), split where it crosses from one
        facet to the next, so a piece wider than a facet still lies on the surface. U runs round, V up."""
        u0, v0, u1, v1 = box
        half = math.degrees(size[0] / 2 / self.radius(t))
        t0, t1 = t - size[1] / 2 / self.slant, t + size[1] / 2 / self.slant
        lo, hi = deg - half, deg + half
        for k in range(self.facet(lo), self.facet(hi) + 1):
            a, b = max(self.edge(k), lo), min(self.edge(k + 1), hi)
            if b <= a:
                continue
            ua, ub = (u0 + (u1 - u0) * (d - lo) / (hi - lo) for d in (a, b))
            dec.face(material, [self.point(a, t0), self.point(b, t0), self.point(b, t1), self.point(a, t1)],
                     [(ua, v0), (ub, v0), (ub, v1), (ua, v1)], self.facet_normal(k))

    def recess(self, dec: Decals, deg: float, t0: float, t1: float, toward: float, piece: RecessPiece) -> None:
        """A recess piece with its wide edge on the upright line at deg from t0 to t1, reaching toward the angle
        toward. It lies on the line's facet, so the line must run down a facet's middle."""
        mid = (t0 + t1) / 2
        dec.recess(self.point(deg, t0), self.point(deg, t1), self.point(toward, mid) - self.point(deg, mid),
                   self.facet_normal(self.facet(deg)), piece)

    def text(self, dec: Decals, deg: float, t: float, string: str, height: float) -> None:
        """Lettering centred on (deg, t), each letter on its own facet."""
        per_metre = math.degrees(1.0 / self.radius(t))

        def locate(x: float) -> tuple[Vector, Vector, Vector]:
            d = deg + x * per_metre
            return self.point(d, t), self.facet_normal(self.facet(d)), self.tangent(d)
        dec.text_on(string, height, locate)


def wrap_uv(ob, surface: Revolved, scale: float = 0.40) -> None:
    """Paint UVs that run round the surface. The box projection finalize gives changes sides every 90 degrees,
    which shows as a step in the paint; this leaves one join, at the rear."""
    me = ob.data
    uv = me.uv_layers.active.data
    turn = 2 * math.pi
    for poly in me.polygons:
        if abs(poly.normal.z) > 0.9:
            continue
        mid = math.atan2(poly.center.x, AXIS_Y - poly.center.y)
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            a = math.atan2(co.x, AXIS_Y - co.y)
            a += turn * round((mid - a) / turn)
            t = (co.z - surface.z0) / (surface.z1 - surface.z0)
            uv[li].uv = (a * surface.radius(0.5) * scale, t * surface.slant * scale)


class ConePatch:
    """A panel of a Revolved surface from angle d0 to d1, addressed by (s, t) fractions like common.Face."""

    def __init__(self, surface: Revolved, d0: float, d1: float, mirrored: bool = False):
        self.surface, self.d0, self.d1, self.mirrored = surface, d0, d1, mirrored
        self.width = math.radians(abs(d1 - d0)) * surface.radius(0.5)
        self.height = surface.slant

    def _waypoint(self, s: float, t: float) -> Waypoint:
        s = 1 - s if self.mirrored else s
        return self.d0 + (self.d1 - self.d0) * s, t

    def _from_metres(self, pts) -> list[Waypoint]:
        return [self._waypoint(x / self.width, y / self.height) for x, y in pts]

    def loop(self, dec: Decals, st, cut: float = 0.0, inset: float = 0.0, width: float = SEAM_W) -> None:
        pts = [(s * self.width, t * self.height) for s, t in st]
        if inset:
            pts = offset_poly(pts, inset)
        if cut:
            pts = faceted(pts, cut)
        self.surface.path(dec, self._from_metres(pts), closed=True, width=width)

    def seam(self, dec: Decals, st, width: float = SEAM_W) -> None:
        self.surface.path(dec, [self._waypoint(s, t) for s, t in st], width=width)

    def tick(self, dec: Decals, s: float, t: float, across: bool, length: float, width: float = THIN_W) -> None:
        ds, dt = (length / 2 / self.width, 0.0) if across else (0.0, length / 2 / self.height)
        self.surface.path(dec, [self._waypoint(s - ds, t - dt), self._waypoint(s + ds, t + dt)], width=width)

    def bolt(self, dec: Decals, s: float, t: float) -> None:
        self.surface.bolt(dec, *self._waypoint(s, t))

    def text(self, dec: Decals, s: float, t: float, string: str, height: float) -> None:
        self.surface.text(dec, *self._waypoint(s, t), string, height)
