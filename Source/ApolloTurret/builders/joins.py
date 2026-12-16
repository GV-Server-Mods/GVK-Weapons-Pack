"""Every line ending on another closes in a point that lies over that line's near half (se-dev-blender, references/
atlas-regions/seams.md, "Joins and ends"). Where two decals overlap, the game draws them with no depth write, so draw
order decides, set only by face order inside one mesh (se-dev-blender, references/decals.md, "Lay layered decals side
by side, not stacked"), and renders z-fight (the owner: "this seams is not correctly mitered", 2026-12-14, of a cone
stem whose point showed on one facet and hid under the clamp step's line on the next). So the other line is cut away
under every point, and no line lies over another.

Run on the finished decal objects, after the drape.
"""
from collections import defaultdict
from dataclasses import dataclass

import bmesh
from mathutils import Matrix, Vector

from decals import CLASSIC_SEAM, PANEL_LINE

BANDS = ((CLASSIC_SEAM[1], CLASSIC_SEAM[3]), (PANEL_LINE[1], PANEL_LINE[3]))
LINE_MATERIALS = ("PanelingColorable", "PanelingDarker", "Decals", "Atlas4_Colorable", "Atlas4_Darker")
UV_TOL = 0.0005
FLAT = 0.99                 # faces this close to parallel, and within ON_TOP of each other's plane, lie together
ON_TOP = 0.003
SMALLEST = 1e-6             # overlaps and cut pieces under 1 mm² are left out: a sliver that small folds (skill)
THIN = 0.0003               # m: a cut piece narrower than this goes too: where a line folds a fraction of a mm off the
                            # tip's fold, the tip's side cuts off a strip of it (h66: 0.1 mm wide, 30 mm long)
CELL = 0.05
TIP_SIZE = 0.045            # a tip spans no more than its line's width (37 mm at most): a long half-width line's
                            # mitred end narrows to the band's middle too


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


def signed_area(poly: list[tuple[float, float]]) -> float:
    return sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(poly, poly[1:] + poly[:1])) / 2


def overlap(tip: Line, other: Line) -> float:
    """The area of other lying on tip, 0 unless the two lie together."""
    normal = tip.normal()
    if normal.dot(other.normal()) < FLAT:
        return 0.0
    corners, theirs = tip.corners(), other.corners()
    if max(abs(normal.dot(p - corners[0])) for p in theirs) > ON_TOP:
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


def tips_over(lines: list[Line], tips: set[int]) -> dict[int, list[Line]]:
    """For each line face (by index) the tip faces lying over it."""
    grid: dict[tuple[int, int, int], set[int]] = defaultdict(set)
    for i, line in enumerate(lines):
        for c in cells(line):
            grid[c].add(i)
    over: dict[int, list[Line]] = defaultdict(list)
    for tip in (lines[t] for t in tips):
        near = set().union(*(grid[c] for c in cells(tip)))
        under = [i for i in near if i not in tips and overlap(tip, lines[i]) > SMALLEST]
        for i in under:
            over[i].append(tip)
    return over


def cut_under(bm: bmesh.types.BMesh, line: Line, tip: Line, pieces: list) -> list:
    """Cut pieces (faces of line's mesh) along each side of tip and delete what lies under it; returns the rest."""
    local, rot = line.world.inverted(), line.world.to_3x3()
    corners, normal = tip.corners(), tip.normal()
    for a, b in zip(corners, corners[1:] + corners[:1]):
        if (b - a).length < 1e-6:
            continue
        edges = {e for f in pieces for e in f.edges}
        verts = {v for f in pieces for v in f.verts}
        side = (rot.transposed() @ (b - a).cross(normal)).normalized()
        out = bmesh.ops.bisect_plane(bm, geom=pieces + list(edges) + list(verts), dist=1e-7, plane_co=local @ a,
                                     plane_no=side)
        pieces = [g for g in out["geom"] if isinstance(g, bmesh.types.BMFace)]
    plane = Plane2D.of(corners, normal)
    outline = plane.flat(corners)
    turn = 1.0 if signed_area(outline) > 0 else -1.0
    scale = line.world.median_scale
    under, rest = [], []
    for f in pieces:
        centre = plane.flat([line.world @ f.calc_center_median()])
        inside = all(clip(centre, a, b, turn) for a, b in zip(outline, outline[1:] + outline[:1]))
        sliver = f.calc_area() * scale ** 2 < SMALLEST or 2 * f.calc_area() / f.calc_perimeter() * scale < THIN
        (under if inside or sliver else rest).append(f)
    bmesh.ops.delete(bm, geom=under, context='FACES')
    return rest


def clip_under_tips(objects) -> dict[str, int]:
    """Every line face lying under another line's end tip cut away under it."""
    meshes, lines = {}, []
    for ob in objects:
        if not any(m and m.name.split(".")[0] in LINE_MATERIALS for m in ob.data.materials):
            continue
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        meshes[ob] = bm
        lines += lines_of(ob, bm)
    points = sum(1 for line in lines if line.is_point())
    tip_ids = tip_faces(lines)
    over = tips_over(lines, tip_ids)
    for i, tips in over.items():
        pieces = [lines[i].face]
        for tip in tips:
            pieces = cut_under(meshes[lines[i].ob], lines[i], tip, pieces)
    for ob, bm in meshes.items():
        bm.to_mesh(ob.data)
        bm.free()
    return {"tips": points, "tip faces": len(tip_ids), "lines cut": len(over),
            "cuts": sum(len(t) for t in over.values())}
