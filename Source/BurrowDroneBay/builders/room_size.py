"""The room inside the bay: its cross section, its two dark frames, and drawing boards on its plates."""
from mathutils import Vector

from bay_shapes import X, Y, Z
from decals import Frame

FRAMES, FRAME_HALF = (-3.23, 0.49), 0.13    # the dark frames at the gate and at the mouth: their middles along the room, and half their depth
BACK, FRONT = FRAMES[0] + FRAME_HALF, FRAMES[1] - FRAME_HALF          # the light plates run from one to the other
DECK, CEIL, SIDE = -0.905, 0.925, 3.472     # the frames' inner faces: the drones pass 3 cm off their sides
KNEE, LEAN, TOE = 0.0, 2.55, 0.17           # where their sides start to lean in, where that ends at the ceiling, and the cut at their feet
SUNK, SIDE_SUNK = 0.035, 0.023              # the plates between them lie this much further back
WALL, FLOOR = SIDE + SIDE_SUNK, DECK - SUNK          # so the side walls and the deck are here
TOP = LEAN + 0.05                           # and the leaning walls meet the ceiling here
WALL_FOOT, WALL_TOP = Vector((WALL, 0, KNEE + SUNK)), Vector((TOP, 0, CEIL + SUNK))         # the leaning walls' lower and upper edge
SLOPE_HALF = (WALL_TOP - WALL_FOOT).length / 2          # half heights of the leaning walls, the side walls and the cut at their feet
SIDE_HALF = (KNEE + SUNK - DECK + SUNK - TOE) / 2
TOE_HALF = TOE / 2 ** 0.5


def leaning(side: int, y: float = 0.0) -> Frame:
    """The leaning wall's plate on one side: its middle at this depth, up along the slope. Its right points to the back on the right side."""
    foot, top = (Vector((side * p.x, y, p.z)) for p in (WALL_FOOT, WALL_TOP))
    return Frame((foot + top) / 2, Y * -side, (top - foot).normalized())


def side_wall(side: int) -> Frame:
    return Frame(Vector((side * WALL, 0, KNEE + SUNK - SIDE_HALF)), Y * -side, Z)


def toe(side: int) -> Frame:
    """The slanted cut where a side wall meets the deck."""
    return Frame(Vector((side * (WALL - TOE / 2), 0, FLOOR + TOE / 2)), Y * -side, (X * side + Z).normalized())


def deck(y: float = 0.0, sunk: float = SUNK) -> Frame:
    """The floor plates, up towards the doors."""
    return Frame(Vector((0, y, DECK - sunk)), X, Y)


def ceiling() -> Frame:
    return Frame(Vector((0, 0, CEIL + SUNK)), -X, Y)
