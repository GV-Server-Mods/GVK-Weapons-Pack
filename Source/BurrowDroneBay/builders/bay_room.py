"""Inside the bay: a small hangar of plain light plates between two dark frames, and the rails the drones leave on.

room_size holds the room's cross section. bay_walls builds the side walls, bay_stations the equipment in them, bay_gate the
loading gate in the rear bulkhead and bay_jack the lift that carries the middle drone's track.
"""
from collections.abc import Sequence

from mathutils import Vector

import bay
import bay_gate
import bay_jack
import bay_walls
from bay_shapes import X, Y, Z, cut_corners, recess, rect, rim
from common import BLACK, GUN, HULL, PAINT, UNDER, YELLOW, Part, Point2, chamfered, shrink, subtract
from decals import FlatDecals, Frame, piece
from room_size import CEIL, DECK, FRAME_HALF, FRAMES, FRONT, KNEE, LEAN, SIDE, SIDE_SUNK, SUNK, TOE, TOP, deck, leaning

FLOOR = -(bay.ROOM_H + bay.DRONE_Z)         # the room's floor below a parked drone's middle
RAIL_X = 0.205                              # either side of the drone's belly ridge and radome
RAIL_FOOT, RAIL_HEAD, RAIL_TOP = 0.050, 0.032, -0.306
RAIL_BACK, RAIL_END = -2.185, 0.96 - bay.DRONE_Y           # from the gate's sill to the doors
RAISED_BACK, RAISED_END = (y - bay.DRONE_Y for y in bay_jack.TRACK)
SLED_BACK, SLED_FRONT = -1.62, 0.50
SLED_TOP = (-0.203, -0.1555)                 # its bars' tops at the back and the front, 6 mm under the belly, which slopes
SLED_TIES = (-1.45, 0.25)
STOP = 0.16                                  # length of the rail stops
LIFT = 0.07                                 # the drone rises this much off its stopped sled: the belly's low rear passes over the bars' high front

FRAME_EDGE = 0.035
CHANNEL, CHANNEL_FOOT = 0.375, 0.290        # half widths of the channel a drone's rails lie in, at its top and floor
PIT = CHANNEL_FOOT + 0.002                  # and of the lift's pit in the shell, under the middle channel
LINER_BACK, LINER_FRONT = -3.45, 0.90
TRACK_Y, TRACK_HALF, TRACK_D = -2.61, 0.25, 0.050            # the cross track in the rear bay's deck
ROLLERS, ROLLER_ROWS, ROLLER = (-0.93, -0.31, 0.31, 0.93), (-3.325, -3.205), (0.25, 0.030)          # in the gate's sill: middles across, rows, half length and radius
HEADS_Y = (-1.37, -0.13)                    # the sockets beside the middle channel: along the room, and one's outline across and up
HEAD = ((0.600, -0.945), (0.600, -0.905), (0.500, -0.843), (0.390, -0.843), (0.390, -0.945))
SIGNAL, SIGNAL_Y, SIGNAL_D = cut_corners(-0.082, -0.175, 0.082, 0.175, [0.03] * 4), 0.735, 0.030           # the launch lamps by the mouth
DECK_SEAM = ((0.700, TRACK_Y + TRACK_HALF), (0.700, -1.050), (1.235, -0.515), (1.235, FRONT))          # across and along the room, either side of the middle channel
NUMBER_AT = (0.910, -0.130)                  # the number of each lower drone, beside its rails
DRIVE = piece("Atlas4_Darker", 2)           # a band of bolt holes, for the drive strip between the rails
PANEL = "Atlas4_Colorable"


def build_sled() -> Part:
    """The sled under one drone, in the drone's own space: two plain bars on the rails and two ties. It grips nothing, so any drone with a flat belly can ride it."""
    part = Part()
    back, front = SLED_TOP
    for side in (1, -1):
        rings = []
        for y, top in ((SLED_BACK, back), (SLED_FRONT - 0.09, front), (SLED_FRONT, RAIL_TOP + 0.050)):
            section = ((0.165, RAIL_TOP + 0.002), (0.245, RAIL_TOP + 0.002), (0.245, top - 0.020), (0.225, top), (0.165, top))
            rings.append([(side * x, y, z) for x, z in section[::side]])
        part.loft(rings, HULL)
    for y in SLED_TIES:
        part.box((-0.175, y - 0.050, RAIL_TOP + 0.008), (0.175, y + 0.050, RAIL_TOP + 0.044), HULL)
    return part


def sled_run(slot: bay.Slot) -> float:
    """How far a sled slides; from there the drone goes on alone."""
    return (RAISED_END if slot.raised else RAIL_END) - STOP - SLED_FRONT - 0.01


def lane_section(lane: float, sunk: float) -> list[Point2]:
    """The channel a track lies in, from the deck down and up again. The middle one opens into the lift's pit."""
    floor, foot = (bay.ROOM_H + 0.002, CHANNEL_FOOT) if sunk else (bay.ROOM_H - 0.004, CHANNEL_FOOT - 0.006)          # the frames' own sills lie over the plates'
    mouth = foot + (CHANNEL - CHANNEL_FOOT + 0.006) * (floor - deck_depth(sunk)) / (bay.ROOM_H - 0.004 + DECK)         # both lie on one slope
    pit = [] if lane else [(-foot, -bay.ROOM_H - 0.05), (foot, -bay.ROOM_H - 0.05)]
    return [(lane - mouth, DECK - sunk), (lane - foot, -floor), *pit, (lane + foot, -floor), (lane + mouth, DECK - sunk)]


def profile(sunk: float = 0.0, side_sunk: float = 0.0, lanes: Sequence[float] = (-bay.SIDE_STEP, bay.SIDE_STEP)) -> list[Point2]:
    """The room's cross section inside the frames, or further back between them, counter-clockwise from the lower left."""
    x, deck, top = SIDE + side_sunk, DECK - sunk, CEIL + sunk
    lean = TOP if sunk else LEAN
    points = [(-x + TOE, deck)]
    for lane in lanes:
        points += lane_section(lane, sunk)
    points += [(x - TOE, deck), (x, deck + TOE), (x, KNEE + sunk), (lean, top)]
    return points + [(-lean, top), (-x, KNEE + sunk), (-x, deck + TOE)]


def deck_depth(sunk: float) -> float:
    return sunk - DECK


def ring(outline: Sequence[Point2], ends: Point2, edges: Point2, material: str) -> Part:
    """What is left of a slab across the room when the outline is cut through it; each end's inner edge can be chamfered."""
    slab, hole = Part(), Part()
    (y0, y1), (back, front) = ends, edges
    slab.box((-bay.ROOM_W - 0.012, y0, -bay.ROOM_H - 0.012), (bay.ROOM_W + 0.012, y1, bay.ROOM_H + 0.012), material)
    steps = [(y0 - 0.01, back + 0.01), (y0 + back, 0.0)] if back else [(y0 - 0.01, 0.0)]
    steps += [(y1 - front, 0.0), (y1 + 0.01, front + 0.01)]
    hole.loft([[(x, y, z) for x, z in shrink(outline, -by)] for y, by in steps], material)
    return subtract(slab, hole)


def add_kit(part: Part) -> None:
    """The room's share of what keeps its own texture mapping: the loading gate."""
    bay_gate.add_kit(part)


def build_room() -> tuple[Part, Part]:
    solid, marks = Part(), Part()
    decals = FlatDecals(marks)
    solid.add(_liner())
    for y in FRAMES:
        rear = y == FRAMES[0]                                       # the first one stands against the bulkhead
        lanes = (-bay.SIDE_STEP, bay.SIDE_STEP) if rear else (-bay.SIDE_STEP, 0.0, bay.SIDE_STEP)
        frame = ring(profile(lanes=lanes), (LINER_BACK if rear else y - FRAME_HALF, y + FRAME_HALF), (0.0 if rear else FRAME_EDGE, FRAME_EDGE), HULL)
        solid.add(_roller_sill(frame) if rear else frame)
    for slot in bay.SLOTS:
        solid.add(_rail_pair(RAISED_BACK, RAISED_END) if slot.raised else _rails(), slot.matrix)
        if not slot.raised:
            _drive(decals, slot)
    _track(solid)
    _sockets(solid, decals)
    bay_jack.build(solid, decals)
    _signals(solid, decals)
    bay_walls.build(solid, decals)
    bay_gate.build(solid, decals)
    _mark_deck(decals)
    _seals(solid)
    return solid, marks


def _liner() -> Part:
    """The plates between the frames in one piece: walls, deck, ceiling and the rails' channels."""
    liner, cutter = ring(profile(SUNK, SIDE_SUNK), (LINER_BACK, LINER_FRONT), (0.0, 0.05), PAINT), Part()
    bay_walls.cut(cutter)
    for side in (1, -1):
        recess(cutter, leaning(side, SIGNAL_Y), SIGNAL, SIGNAL_D, UNDER, HULL, draft=0.006)
    half = bay.SIDE_STEP - CHANNEL_FOOT                                          # open into the rails' channels
    recess(cutter, deck(TRACK_Y), rect(-half, -TRACK_HALF, half, TRACK_HALF), TRACK_D, UNDER, HULL, draft=0.010)
    lane = lane_section(0.0, SUNK)
    (foot, floor), (edge, top) = lane[-2:]
    mouth = edge + 0.05 * (edge - foot) / (top - floor)
    start = TRACK_Y + TRACK_HALF + 0.012                                         # the raised track's own channel begins in front of the cross track
    cutter.prism([(x, start, z) for x, z in ((-mouth, top + 0.05), *lane[1:-1], (mouth, top + 0.05))], (0, LINER_FRONT + 0.05 - start, 0), PAINT)
    return subtract(liner, cutter)


def _rails(back: float = RAIL_BACK, end: float = RAIL_END) -> Part:
    """Two rails with a stop at the end, in the drone's own space: from the gate to the sill, lying in their channel."""
    part = _rail_pair(back, end)
    part.turned(part.box((-0.085, back, FLOOR - 0.005), (0.085, end - 0.02, FLOOR + 0.012), HULL))
    return part


def _rail_pair(back: float, end: float) -> Part:
    part = Part()
    foot, waist = FLOOR + 0.030, FLOOR + 0.050
    for side in (1, -1):
        x = side * RAIL_X
        section = [(-RAIL_FOOT, FLOOR - 0.005), (RAIL_FOOT, FLOOR - 0.005), (RAIL_FOOT, foot), (RAIL_HEAD, waist), (RAIL_HEAD, RAIL_TOP),
                   (-RAIL_HEAD, RAIL_TOP), (-RAIL_HEAD, waist), (-RAIL_FOOT, foot)]
        part.prism([(x + a, back, z) for a, z in section], (0, end - 0.06 - back, 0), GUN)
        part.prism([(x - 0.055, y, z) for y, z in ((end - STOP, FLOOR - 0.009), (end, FLOOR - 0.009), (end, -0.300), (end - 0.04, -0.255), (end - 0.10, -0.255))],
                   (0.110, 0, 0), BLACK)
        part.box((x - 0.056, back - 0.014, FLOOR - 0.009), (x + 0.056, back + 0.045, RAIL_TOP + 0.006), BLACK)
    return part


def _drive(decals: FlatDecals, slot: bay.Slot) -> None:
    """The drive strip between a drone's rails: one band of holes, in its own proportions, along the whole channel."""
    place = slot.matrix
    middle = place @ Vector((0, 0, FLOOR + 0.012))
    frame = Frame(middle, Y, (place.to_3x3() @ X) * -1)
    u0, v0, u1, v1 = DRIVE
    half = 0.066
    length = 2 * half * (u1 - u0) / (v1 - v0)
    y, end = RAIL_BACK, RAIL_END - 0.02
    while y < end - 0.02:
        far = min(y + length, end)
        share = u0 + (u1 - u0) * (far - y) / length
        decals.face(frame, rect(y, -half, far, half), [(u0, v0), (share, v0), (share, v1), (u0, v1)], "Atlas4_Darker")
        y = far


def _track(solid: Part) -> None:
    """The cross track that takes a drone from the gate over to its rails, its shuttle standing in the middle."""
    low, half = DECK - SUNK - TRACK_D, bay.SIDE_STEP - RAIL_X - RAIL_FOOT - 0.005
    for y in (TRACK_Y - 0.15, TRACK_Y + 0.15):
        solid.box((-half, y - 0.028, low - 0.005), (half, y + 0.028, low + 0.040), GUN)
    solid.turned(solid.box((-half, TRACK_Y - 0.045, low - 0.005), (half, TRACK_Y + 0.045, low + 0.010), BLACK))
    cart = chamfered(-0.42, TRACK_Y - 0.215, 0.42, TRACK_Y + 0.215, 0.06)
    solid.loft([[(x, y, z) for x, y in outline] for outline, z in ((cart, low + 0.034), (cart, low + 0.066), (shrink(cart, 0.016), low + 0.082))], HULL)
    for x in (-0.22, 0.22):
        solid.box((x - 0.045, TRACK_Y - 0.13, low + 0.080), (x + 0.045, TRACK_Y + 0.13, low + 0.098), BLACK)
    for side in (1, -1):
        solid.prism([(side * a, b, low + 0.050) for a, b in ((0.425, TRACK_Y - 0.10), (0.455, TRACK_Y - 0.07), (0.455, TRACK_Y + 0.07), (0.425, TRACK_Y + 0.10), (0.405, TRACK_Y + 0.10), (0.405, TRACK_Y - 0.10))],
                    Z * 0.026, YELLOW)


def _roller_sill(frame: Part) -> Part:
    """The frame at the gate with rollers let into its sill, for the drones to come in over."""
    cutter, sill = Part(), Frame(Vector((0, sum(ROLLER_ROWS) / 2, DECK)), X, Y)
    half, radius = ROLLER
    deep = (ROLLER_ROWS[1] - ROLLER_ROWS[0]) / 2 + radius + 0.012
    for x in ROLLERS:
        recess(cutter, sill, rect(x - half - 0.012, -deep, x + half + 0.012, deep), 0.045, BLACK, HULL, draft=0.0)
    frame = subtract(frame, cutter)
    for x in ROLLERS:
        for y in ROLLER_ROWS:
            frame.rod((x - half, y, DECK - radius + 0.004), (x + half, y, DECK - radius + 0.004), radius, GUN, sides=10)
    return frame


def _sockets(solid: Part, decals: FlatDecals) -> None:
    """A pair of sockets for each lower drone, and another further back."""
    for y in HEADS_Y:
        for side in (1, -1):
            solid.prism([(side * x, y - 0.115, z) for x, z in HEAD], (0, 0.230, 0), UNDER)
            outer, inner = (Vector((side * x, y, z)) for x, z in (HEAD[1], HEAD[2]))
            face = Frame((outer + inner) / 2, Y * side, (inner - outer).normalized())
            for x, width, number in ((-0.058, 0.078, 65), (0.030, 0.078, 65), (0.092, 0.030, 17)):
                decals.mark(face, x, 0.0, width, number, "ButtonsAtlas_Darker")


def _signals(solid: Part, decals: FlatDecals) -> None:
    for side in (1, -1):
        wall = leaning(side, SIGNAL_Y)
        rim(solid, wall, SIGNAL, 0.028, 0.012)
        for up in (0.105, 0.0, -0.105):                                             # one for each drone
            face = Frame(wall.at(0, up, -SIGNAL_D), wall.right, wall.up)
            decals.mark(face, -0.028, 0.0, 0.070, 17, "ButtonsAtlas_Darker")
            decals.text(face, (0.042, 0.0), str(1 + round((0.105 - up) / 0.105)), 0.050, "TextAtlas")


def _mark_deck(d: FlatDecals) -> None:
    d.lines(deck(), [([(side * x, y) for x, y in DECK_SEAM], False) for side in (1, -1)], PANEL)
    lip = deck()
    gaps = [edge for lane in (-bay.SIDE_STEP, 0.0, bay.SIDE_STEP) for edge in (lane - 0.40, lane + 0.40)]
    for left, right in zip([-3.24, *gaps[1::2]], [*gaps[::2], 3.24]):
        d.hazard(lip, left, right, 0.735, 0.09)
    sill = deck(FRAMES[-1], 0.0)
    for side in (1, -1):
        for x in (NUMBER_AT[0], bay.SIDE_STEP + 0.52):                              # below the drone's number, and past its rails
            for along in (-0.058, 0.0, 0.058):
                d.chevron(sill, side * x, along, 0.070)
    board = Frame(deck(NUMBER_AT[1]).middle, -X, -Y)                            # read from outside
    for number, side in ((2, -1), (3, 1)):
        d.text(board, (-side * NUMBER_AT[0], 0.0), str(number), 0.30, "TextAtlasDark")


def _seals(solid: Part) -> None:
    """Strips behind the shut doors' edges, so nobody looks past them into the room; the doors' tops swing just clear."""
    for side in (1, -1):
        a, b = sorted((side * 3.472, side * (bay.MOUTH_W + 0.01)))
        solid.box((a, 0.985, -0.995), (b, 1.140, 0.995), UNDER)
        a, b = sorted((side * 0.968, side * (bay.ROOM_H + 0.01)))
        solid.box((-bay.ROOM_W - 0.01, 0.930, a), (bay.ROOM_W + 0.01, 0.989, b), UNDER)
        a, b = sorted((side * 0.860, side * 1.030))
        for x in bay.HINGES:                                        # behind each hinge, where the door is cut through
            solid.box((x - 0.138, 0.980, a), (x + 0.138, 1.034, b), UNDER)
