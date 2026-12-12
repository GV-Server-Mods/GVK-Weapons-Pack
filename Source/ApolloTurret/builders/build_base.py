"""Fixed base of the Apollo: the flat base plate, the flared octagonal pedestal and the toothed bull gear.

Proportions come from the concept sheet (docs/design/apollo-turret/design.md, "Footprint"): a wide, low plate
that runs well forward under the barrel, an octagonal frustum pedestal with inset panels, and a dark ring gear
under the turning plate.
"""
import math
import bmesh
from mathutils import Vector
from common import (AXIS_Y, Z_BOTTOM, BASE_TOP, PED_TOP, GEAR_TOP, finalize, add_box, add_cyl,
                    loft_loops, offset_poly, octagon, panel_outline)

# Base plate outline (x = half-width on the gun's left, y), front to rear; mirrored for the right side.
PLATE_LEFT = [(0.55, -3.10), (0.76, -2.80), (1.05, -2.14), (1.48, 0.36), (2.30, 1.50), (2.30, 3.57),
              (1.66, 4.57), (1.30, 4.80)]
PLATE_BAND_TOP = Z_BOTTOM + 0.14   # vertical edge band, then a 45 degree chamfer to the top
PLATE_CHAMFER = BASE_TOP - PLATE_BAND_TOP
# Dark inset pads on the chamfer: (segment index on the left side, t0, t1); mirrored to the right.
PADS = [(1, 0.15, 0.85), (2, 0.10, 0.40), (2, 0.55, 0.88), (3, 0.18, 0.82), (4, 0.12, 0.88), (5, 0.20, 0.80)]
PED_BOTTOM_A, PED_BOTTOM_H = 1.85, 0.62     # octagon apothem and flat half-width at the plate
PED_TOP_A, PED_TOP_H = 1.35, 0.455          # and at the top
GEAR_R_ROOT, GEAR_R_TIP, GEAR_TEETH = 1.285, 1.325, 120


def plate_outline():
    left = PLATE_LEFT
    right = [(-x, y) for x, y in reversed(left)]
    return left + right          # counter-clockwise seen from above


def build_plate(col, parent):
    out = plate_outline()
    top = offset_poly(out, PLATE_CHAMFER)
    bm = bmesh.new()
    loops = [[(x, y, Z_BOTTOM) for x, y in out], [(x, y, PLATE_BAND_TOP) for x, y in out],
             [(x, y, BASE_TOP) for x, y in top]]
    loft_loops(bm, loops)
    plate = finalize(bm, "Base_Plate", col, "PaintedMetal_Colorable", parent, bevel=0.012)

    # Dark pads lying on the chamfer, 6 mm proud.
    bm = bmesh.new()
    for seg, t0, t1 in PADS:
        for side in (1, -1):
            i = seg if side == 1 else len(out) - 2 - seg
            u0, u1 = (t0, t1) if side == 1 else (1 - t1, 1 - t0)
            a, b = Vector(out[i]), Vector(out[i + 1])
            at, bt = Vector(top[i]), Vector(top[i + 1])
            def pt(t, s):
                lo = a.lerp(b, t)
                hi = at.lerp(bt, t)
                p = lo.lerp(hi, s)
                return Vector((p.x, p.y, PLATE_BAND_TOP + PLATE_CHAMFER * s))
            quad = [pt(u0, 0.12), pt(u1, 0.12), pt(u1, 0.88), pt(u0, 0.88)]
            nrm = (quad[1] - quad[0]).cross(quad[3] - quad[0]).normalized()
            if nrm.z < 0:
                nrm = -nrm
            lo_ring = [q + nrm * 0.001 for q in quad]
            hi_ring = [q + nrm * 0.007 for q in quad]
            loft_loops(bm, [lo_ring, hi_ring])
    finalize(bm, "Base_PlatePads", col, "PaintedMetal_VeryDark", parent, bevel=0.002)

    # Panel seams on the plate top: an inner loop following the outline and cross seams on the prow.
    bm = bmesh.new()
    inner = offset_poly(top, 0.22)
    w, h = 0.028, 0.003
    for i in range(len(inner)):
        p, q = Vector(inner[i]), Vector(inner[(i + 1) % len(inner)])
        mid = (p + q) / 2
        d = q - p
        add_box(bm, w, d.length + w, h, (mid.x, mid.y, BASE_TOP + h / 2), (0, 0, math.atan2(-d.x, d.y)))
    for y in (-0.55, -1.55, -2.45):
        hw = _half_width(inner, y)
        add_box(bm, 2 * hw, w, h, (0, y, BASE_TOP + h / 2))
    add_box(bm, w, 2.9, h, (0, -1.0 - 0.45, BASE_TOP + h / 2))
    finalize(bm, "Base_PlateSeams", col, "PaintedMetal_VeryDark", parent)
    return plate


def _half_width(poly, y):
    best = 0.0
    for i in range(len(poly)):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % len(poly)]
        if (y0 - y) * (y1 - y) <= 0 and y0 != y1 and x0 > 0 and x1 > 0:
            best = max(best, x0 + (x1 - x0) * (y - y0) / (y1 - y0))
    return best


def build_pedestal(col, parent):
    bm = bmesh.new()
    lo = octagon(PED_BOTTOM_A, PED_BOTTOM_H, BASE_TOP)
    hi = octagon(PED_TOP_A, PED_TOP_H, PED_TOP)
    lip = octagon(PED_TOP_A - 0.06, PED_TOP_H - 0.025, PED_TOP)
    rings = loft_loops(bm, [lo, hi], cap_top=False)
    sides = list(bm.faces)
    # top deck with a small inward step
    top = [bm.verts.new(p) for p in lip]
    for i in range(8):
        j = (i + 1) % 8
        bm.faces.new((rings[1][i], rings[1][j], top[j], top[i]))
    bm.faces.new(top)
    ped = finalize(bm, "Base_Pedestal", col, "PaintedMetal_Colorable", parent, bevel=0.008)
    # Panel seams on every face: one chamfered panel per face.
    bm = bmesh.new()
    for i in range(8):
        j = (i + 1) % 8
        big = i % 2 == 0
        panel_outline(bm, lo[i], lo[j], hi[i], hi[j], 0.09 if big else 0.12, 0.10, 0.06, mt_top=0.08)
    finalize(bm, "Base_PedestalSeams", col, "PaintedMetal_VeryDark", parent)

    # Front access plate with two foot notches, and a label plate above it.
    bm = bmesh.new()
    yf = AXIS_Y - (PED_BOTTOM_A + PED_TOP_A) / 2
    slope = math.atan2(PED_BOTTOM_A - PED_TOP_A, PED_TOP - BASE_TOP)
    for x in (-0.16, 0.16):
        add_box(bm, 0.07, 0.05, 0.09, (x, AXIS_Y - PED_BOTTOM_A + 0.03, BASE_TOP + 0.045))
    add_box(bm, 0.70, 0.02, 0.18, (0, yf - 0.02, (BASE_TOP + PED_TOP) / 2 + 0.22), (-slope, 0, 0))
    finalize(bm, "Base_PedestalPlates", col, "PaintedMetal_VeryDark", parent)
    return ped


def build_gear(col, parent):
    bm = bmesh.new()
    pts = []
    for k in range(GEAR_TEETH):
        a0 = 2 * math.pi * k / GEAR_TEETH
        step = 2 * math.pi / GEAR_TEETH
        for frac, r in ((0.0, GEAR_R_ROOT), (0.12, GEAR_R_TIP), (0.50, GEAR_R_TIP), (0.62, GEAR_R_ROOT)):
            a = a0 + frac * step
            pts.append((r * math.cos(a), AXIS_Y + r * math.sin(a)))
    z0, z1 = PED_TOP, GEAR_TOP - 0.015
    outer_lo = [bm.verts.new((x, y, z0)) for x, y in pts]
    outer_hi = [bm.verts.new((x, y, z1)) for x, y in pts]
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((outer_lo[i], outer_lo[j], outer_hi[j], outer_hi[i]))
    bm.faces.new(outer_hi)       # top cap, hidden under the race and turning plate
    finalize(bm, "Base_BullGear", col, "PaintedMetal_VeryDark", parent, smooth_deg=20.0)
    # thin bearing race between gear and turning plate
    bm = bmesh.new()
    add_cyl(bm, 1.25, 1.25, 0.015, (0, AXIS_Y, GEAR_TOP - 0.0075), 'Z', 64)
    finalize(bm, "Base_BearingRace", col, "Metal_Dull", parent)


def build_base(col, parent):
    build_plate(col, parent)
    build_pedestal(col, parent)
    build_gear(col, parent)
