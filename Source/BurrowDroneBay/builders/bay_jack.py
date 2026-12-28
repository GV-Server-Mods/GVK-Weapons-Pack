"""The lift under the middle drone's track: a car jack's frame, with two solid legs that lean together and one long ram.

Everything turns on pins at both ends. Let down, the legs and the ram lie flat between the track's own beams, in a pit in the
middle channel, and the track is level with the deck so the shuttle can bring the lower drones in over it. A leg is as wide as
the pit allows at its foot and narrows where the lower drones' folded wings slide past it.
"""
import math
from dataclasses import dataclass

from mathutils import Vector

import bay
from bay_shapes import X
from common import HULL, STEEL, UNDER, Part, chamfered
from decals import FlatDecals, Frame

LEAN_DEG = 22.0                             # how far the legs lean towards the doors when up; 90 lets the track down
TRACK = (-2.87, 0.365)                      # the raised track's ends: let down, it lies between the cross track and the doors
RAILS = bay.STACK - bay.ROOM_H              # height of the raised rails' feet
PIT_FLOOR, PIT_ENDS = -1.120, (-2.343, 0.945)                      # floor and ends of the pit in the middle channel
BEAM, BEAM_LOW = (0.158, 0.206), RAILS - 0.050                     # the track's two side beams, across, and their undersides
BASE, BASE_TOP = (0.166, 0.246), -1.055                            # the base frame's side tubes
SOLE = PIT_FLOOR + 0.010                    # top of the plates the feet are bolted to
FEET, FOOT_Z = (-2.16, -0.10), -1.020       # the legs' lower pins
HEAD_Z = RAILS - 0.022                      # and the height of their upper ones, in the beams
LENGTH = (HEAD_Z - FOOT_Z) / math.cos(math.radians(LEAN_DEG))
WIDE = ((-0.870, 0.128), (-0.455, 0.043), (-0.255, 0.043), (-0.212, 0.085))          # a leg's half width by height
DEEP = (0.080, 0.066)                       # its half depth at the foot and the head, also the round of its ends
WEB, FLANGE = 0.016, 0.026                  # how far its sides are sunk between their two edges
RAM_FOOT, RAM_HEAD = -0.26, -1.70           # the ram's pins along the room when up
BARREL, BARREL_R, ROD_R = 0.80, 0.052, 0.026
SIGN_UP, SIGN_W = 0.182, 0.130              # the sign on the front leg
NUMBER_AT, NUMBER_H = (-0.013, 0.396), 0.27          # and the drone's number over it, to one side: the game's 1 has its stem at the right of its box


@dataclass(frozen=True)
class Slice:
    """A leg's cross section, a distance up from its lower pin."""
    up: float
    half: float
    deep: float
    sunk: float = 0.0

    def ring(self, foot: Vector, along: Vector) -> list[Vector]:
        ahead, inner = along.cross(X), self.half - self.sunk
        edge = self.deep - min(FLANGE, self.deep * 0.6)
        quarter = [(self.half, self.deep), (self.half, edge), (inner, edge - self.sunk * 0.6)]
        side = quarter + [(x, -y) for x, y in reversed(quarter)]
        outline = side + [(-x, -y) for x, y in side]
        return [foot + along * self.up + X * x + ahead * y for x, y in outline]


def _slices() -> list[Slice]:
    """From the rounded foot to the rounded head."""
    corner = math.tan(math.radians(22.5))
    low, high = DEEP
    rise = math.cos(math.radians(LEAN_DEG))

    def deep(up: float) -> float:
        return low + (high - low) * up / LENGTH

    body = [((z - FOOT_Z) / rise, half) for z, half in WIDE]
    (first, foot), (last, head) = body[0], body[-1]
    slices = [Slice(-low, foot, low * corner), Slice(-low * corner, foot, low)]
    slices += [Slice(0.085, foot, deep(0.085)), Slice(0.110, foot, deep(0.110), WEB)]
    slices += [Slice(up, half, deep(up), WEB) for up, half in body[:-1]]
    return slices + [Slice(last, head, deep(last)), Slice(LENGTH + high * corner, head, high), Slice(LENGTH + high, head, high * corner)]


def build(solid: Part, decals: FlatDecals, lean_deg: float = LEAN_DEG) -> None:
    lean = math.radians(lean_deg)
    along = Vector((0, math.sin(lean), math.cos(lean)))
    feet = [Vector((0, y, FOOT_Z)) for y in FEET]
    moved = along * LENGTH - Vector((0, math.sin(math.radians(LEAN_DEG)) * LENGTH, HEAD_Z - FOOT_Z))          # the track's way down
    _base(solid)
    _beams(solid, moved)
    for foot in feet:
        solid.loft([part.ring(foot, along) for part in _slices()], HULL)
        _pin(solid, foot, 0.153, 0.030)
        _lugs(solid, foot, (0.131, 0.149))
        head = foot + along * LENGTH
        _pin(solid, head, BEAM[0] + 0.002, 0.028)
    _ram(solid, Vector((0, RAM_FOOT, FOOT_Z)), Vector((0, RAM_HEAD, HEAD_Z)) + moved)
    _mark_leg(decals, feet[-1], along)


def _base(solid: Part) -> None:
    """The frame in the pit: two long tubes, a tie at each end and a plate under each pair of lugs."""
    back, front = PIT_ENDS[0] + 0.008, PIT_ENDS[1] - 0.010
    low = PIT_FLOOR - 0.004
    for side in (1, -1):
        x0, x1 = sorted(side * x for x in BASE)
        solid.turned(solid.loft([[(x, y, z) for x, z in chamfered(x0, low, x1, BASE_TOP, 0.012)] for y in (back, front)], HULL))
    for y0, y1 in ((back + 0.004, back + 0.052), (front - 0.060, front - 0.004)):
        solid.turned(solid.box((-BASE[0] - 0.01, y0, low), (BASE[0] + 0.01, y1, BASE_TOP - 0.006), HULL))
    for y0, y1 in ((FEET[0] - 0.105, FEET[0] + 0.150), (RAM_FOOT - 0.120, FEET[1] + 0.130)):
        solid.turned(solid.box((-BASE[0] - 0.01, y0, low), (BASE[0] + 0.01, y1, SOLE), HULL))


def _beams(solid: Part, moved: Vector) -> None:
    """The track's side beams under its rails. They are tied at their ends only, so the legs and the ram fold up between them."""
    back, front = TRACK[0] + 0.004, TRACK[1] - 0.010
    top = RAILS - 0.003
    for side in (1, -1):
        x0, x1 = sorted(side * x for x in BEAM)
        solid.box(Vector((x0, back, BEAM_LOW)) + moved, Vector((x1, front, top)) + moved, HULL)
    for y0, y1 in ((back, back + 0.046), (front - 0.046, front)):
        solid.box(Vector((-BEAM[0] - 0.01, y0 + 0.002, BEAM_LOW + 0.004)) + moved, Vector((BEAM[0] + 0.01, y1 - 0.002, top + 0.012)) + moved, HULL)


def _ram(solid: Part, foot: Vector, head: Vector) -> None:
    """The one ram: from the base, behind the front leg, up to the track ahead of the rear leg."""
    along = (head - foot).normalized()
    end = foot + along * BARREL
    solid.turned(solid.rod(foot, end, BARREL_R, UNDER, sides=14))
    solid.turned(solid.rod(end - along * 0.050, end + along * 0.014, BARREL_R + 0.008, HULL, sides=14))
    solid.turned(solid.rod(end, head, ROD_R, STEEL, sides=12))
    for pivot, radius, half, reach in ((foot, 0.050, 0.031, 0.056), (head, 0.042, 0.030, BEAM[0] + 0.002)):
        solid.turned(solid.rod(pivot - X * half, pivot + X * half, radius, HULL, sides=12))
        _pin(solid, pivot, reach, 0.026)
    _lugs(solid, foot, (0.034, 0.054))


def _pin(solid: Part, middle: Vector, half: float, radius: float) -> None:
    solid.turned(solid.rod(middle - X * half, middle + X * half, radius, UNDER, sides=10))


def _lugs(solid: Part, pivot: Vector, across: tuple[float, float]) -> None:
    """The two cheeks that hold a lower pin."""
    outline = [(-0.078, SOLE - 0.004), (0.078, SOLE - 0.004), (0.040, FOOT_Z + 0.046), (-0.040, FOOT_Z + 0.046)]
    for side in (1, -1):
        solid.turned(solid.loft([[(side * x, pivot.y + y, z) for y, z in outline] for x in across], HULL))


def _mark_leg(decals: FlatDecals, foot: Vector, along: Vector) -> None:
    """The middle drone's number and the moving parts sign on the front leg, towards the doors."""
    ahead, tilt = along.cross(X), (DEEP[1] - DEEP[0]) / LENGTH
    face = Frame(foot + ahead * DEEP[0], -X, (along + ahead * tilt).normalized())
    decals.mark(face, 0.0, SIGN_UP, SIGN_W, 17, "Atlas2")
    decals.text(face, NUMBER_AT, "1", NUMBER_H, "TextAtlas")
