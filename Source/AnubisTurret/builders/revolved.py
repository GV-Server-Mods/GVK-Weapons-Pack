"""A faceted cylinder or cone about the turning axis, and decals that follow its facets.

A decal must lie flat on one facet, so lines are split where they cross from one facet to the next and letters are
placed one by one.
"""
import bisect
import math
from dataclasses import dataclass
from mathutils import Matrix, Vector
from common import AXIS_Y, offset_poly
from decals import BOLT, CORNER_CUT, DARK_DETAILS, DETAILS, DL, OVER_SEAM, SEAMS, Decals, RecessPiece, faceted

SHORT_PIECE = 0.04          # m: a line crosses a fold this near a corner of its path without splitting there
SHALLOW = math.cos(math.radians(45.0))  # nor where it meets the fold at under 45 degrees

Waypoint = tuple[float, float]      # (degrees from the front, positive toward the gun's left; height fraction)


@dataclass
class Run:
    """A stretch of a panel line on one plane: its points, the plane's normal, the facets it starts and ends on,
    and the direction each end is cut along (None: square across)."""
    points: list[Vector]
    normal: Vector
    first: int
    last: int
    cuts: tuple[Vector | None, Vector | None] = (None, None)


Tips = tuple[bool, bool]
UP = Vector((0.0, 0.0, 1.0))


def seam_runs(dec: Decals, runs: list[Run], width: float | None, material: str, tips: Tips = (False, False)) -> None:
    """Each run as a seam, the line's first and last ends closed in points if tips says so."""
    for i, run in enumerate(runs):
        ends = (tips[0] and i == 0, tips[1] and i == len(runs) - 1)
        dec.seam(run.points, run.normal, width=width, material=material, tips=ends, cuts=run.cuts)


def level_ends(runs: list[Run], level: Tips) -> None:
    """The line's first and last ends cut level where level says so, as the level cut of a line it takes over there
    ends that line: the two then meet edge to edge."""
    if level[0]:
        runs[0].cuts = (UP.cross(runs[0].normal), runs[0].cuts[1])
    if level[1]:
        runs[-1].cuts = (runs[-1].cuts[0], UP.cross(runs[-1].normal))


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
    bevel: float = 0.0          # the mesh's bevel width on the folds sharp() names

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

    def _folds(self, lo: float, hi: float) -> list[int]:
        """The folds strictly between two angles."""
        return list(range(self.facet(lo) + 1, math.ceil(round((hi - self.phase) / self.step, 9))))

    def _leg(self, start: Waypoint, end: Waypoint) -> list[Waypoint]:
        """start to end with a point wherever the line crosses to the next facet, but within SHORT_PIECE of either
        end: a shorter piece beside a corner can't carry the corner's mitre (its corners crossed over and it turned
        over, round h57), so the line runs on over that fold and the drape lays it down. Bevelled folds are always
        crossed at a point, the line going over them on a strip of its own."""
        (d0, t0), (d1, t1) = start, end
        folds = self._folds(min(d0, d1), max(d0, d1))
        if d1 < d0:
            folds.reverse()
        a, b = self.point(*start), self.point(*end)
        crossings = []
        for k in folds:
            d = self.edge(k)
            p = (d, t0 + (t1 - t0) * (d - d0) / (d1 - d0))
            room = min((self.point(*p) - a).length, (self.point(*p) - b).length)
            if self.sharp(k) or (room >= SHORT_PIECE and not self._shallow(b - a, k)):
                crossings.append(p)
        return [start] + crossings + [end]

    def _shallow(self, along: Vector, fold: int) -> bool:
        """Does a line this way cross the fold at a slant too shallow to cut it along the fold (its ends' corners
        would land far along it)? It runs on over the fold then, and the drape lays it down."""
        return along.length > 1e-9 and abs(along.normalized().dot(self.fold_line(fold))) > SHALLOW

    def path(self, dec: Decals, waypoints: list[Waypoint], closed: bool = False, width: float | None = None,
             material: str = SEAMS, tips: Tips = (False, False), level: Tips = (False, False)) -> None:
        """A panel line through the waypoints, one mitred run per plane: per facet, or one run on a flat ring. tips: as
        Decals.seam's, for the line's two ends; level: is that end cut level?"""
        runs = self._runs(waypoints, closed)
        self._mitre_folds(runs, waypoints, closed)
        level_ends(runs, level)
        seam_runs(dec, runs, width, material, tips)

    def fold_line(self, k: int) -> Vector:
        """Up fold k, between facets k - 1 and k."""
        return (self.rim(self.edge(k), 1) - self.rim(self.edge(k), 0)).normalized()

    def _on_fold(self, deg: float) -> int | None:
        k = self.facet(deg)
        return next((fold for fold in (k, k + 1) if abs(self.edge(fold) - deg) < 1e-6), None)

    def _mitre_folds(self, runs: list[Run], waypoints: list[Waypoint], closed: bool) -> None:
        """Runs on neighbouring facets cut along the fold between them, and an end crossing onto a fold cut along it,
        so pieces meet edge to edge: cut square across each, they left a hairline wedge on every fold, light on the
        groove (the owner's "broken" lines, 2026-12-14). Bevelled folds are carried over on strips of their own."""
        for before, after in zip(runs, runs[1:]):
            fold = max(before.last, after.first)
            if abs(before.last - after.first) == 1 and not self.sharp(fold):
                line = self.fold_line(fold)
                before.cuts, after.cuts = (before.cuts[0], line), (line, after.cuts[1])
        if closed or not runs:
            return
        for run, (deg, _), (other, _), end in ((runs[0], waypoints[0], waypoints[1], 0),
                                                (runs[-1], waypoints[-1], waypoints[-2], 1)):
            fold = self._on_fold(deg)
            along = run.points[1] - run.points[0] if end == 0 else run.points[-1] - run.points[-2]
            if fold is None or abs(other - deg) < 1e-9 or self.sharp(fold) or self._shallow(along, fold):
                continue
            line = self.fold_line(fold)
            run.cuts = (line, run.cuts[1]) if end == 0 else (run.cuts[0], line)

    def _runs(self, waypoints: list[Waypoint], closed: bool) -> list["Run"]:
        """The line through the waypoints split into one run per plane it crosses, in order."""
        pts = list(waypoints)
        if closed:
            mid = ((pts[0][0] + pts[1][0]) / 2, (pts[0][1] + pts[1][1]) / 2)
            pts = [mid] + pts[1:] + [pts[0], mid]
        pieces: list[tuple[Waypoint, Waypoint, bool]] = []      # and whether the piece starts on a fold crossed
        for start, end in zip(pts, pts[1:]):
            leg = self._leg(start, end)
            pieces += [(p, q, i > 0) for i, (p, q) in enumerate(zip(leg, leg[1:]))]
        runs: list[Run] = []
        for p, q, crossed in pieces:
            k = self.facet((p[0] + q[0]) / 2)
            if not runs or (crossed and k != runs[-1].last
                            and self.facet_normal(k).dot(self.facet_normal(runs[-1].last)) < 1 - 1e-9):
                runs.append(Run([self.point(*p)], self.facet_normal(k), k, k))
            runs[-1].last = k
            runs[-1].points.append(self.point(*q))
        return runs

    def sharp(self, k: int) -> bool:
        """Whether the fold at vertex k is bevelled: a Revolved's facets meet at folds too soft to bevel."""
        return False

    def band(self, d0: float, d1: float, t0: float, t1: float) -> list[tuple[list[Vector], Vector]]:
        """Quads round the surface from angle d0 to d1 between heights t0 and t1 (bottom edge first), one per
        facet and one over each bevelled fold, in order. Each fold must run square across the band."""
        quads: list[tuple[list[Vector], Vector]] = []
        for k in range(self.facet(d0), self.facet(d1) + 1):
            a, b = max(self.edge(k), d0), min(self.edge(k + 1), d1)
            if b <= a:
                continue
            pts = [self.point(a, t0), self.point(b, t0), self.point(b, t1), self.point(a, t1)]
            nrm = self.facet_normal(k)
            along = (pts[1] - pts[0]).normalized() * self.bevel
            if a == self.edge(k) and self.sharp(k):
                pts[0], pts[3] = pts[0] + along, pts[3] + along
                if quads:
                    prev, prev_nrm = quads[-1]
                    quads.append(([prev[1], pts[0], pts[3], prev[2]], (prev_nrm + nrm).normalized()))
            if b == self.edge(k + 1) and self.sharp(k + 1):
                pts[1], pts[2] = pts[1] - along, pts[2] - along
            quads.append((pts, nrm))
        return quads

    def bolt(self, dec: Decals, deg: float, t: float, size: float = BOLT, material: str = DETAILS) -> None:
        dec.bolt(self.point(deg, t), self.facet_normal(self.facet(deg)), size, material)

    def wrapped(self, dec: Decals, material: str, deg: float, t: float, size: tuple[float, float],
                box: tuple[float, float, float, float], lift: float = DL) -> None:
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
                     [(ua, v0), (ub, v0), (ub, v1), (ua, v1)], self.facet_normal(k), lift)

    def ring_recess(self, dec: Decals, deg: float, t: float, toward: float, length: float, piece: RecessPiece,
                    material: str = DARK_DETAILS) -> None:
        """A recess piece length metres long with its wide edge on the ring line at height t, centred on deg and
        reaching toward height toward; split where it crosses from one facet to the next, over the line as
        Decals.recess lays one."""
        reach = math.copysign(piece.depth(length) / self.slant, toward - t)
        half = math.degrees(length / 2 / self.radius(t))
        lo, hi = deg - half, deg + half
        run, down = self.tangent(deg), self.point(deg, t + reach) - self.point(deg, t)
        mirrored = piece.handed() * run.cross(down).dot(self.facet_normal(self.facet(deg))) < 0
        for k in range(self.facet(lo), self.facet(hi) + 1):
            a, b = max(self.edge(k), lo), min(self.edge(k + 1), hi)
            if b <= a:
                continue
            sa, sb = ((d - lo) / (hi - lo) for d in (a, b))
            if mirrored:
                sa, sb = 1 - sa, 1 - sb
            dec.face(material, [self.point(a, t), self.point(b, t), self.point(b, t + reach), self.point(a, t + reach)],
                     [piece.uv(sa, 0), piece.uv(sb, 0), piece.uv(sb, 1), piece.uv(sa, 1)], self.facet_normal(k),
                     lift=DL + OVER_SEAM)

    def recess(self, dec: Decals, deg: float, t0: float, t1: float, toward: float, piece: RecessPiece,
               material: str = DARK_DETAILS) -> None:
        """A recess piece with its wide edge on the upright line at deg from t0 to t1, reaching toward the angle
        toward. It lies on the line's facet, so the line must run down a facet's middle."""
        mid = (t0 + t1) / 2
        dec.recess(self.point(deg, t0), self.point(deg, t1), self.point(toward, mid) - self.point(deg, mid),
                   self.facet_normal(self.facet(deg)), piece, material)

    def text(self, dec: Decals, deg: float, t: float, string: str, height: float) -> None:
        """Lettering centred on (deg, t), each letter on its own facet."""
        per_metre = math.degrees(1.0 / self.radius(t))

        def locate(x: float) -> tuple[Vector, Vector, Vector]:
            d = deg + x * per_metre
            return self.point(d, t), self.facet_normal(self.facet(d)), self.tangent(d)
        dec.text_on(string, height, locate)


@dataclass
class Faceted(Revolved):
    """A Revolved about the turning axis with its vertices at given angles (degrees, increasing over one turn from
    the first), each at its own multiple of the radius: wide flat faces where the corners say so. Its rings at every
    height are alike, so each face is flat. An angle names the point where its ray from the axis meets the face."""
    corners: tuple[tuple[float, float], ...] = ()
    even_step: float = 4.0      # the facets' step where they are even: a vent's slots sit this far apart
    bevel_angle: float = 32.0   # folds sharper than this are bevelled: lines cross them on a strip of their
                                # own, so they lie on the bevel instead of hanging over it

    def __post_init__(self) -> None:
        self.segs = len(self.corners)

    @property
    def step(self) -> float:
        return self.even_step

    def edge(self, k: int) -> float:
        turns, i = divmod(k, self.segs)
        return self.corners[i][0] + 360.0 * turns

    def facet(self, deg: float) -> int:
        turns = math.floor(round((deg - self.corners[0][0]) / 360.0, 9))
        local = deg - 360.0 * turns
        i = bisect.bisect_right([a for a, _ in self.corners], local + 1e-9) - 1
        return i + self.segs * turns

    def vertex(self, k: int, t: float) -> Vector:
        p = Revolved.rim(self, self.edge(k), t)
        centre = Vector((0.0, AXIS_Y, p.z))
        return centre + (p - centre) * self.corners[k % self.segs][1]

    def rim(self, deg: float, t: float) -> Vector:
        k = self.facet(deg)
        a, b = self.vertex(k, t), self.vertex(k + 1, t)
        if abs(deg - self.edge(k)) < 1e-9:        # a corner, also where its facet's chord passes the axis
            return a
        ray = Revolved.rim(self, deg, t) - Vector((0.0, AXIS_Y, a.z))
        side = b - a
        # the ray from the axis, centre + s * ray, meets a + u * side
        den = ray.x * side.y - ray.y * side.x
        u = (a.x * ray.y - (a.y - AXIS_Y) * ray.x) / den
        return a + side * u

    def point(self, deg: float, t: float) -> Vector:
        return self.rim(deg, t)

    def tangent(self, deg: float) -> Vector:
        k = self.facet(deg)
        return (self.vertex(k + 1, 0) - self.vertex(k, 0)).normalized()

    def sharp(self, k: int) -> bool:
        """Whether the fold at vertex k, between facets k - 1 and k, is bevelled."""
        turn = self.facet_normal(k - 1).dot(self.facet_normal(k))
        return self.bevel > 0 and turn < math.cos(math.radians(self.bevel_angle))

    def fold_line(self, k: int) -> Vector:
        return (self.vertex(k, 1) - self.vertex(k, 0)).normalized()

    def path(self, dec: Decals, waypoints: list[Waypoint], closed: bool = False, width: float | None = None,
             material: str = SEAMS, tips: Tips = (False, False), level: Tips = (False, False)) -> None:
        """As Revolved.path, with the line carried over each bevelled fold on a strip of its own, each piece cut
        along the fold."""
        runs = self._runs(waypoints, closed)
        self._mitre_folds(runs, waypoints, closed)
        level_ends(runs, level)
        strips: list[Run] = []
        for before, after in zip(runs, runs[1:]):
            fold = self._fold_between(before, after)
            if fold is None:
                continue
            line = self.fold_line(fold)
            p = before.points[-1]
            d_in = (p - before.points[-2]).normalized()
            d_out = (after.points[1] - p).normalized()
            before.points[-1] = p - d_in * (self.bevel / max(d_in.cross(line).length, 0.3))
            after.points[0] = p + d_out * (self.bevel / max(d_out.cross(line).length, 0.3))
            before.cuts = (before.cuts[0], line)
            after.cuts = (line, after.cuts[1])
            strips.append(Run([before.points[-1], after.points[0]], (before.normal + after.normal).normalized(),
                              fold, fold, (line, line)))
        seam_runs(dec, runs, width, material, tips)
        seam_runs(dec, strips, width, material)

    def _fold_between(self, before: Run, after: Run) -> int | None:
        """The bevelled fold vertex a line crosses from one run to the next, if any."""
        k0, k1 = before.last, after.first
        if abs(k0 - k1) != 1:
            return None
        fold = max(k0, k1)
        return fold if self.sharp(fold) else None

    def _folds(self, lo: float, hi: float) -> list[int]:
        return [k for k in range(self.facet(lo) + 1, self.facet(hi) + 1) if lo < self.edge(k) < hi]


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

    def loop(self, dec: Decals, st, cut: float = 0.0, inset: float = 0.0, width: float | None = None,
             small: float = CORNER_CUT) -> None:
        pts = [(s * self.width, t * self.height) for s, t in st]
        if inset:
            pts = offset_poly(pts, inset)
        if cut:
            pts = faceted(pts, cut, small=small, stretch=self._stretch)
        self.surface.path(dec, self._from_metres(pts), closed=True, width=width)

    def _stretch(self, p: Vector) -> float:
        """True metres across the cone per metre of the patch's width at p: the patch measures its width at mid
        height, so a cut made in it came out 49.5 degrees by the cone's top (round h73)."""
        return self.surface.radius(p.y / self.height) / self.surface.radius(0.5)

    def seam(self, dec: Decals, st, width: float | None = None) -> None:
        self.surface.path(dec, [self._waypoint(s, t) for s, t in st], width=width)

    def tick(self, dec: Decals, s: float, t: float, across: bool, length: float, width: float | None = None) -> None:
        ds, dt = (length / 2 / self.width, 0.0) if across else (0.0, length / 2 / self.height)
        self.surface.path(dec, [self._waypoint(s - ds, t - dt), self._waypoint(s + ds, t + dt)], width=width)

    def bolt(self, dec: Decals, s: float, t: float) -> None:
        self.surface.bolt(dec, *self._waypoint(s, t))

    def text(self, dec: Decals, s: float, t: float, string: str, height: float) -> None:
        self.surface.text(dec, *self._waypoint(s, t), string, height)
