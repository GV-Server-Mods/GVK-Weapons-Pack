"""The plate's underside, seen only where no block lies under the turret: four panels on the bottom face (the nose, the
tail and a wing each side), inside a plain rim, a rib each side of the wide middle
and a keel under the conveyor port, with a few decals. The owner asked for "some panels and details ... simple and
clean but interesting for the rare times players see underneath it" (2026-12-16) and picked a critic's "keel and
wings", then had its sunk bays drawn as seams instead: "I don't think they need to be 3D mesh features, I think you
can just use keen seam decals for those shapes instead" (h79). The field inside a thin rim lies FIELD_DEPTH up, so
its decals stay inside the block: nothing may stand past a mounting face (se-dev-blender, modeling-rules.md, "Scale
and bounding box"). Of a sheet of more details the owner had built bolts in the panels' corners, a plate round the
conveyor port, a #36 pair on the tail's front seam and four jack points on the ribs (h80). The panels and the port's
plate are the plate's dark metal, flush; the keel, the ribs and the rim keep the paint (h81, the owner: "how about
adding some verydark metal panels under there too to match the style?", then of a sheet "wings tail nose port"). The
line round each is the dark metal's own seam, wholly on it, and the #36s lie against it on the dark side (h82, the
owner: "those verydark panels should use the dark metal seam instead too, plus the #36 decals should be on the dark
metal side of the seam rather than the painted"). A second conveyor port under the block's centre cell (h93) lies
on the keel too: it runs on forward to a third rib, with a small dark panel, a cheek, each side of it between that
rib and the front one (the owner's pick of a mock-up, "Keel runs on").
"""
import math
from dataclasses import dataclass

import bmesh
import bpy
from mathutils import Vector
from mathutils.geometry import convex_hull_2d, tessellate_polygon

from build_plate import DOWN, NECK, PANEL_CODE, Plate, cut_from_plate
from common import AXIS_Y, FOOTPRINT, PORT_YS, PORTS, Z_BOTTOM, loft_loops, offset_poly, unique
from decals import (BOLT, BOLT_CLEAR, CODE_MXS, DARK_BANDS, DARK_DETAILS, DETAILS, KEYED_BORE, LONG_RECESS,
                    SHARP_TURN, SIGNS, THIN_CORNER_CUT, THIN_W, Decals, faceted)
from shroud import PROW_RECESS, axis_arrow

PANEL_IN = 0.20             # the panels' outlines, where their dark metal meets the paint, this far in from the band's
                            # face
RIB = 0.20                  # each rib across the plate, centred on the corners of its waist
KEEL = 0.95                 # the keel's half width: the conveyor port's (0.68) and 0.27 m each side; the third
                            # rib's back edge lies as far ahead of the forward port's centre
CORNER_LEG = 0.10           # a panel's corner of 90 degrees or less is cut off this far along each side
FIELD_RIM = 0.05            # the rim left level with the bottom face, in from the band's face: the 12 mm round at
                            # its foot and 38 mm flat
FIELD_DEPTH = 0.004         # the field inside it lies this far up, behind a 45 degree step, so a decal 1.5 mm off it
                            # stays inside the block after the game rounds its vertices
BELOW = 0.05                # the field's cutter reaches this far below the bottom face
FIELD = Z_BOTTOM + FIELD_DEPTH
ARROW_IN = 0.36 * FOOTPRINT # the nose's arrow, back from its panel's front seam
CODE_BEHIND = 0.30          # the code, behind that arrow
SIDE_RECESS = PROW_RECESS   # every #36 here is the prow's length
BOLT_MERGE = 0.25           # a panel's corner bolts nearer each other than this, along a short side, are one bolt
PORT_PLATE = 0.10           # the plate round the conveyor port: its outline this far out from the frame
DARK_BOLT_IN = BOLT / 2 + THIN_W / 2 + BOLT_CLEAR   # a corner bolt's centre from its dark line's, as on the pit's
                                                    # plates (build_azimuth.PIT_BOLT_IN)
JACK = 0.10                 # each jack point (Atlas3 #10, a bore with keyways), across
JACK_X = 1.10 * FOOTPRINT   # on each rib, this far each side of the centre line
PAINT, DARK = 0, 1          # the plate's material indices (build_plate_mesh)


@dataclass
class Panels:
    """Each panel's outline, where its dark metal meets the paint, counter-clockwise seen from above."""
    nose: list[Vector]
    tail: list[Vector]
    wings: tuple[list[Vector], list[Vector]]       # +X, then -X
    cheeks: tuple[list[Vector], list[Vector]]      # beside the keel between the third rib and the front one, +X first
    ribs: tuple[float, float]                       # the front and the rear rib's centre lines (y), with jack points

    def all(self) -> list[list[Vector]]:
        return [self.nose, self.tail, *self.wings, *self.cheeks]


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
    wide middle leaves the prow and the rear block) and ahead of the forward port, and by the keel, from the rear rib
    to the third."""
    field = [Vector(p) for p in offset_poly(plate.outline, PANEL_IN)]
    front_rib, rear_rib = plate.outline[NECK][1], plate.outline[plate.n // 2 - 3][1]
    nose_rib = min(PORT_YS) - KEEL - RIB / 2
    ahead, across = Vector((0.0, -1.0)), Vector((1.0, 0.0))
    middle = _clip(_clip(field, ahead, -(front_rib + RIB / 2)), -ahead, rear_rib - RIB / 2)
    cheek = _clip(_clip(field, ahead, -(nose_rib + RIB / 2)), -ahead, front_rib - RIB / 2)
    return Panels(nose=_panel(_clip(field, -ahead, nose_rib - RIB / 2)),
                  tail=_panel(_clip(field, ahead, -(rear_rib + RIB / 2))),
                  wings=(_panel(_clip(middle, -across, -KEEL)), _panel(_clip(middle, across, -KEEL))),
                  cheeks=(_panel(_clip(cheek, -across, -KEEL)), _panel(_clip(cheek, across, -KEEL))),
                  ribs=(front_rib, rear_rib))


def _line_centre(outline: list[Vector]) -> list[Vector]:
    """The centre line of a dark panel's line, its corners not yet cut: the line's outer edge on the outline."""
    return [Vector(p) for p in offset_poly(outline, THIN_W / 2)]


def _dark_line(outline: list[Vector]) -> list[Vector]:
    """The line round a dark panel: the dark metal's own seam (Atlas4 #3 in its Darker variant, THIN_W wide, as on
    the pit's plates), wholly on the dark metal."""
    return faceted(_line_centre(outline), THIN_CORNER_CUT)


def _join(outline: list[Vector]) -> list[Vector]:
    """Where a dark panel's metal meets the paint: its line's outer edge, the line's corner cuts included."""
    return [Vector(p) for p in offset_poly(_dark_line(outline), -THIN_W / 2)]


def _area(loop: list[Vector]) -> float:
    return abs(sum(a.x * b.y - b.x * a.y for a, b in zip(loop, loop[1:] + loop[:1]))) / 2


def _cap(bm: bmesh.types.BMesh, outer: list[bmesh.types.BMVert], holes: list[list[bmesh.types.BMVert]]) -> None:
    """A flat cap over outer: each hole one dark face, the paint round them filled and merged into as few flat
    faces as it takes."""
    loops = [outer] + holes
    verts = [v for loop in loops for v in loop]
    tris = tessellate_polygon([[v.co for v in loop] for loop in loops])
    paint = [bm.faces.new([verts[i] for i in tri]) for tri in tris]
    filled = sum(f.calc_area() for f in paint)
    wanted = _area([v.co for v in outer]) - sum(_area([v.co for v in hole]) for hole in holes)
    if abs(filled - wanted) > 1e-4:
        raise ValueError(f"field cap filled {filled:.4f} m2 of {wanted:.4f}")
    for f in paint:
        f.material_index = PAINT
    for hole in holes:
        bm.faces.new(hole).material_index = DARK
    within = set(paint)
    inner = [e for e in unique(e for f in paint for e in f.edges) if all(f in within for f in e.link_faces)]
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(0.1), verts=[], edges=inner)


def build_field(plate_ob, plate: Plate, panels: Panels) -> None:
    """The field inside the rim, sunk FIELD_DEPTH into the bottom face by one boolean: the plate's paint, with each
    panel and each port's plate in its dark metal out to its line's outer edge."""
    mouth = [Vector(p) for p in offset_poly(plate.outline, FIELD_RIM)]
    rings = [[Vector((x, y, Z_BOTTOM + rise)) for x, y in offset_poly(mouth, rise)] for rise in (-BELOW, FIELD_DEPTH)]
    cutter = bmesh.new()
    top = loft_loops(cutter, rings, cap_top=False)[-1]
    for f in cutter.faces:
        f.material_index = PAINT
    holes = [[cutter.verts.new((p.x, p.y, FIELD)) for p in _join(outline)]
             for outline in panels.all() + _port_plates()]
    _cap(cutter, top, holes)
    bmesh.ops.recalc_face_normals(cutter, faces=cutter.faces[:])
    cut_from_plate(plate_ob, cutter, "Helper_UnderField", "UnderField", material=None)


def _on_field(x: float, y: float) -> Vector:
    return Vector((x, y, FIELD))


def _seam_recess(dec: Decals, mid: Vector, along: Vector, inward: Vector) -> None:
    """A dark #36 against a dark panel's line, centred on mid on the panel's outline: its wide edge on the line's
    centre line, over the line's inner half as on the prow (seam_recess), so all of it lies on the dark metal."""
    mid = mid + inward.normalized() * (THIN_W / 2)
    half = along.normalized() * (SIDE_RECESS / 2)
    dec.recess(mid - half, mid + half, inward, DOWN, LONG_RECESS, DARK_DETAILS)


def _seam_pair(dec: Decals, panel: list[Vector], end: float, inward: Vector) -> None:
    """A #36 in the middle of each half of a panel's straight front or rear seam (at y end), reaching inward."""
    half = max(p.x for p in panel if abs(p.y - end) < 1e-6)
    for sx in (-1, 1):
        _seam_recess(dec, _on_field(sx * half / 2, end), Vector((1.0, 0.0, 0.0)), inward)


def _merged(spots: list[Vector]) -> list[Vector]:
    """Each run of spots nearer the next than BOLT_MERGE as one bolt, midway between the run's ends."""
    n = len(spots)
    near = [(spots[(i + 1) % n] - spots[i]).length < BOLT_MERGE for i in range(n)]
    start = near.index(False) + 1
    bolts, run = [], []
    for k in range(n):
        i = (start + k) % n
        run.append(spots[i])
        if not near[i]:
            bolts.append((run[0] + run[-1]) / 2)
            run = []
    return bolts


def _corner_bolts(panel: list[Vector]) -> list[Vector]:
    """A bolt in each corner of a panel, DARK_BOLT_IN from its dark line's centre line and clear of the line's
    chamfer there; a short side (a cut corner, the nose's and a wing's ends) has one in its middle."""
    line = _line_centre(panel)
    spots = []
    for i, p in enumerate(line):
        before, after = (line[i - 1] - p).normalized(), (line[(i + 1) % len(line)] - p).normalized()
        half = before.angle(after) / 2
        chamfer = THIN_CORNER_CUT * math.cos(half) if math.pi - 2 * half >= math.radians(SHARP_TURN) else 0.0
        spots.append(p + (before + after).normalized() * max(DARK_BOLT_IN / math.sin(half), chamfer + DARK_BOLT_IN))
    return _merged(spots)


def _port_plates() -> list[list[Vector]]:
    return [_port_plate(name) for name in PORTS]


def _port_plate(name: str) -> list[Vector]:
    """The plate round a conveyor port: its frame's outline seen from below, PORT_PLATE out."""
    port = bpy.data.objects[name]
    flat = [(port.matrix_world @ v.co).to_2d() for v in port.data.vertices]
    hull = [flat[i] for i in convex_hull_2d(flat)]
    hull = [p for i, p in enumerate(hull) if (p - hull[i - 1]).length > 0.001]
    corners = [p for i, p in enumerate(hull)
               if abs((p - hull[i - 1]).normalized().cross((hull[(i + 1) % len(hull)] - p).normalized())) > 1e-3]
    if sum(a.x * b.y - b.x * a.y for a, b in zip(corners, corners[1:] + corners[:1])) < 0:
        corners.reverse()
    return [Vector(p) for p in offset_poly(corners, -PORT_PLATE)]


def _nose_decals(dec: Decals, nose: list[Vector]) -> None:
    """An arrow to the front and the code behind it near the front seam, and a #36 pair on the rear seam."""
    front = min(p.y for p in nose)
    axis_arrow(dec, _on_field(0.0, front + ARROW_IN), DOWN)
    length = PANEL_CODE * (CODE_MXS[2] - CODE_MXS[0]) / (CODE_MXS[3] - CODE_MXS[1])
    # along +X it reads the right way round from below, with the front at its top
    dec.quad(SIGNS, _on_field(0.0, front + ARROW_IN + CODE_BEHIND), DOWN, Vector((1.0, 0.0, 0.0)), length,
             PANEL_CODE, CODE_MXS)
    _seam_pair(dec, nose, max(p.y for p in nose), Vector((0.0, -1.0, 0.0)))


def _tail_decals(dec: Decals, tail: list[Vector]) -> None:
    """An arrow to the front in the tail's middle, and a #36 pair on its front seam, mirroring the nose's."""
    front, rear = min(p.y for p in tail), max(p.y for p in tail)
    axis_arrow(dec, _on_field(0.0, (front + rear) / 2), DOWN)
    _seam_pair(dec, tail, front, Vector((0.0, 1.0, 0.0)))


def underside_decals(dec: Decals, panels: Panels) -> None:
    """The dark lines round the panels and the ports' plates, a dark bolt in each panel's corners; a #36 on each
    wing's outer side, on the turning axis, reaching in; the nose's and the tail's decals; a painted jack point on
    each rib each side."""
    for outline in panels.all() + _port_plates():
        dec.seam([_on_field(p.x, p.y) for p in _dark_line(outline)], DOWN, closed=True, material=DARK_BANDS)
    for outline in panels.all():
        for p in _corner_bolts(outline):
            dec.bolt(_on_field(p.x, p.y), DOWN, material=DARK_DETAILS)
    for wing in panels.wings:
        outer = max(wing, key=lambda p: abs(p.x))
        side = math.copysign(1.0, outer.x)
        _seam_recess(dec, _on_field(outer.x, AXIS_Y), Vector((0.0, 1.0, 0.0)), Vector((-side, 0.0, 0.0)))
    _nose_decals(dec, panels.nose)
    _tail_decals(dec, panels.tail)
    for y in panels.ribs:
        for sx in (-1, 1):
            dec.quad(DETAILS, _on_field(sx * JACK_X, y), DOWN, Vector((1.0, 0.0, 0.0)), JACK, JACK, KEYED_BORE)
