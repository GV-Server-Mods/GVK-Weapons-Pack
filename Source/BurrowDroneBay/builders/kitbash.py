"""Pieces read out of shipped models, with their own texture mapping: the Griffin's conveyor port, the Industrial Assembler's
corner latch, the Prototech Drill's hinge, the Torpedo Launcher's electrical boxes and the braces on the 30mm magazine.
"""
import math
import os
import struct
import sys
from collections.abc import Sequence
from dataclasses import dataclass

import bmesh
from mathutils import Matrix, Vector
from mathutils.geometry import area_tri, barycentric_transform

from bay_shapes import clip
from common import HULL, PAINT, YELLOW, Part, Point2, chamfered
from decals import LIFT, warp
from finish import UV_PER_M, YELLOW_PER_M, box_uv

sys.path.insert(0, os.path.expanduser(r"~\.agents\skills\se-dev-blender\scripts"))
import mwm_mesh  # noqa: E402
from mwm_normals_vs_vanilla import tags  # noqa: E402

LAUNCHER = os.path.join(os.path.dirname(__file__), "..", "..", "..", "Content", "Models", "Cubes", "large", "HWK_FixedMissileLauncher.mwm")
KEEN = r"C:\Program Files (x86)\Steam\steamapps\common\SpaceEngineers\Content\Models\Cubes\Large"

MAGAZINE = os.path.join(KEEN, "..", "..", "Weapons", "AutocanonShellBox_LOD2.mwm")
BRACE = ((-0.0022, 0.0044), (-0.381, 0.925), 0.0233)       # the magazine's long brace: a point on it, across it, and half its width
MAGAZINE_FLAT = 0.093                       # its broad side is flat up to here

PORT_MIDDLE = Vector((0.0, -2.5, 1.25))     # the middle upper port, Blender axes
PORT_DEPTH = 0.17                           # leave out the launcher's inside behind the shutter
PORT_REACH = 0.70                           # keep the yellow frame and what is in it, not the wall round it
PORT_HALF, PORT_CUT = 0.681, 0.147          # the yellow frame: half its size, and how much its corners are cut
SHUTTER_HALF, SHUTTER_Y = 0.587, 0.100
SHUTTER_TILE = (0.300, 0.700)               # the part of the shutter's sheet from halfway between two hinge clips to the next: it joins up with itself
BAR_Z = 0.055                               # the middles of its two bars, above and below its own
GATE_POSTS = (-0.42, 0.42)                  # where the drawn-out bars get posts, as shares of the pull
PORT_RENAMED = {"SE_Blocks Slot #1.002": "PaintedMetal_Darker", "PaintedMetal_Colorable": "PaintedMetal_Darker"}     # it sits in the dark rear frame

LATCH_SCALE = 1.4
LATCH_AT = Vector((1.246, -2.266, 2.270))   # on the latch's outer face, where its pad meets its strap
LATCH_BACK = 0.050                          # metres in the assembler: what lies deeper is inside its corner
HINGE_SCALE = 1.5
HINGE_AXIS = Vector((0.8865, -4.9115, 3.6415))
HINGE_R = 0.0695 * HINGE_SCALE
HINGE_PATCH = 0.81                          # where the metal's sheet has no long scratch to repeat on all eight
HINGE_RING_X = 0.123                        # the barrel's corners lie this far out from its middle
LEAF_SIDES = 0.060                          # the leaf's sides stop inside the seat under it, short of the door's inner face
BOXES_SCALE = 1.4
BOXES_AT = Vector((1.165, 1.745, 0.7293))   # the middle of the pair S01 and S02, level with their covers
BOXES = (0.99, 1.51, 0.42), (1.20, 1.98, 1.04)
BOX_HANDLE = -0.0029 * BOXES_SCALE          # its face lies this far below the cover's
BOX_SEAM = "Atlas4_Colorable"               # folds down round the box where the cover meets the foot
PER_M = {HULL: UV_PER_M, PAINT: UV_PER_M, YELLOW: YELLOW_PER_M}
BOX_MARKS = ("Atlas1", "Atlas2", "Atlas3_Colorable", "Atlas3_Darker", "TextAtlas", BOX_SEAM)

Triangle = tuple[int, int, int]


@dataclass(frozen=True)
class Shipped:
    """A game model: its corners in Blender axes, their UVs, and the triangles of each material."""
    spots: list[Vector]
    uvs: list[tuple[float, float]]
    groups: list[tuple[str, list[Triangle]]]


def read(path: str) -> Shipped:
    positions, groups = mwm_mesh.read(path)
    data, offsets = tags(path)
    start = offsets["TexCoords0"]
    count = struct.unpack_from("<i", data, start)[0]
    raw = struct.unpack_from(f"<{2 * count}e", data, start + 4)
    uvs = [(raw[i], 1 - raw[i + 1]) for i in range(0, 2 * count, 2)]
    turned = [(material, [(a, c, b) for a, b, c in triangles]) for material, _, triangles in groups]
    return Shipped([Vector((x, -z, y)) for x, y, z in positions], uvs, turned)


def _add(part: Part, model: Shipped, material: str, triangles: Sequence[Triangle], place: Matrix) -> None:
    layer = part.bm.loops.layers.uv.verify()
    made: dict[int, bmesh.types.BMVert] = {}
    for corners in triangles:
        for i in corners:
            if i not in made:
                made[i] = part.bm.verts.new(place @ model.spots[i])
        if part.bm.faces.get([made[i] for i in corners]):
            continue
        face = part.bm.faces.new([made[i] for i in corners])
        face.material_index = part.slot(material)
        for loop, i in zip(face.loops, corners):
            loop[layer].uv = model.uvs[i]


def _rescale(part: Part, shift: float = 0.0) -> None:
    """Set the painted metals of an enlarged piece back to Keen's scale, each face still laid as Keen laid it, on another patch of the texture."""
    layer = part.bm.loops.layers.uv.verify()
    for material in set(part.materials) & set(PER_M):
        index = part.materials.index(material)
        faces = [f for f in part.bm.faces if f.material_index == index]
        sheet = sum(abs(area_tri(*(Vector((*loop[layer].uv, 0)) for loop in f.loops))) for f in faces)
        factor = PER_M[material] / math.sqrt(sheet / sum(f.calc_area() for f in faces))
        for loop in (loop for f in faces for loop in f.loops):
            loop[layer].uv = loop[layer].uv * factor + Vector((shift, shift))


def _pieces(model: Shipped, material: str, low: Sequence[float], high: Sequence[float]) -> list[Triangle]:
    """The triangles of every loose piece of one material that lies wholly inside a box."""
    triangles = [t for name, group in model.groups if name == material for t in group]
    root: dict[tuple[float, ...], tuple[float, ...]] = {}

    def find(spot: tuple[float, ...]) -> tuple[float, ...]:
        while root.setdefault(spot, spot) != spot:
            spot = root[spot]
        return spot

    keys = [[tuple(round(c, 4) for c in model.spots[i]) for i in t] for t in triangles]
    for a, b, c in keys:
        root[find(a)] = root[find(b)] = find(c)
    spilt = {find(spot) for spot in list(root) if not all(l <= c <= h for l, c, h in zip(low, spot, high))}
    kept = [t for t, key in zip(triangles, keys) if find(key[0]) not in spilt]
    if not kept:
        raise ValueError(f"no loose piece of {material} between {low} and {high}")
    return kept


def build_port() -> Part:
    """The conveyor port with its middle at the origin, facing -Y."""
    model = read(os.path.normpath(LAUNCHER))
    part = Part()
    for material, triangles in model.groups:
        near = [t for t in triangles if all(_in_port(model.spots[i] - PORT_MIDDLE) for i in t) and len({tuple(model.spots[i]) for i in t}) == 3]
        _add(part, model, PORT_RENAMED.get(material, material), near, Matrix.Translation(-PORT_MIDDLE))
    if not part.bm.faces:
        raise ValueError("no port found in the launcher")
    return part


def build_gate(scale: float, pull: float, depth: float) -> Part:
    """The same port, facing +Y, its two halves pulled apart: frame, bars and shutter run on between them at their own scale.

    The bars get two more posts where they have become long."""
    model = read(os.path.normpath(LAUNCHER))
    part = Part()
    part.bm.loops.layers.uv.verify()
    for material, triangles in model.groups:
        if material not in (YELLOW, "Metal_Dull"):
            continue
        near = [t for t in triangles if all(_in_port(model.spots[i] - PORT_MIDDLE) for i in t) and len({tuple(model.spots[i]) for i in t}) == 3]
        _add(part, model, material, near, Matrix.Translation(-PORT_MIDDLE))
    for vert in part.bm.verts:
        side = math.copysign(1.0, vert.co.x) if abs(vert.co.x) > 1e-3 else 0.0
        vert.co = (-(vert.co.x * scale + side * pull), -vert.co.y * depth, vert.co.z * scale)
    for x in GATE_POSTS:
        for z in (-BAR_Z * scale, BAR_Z * scale):
            sleeve = chamfered(-0.043 * depth - 0.005, z - 0.021 * scale - 0.006, 0.014 * depth + 0.005, z + 0.021 * scale + 0.006, 0.010)
            part.loft([[(x * pull + a, y, b) for y, b in sleeve] for a in (-0.032, 0.032)], "Metal_Dull")
            part.box((x * pull - 0.016, -SHUTTER_Y * depth - 0.004, z - 0.016), (x * pull + 0.016, -0.040 * depth, z + 0.016), "Metal_Dull")
    part.bm.normal_update()
    box_uv(part.bm, part.materials)
    _shutter(part, scale, pull, depth)
    return part


def _shutter(part: Part, scale: float, pull: float, depth: float) -> None:
    """The slatted shutter at Keen's own scale, laid in tiles from the middle out; its sheet is plain past the top and bottom slat."""
    layer = part.bm.loops.layers.uv.verify()
    half, high = SHUTTER_HALF * scale + pull, SHUTTER_HALF * scale
    u0, u1 = SHUTTER_TILE
    width = (u1 - u0) * 2 * SHUTTER_HALF
    v0, v1 = 0.5 - scale / 2, 0.5 + scale / 2
    count = math.ceil(2 * half / width)
    for k in range(count):
        a = (k - count / 2) * width
        left, right = max(a, -half), min(a + width, half)
        us = [u0 + (x - a) / width * (u1 - u0) for x in (left, right)]
        corners = [(-left, -high, us[0], v0), (-right, -high, us[1], v0), (-right, high, us[1], v1), (-left, high, us[0], v1)]
        face = part.bm.faces.new([part.bm.verts.new((x, -SHUTTER_Y * depth, z)) for x, z, _, _ in corners])
        face.material_index = part.slot("Conveyor")
        for loop, (_, _, u, v) in zip(face.loops, corners):
            loop[layer].uv = (u, v)


def magazine_braces() -> list[tuple[list[Point2], list[Point2]]]:
    """The decals on one broad side of Keen's 30mm magazine: each face's corners along it and up, and their UVs."""
    model = read(os.path.normpath(MAGAZINE))
    faces = [t for material, triangles in model.groups if material == "Decals" for t in triangles]
    near = [t for t in faces if all(model.spots[i].y < 0 for i in t)]
    return [_trimmed_brace([(model.spots[i].x, model.spots[i].z) for i in t], [model.uvs[i] for i in t]) for t in near]


def _trimmed_brace(points: list[Point2], uvs: Sequence[Point2]) -> tuple[list[Point2], list[Point2]]:
    """Keen's short braces run in under the long one and past the flat: cut them off at both."""
    middle, across, half = BRACE
    height = (sum(map(Vector, points), Vector((0, 0))) / len(points) - Vector(middle)).dot(Vector(across))
    kept = clip(points, (0, MAGAZINE_FLAT), (0, -1))
    if abs(height) > half:
        kept = clip(kept, middle, Vector(across) * math.copysign(1, height), half)
    corners = [Vector((*p, 0)) for p in points] + [Vector((*uv, 0)) for uv in uvs]
    return kept, [tuple(barycentric_transform(Vector((*p, 0)), *corners).xy) for p in kept]


def _in_port(spot: Vector) -> bool:
    return max(abs(spot.x), abs(spot.z)) <= PORT_REACH and spot.y <= PORT_DEPTH


def build_latch() -> Part:
    """The assembler's yellow latch: right across it, up from its pad to its hook, its outer face at zero height."""
    model = read(os.path.join(KEEN, "AdvancedAssemblerIndustrial_LOD0.mwm"))
    turn = Matrix(((0, 1, 0), (0, 0, 1), (1, 0, 0))).to_4x4()
    place = Matrix.Scale(LATCH_SCALE, 4) @ turn @ Matrix.Translation(-LATCH_AT)
    part = Part()
    _add(part, model, YELLOW, _pieces(model, YELLOW, (0.85, -2.315, 2.15), (1.25, -2.22, 2.385)), place)
    _rescale(part)
    bmesh.ops.bisect_plane(part.bm, geom=part.bm.verts[:] + part.bm.edges[:] + part.bm.faces[:], dist=1e-5,
                           plane_co=(0, 0, -LATCH_BACK * LATCH_SCALE), plane_no=(0, 0, -1), clear_outer=True)
    return part


def build_hinge() -> tuple[Part, Part]:
    """The drill's hinge barrel with its leaf hanging down, and its chrome sleeve as decals; axis at the origin, facing up."""
    model = read(os.path.join(KEEN, "PrototechDrill_LOD0.mwm"))
    turn = Matrix(((1, 0, 0), (0, 0, 1), (0, -1, 0))).to_4x4()
    place = Matrix.Scale(HINGE_SCALE, 4) @ turn @ Matrix.Translation(-HINGE_AXIS)
    low, high = (0.79, -4.99, 3.40), (0.985, -4.84, 3.715)
    solid, sleeve = Part(), Part()
    _add(solid, model, "PaintedMetal_Darker", _pieces(model, "PaintedMetal_Darker", low, high), place)
    _rescale(solid, HINGE_PATCH)
    sides = [f for f in solid.bm.faces if min(v.co.y for v in f.verts) < -HINGE_R and max(abs(v.co.x) for v in f.verts) - min(abs(v.co.x) for v in f.verts) < 1e-3]
    reach = {item for f in sides for item in (f, *f.edges, *f.verts)}
    bmesh.ops.bisect_plane(solid.bm, geom=list(reach), dist=1e-5, plane_co=(0, 0, LEAF_SIDES), plane_no=(0, 0, -1), clear_outer=True)
    _add(sleeve, model, "Atlas4_Darker", _pieces(model, "Atlas4_Darker", low, high), place)
    _add(sleeve, model, "Atlas3_Darker", _pieces(model, "Atlas3_Darker", (0.80, -4.985, 3.45), (0.97, -4.97, 3.66)), place)
    _seat(sleeve, solid)
    return solid, sleeve


def build_boxes(floor: float) -> tuple[Part, Part]:
    """The launcher's two electrical boxes side by side, their covers at zero height over a floor this far below, and their decals."""
    model = read(os.path.join(KEEN, "TorpedoLauncher_LOD0.mwm"))
    turn = Matrix(((0, 0, -1), (0, 1, 0), (1, 0, 0))).to_4x4()
    place = Matrix.Scale(BOXES_SCALE, 4) @ turn @ Matrix.Translation(-BOXES_AT)
    solid, seam, marks = Part(), Part(), Part()
    for material in (PAINT, HULL, YELLOW):
        _add(solid, model, material, _pieces(model, material, *BOXES), place)
    _rescale(solid)
    for material in BOX_MARKS:
        _add(seam if material == BOX_SEAM else marks, model, material, _pieces(model, material, *BOXES), place)
    for vert in marks.bm.verts:
        vert.co.z = LIFT + (0.0 if vert.co.z > 0 else BOX_HANDLE)
    bmesh.ops.remove_doubles(seam.bm, verts=seam.bm.verts[:], dist=1e-4)
    seam.bm.normal_update()
    lifted = [vert.co + vert.normal * LIFT * vert.calc_shell_factor() for vert in seam.bm.verts]
    for vert, spot in zip(seam.bm.verts, lifted):
        vert.co = spot
    for part, depth in ((solid, floor + LIFT), (seam, floor - LIFT)):
        bmesh.ops.bisect_plane(part.bm, geom=part.bm.verts[:] + part.bm.edges[:] + part.bm.faces[:], dist=1e-5,
                               plane_co=(0, 0, -depth), plane_no=(0, 0, -1), clear_outer=True)
    marks.add(seam)
    return solid, marks


def _seat(sleeve: Part, solid: Part) -> None:
    """Lay the sleeve on the barrel's own corners, since the game file's rounding left it in the metal, and end it and the
    leaf's sheets where they meet."""
    corners = {round(math.degrees(math.atan2(v.co.z, v.co.y))): Vector((0, v.co.y, v.co.z)) for v in solid.bm.verts
               if abs(v.co.x) > HINGE_RING_X and abs(math.hypot(v.co.y, v.co.z) - HINGE_R) < 0.006}
    ring = [corners[a] * (1 + LIFT / corners[a].length / math.cos(math.pi / len(corners))) for a in sorted(corners)]
    leaf = max(v.co.z for v in solid.bm.verts if v.co.y < -0.3) + LIFT
    last = next(i for i, spot in enumerate(ring) if spot.y < 0 and spot.z < leaf < ring[i - 1].z)
    share = (ring[last - 1].z - leaf) / (ring[last - 1].z - ring[last].z)
    meet = ring[last - 1].lerp(ring[last], share)
    layer = sleeve.bm.loops.layers.uv.verify()
    places: dict[bmesh.types.BMVert, Vector] = {}
    for face in sleeve.bm.faces:
        before: list[Point2] = []
        after: list[Point2] = []
        for x, y, z in (v.co for v in face.verts):
            if sleeve.materials[face.material_index] == "Atlas4_Darker":
                at = min(range(len(ring)), key=lambda i: math.dist(ring[i].yz, (y, z)))
                before.append((x, at))
                after.append((x, last - 1 + share if at == last else at))
                spot = meet if at == last else ring[at]
            else:
                before.append((x, y))
                after.append((x, min(y, meet.y)))
                spot = Vector((0, min(y, meet.y), leaf))
            places[face.verts[len(after) - 1]] = Vector((x, spot.y, spot.z))
        uvs = [tuple(loop[layer].uv) for loop in face.loops]
        for loop, spot in zip(face.loops, after):
            loop[layer].uv = warp(spot, before, uvs)
    for vert, spot in places.items():
        vert.co = spot
