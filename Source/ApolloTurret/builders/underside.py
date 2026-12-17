"""The plate's underside, seen only where no block lies under the turret: four panels outlined in Keen's classic seam
on the bottom face (the nose, the tail and a wing each side), inside a plain rim, a rib each side of the wide middle
and a keel under the conveyor port, with a few decals. The owner asked for "some panels and details ... simple and
clean but interesting for the rare times players see underneath it" (2026-12-16) and picked a critic's "keel and
wings", then had its sunk bays drawn as seams instead: "I don't think they need to be 3D mesh features, I think you
can just use keen seam decals for those shapes instead" (h79). The field inside a thin rim lies FIELD_DEPTH up, so
its decals stay inside the block: nothing may stand past a mounting face (se-dev-blender, modeling-rules.md, "Scale
and bounding box").
"""
import math
from dataclasses import dataclass

import bmesh
from mathutils import Vector

from build_plate import DOWN, NECK, PANEL_CODE, Plate, cut_from_plate
from common import AXIS_Y, Z_BOTTOM, loft_loops, offset_poly
from decals import CODE_MXS, CORNER_CUT, DETAILS, LONG_RECESS, SIGNS, Decals, faceted
from shroud import PROW_RECESS, axis_arrow

PANEL_IN = 0.20             # the panels' seams, their centre lines this far in from the band's face
RIB = 0.20                  # each rib across the plate, centred on the corners of its waist
KEEL = 0.95                 # the keel's half width: the conveyor port's (0.68) and 0.27 m each side
CORNER_LEG = 0.10           # a panel's corner of 90 degrees or less is cut off this far along each side
FIELD_RIM = 0.05            # the rim left level with the bottom face, in from the band's face: the 12 mm round at
                            # its foot and 38 mm flat
FIELD_DEPTH = 0.004         # the field inside it lies this far up, behind a 45 degree step, so a decal 1.5 mm off it
                            # stays inside the block after the game rounds its vertices
BELOW = 0.05                # the field's cutter reaches this far below the bottom face
FIELD = Z_BOTTOM + FIELD_DEPTH
ARROW_IN = 0.36             # the nose's arrow, back from its panel's front seam
CODE_BEHIND = 0.30          # the code, behind that arrow
SIDE_RECESS = PROW_RECESS   # every #36 here is the prow's length


@dataclass
class Panels:
    """Each panel's seam centre line, counter-clockwise seen from above."""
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


def _panel(poly: list[Vector]) -> list[Vector]:
    """A clipped piece of the plate's inside as a panel: convex, its corners of 90 degrees or less cut off."""
    pts = [p for i, p in enumerate(poly) if (p - poly[i - 1]).length > 0.001]
    out = []
    for i, p in enumerate(pts):
        before, after = pts[i - 1] - p, pts[(i + 1) % len(pts)] - p
        if before.x * after.y - before.y * after.x > 0:
            raise ValueError(f"panel not convex at {tuple(p)}")
        if before.angle(after) <= math.radians(90.5):
            out += [p + before.normalized() * CORNER_LEG, p + after.normalized() * CORNER_LEG]
        else:
            out.append(p)
    return out


def under_panels(plate: Plate) -> Panels:
    """The plate's outline PANEL_IN in, cut by the ribs, which lie across the plate at its waist's corners (where the
    wide middle leaves the prow and the rear block), and by the keel, from rib to rib."""
    field = [Vector(p) for p in offset_poly(plate.outline, PANEL_IN)]
    front_rib, rear_rib = plate.outline[NECK][1], plate.outline[plate.n // 2 - 3][1]
    ahead, across = Vector((0.0, -1.0)), Vector((1.0, 0.0))
    middle = _clip(_clip(field, ahead, -(front_rib + RIB / 2)), -ahead, rear_rib - RIB / 2)
    return Panels(nose=_panel(_clip(field, -ahead, front_rib - RIB / 2)),
                  tail=_panel(_clip(field, ahead, -(rear_rib + RIB / 2))),
                  wings=(_panel(_clip(middle, -across, -KEEL)), _panel(_clip(middle, across, -KEEL))))


def build_field(plate_ob, plate: Plate) -> None:
    """The field inside the rim, sunk FIELD_DEPTH into the bottom face by one boolean, in the plate's paint."""
    mouth = [Vector(p) for p in offset_poly(plate.outline, FIELD_RIM)]
    rings = [[Vector((x, y, Z_BOTTOM + rise)) for x, y in offset_poly(mouth, rise)] for rise in (-BELOW, FIELD_DEPTH)]
    cutter = bmesh.new()
    loft_loops(cutter, rings)
    cut_from_plate(plate_ob, cutter, "Helper_UnderField", "UnderField", material=0)


def _on_field(x: float, y: float) -> Vector:
    return Vector((x, y, FIELD))


def _seam_recess(dec: Decals, mid: Vector, along: Vector, inward: Vector) -> None:
    """A painted #36 centred on mid on a seam's centre line, over its inner half, as on the prow (seam_recess)."""
    half = along.normalized() * (SIDE_RECESS / 2)
    dec.recess(mid - half, mid + half, inward, DOWN, LONG_RECESS, DETAILS)


def _nose_decals(dec: Decals, nose: list[Vector]) -> None:
    """An arrow to the front and the code behind it near the front seam, and a pair of #36 on the rear seam, one in
    the middle of each half of it, reaching forward."""
    front = min(p.y for p in nose)
    axis_arrow(dec, _on_field(0.0, front + ARROW_IN), DOWN)
    length = PANEL_CODE * (CODE_MXS[2] - CODE_MXS[0]) / (CODE_MXS[3] - CODE_MXS[1])
    # along +X it reads the right way round from below, with the front at its top
    dec.quad(SIGNS, _on_field(0.0, front + ARROW_IN + CODE_BEHIND), DOWN, Vector((1.0, 0.0, 0.0)), length,
             PANEL_CODE, CODE_MXS)
    rear = max(p.y for p in nose)
    half = max(p.x for p in nose if rear - p.y < 1e-6)
    for sx in (-1, 1):
        _seam_recess(dec, _on_field(sx * half / 2, rear), Vector((1.0, 0.0, 0.0)), Vector((0.0, -1.0, 0.0)))


def underside_decals(dec: Decals, panels: Panels) -> None:
    """The panels' seams; a #36 on each wing's outer seam, on the turning axis, reaching in; the nose's decals; an
    arrow to the front in the tail's middle."""
    for outline in panels.all():
        dec.seam(faceted([_on_field(p.x, p.y) for p in outline], CORNER_CUT), DOWN, closed=True)
    for wing in panels.wings:
        outer = max(wing, key=lambda p: abs(p.x))
        side = math.copysign(1.0, outer.x)
        _seam_recess(dec, _on_field(outer.x, AXIS_Y), Vector((0.0, 1.0, 0.0)), Vector((-side, 0.0, 0.0)))
    _nose_decals(dec, panels.nose)
    tail = panels.tail
    axis_arrow(dec, _on_field(0.0, (min(p.y for p in tail) + max(p.y for p in tail)) / 2), DOWN)
