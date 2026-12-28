"""The Marmot drone: body, folding outer wings and stabilizers, drawn with the wings open."""
from collections.abc import Sequence

from common import BLACK, GUN, HULL, PLASTIC, UNDER, Part, Point2
from drone_gun import gun_cradle, gun_yoke, nose_mount, radome
from drone_hinge import BODY, WING, Half, barrel, lock_pins
from drone_hull import Skin, body_shell, corner_off, fin_point, fin_shell, paint_rims, window, wing_shell
from drone_marks import body_marks, fin_marks, wing_marks
from drone_size import FOLD_X, HALF_SPAN, MIRROR, WINDOWS, at, lead_y, points
from drone_tail import box_end, box_marks, engines
from finish import bevelled

HULL_EDGE = 0.005                   # metres: what comes off the hull's hard edges; the thin stabilizers have sloped rims instead
FOLD_RIM_Z = -0.0245                # metres: the middle of the leading edge's upright rim at the fold


def build_body() -> dict[str, Part]:
    """Everything that does not fold: hull, engines, nose, turning gun and decals."""
    shell, skin = body_shell()
    shell = _softened(shell)
    small = Part()
    for side in (1, -1):
        _edge_pod(small, side)
        window(small, skin.top, _on(side, WINDOWS[2]), 0.020)
    window(small, skin.top, points(*WINDOWS[0]))
    window(small, skin.top, points(*WINDOWS[1]), 0.020)
    small.add(box_end())
    joint = Part()
    for matrix in (None, MIRROR):
        joint.add(_half_hinge(BODY), matrix)
    marks = Part()
    body_marks(marks, Skin(shell))         # on the finished hull, so lines run out over its soft edges
    corner_off(shell)
    box_marks(marks)
    return {"Hull": shell, "Engines": engines(skin.bottom), "Nose": nose_mount(), "Dome": radome(), "Gun": gun_yoke(), "Cradle": gun_cradle(),
            "Hinge": joint, "Fittings": small, "Decals": marks}


def _softened(shell: Part) -> Part:
    """The hull with its hard edges taken off."""
    shell = bevelled(shell, HULL_EDGE)
    paint_rims(shell, HULL_EDGE)
    return shell


def _on(side: int, outline: Sequence[Point2]) -> list[Point2]:
    """A right-wing outline in metres, on either side, counter-clockwise."""
    placed = points(*outline)
    return placed if side > 0 else [(-x, y) for x, y in reversed(placed)]


def _edge_pod(part: Part, side: int) -> None:
    """The slim pod at the fold, straight out of the middle of the leading edge and no thicker than it: dark band, grey body, bright tip."""
    (x, start), end = at(0.562, lead_y(FOLD_X)), at(0, 0.830)[1]
    along = end - start
    part.lathe((side * x, start, FOLD_RIM_Z), (0, 1, 0), (
        (0.0, 0.025, BLACK), (0.060, 0.025, HULL), (along - 0.014, 0.025, GUN), (along, 0.019, GUN)), sides=14)


def build_wing() -> dict[str, Part]:
    """The right outer wing, open."""
    shell, skin = wing_shell()
    shell = _softened(shell)
    small, marks = Part(), Part()
    x, y = at(0.950, 0.174)         # the light socket near the tip
    part_z = skin.top(x, y)
    small.lathe((x, y, part_z - 0.004), (0, 0, 1), ((0, 0.050, PLASTIC), (0.028, 0.048, PLASTIC), (0.032, 0.044, PLASTIC), (0.032, 0.026, BLACK),
                                                     (0.012, 0.024, BLACK)), sides=12)
    start, end = at(0, 0.360)[1], at(0, 0.505)[1]
    tip_x = HALF_SPAN + 0.013           # its tail stands clear of the wing's end, for a clean taper
    small.lathe((tip_x, start, -0.0025), (0, 1, -0.0245), ((0, 0.012, HULL), (0.070, 0.028, HULL), (end - start - 0.018, 0.028, GUN),
                                                   (end - start, 0.021, GUN)), sides=12)
    wing_marks(marks, Skin(shell))
    return {"Hull": shell, "Hinge": _half_hinge(WING), "Fittings": small, "Decals": marks}


def _half_hinge(half: Half) -> Part:
    part = barrel(half)
    part.add(lock_pins(wing=half is WING))
    return part


def build_fin() -> dict[str, Part]:
    """The right stabilizer, upright and leaning out, standing on the wingtip."""
    shell, skin = fin_shell()
    small, marks = Part(), Part()
    front, tip = fin_point(at(0, 0.119)[1], 0.1195 * HALF_SPAN), fin_point(at(0, -0.068)[1], 0.1195 * HALF_SPAN)
    length = (tip - front).length
    small.lathe(front, tip - front, ((0.0, 0.010, HULL), (0.025, 0.019, HULL), (length * 0.62, 0.019, HULL), (length, 0.004, HULL)), sides=8)
    small.rod(fin_point(at(0, 0.055)[1], 0.079 * HALF_SPAN), fin_point(at(0, 0.004)[1], 0.079 * HALF_SPAN), 0.012, UNDER, sides=6)
    fin_marks(marks, skin)
    return {"Hull": shell, "Fittings": small, "Decals": marks}
