"""The drone's rear: two clusters of three nozzles under the lid, and the box between them with its X plate."""
import math
from collections.abc import Callable

from common import BLACK, GUN, HULL, UNDER, Part, Point2, chamfered, shrink
from decals import FlatDecals, Frame
from drone_hull import BOX_X
from drone_size import BELLY_Z, BOX_TOP, HALF_SPAN, LID, NOZZLE_BACK, NOZZLE_R, NOZZLES, RIDGE_CUT, at, wing_z
from mathutils import Vector

Surface = Callable[[float, float], float]

PLATE_YS = (0.046, 0.030)           # the X plate's front and back, half-span units
PLATE = chamfered(-BOX_X - 0.0010, BELLY_Z - 0.0010, BOX_X + 0.0010, BOX_TOP, RIDGE_CUT)       # 3 mm proud of the box's sides
HANDLE_X, HANDLE_R = 0.142, 0.011   # metres
POD = ((0.182, -0.0480), (0.206, -0.0745), (0.262, -0.0745), (0.352, -0.0280), (0.378, 0.0060))          # an engine pod's section below the lid: flats round the three jets
POD_MIDDLE, POD_TAPER = 0.270, 0.85                              # what its section shrinks to by the front, and about which line
POD_BACK, POD_BEND, POD_TIP = 0.080, 0.100, 0.386                # its rear face, just under the lid's edge; where the ramp starts; its end, right behind the vent
POD_DEEP = 0.024                    # metres: how far the floor lies inside the rim


def engines(underside: Surface) -> Part:
    """Both engine pods: one body each that ramps out of the wing's underside and closes round three jets, right up to the tail's lid."""
    part = Part()
    for side in (1, -1):
        floor = _pod(part, side, underside)
        for x, z in NOZZLES:
            _nozzle(part, side * x * HALF_SPAN, z * HALF_SPAN, floor)
    return part


def _pod(part: Part, side: int, underside: Surface) -> float:
    """The body, its flats all plane: the front end is the rear one scaled down and lifted into the wing. Gives where the floor behind its rim lies."""
    low = POD[1][1]
    tip = underside(side * POD_MIDDLE * HALF_SPAN, at(0, POD_TIP)[1]) / HALF_SPAN + 0.0015

    def ring(scale: float, bottom: float) -> list[Point2]:
        below = [(POD_MIDDLE + (x - POD_MIDDLE) * scale, bottom + (z - low) * scale) for x, z in POD]
        ends = [(x, wing_z(x) - LID + 0.008) for x in (below[-1][0], below[0][0])]                # the top is up inside the lid
        return [(x * HALF_SPAN, z * HALF_SPAN) for x, z in (*below, *ends)]
    outline, back = ring(1.0, low), at(0, POD_BACK)[1]
    floor = back + POD_DEEP
    rings = [(ring(POD_TAPER, tip), at(0, POD_TIP)[1]), (outline, at(0, POD_BEND)[1]), (outline, back + 0.006), (shrink(outline, 0.006), back),
             (shrink(outline, 0.014), back), (shrink(outline, 0.014), floor)]
    faces = part.loft([[(side * x, y, z) for x, z in points] for points, y in rings], UNDER)
    count = len(outline)
    for face in faces[count:4 * count]:
        face.material_index = part.slot(HULL)                       # the ring round the opening
    faces[-1].material_index = part.slot(BLACK)
    part.turned(faces)
    return floor


def _nozzle(part: Part, x: float, z: float, floor: float) -> None:
    """One jet: a collar on the pod's floor, a stepped barrel, a flared bell with a bright lip, a dark throat."""
    length, r = floor - at(0, NOZZLE_BACK)[1], NOZZLE_R
    part.lathe((x, floor, z), (0, -1, 0), (
        (-0.010, r + 0.006, HULL), (POD_DEEP + 0.006, r + 0.006, HULL), (POD_DEEP + 0.012, r - 0.012, UNDER), (0.105, r - 0.012, HULL), (0.117, r - 0.022, UNDER),
        (length - 0.060, r - 0.010, UNDER), (length - 0.012, r - 0.002, GUN), (length, r - 0.006, GUN), (length, r - 0.018, UNDER),
        (length - 0.045, r - 0.026, GUN), (length - 0.055, r - 0.037, BLACK), (length - 0.150, r - 0.052, BLACK)), sides=16)


def box_end() -> Part:
    """The rectangular plate that closes the box, with a pressed rim, and the two grab handles on it."""
    part = Part()
    outline = [(x * HALF_SPAN, z * HALF_SPAN) for x, z in PLATE]
    front, back = at(0, PLATE_YS[0])[1], at(0, PLATE_YS[1])[1]
    rings = [(front + 0.02, 0.0), (back + 0.008, 0.0), (back, 0.008), (back, 0.034), (back + 0.014, 0.044)]
    faces = part.loft([[(x, y, z) for x, z in (shrink(outline, by) if by else outline)] for y, by in rings], HULL)
    faces[-1].material_index = part.slot(UNDER)
    part.turned(faces)
    for way, edge in ((1, BOX_TOP * HALF_SPAN), (-1, BELLY_Z * HALF_SPAN)):
        _handle(part, back, edge - way * 0.021, way)
    return part


def _handle(part: Part, back: float, z: float, way: int) -> None:
    """A round bar on two legs: straight out of the plate's rim, then bent up (way 1) or down (way -1)."""
    leg = [(HANDLE_X, back + 0.010, z), (HANDLE_X, back - 0.048, z), (HANDLE_X, back - 0.080, z + way * 0.040), (HANDLE_X - 0.014, back - 0.088, z + way * 0.050)]
    part.tube(leg + [(-x, y, up) for x, y, up in reversed(leg)], HANDLE_R, UNDER, sides=8)
    for side in (1, -1):
        part.lathe((side * HANDLE_X, back + 0.004, z), (0, -1, 0), ((0, 0.0165, HULL), (0.014, 0.0145, HULL)), sides=8)


def box_marks(part: Part) -> None:
    """Four black slots pointing into the plate's corners, as in the concept."""
    flat = FlatDecals(part)
    y = at(0, PLATE_YS[1])[1] + 0.014
    plate = Frame(Vector((0, y, (BELLY_Z + BOX_TOP) / 2 * HALF_SPAN)), Vector((1, 0, 0)), Vector((0, 0, 1)))
    for angle in (31.0, -31.0, 149.0, -149.0):
        a = math.radians(angle)
        flat.slot(plate, -0.168 * math.sin(a), 0.168 * math.cos(a), angle, "Atlas3_Darker", 0.060)
