"""The equipment in the room's side walls: a hose reel in one opening and a shelf of 30mm magazines in the other. Both are drawn
for the right side, where a wall's own right points to the back.
"""
from collections.abc import Sequence

from mathutils import Matrix, Vector

import kitbash
from bay_shapes import Y, Z, curve, recess
from common import BLACK, GUN, HULL, RUBBER, STEEL, UNDER, Part, Point2
from decals import FlatDecals, Frame
from room_size import leaning

YELLOW, SHINY = "PaintedMetal_Yellow", "Metal_Shiny"
HOSE_SIDE = 1                                # the side with the hose reel; the magazines are on the other
HOSE_D, LIP = 0.200, 0.030                   # how deep the reel's opening is, and the edge round the magazines'
MIRROR = Matrix.Scale(-1, 4, Vector((1, 0, 0)))

REEL, REEL_R, REEL_L = (-0.160, -0.085, -0.065), 0.130, 0.316        # the hose reel's middle, its cheeks and its length
WRAPS, WRAP = 6, (0.105, 0.115)
HOSE, NOZZLE = 0.020, (0.318, -0.075)       # the nozzle hangs upright: its place across and out
PANEL, PANEL_D = ((-0.370, 0.140), (0.385, 0.262)), -0.090            # gauges and sockets over the reel: the box and its face
SOCKETS, GAUGES = (0.110, 0.205, 0.300), (-0.290, -0.212, -0.134)
CARD = 0.010                                 # the gauges' black mounting stands this far off the panel

ALCOVE = ((3.360, 0.215), (3.492, 0.215), (3.492, 0.956), (3.091, 0.956), (2.853, 0.727))      # the shelf's space behind the wall: across the room and up, counter-clockwise
SHELF = (3.080, 0.518, 0.538)               # its front edge, underside and top
SHELF_HALF = 0.884                           # its ends run into the walls
MAG = (0.213, 0.060, 0.130)                 # half a magazine's length and thickness, and its middle above its foot
MAG_BODY = ((-0.130, 0.213, 0.060), (-0.106, 0.213, 0.060), (-0.101, 0.206, 0.054), (-0.095, 0.213, 0.060), (0.095, 0.213, 0.060), (0.108, 0.203, 0.048), (0.122, 0.203, 0.048))
MAG_ROUND = ((-0.168, 0.027, SHINY), (0.045, 0.026, SHINY), (0.092, 0.019, UNDER), (0.152, 0.0145, YELLOW), (0.167, 0.012, SHINY), (0.185, 0.003, SHINY))        # the top round, from its base to its tip
ROUND_UP = 0.132
IN_ROW, APART, EDGE = 4, 0.436, 0.032        # magazines in a row, their distance, and the shelf's raised edge


def cut(cutter: Part, side: int, opening: Sequence[Point2], ends: Point2) -> None:
    """The opening is given on the wall's own board, its ends along the room."""
    if side == HOSE_SIDE:
        recess(cutter, leaning(side), opening, HOSE_D, HULL, HULL, draft=0.012)
        return
    recess(cutter, leaning(side), opening, LIP, HULL, HULL, draft=0.0)
    cutter.prism([(side * x, ends[0], z) for x, z in ALCOVE], Y * (ends[1] - ends[0]), UNDER)


def build(solid: Part, decals: FlatDecals, middles: dict[int, float]) -> None:
    """Each side's equipment, in the middle of its opening."""
    wall = leaning(1, middles[HOSE_SIDE])
    solid.add(_hose_reel(), wall.matrix if HOSE_SIDE == 1 else MIRROR @ wall.matrix)
    _mark_panel(decals, leaning(HOSE_SIDE, middles[HOSE_SIDE]))
    solid.add(_shelf(middles[-HOSE_SIDE]), MIRROR if HOSE_SIDE == 1 else Matrix())
    _mark_magazines(decals, middles[-HOSE_SIDE])


def sign(side: int) -> tuple[int, float]:
    """The warning beside a side's opening: high pressure or ammunition, in Atlas2, and its width."""
    return (18, 0.17) if side == HOSE_SIDE else (52, 0.24)


def _hose_reel() -> Part:
    """A hose reel between two brackets, its hose hung up beside it, and a panel of gauges and sockets."""
    part, low = Part(), -HOSE_D
    x, y, z = REEL
    start = x - REEL_L / 2
    pitch = (REEL_L - 0.036) / WRAPS
    reel = [(0, REEL_R, HULL), (0.018, REEL_R, HULL)]
    for i in range(WRAPS):
        reel += [(0.018 + i * pitch, WRAP[0], RUBBER), (0.018 + (i + 0.5) * pitch, WRAP[1], RUBBER)]
    reel += [(REEL_L - 0.018, WRAP[0], RUBBER), (REEL_L - 0.018, REEL_R, HULL), (REEL_L, REEL_R, HULL)]
    part.lathe((start, y, z), (1, 0, 0), reel, sides=14)
    for at, way in ((start - 0.004, -1), (start + REEL_L + 0.004, 1)):
        part.prism([(at, y + a, b) for a, b in ((-0.100, low - 0.002), (0.100, low - 0.002), (0.036, z + 0.034), (-0.036, z + 0.034))], (way * 0.022, 0, 0), UNDER)
        part.rod((at + way * 0.020, y, z), (at + way * 0.036, y, z), 0.028, YELLOW, sides=12)
    across, out = NOZZLE
    hose = [(start + REEL_L - 0.045, y - 0.098, z - 0.020), (start + REEL_L - 0.040, y - 0.112, z + 0.035), (0.0, y - 0.175, z + 0.078), (0.085, y - 0.240, 0.014),
            (0.195, y - 0.262, -0.008), (0.285, -0.312, -0.045), (across, -0.245, out), (across, -0.185, out)]
    part.tube(curve(hose, 3), HOSE, RUBBER, sides=8)
    part.rod((across, -0.205, out), (across, -0.125, out), 0.030, YELLOW, sides=12)
    part.rod((across, -0.127, out), (across, -0.020, out), 0.024, GUN, sides=12)
    part.rod((across, -0.022, out), (across, 0.040, out), 0.013, STEEL, sides=8)
    for foot, top in ((-0.108, -0.078), (-0.056, -0.026)):                     # the nozzle's clips
        part.turned(part.box((across - 0.042, foot, low - 0.002), (across + 0.042, top, out + 0.032), UNDER))
    (left, foot), (right, top) = PANEL
    part.box((left, foot, low - 0.002), (right, top, PANEL_D), HULL)
    part.turned(part.box((GAUGES[0] - 0.047, foot + 0.016, PANEL_D - 0.004), (GAUGES[-1] + 0.047, top - 0.016, PANEL_D + CARD), BLACK))
    return part


def _mark_panel(d: FlatDecals, wall: Frame) -> None:
    panel = Frame(wall.at(0, (PANEL[0][1] + PANEL[1][1]) / 2, PANEL_D), wall.right, wall.up)
    for x in GAUGES:
        d.mark(Frame(panel.at(0, 0, CARD), panel.right, panel.up), HOSE_SIDE * x, 0.0, 0.062, 39, "Decals")
    for x in SOCKETS:
        d.mark(panel, HOSE_SIDE * x, 0.0, 0.078, 65, "ButtonsAtlas_Darker")
    for up, number in ((0.028, 17), (-0.028, 18)):
        d.mark(panel, HOSE_SIDE * -0.020, up, 0.034, number, "ButtonsAtlas_Darker")


def _magazine() -> Part:
    """Keen's 30mm autocannon magazine in a few faces: its body, and the round that lies on top with its tip towards -X."""
    part = Part()
    part.loft([[(x, y, z) for x, y in ((-a, -b), (a, -b), (a, b), (-a, b))] for z, a, b in MAG_BODY], HULL)
    part.lathe((0, 0, ROUND_UP - MAG[2] + 0.128), (-1, 0, 0), MAG_ROUND, sides=8)
    part.box((0.126, -0.030, 0.100), (0.184, 0.030, 0.164), UNDER)
    return part


def _stack(y: float) -> list[Vector]:
    """Where the magazines stand, broadside to the room: a row on the floor against the back, and one at the front of the shelf."""
    rows = ((ALCOVE[1][0] - MAG[1] - 0.004, ALCOVE[0][1]), (SHELF[0] + 0.012 + MAG[1], SHELF[2]))
    return [Vector((x, y + along, foot + MAG[2])) for x, foot in rows for along in ((k - (IN_ROW - 1) / 2) * APART for k in range(IN_ROW))]


def _shelf(y: float) -> Part:
    """Two rows of magazines, one on the floor and one on a shelf with a yellow edge."""
    part, magazine = Part(), _magazine()
    front, under, top = SHELF
    back = ALCOVE[1][0] + 0.004
    part.box((front, y - SHELF_HALF, under), (back, y + SHELF_HALF, top), UNDER)
    for spot in _stack(y):
        part.add(magazine, Matrix.Translation(spot) @ Matrix.Rotation(1.5707963, 4, "Z"))
    part.box((front - 0.006, y - SHELF_HALF, under - 0.004), (front + 0.006, y + SHELF_HALF, top + EDGE), YELLOW)
    part.turned(part.bm.faces)
    return part


def _mark_magazines(d: FlatDecals, y: float) -> None:
    """Their crossed braces, in Keen's own decal."""
    for spot in _stack(y):
        face = Frame(Vector((-HOSE_SIDE * (spot.x - MAG[1]), spot.y, spot.z)), Y * HOSE_SIDE, Z)
        for points, uvs in kitbash.magazine_braces():
            d.face(face, points, uvs, "Decals")
