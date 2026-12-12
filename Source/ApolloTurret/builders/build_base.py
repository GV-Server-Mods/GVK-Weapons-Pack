"""Fixed base of the Apollo: the flat base plate, the flared octagonal pedestal and the toothed bull gear.

Sizes are measured from the concept sheet at 147.1 px/m (the Artemis gun's 12.45 m length in the top and side
views); the table is in docs/design/apollo-turret/design.md, "Measured targets".
"""
import math
import bpy
import bmesh
from mathutils import Matrix, Vector
from common import (AXIS_Y, Z_BOTTOM, BASE_TOP, PED_TOP, GEAR_BOTTOM, GEAR_TOP, ROTOR_BOTTOM, Face, finalize,
                    add_cyl, add_prism, add_bolt, loft_loops, offset_poly, offset_in_plane, octagon, strip)

UP = Vector((0, 0, 1))

# Base plate outline (half-width on the gun's left, y), nose to rear; mirrored for the right side.
PLATE_LEFT = [(0.44, -2.52), (0.92, -2.17), (1.40, 0.45), (2.255, 1.62), (2.255, 3.40), (1.60, 4.33),
              (1.545, 5.02), (1.39, 5.40)]
NECK = 2                    # outline index where the prow starts; ahead of it the plate top slopes down
PLATE_BAND = 0.10           # vertical edge band under the chamfer
PLATE_INSET = 0.30          # chamfer width seen from above
PROW_DROP = 0.16            # the plate thins from 0.46 m at the neck to 0.30 m at the nose
# Dark pads on the chamfer: (left-side segment, t0, t1); mirrored to the right.
PADS = [(2, 0.20, 0.86), (3, 0.12, 0.93), (4, 0.14, 0.86)]

PED_FOOT_A, PED_FOOT_H, PED_FOOT_Z = 1.86, 0.65, 0.08     # dark plinth lip: apothem, flat half-width, height
PED_BOTTOM_A, PED_BOTTOM_H = 1.735, 0.60
PED_TOP_A, PED_TOP_H = 1.315, 0.52
GEAR_R_ROOT, GEAR_R_TIP, GEAR_TEETH = 1.205, 1.25, 120

# Raised panel outlines in face fractions (s along the face, t up it), counter-clockwise from outside.
FLAT_PANEL = [(0.14, 0.10), (0.38, 0.10), (0.42, 0.16), (0.58, 0.16), (0.62, 0.10), (0.86, 0.10), (0.90, 0.16),
              (0.90, 0.84), (0.86, 0.90), (0.62, 0.90), (0.58, 0.84), (0.42, 0.84), (0.38, 0.90), (0.14, 0.90),
              (0.10, 0.84), (0.10, 0.16)]
DIAG_PANEL = [(0.14, 0.10), (0.86, 0.10), (0.90, 0.16), (0.90, 0.40), (0.85, 0.46), (0.85, 0.60), (0.90, 0.66),
              (0.90, 0.84), (0.86, 0.90), (0.14, 0.90), (0.10, 0.84), (0.10, 0.16)]
DRIVE_PANEL = [(0.30, 0.07), (0.70, 0.07), (0.70, 0.40), (0.88, 0.58), (0.88, 0.86), (0.83, 0.92), (0.17, 0.92),
               (0.12, 0.86), (0.12, 0.58), (0.30, 0.40)]
CORNER_BOLTS = [(0.17, 0.18), (0.83, 0.18), (0.17, 0.82), (0.83, 0.82)]
DRIVE_BOLTS = [(0.36, 0.13), (0.64, 0.13), (0.19, 0.84), (0.81, 0.84)]
PANEL_H = 0.012
SEAM_W = 0.012              # width of the dark line a panel's backing shows round it


class Parts:
    """The bmeshes of one build step, one per material."""

    def __init__(self):
        self.paint = bmesh.new()
        self.dark = bmesh.new()
        self.seam = bmesh.new()
        self.metal = bmesh.new()

    def finish(self, prefix, col, parent):
        finalize(self.paint, prefix + "Panels", col, "PaintedMetal_Colorable", parent, bevel=0.004)
        finalize(self.dark, prefix + "Dark", col, "PaintedMetal_VeryDark", parent)
        finalize(self.seam, prefix + "Seams", col, "PaintedMetal_Darker", parent)
        finalize(self.metal, prefix + "Bolts", col, "Metal_Dull", parent)


def plate_outline():
    right = [(-x, y) for x, y in reversed(PLATE_LEFT)]
    return PLATE_LEFT + right          # counter-clockwise seen from above


def plate_top_loop():
    """The plate's top edge: the outline inset by the chamfer, the prow sloping down to the nose."""
    top = offset_poly(plate_outline(), PLATE_INSET)
    y_neck, y_nose = top[NECK][1], top[0][1]
    return [Vector((x, y, prow_z(y, y_neck, y_nose))) for x, y in top]


def prow_z(y, y_neck, y_nose):
    t = min(max((y_neck - y) / (y_neck - y_nose), 0.0), 1.0)
    return BASE_TOP - PROW_DROP * t


def build_plate(col, parent):
    out = plate_outline()
    top_pts = plate_top_loop()
    n = len(out)
    right_neck = n - 1 - NECK
    bm = bmesh.new()
    lo = [bm.verts.new((x, y, Z_BOTTOM)) for x, y in out]
    band = [bm.verts.new((x, y, Z_BOTTOM + PLATE_BAND)) for x, y in out]
    top = [bm.verts.new(p) for p in top_pts]
    for a, b in ((lo, band), (band, top)):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(list(reversed(lo)))
    bm.faces.new(top[:NECK + 1] + top[right_neck:])     # prow deck
    bm.faces.new(top[NECK:right_neck + 1])              # main deck
    finalize(bm, "Base_Plate", col, "PaintedMetal_Colorable", parent, bevel=0.012)

    band_pts = [Vector((x, y, Z_BOTTOM + PLATE_BAND)) for x, y in out]
    parts = Parts()
    for seg, t0, t1 in PADS:
        for i, u0, u1 in ((seg, t0, t1), (n - 2 - seg, 1 - t1, 1 - t0)):
            chamfer = Face(band_pts[i], band_pts[i + 1], top_pts[i], top_pts[i + 1])
            add_prism(parts.seam, chamfer.poly([(u0, 0.10), (u1, 0.10), (u1 - 0.05, 0.90), (u0 + 0.05, 0.90)]),
                      chamfer.nrm, 0.008, lift=0.001)
            add_prism(parts.seam, chamfer.poly([(u0 + 0.10, 0.10), (u1 - 0.10, 0.10), (u1 - 0.12, 0.26),
                                                (u0 + 0.12, 0.26)]), chamfer.nrm, 0.014, lift=0.009)
    deck_details(parts, top_pts, right_neck)
    parts.finish("Base_Plate", col, parent)


def deck_details(parts, top_pts, right_neck):
    """Rear deck seams and the raised prow panel with its slots, shoulder triangles and bolts."""
    rear_y = top_pts[len(top_pts) // 2].y
    for x in (-0.80, 0.80):
        strip(parts.seam, (x, AXIS_Y + PED_FOOT_A, BASE_TOP), (x, rear_y - 0.10, BASE_TOP), UP, w=SEAM_W)
        add_bolt(parts.metal, (x * 1.5, rear_y - 0.22, BASE_TOP), UP, 0.03, 0.012)
    strip(parts.seam, (-0.80, rear_y - 0.10, BASE_TOP), (0.80, rear_y - 0.10, BASE_TOP), UP, w=SEAM_W)

    prow = top_pts[:NECK + 1] + top_pts[right_neck:]
    nrm = (prow[1] - prow[0]).cross(prow[2] - prow[0]).normalized()
    panel = offset_in_plane(prow, nrm, 0.20)
    add_prism(parts.paint, panel, nrm, 0.015, lift=0.0035)
    add_prism(parts.seam, offset_in_plane(panel, nrm, -SEAM_W), nrm, 0.003, lift=0.0005)
    nose_mid = (panel[0] + panel[-1]) / 2
    neck_mid = (panel[2] + panel[3]) / 2
    top_lift = nrm * 0.0185
    for t in (0.0, 0.62):
        a = panel[1].lerp(panel[2], t) + top_lift
        b = panel[-2].lerp(panel[3], t) + top_lift
        strip(parts.seam, a.lerp(b, 0.03), a.lerp(b, 0.97), nrm, w=SEAM_W)
    for side in (panel[1:3], [panel[-2], panel[3]]):
        corner, toward_nose = side[1], side[0]
        inward = (neck_mid - corner).normalized()
        along = (toward_nose - corner).normalized()
        p = corner + inward * 0.16 + along * 0.14
        add_prism(parts.seam, _ccw([p, p + inward * 0.26, p + along * 0.30], nrm), nrm, 0.003, lift=0.0185)
        edge = toward_nose - corner
        side_in = nrm.cross(edge).normalized()
        if side_in.dot(inward) < 0:
            side_in = -side_in
        for t0, t1 in ((0.22, 0.52), (0.58, 0.92)):
            a, b = corner + edge * t0, corner + edge * t1
            slot = [a + side_in * 0.09, b + side_in * 0.09, b + side_in * 0.15, a + side_in * 0.15]
            add_prism(parts.seam, _ccw(slot, nrm), nrm, 0.003, lift=0.0185)
        add_bolt(parts.metal, corner + inward * 0.10 + along * 0.62 + top_lift, nrm, 0.025, 0.010)
        add_bolt(parts.metal, toward_nose + inward * 0.02 - along * 0.16 + top_lift, nrm, 0.025, 0.010)


def _ccw(pts, nrm):
    """pts ordered counter-clockwise seen from nrm."""
    if (pts[1] - pts[0]).cross(pts[2] - pts[0]).dot(nrm) < 0:
        return list(reversed(pts))
    return pts


def build_pedestal(col, parent):
    rings = [octagon(PED_BOTTOM_A, PED_BOTTOM_H, BASE_TOP), octagon(PED_TOP_A, PED_TOP_H, PED_TOP),
             octagon(PED_TOP_A - 0.03, PED_TOP_H - 0.012, PED_TOP), octagon(PED_TOP_A - 0.03, PED_TOP_H - 0.012,
                                                                              GEAR_BOTTOM)]
    bm = bmesh.new()
    loft_loops(bm, rings)
    finalize(bm, "Base_Pedestal", col, "PaintedMetal_Colorable", parent, bevel=0.008)
    bm = bmesh.new()
    loft_loops(bm, [octagon(PED_FOOT_A, PED_FOOT_H, BASE_TOP), octagon(PED_FOOT_A, PED_FOOT_H, BASE_TOP + 0.05),
                    octagon(PED_FOOT_A - 0.05, PED_FOOT_H - 0.02, BASE_TOP + PED_FOOT_Z)])
    finalize(bm, "Base_PedestalPlinth", col, "PaintedMetal_VeryDark", parent, bevel=0.006)

    t = PED_FOOT_Z / (PED_TOP - BASE_TOP)
    lo = octagon(PED_BOTTOM_A + (PED_TOP_A - PED_BOTTOM_A) * t, PED_BOTTOM_H + (PED_TOP_H - PED_BOTTOM_H) * t,
                 BASE_TOP + PED_FOOT_Z)
    hi = rings[1]
    parts = Parts()
    for i in range(8):
        j = (i + 1) % 8
        face = Face(lo[i], lo[j], hi[i], hi[j])
        if i in (2, 6):
            pedestal_panel(parts, face, DRIVE_PANEL, DRIVE_BOLTS)
            drive_details(parts, face)
            if i == 6:
                stencil_text(col, parent, face, (0.50, 0.80), "AZIMUTH DRIVE", 0.055)
        else:
            pedestal_panel(parts, face, FLAT_PANEL if i % 2 == 0 else DIAG_PANEL, CORNER_BOLTS)
    parts.finish("Base_Pedestal", col, parent)


def pedestal_panel(parts, face, outline, bolts):
    """A raised paint panel on a dark backing that shows as its outline, with bolts."""
    pts = face.poly(outline)
    add_prism(parts.paint, pts, face.nrm, PANEL_H, lift=0.0035)
    add_prism(parts.seam, offset_in_plane(pts, face.nrm, -SEAM_W), face.nrm, 0.003, lift=0.0005)
    for s, t in bolts:
        add_bolt(parts.metal, face.at(s, t) + face.nrm * (PANEL_H + 0.0035), face.nrm, 0.022, 0.010)


def stencil_text(col, parent, face, st, text, size):
    """Flat stencil lettering 1.5 mm above a pedestal panel."""
    curve = bpy.data.curves.new("tmp_stencil", 'FONT')
    curve.body, curve.size, curve.align_x, curve.align_y = text, size, 'CENTER', 'CENTER'
    tmp = bpy.data.objects.new("tmp_stencil", curve)
    col.objects.link(tmp)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    depsgraph.update()
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(depsgraph))
    bpy.data.objects.remove(tmp)
    bpy.data.curves.remove(curve)
    s_dir = (face.corners[1] - face.corners[0]).normalized()
    frame = Matrix((s_dir, face.nrm.cross(s_dir), face.nrm)).transposed().to_4x4()
    frame.translation = face.at(*st) + face.nrm * (PANEL_H + 0.005)
    me.transform(frame)
    me.name = "Base_PedestalStencil"
    me.materials.append(bpy.data.materials.get("PaintedMetal_VeryDark"))
    uv = me.uv_layers.new(name="UVMap")
    for loop in me.loops:
        co = me.vertices[loop.vertex_index].co
        uv.data[loop.index].uv = (co.x * 0.4 + 0.13, co.z * 0.4 + 0.13)
    ob = bpy.data.objects.new(me.name, me)
    col.objects.link(ob)
    ob.parent = parent
    ob.matrix_parent_inverse = parent.matrix_world.inverted()


def drive_details(parts, face):
    """Hinge blocks at the foot of the drive panel and two slots on its stem."""
    top = PANEL_H + 0.004
    for s in (0.33, 0.61):
        add_prism(parts.dark, face.poly([(s, -0.04), (s + 0.06, -0.04), (s + 0.06, 0.10), (s, 0.10)]), face.nrm,
                  0.05)
    for s in (0.36, 0.62):
        add_prism(parts.seam, face.poly([(s, 0.17), (s + 0.02, 0.17), (s + 0.02, 0.30), (s, 0.30)]), face.nrm,
                  0.002, lift=top)


def build_gear(col, parent):
    bm = bmesh.new()
    pts = []
    step = 2 * math.pi / GEAR_TEETH
    for k in range(GEAR_TEETH):
        for frac, r in ((0.0, GEAR_R_ROOT), (0.12, GEAR_R_TIP), (0.50, GEAR_R_TIP), (0.62, GEAR_R_ROOT)):
            a = (k + frac) * step
            pts.append((r * math.cos(a), AXIS_Y + r * math.sin(a)))
    loft_loops(bm, [[(x, y, z) for x, y in pts] for z in (GEAR_BOTTOM, GEAR_TOP)])
    finalize(bm, "Base_BullGear", col, "PaintedMetal_VeryDark", parent, smooth_deg=20.0)
    bm = bmesh.new()
    race_h = ROTOR_BOTTOM - GEAR_TOP
    add_cyl(bm, GEAR_R_ROOT - 0.02, GEAR_R_ROOT - 0.02, race_h, (0, AXIS_Y, GEAR_TOP + race_h / 2), 'Z', 64)
    finalize(bm, "Base_BearingRace", col, "Metal_Dull", parent)


def build_base(col, parent):
    build_plate(col, parent)
    build_pedestal(col, parent)
    build_gear(col, parent)
