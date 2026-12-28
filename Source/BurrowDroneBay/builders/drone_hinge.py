"""The wing fold's hinge, for show: a steel barrel with dark straps set into either half's rib. Nothing of it moves on its own.

Folded, the two stand one over the other and the straps seem to run across both. Open, all of it is shut in the joint.
"""
import math
from dataclasses import dataclass

from mathutils import Vector

from common import BLACK, GUN, HULL, UNDER, Part, Point2
from drone_size import BODY_PIN, BODY_UP_DEG, FOLD_X, GAP, HINGE_POINT, WING_PIN, WING_UP_DEG, at, point

SPAN = (0.105, 0.365)                   # the fold's thickest, straightest stretch, half-span units
STRAPS, STRAP_W, STRAP_H = 4, 0.075, 0.004
LIP = 0.004                             # metres of skin left over the pocket
ROOM_BELOW, ROOM_BESIDE = 0.012, 0.004
BITE = 0.001                            # how far a barrel runs into the lip, so no light shows between them
BEHIND = 0.001                          # the straps stay this far behind the rib, so nothing shows in the open joint
BACK = 0.010                            # the pocket's back wall, behind the barrel's middle
ROUND_FROM_DEG, ROUND_TO_DEG, STEP_DEG = -20.0, 200.0, 25.0          # 0 is straight up, 90 out of the pocket


@dataclass(frozen=True)
class Half:
    """One half's barrel in the plane across the fold: its middle, which way that half's skin faces, and its side of the fold."""
    pin: Vector
    up_deg: float
    side: int                           # -1 the body, 1 the outer wing

    @property
    def up(self) -> Vector:
        return _way(self.up_deg)

    @property
    def inward(self) -> Vector:
        """Along the skin, away from the fold."""
        return Vector((self.up.y, -self.up.x)) * self.side

    @property
    def lid(self) -> float:
        """From the barrel's middle up to the underside of the lip."""
        return (AXIS - self.pin).dot(self.up) - LIP

    def round(self, start_deg: float, radius: float) -> list[Vector]:
        """Points round the barrel's open side, from this far past straight up to where the pocket's back wall hides it."""
        steps = math.ceil((ROUND_TO_DEG - start_deg) / STEP_DEG)
        turns = (start_deg + (ROUND_TO_DEG - start_deg) * k / steps for k in range(steps + 1))
        return [self.pin + _way(self.up_deg + self.side * turn) * radius for turn in turns]


def _way(deg: float) -> Vector:
    a = math.radians(deg)
    return Vector((math.cos(a), math.sin(a)))


AXIS = Vector((HINGE_POINT.x, HINGE_POINT.z))
BODY, WING = Half(BODY_PIN, BODY_UP_DEG, -1), Half(WING_PIN, WING_UP_DEG, 1)
START, STOP = at(0, SPAN[0])[1], at(0, SPAN[1])[1]


def _along(part: Part, outline: list[Vector], start: float, stop: float, material: str) -> None:
    part.prism([(x, start, z) for x, z in outline], (0, stop - start, 0), material)


def _straps() -> list[Point2]:
    pitch = (STOP - START - STRAP_W) / (STRAPS - 1)
    return [(START + k * pitch, START + k * pitch + STRAP_W) for k in range(STRAPS)]


def pocket(half: Half) -> Part:
    """What one half gives up for the hinge: open at the rib only, under a lip of skin."""
    top = AXIS - half.up * LIP
    out, back = half.inward * -0.05, half.inward * ((half.pin - AXIS).dot(half.inward) + BACK)
    down = half.up * -(half.lid * 2 + ROOM_BELOW)
    part = Part()
    _along(part, [top + out, top + back, top + back + down, top + out + down], START - ROOM_BESIDE, STOP + ROOM_BESIDE, UNDER)
    part.turned(part.bm.faces)
    return part


def barrel(half: Half) -> Part:
    """One half's steel barrel, and its straps running up into the lip of skin."""
    part = Part()
    straps, radius = _straps(), half.lid + BITE
    strap = half.round(90, radius + STRAP_H)
    top = AXIS - half.up * (LIP / 2)
    strap = [half.pin + half.inward * (BACK + 0.005) + half.up * (half.lid + LIP / 2), top + half.inward * (GAP + BEHIND), *strap]
    for (_, start), (stop, _) in zip(straps, straps[1:]):
        _along(part, half.round(ROUND_FROM_DEG, radius), start - 0.002, stop + 0.002, GUN)
    for start, stop in straps:
        _along(part, strap, start, stop, HULL)
    return part


def lock_pins(wing: bool) -> Part:
    """Ahead of the hinge: steel pins on the outer wing, the sockets that take them on the body."""
    part = Part()
    for y, z in ((0.430, 0.014), (0.530, 0.009), (0.630, 0.004)):
        place = point(FOLD_X, y, z)
        if wing:
            part.lathe(place + Vector((0.012, 0, 0)), (-1, 0, 0), ((0, 0.034, UNDER), (0.012, 0.034, UNDER), (0.012, 0.021, GUN),
                                                                     (0.034, 0.015, GUN)), sides=10)
        else:
            part.lathe(place - Vector((0.012, 0, 0)), (1, 0, 0), ((0, 0.036, GUN), (0.0130, 0.036, GUN), (0.0130, 0.025, BLACK)), sides=10)
    return part
