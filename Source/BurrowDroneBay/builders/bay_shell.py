"""The outside of the bay: one rounded armour box split by dark jogged channels, with truss windows and service bays.

The dark rear frame is ribbed like the back of Keen's Prototech Drill, and every vent is the drill's perforated sheet. Every
slanted cut is 45 degrees, and every plate edge is a soft three-facet round, as on Keen's newer blocks.
"""
import math
from collections.abc import Sequence

import bmesh
from mathutils import Vector

import bay
import bay_jack
import bay_room
import kitbash
from bay_shapes import ABOVE, ROUND, X, Y, Z, Block, Ribbed, channel, clip, cut_corners, fillet, glazing, halfway, light_panel, light_pocket, mirrored, pane, perforated, plate, recess, rect, ribbed, slab, stripes
from common import BLACK, GUN, HULL, PAINT, STEEL, UNDER, Part, Point2, shrink, subtract
from decals import TRIANGLE_H, TRIANGLE_IN, TRIANGLE_STEP, DrapedDecals, FlatDecals, Frame, piece, triangle_in_corner, uv_at
from seams import drawn

W, H = bay.HALF_W, bay.HALF_H
CORNER = bay.CORNER
GROOVE, GROOVE_D = 0.050, 0.050             # the channels between the armour plates
END_ROUND = 0.045                           # the round on the rims of the box's two ends
EDGE = 0.024                                # the round on a loose plate's edge
FLUSH = -0.006                              # loose plates end this far inside the mounting face
REAR = -3.22                                # where the dark rear frame begins
FAR_X, FAR_Z = W - CORNER + 0.002, H - CORNER + 0.002          # channels run on flat ground to here, then round the corner

LATCHES_TOP, LATCHES_SIDE = (-2.90, 2.90), (-0.72, 0.72)
TONGUE, TONGUE_D = 0.170, 0.130             # at each latch a tongue of the front armour, this half wide and this long, reaches into the rear frame


def _seam(a: float, b: float, latches: Sequence[float]) -> list[Point2]:
    """The rear seam between two places along it, stepping round the tongue at each latch."""
    points = [(a, REAR)]
    for at in latches:
        points += [(at - TONGUE, REAR), (at - TONGUE, REAR - TONGUE_D), (at + TONGUE, REAR - TONGUE_D), (at + TONGUE, REAR)]
    return [*points, (b, REAR)]


COLLAR = [(-FAR_X, 0.62), (-2.35, 0.62), (-2.03, 0.30), (2.03, 0.30), (2.35, 0.62), (FAR_X, 0.62)]
REAR_SEAM = [*_seam(-FAR_X, -1.60, LATCHES_TOP[:1]), (-1.42, REAR + 0.18), (1.42, REAR + 0.18), *_seam(1.60, FAR_X, LATCHES_TOP[1:])]
SPINE = [(1.28, 0.30), (1.28, -1.42), (0.96, -1.74), (0.96, REAR + 0.18)]
SIDE_COLLAR = [(0.62, FAR_Z), (0.62, 0.50), (0.34, 0.22), (0.34, -0.62), (0.62, -0.90), (0.62, -FAR_Z)]
SIDE_SEAM = [(y, z) for z, y in _seam(-FAR_Z, FAR_Z, LATCHES_SIDE)]

WINDOW = [(1.32, -2.82), (3.34, -2.82), (3.34, -0.12), (1.64, -0.12), (1.64, -1.26), (1.32, -1.58)]
STRUT_AT, STRUT = (2.50, -1.66), 0.13       # where the truss's three struts meet, and their width
HATCH = (-0.86, -1.18, 0.86, -0.18)
GRILLE, GRILLE_D = cut_corners(-0.64, -2.84, 0.64, -2.22, (0.14, 0.14, 0.14, 0.14)), 0.030        # in the roof
SERVICE = [(-2.92, -0.72), (-0.44, -0.72), (-0.04, -0.32), (-0.04, 0.78), (-2.92, 0.78)]         # the bay in each side: along the box, up
SERVICE_D = 0.090
DOOR = [(-1.76, -0.63), (-0.48, -0.63), (-0.13, -0.28), (-0.13, 0.69), (-1.44, 0.69), (-1.76, 0.37)]
SIDE_GRILLE = [(-2.78, -0.46), (-2.66, -0.58), (-1.90, -0.58), (-1.90, 0.38), (-1.72, 0.56), (-1.72, 0.64), (-2.66, 0.64), (-2.78, 0.52)]
BOXES_WAY = 1                               # the side with the electrical boxes: they stand in its service bay, over a lower mesh sheet
BOXES_AT, BOXES_D = (-2.34, 0.323), 0.012   # their middle, halfway between the bay's wall and the door, and their covers below the face
LOW_GRILLE = cut_corners(-2.76, -0.58, -1.92, -0.113, (0.12, 0.0, 0.0, 0.0))
WINDOW_FRAME = [(-0.004, -0.050), (0.051, -0.050), (0.051, -0.036), (0.034, -0.012), (-0.004, -0.012)]      # its section: in from the opening (less than its corners' radius), up
PANE_D = 0.030
LIP = 0.130                                 # the back's face stands this wide along the box's edges and, just the same, round the port
RIM, END, CUT = H - LIP, W - LIP, 0.58      # its sunk octagon: half height, half length and corner cut
PORT_EDGE = cut_corners(-0.681, -0.681, 0.681, 0.681, [0.147] * 4)           # the port's yellow frame
HUB = shrink(PORT_EDGE, -LIP)
HUB_CUT = next(p for p in HUB if p[0] > p[1] > 0)          # one end of its upper right cut
PLATE_IN = 0.80                             # how near the middle the outlined plates beside the lights begin
LEAN = 0.120 / 0.210                        # the walls lean in this much per metre down
SHELF_D = 0.100                             # over and under the port the recess is shallower: a shelf for the lights, straight up from the lip's corners
SHELF_W = max(x for x, z in HUB if z > max(z for _, z in HUB) - 1e-6)
SHELF = rect(-SHELF_W, 0.78, SHELF_W, 1.22)
FORK = END - CUT / 2 - (RIM - CUT / 2)      # the long rib runs out from the port's crossbars to here, then splits to meet the corner cuts squarely
FIELD = Ribbed(cut_corners(-END, -RIM, END, RIM, [CUT] * 4), 0.210, 0.210 * LEAN,
               [((way * a, 0.0), (way * b, up)) for way in (1, -1) for a, b, up in ((0.30, FORK, 0.0), (FORK, FORK + 1.3, 1.3), (FORK, FORK + 1.3, -1.3))],
               foot=0.115, blocks=[Block(HUB, 0.0, LEAN), Block(SHELF, SHELF_D, LEAN), Block([(-x, -z) for x, z in SHELF], SHELF_D, LEAN)])
VENT, VENT_M = 29, 0.400                     # Atlas3's framed triangle vent in each corner of the back, its square corner outwards
VENT_IN = 0.105                             # from the box's edges
VENT_SHAPE = ((0.0, 0.0), (0.25, 0.0), (1.0, 0.75), (1.0, 1.0), (0.16, 1.0), (0.0, 0.84))         # what the piece fills of its square
FOOT = FIELD.slope + 0.008                  # the foot of its walls, this far in from the rim
BOLTS_APART = 0.20                          # closer corners share a bolt
PORT_HOLE = 0.684
LAMP_Z, LAMP, LAMP_D = 0.966, (0.46, 0.042), 0.030          # the white lights over and under the port: their middle, half size and depth
LATCH_SLOT = cut_corners(-0.080, -0.178, 0.080, 0.176, (0.0, 0.0, 0.0, 0.0))
STRAP_D = 0.034                             # the latch's strap lies this far below its pad
LATCH_D, LATCH_SUNK = GROOVE_D, 0.004       # as deep as the channels, so the pocket and the seam share one floor


def flat(sign: int) -> Frame:
    """The top (1) or the bottom (-1), drawn along the box."""
    return Frame(Vector((0, 0, sign * H)), X * sign, Y)


def side(sign: int) -> Frame:
    """The right (1) or left (-1) side; draw on it with turned()."""
    return Frame(Vector((sign * W, 0, 0)), Y * sign, Z)


def turned(sign: int, outline: Sequence[Point2]) -> list[Point2]:
    """An outline given along the box and up, for either side."""
    return list(outline) if sign > 0 else mirrored(outline)


BACK = Frame(Vector((0, bay.BACK, 0)), X, Z)


def build_shell() -> Part:
    shell, cutter = Part(), Part()
    slab(shell, (W, H), (bay.BACK, bay.FRONT), CORNER, END_ROUND)
    _cut_channels(cutter)
    _cut_pockets(cutter)
    hole = cut_corners(-PORT_HOLE, -PORT_HOLE, PORT_HOLE, PORT_HOLE, [0.13] * 4)
    cutter.prism([(x, bay.BACK - 0.02, z) for x, z in hole], (0, 0.19, 0), HULL)
    cutter.box((-bay.ROOM_W, bay.ROOM_BACK, -bay.ROOM_H), (bay.ROOM_W, bay.ROOM_FRONT, bay.ROOM_H), PAINT)
    back, front = bay_jack.PIT_ENDS
    cutter.box((-bay_room.PIT, back, bay_jack.PIT_FLOOR), (bay_room.PIT, front, -bay.ROOM_H + 0.010), UNDER)
    mouth = shrink(fillet(rect(-W, -H, W, H), CORNER), bay.MOUTH_LIP)            # the box's own outline, so the edge stays even round the corners
    cutter.prism([(x, bay.MOUTH_Y, z) for x, z in mouth], (0, 0.40, 0), UNDER)
    solid = subtract(shell, cutter)
    dark = solid.slot(HULL)
    solid.bm.normal_update()
    for face in solid.bm.faces:
        if solid.materials[face.material_index] == PAINT and _in_rear_frame(face.calc_center_median()):
            face.material_index = dark
    return solid


def _in_rear_frame(spot: Vector) -> bool:
    """The frame begins at the rear seam: it steps forward in the middle, and back round the latches' tongues."""
    if spot.y > REAR + 0.18 - max(0.0, min(0.18, abs(spot.x) - 1.42)):
        return False
    across = abs(abs(spot.x) - LATCHES_TOP[1]) if abs(spot.z) > H - 0.1 else abs(abs(spot.z) - LATCHES_SIDE[1])
    return across > TONGUE - GROOVE / 2 + 0.002 or spot.y < REAR - TONGUE_D + GROOVE / 2 - 0.002


def _cut_channels(cutter: Part) -> None:
    for sign in (1, -1):
        for path in (COLLAR, REAR_SEAM, SPINE, [(-x, y) for x, y in SPINE]):
            channel(cutter, flat(sign), path, GROOVE, GROOVE_D)
        for path in (SIDE_COLLAR, SIDE_SEAM):
            channel(cutter, side(sign), [(sign * y, z) for y, z in path], GROOVE, GROOVE_D)
        for up in (1, -1):
            for y in (COLLAR[0][1], REAR):
                _cut_corner(cutter, sign, up, y)


def _cut_corner(cutter: Part, sx: int, sz: int, y: float) -> None:
    """Carry a channel round one of the long edges."""
    w, h = W - GROOVE_D, H - GROOVE_D
    low = fillet(rect(-w, -h, w, h), CORNER - GROOVE_D)
    arc = [p for p in low if p[0] > W - CORNER and p[1] > H - CORNER]
    ring = [(W - CORNER, h), *sorted(arc), (w, H - CORNER), (W + ABOVE, H - CORNER), (W + ABOVE, H + ABOVE), (W - CORNER, H + ABOVE)]
    cutter.prism([(sx * x, y - GROOVE / 2, sz * z) for x, z in ring], (0, GROOVE, 0), UNDER, PAINT)


def _cut_pockets(cutter: Part) -> None:
    top = flat(1)
    ribbed(cutter, BACK, FIELD)
    for way in (1, -1):
        for window in windows():
            recess(cutter, top, window if way > 0 else mirrored(window), 0.060, HULL, draft=0.0)
        cavity = fillet(shrink(WINDOW, -0.03), 0.10)
        recess(cutter, top, cavity if way > 0 else mirrored(cavity), 0.150, UNDER, HULL, draft=0.0, top=0.045)
        recess(cutter, flat(-1), _under_plate(way), 0.055)
        recess(cutter, Frame(BACK.at(0, way * LAMP_Z, -SHELF_D), X, Z), light_pocket(LAMP), LAMP_D, UNDER, HULL, draft=0.020)
        recess(cutter, side(way), turned(way, fillet(SERVICE, 0.10)), SERVICE_D)
    for frame in latches():
        recess(cutter, frame, LATCH_SLOT, LATCH_D, UNDER, draft=0.0)
    recess(cutter, top, fillet(rect(*HATCH), 0.09), 0.045)
    recess(cutter, top, GRILLE, GRILLE_D)
    recess(cutter, flat(-1), fillet(rect(-0.86, -1.18, 0.86, -0.18), 0.09), 0.045)


def _way(way: int, outline: list[Point2]) -> list[Point2]:
    return outline if way > 0 else mirrored(outline)


def _under_plate(way: int) -> list[Point2]:
    return _way(way, fillet([(1.62, -2.80), (3.32, -2.80), (3.32, -0.12), (1.90, -0.12), (1.62, -0.40)], 0.09))


def windows() -> list[list[Point2]]:
    """The three openings of the truss over the pipes: two struts and one half strut meet at STRUT_AT."""
    half = STRUT / 2
    above = clip(clip(WINDOW, STRUT_AT, (1, 1), half), STRUT_AT, (-1, 1), half)
    beside = clip(clip(WINDOW, STRUT_AT, (1, 1), half), STRUT_AT, (1, -1), half)
    below = clip(WINDOW, STRUT_AT, (-1, -1), half)
    return [fillet(outline, 0.055) for outline in (above, beside, below)]


def latches() -> list[Frame]:
    """The eight latches' places: up from the pad on the front armour's tongue to the hook in the rear frame."""
    spots = [(flat(way).at(x, REAR - TONGUE_D), Z * way) for way in (1, -1) for x in LATCHES_TOP]
    spots += [(side(way).at(way * (REAR - TONGUE_D), z), X * way) for way in (1, -1) for z in LATCHES_SIDE]
    return [Frame(spot, (-Y).cross(out), -Y) for spot, out in spots]


def build_kit() -> Part:
    """What keeps its own texture mapping: the conveyor port, latches and electrical boxes taken over from other blocks, the
    white lights and the roof's glass."""
    part = Part()
    part.bm.loops.layers.uv.verify()
    part.add(kitbash.build_port(), bay.PORT_PLACE)
    latch = kitbash.build_latch()
    for frame in latches():
        part.add(latch, _at(frame, -LATCH_SUNK).matrix)
    for up in (1, -1):
        light_panel(part, Frame(BACK.at(0, up * LAMP_Z, -SHELF_D - LAMP_D), X, Z), LAMP)
    bay_room.add_kit(part)
    part.add(kitbash.build_boxes(SERVICE_D - BOXES_D)[0], _boxes_place().matrix)
    for way in (1, -1):
        for window in windows():
            pane(part, _at(flat(1), -PANE_D), shrink(_way(way, window), 0.045))
    return part


def _boxes_place() -> Frame:
    face = side(BOXES_WAY)
    return Frame(face.at(BOXES_WAY * BOXES_AT[0], BOXES_AT[1], -BOXES_D), face.right, face.up)


def build_plates() -> Part:
    """The loose armour: service doors, hatches and the plates under the bay."""
    part = Part()
    for way in (1, -1):
        door = Part()
        plate(door, side(way), turned(way, fillet(DOOR, 0.07)), -0.100, FLUSH, EDGE)
        corner = Vector((way * W, -0.48, -0.63))
        stripes(door, corner, Vector((0, -1, 1)), ((0.10, 0.23), (0.31, 0.37)), BLACK)
        part.add(door)
        plate(part, flat(way), fillet(shrink(rect(*HATCH), 0.055), 0.06), -0.055, FLUSH, EDGE)
        plate(part, flat(-1), shrink(_under_plate(way), 0.055), -0.065, FLUSH, EDGE)
    return part


def build_works() -> Part:
    """What shows in the openings: the roof's pipes and window frames, and the still leaf over each door hinge."""
    part = Part()
    for way in (1, -1):
        _pipes(part, way)
        for window in windows():
            glazing(part, flat(1), _way(way, window), WINDOW_FRAME)
        for x in bay.HINGES:
            leaf = [(bay.MOUTH_Y - 0.01, 1.112), (1.165, 1.112), (1.165, 1.128), (1.145, 1.148), (bay.MOUTH_Y - 0.01, 1.148)]
            part.prism([(x - 0.125, y, way * z) for y, z in leaf], (0.250, 0, 0), HULL)
    return part


def _pipes(part: Part, way: int) -> None:
    """Three pipes along the launch rails' air bottles, held by a clamp at each end and one in the middle."""
    y0, y1 = WINDOW[0][1] - 0.02, WINDOW[2][1] + 0.02
    for x, radius, material in ((2.02, 0.040, HULL), (2.20, 0.040, HULL), (2.86, 0.032, STEEL)):
        part.rod((way * x, y0, H - 0.098), (way * x, y1, H - 0.098), radius, material, sides=12)
    for y in (-2.45, -1.05, -0.35):
        for a, b in ((1.93, 2.29), (2.78, 2.94)):
            arch = [(a - 0.035, 0.152), (b + 0.035, 0.152), (b + 0.035, 0.132), (b, 0.128), (b, 0.080), (b - 0.026, 0.054), (a + 0.026, 0.054), (a, 0.080),
                    (a, 0.128), (a - 0.035, 0.132)]
            part.prism([(way * x, y - 0.030, H - down) for x, down in arch], (0, 0.060, 0), GUN)


COLOR, DARK = "Atlas3_Colorable", "Atlas3_Darker"
SIGN_M = 0.180

# The panel lines. Each runs from a channel to an edge, and on round it: none stops on open plate or where a bend begins.
OUT_OF = GROOVE / 2 + 0.0005                # a line that leaves a channel starts this far from its middle, at its wall
LONG_TURN = halfway([(-x, -z) for x, z in fillet(rect(-1, -1, 0, 0), CORNER) if min(x, z) > -0.5])          # a line round a long edge changes board this far in
END_TURN = halfway(ROUND) * END_ROUND
STRIP, STRIP_END, STRIP_CUT = 0.28, -0.37, 0.09               # along each long edge, this far from it on both faces; in front the two lines meet over the edge
ROOF_LINE, SIDE_LINE = 1.75, 0.16           # these run off the front in line with the gaps between the door plates
REAR_LINES = (-0.28, 0.28)                  # on the rear frame's sides
FACING = 0.2                                # the last facet of a rim's round still counts for the board it turns away from


def _off(a: Point2, b: Point2) -> Point2:
    """Where a line leaves the middle of a channel's slanted run square, towards the box's front."""
    middle, along = (Vector(a) + Vector(b)) / 2, (Vector(b) - Vector(a)).normalized()
    ahead = Vector((-along.y, along.x))
    return tuple(middle + ahead * OUT_OF)


def build_marks(skin: bmesh.types.BMesh, materials: Sequence[str]) -> Part:
    """The decals; the skin is the finished shell, bevels and all."""
    marks = Part()
    flat_marks = FlatDecals(marks)
    _outer_lines(DrapedDecals(marks, skin, materials))
    for way in (1, -1):
        _mark_flat(flat_marks, way)
        _mark_side(flat_marks, way)
    _mark_back(flat_marks)
    marks.add(kitbash.build_boxes(SERVICE_D - BOXES_D)[1], _boxes_place().matrix)
    for frame in latches():
        for x in (-0.036, 0.036):               # the two studs the assembler has on the strap
            flat_marks.mark(_at(frame, -LATCH_SUNK - STRAP_D), x, 0.048, 0.038, 14, DARK)
    return marks


def _outer_lines(m: DrapedDecals) -> None:
    """The lines on the box's outside, board by board; where one goes round an edge, the next board takes it on."""
    along = [(REAR + OUT_OF, STRIP), (STRIP_END - STRIP_CUT, STRIP), (STRIP_END, STRIP - STRIP_CUT), (STRIP_END, LONG_TURN)]        # along the box, in from the edge
    roof = _off(COLLAR[-2], COLLAR[-3])
    beside = _off(SIDE_COLLAR[1], SIDE_COLLAR[2])
    reach = bay.FRONT + 0.01
    for way in (1, -1):
        lines = []
        for sx in (1, -1):
            lines += [([(sx * (W - z), y) for y, z in along], False),
                      ([(sx * roof[0], roof[1]), (sx * ROOF_LINE, roof[1] + roof[0] - ROOF_LINE), (sx * ROOF_LINE, reach)], False),
                      ([(sx * ROOF_LINE, REAR - OUT_OF), (sx * ROOF_LINE, bay.BACK + END_TURN)], False)]
        m.lines(flat(way), lines, FACING)
        lines = [([(way * y, up * (H - z)) for y, z in along], False) for up in (1, -1)]
        lines += [([(way * (REAR - OUT_OF), z), (way * (bay.BACK + END_TURN), z)], False) for z in REAR_LINES]
        lines.append(([(way * beside[0], beside[1]), (way * (beside[0] + beside[1] - SIDE_LINE), SIDE_LINE), (way * reach, SIDE_LINE)], False))
        m.lines(side(way), lines, FACING)
    back = [([(sx * ROOF_LINE, up * (H - END_TURN)), (sx * ROOF_LINE, up * (RIM - FOOT))], False) for sx in (1, -1) for up in (1, -1)]
    back += [([(sx * (W - END_TURN), z), (sx * (END - FOOT), z)], False) for sx in (1, -1) for z in REAR_LINES]
    m.lines(BACK, back, FACING)


def _at(frame: Frame, lift: float) -> Frame:
    return Frame(frame.at(0, 0, lift), frame.right, frame.up)


def _mark_flat(m: FlatDecals, way: int) -> None:
    """Top and bottom: launch arrows on the collar, the hatch, and a few fittings per plate."""
    face, hatch = flat(way), _at(flat(way), FLUSH)
    for i in range(3):
        m.chevron(face, 0.0, 0.52 + i * 0.17, 0.17)
    for sx in (1, -1):
        level = COLLAR[0][1] + GROOVE / 2 + TRIANGLE_IN + TRIANGLE_H / 2
        m.triangles(face.upside_down, -sx * 2.975, -level, 5, COLOR)          # along the channel, midway between two bolts
        for x, y in ((3.405, level), (2.545, level), (1.42, 0.17)):
            m.bolt(face, sx * x, y, COLOR)
        for x, y in ((0.70, -0.34), (0.70, -1.02)):
            m.bolt(hatch, sx * x, y, COLOR)
        for x, y in ((0.80, -1.74), (0.80, -2.90)):
            m.bolt(face, sx * x, y, COLOR)
        _slot_mark(m, face, (sx * 0.68, -3.36), DARK)
        for x in (1.12, 2.30, 3.42):
            m.bolt(face, sx * x, -3.60, DARK)
        for x in (1.12, 2.30):
            m.bolt(face, sx * x, -3.32, DARK)
    m.mark(hatch, 0.0, -0.42, 0.34, 36, COLOR)
    if way > 0:
        perforated(m, _at(face, -GRILLE_D), [shrink(GRILLE, 0.026)], DARK)
        m.mark(face, 1.12, -2.10, SIGN_M, 18, "Atlas2")


def _slot_mark(m: FlatDecals, frame: Frame, at: Point2, material: str) -> None:
    """The drill's pry slot with a white pointer under it."""
    x, y = at
    m.mark(frame, x, y, 0.058, 41, material, turns=1)
    m.mark(frame, x, y - 0.090, 0.055, 7, "Atlas2", turns=3)


def _mark_side(m: FlatDecals, way: int) -> None:
    face, door, floor = side(way), _at(side(way), FLUSH), _at(side(way), -SERVICE_D)
    for y, z in ((-1.68, -0.55), (-0.21, 0.022), (-1.36, 0.61), (-0.21, 0.61)):
        m.bolt(door, way * y, z, COLOR)
    grille = LOW_GRILLE if way == BOXES_WAY else SIDE_GRILLE
    m.lines(floor, [(turned(way, grille), True)], "Atlas4_Darker")
    inside = shrink(drawn(grille), 0.012)
    perforated(m, floor, [turned(way, part) for part in ([inside] if way == BOXES_WAY else _convex(inside))], DARK)
    beside = _off(SIDE_COLLAR[1], SIDE_COLLAR[2])
    along, level = triangle_in_corner(sum(beside) - SIDE_LINE, SIDE_LINE)
    m.triangles(face, way * (along + TRIANGLE_STEP), level, 3, COLOR)          # in the cut corner of the upper plate
    for y, z in ((1.12, 0.98), (0.10, 0.98), (STRIP_END - 0.18, 1.03), (-3.06, 1.03)):          # the last two on the strip along the edge
        for up in (1, -1):
            m.bolt(face, way * y, up * z, COLOR)
    for z in (-0.44, 0.44, -1.00, 1.00):
        m.bolt(face, way * -3.60, z, DARK)


def _convex(outline: Sequence[Point2]) -> list[list[Point2]]:
    """The side's grille as two convex pieces, split at its inner corner."""
    split = min(outline, key=lambda p: math.dist(p, SIDE_GRILLE[3]))
    return [clip(outline, split, (0, 1)), clip(outline, split, (0, -1))]


def _mark_back(m: FlatDecals) -> None:
    """Bolts round the port, a triangle vent in each corner, and outlined plates between the ribs."""
    middle = (max(x for x, _ in HUB) - LIP / 2, 0.42)
    for a in (1, -1):
        for b in (1, -1):
            for x, z in (middle, middle[::-1]):
                m.bolt(BACK, a * x, b * z, DARK)
    box = piece(DARK, VENT)
    for right, up in ((X, Z), (-Z, X), (-X, -Z), (Z, -X)):          # the piece's square corner is its upper left one
        out = up - right
        corner = Frame(BACK.middle + Vector((out.x * (W - VENT_IN), 0, out.z * (H - VENT_IN))), right, up)
        m.face(corner, [(s * VENT_M, (t - 1) * VENT_M) for s, t in VENT_SHAPE], [uv_at(box, s, t) for s, t in VENT_SHAPE], DARK)
    floor = BACK.at(0, 0, -FIELD.depth)
    for way in (1, -1):
        _mark_field(m, Frame(floor, X * way, Z * way))
    m.mark(Frame(floor, X, Z), 1.30, 0.80, SIGN_M, 18, "Atlas2")


def _mark_field(m: FlatDecals, floor: Frame) -> None:
    """On the floor of one half: an outlined plate over and under the long rib, and a perforated sheet in its fork."""
    room = shrink(FIELD.floor, 0.055)
    low, beside = FIELD.foot + 0.055, FIELD.foot + 0.055
    port = max(x for x, _ in HUB) + FIELD.slope + 0.055
    over = clip(clip(clip(room, (port, 0.0), (1, 0)), (0.0, low), (0, 1)), (FORK, 0.0), (-1, 1), beside)
    past = sum(HUB_CUT) + math.sqrt(2) * (FIELD.slope + 0.055)          # the plate steps in over the lip's cut corner, towards the light
    top = max(z for _, z in over)
    corner = over.index(min(over, key=lambda p: math.dist(p, (port, top))))
    bend = (port, past - port)
    over[corner:corner + 1] = [(PLATE_IN, top), (PLATE_IN, past - PLATE_IN), bend]
    sheet = clip(clip(room, (FORK, 0.0), (1, -1), beside), (FORK, 0.0), (1, 1), beside)
    lines: list[tuple[list[Point2], bool]] = [(sheet, True)]
    lines += [([(END - FOOT, z), (max(x for x, _ in sheet), z)], False) for z in REAR_LINES]          # the outside's lines, run on into the outlines
    for up in (1, -1):
        lines += [([(x, up * z) for x, z in over], True), ([(ROOF_LINE, up * (RIM - FOOT)), (ROOF_LINE, up * top)], False)]
        spots = [spot for spot, at in zip(shrink(over, 0.060), over) if at != bend]
        for x, z in (spot for i, spot in enumerate(spots) if math.dist(spot, spots[i - 1]) > BOLTS_APART):
            m.bolt(floor, x, up * z, DARK)
        _slot_mark(m, Frame(floor.at(1.95, up * (low + 0.140)), floor.right * up, floor.up * up), (0.0, 0.0), DARK)
    m.lines(floor, lines, "Atlas4_Darker")
    perforated(m, floor, [shrink(drawn(sheet), 0.012)], DARK)
