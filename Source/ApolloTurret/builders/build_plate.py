"""The Apollo's footplate: outline, sloping skirt with rounded corners, two dark side pads and the channel round
the pedestal's foot as geometry; every panel line, pocket, bolt, tick and label on it as decals, after
docs/design/apollo-turret/concept-sheet-base-only.png (an AI drawing, not to scale: it sets the look, not sizes).

Deck positions are plan coordinates: metres ahead of the turning axis (toward the muzzle) and metres toward the
gun's left. Everything is laid out on the gun's left and mirrored.
"""
from dataclasses import dataclass
import bpy
import bmesh
from mathutils import Matrix, Vector
from common import (AXIS_Y, BASE_TOP, SUBTYPE_ID, Z_BOTTOM, Face, add_prism, finalize, offset_poly_var)
from decals import DARK_DETAILS, THIN_W, Decals

UP = Vector((0, 0, 1))
ACROSS = Vector((1, 0, 0))

# Outline (half-width on the gun's left, y), nose to rear; mirrored for the right side.
PLATE_LEFT = [(0.66, -2.54), (0.93, -2.29), (1.33, 0.55), (2.23, 1.57), (2.23, 3.45), (1.42, 4.46), (1.42, 5.10),
              (1.12, 5.40)]
SKIRT_LEFT = [0.34, 0.40, 0.36, 0.36, 0.36, 0.28, 0.26]   # skirt width seen from above, per PLATE_LEFT edge
SKIRT_NOSE, SKIRT_REAR = 0.32, 0.26
NECK = 2                    # outline index where the prow starts; ahead of it the deck slopes down
PLATE_BAND = 0.06           # vertical lip under the skirt
PROW_SLOPE = 0.0385         # the plate thins from 0.40 m at the neck to 0.30 m at the nose, 2.6 m ahead
PLATE_CORNER_R = 0.14
SIDE_FLAT, SHOULDER, REAR_DIAGONAL, BLOCK_SIDE = 3, 2, 4, 5     # left outline edges
PAD = (0.09, 0.91)          # the dark pad's reach along the side flat
PAD_DEPTH = 0.022
CHANNEL_DEPTH = 0.02
THIN = THIN_W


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
        insets = SKIRT_LEFT + [SKIRT_REAR] + SKIRT_LEFT[::-1] + [SKIRT_NOSE]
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

    def both_sides(self, edge):
        """The skirt faces over a left edge and over its mirror, each with a flag: is s reversed?"""
        return ((self.skirt(edge), False), (self.skirt(self.mirror_edge(edge)), True))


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
    bmesh.ops.bevel(bm, geom=corners, offset=PLATE_CORNER_R, offset_type='OFFSET', segments=5, profile=0.5,
                    affect='EDGES', clamp_overlap=True)
    return finalize(bm, "Base_Plate", col, "PaintedMetal_Colorable", parent, bevel=0.04, bevel_segments=3)


def build_pockets(plate, plate_ob, dec, foot, col, parent):
    """The dark pad sunk into each side flat's skirt and the dark channel round the pedestal's foot sunk into the
    deck (one boolean on the plate; the cutter stays out of the export)."""
    cutter, floor, lip = bmesh.new(), bmesh.new(), bmesh.new()
    channel = [(x, y, BASE_TOP - CHANNEL_DEPTH) for x, y in foot.channel]
    add_prism(cutter, channel, UP, CHANNEL_DEPTH + 0.05)
    add_prism(floor, channel, UP, 0.006)
    for face, mirrored in plate.both_sides(SIDE_FLAT):
        u0, u1 = (1 - PAD[1], 1 - PAD[0]) if mirrored else PAD
        pad = face.poly([(u0, 0.12), (u1, 0.12), (u1 - 0.045, 0.90), (u0 + 0.045, 0.90)])
        add_prism(cutter, pad, face.nrm, PAD_DEPTH + 0.05, lift=-PAD_DEPTH)
        add_prism(floor, pad, face.nrm, 0.008, lift=-PAD_DEPTH)
        add_prism(lip, face.poly([(u0 + 0.004, 0.12), (u1 - 0.004, 0.12), (u1 - 0.016, 0.36), (u0 + 0.016, 0.36)]),
                  face.nrm, PAD_DEPTH - 0.012, lift=-PAD_DEPTH + 0.008)
        sunk = face.nrm * (0.008 - PAD_DEPTH)
        along = face.corners[1] - face.corners[0]
        for s in (u0 + 0.09, u1 - 0.09):
            dec.bolt(face.at(s, 0.78) + sunk, face.nrm, 0.024, DARK_DETAILS)
        for s in (0.36, 0.64):
            dec.tick(face.at(s, 0.80) + sunk, face.nrm, along, 0.16)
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


def hatch(dec, plate, a0, a1, half, nrm, label):
    """A deck hatch: outline with clipped corners, a tick in each corner, a thin line inside its nose-side edge and a
    small stencil label."""
    ahead = (plate.at(1, 0) - plate.at(0, 0)).normalized()
    corners = [plate.at(a0, half), plate.at(a1, half), plate.at(a1, -half), plate.at(a0, -half)]
    dec.loop(corners, nrm, cut=0.05)
    dec.seam([plate.at(a1 - 0.05, half - 0.09), plate.at(a1 - 0.05, -(half - 0.09))], nrm, width=THIN)
    for a, da in ((a0, 1), (a1, -1)):
        for side in (1, -1):
            dec.tick(plate.at(a + da * 0.10, side * (half - 0.10)), nrm, ahead * da + ACROSS * side, 0.07)
    dec.text(plate.at((a0 + a1) / 2, 0), nrm, ACROSS, label, 0.024)


def prow_decals(plate, dec, foot):
    """The prow deck: root line, two long seams that close in toward the nose with one small step each, hatch,
    border strips with a recess outline and a label each, and the nose cap."""
    n0, tip = max(plate.neck, foot.front) + 0.07, plate.tip
    cap = tip - 0.34
    nrm = plate.nrm(tip)
    hw, at = plate.half_width, plate.at
    ahead = (at(1, 0) - at(0, 0)).normalized()
    jog, k = n0 + 0.66 * (cap - n0), cap - 0.24
    left = [(n0 + 0.008, hw(n0) - 0.33), (jog, hw(jog) - 0.30), (jog + 0.05, hw(jog + 0.05) - 0.23),
            (k, hw(k) - 0.21), (cap, 0.42)]
    dec.seam([at(a, s) for a, s in left] + [at(a, -s) for a, s in reversed(left)], nrm)
    dec.seam([at(n0, hw(n0) - 0.03), at(n0, -(hw(n0) - 0.03))], nrm)
    hatch(dec, plate, n0 + 0.12, n0 + 0.74, 0.48, nrm, "ACCESS 01")
    dec.outlined_slot(at(cap + 0.075, 0), nrm, ACROSS, 0.40, 0.045)
    for side in (1, -1):
        dec.tick(at(jog + 0.14, side * (hw(jog + 0.14) - 0.30)), nrm, ahead, 0.09)
        for a in (jog + 0.20, k - 0.03):
            dec.bolt(at(a, side * (hw(a) - 0.115)), nrm)
        a0 = n0 + 0.50
        recess = [(a0, 0.025), (a0 + 0.05, 0.085), (a0 + 0.37, 0.085), (a0 + 0.42, 0.025)]
        dec.seam([at(a, side * (hw(a) - d)) for a, d in recess], nrm, width=THIN)
        dec.seam([at(a0 + 0.08, side * (hw(a0 + 0.08) - 0.055)), at(a0 + 0.34, side * (hw(a0 + 0.34) - 0.055))], nrm,
                 width=THIN)
        dec.seam([at(cap + 0.008, side * 0.42), at(tip - 0.03, side * 0.36)], nrm)
        dec.tick(at(cap + 0.17, side * (hw(cap + 0.17) - 0.10)), nrm, ahead, 0.08)
        dec.bolt(at(cap + 0.09, side * 0.30), nrm)
    dec.text(at(n0 + 0.36, hw(n0) - 0.25), nrm, ACROSS, "AZ LOCK 02", 0.024)
    dec.text(at(n0 + 0.42, -(hw(n0) - 0.25)), nrm, ACROSS, "AZIMUTH DRIVE", 0.03)


def rear_decals(plate, dec, foot):
    """The rear block: a tail hatch with bolted corners inside a frame that runs on over the rear skirt, and a
    stepped cross seam between the hatch and the channel."""
    rear, kerb = plate.rear, foot.rear
    if rear - kerb < 0.50:
        return      # a long pedestal leaves no room for the tail panel
    at = plate.at
    inner = [at(-(rear - 0.03), 0.70), at(-(rear - 0.40), 0.70), at(-(rear - 0.40), -0.70), at(-(rear - 0.03), -0.70)]
    dec.loop(inner, UP, cut=0.05)
    step = [(kerb + 0.17, 0.50), (kerb + 0.17, 0.20), (kerb + 0.12, 0.15)]
    dec.seam([at(-a, s) for a, s in step] + [at(-a, -s) for a, s in reversed(step)], UP, width=THIN)
    for side in (1, -1):
        dec.seam([at(-(rear - 0.01), side * 0.78), at(-(kerb + 0.24), side * 0.78), at(-(kerb + 0.09), side * 0.64),
                  at(-(kerb + 0.02), side * 0.64)], UP)
        for a in (rear - 0.10, rear - 0.33):
            dec.bolt(at(-a, side * 0.63), UP)
        dec.bolt(at(-(kerb + 0.14), side * 0.58), UP)
        dec.bolt(at(-(rear - 0.22), side * (plate.half_width(-rear) - 0.12)), UP)
        dec.tick(at(-(rear - 0.22), side * 0.90), UP, UP.cross(ACROSS), 0.10)


def shelf_decals(plate, dec, foot):
    """The deck round the pedestal: a lip line just outside the channel and two bolts on each diagonal shelf."""
    if foot.front < plate.neck + 0.10:
        lip = []
        for x, y in foot.channel:
            p = Vector((x, y, 0)) + Vector((x, y - AXIS_Y, 0)).normalized() * 0.035
            lip.append(Vector((p.x, p.y, plate.deck_z(p.y))))
        dec.seam(lip, UP, closed=True, width=THIN)
    axis = Vector((0, AXIS_Y, BASE_TOP))
    for edge in (SHOULDER, REAR_DIAGONAL, plate.mirror_edge(SHOULDER), plate.mirror_edge(REAR_DIAGONAL)):
        a, b = plate.top[edge], plate.top[(edge + 1) % plate.n]
        for t in (0.3, 0.7):
            p = a.lerp(b, t)
            dec.bolt(p + (axis - p).normalized() * 0.07, UP)


def diagonal_skirt_panel(dec, face, mirrored):
    """A diagonal skirt as the sheet's top view draws it: an outlined panel with a notched top edge, a small tab in
    the notch, two ticks and two bolts."""
    def st(s, t):
        return face.at(1 - s if mirrored else s, t)
    along = face.corners[1] - face.corners[0]
    outline = [(0.08, 0.14), (0.92, 0.14), (0.92, 0.86), (0.62, 0.86), (0.585, 0.74), (0.215, 0.74), (0.18, 0.86),
               (0.08, 0.86)]
    dec.loop([st(s, t) for s, t in outline], face.nrm, cut=0.02)
    dec.outlined_slot(face.at(0.40, 0.82), face.nrm, along, 0.14, 0.03)
    for s in (0.13, 0.87):
        dec.bolt(st(s, 0.76), face.nrm)
    for s in (0.30, 0.70):
        dec.tick(st(s, 0.28), face.nrm, along, 0.10)
    dec.seam([st(0.20, 0.50), st(0.80, 0.50)], face.nrm, width=THIN)


def end_skirt(dec, face, seam_x, slot):
    """The nose or tail skirt: two upright seams, a shallow centred trapezoid outline with an inner line, ticks."""
    up = (face.at(0.5, 1) - face.at(0.5, 0)).normalized()
    half = slot / 2
    mid = face.at(0.5, 0.0)
    rise = face.at(0.5, 1) - mid
    shape = [(-half, 0.10), (-half + 0.06, 0.58), (half - 0.06, 0.58), (half, 0.10)]
    dec.seam([mid + ACROSS * x + rise * t for x, t in shape], face.nrm, width=THIN)
    dec.seam([mid + ACROSS * x + rise * 0.36 for x in (-half + 0.07, half - 0.07)], face.nrm, width=THIN)
    for x in (-half * 0.4, 0.0, half * 0.4):
        dec.tick(mid + ACROSS * x + rise * 0.76, face.nrm, up, 0.05)
    for side in (1, -1):
        lo = edge_point(face.corners[0], face.corners[1], side * seam_x)
        hi = edge_point(face.corners[2], face.corners[3], side * seam_x)
        dec.seam([lo.lerp(hi, 0.08), lo.lerp(hi, 0.94)], face.nrm)
        dec.bolt(lo.lerp(hi, 0.5) + ACROSS * side * 0.09, face.nrm)


def prow_skirt(dec, face, mirrored, cap):
    """A long prow side: cross seam near the nose with a small mark, a slim outlined slot with a stepped end, two
    ticks over it and a small outlined triangle at the shoulder."""
    def st(s, t):
        return face.at(1 - s if mirrored else s, t)
    along = face.corners[1] - face.corners[0]
    dec.seam([st(cap, 0.08), st(cap, 0.94)], face.nrm)
    dec.tick(st(cap * 0.5, 0.5), face.nrm, along, 0.07)
    slot = [(0.24, 0.32), (0.70, 0.32), (0.70, 0.42), (0.675, 0.50), (0.24, 0.50)]
    dec.loop([st(s, t) for s, t in slot], face.nrm, cut=0.012, width=THIN)
    dec.seam([st(0.27, 0.41), st(0.64, 0.41)], face.nrm, width=THIN)
    for s in (0.30, 0.62):
        dec.tick(st(s, 0.68), face.nrm, along, 0.09)
    dec.loop([st(0.845, 0.30), st(0.925, 0.30), st(0.925, 0.70)], face.nrm, cut=0.02, width=THIN)


def skirt_decals(plate, dec):
    """The skirt: nose and tail faces, the long prow sides, the diagonal panels and the rear block's sides."""
    end_skirt(dec, plate.skirt(plate.n - 1), 0.36, 0.46)
    end_skirt(dec, plate.skirt(plate.n // 2 - 1), 0.78, 0.90)
    prow = plate.outline[1][1], plate.outline[2][1]
    cap = (prow[0] - (plate.y_nose + 0.34)) / (prow[0] - prow[1])
    for face, mirrored in plate.both_sides(1):
        prow_skirt(dec, face, mirrored, cap)
    for edge in (SHOULDER, REAR_DIAGONAL):
        for face, mirrored in plate.both_sides(edge):
            diagonal_skirt_panel(dec, face, mirrored)
    for face, _ in plate.both_sides(SIDE_FLAT):
        for s in (0.04, 0.96):
            dec.seam([face.at(s, 0.08), face.at(s, 0.94)], face.nrm)
    for face, _ in plate.both_sides(BLOCK_SIDE):
        along = face.corners[1] - face.corners[0]
        dec.loop(face.poly([(0.14, 0.18), (0.86, 0.18), (0.86, 0.84), (0.14, 0.84)]), face.nrm, cut=0.025)
        dec.outlined_slot(face.at(0.5, 0.52), face.nrm, along, 0.20, 0.035)
    for edge in (0, BLOCK_SIDE + 1):
        for face, _ in plate.both_sides(edge):
            dec.bolt(face.at(0.5, 0.5), face.nrm)


def build_plate(col, parent, foot):
    plate = Plate()
    plate_ob = build_plate_mesh(plate, col, parent)
    dec = Decals()
    build_pockets(plate, plate_ob, dec, foot, col, parent)
    prow_decals(plate, dec, foot)
    rear_decals(plate, dec, foot)
    shelf_decals(plate, dec, foot)
    skirt_decals(plate, dec)
    dec.finish("Plate_", col, parent)
    return plate
