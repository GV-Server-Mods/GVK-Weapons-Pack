"""The room's side walls: plain plates, with the detail along the joints where they meet.

From the ceiling down each side has a trough with its three lights, one opening for its equipment, a pipe in a trench at the
bend, a bumper in two lengths, and a grate along its foot. One seam runs over all of it, from the ceiling to the grate, in a
different place on either side. Everything is drawn along the room (towards the doors) and up.
"""
from collections.abc import Sequence
from dataclasses import dataclass

import bay_stations
from bay_shapes import Y, Z, cut_corners, fillet, grating, light, mirrored, plate, recess, rect, rim
from common import BLACK, GUN, HULL, UNDER, Part, Point2
from decals import LIFT, FlatDecals, Frame
from room_size import BACK, FRONT, SIDE_HALF, SLOPE_HALF, TOE, TOE_HALF, TOP, WALL, ceiling, deck, leaning, side_wall, toe

UNDER_FRAME = 0.05                          # what runs the whole length goes on this far under the dark frames
LINE, SHUT, LOW = "Atlas4_Colorable", "Atlas3_Colorable", "Atlas3_Darker"

TROUGH_UP, TROUGH_D = (0.365, 0.545), 0.030
TROUGH = cut_corners(-3.04, TROUGH_UP[0], 0.30, TROUGH_UP[1], [0.05] * 4)
LIGHTS, LIGHT_UP = (-2.61, -1.37, -0.13), 0.455
STRIP = fillet(rect(-0.370, -0.064, 0.370, 0.064), 0.064)          # a light, a pill

OPEN_LOW, OPEN_TOP = -0.355, 0.290          # every opening's lower and upper edge
OPEN_ROUND = 0.045
TRENCH, TRENCH_D = (-0.575, -0.465), 0.055
NOTCH = (0.055, 0.040)                      # where the trench steps up round a strap: half its width at the top, and its height
PIPE_UP, PIPE_D, PIPE = -0.522, 0.018, 0.041
STRAP, TAB = 0.024, 0.020                   # half its width, and its tab's
BUMPER, BUMPER_D, BUMPER_GAP = (-0.255, -0.035), 0.017, 0.022
GRATE = (2.70, 3.16, -2.96, 0.22)           # from and to, across the room and along it
GRATE_D, GRATE_RIM = 0.060, 0.030            # how deep the dark space under it is, and the width of its rim
GRATE_BARS = (-1.98, -0.76)
BEND = 0.004                                # a board's seam ends this far short of a bend, whose soft inside edge rises there; a short piece bridges it
ROOF_SEAM = ((2.05, BACK), (2.05, -2.35), (1.75, -2.05), (1.75, FRONT))          # across and along the room; the walls' seams join it in front of its jog


@dataclass(frozen=True)
class Plan:
    """What differs between the two sides."""
    back: float                             # the opening's two ends along the room, and its cut lower corner towards the doors
    front: float
    cut: float
    straps: Sequence[float]                 # where the pipe is held; clear of the opening the trench steps up round the strap

    @property
    def opening(self) -> list[Point2]:
        return [(self.back, OPEN_LOW), (self.front - self.cut, OPEN_LOW), (self.front, OPEN_LOW + self.cut), (self.front, OPEN_TOP), (self.back, OPEN_TOP)]

    @property
    def seam(self) -> list[Point2]:
        """Up the leaning wall, keeping its distance from the opening's cut corner."""
        low = TRENCH[1] + 0.030
        x = self.front - self.cut + 0.16
        end = self.front + 0.17
        return [(x, TRENCH[1]), (x, low), (end, low + end - x), (end, TROUGH_UP[0])]


HOSE = Plan(-2.80, -1.62, 0.24, (-2.52, -1.30, -0.10))
MAGAZINES = Plan(-2.86, -1.10, 0.28, (-2.62, -0.55))


def plan(side: int) -> Plan:
    return HOSE if side == bay_stations.HOSE_SIDE else MAGAZINES


def on(side: int, outline: Sequence[Point2]) -> list[Point2]:
    """An outline given along the room and up, on either side's boards."""
    return mirrored(outline) if side > 0 else list(outline)


def spot(side: int, y: float) -> float:
    return -side * y


def line(side: int, *points: Point2) -> tuple[list[Point2], bool]:
    """An open seam, given along the room and up."""
    return [(spot(side, y), up) for y, up in points], False


def cut(cutter: Part) -> None:
    for side in (1, -1):
        wall, here = leaning(side), plan(side)
        recess(cutter, wall, on(side, TROUGH), TROUGH_D, HULL, HULL, draft=0.010)
        for y in LIGHTS:
            light(cutter, Frame(wall.at(spot(side, y), LIGHT_UP, -TROUGH_D), wall.right, wall.up), STRIP)
        recess(cutter, wall, on(side, _trench(here)), TRENCH_D, UNDER, HULL, draft=0.006)
        bay_stations.cut(cutter, side, on(side, fillet(here.opening, OPEN_ROUND)), (here.back, here.front))
        recess(cutter, deck(), _grate(side), GRATE_D, BLACK, HULL, draft=0.004)


def _trench(here: Plan) -> list[Point2]:
    low, top = TRENCH
    half, step = NOTCH
    points = [(BACK - UNDER_FRAME, low), (FRONT + UNDER_FRAME, low), (FRONT + UNDER_FRAME, top)]
    for y in sorted(_notched(here), reverse=True):
        points += [(y + half + step, top), (y + half, top + step), (y - half, top + step), (y - half - step, top)]
    return [*points, (BACK - UNDER_FRAME, top)]


def _notched(here: Plan) -> list[float]:
    return [y for y in here.straps if y > here.front + 0.2]


def _grate(side: int) -> list[Point2]:
    left, right = sorted((side * GRATE[0], side * GRATE[1]))
    return cut_corners(left, GRATE[2], right, GRATE[3], [0.05] * 4)


def build(solid: Part, decals: FlatDecals) -> None:
    for side in (1, -1):
        here = plan(side)
        _pipe(solid, side, here)
        _bumper(solid, decals, side, here)
        _floor(solid, decals, side)
        _seams(decals, side, here)
        _bridges(decals, side, here.seam[0][0], here.seam[-1][0])
        _bolts(decals, side, here)
    bay_stations.build(solid, decals, {side: (plan(side).back + plan(side).front) / 2 for side in (1, -1)})


def _pipe(solid: Part, side: int, here: Plan) -> None:
    wall = leaning(side)
    ends = [wall.at(spot(side, y), PIPE_UP, -PIPE_D) for y in (BACK - 0.02, FRONT + 0.02)]
    solid.rod(*ends, PIPE, HULL, sides=14)
    for y in here.straps:
        a, b = (wall.at(spot(side, y + off), PIPE_UP, -PIPE_D) for off in (-STRAP, STRAP))
        solid.turned(solid.rod(a, b, PIPE + 0.007, GUN, sides=14))
        if y in _notched(here):
            x, top = spot(side, y), TRENCH[1] + NOTCH[1] - 0.012                  # its tab is bolted down in the notch
            section = [(PIPE_UP + 0.030, -TRENCH_D - 0.004), (top, -TRENCH_D - 0.004), (top, -TRENCH_D + 0.014), (PIPE_UP + 0.047, -0.004), (PIPE_UP + 0.030, -0.004)]
            solid.turned(solid.loft([[wall.at(x + off, up, out) for up, out in section] for off in (-TAB, TAB)], GUN))


def _bumper(solid: Part, decals: FlatDecals, side: int, here: Plan) -> None:
    """The dark strip a drone's wing would meet first, its joint on the wall's seam."""
    wall, joint = side_wall(side), here.seam[0][0]
    face = Frame(wall.at(0, 0, BUMPER_D), wall.right, wall.up)
    middle = sum(BUMPER) / 2
    for a, b in ((BACK + 0.030, joint - BUMPER_GAP / 2), (joint + BUMPER_GAP / 2, FRONT - 0.030)):
        plate(solid, wall, on(side, fillet(rect(a, BUMPER[0], b, BUMPER[1]), 0.030)), -0.006, BUMPER_D, 0.008, HULL)
        for y in (a + 0.050, b - 0.050):
            for up in (-0.062, 0.062):
                decals.bolt(face, spot(side, y), middle + up, LOW)
    for i in range(3):
        decals.chevron(Frame(face.at(spot(side, 0.03 + 0.075 * i), middle), Z * side, Y), 0.0, 0.0, 0.085)


def _floor(solid: Part, decals: FlatDecals, side: int) -> None:
    outline, floor = _grate(side), deck()
    rim(solid, floor, outline, GRATE_RIM, 0.010)
    grating(decals, floor, outline)
    left, right = sorted((side * (GRATE[0] + 0.006), side * (GRATE[1] - 0.006)))
    for y in GRATE_BARS:
        section = [(y - 0.022, -0.028), (y + 0.022, -0.028), (y + 0.022, 0.001), (y + 0.014, 0.005), (y - 0.014, 0.005), (y - 0.022, 0.001)]
        solid.turned(solid.loft([[floor.at(x, along, up) for along, up in section] for x in (left, right)], HULL))


def _seams(d: FlatDecals, side: int, here: Plan) -> None:
    """One seam from the ceiling's own down over the wall to the grate; it breaks off only at the trough and the trench, and shows in the bumper's joint."""
    foot, head = here.seam[0][0], here.seam[-1][0]
    d.lines(leaning(side), [line(side, *here.seam), line(side, (head, TROUGH_UP[1]), (head, SLOPE_HALF - BEND)), line(side, (foot, BEND - SLOPE_HALF), (foot, TRENCH[0]))], LINE)
    d.lines(side_wall(side), [line(side, (foot, BEND - SIDE_HALF), (foot, SIDE_HALF - BEND))], LINE)
    d.lines(toe(side), [line(side, (foot, BEND - TOE_HALF), (foot, TOE_HALF - BEND))], LINE)
    d.lines(deck(), [([(side * (WALL - TOE - BEND), foot), (side * (GRATE[1] + GRATE_RIM + 0.001), foot)], False)], LINE)
    d.lines(ceiling(), [([(-side * x, y) for x, y in ROOF_SEAM], False), ([(-side * ROOF_SEAM[-1][0], head), (-side * (TOP - BEND), head)], False)], LINE)


def _bridges(d: FlatDecals, side: int, foot: float, head: float) -> None:
    """The seam's short pieces over the four bends, from the deck up to the ceiling."""
    wall, low, slant = leaning(side), side_wall(side), toe(side)
    x, top = spot(side, foot), spot(side, head)
    ends = ((deck().at(side * (WALL - TOE - BEND), foot, LIFT), slant.at(x, BEND - TOE_HALF, LIFT)), (slant.at(x, TOE_HALF - BEND, LIFT), low.at(x, BEND - SIDE_HALF, LIFT)),
            (low.at(x, SIDE_HALF - BEND, LIFT), wall.at(x, BEND - SLOPE_HALF, LIFT)), (wall.at(top, SLOPE_HALF - BEND, LIFT), ceiling().at(-side * (TOP - BEND), head, LIFT)))
    for a, b in ends:
        half = (b - a).length / 2
        board = Frame((a + b) / 2, wall.right, (b - a).normalized())
        d.lines(Frame(board.at(0, 0, -LIFT), board.right, board.up), [([(0.0, -half), (0.0, half)], False)], LINE)


def _bolts(d: FlatDecals, side: int, here: Plan) -> None:
    """One in each corner of the plain plate, and by the opening."""
    wall, end = leaning(side), here.seam[-1][0]
    for y, up in ((end + 0.075, 0.290), (FRONT - 0.075, 0.290), (FRONT - 0.075, -0.390), (here.seam[1][0] + 0.13, -0.390)):
        d.bolt(wall, spot(side, y), up, SHUT)
    low = side_wall(side)
    d.mark(low, spot(side, -2.55), 0.215, 0.050, 41, SHUT)
    sign, width = bay_stations.sign(side)
    d.mark(wall, spot(side, end + 0.17), 0.10, width, sign, "Atlas2")
