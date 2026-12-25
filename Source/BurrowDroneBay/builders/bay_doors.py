"""The two bay doors, shut. They meet along a stepped line: the upper one reaches down in the middle, the lower one up at its sides.

Their plates take the shape and the wide 45 degree edge of the torpedo launcher's hatch. Drawn on each door's own board: right
along the door, up from the middle of the opening to the hinge, zero depth on the hinge's plane.
"""
import math
from collections.abc import Sequence
from dataclasses import dataclass

import bmesh
from mathutils import Matrix, Vector

import bay
import kitbash
from bay_shapes import X, Y, Z, band, cut_corners, fillet, hatch, mirrored, recess, rect, stripes
from common import BLACK, HULL, PAINT, STEEL, UNDER, Part, Point2, shrink, subtract
from decals import TRIANGLE_H, TRIANGLE_IN, DrapedDecals, FlatDecals, Frame
from finish import bevelled

WIDE, TALL = bay.MOUTH_W - 0.05, bay.MOUTH_H - 0.05        # half width; from the middle of the opening past the hinge
STEP_IN, STEP_OUT, STEP = 1.43, 1.75, 0.16  # the meeting line runs this far below the middle inside, above it outside
CORNER = 0.100                              # the doors' own corners, following the frame's; any tighter leaves its chamfers no room
GAP, SPLIT = 0.003, 0.023                   # half the gap between the back plates, and between the armour plates
BEVEL = 0.008                               # comes off every sharp edge
SKIN_IN, SKIN_OUT = 0.005, 0.055            # the dark back plate
EDGE = 0.045                                # the hatch's own chamfer
NOTCH, THROUGH = 0.162, 0.142               # half width of the cut round each hinge, and of its part that goes right through
LEAF_END, LEAF_FLOOR, NOTCH_LOW = 0.625, 0.075, 0.985       # the hinge's leaf lies in the cut down to the first; from the last up it goes right through
SHOULDER = ((1.040, 0.192), (1.144, 0.088), (1.300, 0.088), (1.300, 0.300), (1.040, 0.300))      # cut off along the top, so the door swings under the roof's lip
COLOR, DARK = "Atlas3_Colorable", "Atlas3_Darker"
YELLOW = "PaintedMetal_Yellow"


@dataclass(frozen=True)
class Armour:
    """One armour plate: its outline, how each corner is rounded, and how far out it stands."""
    outline: list[Point2]
    radii: list[float]
    top: float


# The gaps between the plates are one width and meet at two points a side: where the line steps up, and where it steps down.
UPPER_MIDDLE = Armour([(-STEP_IN, -STEP), (STEP_IN, -STEP), (STEP_OUT, STEP), (STEP_OUT, TALL), (-STEP_OUT, TALL), (-STEP_OUT, STEP)], [0.0] * 6, 0.190)
UPPER_SIDE = Armour([(STEP_OUT, STEP), (WIDE, STEP), (WIDE, TALL), (STEP_OUT, TALL)], [0.0, 0.0, CORNER, 0.0], 0.160)
LOWER_MIDDLE = Armour([(-STEP_IN, STEP), (STEP_IN, STEP), (STEP_IN, TALL), (-STEP_IN, TALL)], [0.0] * 4, 0.150)
LOWER_SIDE = Armour([(STEP_OUT, -STEP), (WIDE, -STEP), (WIDE, TALL), (STEP_IN, TALL), (STEP_IN, STEP)], [0.0, 0.0, CORNER, 0.0, 0.0], 0.165)

LINE_TOP = TALL - SPLIT + 0.0005             # the panel lines run on over the shoulder to the plates' ends
PLATE_X = 0.52                               # half width of the plate outlined between the two middle hinges
BESIDE = 0.117                               # on the middle plates one line follows every edge, the latch's pocket too, this far in
POCKET_X, POCKET_CUT, POCKET_UP, POCKET_LOW = 0.68, 0.12, 0.10, 0.56          # the latch's pocket: half width, corner cuts, its reach on either door
LOCK_UP = cut_corners(-POCKET_X, -0.30, POCKET_X, POCKET_UP, (0.0, 0.0, POCKET_CUT, POCKET_CUT))      # the latch's pocket, across the line
LOCK_LOW = cut_corners(-POCKET_X, 0.02, POCKET_X, POCKET_LOW, (0.0, 0.0, POCKET_CUT, POCKET_CUT))
WARNING = 0.060                             # the warning stripes over and under the latch, midway between its pocket and the line beside it
LOCK_FLOOR = 0.034                          # well into the back plate, right through the armour
FOOT = LOCK_FLOOR - 0.006                   # what stands on that floor starts this deep
CLAWS = (-0.38, 0.38)
SHAFT_Y, SHAFT_D = 0.360, 0.125             # the shaft the claws turn on, on the lower door's board
KEEPER_Y, KEEPER_D = -0.045, 0.115          # the bar they catch, on the upper door's
CLAW = ((0.405, 0.095), (0.417, 0.125), (0.405, 0.155), (0.385, 0.176), (0.355, 0.184), (0.100, 0.188), (0.010, 0.188), (-0.028, 0.173), (-0.038, 0.145),
        (-0.032, 0.100), (-0.012, 0.084), (0.012, 0.087), (0.021, 0.100), (0.021, 0.122), (0.033, 0.137), (0.060, 0.137), (0.077, 0.124), (0.090, 0.104),
        (0.105, 0.094), (0.290, 0.086), (0.345, 0.068), (0.380, 0.076))
CLAW_W = 0.075                              # half width
RELEASED_DEG = 25.0                         # how far the claws swing off their bars before the doors part
LUG = ((0.265, FOOT), (0.455, FOOT), (0.455, 0.085), (0.415, 0.160), (0.385, 0.176), (0.335, 0.176), (0.305, 0.160), (0.265, 0.085))
KEEPER_LUG = ((-0.110, FOOT), (0.055, FOOT), (0.055, 0.085), (-0.015, 0.140), (-0.032, 0.148), (-0.058, 0.148), (-0.075, 0.140), (-0.110, 0.100))

HANDLE_AT, HANDLE_HALF = (bay.HINGES[-1], 0.26), 0.205        # the hatch's square pocket, in line with the outer hinge
HANDLE = ((-0.135, -0.004), (-0.122, 0.014), (-0.122, 0.082), (-0.100, 0.104), (0.100, 0.104), (0.122, 0.082), (0.122, 0.014), (0.135, -0.004),
          (0.088, -0.004), (0.088, 0.056), (0.072, 0.072), (-0.072, 0.072), (-0.088, 0.056), (-0.088, -0.004))


def board(upper: bool, depth: float = 0.0) -> Frame:
    way = 1 if upper else -1
    return Frame(Vector((0, bay.HINGE_Y + depth, 0)), X * -way, Z * way)


def build_door(upper: bool) -> dict[str, Part]:
    """One shut door in block coordinates."""
    pieces = (UPPER_MIDDLE, UPPER_SIDE) if upper else (LOWER_MIDDLE, LOWER_SIDE)
    solid, armour = _skin(upper), Part()
    for piece in pieces:
        for outline, radii in _both_sides(piece):
            part = Part()
            hatch(part, board(upper), shrink(fillet(outline, radii), SPLIT), SKIN_OUT - 0.010, piece.top, EDGE)
            armour.add(part)
    solid.add(subtract(armour, _notches(upper)))
    solid = bevelled(subtract(solid, _cuts(upper)), BEVEL)
    if not upper:
        _stripe_sides(solid)
    parts = {"Door": solid, "Works": _keepers() if upper else _latch_seat(), "Kit": _hinges(upper)[0]}
    return parts if upper else parts | {"Latch": _latch()}


def _stripe_sides(solid: Part) -> None:
    """Two black bands over each side plate, clear of the handle's pocket, mirrored left and right."""
    paint = solid.slot(PAINT)
    for way in (1, -1):
        stripes(solid, Vector((way * 1.59, 0, 0)), Vector((way, 0, -1)), ((0.18, 0.38), (0.48, 0.58)), BLACK,
                on=lambda face: face.material_index == paint and way * face.calc_center_median().x > STEP_IN)


def build_marks(upper: bool, skin: bmesh.types.BMesh, materials: Sequence[str]) -> Part:
    """The door's decals; the skin is its finished armour, bevels and all."""
    marks = _hinges(upper)[1]
    decals = FlatDecals(marks)
    (_mark_upper if upper else _mark_lower)(decals, DrapedDecals(marks, skin, materials))
    _mark_inside(decals, upper)
    return marks


def _both_sides(piece: Armour) -> list[tuple[list[Point2], list[float]]]:
    """A middle plate once, a side plate on both sides."""
    if piece.outline[0][0] < 0:
        return [(piece.outline, piece.radii)]
    return [(piece.outline, piece.radii), (mirrored(piece.outline), piece.radii[::-1])]


def _skin(upper: bool) -> Part:
    """The dark back plate, its edge along the stepped meeting line, with a raised seat under each hinge's leaf."""
    low, high = (-STEP, STEP) if upper else (STEP, -STEP)
    outline = [(-WIDE, high), (-STEP_OUT, high), (-STEP_IN, low), (STEP_IN, low), (STEP_OUT, high), (WIDE, high), (WIDE, TALL), (-WIDE, TALL)]
    shape = shrink(fillet(outline, [0.0, 0.02, 0.02, 0.02, 0.02, 0.0, CORNER, CORNER]), GAP)
    part = Part()
    face = board(upper)
    part.prism([face.at(x, y, SKIN_IN) for x, y in shape], Y * (SKIN_OUT - SKIN_IN), HULL)
    for x in bay.HINGES:
        part.box(*_span(face.at(x - NOTCH, LEAF_END, SKIN_OUT - 0.005), face.at(x + NOTCH, TALL - GAP, LEAF_FLOOR)), HULL)
    return part


def _notches(upper: bool) -> Part:
    """The cuts in the armour round the hinges, right through it; their walls take the player's paint."""
    cutter, face = Part(), board(upper)
    for x in bay.HINGES:
        cutter.box(*_span(face.at(x - NOTCH, LEAF_END, 0.0), face.at(x + NOTCH, TALL + 0.1, 0.30)), PAINT)
    return cutter


def _cuts(upper: bool) -> Part:
    cutter = Part()
    face = board(upper)
    middle, wing = (UPPER_MIDDLE, UPPER_SIDE) if upper else (LOWER_MIDDLE, LOWER_SIDE)
    cutter.prism([face.at(-WIDE - 0.1, y, d) for y, d in SHOULDER], X * face.right.x * 2 * (WIDE + 0.1), PAINT)
    for x in bay.HINGES:
        cutter.box(*_span(face.at(x - THROUGH, NOTCH_LOW, -0.05), face.at(x + THROUGH, TALL + 0.1, LEAF_FLOOR + 0.02)), HULL)
    recess(cutter, board(upper, middle.top), LOCK_UP if upper else LOCK_LOW, middle.top - LOCK_FLOOR, UNDER, PAINT, draft=0.030)
    if not upper:
        for way in (1, -1):
            pocket = Frame(face.at(way * HANDLE_AT[0], HANDLE_AT[1], wing.top), face.right, face.up)
            recess(cutter, pocket, fillet(rect(-HANDLE_HALF, -HANDLE_HALF, HANDLE_HALF, HANDLE_HALF), 0.05), 0.095, PAINT, PAINT, draft=0.022)
    inside = _inside(upper)
    for outline in _inside_panels(upper):
        recess(cutter, inside, fillet(outline, 0.06), 0.018, UNDER, HULL)
    return cutter


def _span(a: Vector, b: Vector) -> tuple[tuple[float, ...], tuple[float, ...]]:
    return tuple(map(min, a, b)), tuple(map(max, a, b))


def _inside(upper: bool) -> Frame:
    """The board on the door's inner face; up still points to the hinge."""
    way = 1 if upper else -1
    return Frame(Vector((0, bay.HINGE_Y + SKIN_IN, 0)), X * way, Z * way)


def _inside_panels(upper: bool) -> list[list[Point2]]:
    low = 0.02 if upper else 0.24
    half, end = 1.24, WIDE - 0.15
    wing = [(1.92, 0.24), (end, 0.24), (end, 0.84), (1.92, 0.84)] if upper else [(1.92, -0.04), (end, -0.04), (end, 0.84), (1.60, 0.84), (1.60, 0.28)]
    return [rect(-half, low, -0.06, 0.84), rect(0.06, low, half, 0.84), wing, mirrored(wing)]


def _hinges(upper: bool) -> tuple[Part, Part]:
    """The drill's hinges: barrel and leaf, and the marks on them."""
    kit, marks = Part(), Part()
    for part in (kit, marks):
        part.bm.loops.layers.uv.verify()
    solid, sleeve = kitbash.build_hinge()
    for x in bay.HINGES:
        place = Frame(board(upper).at(x, bay.HINGE_Z), board(upper).right, board(upper).up).matrix
        kit.add(solid, place)
        marks.add(sleeve, place)
    return kit, marks


def _bar(part: Part, face: Frame, profile: Sequence[Point2], middle: float, half: float, material: str) -> None:
    """A profile drawn up and out, drawn out along the door."""
    part.prism([face.at(middle - half, y, d) for y, d in profile], face.right * 2 * half, material)


def _lip(part: Part, upper: bool, path: Sequence[Point2]) -> None:
    """A seal behind the meeting line, on the door whose edge swings out slower there, so the other one leaves it freely."""
    face, outline = board(upper), band(path, 0.036)
    part.turned(part.loft([[face.at(x, y, d) for x, y in outline] for d in (-0.008, SKIN_IN - 0.001)], UNDER))


def _keepers() -> Part:
    """On the upper door: for each claw a steel bar between two lugs, and the seals over the wings' edges."""
    part, face = Part(), board(True)
    slant = [(1.593, 0.003), (STEP_OUT, STEP), (3.455, STEP)]
    for path in (slant, mirrored(slant)):
        _lip(part, True, path)
    for x in CLAWS:
        for side in (1, -1):
            _bar(part, face, KEEPER_LUG, x + side * 0.112, 0.017, HULL)
        part.rod(face.at(x - 0.112, KEEPER_Y, KEEPER_D), face.at(x + 0.112, KEEPER_Y, KEEPER_D), 0.020, STEEL, sides=12)
    return part


def _latch_seat() -> Part:
    """On the lower door: the lugs the claws' shaft turns in, the drive that turns it, the two handles, and the middle's seal."""
    part, face = Part(), board(False)
    _lip(part, False, [(-1.587, 0.003), (-STEP_IN, STEP), (STEP_IN, STEP), (1.587, 0.003)])
    for x in CLAWS:
        part.box(*_span(face.at(x - 0.150, 0.245, FOOT), face.at(x + 0.150, 0.475, LOCK_FLOOR + 0.014)), HULL)
        for side in (1, -1):
            _bar(part, face, LUG, x + side * 0.102, 0.019, HULL)
    part.box(*_span(face.at(-0.150, 0.255, FOOT), face.at(0.150, 0.465, 0.082)), HULL)
    drive = [(-0.140, 0.040, HULL), (-0.134, 0.066, HULL), (-0.100, 0.066, HULL), (-0.094, 0.056, STEEL), (-0.076, 0.056, HULL), (-0.070, 0.062, HULL)]
    drive += [(-along, r, material) for (along, r, _), material in zip(drive[::-1], (HULL, STEEL, HULL, HULL, HULL, HULL))]
    part.lathe(face.at(0, SHAFT_Y, SHAFT_D), face.right, drive, sides=16)
    for x in (-0.045, 0.045):                   # its two pressure lines, into the pocket's wall
        part.tube([face.at(x, y, d) for y, d in ((0.405, 0.100), (0.440, 0.108), (0.475, 0.098), (0.505, 0.082), (0.585, 0.082))], 0.012, BLACK, sides=8)
    for way in (1, -1):
        part.prism([face.at(way * HANDLE_AT[0] + a, HANDLE_AT[1] - 0.021, LOWER_SIDE.top - 0.095 + d) for a, d in HANDLE], face.up * 0.042, BLACK)
    return part


def _latch() -> Part:
    """What turns to let the doors go: a shaft with two claws, each hooked over its keeper on the other door."""
    face = board(False)
    claws, grooves = Part(), Part()
    for x in CLAWS:
        _bar(claws, face, CLAW, x, CLAW_W, YELLOW)
        grooves.box(*_span(face.at(x - 0.032, 0.075, 0.170), face.at(x + 0.032, 0.300, 0.250)), YELLOW)
    part = subtract(claws, grooves)
    part.rod(face.at(-0.535, SHAFT_Y, SHAFT_D), face.at(0.535, SHAFT_Y, SHAFT_D), 0.024, STEEL, sides=12)
    for way in (1, -1):
        part.rod(face.at(way * 0.507, SHAFT_Y, SHAFT_D), face.at(way * 0.530, SHAFT_Y, SHAFT_D), 0.042, BLACK, sides=6, flats=True)
    return part


def latch_pivot() -> Vector:
    """The middle of the shaft it turns on, in block coordinates with the doors shut."""
    return board(False).at(0, SHAFT_Y, SHAFT_D)


def latch_matrix(released_deg: float) -> Matrix:
    """The latch turned about its shaft, outwards from its keepers, in block coordinates with the doors shut."""
    pivot = latch_pivot()
    return Matrix.Translation(pivot) @ Matrix.Rotation(-math.radians(released_deg), 4, 'X') @ Matrix.Translation(-pivot)


def _both_ways(half: Sequence[Point2]) -> tuple[list[Point2], bool]:
    """One open line from its right half."""
    return [*half, *((-x, y) for x, y in reversed(half))], False


def _round_pocket(low: float | None, edge: float) -> tuple[Point2, Point2]:
    """Where the line beside the latch's pocket turns along its cut corner, and where it turns again along its far edge. It comes
    from below at a level, or up along the pocket's side."""
    cut = POCKET_X - POCKET_CUT + edge + math.sqrt(2) * BESIDE          # x + y along the cut corner's line
    first = (cut - low, low) if low is not None else (POCKET_X + BESIDE, cut - POCKET_X - BESIDE)
    return first, (cut - edge - BESIDE, edge + BESIDE)


def _over_end(d: DrapedDecals, upper: bool, places: Sequence[float]) -> None:
    """Carry the lines down the plates' ends beside the hinges, to the back plate."""
    face = board(upper)
    end = Frame(face.at(0, TALL, 0), -face.right, face.normal)
    d.lines(end, [([(-x, SKIN_OUT + 0.0005), (-x, 0.130)], False) for x in places], facing=0.9)


def _mark_upper(m: FlatDecals, d: DrapedDecals) -> None:
    middle, wing, end = board(True, UPPER_MIDDLE.top), board(True, UPPER_SIDE.top), WIDE - 0.14
    corner, over = _round_pocket(-0.02, POCKET_UP)
    lines = [_both_ways([(1.61, LINE_TOP), (1.61, 0.218), (1.372, -0.02), corner, over])]
    for way in (1, -1):
        lines += [([(way * PLATE_X, over[1]), (way * PLATE_X, LINE_TOP)], False),
                  ([(way * 1.89, LINE_TOP), (way * 1.89, 0.30), (way * end, 0.30), (way * end, LINE_TOP)], False)]
    d.lines(middle, lines)
    _over_end(d, True, [way * x for x in (PLATE_X, 1.61, 1.89, end) for way in (1, -1)])
    for way in (1, -1):
        for y in (0.295, 0.96):
            for x in (0.44, 0.60, 1.53):
                m.bolt(middle, way * x, y, COLOR)
        for y in (0.38, 0.96):
            for x in (1.97, end - 0.08):
                m.bolt(wing, way * x, y, COLOR)
        m.triangles(middle, way * (corner[0] + 1.372) / 2, -0.02 + TRIANGLE_IN + TRIANGLE_H / 2, 5, COLOR)          # fills the foot of its panel
    m.mark(middle, 0.0, 0.63, 0.42, 41, "Atlas2")
    m.hazard(middle, -0.50, 0.50, POCKET_UP + BESIDE / 2, WARNING)


def _mark_lower(m: FlatDecals, d: DrapedDecals) -> None:
    middle, wing, end = board(False, LOWER_MIDDLE.top), board(False, LOWER_SIDE.top), WIDE - 0.14
    top, side = STEP + SPLIT + BESIDE, STEP_IN - SPLIT - BESIDE
    beside = POCKET_X + BESIDE
    corner, under = _round_pocket(None, POCKET_LOW)
    lines = [_both_ways([(side, LINE_TOP), (side, top), (beside, top), (beside, corner[1]), under])]
    x, y = HANDLE_AT
    for way in (1, -1):
        lines.append(([(way * PLATE_X, under[1]), (way * PLATE_X, LINE_TOP)], False))
        lines += [([(way * 1.57, LINE_TOP), (way * 1.57, 0.218), (way * 1.808, -0.02), (way * end, -0.02), (way * end, LINE_TOP)], False),
                  ([(way * (x - 0.30), -0.02), (way * (x - 0.30), y + 0.18), (way * (x - 0.18), y + 0.30), (way * (x + 0.18), y + 0.30), (way * (x + 0.30), y + 0.18), (way * (x + 0.30), -0.02)], False)]
    d.lines(wing, lines)
    _over_end(d, False, [way * x for x in (PLATE_X, side, 1.57, end) for way in (1, -1)])
    for way in (1, -1):
        for px, py in ((1.21, 0.96), (0.60, 0.96), (0.44, 0.755), (0.44, 0.96)):
            m.bolt(middle, way * px, py, COLOR)
        for px, py in ((1.68, 0.96), (end - 0.08, 0.96), (end - 0.08, 0.06)):
            m.bolt(wing, way * px, py, COLOR)
        for px in (-0.245, 0.245):
            m.bolt(wing, way * (x + px), 0.07, COLOR)
        m.black_stripes(wing, way * x, 0.018, 0.036, 3)
        m.text(wing.upside_down, (-way * x, -0.508), "DOOR RELEASE", 0.032)          # this door's board hangs upside down; lettering must not
    m.hazard(middle, -0.50, 0.50, POCKET_LOW + BESIDE / 2, WARNING)
    m.mark(middle.upside_down, -(beside + side) / 2, -0.42, 0.180, 17, "Atlas2")


def _mark_inside(m: FlatDecals, upper: bool) -> None:
    inside = _inside(upper)
    for way in (1, -1):
        m.bolt(inside, way * (WIDE - 0.10), 0.90, DARK)
        m.bolt(inside, way * 1.58 if upper else way * 1.42, 0.90, DARK)
    if not upper:
        m.hazard(inside, -1.24, 1.24, 0.207, 0.050)
