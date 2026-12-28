"""The Marmot drone's measurements, in units of its half span: x outward, y forward, z up.

Read off the concept pictures: mirrored landmarks in the front close-up and the top view were solved together for both
cameras and every point's place (most within 3 pixels). The underside is not in any picture and is our own.
"""
import math
from collections.abc import Sequence

from mathutils import Matrix, Vector

from common import Point2

HALF_SPAN = 2.82
MIDDLE_Y = 0.71                     # the point that becomes the drone's origin
FOLD_X = 0.58
GAP = 0.002                         # metres: half the open joint between body and outer wing
MIRROR = Matrix.Scale(-1, 4, (1, 0, 0))

DECK_Z, DECK_FRONT_Z = 0.186, 0.182
NOTCH = ((0.1686, 0.780), (0.2769, 0.945), (0.290, 1.100))     # metres: the right edge of the hull's opening for the nose block, 10 mm clear of it all round
NOSE_Y = 1.045                      # the hull's flat front, either side of the gun
WINDOWS = (                         # the front one, the slit behind it, and the right-hand side one
    ((-0.042, 0.826), (0.042, 0.826), (0.040, 0.969), (-0.040, 0.969)),
    ((-0.036, 0.776), (0.036, 0.776), (0.036, 0.813), (-0.036, 0.813)),
    ((0.0605, 0.866), (0.080, 0.842), (0.121, 0.832), (0.126, 0.854), (0.090, 0.923), (0.0605, 0.921)))
RISE_FROM = 0.389                   # the hull's front rises steadily from here to the nose
NOSE_LIFT = 0.095                   # metres: how far everything at the nose stands above the concept, so gun and radome hang less
CORNER = ((0.1035, -0.0870), (0.1795, -0.0567), (0.1795, -0.0305), (0.1035, -0.0002))      # the wing root's end there before the lift, x and z: isosceles, its tip outward
TIP_LEAD = 0.480                    # where the leading edge ends at the wingtip
RECESS_FRONT = 0.155                # the engine recess under the tail runs back from here
BELLY_Z = -0.072                    # the ridge's bottom at the tail, also the rear box's
RIDGE_X, RIDGE_CUT = 0.0755, 0.0120 # half width of ridge and box, and the cut along their lower edges
BOX_TOP = 0.158
LID = 0.022                         # how thick the wing is left over the engine recess

FOLD_DEG = 166.0
HINGE_POINT = Vector((FOLD_X * HALF_SPAN, 0, (0.205 - 0.27 * FOLD_X) * HALF_SPAN))          # in the skin: any deeper, and the folded wing presses on the body's decals beside it
TIP_Z = 0.012                       # the outer wing's top at its tip, in line with the hinge
BARREL_ARM = 0.066                  # metres: from the fold's axis to the middle of either barrel of the hinge, which sets how thick they are
BARRELS_APART_DEG = 97.0            # as seen from that axis with the wing folded: they stand straight over one another
FIN_CANT_DEG = 20.0
FIN_PARKED_DEG = 63.0               # folded, a stabilizer leans in 7 degrees past its wing, over the back
FIN_FOOT = Vector((HALF_SPAN, 0, 0))

ENGINE_X = 0.278                    # middle of each nozzle cluster, where the thruster flames are
NOZZLES = ((0.236, 0.066), (0.236, -0.024), (0.324, 0.020))
NOZZLE_R, NOZZLE_BACK = 0.118, -0.010

LOWEST = -0.361                     # metres: parked drones hang 3 cm clear of the floor below this height

TURRET = Vector((0, 1.030, 0))      # metres: the axis the gun turns about
GUN_DOWN_DEG = 70                   # how far it tilts down
GUN_SWING_DEG = 125                 # how far it turns either way before the barrel meets the radome's fairing behind it
GUN_LEVEL_DEG, GUN_DIP_DEG = 70, 15  # level this far either way; past that it dips to clear the end caps and the belly
BARREL_Z = -0.221 + NOSE_LIFT
MUZZLE = Vector((0, 1.645, BARREL_Z))


def at(x: float, y: float) -> Point2:
    """Half-span units to metres."""
    return x * HALF_SPAN, (y - MIDDLE_Y) * HALF_SPAN


def point(x: float, y: float, z: float) -> Vector:
    return Vector((*at(x, y), z * HALF_SPAN))


def rise(y: float) -> float:
    """How far the hull is lifted at y, half-span units: nothing behind the deck, the full lift at the nose."""
    return NOSE_LIFT / HALF_SPAN * max(0.0, (y - RISE_FROM) / (NOSE_Y - RISE_FROM))


def lead_y(x: float, inside: float = 0.0) -> float:
    """The leading edge, one straight line from nose to wingtip, or a line this far behind it."""
    start = CORNER[1][0]
    return NOSE_Y + (TIP_LEAD - NOSE_Y) * (x - start) / (1 - start) - inside


def points(*pairs: Point2) -> list[Point2]:
    return [at(x, y) for x, y in pairs]


def mirrored(outline: Sequence[Point2]) -> list[Point2]:
    """The same outline on the other wing, still counter-clockwise."""
    return [(-x, y) for x, y in reversed(outline)]


def wing_z(x: float) -> float:
    """Height of the flat wing panel behind the vents, half-span units."""
    return 0.205 - 0.27 * x


def _pins() -> tuple[Vector, Vector, float, float]:
    """The middles of the hinge's barrels in the body and in the outer wing, across the fold, and which way the skin over each faces.

    Both stand equally deep under their own skin.
    """
    body_skin, wing_skin = 180 - math.degrees(math.atan(0.27)), math.degrees(math.atan((TIP_Z - wing_z(FOLD_X)) / (1 - FOLD_X)))
    margin = (FOLD_DEG + BARRELS_APART_DEG - (body_skin - wing_skin)) / 2
    middle = Vector((HINGE_POINT.x, HINGE_POINT.z))
    body, wing = (middle + BARREL_ARM * Vector((math.cos(math.radians(a)), math.sin(math.radians(a)))) for a in (body_skin + margin, wing_skin - margin))
    return body, wing, body_skin - 90, wing_skin + 90


BODY_PIN, WING_PIN, BODY_UP_DEG, WING_UP_DEG = _pins()


def fold_matrix(fold_deg: float) -> Matrix:
    """How the right outer wing moves: one plain turn about the fold's axis in the skin."""
    return Matrix.Translation(HINGE_POINT) @ Matrix.Rotation(-math.radians(fold_deg), 4, 'Y') @ Matrix.Translation(-HINGE_POINT)


def fin_matrix(flat: float) -> Matrix:
    """How the right stabilizer lies down on its wing: 0 upright, 1 as it is parked."""
    return (Matrix.Translation(FIN_FOOT) @ Matrix.Rotation(math.radians(FIN_PARKED_DEG) * flat, 4, 'Y')
            @ Matrix.Translation(-FIN_FOOT))
