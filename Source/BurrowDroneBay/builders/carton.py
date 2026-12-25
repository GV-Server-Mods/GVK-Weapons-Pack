"""The battered cardboard box the loose drone comes in: open at the nose, its flaps torn and bent. In the folded drone's own space.

Its texture is our own (tools/carton_sheet.py draws it), the only one the drone bay ships.
"""
import math
import os
from collections.abc import Callable, Sequence
from dataclasses import dataclass

import bmesh
import bpy
import numpy as np
from mathutils import Vector

from carton_layout import FLAP, HIGH, LONG, REGIONS, TEXTURE, WIDE, Region
from common import MATERIALS_BLEND, PAINT, Part, Point2, subtract
from decals import DrapedDecals, Frame

SHEETS = r"%USERPROFILE%\source\reference\GVK_Weapons\drone-bay\Textures\Models"
THICK = 0.022
SIDE, BACK, FRONT = WIDE / 2, -2.26, -2.26 + LONG
FLOOR = -0.346                      # the box's underside: the drone rests on its radome inside
ROOF = FLOOR + HIGH
STEP, FLAP_STEP = 0.30, 0.14        # metres between the mesh's lines
JAGGED, TOOTH = 0.013, 0.055        # how far a tear wanders, and how often
TAPE_LIFT = 0.004

INNER, RIM = "inner", "rim"         # the solid's other faces while it is built
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
Bend = Callable[[float, float], Vector]


@dataclass(frozen=True)
class Dent:
    place: Vector
    reach: float
    push: Vector


DENTS = [Dent(Vector(place), reach, Vector(push)) for place, reach, push in (
    ((-1.10, -0.70, 0.73), 1.15, (0.0, 0.0, -0.100)),               # the roof has sagged beside the drone
    ((SIDE, BACK, ROOF), 0.95, (-0.20, 0.16, -0.34)),               # one back corner is crushed
    ((-SIDE, BACK, FLOOR), 0.45, (0.10, 0.10, 0.05)),
    ((-SIDE, -0.20, 0.55), 0.70, (0.07, 0.0, 0.0)),
    ((SIDE, -0.50, 0.10), 0.75, (0.05, 0.0, 0.0)),
    ((-SIDE, FRONT, ROOF), 0.50, (0.10, -0.05, -0.17)),
    ((-0.90, FRONT, ROOF), 0.60, (0.0, 0.0, -0.05)),
    ((1.00, FRONT, ROOF), 0.70, (0.0, 0.0, 0.05)))]


def material() -> None:
    """Our own cardboard: a vanilla material's copy with its three pictures swapped."""
    with bpy.data.libraries.load(MATERIALS_BLEND, link=True) as (_, target):
        target.materials = [PAINT]
    board = target.materials[0].copy()
    board.name = TEXTURE
    if board.asset_data:
        board.asset_clear()
    for node, kind in (("CM", "cm"), ("NG", "ng"), ("ADD", "add")):
        old = board.node_tree.nodes[node].image
        picture = bpy.data.images.load(os.path.join(os.path.expandvars(SHEETS), f"{TEXTURE}_{kind}.tif"))
        picture.colorspace_settings.name, picture.alpha_mode = old.colorspace_settings.name, old.alpha_mode
        board.node_tree.nodes[node].image = picture


def battered(place: Vector) -> Vector:
    """Where a point of the new, straight box has ended up."""
    moved = place.copy()
    for dent in DENTS:
        far = (dent.place - place).length / dent.reach
        if far < 1:
            moved += dent.push * (1 - far) * (1 - 0.25 * far)
    return moved + Vector([0.010 * math.sin(place.x * 3.1 + k) * math.sin(place.y * 2.7 + 2 * k) * math.sin(place.z * 3.7 + 3 * k + 2.3) for k in (1, 2, 3)])


def flat(corner: Vector, across: Vector, down: Vector) -> Bend:
    return lambda a, b: battered(corner + across * a + down * b)


def folded_out(corner: Vector, across: Vector, out: Vector, curl: float, ripple: float) -> Bend:
    """A flap on its fold: out is its way at the fold, curl how far it has bent on by its end, in radians."""
    out = out.normalized()
    side = across.cross(out)

    def place(a: float, b: float) -> Vector:
        turn, share = curl * (0.6 + 0.8 * a / WIDE), b / FLAP
        return (battered(corner + across * a) + out * (math.sin(turn * share) / turn * FLAP) + side * ((1 - math.cos(turn * share)) / turn * FLAP)
                + side * (math.sin(a * 2.6 + share * 4) * ripple * share))
    return place


class Board:
    """Cardboard panels joined into one skin, made solid inward."""

    def __init__(self) -> None:
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVMap")
        self.place = self.bm.loops.layers.uv.new("place")           # metres on the panel, and its size: the inside's mapping needs them
        self.panel = self.bm.faces.layers.int.new("panel")
        self.sizes: list[tuple[float, float]] = []

    def add(self, region: Region, bend: Bend, step: float = STEP) -> None:
        """A panel seen from outside: bend turns metres across and down from its upper left corner into a place."""
        columns, rows = _even(region.w / STEP), _even(region.h / step)
        spots = [[self.bm.verts.new(bend(region.w * i / columns, region.h * j / rows)) for i in range(columns + 1)] for j in range(rows + 1)]
        self.sizes.append((region.w, region.h))
        for j in range(rows):
            for i in range(columns):
                corners = ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))
                face = self.bm.faces.new([spots[row][column] for column, row in corners])
                face[self.panel] = len(self.sizes) - 1
                for loop, (column, row) in zip(face.loops, corners):
                    across, down = region.w * column / columns, region.h * row / rows
                    loop[self.uv].uv, loop[self.place].uv = region.uv(across, down), (across, down)

    def solid(self) -> Part:
        """Give the skin its thickness; the inside and the cut edges get their own places on the sheet."""
        bmesh.ops.remove_doubles(self.bm, verts=self.bm.verts[:], dist=1e-4)
        bmesh.ops.triangulate(self.bm, faces=self.bm.faces[:])      # else a bent square folds one way outside and the other way inside, and they cross
        self.bm.normal_update()
        outer = list(self.bm.faces)
        inward = {v: v.co - v.normal * THICK * v.calc_shell_factor() for v in self.bm.verts}
        twin = {v: self.bm.verts.new(place) for v, place in inward.items()}
        rims = [loop for face in outer for loop in face.loops if loop.edge.is_boundary]
        for face in outer:
            self._inner(face, twin)
        for loop in rims:
            self._rim(loop.vert, loop.link_loop_next.vert, twin)
        self.bm.loops.layers.uv.remove(self.bm.loops.layers.uv["place"])
        self.bm.faces.layers.int.remove(self.bm.faces.layers.int["panel"])
        part = Part()
        part.bm.free()
        part.bm = self.bm
        part.turned_layer()
        part.slot(TEXTURE)
        return part

    def _inner(self, face: bmesh.types.BMFace, twin: dict[bmesh.types.BMVert, bmesh.types.BMVert]) -> None:
        inside, (wide, high) = REGIONS["inside"], self.sizes[face[self.panel]]
        spots = [(twin[loop.vert], loop[self.place].uv.copy()) for loop in reversed(face.loops)]
        made = self.bm.faces.new([vert for vert, _ in spots])
        for loop, (_, (across, down)) in zip(made.loops, spots):
            loop[self.uv].uv = inside.uv(_mirrored(across, wide, inside.w), _mirrored(down, high, inside.h))

    def _rim(self, a: bmesh.types.BMVert, b: bmesh.types.BMVert, twin: dict[bmesh.types.BMVert, bmesh.types.BMVert]) -> None:
        cut, length = REGIONS["cut"], (b.co - a.co).length
        made = self.bm.faces.new((b, a, twin[a], twin[b]))
        for loop, (along, deep) in zip(made.loops, ((length, 0.0), (0.0, 0.0), (0.0, cut.h), (length, cut.h))):
            loop[self.uv].uv = cut.uv(along, deep)


def _even(count: float) -> int:
    return 2 * max(1, round(count / 2))


def _mirrored(at: float, length: float, room: float) -> float:
    """A long side folds back at its middle to fit the sheet's patch of plain board."""
    return at if length <= room else min(at, length - at) * min(1.0, 2 * room / length)


def torn(part: Part, corner: Vector, across: Vector, down: Vector, outline: Sequence[Point2], depth: float, seed: int) -> Part:
    """Cut a ragged piece out; the outline is in metres across and down from the corner."""
    random, spots = np.random.default_rng(seed), []
    for a, b in zip(outline, [*outline[1:], outline[0]]):
        count = max(1, round(math.dist(a, b) / TOOTH))
        spots += [Vector(a).lerp(Vector(b), i / count) + (Vector(random.normal(0, JAGGED, 2)) if i else Vector((0, 0))) for i in range(count)]
    through = across.cross(down).normalized() * depth
    cutter, cut = Part(), REGIONS["cut"]
    cutter.prism([corner + across * p.x + down * p.y - through for p in spots], through * 2, TEXTURE)
    layer = cutter.bm.loops.layers.uv.new("UVMap")
    for face in cutter.bm.faces:
        for loop in face.loops:
            loop[layer].uv = cut.uv(0.0, cut.h * 0.5)
    left = subtract(part, cutter)
    _corrugate(left, through.normalized())
    return left


def _corrugate(part: Part, through: Vector) -> None:
    """Lay the sheet's strip of cut board on the faces a cutter left, which it marked with one single spot."""
    cut, layer = REGIONS["cut"], part.bm.loops.layers.uv.active
    mark = Vector(cut.uv(0.0, cut.h * 0.5))
    for face in part.bm.faces:
        if any((loop[layer].uv - mark).length > 1e-5 for loop in face.loops):
            continue
        run = face.normal.cross(through).normalized()
        along, deep = [loop.vert.co.dot(run) for loop in face.loops], [loop.vert.co.dot(through) for loop in face.loops]
        start = sum(face.calc_center_median()) % (cut.w - TOOTH * 3)
        for loop, a, d in zip(face.loops, along, deep):
            loop[layer].uv = cut.uv(start + a - min(along), cut.h * (d - min(deep)) / max(max(deep) - min(deep), 1e-6))


def build_body() -> Part:
    up, down = Vector((-SIDE, FRONT, ROOF)), -Z
    board = Board()
    board.add(REGIONS["top"], flat(Vector((SIDE, BACK, ROOF)), -X, Y))
    board.add(REGIONS["side"], flat(up, -Y, down))
    board.add(REGIONS["side"], flat(Vector((SIDE, BACK, ROOF)), Y, down))
    board.add(REGIONS["back"], flat(Vector((-SIDE, BACK, ROOF)), X, down))
    board.add(REGIONS["top"], flat(Vector((-SIDE, BACK, FLOOR)), X, Y))
    body = torn(board.solid(), up, X, -Y, ((0.95, -0.1), (1.55, -0.1), (1.38, 0.30), (1.30, 0.62), (1.18, 0.36)), 0.25, seed=3)
    hole = ((1.02, 0.42), (1.38, 0.36), (1.86, 0.44), (1.98, 0.62), (1.62, 0.74), (1.30, 0.70), (1.06, 0.62))
    return torn(body, Vector((-SIDE, BACK, ROOF)), Y, down, hole, 0.25, seed=8)


def _flap(region: str, corner: Vector, across: Vector, out: Vector, curl: float, ripple: float) -> Part:
    board = Board()
    board.add(REGIONS[region], folded_out(corner, across, out, curl, ripple), FLAP_STEP)
    return board.solid()


def build_flaps() -> Part:
    raised, left_out = Vector((0, 0.62, 0.80)).normalized(), Vector((-0.86, 0.50, 0)).normalized()
    top = _flap("flap_top", Vector((SIDE, FRONT, ROOF)), -X, raised, -0.9, 0.030)
    top = torn(top, Vector((SIDE, FRONT, ROOF)), -X, raised, ((-0.2, -0.05), (1.25, -0.05), (1.05, 0.16), (1.12, 0.36), (0.86, 0.7), (-0.2, 0.7)), 1.0, seed=5)
    left = _flap("flap_left", Vector((-SIDE, FRONT, ROOF)), -Z, left_out, 0.5, 0.030)
    left = torn(left, Vector((-SIDE, FRONT, ROOF)), -Z, left_out, ((0.30, 0.40), (0.62, 0.20), (0.95, 0.44), (0.95, 0.8), (0.30, 0.8)), 1.0, seed=11)
    flaps = _flap("flap_top", Vector((-SIDE, FRONT, FLOOR)), X, Vector((0, 1, 0.02)), -0.10, 0.012)
    for other in (top, left, _flap("flap_right", Vector((SIDE, FRONT, FLOOR)), Z, Vector((0.95, 0.12, 0)), -0.7, 0.030)):
        flaps.add(other)
    return flaps


def build_tape(skin: bmesh.types.BMesh, materials: Sequence[str]) -> Part:
    """Strips of duct tape on the box's sides, following their dents."""
    tape = Part()
    decals, strip = DrapedDecals(tape, skin, materials), REGIONS["duct_tape"]
    for way, middle, lean in ((-1, (0.35, 0.48), 8.0), (-1, (0.37, 0.46), 97.0), (1, (-0.02, 0.33), 78.0)):
        half_w, half_h = 0.33 if way < 0 else 0.45, strip.h / 2
        frame = Frame(Vector((way * SIDE, middle[0], middle[1])), Y * way, Z)
        turn = math.radians(lean)
        corners = ((-half_w, -half_h), (half_w, -half_h * 0.9), (half_w * 0.97, half_h), (-half_w * 0.98, half_h * 0.92))
        piece = [(x * math.cos(turn) - y * math.sin(turn), x * math.sin(turn) + y * math.cos(turn)) for x, y in corners]
        lift = TAPE_LIFT * (2 if lean > 90 else 1)                  # it lies over the strip before it
        decals.drape(frame, piece, [strip.uv(x + strip.w / 2, strip.h / 2 - y) for x, y in corners], TEXTURE, lift=lift)
    return tape
