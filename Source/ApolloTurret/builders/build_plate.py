"""The Apollo's footplate: outline, sloping skirt (rounded at its bends, cut at 45 degrees at the nose's and the
rear block's corners, on the deck's edge as on the foot's), two dark side pads and the channel round
the pedestal's foot as geometry; its panel lines, hatch bolts and stencils as decals. The lines follow Keen's
habits as the se-dev-blender skill measured them (keen-style/panel-lines-bolts): one line weight, long strokes a
steady distance in from an edge, every end on an edge or on another line, corners turned in 22.5 degree steps, and
most faces left plain.

Deck positions are plan coordinates: metres ahead of the turning axis (toward the muzzle) and metres toward the
gun's left. Everything is laid out on the gun's left and mirrored.
"""
from dataclasses import dataclass
import bpy
import bmesh
from mathutils import Matrix, Vector
from common import (AXIS_Y, BASE_TOP, SUBTYPE_ID, Z_BOTTOM, Face, add_prism, finalize, offset_poly,
                    offset_poly_var)
from decals import DARK_DETAILS, Decals, faceted

UP = Vector((0, 0, 1))
ACROSS = Vector((1, 0, 0))

# Outline (half-width on the gun's left, y), nose to rear; mirrored for the right side.
PLATE_LEFT = [(0.66, -2.54), (0.93, -2.29), (1.33, 0.55), (2.23, 1.57), (2.23, 3.45), (1.42, 4.46), (1.42, 5.10),
              (1.12, 5.40)]
# Skirt width seen from above, per PLATE_LEFT edge. The corner cuts (FACETS) get a wider skirt than their
# neighbours, or the cut would shrink to nothing on the deck's edge.
SKIRT_LEFT = [0.43, 0.40, 0.36, 0.36, 0.36, 0.28, 0.33]
FACETS = (0, 6)             # left outline edges that are 45 degree corner cuts; their ends are not rounded
SKIRT_NOSE, SKIRT_REAR = 0.32, 0.26
NECK = 2                    # outline index where the prow starts; ahead of it the deck slopes down
PLATE_BAND = 0.06           # vertical lip under the skirt
PROW_SLOPE = 0.0385         # the plate thins from 0.40 m at the neck to 0.30 m at the nose, 2.6 m ahead
PLATE_CORNER_R = 0.14
SIDE_FLAT, SHOULDER, REAR_DIAGONAL, BLOCK_SIDE = 3, 2, 4, 5     # left outline edges
PAD = (0.09, 0.91)          # the dark pad's reach along the side flat
PAD_DEPTH = 0.022
CHANNEL_DEPTH = 0.02
CORNER = 0.055              # a line starts its corner turn this far before the corner (Keen: 36 to 83 mm)
BORDER_INSET = 0.085        # deck border line from the deck's sharp edge: 44 mm in from where its bevel starts
RIM_GAP = 0.003             # a line that runs into the channel stops this short of its rim
BOLT_INSET = 0.05           # a bolt's centre from the lines beside it
STENCIL = 0.03              # stencil height (Keen: 20 to 35 mm)
SKIRT_END, SKIRT_EDGE = 0.14, 0.085     # a skirt panel's outline from the face's ends and from its folds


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
    crisp = {c for e in FACETS for c in (e, e + 1, n - 2 - e, n - 1 - e)}
    corners = [e for i in range(n) if i not in crisp
               for e in (bm.edges.get((lo[i], band[i])), bm.edges.get((band[i], top[i])))]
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
        for s in (u0 + 0.09, u1 - 0.09):
            dec.bolt(face.at(s, 0.78) + sunk, face.nrm, material=DARK_DETAILS)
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


def segment_hits(a, b, outline):
    """Fractions along the plan segment a-b where it crosses the closed outline."""
    hits = []
    d = b - a
    for p, q in zip(outline, outline[1:] + outline[:1]):
        e = q - p
        den = d.x * e.y - d.y * e.x
        if abs(den) < 1e-12:
            continue
        w = p - a
        t, s = (w.x * e.y - w.y * e.x) / den, (w.x * d.y - w.y * d.x) / den
        if 0.0 < t < 1.0 and 0.0 <= s < 1.0:
            hits.append(t)
    return hits


def inside(point, outline):
    """Is the plan point inside the closed outline (even-odd)?"""
    hit = False
    for p, q in zip(outline, outline[1:] + outline[:1]):
        if (p.y > point.y) != (q.y > point.y) and point.x < p.x + (q.x - p.x) * (point.y - p.y) / (q.y - p.y):
            hit = not hit
    return hit


def fold_cut(a, b, y):
    """The fraction along a-b where it crosses the line y, as a list (empty when it does not)."""
    return [(y - a.y) / (b.y - a.y)] if (a.y - y) * (b.y - y) < 0 else []


def border_runs(plate, foot):
    """The deck's border line in plan: the deck's outline moved in by BORDER_INSET, as the stretches outside the
    foot's channel, each with a point where it crosses the neck fold. Returns (points, closed) pairs."""
    outline = [Vector(p) for p in offset_poly([(p.x, p.y) for p in plate.top], BORDER_INSET)]
    channel = [Vector(p) for p in foot.channel]
    runs, run = [], []
    for a, b in zip(outline, outline[1:] + outline[:1]):
        marks = sorted({0.0, 1.0, *segment_hits(a, b, channel), *fold_cut(a, b, plate.y_neck)})
        for t0, t1 in zip(marks, marks[1:]):
            if inside(a.lerp(b, (t0 + t1) / 2), channel):
                if run:
                    runs.append(run)
                run = []
                continue
            if not run:
                run = [a.lerp(b, t0)]
            run.append(a.lerp(b, t1))
    if run and not runs:
        return [(run[:-1], True)]
    if run:
        runs[0] = run + runs[0][1:]     # the outline's first corner lies inside this stretch
    return [(trimmed(pts), False) for pts in runs]


def trimmed(pts):
    """An open stretch with both ends pulled back from the channel's rim by RIM_GAP."""
    start = pts[0] + (pts[1] - pts[0]).normalized() * RIM_GAP
    end = pts[-1] + (pts[-2] - pts[-1]).normalized() * RIM_GAP
    return [start] + pts[1:-1] + [end]


def on_deck(plate, pts):
    return [Vector((p.x, p.y, plate.deck_z(p.y))) for p in pts]


def cross_line(dec, plate, runs, ahead):
    """A line across the deck at a station, from the border line on one side to the border line on the other,
    ending in a point on each."""
    y = AXIS_Y - ahead
    xs = [a.x + (b.x - a.x) * (y - a.y) / (b.y - a.y)
          for pts, _ in runs for a, b in zip(pts, pts[1:]) if (a.y - y) * (b.y - y) < 0]
    dec.seam([plate.at(ahead, max(xs)), plate.at(ahead, min(xs))], plate.nrm(ahead), tips=(True, True))


def hatch(dec, plate, a0, a1, half, label, up):
    """A deck hatch: one outline, a bolt inside each corner and a stencil; up is the direction of its tops."""
    nrm = plate.nrm(max(a0, a1))
    dec.loop([plate.at(a0, half), plate.at(a1, half), plate.at(a1, -half), plate.at(a0, -half)], nrm, cut=CORNER)
    for a in (a0 + BOLT_INSET, a1 - BOLT_INSET):
        for left in (half - BOLT_INSET, BOLT_INSET - half):
            dec.bolt(plate.at(a, left), nrm)
    dec.text(plate.at((a0 + a1) / 2, 0), nrm, up, label, STENCIL)


def deck_decals(plate, dec, foot):
    """The deck, after Keen's panel lines (se-dev-blender, keen-style/panel-lines-bolts): one border line a steady
    distance in from the deck's edge, ending at the channel's rim; two cross lines that split the prow into plates,
    each ending in a point on the border; a bolted hatch on the prow and one on the rear block."""
    runs = border_runs(plate, foot)
    for pts, closed in runs:
        dec.seam(faceted(on_deck(plate, pts), CORNER, closed), UP, closed=closed)
    root = max(plate.neck, foot.front)
    hatch(dec, plate, root + 0.22, root + 0.84, 0.46, "ACCESS 01", Vector((0, 1, 0)))
    for ahead in (root + 1.12, plate.tip - 0.50):
        cross_line(dec, plate, runs, ahead)
    if plate.rear - foot.rear >= 0.70:
        hatch(dec, plate, -(plate.rear - 0.245), -(foot.rear + 0.16), 0.60, "POWER 02", Vector((0, -1, 0)))


def skirt_outline(dec, face):
    """One outlined panel on a skirt face, clear of the folds round it and of the plate's rounded corners."""
    length = (face.corners[1] - face.corners[0]).length
    height = min((face.corners[2] - face.corners[0]).length, (face.corners[3] - face.corners[1]).length)
    s, t = SKIRT_END / length, SKIRT_EDGE / height
    dec.loop(face.poly([(s, t), (1 - s, t), (1 - s, 1 - t), (s, 1 - t)]), face.nrm, cut=CORNER)


def skirt_decals(plate, dec):
    """The skirt: one outlined panel on each long face (the prow's sides, the four diagonals, the tail). The nose,
    the rear block's sides and the side flats with their dark pads stay plain."""
    faces = [face for edge in (1, SHOULDER, REAR_DIAGONAL) for face, _ in plate.both_sides(edge)]
    faces.append(plate.skirt(plate.n // 2 - 1))
    for face in faces:
        skirt_outline(dec, face)


def build_plate(col, parent, foot):
    plate = Plate()
    plate_ob = build_plate_mesh(plate, col, parent)
    dec = Decals()
    build_pockets(plate, plate_ob, dec, foot, col, parent)
    deck_decals(plate, dec, foot)
    skirt_decals(plate, dec)
    dec.finish("Plate_", col, parent)
    return plate
