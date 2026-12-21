"""Every line ending on another closes in a point that lies over that line's near half (se-dev-blender, references/
atlas-regions/seams.md, "Joins and ends"). Where two decals overlap, the game draws them with no depth write, so draw
order decides, set only by face order inside one mesh (se-dev-blender, references/decals.md, "Lay layered decals side
by side, not stacked"), and renders z-fight (the owner: "this seams is not correctly mitered", 2026-12-14, of a cone
stem whose point showed on one facet and hid under the clamp step's line on the next). So the other line is cut away
under every point, and no line lies over another.

Run on the finished decal objects, after the drape.
"""
import math
from collections import defaultdict
from dataclasses import dataclass

import bmesh
from mathutils import Matrix, Vector

from common import unique
from decals import CLASSIC_SEAM, GAP_SEAM, PANEL_LINE

BANDS = tuple((box[1], box[3]) for box in (CLASSIC_SEAM, PANEL_LINE, GAP_SEAM))
LINE_MATERIALS = ("PanelingColorable", "PanelingDarker", "Decals", "Atlas4_Colorable", "Atlas4_Darker", "Atlas4_Chrome")
UV_TOL = 0.0005
FLAT = 0.99                 # faces this close to parallel, and within ON_TOP of each other's plane, lie together
ON_TOP = 0.003
SMALLEST = 1e-6             # overlaps and cut pieces under 1 mm² are left out: a sliver that small folds (skill)
THIN = 0.0003               # m: a cut piece narrower than this goes too: where a line folds a fraction of a mm off the
                            # tip's fold, the tip's side cuts off a strip of it (h66: 0.1 mm wide, 30 mm long)
SAME_POINT = 1e-5           # m: a cut's new corner this near another is that corner (a cut through a corner made
                            # a second one a hair off it, and a face with an edge of no length, h68)
ON_CUT = 1e-4               # m: a corner this near a cut's plane lies on it (a drum stem's side passed 0.035 mm
                            # from the ring's corner, and the ring kept a second corner there, h68)
NEEDLE = 1e-8               # m2: a cut piece with less area goes: merging a cut's corners left a triangle of no
                            # area on the gun-left prow fold line's edge by a stem, facing into the shroud (h92)
CELL = 0.05
TIP_SIZE = 0.045            # a tip spans no more than its line's width (37 mm at most): a long half-width line's
                            # mitred end narrows to the band's middle too
STEM_ALIGN = 0.8            # a stem's band runs within 37 degrees of its point's way: folded with it over a bevel


@dataclass
class Line:
    """A line decal's face: its object's bmesh face, uv layer, atlas band and world matrix."""
    ob: object
    face: bmesh.types.BMFace
    uv: bmesh.types.BMLayerItem
    band: tuple[float, float]
    world: Matrix

    def corners(self) -> list[Vector]:
        return [self.world @ v.co for v in self.face.verts]

    def normal(self) -> Vector:
        return (self.world.to_3x3() @ self.face.normal).normalized()

    def is_point(self) -> bool:
        """Is the face a line's end tip: small, and narrowing to a point on the band's middle at one end of its U?"""
        corners = self.corners()
        if max((a - b).length for a in corners for b in corners) > TIP_SIZE:
            return False
        sts = [loop[self.uv].uv for loop in self.face.loops]
        lo, hi = min(st.x for st in sts), max(st.x for st in sts)
        middle = sum(self.band) / 2
        ends = ([st.y for st in sts if abs(st.x - end) < UV_TOL] for end in (lo, hi))
        return hi - lo > 2 * UV_TOL and any(all(abs(v - middle) < UV_TOL for v in end) for end in ends)

    def apex_high(self) -> bool:
        """Does a point face narrow to its apex at its high U (a line's end) rather than its low U (its start)?"""
        sts = [loop[self.uv].uv for loop in self.face.loops]
        hi, middle = max(st.x for st in sts), sum(self.band) / 2
        return all(abs(st.y - middle) < UV_TOL for st in sts if abs(st.x - hi) < UV_TOL)


@dataclass(frozen=True)
class Patch:
    """A line face's outline before any cut: what another line's face is cut away under; same_line: a piece of the
    cut face's own line."""
    points: tuple[Vector, ...]
    nrm: Vector
    same_line: bool = False

    @classmethod
    def of(cls, line: Line, same_line: bool = False) -> "Patch":
        return cls(tuple(line.corners()), line.normal(), same_line)


@dataclass
class Plane2D:
    """A face's plane with in-plane axes, for overlaps and inside tests."""
    origin: Vector
    x: Vector
    y: Vector
    normal: Vector

    @classmethod
    def of(cls, corners: list[Vector], normal: Vector) -> "Plane2D":
        x = (corners[1] - corners[0]).normalized()
        return cls(corners[0], x, normal.cross(x), normal)

    def flat(self, points: list[Vector]) -> list[tuple[float, float]]:
        return [((p - self.origin).dot(self.x), (p - self.origin).dot(self.y)) for p in points]


def band_of(face: bmesh.types.BMFace, uv: bmesh.types.BMLayerItem) -> tuple[float, float] | None:
    vs = [loop[uv].uv.y for loop in face.loops]
    return next((b for b in BANDS if b[0] - 0.002 < min(vs) and max(vs) < b[1] + 0.002), None)


def lines_of(ob, bm: bmesh.types.BMesh) -> list[Line]:
    uv = bm.loops.layers.uv.active
    names = [m.name.split(".")[0] if m else "" for m in ob.data.materials]
    out = []
    for f in bm.faces:
        band = band_of(f, uv) if f.material_index < len(names) and names[f.material_index] in LINE_MATERIALS else None
        if band:
            out.append(Line(ob, f, uv, band, ob.matrix_world.copy()))
    return out


def clip(poly: list[tuple[float, float]], a: tuple[float, float], b: tuple[float, float],
         turn: float) -> list[tuple[float, float]]:
    """The part of poly on the inner side of edge a->b of a polygon wound turn (+1 anticlockwise)."""
    def side(p: tuple[float, float]) -> float:
        return turn * ((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]))

    out = []
    for p, q in zip(poly, poly[1:] + poly[:1]):
        sp, sq = side(p), side(q)
        if sp >= 0:
            out.append(p)
        if (sp >= 0) != (sq >= 0):
            t = sp / (sp - sq)
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out


def within(p: tuple[float, float], outline: list[tuple[float, float]], turn: float, margin: float) -> bool:
    """Is p inside the convex outline (wound turn), or no farther than margin outside it? Only slivers this near a
    cover go with it: one far from it is a piece of the line the cuts left (h68: slits along the radome's
    meridians)."""
    for a, b in zip(outline, outline[1:] + outline[:1]):
        run = math.hypot(b[0] - a[0], b[1] - a[1])
        if run > 1e-9 and turn * ((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])) / run < -margin:
            return False
    return True


def signed_area(poly: list[tuple[float, float]]) -> float:
    return sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(poly, poly[1:] + poly[:1])) / 2


def overlap(tip: Line, other: Line) -> float:
    """The area of other lying on tip, 0 unless the two lie together there: either's corners within ON_TOP of the
    other's plane, as a long line face a fraction of a degree off the tip's plane stands farther off it at its far
    end (the gun's 1.87 m box lines, 3.5 mm; their points went uncut, h68), and one 1.4 m long went uncut over the
    short piece beside it (h73)."""
    normal = tip.normal()
    if normal.dot(other.normal()) < FLAT:
        return 0.0
    corners, theirs = tip.corners(), other.corners()
    if (max(abs(other.normal().dot(p - theirs[0])) for p in corners) > ON_TOP
            and max(abs(normal.dot(p - corners[0])) for p in theirs) > ON_TOP):
        return 0.0
    plane = Plane2D.of(corners, normal)
    mine = plane.flat(corners)
    turn = 1.0 if signed_area(mine) > 0 else -1.0
    poly = plane.flat(theirs)
    for a, b in zip(mine, mine[1:] + mine[:1]):
        poly = clip(poly, a, b, turn) if len(poly) >= 3 else []
    return abs(signed_area(poly)) if len(poly) >= 3 else 0.0


def cells(line: Line) -> list[tuple[int, int, int]]:
    pts = line.corners()
    lo = [int(min(p[i] for p in pts) // CELL) for i in range(3)]
    hi = [int(max(p[i] for p in pts) // CELL) for i in range(3)]
    return [(x, y, z) for x in range(lo[0], hi[0] + 1) for y in range(lo[1], hi[1] + 1) for z in range(lo[2], hi[2] + 1)]


def tip_faces(lines: list[Line]) -> set[int]:
    """Every face of a line's end point (by index): the face narrowing to it, and the faces cut from the same point,
    as a drape over a fold or a round cuts it in pieces along the line and only the one at the apex narrows to it.
    Those meet it at corners carrying one uv and reach no farther back along the line than those corners: the line's
    own last face, which meets the point across its base, reaches back past it."""
    index = {line.face: i for i, line in enumerate(lines)}
    out: set[int] = set()
    for i in (i for i, line in enumerate(lines) if line.is_point()):
        back = -1.0 if lines[i].apex_high() else 1.0
        out.add(i)
        queue = [i]
        while queue:
            fresh = [j for j in _pieces_beside(lines, index, queue.pop(), back) if j not in out]
            out.update(fresh)
            queue += fresh
    return out


def _pieces_beside(lines: list[Line], index: dict, k: int, back: float) -> list[int]:
    """The line faces meeting face k at corners with k's uv there and reaching no farther in U the back way (-1:
    down) than those corners."""
    shared: dict[int, list[float]] = defaultdict(list)
    for loop in lines[k].face.loops:
        st = loop[lines[k].uv].uv
        for other in loop.vert.link_loops:
            j = index.get(other.face)
            if j is not None and j != k and (other[lines[j].uv].uv - st).length <= UV_TOL:
                shared[j].append(back * st.x)
    out = []
    for j, us in shared.items():
        reach = max(back * near[lines[j].uv].uv.x for near in lines[j].face.loops)
        if reach <= max(us) + UV_TOL:
            out.append(j)
    return out


Grid = dict[tuple[int, int, int], set[int]]


def grid_of(lines: list[Line]) -> Grid:
    grid: Grid = defaultdict(set)
    for i, line in enumerate(lines):
        for c in cells(line):
            grid[c].add(i)
    return grid


def tips_over(lines: list[Line], tips: set[int], grid: Grid) -> dict[int, list[Patch]]:
    """For each line face (by index) the tip faces lying over it."""
    over: dict[int, list[Patch]] = defaultdict(list)
    for tip in (lines[t] for t in tips):
        near = set().union(*(grid[c] for c in cells(tip)))
        under = [i for i in near if i not in tips and overlap(tip, lines[i]) > SMALLEST]
        for i in under:
            over[i].append(Patch.of(tip))
    return over


def crossings(lines: list[Line], tips: set[int], grid: Grid) -> dict[int, list[Patch]]:
    """For each line face (by index) the faces of larger lines lying over it, a point's faces only under a point's:
    where two lines cross, a line's end lies on another's with no point, or two points end on one spot, the smaller
    line is cut away under the larger as under a point (h68: the radome's crossings kept the cut line's piece under
    the other, the drum's seams and the pit plates' sharp corners overlapped, the gun's box lines kept slivers beside
    their points, and two 1 mm pieces of points lay on each other at the shrouds' slab seams). Ranked by whole line,
    not by face: draped over a fold, each line's faces there are pieces of all sizes, and ranked by face each line
    went over the other on a different facet of the radome's crossings."""
    wholes = whole_lines(lines)
    rank = line_ranks(lines, tips, wholes)
    over: dict[int, list[Patch]] = defaultdict(list)
    for i, line in enumerate(lines):
        near = set().union(*(grid[c] for c in cells(line)))
        for j in near:
            if (j in tips) == (i in tips) and rank[j] > rank[i] and overlap(lines[j], line) > SMALLEST:
                over[i].append(Patch.of(lines[j], wholes[i] == wholes[j]))
    return over


Rank = tuple[bool, float, str, float, int]


def whole_lines(lines: list[Line]) -> list[int]:
    """Each line face's whole line, as one of its faces: the faces joined to it through shared corners."""
    parent = list(range(len(lines)))

    def root(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    first: dict[tuple, int] = {}
    for i, line in enumerate(lines):
        for spot in corner_spots(line):
            j = first.setdefault(spot, i)
            parent[root(i)] = root(j)
    return [root(i) for i in range(len(lines))]


def line_ranks(lines: list[Line], tips: set[int], wholes: list[int]) -> list[Rank]:
    """Each line face's rank: first the faces running on from a point (runs_on), then by its whole line's area, then
    by its own area, so pieces of one line rank by face. A stem's band runs on into the line its point ends on, and
    stays over it as its point does: ranked by line, the drum's stems were cut back under their ring, apart from their
    points (h68)."""
    spots = [corner_spots(line) for line in lines]
    areas = [line.face.calc_area() * line.world.median_scale ** 2 for line in lines]
    whole: dict[int, float] = defaultdict(float)
    for i, a in enumerate(areas):
        whole[wholes[i]] += a
    ways = [(line.world.to_3x3() @ u_direction(line.face, line.uv)).normalized() for line in lines]
    tips_at: dict[tuple, list[int]] = defaultdict(list)
    for t in tips:
        for spot in spots[t]:
            tips_at[spot].append(t)
    return [(i not in tips and runs_on(ways, spots[i], tips_at, i), round(whole[wholes[i]], 9), line.ob.name,
             areas[i], i) for i, line in enumerate(lines)]


def runs_on(ways: list[Vector], spots: set[tuple], tips_at: dict[tuple, list[int]], i: int) -> bool:
    """Does face i meet a point at a corner and run its way (its stem's band), not across it? The line the point ends
    on meets it at its base's corners too: tied with the stem, the larger face won, and the radome's edge belt went
    over two of its four seams by their points, a light slit across each (the owner, of look test H: "The radome has
    seams that are not properly mitered", h92)."""
    return any(abs(ways[i].dot(ways[t])) > STEM_ALIGN for spot in spots for t in tips_at.get(spot, ()))


def corner_spots(line: Line) -> set[tuple]:
    """The face's corners as keys equal for corners at one spot: a drape lays a line's pieces, and a stem's point,
    as faces of their own, each with its own corners."""
    return {(line.ob.name, *(round(c / SAME_POINT) for c in p)) for p in line.corners()}


def cut_under(bm: bmesh.types.BMesh, line: Line, cover: Patch, pieces: list) -> list:
    """Cut pieces (faces of line's mesh) along each side of cover and delete what lies under it; returns the rest.
    A corner within ON_CUT of a side counts as on it, so the cut runs through it rather than a hair beside it."""
    local, rot = line.world.inverted(), line.world.to_3x3()
    corners, normal = list(cover.points), cover.nrm
    scale = line.world.median_scale
    snap_to_sides(line, cover, pieces)
    for a, b in zip(corners, corners[1:] + corners[:1]):
        if (b - a).length < 1e-6:
            continue
        side = (rot.transposed() @ (b - a).cross(normal)).normalized()
        run = (rot.transposed() @ (b - a)).normalized()
        split = [f for f in pieces if splits(f, local @ a, side, thin_for(f, line.uv, run, cover.same_line) / scale)]
        if not split:
            continue
        edges = unique(e for f in split for e in f.edges)
        verts = unique(v for f in split for v in f.verts)
        out = bmesh.ops.bisect_plane(bm, geom=split + edges + verts, dist=ON_CUT / scale, plane_co=local @ a,
                                     plane_no=side)
        pieces = [f for f in pieces if f not in split and f.is_valid]
        pieces += [g for g in out["geom"] if isinstance(g, bmesh.types.BMFace)]
    plane = Plane2D.of(corners, normal)
    outline = plane.flat(corners)
    turn = 1.0 if signed_area(outline) > 0 else -1.0
    under, rest = [], []
    for f in pieces:
        centre = plane.flat([line.world @ f.calc_center_median()])[0]
        inside = within(centre, outline, turn, 0.0)
        sliver = f.calc_area() * scale ** 2 < SMALLEST or 2 * f.calc_area() / f.calc_perimeter() * scale < THIN
        (under if inside or (sliver and within(centre, outline, turn, THIN)) else rest).append(f)
    bmesh.ops.delete(bm, geom=under, context='FACES')
    corners_of_rest = unique(v for f in rest if f.is_valid for v in f.verts)
    bmesh.ops.remove_doubles(bm, verts=corners_of_rest, dist=SAME_POINT / scale)
    needles = [f for f in rest if f.is_valid and f.calc_area() * scale ** 2 < NEEDLE]
    bmesh.ops.delete(bm, geom=needles, context='FACES')
    return [f for f in rest if f.is_valid]


def snap_to_sides(line: Line, cover: Patch, pieces: list) -> None:
    """Move each corner of a piece reaching under cover, no farther than THIN past one of its sides, out onto that
    side. A cut there would only shave a strip under THIN (splits), and skipped it left the strip lying under the
    cover (round h73: hairlines 0.07 to 0.3 mm wide along mitres on the cone and over the skirt's round at its foot)."""
    plane = Plane2D.of(list(cover.points), cover.nrm)
    outline = plane.flat(list(cover.points))
    turn = 1.0 if signed_area(outline) > 0 else -1.0
    sides = list(zip(outline, outline[1:] + outline[:1]))
    local = line.world.inverted()
    for f in pieces:
        world = [line.world @ v.co for v in f.verts]
        flat = plane.flat(world)
        inside = [within(p, outline, turn, SAME_POINT) for p in flat]
        if all(inside) or not any(inside):
            continue
        for v, p, w in ((v, p, w) for v, p, w, under in zip(f.verts, flat, world, inside) if under):
            # the nearest side it lies inside of, not one it lies on (a wedge's corner on the cover's corner, h73)
            depth, (a, b) = min(((_depth(p, a, b, turn), (a, b)) for a, b in sides
                                 if _depth(p, a, b, turn) > SAME_POINT), default=(math.inf, (None, None)))
            if depth >= THIN:
                continue
            run = math.hypot(b[0] - a[0], b[1] - a[1])
            out_x, out_y = turn * (b[1] - a[1]) / run, -turn * (b[0] - a[0]) / run
            v.co = local @ (w + (plane.x * out_x + plane.y * out_y) * depth)


def _depth(p: tuple[float, float], a: tuple[float, float], b: tuple[float, float], turn: float) -> float:
    """How far p lies inside the side a->b of an outline wound turn."""
    run = math.hypot(b[0] - a[0], b[1] - a[1])
    return turn * ((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])) / run if run > 1e-9 else math.inf


def thin_for(face: bmesh.types.BMFace, uv: bmesh.types.BMLayerItem, run: Vector, same_line: bool) -> float:
    """The narrowest piece a cut along run may leave of face: THIN where the cut runs along the line under another
    line, SAME_POINT where it runs across it, a mitre's edge, or under a piece of the face's own line: two pieces
    meeting at a corner over a fold left wedges 0.05 to 0.11 mm wide and 28 mm long under each other there, and the
    gun's slanted fold cuts one 0.9 by 7 mm (h73)."""
    return SAME_POINT if same_line or abs(run.dot(u_direction(face, uv))) <= 0.5 else THIN


def u_direction(face: bmesh.types.BMFace, uv: bmesh.types.BMLayerItem) -> Vector:
    """The way U grows across face, in its mesh's space: along the line."""
    (p0, t0), (p1, t1), (p2, t2) = ((loop.vert.co, loop[uv].uv) for loop in list(face.loops)[:3])
    e1, e2, d1, d2 = p1 - p0, p2 - p0, t1 - t0, t2 - t0
    det = d1.x * d2.y - d2.x * d1.y
    if abs(det) < 1e-12:
        return e1.normalized()
    return ((e1 * d2.y - e2 * d1.y) / det).normalized()


def splits(face: bmesh.types.BMFace, co: Vector, no: Vector, thin: float) -> bool:
    """Does the plane (co, no) cut face in two pieces each wider than thin? A cover's side lying along the line a
    hair inside its edge cut off a strip along the line's whole length (h68: the radome's meridians, 0.3 mm)."""
    sides = [(v.co - co).dot(no) for v in face.verts]
    return min(sides) < -thin and max(sides) > thin


def cut_all(meshes: dict, lines: list[Line], over: dict[int, list[Patch]]) -> None:
    for i, covers in over.items():
        pieces = [lines[i].face]
        for cover in covers:
            pieces = cut_under(meshes[lines[i].ob], lines[i], cover, pieces)


def lines_in(meshes: dict) -> list[Line]:
    return [line for ob, bm in meshes.items() for line in lines_of(ob, bm)]


def clip_under_tips(objects) -> dict[str, int]:
    """Every line face lying under another line's end tip cut away under it, then every one still lying under a
    larger line face (crossings), on the lines as the first cuts left them, so a face is not cut twice over one spot.
    Not cut again under the points the first cuts leave: where four points meet on the gun's drum, the ring line cut
    under their shoulders broke into slivers (h68). The crossings know the points by their outlines from before the
    cuts: a line's notch under a point leaves a small piece narrowing to its middle, read as a point of its own."""
    meshes = {}
    for ob in objects:
        if not any(m and m.name.split(".")[0] in LINE_MATERIALS for m in ob.data.materials):
            continue
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        meshes[ob] = bm
    lines = lines_in(meshes)
    points = sum(1 for line in lines if line.is_point())
    tip_ids = tip_faces(lines)
    tip_outlines = {frozenset(corner_spots(lines[t])) for t in tip_ids}
    over = tips_over(lines, tip_ids, grid_of(lines))
    cut_all(meshes, lines, over)
    lines = lines_in(meshes)
    tips_left = {i for i, line in enumerate(lines) if frozenset(corner_spots(line)) in tip_outlines}
    crossed = crossings(lines, tips_left, grid_of(lines))
    cut_all(meshes, lines, crossed)
    for ob, bm in meshes.items():
        bm.to_mesh(ob.data)
        bm.free()
    return {"tips": points, "tip faces": len(tip_ids), "lines cut": len(over),
            "cuts": sum(len(t) for t in over.values()), "crossed faces": len(crossed)}
