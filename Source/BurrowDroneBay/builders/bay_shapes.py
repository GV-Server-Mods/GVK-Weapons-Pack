"""Outlines and solids for the bay: rounded corners in Keen's even steps, soft-edged plates, recesses and channels."""
import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass

import bmesh
from mathutils import Vector

from common import HULL, LIGHT, PAINT, UNDER, Part, Point2, light_uv, shrink, subtract
from decals import FlatDecals, Frame

X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
STEP = math.radians(22.5)                   # Keen turns a round in equal steps of this
FACET = 0.0398                              # a step wider than this shades like a smeared flat, so a big round takes more of them
ROUND = ((0.0, 0.801), (0.152, 0.4335), (0.4335, 0.152), (0.801, 0.0))      # a three-facet round: in from the side, down from the top
ABOVE = 0.10                                # how far a cutter stands clear of the face it cuts
MESH_UV = (0.2570, 0.0030, 0.3680, 0.1840)  # Atlas3 #46 with half a gap all round, so its tiles join
GRATING_M, GRATING_D = 2.3, 0.013             # the catwalk block's own scale, and how far the sheet lies under its rim's foot
MESH_HOLES, HOLE_STEP = (6, 10), (0.0210, 0.02055)            # in one tile; metres from hole to hole, as on the Prototech Drill


def fillet(outline: Sequence[Point2], radius: float | Sequence[float]) -> list[Point2]:
    """Round an outline's corners, each to the one radius or to its own."""
    count = len(outline)
    radii = [radius] * count if isinstance(radius, (int, float)) else list(radius)
    points = []
    for i, r in enumerate(radii):
        corner = Vector(outline[i])
        before, after = (corner - Vector(outline[i - 1])).normalized(), (Vector(outline[(i + 1) % count]) - corner).normalized()
        turn = math.atan2(before.x * after.y - before.y * after.x, before.dot(after))
        steps = max(1, round(abs(turn) / STEP))
        if r <= 0 or steps == 1:
            points.append(tuple(corner))
            continue
        steps = max(steps, math.ceil(abs(turn) / (2 * math.atan(FACET / 2 / r))))
        start = corner - before * r * math.tan(abs(turn) / 2)
        way = math.copysign(1.0, turn)
        middle = start + Vector((-before.y, before.x)) * r * way
        step = turn / steps
        arm = (start - middle) / math.cos(step / 2)
        for k in range(steps):
            a = (k + 0.5) * step
            points.append(tuple(middle + Vector((arm.x * math.cos(a) - arm.y * math.sin(a), arm.x * math.sin(a) + arm.y * math.cos(a)))))
    return points


def halfway(profile: Sequence[Point2]) -> float:
    """How far in from both faces a rounded edge crosses its corner's diagonal; the profile gives each point's way in from either face."""
    for (a, b), (c, d) in zip(profile, profile[1:]):
        if a - b <= 0 <= c - d:
            return a + (c - a) * (b - a) / ((b - a) + (c - d))
    raise ValueError("the profile never crosses the diagonal")


def curve(points: Sequence[Sequence[float]], steps: int) -> list[Vector]:
    """A smooth path through the points, each stretch in this many steps."""
    path = [Vector(p) for p in points]
    path = [path[0] * 2 - path[1], *path, path[-1] * 2 - path[-2]]
    smooth = [path[1]]
    for a, b, c, d in zip(path, path[1:], path[2:], path[3:]):
        for t in (k / steps for k in range(1, steps + 1)):
            smooth.append((b * 2 + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * t * t + (b * 3 - a - c * 3 + d) * t ** 3) / 2)
    return smooth


def rect(x0: float, y0: float, x1: float, y1: float) -> list[Point2]:
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def mirrored(outline: Sequence[Point2]) -> list[Point2]:
    """The outline flipped left to right, still counter-clockwise."""
    return [(-x, y) for x, y in reversed(outline)]


def band(path: Sequence[Point2], width: float) -> list[Point2]:
    """The outline of a strip of even width along a bent path."""
    points = [Vector(p) for p in path]
    ahead = [(b - a).normalized() for a, b in zip(points, points[1:])]
    left, right = [], []
    for i, point in enumerate(points):
        d, e = ahead[max(i - 1, 0)], ahead[min(i, len(ahead) - 1)]
        n = Vector((-d.y, d.x)) + Vector((-e.y, e.x))
        n = n * width / n.length_squared
        left.append(tuple(point + n))
        right.append(tuple(point - n))
    return right + left[::-1]


def clip(outline: Sequence[Point2], point: Point2, inward: Point2, gap: float = 0.0) -> list[Point2]:
    """The part of an outline on the inward side of a line, kept a gap away from it."""
    n = Vector(inward).normalized()
    heights = [(Vector(p) - Vector(point)).dot(n) - gap for p in outline]
    kept = []
    for i, p in enumerate(outline):
        j = (i + 1) % len(outline)
        if heights[i] >= 0:
            kept.append(tuple(p))
        if heights[i] * heights[j] < 0:
            kept.append(tuple(Vector(p).lerp(Vector(outline[j]), heights[i] / (heights[i] - heights[j]))))
    return kept


def plate(part: Part, frame: Frame, outline: Sequence[Point2], base: float, top: float, edge: float,
          material: str = PAINT) -> list[bmesh.types.BMFace]:
    """An armour plate from base to top off the frame, its upper edge a soft round."""
    rings = [[frame.at(x, y, base) for x, y in outline]]
    for inward, down in ROUND:
        rings.append([frame.at(x, y, top - down * edge) for x, y in shrink(outline, inward * edge)])
    return part.loft(rings, material)


def hatch(part: Part, frame: Frame, outline: Sequence[Point2], base: float, top: float, edge: float, material: str = PAINT) -> None:
    """An armour plate with one wide 45 degree edge, like the torpedo launcher's hatch."""
    rings = [(outline, base), (outline, top - edge), (shrink(outline, edge), top)]
    part.loft([[frame.at(x, y, height) for x, y in ring] for ring, height in rings], material)


def cut_corners(x0: float, y0: float, x1: float, y1: float, cuts: Sequence[float]) -> list[Point2]:
    """A rectangle with 45 degree corners of their own sizes: lower left, lower right, upper right, upper left."""
    a, b, c, d = cuts
    corners = [(x0, y0 + a), (x0 + a, y0), (x1 - b, y0), (x1, y0 + b), (x1, y1 - c), (x1 - c, y1), (x0 + d, y1), (x0, y1 - d)]
    return [p for i, p in enumerate(corners) if p != corners[i - 1]]


@dataclass(frozen=True)
class Block:
    """A block left standing in a recess, its sides leaning out towards its foot."""
    top: Sequence[Point2]                   # its outline at the height of its top
    sunk: float                             # its top below the face; none for one level with it
    slope: float                            # how far its sides lean out per metre down


@dataclass(frozen=True)
class Ribbed:
    """A recess with leaning walls, crossed by tapered ribs, after the back of Keen's Prototech Drill."""
    outline: Sequence[Point2]                # at the face, counter-clockwise
    depth: float
    slope: float                            # how far the walls lean in over the depth
    ribs: Sequence[tuple[Point2, Point2]]   # each along its middle; may run on past the walls
    foot: float = 0.110                     # half width of a rib at the floor
    crest: float = 0.020                    # and at its top
    sunk: float = 0.020                     # the ribs' tops below the face
    blocks: Sequence["Block"] = ()          # what stays standing where ribs meet

    @property
    def floor(self) -> list[Point2]:
        return shrink(self.outline, self.slope)


def ribbed(cutter: Part, frame: Frame, field: Ribbed, material: str = HULL) -> None:
    """Add the recess to a cutter; its ribs and blocks stay standing."""
    low, under = -field.depth, 0.02
    pocket, solid = Part(), Part()
    mouth = shrink(field.outline, -field.slope * ABOVE / field.depth)
    pocket.loft([[frame.at(x, y, d) for x, y in ring] for ring, d in ((mouth, ABOVE), (field.floor, low))], material)
    steep = (field.foot - field.crest) / (field.depth - field.sunk)
    section = [(-field.foot - steep * under, low - under), (field.foot + steep * under, low - under), (field.crest, -field.sunk), (-field.crest, -field.sunk)]
    for a, b in field.ribs:
        start, end = Vector(a), Vector(b)
        along = (end - start).normalized()
        across = Vector((-along.y, along.x))
        solid.loft([[frame.at(*(place + across * off), d) for off, d in section] for place in (start, end)], material)
    for block in field.blocks:
        heights = (low - under, -block.sunk if block.sunk else ABOVE + 0.01)          # past the cutter's top it leaves the face itself
        solid.loft([[frame.at(x, y, d) for x, y in shrink(block.top, block.slope * (d + block.sunk))] for d in heights], material)
    pocket = subtract(pocket, solid)
    cutter.add(pocket)
    pocket.bm.free()


def light(cutter: Part, frame: Frame, outline: Sequence[Point2]) -> None:
    """A plain light for the cutter: a shallow recess whose whole floor glows."""
    cutter.turned(recess(cutter, frame, outline, 0.016, LIGHT, PAINT, draft=0.003))


def light_pocket(half: Point2) -> list[Point2]:
    """The outline of the pocket a white light of this half size sits in."""
    x, y = half[0] + 0.030, half[1] + 0.030
    return cut_corners(-x, -y, x, y, [min(0.05, 0.7 * min(x, y))] * 4)


def light_panel(part: Part, frame: Frame, half: Point2, thick: float = 0.012) -> None:
    """A white light: a low lens on its pocket's floor."""
    layer = part.bm.loops.layers.uv.verify()
    outline = shrink(light_pocket(half), 0.030)
    foot, rim = ([part.bm.verts.new(frame.at(x, y, d)) for x, y in outline] for d in (-0.002, thick))
    faces = [part.bm.faces.new(rim)]
    faces += [part.bm.faces.new([foot[i - 1], foot[i], rim[i], rim[i - 1]]) for i in range(len(outline))]
    for face in faces:
        face.material_index = part.slot(LIGHT)
        for loop in face.loops:
            x, y, d = (axis.dot(loop.vert.co - frame.middle) for axis in (frame.right, frame.up, frame.normal))
            loop[layer].uv = light_uv(x - d / 2, y + d)


PANE = "GlassOutside"


def glazing(part: Part, frame: Frame, outline: Sequence[Point2], section: Sequence[Point2], material: str = HULL) -> None:
    """A window frame round an opening; its section is given counter-clockwise as distances in from the outline and up."""
    rings = [[part.bm.verts.new(frame.at(x, y, up)) for x, y in shrink(outline, inward)] for inward, up in section]
    faces = [part.bm.faces.new((low[k - 1], low[k], high[k], high[k - 1])) for low, high in zip(rings, [*rings[1:], rings[0]]) for k in range(len(outline))]
    for face in faces:
        face.material_index = part.slot(material)
    part.turned(faces)


def pane(part: Part, frame: Frame, outline: Sequence[Point2]) -> None:
    """A sheet of glass facing out, its texture's dusty rim along its longer sides' ends."""
    layer = part.bm.loops.layers.uv.verify()
    face = part.bm.faces.new([part.bm.verts.new(frame.at(x, y)) for x, y in outline])
    face.material_index = part.slot(PANE)
    xs, ys = [x for x, _ in outline], [y for _, y in outline]
    middle, size = ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2), max(max(xs) - min(xs), max(ys) - min(ys))
    for loop, (x, y) in zip(face.loops, outline):
        loop[layer].uv = (0.5 + (x - middle[0]) / size, 0.5 + (y - middle[1]) / size)


def perforated(marks: FlatDecals, frame: Frame, pieces: Sequence[Sequence[Point2]], material: str) -> None:
    """Keen's perforated sheet over one shape made of convex pieces: the drill's own tiles in one grid, cut to the shape.

    The holes move by a hair so a whole number of them fits between the shape's straight sides."""
    u0, v0, u1, v1 = MESH_UV
    left, low = (min(p[k] for piece in pieces for p in piece) for k in (0, 1))
    right, high = (max(p[k] for piece in pieces for p in piece) for k in (0, 1))
    across, up = round((right - left) / HOLE_STEP[0]), round((high - low) / HOLE_STEP[1])
    w, h = (right - left) / across * MESH_HOLES[0], (high - low) / up * MESH_HOLES[1]
    tiles = [(left + i * w, low + j * h) for i in range(math.ceil(across / MESH_HOLES[0])) for j in range(math.ceil(up / MESH_HOLES[1]))]
    for piece in pieces:
        for x, y in tiles:
            tile = rect(x, y, x + w, y + h)
            for a, b in zip(piece, [*piece[1:], piece[0]]):
                tile = clip(tile, a, (a[1] - b[1], b[0] - a[0])) if tile else tile
            if len(tile) > 2:
                marks.face(frame, tile, [(u0 + (px - x) / w * (u1 - u0), v0 + (py - y) / h * (v1 - v0)) for px, py in tile], material)


def grating(marks: FlatDecals, frame: Frame, outline: Sequence[Point2]) -> None:
    """Keen's catwalk grating in bare metal, set into the rim round this convex outline. Its long slots run up the frame, and
    they are open: what lies under it needs a floor of its own."""
    sheet = shrink(outline, 0.009)
    middle = [(min(p[k] for p in sheet) + max(p[k] for p in sheet)) / 2 for k in (0, 1)]
    marks.face(frame, sheet, [tuple(0.5 + (p[k] - middle[k]) / GRATING_M for k in (0, 1)) for p in sheet], "GratingMetallic", lift=-GRATING_D)


def rim(part: Part, frame: Frame, outline: Sequence[Point2], width: float = 0.040, height: float = 0.018) -> None:
    """A dark frame round an opening, reaching a centimetre into it."""
    outer = shrink(outline, -width)
    rings = [(outer, -0.004), (outer, height - 0.008), (shrink(outer, 0.008), height), (outline, height), (shrink(outline, 0.010), height - 0.010), (shrink(outline, 0.010), -0.020)]
    part.turned(part.loft([[frame.at(x, y, up) for x, y in ring] for ring, up in rings], HULL, closed=False))


def recess(cutter: Part, frame: Frame, outline: Sequence[Point2], depth: float, floor: str = HULL, wall: str = PAINT,
           draft: float = 0.012, top: float = 0.0) -> list[bmesh.types.BMFace]:
    """A pocket for the cutter: near upright walls down to a flat floor. Top above zero is under the surface: a cavity."""
    mouth = [frame.at(x, y, -top if top else ABOVE) for x, y in outline]
    low = [frame.at(x, y, -depth) for x, y in shrink(outline, draft)]
    faces = cutter.loft([mouth, low], wall)
    index = cutter.slot(floor)
    for face in faces:
        if all(abs((v.co - frame.middle).dot(frame.normal) + depth) < 1e-4 for v in face.verts):
            face.material_index = index
    return faces


def channel(cutter: Part, frame: Frame, path: Sequence[Point2], width: float, depth: float) -> None:
    """A dark flat-bottomed groove along a bent path, its walls the plates' own colour."""
    low = [frame.at(x, y, -depth) for x, y in band(path, width)]
    cutter.prism(low, frame.normal * (depth + ABOVE), PAINT, UNDER)


def slab(part: Part, half: Point2, ends: Point2, corner: float, edge: float, material: str = PAINT) -> None:
    """A long box along Y: its four long edges rounded large, the rims of its two ends small."""
    w, h = half
    section = fillet(rect(-w, -h, w, h), corner)
    steps = [(ends[0] + down * edge, inward * edge) for inward, down in reversed(ROUND)]
    steps += [(ends[1] - down * edge, inward * edge) for inward, down in ROUND]
    part.loft([[(x, y, z) for x, z in shrink(section, by)] for y, by in steps], material)


def stripes(part: Part, origin: Vector, across: Vector, bands: Sequence[Point2], material: str,
            on: Callable[[bmesh.types.BMFace], bool] = lambda face: True) -> None:
    """Paint bands of another colour over a part, or over some of its faces, each between two distances from the origin.

    After the bevels: a bevel made later pulls each band's edge sideways where it crosses a fold."""
    n = across.normalized()
    for distance in {d for pair in bands for d in pair}:
        faces = [f for f in part.bm.faces if on(f)]
        geometry = [*{v: None for f in faces for v in f.verts}, *{e: None for f in faces for e in f.edges}, *faces]
        bmesh.ops.bisect_plane(part.bm, geom=geometry, dist=1e-5, plane_co=origin + n * distance, plane_no=n)
    index = part.slot(material)
    for face in part.bm.faces:
        if on(face) and any(a < (face.calc_center_median() - origin).dot(n) < b for a, b in bands):
            face.material_index = index
