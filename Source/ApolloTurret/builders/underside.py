"""The plate's underside, seen only on a turret hung from a ceiling or a wall: four bays sunk into the bottom face
(the nose, the tail and a wing each side) inside a flat rim, a rib each side of the wide middle and a keel under the
conveyor port, with a few decals on the bays' floors. The owner asked for "some panels and details ... simple and
clean but interesting for the rare times players see underneath it" (2026-12-16) and picked a critic's "keel and
wings", with a pair of recesses filling the nose bay, from a rough preview (h78). The flat faces stay plain, and
nothing stands below the bottom face, the block's mounting face.
"""
import math
from dataclasses import dataclass

import bmesh
from mathutils import Vector

from build_plate import DOWN, NECK, PANEL_CODE, PLATE_BEVEL, ROUND_SEGS, Plate, cut_from_plate
from common import AXIS_Y, Z_BOTTOM, loft_loops, offset_poly
from decals import CODE_MXS, DETAILS, LONG_RECESS, SIGNS, Decals
from shroud import PROW_RECESS, axis_arrow

RIM = 0.20                  # the flat rim round the bays, in from the band's face
RIB = 0.20                  # each rib across the plate, centred on the corners of its waist
KEEL = 0.95                 # the keel's half width: the conveyor port's (0.68) and 0.27 m each side
BAY_DEPTH = 0.035           # every bay's floor above the bottom face; its walls slope 45 degrees
CORNER_LEG = 0.10           # a bay's corner of 90 degrees or less is cut off this far along each side
BELOW = 0.05                # the cutter reaches this far below the bottom face
DIP = 0.002                 # its round's first facet runs on this far below the bottom face, so it crosses it
FLOOR = Z_BOTTOM + BAY_DEPTH
X_PANEL = 0.80              # each wing's X, square, centred on the turning axis across the wing's floor
X_BOLT_IN = 0.04            # a bolt in each of its corners, this far in from both sides
ARROW_IN = 0.36             # the nose's arrow, back from its bay's mouth
CODE_BEHIND = 0.30          # the code, behind that arrow


@dataclass
class Bays:
    """Each bay's mouth, where its wall meets the bottom face (before the round), counter-clockwise from above."""
    nose: list[Vector]
    tail: list[Vector]
    wings: tuple[list[Vector], list[Vector]]       # +X, then -X

    def all(self) -> list[list[Vector]]:
        return [self.nose, self.tail, *self.wings]


def _clip(poly: list[Vector], normal: Vector, limit: float) -> list[Vector]:
    """The part of a polygon where p . normal <= limit."""
    out = []
    for a, b in zip(poly, poly[1:] + poly[:1]):
        da, db = a.dot(normal) - limit, b.dot(normal) - limit
        if da <= 0:
            out.append(a)
        if da * db < 0:
            out.append(a.lerp(b, da / (da - db)))
    return out


def _bay(poly: list[Vector]) -> list[Vector]:
    """A clipped piece of the rim's inside as a bay: convex, its corners of 90 degrees or less cut off."""
    pts = [p for i, p in enumerate(poly) if (p - poly[i - 1]).length > 0.001]
    out = []
    for i, p in enumerate(pts):
        before, after = pts[i - 1] - p, pts[(i + 1) % len(pts)] - p
        if before.x * after.y - before.y * after.x > 0:
            raise ValueError(f"bay not convex at {tuple(p)}")
        if before.angle(after) <= math.radians(90.5):
            out += [p + before.normalized() * CORNER_LEG, p + after.normalized() * CORNER_LEG]
        else:
            out.append(p)
    return out


def under_bays(plate: Plate) -> Bays:
    """The rim's inside cut by the ribs, which lie across the plate at its waist's corners (where the wide middle
    leaves the prow and the rear block), and by the keel, from rib to rib."""
    field = [Vector(p) for p in offset_poly(plate.outline, RIM)]
    front_rib, rear_rib = plate.outline[NECK][1], plate.outline[plate.n // 2 - 3][1]
    ahead, across = Vector((0.0, -1.0)), Vector((1.0, 0.0))
    middle = _clip(_clip(field, ahead, -(front_rib + RIB / 2)), -ahead, rear_rib - RIB / 2)
    return Bays(nose=_bay(_clip(field, -ahead, front_rib - RIB / 2)),
                tail=_bay(_clip(field, ahead, -(rear_rib + RIB / 2))),
                wings=(_bay(_clip(middle, -across, -KEEL)), _bay(_clip(middle, across, -KEEL))))


def _profile() -> list[tuple[float, float]]:
    """A bay's wall in section, as (in from its mouth, up from the bottom face): from below the bottom face, round
    the mouth's fold, up the wall and round the floor's fold onto the floor. Each fold is a round of ROUND_SEGS
    facets PLATE_BEVEL back from it on each face, as the plate's own folds are."""
    t, d = PLATE_BEVEL, BAY_DEPTH
    r = t * (1 + math.sqrt(2))                    # the round's radius over a 45 degree fold
    turns = [math.radians(45.0 * k / ROUND_SEGS) for k in range(ROUND_SEGS + 1)]
    mouth = [(-t + r * math.sin(a), r - r * math.cos(a)) for a in turns]
    floor = [(d + t - r * math.sin(math.radians(45.0) - a), d - r + r * math.cos(math.radians(45.0) - a))
             for a in turns]
    (d0, h0), (d1, h1) = mouth[0], mouth[1]
    run = (d1 - d0) / (h1 - h0)
    dip = (d0 - DIP * run, -DIP)                  # the first facet carried on below the face, so it crosses it
    return [(dip[0] - BELOW, dip[1] - BELOW), dip] + mouth[1:] + floor


def _ring(mouth: list[Vector], inset: float, rise: float) -> list[Vector]:
    return [Vector((x, y, Z_BOTTOM + rise)) for x, y in offset_poly(mouth, inset)]


def build_bays(plate_ob, bays: Bays) -> None:
    """The four bays, sunk into the plate's bottom face by one boolean, in the plate's paint."""
    cutter = bmesh.new()
    profile = _profile()
    for mouth in bays.all():
        loft_loops(cutter, [_ring(mouth, inset, rise) for inset, rise in profile])
    cut_from_plate(plate_ob, cutter, "Helper_UnderBays", "UnderBays", material=0)


def _floor(mouth: list[Vector]) -> list[Vector]:
    """A bay's flat floor, inside the round at its foot, seen from above."""
    return [Vector(p) for p in offset_poly(mouth, BAY_DEPTH + PLATE_BEVEL)]


def _on_floor(x: float, y: float) -> Vector:
    return Vector((x, y, FLOOR))


def _wing_decals(dec: Decals, wing: list[Vector]) -> None:
    """An X across the wing's floor, from the keel to its straight side, with a bolt in each corner."""
    floor = _floor(wing)
    cx = (min(p.x for p in floor) + max(p.x for p in floor)) / 2
    dec.x_panel(_on_floor(cx, AXIS_Y), DOWN, Vector((1.0, 0.0, 0.0)), X_PANEL / 2)
    reach = X_PANEL / 2 - X_BOLT_IN
    for sx in (-1, 1):
        for sy in (-1, 1):
            dec.bolt(_on_floor(cx + sx * reach, AXIS_Y + sy * reach), DOWN)


def _nose_decals(dec: Decals, nose: list[Vector]) -> None:
    """An arrow to the front and the code behind it near the mouth, and a pair of painted #36 recesses against
    the rear wall's foot, reaching forward, one in the middle of each half of it."""
    front = min(p.y for p in nose)
    axis_arrow(dec, _on_floor(0.0, front + ARROW_IN), DOWN)
    length = PANEL_CODE * (CODE_MXS[2] - CODE_MXS[0]) / (CODE_MXS[3] - CODE_MXS[1])
    # along +X it reads the right way round from below, with the front at its top
    dec.quad(SIGNS, _on_floor(0.0, front + ARROW_IN + CODE_BEHIND), DOWN, Vector((1.0, 0.0, 0.0)), length,
             PANEL_CODE, CODE_MXS)
    floor = _floor(nose)
    rear = max(p.y for p in floor)
    half = max(p.x for p in floor if rear - p.y < 1e-6)
    for sx in (-1, 1):
        mid = sx * half / 2
        dec.recess(_on_floor(mid - PROW_RECESS / 2, rear), _on_floor(mid + PROW_RECESS / 2, rear),
                   Vector((0.0, -1.0, 0.0)), DOWN, LONG_RECESS, DETAILS)


def underside_decals(dec: Decals, bays: Bays) -> None:
    """The decals on the bays' floors; an arrow to the front in the tail's middle."""
    for wing in bays.wings:
        _wing_decals(dec, wing)
    _nose_decals(dec, bays.nose)
    tail = _floor(bays.tail)
    axis_arrow(dec, _on_floor(0.0, (min(p.y for p in tail) + max(p.y for p in tail)) / 2), DOWN)
