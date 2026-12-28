"""The loading gate in the room's rear bulkhead: Keen's large conveyor port drawn out to the width of a folded drone."""
from mathutils import Matrix, Vector

import kitbash
from bay_shapes import X, Z, cut_corners, plate, recess
from common import HULL, PAINT, UNDER, Part, Point2, subtract
from decals import FlatDecals, Frame
from room_size import CEIL, DECK, SIDE

BULKHEAD, SURROUND = -3.435, -3.412         # faces of the bulkhead and of the paintable plate round the gate
FACE = -3.405                               # the yellow frame's: no part of a parked drone reaches further back
SCALE, DEPTH = 1.15, 0.86                   # Keen's frame grows a little; its shutter comes forward to clear the rear wall
PULL = 1.05                                 # each half moves this far out, and the middle stretches between them
MIDDLE_Z = -0.06
THROUGH = 0.10                              # its opening goes right through the bulkhead
TRENCH = 0.040                              # the gap round the yellow frame
PLATE = (2.36, -0.915, 0.935)               # the surround: half its width, bottom and top
PLATE_CUTS = (0.10, 0.16)                    # its lower and upper corners
GAP = 0.009                                 # the seam beside it runs this far out, so its edge reads against the bulkhead
PLATE_BOLTS = ((2.285, -0.800), (2.285, 0.690))
CONTROL, CONTROL_UP = cut_corners(-0.150, -0.330, 0.150, 0.330, [0.0, 0.07, 0.0, 0.07]), 0.034          # the loader's panel beside the gate, and how far it stands out
CONTROL_AT, CONTROL_SIDE = (2.118, -0.040), 1          # its middle; on the magazines' side only
SEAM_Z = -0.402                              # the bulkhead's seam runs on from the bumpers' upper edge
SIGN = (0.44, 0.777, 1.62, 0.907)


def _gate_outline() -> list[Point2]:
    """The yellow frame's own outline with the gap round it."""
    half, cut = kitbash.PORT_HALF * SCALE + TRENCH, kitbash.PORT_CUT * SCALE + TRENCH * 0.6
    return cut_corners(-half - PULL, MIDDLE_Z - half, half + PULL, MIDDLE_Z + half, [cut] * 4)


def _wall(y: float) -> Frame:
    return Frame(Vector((0, y, 0)), -X, Z)


def add_kit(part: Part) -> None:
    part.add(kitbash.build_gate(SCALE, PULL, DEPTH), Matrix.Translation((0, FACE, MIDDLE_Z)))


def build(solid: Part, decals: FlatDecals) -> None:
    solid.add(_bulkhead())
    solid.add(_surround())
    wall, face = _wall(SURROUND), _wall(SURROUND + 0.027)
    for side, words in ((-1, "DRONE"), (1, "LOADER")):
        left, right = sorted((side * SIGN[0], side * SIGN[2]))
        plate(solid, wall, cut_corners(left, SIGN[1], right, SIGN[3], [0.05, 0.05, 0.0, 0.0]), -0.010, 0.027, 0.006, HULL)
        decals.text(face, ((left + right) / 2, (SIGN[1] + SIGN[3]) / 2), words, 0.085, "TextAtlas")
        for x in (left + 0.055, right - 0.055):
            decals.bolt(face, x, SIGN[3] - 0.035, "Atlas3_Darker")
        for x, z in PLATE_BOLTS:
            decals.bolt(wall, side * x, z, "Atlas3_Colorable")
        x, foot, head = PLATE[0] + GAP, PLATE[1] + PLATE_CUTS[0], PLATE[2] - PLATE_CUTS[1]
        beside = [(x - foot + DECK, DECK), (x, foot), (x, head), (x - CEIL + head, CEIL)]            # from the frame's sill to its top
        decals.lines(_wall(BULKHEAD), [([(side * a, z) for a, z in beside], False), ([(side * x, SEAM_Z), (side * SIDE, SEAM_Z)], False)], "Atlas4_Colorable")
    decals.mark(_wall(BULKHEAD), -CONTROL_SIDE * 2.62, 0.02, 0.050, 41, "Atlas3_Colorable")
    _control(solid, decals)


def _bulkhead() -> Part:
    slab, cutter = Part(), Part()
    slab.box((-3.510, -3.512, -1.034), (3.510, BULKHEAD, 1.034), PAINT)
    wall = _wall(BULKHEAD)
    recess(cutter, wall, _gate_outline(), THROUGH, UNDER, HULL, draft=0.0)
    return subtract(slab, cutter)


def _surround() -> Part:
    """The paintable plate round the gate."""
    sheet, cutter, wall = Part(), Part(), _wall(SURROUND)
    width, low, high = PLATE
    plate(sheet, wall, cut_corners(-width, low, width, high, [PLATE_CUTS[0]] * 2 + [PLATE_CUTS[1]] * 2), BULKHEAD - SURROUND - 0.010, 0.0, 0.010)
    recess(cutter, wall, _gate_outline(), THROUGH, UNDER, HULL, draft=0.0)
    return subtract(sheet, cutter)


def _control(solid: Part, decals: FlatDecals) -> None:
    """The loader's own panel: its lock lamp, a keypad and two sockets."""
    at = Frame(_wall(SURROUND).at(CONTROL_SIDE * CONTROL_AT[0], CONTROL_AT[1]), -X, Z)
    plate(solid, at, CONTROL, -0.010, CONTROL_UP, 0.008, HULL)
    face = Frame(at.at(0, 0, CONTROL_UP), -X, Z)
    decals.mark(face, 0.0, 0.245, 0.070, 18, "ButtonsAtlas_Darker")
    decals.text(face, (0.0, 0.165), "LOCKED", 0.045, "TextAtlas")
    decals.mark(face, 0.0, 0.0, 0.115, 21, "ButtonsAtlas_Darker")
    for x in (-0.055, 0.055):
        decals.mark(face, x, -0.215, 0.090, 65, "ButtonsAtlas_Darker")
