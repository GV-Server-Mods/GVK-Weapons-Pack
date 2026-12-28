"""The drone's faceted skins: body with its nose notch, engine recess and vents, outer wing, stabilizer."""
import math
from collections.abc import Callable, Sequence

import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_point_line

from common import BLACK, GLASS, HARD, PLASTIC, SKIN, UNDER, Part, Point2, shrink, subtract
from drone_cheeks import flow
from drone_hinge import BODY, WING, pocket
from drone_size import (BELLY_Z, CORNER, DECK_FRONT_Z, DECK_Z, FIN_CANT_DEG, FOLD_X, GAP, HALF_SPAN, LID, MIRROR, NOSE_LIFT, NOSE_Y, NOTCH,
                        RECESS_FRONT, RIDGE_CUT, RIDGE_X, TIP_LEAD, TIP_Z, at, lead_y, point, rise, wing_z)

Surface = Callable[[float, float], float]

FOLD_Z = wing_z(FOLD_X)
RIDGE_Z, BOX_X = -0.080, 0.0790     # the ridge's bottom at the nose; the box's half width under the tail's lid
TIP_EDGE, TIP_UNDER = (1, TIP_LEAD, -0.004), (1, TIP_LEAD, -0.014)


def _on_edge(tip: tuple[float, float, float], nose_z: float) -> tuple[float, float, float]:
    """Where the fold crosses a leading edge that, seen from the side, runs dead straight from wingtip to nose."""
    y, (_, tip_y, tip_z) = lead_y(FOLD_X), tip
    return FOLD_X, y, tip_z + (nose_z + rise(NOSE_Y) - tip_z) * (y - tip_y) / (NOSE_Y - tip_y)


FOLD_EDGE, FOLD_UNDER = _on_edge(TIP_EDGE, CORNER[2][1]), _on_edge(TIP_UNDER, CORNER[1][1])
FOLD_CREASE = (FOLD_X, lead_y(FOLD_X, 0.045), FOLD_EDGE[2] + 0.0125)
BODY_POINTS = {                     # the right half; names: t centre line, d deck, r nose ridge, n shoulder, c crease, e edge, b belly
    "t0": (0, 0.046, DECK_Z), "d0": (0.100, 0.048, DECK_Z), "s0": (0.128, 0.050, wing_z(0.128)),
    "t1": (0, 0.389, DECK_FRONT_Z), "d1": (0.092, 0.389, DECK_FRONT_Z), "s1": (0.122, 0.389, wing_z(0.122)),
    "t2": (0, 0.805, 0.157), "r2": (0.054, 0.805, 0.157),
    "t3": (0, 1.045, 0.077), "r3": (0.057, 1.045, 0.077),
    "n2": (0.142, 0.800, 0.117), "n4": (0.0950, NOSE_Y, 0.0664),
    "c2": (0.249, 0.773, 0.0609), "c3": (0.1503, 0.9845, 0.0524), "l4": (0.263, 0.9392, -0.0012),       # n2 n4 c3 l4 c2 lie in one plane
    "f4": (0.078, NOSE_Y, -0.0800), "tf": (0, NOSE_Y, -0.0790),
    **{name: (x, NOSE_Y, z) for name, (x, z) in zip(("i4", "b4", "e4", "c4"), CORNER)},
    "m": (FOLD_X, 0.385, FOLD_Z), "w": (FOLD_X, 0.085, FOLD_Z), "cf": FOLD_CREASE, "ef": FOLD_EDGE,
    "ebf": FOLD_UNDER, "mb": (FOLD_X, 0.385, -0.014), "wb": (FOLD_X, 0.085, -0.002),
    # the belly's ridge: h its flat bottom's edge, th that on the centre line, j its cut edge, p q o its wall easing out into the wing
    # and, at the nose, into one flat facet each side
    "th2": (0, 0.960, RIDGE_Z), "h2": (0.0735, 0.960, RIDGE_Z),            # the cut runs out at the nose
    "th0": (0, 0.046, BELLY_Z), "h0": (RIDGE_X - RIDGE_CUT, 0.046, BELLY_Z), "j0": (RIDGE_X, 0.046, BELLY_Z + RIDGE_CUT),
    "p2": (0.084, 0.960, -0.0664), "p1": (0.084, 0.385, -0.0360), "p0": (0.084, 0.046, -0.0330),
    "q2": (0.100, 0.960, -0.0614), "q1": (0.106, 0.385, -0.0165), "q0": (0.106, 0.046, -0.0060),
    "o2": (0.140, 0.960, -0.0500), "o1": (0.165, 0.385, -0.0007), "o0": (0.165, 0.046, 0.0079)}
BODY_POINTS = {name: (x, y, z if x == FOLD_X else z + rise(y)) for name, (x, y, z) in BODY_POINTS.items()}
BODY_FACES = (
    "t0 d0 d1 t1", "d0 s0 s1 d1", "s0 w m s1", "t1 d1 r2 t2", "t2 r2 r3 t3", "d1 s1 r2", "s1 n2 r2", "s1 c2 n2", "r2 n2 n4 r3",
    "n2 c2 l4 c3 n4", "c3 c4 n4", "c3 e4 c4", "c3 l4 e4", "s1 m cf", "s1 cf c2", "c2 cf l4",
    "l4 ef e4", "l4 cf ef", "e4 ef ebf b4",
    "m w wb mb ebf ef cf", "th0 th2 h2 h0", "h0 h2 j0", "j0 h2 p2 p1 p0", "p0 p1 q1 q0", "p1 p2 q2 q1", "q0 q1 o1 o0", "q1 q2 o2 o1",
    "th2 tf f4 h2", "h2 f4 i4", "h2 i4 o2 q2 p2", "o2 i4 b4", "o2 b4 ebf", "o2 ebf mb o1", "o1 mb wb o0",
    "t3 r3 n4 c4 e4 b4 i4 f4 tf", "t0 th0 h0 j0 p0 q0 o0 wb w s0 d0")
WING_POINTS = {
    "w0": (FOLD_X, 0.085, FOLD_Z), "m0": (FOLD_X, 0.385, FOLD_Z), "c0": FOLD_CREASE, "e0": FOLD_EDGE,
    "f0": FOLD_UNDER, "n0": (FOLD_X, 0.385, -0.014), "v0": (FOLD_X, 0.085, -0.002),
    "w1": (1, 0.094, 0.010), "m1": (1, 0.260, TIP_Z), "c1": (1, 0.450, 0.007), "e1": TIP_EDGE,
    "f1": TIP_UNDER, "n1": (1, 0.260, -0.009), "v1": (1, 0.094, -0.007)}
WING_FACES = ("w0 w1 m1 m0", "m0 m1 c1 c0", "c0 c1 e1 e0", "e0 e1 f1 f0", "f0 f1 n1 n0", "n0 n1 v1 v0", "v0 v1 w1 w0",
              "w0 m0 c0 e0 f0 n0 v0", "w1 v1 n1 f1 e1 c1 m1")

FADE = 0.120                        # metres: how far from it the points lie
RIDGES = tuple((point(*BODY_POINTS[a]), point(*BODY_POINTS[b])) for a, b in (("d0", "d1"), ("t1", "d1"), ("d1", "s1")))
# the raised deck's edge beside the rail, back to the panel line across the deck, which hides where the soft part begins

STRIPES = ((0.363, 0.497), (0.557, 0.650))              # x minus y, read off the concept


def facets(corners: dict[str, tuple[float, float, float]], faces: Sequence[str], inner_gap: float = 0.0) -> Part:
    """A solid from named corners, every facet triangulated so decals and mesh agree on the folds."""
    part = Part()
    verts = {}
    for name, corner in corners.items():
        place = point(*corner)
        if corner[0] == FOLD_X:
            place.x += inner_gap
        verts[name] = part.bm.verts.new(place)
    for face in faces:
        part.bm.faces.new([verts[n] for n in face.split()])
    return part


def colour(part: Part) -> None:
    """Hull grey on top and edges, very dark underneath, down the ridge's walls, in the fold's joint and on the nose behind the gun.

    The joint's faces get no bevels, so the fold stays a thin line.
    """
    hull, under = part.slot(SKIN), part.slot(UNDER)
    part.bm.normal_update()
    for face in part.bm.faces:
        out = abs(face.calc_center_median().x) / HALF_SPAN
        joint = abs(face.normal.x) > 0.99 and abs(out - FOLD_X) < 0.004
        wall = out < 0.12 and face.normal.z < -0.1
        cap = out < 0.25 and face.normal.y > 0.95
        face.material_index = under if face.normal.z < -0.6 or joint or wall or cap else hull
        if joint:
            part.turned([face])


def paint_rims(part: Part, width: float) -> None:
    """Give the chamfers between the yellow skin and the dark underside the skin's colour, the same all the way round."""
    skin, under = part.slot(SKIN), part.slot(UNDER)
    narrow = {f for f in part.bm.faces if f.calc_area() < 1.6 * width * max(e.calc_length() for e in f.edges)}
    for face in narrow:
        beside = {near.material_index for e in face.edges for near in e.link_faces if near not in narrow}
        if face.material_index == under and {skin, under} <= beside:
            face.material_index = skin


class Skin:
    """The bare wing surface: where decals, plates and fittings read their heights."""

    def __init__(self, part: Part) -> None:
        self.bm, self.materials = part.bm.copy(), part.materials
        bmesh.ops.triangulate(self.bm, faces=self.bm.faces[:])
        self.bm.normal_update()
        self.tree = BVHTree.FromBMesh(self.bm)

    def top(self, x: float, y: float) -> float:
        return self.tree.ray_cast(Vector((x, y, 5)), Vector((0, 0, -1)))[0].z

    def bottom(self, x: float, y: float) -> float:
        return self.tree.ray_cast(Vector((x, y, -5)), Vector((0, 0, 1)))[0].z


def window(part: Part, surface: Surface, outline: Sequence[Point2], frame: float = 0.026) -> None:
    """A dark pane in a raised light frame."""
    inset = [(0.0, -0.006), (0.0, 0.007), (0.006, 0.012), (frame, 0.004)]
    rings = []
    for by, up in inset:
        ring = shrink(outline, by) if by else outline
        rings.append([(x, y, surface(x, y) + up) for x, y in ring])
    faces = part.loft(rings, PLASTIC)
    part.turned(faces)
    faces[-1].material_index = part.slot(GLASS)


def body_shell() -> tuple[Part, Skin]:
    """The body solid, cut open for the nose block, the engines and the wing hinges."""
    part = facets(BODY_POINTS, BODY_FACES, -GAP)
    geometry = part.bm.verts[:] + part.bm.edges[:] + part.bm.faces[:]
    bmesh.ops.mirror(part.bm, geom=geometry, axis='X', merge_dist=1e-5)
    bmesh.ops.recalc_face_normals(part.bm, faces=part.bm.faces[:])
    bmesh.ops.triangulate(part.bm, faces=part.bm.faces[:])
    part.slot(SKIN)
    for side in (1, -1):
        part = subtract(part, _front_slope(side))
    for side in (1, -1):
        flow(part, side)
    skin = Skin(part)
    bmesh.ops.triangulate(part.bm, faces=part.bm.faces[:])
    colour(part)
    _soften(part)
    for side in (1, -1):
        stripes(part, side, STRIPES[:1])
    cutter = Part()
    mouth = [*NOTCH, *((-x, y) for x, y in reversed(NOTCH))]
    walls = cutter.loft([[(x, y, z) for x, y in mouth] for z in (-1.0, -0.06, 1.0)], UNDER)
    for wall in walls[len(mouth):2 * len(mouth)]:
        wall.material_index = cutter.slot(UNDER)
    walls[2 * len(mouth) - 1].material_index = cutter.slot(BLACK)          # the groove behind the block's roof
    for side in (1, -1):
        _engine_recess(cutter, side)
        cutter.add(pocket(BODY), None if side > 0 else MIRROR)
    return subtract(part, cutter), skin


def corner_off(part: Part) -> None:
    """Points in the flat faces round the top of the hump, where the folds turn most, so the light evens out near it and the wide faces stay true. The surface stays as it is.

    For the finished hull: bevelling joins level faces."""
    spot = point(*BODY_POINTS["r2"])
    for vert in [v for v in part.bm.verts if (Vector((abs(v.co.x), v.co.y, v.co.z)) - spot).length < 0.004]:
        ring = [bmesh.utils.edge_split(edge, vert, min(0.5, FADE / edge.calc_length()))[1] for edge in list(vert.link_edges)]
        bmesh.ops.connect_verts(part.bm, verts=ring)


def _soften(part: Part) -> None:
    """Shade the top's folds soft, all but the deck's edges at the back, and the belly ridge's wall where it eases out into the wing."""
    part.shade_round([f for f in part.bm.faces if f.normal.z > 0.3], always=True)
    rounded = part.round_layer()
    for edge in part.bm.edges:
        if any(all(_off(v.co, *ridge) < 0.004 for v in edge.verts) for ridge in RIDGES):
            edge[rounded] = HARD
    near, far = BODY_POINTS["j0"][0] * HALF_SPAN, BODY_POINTS["o0"][0] * HALF_SPAN
    part.shade_round([f for f in part.bm.faces if f.normal.z < -0.05 and max(abs(v.co.x) for v in f.verts) > near + 0.01
                      and min(abs(v.co.x) for v in f.verts) < far + 0.01 and min(abs(v.co.x) for v in f.verts) > near - 0.01])


def _off(place: Vector, start: Vector, end: Vector) -> float:
    """How far a place, on either side, is from a line on the right."""
    here = Vector((abs(place.x), place.y, place.z))
    foot, share = intersect_point_line(here, start, end)
    return (here - (foot if 0 <= share <= 1 else start if share < 0 else end)).length


def shoulder_z(x: float, y: float) -> float:
    """Height of the flat slope either side of the nose block, in metres."""
    corner = Vector((0.165, 0.765, 0.277 + 0.90 * NOSE_LIFT))         # on the deck, behind the block's rear corner
    top, foot = (point(*BODY_POINTS[name]) for name in ("c3", "c4"))
    normal = (corner - top).cross(foot - top)
    return top.z - (normal.x * (abs(x) - top.x) + normal.y * (y - top.y)) / normal.z


def _front_slope(side: int) -> Part:
    """What comes off a shoulder, so the front runs down in one flat beside the nose block."""
    top, foot = (point(*BODY_POINTS[name]) for name in ("c3", "c4"))
    ahead = top + (foot - top) * 1.9
    outline = [(side * x, y) for x, y in ((0.020, 0.600), (0.600, 0.600), (top.x, top.y), (ahead.x, ahead.y), (0.020, ahead.y))]
    cutter = Part()
    cutter.loft([[(x, y, shoulder_z(x, y)) for x, y in outline], [(x, y, 1.0) for x, y in outline]], SKIN)
    return cutter


def _engine_recess(cutter: Part, side: int) -> None:
    """The space under the tail's lid either side of the box, open behind and below."""
    outline = [(BOX_X, wing_z(0.128) - LID), (0.128, wing_z(0.128) - LID), (0.440, wing_z(0.440) - LID), (0.546, -0.005),
               (0.560, -0.300), (BOX_X, -0.300)]
    start = at(0, RECESS_FRONT)[1]
    cutter.prism([(side * x * HALF_SPAN, start, z * HALF_SPAN) for x, z in outline], (0, -1.0, 0), UNDER)


def wing_shell() -> tuple[Part, Skin]:
    """The right outer wing, open, with its stripes."""
    part = facets(WING_POINTS, WING_FACES, GAP)
    bmesh.ops.recalc_face_normals(part.bm, faces=part.bm.faces[:])
    skin = Skin(part)
    bmesh.ops.triangulate(part.bm, faces=part.bm.faces[:])
    colour(part)
    part.shade_round([f for f in part.bm.faces if f.normal.z > 0.3], always=True)         # soft like the body beside it
    stripes(part, 1, STRIPES)
    return subtract(part, pocket(WING)), skin


def stripes(part: Part, side: int, bands: Sequence[Point2]) -> None:
    """Black stripes across the wing's top, running outward as they go forward."""
    def upper() -> list[bmesh.types.BMFace]:
        part.bm.normal_update()
        skin = part.slot(SKIN)
        return [f for f in part.bm.faces if f.material_index == skin and f.normal.z > 0.3 and side * f.calc_center_median().x > 0.12 * HALF_SPAN]
    for edge in (e for band in bands for e in band):
        faces = upper()
        geometry = faces + list({e for f in faces for e in f.edges}) + list({v for f in faces for v in f.verts})
        bmesh.ops.bisect_plane(part.bm, geom=geometry, plane_co=Vector((side * at(edge, 0)[0], at(0, 0)[1], 0)),
                               plane_no=(side, -1, 0))
    black = part.slot(BLACK)
    origin_y = at(0, 0)[1]
    for face in upper():
        middle = face.calc_center_median()
        q = (side * middle.x - (middle.y - origin_y)) / HALF_SPAN
        if any(a < q < b for a, b in bands):
            face.material_index = black


FIN_OUTLINE = ((0.470, 0.000), (0.237, 0.018), (0.114, 0.118), (0.040, 0.118), (0.020, -0.010), (0.440, -0.010))    # y and height; foot and top level


def fin_point(y: float, height: float, out: float = 0.0) -> Vector:
    """A point on the leaning stabilizer: y in half-span units, height and out in metres."""
    a = math.radians(FIN_CANT_DEG)
    return Vector((HALF_SPAN + height * math.sin(a) + out * math.cos(a), y, height * math.cos(a) - out * math.sin(a)))


def fin_shell() -> tuple[Part, Skin]:
    """The right stabilizer: a low strake that kicks up into a broad blade, reaching back past the wing."""
    outline = [(at(0, y)[1], z * HALF_SPAN) for y, z in FIN_OUTLINE]
    inner = shrink(outline, 0.018)

    def half(height: float) -> float:
        return 0.022 - 0.026 * abs(height)
    part = Part()
    part.loft([[fin_point(y, z, -half(z)) for y, z in inner], [fin_point(y, z, -0.006) for y, z in outline],
               [fin_point(y, z, 0.006) for y, z in outline], [fin_point(y, z, half(z)) for y, z in inner]], SKIN)
    skin = Skin(part)
    bmesh.ops.triangulate(part.bm, faces=part.bm.faces[:])
    return part, skin
