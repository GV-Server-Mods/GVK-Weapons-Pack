"""The drone's cheeks: the folds between deck, front slope and wing root rounded into one flowing surface.

The hull comes in with hard folds. Each height is averaged over a disc that shrinks to nothing towards the rims, the nose
block's groove and the windows, so those edges stay exactly where they were.
"""
import math
from collections.abc import Callable, Sequence

import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import delaunay_2d_cdt, intersect_point_line

from common import BLENDED, SKIN, Part, Point2
from drone_size import CORNER, FOLD_X, HALF_SPAN, NOSE_Y, NOTCH, at, lead_y

FRONT = at(0, NOSE_Y)[1]
TIP_X = CORNER[1][0] * HALF_SPAN    # where the flat front meets the leading edge
BACK = ((0.160, 1.000), (0.160, 0.735), (0.620, 0.425), (0.930, 0.425), (1.060, 0.560), (1.060, 1.000))        # metres: the patch's edges across the hull, clear of the windows
RIM = ((0.0, FRONT), (TIP_X, FRONT), at(FOLD_X, lead_y(FOLD_X)))
GROOVE = tuple(NOTCH[:2])
REACH, WIDEST = 0.85, 0.170         # the disc's share of the way to the nearest edge that must stay, and its most
STEP = 0.050                        # metres between the new surface's corners
MOVED = 0.0002                      # metres: closer than this to the old surface it needs no corners of its own, but for one row more, so the flats start level
OFF_RIM = 0.012
DISC = [(0.0, 0.0)] + [(r / 4, 2 * math.pi * (k + r / 2) / (6 * r)) for r in range(1, 5) for k in range(6 * r)]

Height = Callable[[float, float], float]
Line = tuple[Point2, Point2]


def flow(part: Part, side: int) -> None:
    """Round one side's cheek off."""
    bm = part.bm
    bm.normal_update()
    for (ax, ay), (bx, by) in zip(BACK, BACK[1:]):
        faces = [f for f in _tops(bm, side) if _near(f, side)]
        around = {e for f in faces for e in f.edges} | {v for f in faces for v in f.verts}
        bmesh.ops.bisect_plane(bm, geom=[*faces, *around], plane_co=(side * ax, ay, 0), plane_no=(side * (by - ay), ax - bx, 0), dist=1e-5)
    bm.normal_update()
    old = [f for f in _tops(bm, side) if _inside(side * f.calc_center_median().x, f.calc_center_median().y)]
    height, folds, border = _reader(old, side), _folds(old, side), _border(old)
    bmesh.ops.delete(bm, geom=old, context='FACES')
    outline = [(side * v.co.x, v.co.y) for v in border]
    inner = _corners(height, folds, outline)
    ring = [(k, (k + 1) % len(border)) for k in range(len(border))]
    _, _, triangles, origin, _, _ = delaunay_2d_cdt([Vector(p) for p in outline + inner], ring, [], 1, 1e-6)
    verts = border + [bm.verts.new((side * x, y, _smooth(height, x, y))) for x, y in inner]
    blended, skin = bm.faces.layers.int[BLENDED], part.slot(SKIN)
    faces = [bm.faces.new([verts[origin[i][0]] for i in triangle]) for triangle in triangles]
    for face in faces:
        face.material_index, face[blended] = skin, 1
        face.normal_update()
        if face.normal.z < 0:
            face.normal_flip()
    part.shade_round(faces)


def _tops(bm: bmesh.types.BMesh, side: int) -> list[bmesh.types.BMFace]:
    return [f for f in bm.faces if f.normal.z > 0.05 and side * f.calc_center_median().x > -0.05]


def _near(face: bmesh.types.BMFace, side: int) -> bool:
    """Whether a face reaches into the patch's own box, so the cuts stay off the rest of the hull."""
    xs, ys = [side * v.co.x for v in face.verts], [v.co.y for v in face.verts]
    return max(ys) > min(y for _, y in BACK) and max(xs) > BACK[0][0] and min(xs) < BACK[-1][0]


def _inside(x: float, y: float) -> bool:
    return all((bx - ax) * (y - ay) - (by - ay) * (x - ax) > 0 for (ax, ay), (bx, by) in zip(BACK, BACK[1:]))


def _reader(faces: Sequence[bmesh.types.BMFace], side: int) -> Height:
    """The old surface's height at a place on the right side."""
    index: dict[bmesh.types.BMVert, int] = {}
    polygons = [[index.setdefault(v, len(index)) for v in f.verts] for f in faces]
    tree = BVHTree.FromPolygons([v.co.copy() for v in index], polygons)

    def height(x: float, y: float) -> float:
        hit = tree.ray_cast(Vector((side * x, y, 5)), Vector((0, 0, -1)))[0]
        if hit is None:
            raise ValueError(f"no hull at {x:.3f}, {y:.3f}")
        return hit.z
    return height


def _folds(faces: Sequence[bmesh.types.BMFace], side: int) -> list[Line]:
    """The old surface's folds, from above."""
    patch = set(faces)
    edges = {e: None for f in faces for e in f.edges if set(e.link_faces) <= patch and e.calc_face_angle(0.0) > math.radians(2)}
    return [tuple((side * v.co.x, v.co.y) for v in e.verts) for e in edges]


def _border(faces: Sequence[bmesh.types.BMFace]) -> list[bmesh.types.BMVert]:
    """The patch's corners along its outline, in order."""
    patch = set(faces)
    after = {l.vert: l.link_loop_next.vert for f in faces for l in f.loops if not set(l.edge.link_faces) <= patch}
    border = [next(iter(after))]
    while after[border[-1]] is not border[0]:
        border.append(after[border[-1]])
    if len(border) != len(after):
        raise ValueError("the cheek's patch is not one piece")
    return border


def _distance(here: Point2, line: Line) -> float:
    a, b = (Vector(p) for p in line)
    place, share = intersect_point_line(Vector(here), a, b)
    return (Vector(here) - (place if 0 <= share <= 1 else a if share < 0 else b)).length


def _off_rim(x: float, y: float) -> float:
    return min(_distance((x, y), line) for line in zip(RIM, RIM[1:]))


def _radius(x: float, y: float) -> float:
    """How far round a place its height is averaged."""
    (ax, ay), (bx, by) = GROOVE
    if x < ax or (y > ay and (bx - ax) * (y - ay) > (by - ay) * (x - ax)):         # in the opening for the nose block
        return 0.0
    kept = min(_distance((x, y), line) for line in (*zip(BACK, BACK[1:]), GROOVE))
    return min(WIDEST, REACH * min(kept, _off_rim(x, y)))


def _smooth(height: Height, x: float, y: float) -> float:
    radius = _radius(x, y)
    return sum(height(x + radius * r * math.cos(a), y + radius * r * math.sin(a)) for r, a in DISC) / len(DISC)


def _on_hull(x: float, y: float) -> bool:
    """Inside the patch, and far enough in from the hull's rim."""
    _, (ax, ay), (bx, by) = RIM
    ahead = ay if x < ax else ay + (by - ay) * (x - ax) / (bx - ax)
    return _inside(x, y) and y < ahead and _off_rim(x, y) > OFF_RIM


def _round_about(x: float, y: float) -> list[Point2]:
    return [(x, y), *((x + STEP * math.cos(a), y + STEP * math.sin(a)) for a in (math.pi / 3 * k for k in range(6)))]


def _corners(height: Height, folds: Sequence[Line], outline: Sequence[Point2]) -> list[Point2]:
    """The new surface's corners: along what is left of the old folds, and an even net wherever it leaves the old surface."""
    found: list[Point2] = []

    def add(place: Point2, room: float) -> None:
        if _on_hull(*place) and all(math.dist(place, other) > room for other in (*found, *outline)):
            found.append(place)
    for a, b in folds:
        steps = max(1, round(math.dist(a, b) / STEP))
        for k in range(steps + 1):
            add(tuple(Vector(a).lerp(Vector(b), k / steps)), 0.6 * STEP)
    for row in range(int(1.2 / STEP)):
        y = FRONT - (row + 0.4) * STEP * 0.866
        for k in range(int(1.2 / STEP)):
            x = BACK[0][0] + (k + 0.5 * (row % 2)) * STEP
            if _on_hull(x, y) and any(_on_hull(a, b) and abs(_smooth(height, a, b) - height(a, b)) > MOVED for a, b in _round_about(x, y)):
                add((x, y), 0.7 * STEP)
    return found
