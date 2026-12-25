"""The drone bay's sizes, where its drones park and how its doors turn. bay_shell, bay_doors and bay_room build it.

Large grid 3 x 1 x 3 cells. The box fills the two rear rows; the doors swing in the front row.
"""
import math
from dataclasses import dataclass

from mathutils import Matrix, Vector

from drone_size import LOWEST

HALF_W, HALF_H = 3.75, 1.25
BACK, FRONT = -3.75, 1.25
ROOM_W, ROOM_H, ROOM_BACK, ROOM_FRONT = 3.50, 1.025, -3.50, 1.00
CORNER = 0.16                                # radius of the box's four long edges
MOUTH_LIP = 0.043                            # the edge round the opening is this thick all the way, just inside its own rounding
MOUTH_W, MOUTH_H, MOUTH_Y = HALF_W - MOUTH_LIP, HALF_H - MOUTH_LIP, 0.98       # the recess the doors close into; the open upper door just clears its lip
HINGE_Y, HINGE_Z = 1.145, 1.0               # the door hinges, where the old model had them
HINGES = (-2.70, -0.95, 0.95, 2.70)
SIDE_STEP = 1.750                            # the two lower drones, either side of the middle one
STACK = 0.85                                 # the middle one parks this much higher, so a lower one can lift off its sled under it
DRONE_Y = -1.19
DRONE_Z = -(ROOM_H - 0.03) - LOWEST      # the lower drones ride 3 cm off the floor


@dataclass(frozen=True)
class Slot:
    """Where a parked drone sits: its middle, and whether it rides the raised track."""
    name: str
    x: float
    z: float
    raised: bool = False

    @property
    def matrix(self) -> Matrix:
        return Matrix.Translation((self.x, DRONE_Y, self.z))


PORT_PLACE = Matrix.Translation((0, BACK + 0.012, 0))

SLOTS = (Slot("drone_1", 0.0, DRONE_Z + STACK, True), Slot("drone_2", -SIDE_STEP, DRONE_Z), Slot("drone_3", SIDE_STEP, DRONE_Z))


def door_matrix(upper: bool, open_deg: float) -> Matrix:
    way = 1 if upper else -1
    pivot = Vector((0, HINGE_Y, way * HINGE_Z))
    return Matrix.Translation(pivot) @ Matrix.Rotation(math.radians(way * open_deg), 4, 'X') @ Matrix.Translation(-pivot)
