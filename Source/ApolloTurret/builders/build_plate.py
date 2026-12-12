"""The Apollo's footplate: outline, sloping skirt and inset dark pads as geometry; every seam, bolt, slot and
label on it as decals, following docs/design/apollo-turret/concept-sheet-base-only.png (147.1 px/m).

Deck positions are plan coordinates: metres ahead of the turning axis (toward the muzzle) and metres toward the
gun's left. Everything is laid out on the gun's left and mirrored.
"""
from dataclasses import dataclass
import bpy
import bmesh
from mathutils import Matrix, Vector
from common import (AXIS_Y, BASE_TOP, SUBTYPE_ID, Z_BOTTOM, Face, add_prism, finalize, offset_poly_var)
from decals import DARK_DETAILS, Decals, chamfered

UP = Vector((0, 0, 1))

# Outline (half-width on the gun's left, y), nose to rear; mirrored for the right side.
PLATE_LEFT = [(0.70, -2.54), (0.90, -2.32), (1.33, 0.55), (2.23, 1.57), (2.23, 3.45), (1.42, 4.46), (1.42, 5.22),
              (1.24, 5.40)]
SKIRT_LEFT = [0.30, 0.38, 0.30, 0.30, 0.30, 0.30, 0.30]   # skirt width seen from above, per PLATE_LEFT edge
SKIRT_END = 0.30            # nose and rear faces
NECK = 2                    # outline index where the prow starts; ahead of it the deck slopes down
PLATE_BAND = 0.115          # vertical band under the skirt
PROW_SLOPE = 0.0385         # the plate thins from 0.40 m at the neck to 0.30 m at the nose, 2.6 m ahead
PLATE_CORNER_R = 0.07
PADS = [(2, 0.14, 0.90), (3, 0.14, 0.86), (4, 0.06, 0.94)]   # dark pads: (left edge, from, to along the edge)
PAD_DEPTH = 0.022
THIN_SEAM = 0.012


CHANNEL_DEPTH = 0.02


@dataclass
class Footprint:
    """What stands on the deck: how far its dark channel reaches from the turning axis, and the channel's outline
    (2D points, counter-clockwise), which is sunk into the deck."""
    front: float
    rear: float
    channel: list


def plate_outline():
    right = [(-x, y) for x, y in reversed(PLATE_LEFT)]
    return PLATE_LEFT + right          # counter-clockwise seen from above


class Plate:
    """The plate's edge loops, skirt faces and deck surface."""

    def __init__(self):
        self.outline = plate_outline()
        self.n = len(self.outline)
        insets = SKIRT_LEFT + [SKIRT_END] + SKIRT_LEFT[::-1] + [SKIRT_END]
        self.band = [Vector((x, y, Z_BOTTOM + PLATE_BAND)) for x, y in self.outline]
        self.slope = PROW_SLOPE
        self.y_neck = offset_poly_var(self.outline, insets)[NECK][1]
        self.top = [self.deck_corner(i, insets) for i in range(self.n)]
        self.y_nose = self.top[0].y
        self.bottom = [Vector((x, y, Z_BOTTOM)) for x, y in self.outline]
        self.neck = AXIS_Y - self.y_neck       # metres ahead of the axis
        self.tip = AXIS_Y - self.y_nose
        self.rear = self.top[self.n // 2 - 1].y - AXIS_Y

    def skirt_plane(self, edge, inset):
        """(normal, offset) of the skirt's plane over an outline edge; inset is its width at the full height."""
        a, b = self.band[edge], self.band[(edge + 1) % self.n]
        along = (b - a).normalized()
        inward = Vector((-along.y, along.x, 0.0))
        nrm = Vector((inward.x, inward.y, -inset / (BASE_TOP - a.z)))
        return nrm, nrm.dot(a)

    def deck_corner(self, i, insets):
        """Where the two skirt planes at outline corner i meet the deck, so every skirt face is flat."""
        on_prow = i < NECK or i > self.n - 1 - NECK
        deck = Vector((0.0, -self.slope, 1.0)) if on_prow else UP
        planes = [self.skirt_plane((i - 1) % self.n, insets[i - 1]), self.skirt_plane(i, insets[i]),
                  (deck, BASE_TOP - (self.slope * self.y_neck if on_prow else 0.0))]
        rows = Matrix([p[0] for p in planes])
        return rows.inverted() @ Vector([p[1] for p in planes])

    def deck_z(self, y):
        return BASE_TOP - self.slope * max(self.y_neck - y, 0.0)

    def at(self, ahead, left):
        y = AXIS_Y - ahead
        return Vector((left, y, self.deck_z(y)))

    def nrm(self, ahead):
        return Vector((0, -self.slope, 1)).normalized() if ahead > self.neck else UP

    def half_width(self, ahead):
        """Deck half-width at a station (the left chain of the deck's edge, nose to rear)."""
        y = AXIS_Y - ahead
        chain = self.top[:self.n // 2]
        for a, b in zip(chain, chain[1:]):
            if a.y <= y <= b.y:
                return a.x + (b.x - a.x) * (y - a.y) / (b.y - a.y)
        return chain[0].x if y < chain[0].y else chain[-1].x

    def skirt(self, edge):
        j = (edge + 1) % self.n
        return Face(self.band[edge], self.band[j], self.top[edge], self.top[j])

    def mirror_edge(self, edge):
        return self.n - 2 - edge


def edge_point(a, b, x):
    """The point on segment a-b with the given x."""
    return a.lerp(b, (x - a.x) / (b.x - a.x))


def build_plate_mesh(plate, col, parent):
    n = plate.n
    bm = bmesh.new()
    lo = [bm.verts.new(p) for p in plate.bottom]
    band = [bm.verts.new(p) for p in plate.band]
    top = [bm.verts.new(p) for p in plate.top]
    for a, b in ((lo, band), (band, top)):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    right_neck = n - 1 - NECK
    bm.faces.new(list(reversed(lo)))
    bm.faces.new(top[:NECK + 1] + top[right_neck:])     # prow deck
    bm.faces.new(top[NECK:right_neck + 1])              # main deck
    corners = [e for i in range(n) for e in (bm.edges.get((lo[i], band[i])), bm.edges.get((band[i], top[i])))]
    bmesh.ops.bevel(bm, geom=corners, offset=PLATE_CORNER_R, offset_type='OFFSET', segments=3, profile=0.5,
                    affect='EDGES', clamp_overlap=True)
    return finalize(bm, "Base_Plate", col, "PaintedMetal_Colorable", parent, bevel=0.025, bevel_segments=3)


def build_pockets(plate, plate_ob, dec, foot, col, parent):
    """Dark pads sunk into the skirt and the dark channel around the pedestal's foot sunk into the deck (one
    boolean on the plate; the cutter stays out of the export)."""
    cutter, floor, lip = bmesh.new(), bmesh.new(), bmesh.new()
    channel = [(x, y, BASE_TOP - CHANNEL_DEPTH) for x, y in foot.channel]
    add_prism(cutter, channel, UP, CHANNEL_DEPTH + 0.05)
    add_prism(floor, channel, UP, 0.006)
    for seg, t0, t1 in PADS:
        for edge, u0, u1 in ((seg, t0, t1), (plate.mirror_edge(seg), 1 - t1, 1 - t0)):
            face = plate.skirt(edge)
            pad = face.poly([(u0, 0.10), (u1, 0.10), (u1 - 0.05, 0.88), (u0 + 0.05, 0.88)])
            add_prism(cutter, pad, face.nrm, PAD_DEPTH + 0.05, lift=-PAD_DEPTH)
            add_prism(floor, pad, face.nrm, 0.008, lift=-PAD_DEPTH)
            add_prism(lip, face.poly([(u0 + 0.004, 0.10), (u1 - 0.004, 0.10), (u1 - 0.018, 0.36), (u0 + 0.018, 0.36)]),
                      face.nrm, PAD_DEPTH - 0.012, lift=-PAD_DEPTH + 0.008)
            sunk = face.nrm * (0.008 - PAD_DEPTH)
            for s in (u0 + 0.10, u1 - 0.10):
                dec.bolt(face.at(s, 0.72) + sunk, face.nrm, 0.04, DARK_DETAILS)
    finalize(floor, "Base_PlatePads", col, "PaintedMetal_VeryDark", parent)
    finalize(lip, "Base_PlatePadLips", col, "PaintedMetal_Darker", parent, bevel=0.004)
    me = bpy.data.meshes.new("Helper_PadCutter")
    cutter.to_mesh(me)
    cutter.free()
    helper = bpy.data.objects.new("Helper_PadCutter", me)
    bpy.data.scenes[SUBTYPE_ID].collection.objects.link(helper)
    helper.hide_render = True
    helper.display_type = 'WIRE'
    mod = plate_ob.modifiers.new("PadPockets", 'BOOLEAN')
    mod.operation, mod.solver, mod.object = 'DIFFERENCE', 'EXACT', helper
    plate_ob.modifiers.move(len(plate_ob.modifiers) - 1, 1)     # after the bevel, before the weighted normals


def prow_decals(plate, dec, foot):
    """The prow deck: centre panel, hatch, nose cap seams, handle slots, labels and four bolts. A long pedestal
    pushes the panel's rear edge forward."""
    n0, tip = max(plate.neck, foot.front) + 0.07, plate.tip
    cap = tip - 0.34
    notch = n0 + 0.77 * (cap - n0)
    nrm = plate.nrm(tip)
    left = [(n0, plate.half_width(n0) - 0.33), (notch, plate.half_width(notch) - 0.33),
            (notch + 0.09, plate.half_width(notch + 0.09) - 0.045), (cap, plate.half_width(cap) - 0.045),
            (tip - 0.10, 0.32)]
    panel = [plate.at(a, s) for a, s in left] + [plate.at(a, -s) for a, s in reversed(left)]
    dec.seam(panel, nrm, closed=True)
    hatch = [plate.at(a, s) for a, s in ((n0 + 0.10, 0.46), (n0 + 0.70, 0.46), (n0 + 0.70, -0.46), (n0 + 0.10, -0.46))]
    dec.seam(chamfered(hatch, 0.05), nrm, closed=True)
    ahead = plate.at(1, 0) - plate.at(0, 0)
    dec.slot(plate.at(n0 + 0.15, 0), nrm, (1, 0, 0), 0.44, 0.05)
    dec.slot(plate.at(tip - 0.17, 0), nrm, (1, 0, 0), 0.40, 0.06)
    for side in (1, -1):
        for a, turn in ((n0 + 0.19, 1), (n0 + 0.61, -1)):
            dec.slot(plate.at(a, side * 0.37), nrm, ahead + Vector((side * turn, 0, 0)), 0.07)
        dec.seam([plate.at(tip - 0.10, side * 0.32), plate.at(tip - 0.04, side * 0.32)], nrm)
        edge = plate.half_width(n0 + 0.9) - 0.07
        dec.slot(plate.at(n0 + 0.9, side * edge), nrm, ahead, 0.30, 0.045)
        dec.text(plate.at(n0 + 0.40, side * (plate.half_width(n0 + 0.40) - 0.16)), nrm, (-side, 0, 0),
                 "AZIMUTH DRIVE", 0.030)
        for a in (notch + 0.17, cap - 0.06):
            dec.bolt(plate.at(a, side * (plate.half_width(a) - 0.12)), nrm)


def rear_decals(plate, dec, foot):
    """The rear block: a framed tail panel between the kerb and the rear edge."""
    rear, kerb = plate.rear, foot.rear
    if rear - kerb < 0.50:
        return      # a long pedestal leaves no room for the tail panel
    inner = [plate.at(a, s) for a, s in ((-(rear - 0.07), 0.66), (-(kerb + 0.32), 0.66), (-(kerb + 0.32), -0.66),
                                          (-(rear - 0.07), -0.66))]
    dec.seam(chamfered(inner, 0.04), UP, closed=True)
    for side in (1, -1):
        dec.seam([plate.at(a, side * s) for a, s in ((-(rear - 0.04), 0.76), (-(kerb + 0.28), 0.76),
                                                      (-(kerb + 0.12), 0.60), (-(kerb + 0.04), 0.60))], UP)
        dec.bolt(plate.at(-(rear - 0.22), side * 0.95), UP)
        dec.bolt(plate.at(-(kerb + 0.14), side * 0.84), UP)
        dec.bolt(plate.at(-(kerb + 0.40), side * 0.58), UP, 0.035)


def skirt_decals(plate, dec):
    """Seams and marks on the skirt: nose and tail faces, and each prow side."""
    nose, tail = plate.skirt(plate.n - 1), plate.skirt(plate.n // 2 - 1)
    dec.seam(chamfered(nose.poly([(0.27, 0.12), (0.73, 0.12), (0.71, 0.56), (0.29, 0.56)]), 0.02), nose.nrm,
             closed=True, width=THIN_SEAM)
    dec.slot(tail.at(0.5, 0.5), tail.nrm, tail.corners[1] - tail.corners[0], 0.75, 0.07)
    for face, x in ((nose, 0.32), (tail, 0.76)):
        for side in (1, -1):
            lo = edge_point(face.corners[0], face.corners[1], side * x)
            hi = edge_point(face.corners[2], face.corners[3], side * x)
            dec.seam([lo.lerp(hi, 0.08), lo.lerp(hi, 0.92)], face.nrm)
    for edge, mirrored in ((1, False), (plate.mirror_edge(1), True)):
        face = plate.skirt(edge)

        def st(s, t):
            return face.at(1 - s if mirrored else s, t)
        cap = (plate.outline[1][1] - (AXIS_Y - plate.tip + 0.34)) / (plate.outline[1][1] - plate.outline[2][1])
        dec.seam([st(cap, 0.08), st(cap, 0.92)], face.nrm)
        dec.seam(chamfered([st(0.24, 0.16), st(0.725, 0.16), st(0.725, 0.38), st(0.24, 0.38)], 0.02), face.nrm,
                 closed=True, width=THIN_SEAM)
        dec.seam(chamfered([st(0.925, 0.58), st(0.915, 0.22), st(0.81, 0.62)], 0.015), face.nrm, closed=True,
                 width=THIN_SEAM)
        dec.slot(st(cap * 0.5, 0.5), face.nrm, face.corners[1] - face.corners[0], 0.07)
    for edge in (0, plate.mirror_edge(0)):
        face = plate.skirt(edge)
        dec.bolt(face.at(0.5, 0.5), face.nrm)


def build_plate(col, parent, foot):
    plate = Plate()
    plate_ob = build_plate_mesh(plate, col, parent)
    dec = Decals()
    build_pockets(plate, plate_ob, dec, foot, col, parent)
    prow_decals(plate, dec, foot)
    rear_decals(plate, dec, foot)
    skirt_decals(plate, dec)
    dec.finish("Plate_", col, parent)
    return plate
