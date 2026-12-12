"""Fixed base of the Apollo: the flat base plate, the flared octagonal pedestal and the toothed bull gear.

Sizes are measured from the concept sheet at 147.1 px/m (the Artemis gun's 12.45 m length in the top and side
views); the table is in docs/design/apollo-turret/design.md, "Measured targets".
"""
import math
import bpy
import bmesh
from mathutils import Matrix, Vector
from common import (AXIS_Y, Z_BOTTOM, BASE_TOP, PED_TOP, GEAR_BOTTOM, GEAR_TOP, ROTOR_BOTTOM, Face, finalize,
                    add_cyl, add_prism, add_bolt, ccw_about, loft_loops, offset_poly, offset_in_plane, octagon, strip)

UP = Vector((0, 0, 1))

# Base plate outline (half-width on the gun's left, y), nose to rear; mirrored for the right side.
PLATE_LEFT = [(0.69, -2.54), (0.90, -2.30), (1.40, 0.45), (2.255, 1.52), (2.255, 3.48), (1.60, 4.36),
              (1.545, 5.02), (1.39, 5.40)]
NECK = 2                    # outline index where the prow starts; ahead of it the plate top slopes down
PLATE_BAND = 0.10           # vertical edge band under the chamfer
PLATE_INSET = 0.30          # chamfer width seen from above
PROW_DROP = 0.16            # the plate thins from 0.46 m at the neck to 0.30 m at the nose
PLATE_CORNER_R = 0.07       # the outline's vertices are rounded on the sheet
# Dark pads on the chamfer: (left-side segment, t0, t1); mirrored to the right.
PADS = [(2, 0.14, 0.90), (3, 0.14, 0.86), (4, 0.06, 0.94)]

# Pedestal octagons: (apothem, half-width of the side flats, half-width of the front and rear flats). The sheet's
# top view draws the front flat 2.2 m wide and its front view 1.2 m; 1.6 m sits between them.
PED_FOOT_DIMS = (1.755, 0.62, 0.80)
PED_HEAD_DIMS = (1.24, 0.50, 0.61)
PLINTH_OUT, PLINTH_Z = 0.08, 0.035      # dark channel strip round the pedestal foot
KERB_OUT, KERB_Z = 0.12, 0.02           # low painted kerb outside the channel
GEAR_R_ROOT, GEAR_R_TIP, GEAR_TEETH = 1.25, 1.31, 100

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
SEAM_W = 0.014              # width of the dark line a panel's backing shows round it


class Parts:
    """The bmeshes of one build step, one per material."""

    def __init__(self):
        self.paint = bmesh.new()
        self.dark = bmesh.new()
        self.seam = bmesh.new()
        self.metal = bmesh.new()

    def finish(self, prefix, col, parent):
        finalize(self.paint, prefix + "Panels", col, "PaintedMetal_Colorable", parent, bevel=0.004, recalc=False)
        finalize(self.dark, prefix + "Dark", col, "PaintedMetal_VeryDark", parent, recalc=False)
        finalize(self.seam, prefix + "Seams", col, "PaintedMetal_Darker", parent, recalc=False)
        finalize(self.metal, prefix + "Bolts", col, "Metal_Dull", parent, recalc=False)


def ped_octagon(t, z, grow=0.0):
    """The pedestal's outline at height fraction t (0 foot, 1 top), grown outward by grow."""
    a, h, w = (lo + (hi - lo) * t + grow for lo, hi in zip(PED_FOOT_DIMS, PED_HEAD_DIMS))
    return octagon(a, h - grow * 0.6, z, w - grow * 0.6)


def boss(parts, pts, nrm, lift=0.0, h=0.008):
    """Tone-on-tone raised detail: a paint slab on a grey backing that shows as its outline."""
    pts = ccw_about(pts, nrm)
    add_prism(parts.paint, pts, nrm, h, lift=lift + 0.003)
    add_prism(parts.seam, offset_in_plane(pts, nrm, -0.012), nrm, 0.003, lift=lift)


def pocket(parts, pts, nrm):
    """A dark fill inside a raised paint rim, which reads as a recess without cutting the mesh."""
    pts = ccw_about(pts, nrm)
    add_prism(parts.dark, pts, nrm, 0.002, lift=0.0005)
    for a, b in zip(pts, pts[1:] + pts[:1]):
        strip(parts.paint, a, b, nrm, w=0.018, h=0.008, lift=0.0005)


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
    corners = [e for i in range(n) for e in (bm.edges.get((lo[i], band[i])), bm.edges.get((band[i], top[i])))]
    bmesh.ops.bevel(bm, geom=corners, offset=PLATE_CORNER_R, offset_type='OFFSET', segments=2, profile=0.5,
                    affect='EDGES', clamp_overlap=True)
    finalize(bm, "Base_Plate", col, "PaintedMetal_Colorable", parent, bevel=0.025, bevel_segments=3)

    band_pts = [Vector((x, y, Z_BOTTOM + PLATE_BAND)) for x, y in out]
    lo_pts = [Vector((x, y, Z_BOTTOM)) for x, y in out]
    parts = Parts()
    for seg, t0, t1 in PADS:
        for i, u0, u1 in ((seg, t0, t1), (n - 2 - seg, 1 - t1, 1 - t0)):
            chamfer = Face(band_pts[i], band_pts[i + 1], top_pts[i], top_pts[i + 1])
            pad = chamfer.poly([(u0, 0.0), (u1, 0.0), (u1 - 0.06, 0.80), (u0 + 0.06, 0.80)])
            fill = parts.seam if seg == 3 else parts.dark      # the sheet's diagonal pads are charcoal
            add_prism(fill, pad, chamfer.nrm, 0.006, lift=0.001)
            for a, b in zip(pad[1:], pad[2:] + pad[:1]):
                strip(parts.paint, a, b, chamfer.nrm, w=0.025, h=0.018, lift=0.001)
            for s, t in ((u0 + 0.07, 0.12), (u1 - 0.07, 0.12), (u0 + 0.10, 0.68), (u1 - 0.10, 0.68)):
                add_bolt(parts.metal, chamfer.at(s, t) + chamfer.nrm * 0.007, chamfer.nrm, 0.02, 0.008)
            band = Face(lo_pts[i], lo_pts[i + 1], band_pts[i], band_pts[i + 1])
            add_prism(fill, band.poly([(u0 - 0.03, 0.0), (u1 + 0.03, 0.0), (u1 + 0.01, 1.0), (u0 - 0.01, 1.0)]),
                      band.nrm, 0.03)
    for i in (1, n - 3):
        prow_side_details(parts, Face(band_pts[i], band_pts[i + 1], top_pts[i], top_pts[i + 1]), mirrored=i != 1)
    nose = Face(band_pts[n - 1], band_pts[0], top_pts[n - 1], top_pts[0])
    boss(parts, nose.poly([(0.22, 0.22), (0.78, 0.22), (0.78, 0.78), (0.22, 0.78)]), nose.nrm, h=0.012)
    pocket(parts, nose.poly([(0.38, 0.40), (0.62, 0.40), (0.62, 0.60), (0.38, 0.60)]), nose.nrm)
    for s in (0.10, 0.90):
        add_bolt(parts.metal, nose.at(s, 0.5), nose.nrm, 0.022, 0.010)
    deck_details(parts, top_pts, right_neck, col, parent)
    parts.finish("Base_Plate", col, parent)


def prow_side_details(parts, side, mirrored):
    """The prow's sloping side face: a handle step, a triangular pocket near the shoulder, a nose-cap seam."""
    def st(s, t):
        return (1 - s if mirrored else s, t)
    boss(parts, side.poly([st(0.30, 0.32), st(0.80, 0.32), st(0.80, 0.52), st(0.30, 0.52)]), side.nrm, h=0.012)
    pocket(parts, side.poly([st(0.84, 0.25), st(0.95, 0.25), st(0.95, 0.70)]), side.nrm)
    strip(parts.seam, side.at(*st(0.13, 0.04)), side.at(*st(0.13, 0.96)), side.nrm, w=SEAM_W)
    for s in (0.06, 0.24, 0.86):
        add_bolt(parts.metal, side.at(*st(s, 0.80)), side.nrm, 0.02, 0.008)


def deck_details(parts, top_pts, right_neck, col, parent):
    """Tone-on-tone detail on the plate top: border seam, tail panel, diagonal capsules and the prow panel."""
    a, h, w = PED_FOOT_DIMS
    foot = a + PLINTH_OUT
    for x0, x1, y0, y1 in ((foot + 0.015, foot + 0.105, -0.425, 0.425), (-foot - 0.105, -foot - 0.015, -0.425, 0.425),
                           (-0.425, 0.425, foot + 0.015, foot + 0.125), (-0.425, 0.425, -foot - 0.095, -foot - 0.015)):
        add_prism(parts.dark, [(x0, AXIS_Y + y0, BASE_TOP), (x1, AXIS_Y + y0, BASE_TOP), (x1, AXIS_Y + y1, BASE_TOP),
                               (x0, AXIS_Y + y1, BASE_TOP)], UP, 0.004, lift=KERB_Z + 0.0005)

    rear_y = top_pts[len(top_pts) // 2].y
    tail_y0 = AXIS_Y + foot + 0.20
    boss(parts, [(-0.62, tail_y0, BASE_TOP), (0.62, tail_y0, BASE_TOP), (0.70, tail_y0 + 0.08, BASE_TOP),
                 (0.70, rear_y - 0.24, BASE_TOP), (0.62, rear_y - 0.16, BASE_TOP), (-0.62, rear_y - 0.16, BASE_TOP),
                 (-0.70, rear_y - 0.24, BASE_TOP), (-0.70, tail_y0 + 0.08, BASE_TOP)], UP)
    for x in (-1.12, -0.92, 0.92, 1.12):
        add_bolt(parts.metal, (x, rear_y - 0.30, BASE_TOP), UP, 0.028, 0.010)
        add_bolt(parts.metal, (x, tail_y0 + 0.12, BASE_TOP), UP, 0.028, 0.010)

    n = len(top_pts)
    for side in (1, -1):
        for front in (True, False):
            i = NECK if front else NECK + 2
            if side < 0:
                i = n - 2 - i
            edge_mid = (top_pts[i] + top_pts[i + 1]) / 2
            dy = -(a + h) / 2 if front else (a + h) / 2
            foot_mid = Vector((side * (a + w) / 2, AXIS_Y + dy, BASE_TOP))
            centre = (edge_mid + foot_mid) / 2
            centre.z = BASE_TOP
            along = (top_pts[i + 1] - top_pts[i]).normalized()
            across = UP.cross(along)
            capsule = [centre - along * 0.34, centre - along * 0.28 - across * 0.05,
                       centre + along * 0.28 - across * 0.05, centre + along * 0.34,
                       centre + along * 0.28 + across * 0.05, centre - along * 0.28 + across * 0.05]
            boss(parts, capsule, UP)
            for d in (-0.46, 0.46):
                add_bolt(parts.metal, centre + along * d, UP, 0.025, 0.010)

    prow = top_pts[:NECK + 1] + top_pts[right_neck:]
    nrm = (prow[1] - prow[0]).cross(prow[2] - prow[0]).normalized()
    panel = offset_in_plane(prow, nrm, 0.16)
    add_prism(parts.paint, panel, nrm, 0.015, lift=0.0035)
    add_prism(parts.seam, offset_in_plane(panel, nrm, -SEAM_W), nrm, 0.003, lift=0.0005)
    neck_mid = (panel[2] + panel[3]) / 2
    top_lift = nrm * 0.0185
    for t in (0.15,):
        p = panel[1].lerp(panel[2], t) + top_lift
        q = panel[-2].lerp(panel[3], t) + top_lift
        strip(parts.seam, p.lerp(q, 0.02), p.lerp(q, 0.98), nrm, w=SEAM_W)
    for nose_end, neck_end in ((panel[1], panel[2]), (panel[-2], panel[3])):
        edge = nose_end - neck_end
        length = edge.length
        along = edge / length
        inward = nrm.cross(along)
        if inward.dot(neck_mid - neck_end) < 0:
            inward = -inward
        base = neck_end + top_lift

        def at(t, off):
            return base + along * (length * t) + inward * off
        strip(parts.seam, at(0.03, 0.29), at(0.85, 0.29), nrm, w=SEAM_W)
        pocket(parts, [at(0.07, 0.06), at(0.19, 0.06), at(0.07, 0.24)], nrm)
        pocket(parts, [at(0.44, 0.08), at(0.57, 0.08), at(0.57, 0.16), at(0.44, 0.16)], nrm)
        for t in (0.26, 0.70, 0.92):
            add_bolt(parts.metal, at(t, 0.12), nrm, 0.02, 0.010)
        label = Face(at(0.30, 0.44), at(0.60, 0.44), at(0.30, 0.50), at(0.60, 0.50))
        if label.nrm.dot(nrm) < 0:
            label = Face(at(0.30, 0.50), at(0.60, 0.50), at(0.30, 0.44), at(0.60, 0.44))
        stencil_text(col, parent, label, (0.5, 0.5), "AZIMUTH DRIVE", 0.045, 0.0015)


def build_pedestal(col, parent):
    rings = [ped_octagon(0, BASE_TOP), ped_octagon(1, PED_TOP), ped_octagon(1, PED_TOP, -0.03),
             ped_octagon(1, GEAR_BOTTOM, -0.03)]
    bm = bmesh.new()
    loft_loops(bm, rings)
    finalize(bm, "Base_Pedestal", col, "PaintedMetal_Colorable", parent, bevel=0.025, bevel_segments=3)
    bm = bmesh.new()
    loft_loops(bm, [ped_octagon(0, BASE_TOP, PLINTH_OUT), ped_octagon(0, BASE_TOP + PLINTH_Z - 0.01, PLINTH_OUT),
                    ped_octagon(0, BASE_TOP + PLINTH_Z, PLINTH_OUT - 0.01)])
    finalize(bm, "Base_PedestalPlinth", col, "PaintedMetal_VeryDark", parent, bevel=0.006)
    bm = bmesh.new()
    loft_loops(bm, [ped_octagon(0, BASE_TOP, PLINTH_OUT + KERB_OUT), ped_octagon(0, BASE_TOP + KERB_Z, PLINTH_OUT + KERB_OUT)])
    finalize(bm, "Base_PedestalKerb", col, "PaintedMetal_Colorable", parent, bevel=0.008)

    lo = ped_octagon(PLINTH_Z / (PED_TOP - BASE_TOP), BASE_TOP + PLINTH_Z)
    hi = rings[1]
    axis = Vector((0, AXIS_Y, BASE_TOP))
    feet = bmesh.new()
    for corner in ped_octagon(0, BASE_TOP, PLINTH_OUT):
        corner = Vector(corner)
        out = (corner - axis).normalized()
        side = UP.cross(out) * 0.06
        wedge = [corner - out * 0.10, corner + out * 0.11, corner - out * 0.10 + UP * 0.08]
        loft_loops(feet, [[p + side * k for p in wedge] for k in (-1, 1)])
    finalize(feet, "Base_PedestalFeet", col, "PaintedMetal_Darker", parent, bevel=0.01, recalc=False)
    parts = Parts()
    for i in range(8):
        j = (i + 1) % 8
        face = Face(lo[i], lo[j], hi[i], hi[j])
        if i in (2, 6):
            pedestal_panel(parts, face, DRIVE_PANEL, DRIVE_BOLTS)
            drive_details(parts, face)
            if i == 6:
                stencil_text(col, parent, face, (0.50, 0.79), "AZIMUTH DRIVE", 0.075, PANEL_H + 0.005)
        else:
            outline = FLAT_PANEL if i % 2 == 0 else DIAG_PANEL
            if i in (1, 5):
                outline = [(1 - s, t) for s, t in outline]     # notches face the front and rear flats
            pedestal_panel(parts, face, outline, CORNER_BOLTS)
            add_prism(parts.dark, face.poly([(0.47, 0.50), (0.53, 0.50), (0.53, 0.62), (0.47, 0.62)]), face.nrm,
                      0.002, lift=PANEL_H + 0.004)
    parts.finish("Base_Pedestal", col, parent)


def pedestal_panel(parts, face, outline, bolts):
    """A raised paint panel on a dark backing that shows as its outline, with bolts."""
    pts = ccw_about(face.poly(outline), face.nrm)
    add_prism(parts.paint, pts, face.nrm, PANEL_H, lift=0.0035)
    add_prism(parts.seam, offset_in_plane(pts, face.nrm, -SEAM_W), face.nrm, 0.003, lift=0.0005)
    top = face.nrm * (PANEL_H + 0.0035)
    for s, t in bolts:
        add_bolt(parts.dark, face.at(s, t) + top, face.nrm, 0.034, 0.004, segs=12)
        add_bolt(parts.metal, face.at(s, t) + top, face.nrm, 0.020, 0.011)


def stencil_text(col, parent, face, st, text, size, lift):
    """Flat stencil lettering standing lift off a face, reading along its s direction."""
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
    frame.translation = face.at(*st) + face.nrm * lift
    me.transform(frame)
    me.name = "Base_PedestalStencil"
    for polygon in me.polygons:
        polygon.use_smooth = True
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
    """Steel teeth caged between two dark rims, as the sheet's side view draws the ring."""
    rim = 0.035
    pts = []
    step = 2 * math.pi / GEAR_TEETH
    for k in range(GEAR_TEETH):
        for frac, r in ((0.0, GEAR_R_ROOT), (0.10, GEAR_R_TIP), (0.50, GEAR_R_TIP), (0.60, GEAR_R_ROOT)):
            a = (k + frac) * step
            pts.append((r * math.cos(a), AXIS_Y + r * math.sin(a)))
    bm = bmesh.new()
    loft_loops(bm, [[(x, y, z) for x, y in pts] for z in (GEAR_BOTTOM + rim, GEAR_TOP - rim)])

    def steel(f):
        c = f.calc_center_median()
        return 1 if math.hypot(c.x, c.y - AXIS_Y) > GEAR_R_ROOT + 0.005 else 0
    finalize(bm, "Base_BullGear", col, ["BlackMetal", "PaintedMetal_VeryDark"], parent, smooth_deg=20.0,
             mat_index_fn=steel, recalc=False)
    bm = bmesh.new()
    # the upper rim stops at the tooth roots, so the teeth show from above as on the sheet's top view
    for z, r in ((GEAR_BOTTOM + rim / 2, GEAR_R_TIP + 0.005), (GEAR_TOP - rim / 2, GEAR_R_ROOT + 0.005)):
        add_cyl(bm, r, r, rim, (0, AXIS_Y, z), 'Z', 72)
    finalize(bm, "Base_BullGearRims", col, "PaintedMetal_VeryDark", parent, bevel=0.006)
    bm = bmesh.new()
    race_h = ROTOR_BOTTOM - GEAR_TOP
    add_cyl(bm, GEAR_R_ROOT - 0.02, GEAR_R_ROOT - 0.02, race_h, (0, AXIS_Y, GEAR_TOP + race_h / 2), 'Z', 64)
    finalize(bm, "Base_BearingRace", col, "BlackMetal", parent)


def build_base(col, parent):
    build_plate(col, parent)
    build_pedestal(col, parent)
    build_gear(col, parent)
