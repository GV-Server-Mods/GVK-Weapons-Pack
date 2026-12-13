"""The Apollo's footplate: outline, sloping skirt (hard folds, every face at 45 degrees, a small bevel across
each of the nose's corners and each of the rear block's, about 45 degrees off the edges it joins, on the
deck's edge as on the foot's), two dark side pads and the channel round the cone's
foot as geometry; its panel lines, dark trapezoid recesses, bolts, slots and stencil as decals, laid out after
the owner's drawings (docs/design/apollo-turret/refs/footplate-mockup-2026-12-12.png and
footplate-markup-2-2026-12-12.png, not to scale). The lines keep Keen's habits as
the se-dev-blender skill measured them (keen-style/panel-lines-bolts): one line weight, long strokes, every end
on an edge or on another line.

Deck positions are plan coordinates: metres ahead of the turning axis (toward the muzzle) and metres toward the
gun's left. Everything is laid out on the gun's left and mirrored.
"""
import math
from dataclasses import dataclass
import bpy
import bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from common import AXIS_Y, BASE_TOP, SUBTYPE_ID, Z_BOTTOM, Face, add_prism, finalize, offset_poly_var
from decals import BOLT, DARK_DETAILS, LONG_RECESS, SEAM_W, Decals

UP = Vector((0, 0, 1))
ACROSS = Vector((1, 0, 0))

BOLTS = False               # the owner: "do bolts after I'm happy with the seams" (2026-12-12); their places stay
                            # worked out, so turning this on brings them back

# Outline (half-width on the gun's left, y), nose to rear; mirrored for the right side. The nose's corner bevel
# (the first edge) stays about 45 degrees off the nose's edge: a bevel turned to 22 degrees, to face mostly
# forward, was built at the owner's request and put back at the owner's request the same day (2026-12-12;
# renders h6_*).
# The four inside corners (where the prow and the rear block join the wide middle) stand 1.52 m out, the front
# ones 0.19 m and the rear ones 0.10 m farther than before, and the rear block narrows 7 cm a side toward the
# tail: the owner's outline drawing, "move these corners outward a little to give the center of the turret base a
# wider look without changing the outermost dimensions" (2026-12-12, refs/footplate-markup-3-2026-12-12.png).
# The wide middle is the same ahead of the turning axis (y 2.50) as behind it: side flats 0.94 m each way, inside
# corners 1.95 m each way. The axis is the centre of a block cell (3 x 5 cells, origin at the block's centre), and
# the conveyor port lies straight under it.
# These points are the slope's line OUTLINE_RISE above the floor, where the slope used to end on an upright lip.
PLATE_LEFT = [(0.66, -2.54), (0.93, -2.29), (1.52, 0.55), (2.23, 1.56), (2.23, 3.44), (1.52, 4.45), (1.35, 5.10),
              (1.05, 5.40)]
# The plate is 0.48 m thick, 20% more than the 0.40 m it began with (the owner, 2026-12-12), and the prow's
# thinning grew by the same fifth.
OUTLINE_RISE = 0.072        # the slope runs on down to the floor from the outline above, so the plate's foot
                            # stands this much farther out all round and the deck is where it was. The lip that
                            # stood here is gone: the owner, "why is there a small vertical edge around the entire
                            # perimeter? can we get rid of that so the angled faces all the way around the foot
                            # plate go all the way to the bottom edge" (2026-12-12)
# Skirt width seen from above at the plate's full height, the same on every edge: every face slopes 45 degrees
# and every corner edge halves its corner (the owner found faces of differing slope made the "corners angling in
# different directions", and rejected the wide pads that flatter corner bevels came out as, 2026-12-12).
SKIRT = BASE_TOP - Z_BOTTOM
NECK = 2                    # outline index where the prow starts; ahead of it the deck slopes down
PROW_SLOPE = 0.0462         # the plate thins from 0.48 m at the neck to 0.36 m at the nose, 2.6 m ahead
PLATE_BEVEL = 0.012         # one flat chamfer on every fold, 12 mm back from the fold on each face (22 mm across
                            # on a 45 degree fold; the owner kept it over a 9 mm one, 2026-12-12). On the bottom
                            # edge, where the slope meets the floor at 45 degrees, it comes out 9 mm across.
PLATE_BEVEL_ANGLE = 20.0    # folds sharper than this get the chamfer: the skirt's hips are 23 to 31 degrees
PLATE_SHARP = 18.0          # and are shaded as hard edges
SIDE_FLAT, SHOULDER, REAR_DIAGONAL, BLOCK_SIDE = 3, 2, 4, 5     # left outline edges
PAD = (0.11, 0.89)          # the dark pad's reach along the side flat
# Its bottom and top edges up the skirt face (fractions of the face, floor to deck), the top of the darker step
# on its floor, and how far its ends lean in toward the top
PAD_FOOT, PAD_TOP, PAD_STEP, PAD_LEAN = 0.252, 0.83, 0.456, 0.045
PAD_DEPTH = 0.022
CHANNEL_DEPTH = 0.02
HATCH_CUT = 0.07            # the hatch's corners are cut off from this far before the corner; other lines turn sharp
BORDER_INSET = 0.085        # deck border line from the deck's sharp edge: 44 mm in from where its bevel starts
RIM_GAP = 0.003             # a line that runs into the channel stops this short of its rim
BOLT_INSET = 0.05           # a bolt's centre from the lines beside it
STENCIL = 0.03              # stencil height (Keen: 20 to 35 mm)
FOLD = 0.045                # a bolt on a skirt face keeps this far from a fold
UNDER_TURN = 0.05           # a line to the floor is draped this far in under the plate, round the bottom edge
UNDERSIDE = -0.3            # a surface normal this far down (z) faces the floor (the bottom edge's chamfer, the
                            # underside): no decal there, or it would hang below the block
EDGE_GAP = 0.014            # a decal against the bottom edge starts where that edge's chamfer ends
SAME_FACE = 0.9995          # two surface normals this alike (dot) are one flat face
# Dark trapezoid recesses (Atlas3 #36 in the darker metal), each with its wide edge against a seam or along the
# plate's bottom edge. The owner circled where h8 had a seam drawn round a trapezoid or a long oval vent instead:
# "all of these circled decals are supposed to be the dark metal trapezoid recess decal, butted up against the
# edge or seam" (2026-12-12, refs/footplate-markup-4-2026-12-12.png). Each is the whole piece, unstretched.
RECESS_LENGTH = 1.00        # a recess's wide edge (124 mm deep, about 1 px per mm), smaller only where this has no
                            # room: the owner, "only scale them if needed" (2026-12-12)
RECESS_MARGIN = 0.12        # a recess scaled to fit keeps this clear of the line's corner at each end
NECK_SEAM = 0.32            # the neck's seam across the skirt, from the neck's corner
FLAT_FIT = 0.0004           # a decal corner this near the surface counts as lying on it
CUT_SEAM = 0.12             # a corner bevel's seams across the skirt, from the bevel's ends
FLANK_CUT_SEAM = 0.24       # the one on the prow's long side stands farther back (the owner's markup)
SPLAY = 0.36                # a bracket's two returns spread apart toward the floor, this far along the face per
                            # metre down it (20 degrees): every bracket in the owner's markup is this trapezoid
STRIP_W = (0.33, 0.21)      # the prow strips' width, border to inner line, at the strip's root and at its end
STRIP_LEN = 1.80
HATCH_HALF = 0.44


@dataclass
class Stretch:
    """The part of a line that lies on one flat piece of surface: its points, that piece's normal, and the
    direction of the fold it crosses at its start and at its end (None where the line itself ends)."""
    points: list[Vector]
    nrm: Vector
    folds: list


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
        drawn = plate_outline()
        self.n = len(drawn)
        self.outline = offset_poly_var(drawn, [-OUTLINE_RISE] * self.n)     # the plate's foot, on the floor
        insets = [SKIRT] * self.n
        self.foot = [Vector((x, y, Z_BOTTOM)) for x, y in self.outline]
        self.slope = PROW_SLOPE
        self.y_neck = offset_poly_var(self.outline, insets)[NECK][1]
        self.top = [self.deck_corner(i, insets) for i in range(self.n)]
        self.y_nose = self.top[0].y
        self.neck = AXIS_Y - self.y_neck       # metres ahead of the axis
        self.tip = AXIS_Y - self.y_nose
        self.rear = self.top[self.n // 2 - 1].y - AXIS_Y

    def skirt_plane(self, edge, inset):
        """(normal, offset) of the skirt's plane over an outline edge; inset is its width at the full height."""
        a, b = self.foot[edge], self.foot[(edge + 1) % self.n]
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

    def skirt(self, edge):
        j = (edge + 1) % self.n
        return Face(self.foot[edge], self.foot[j], self.top[edge], self.top[j])

    def mirror_edge(self, edge):
        return self.n - 2 - edge

    def both_sides(self, edge):
        """The skirt faces over a left edge and over its mirror, each with a flag: is s reversed?"""
        return ((self.skirt(edge), False), (self.skirt(self.mirror_edge(edge)), True))


def build_plate_mesh(plate, col, parent):
    n = plate.n
    bm = bmesh.new()
    lo = [bm.verts.new(p) for p in plate.foot]
    top = [bm.verts.new(p) for p in plate.top]
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((lo[i], lo[j], top[j], top[i]))
    right_neck = n - 1 - NECK
    bm.faces.new(list(reversed(lo)))
    bm.faces.new(top[:NECK + 1] + top[right_neck:])     # prow deck
    bm.faces.new(top[NECK:right_neck + 1])              # main deck
    # no rounded corners and no wide bevels: the owner found them too soft (2026-12-12)
    return finalize(bm, "Base_Plate", col, "PaintedMetal_Colorable", parent, bevel=PLATE_BEVEL,
                    smooth_deg=PLATE_SHARP, bevel_angle=PLATE_BEVEL_ANGLE)


def build_pockets(plate, plate_ob, foot, col, parent):
    """The dark pad sunk into each side flat's skirt and the dark channel round the pedestal's foot sunk into the
    deck (one boolean on the plate; the cutter stays out of the export)."""
    cutter, floor, lip = bmesh.new(), bmesh.new(), bmesh.new()
    channel = [(x, y, BASE_TOP - CHANNEL_DEPTH) for x, y in foot.channel]
    add_prism(cutter, channel, UP, CHANNEL_DEPTH + 0.05)
    add_prism(floor, channel, UP, 0.006)
    for face, mirrored in plate.both_sides(SIDE_FLAT):
        u0, u1 = (1 - PAD[1], 1 - PAD[0]) if mirrored else PAD
        pad = face.poly([(u0, PAD_FOOT), (u1, PAD_FOOT), (u1 - PAD_LEAN, PAD_TOP), (u0 + PAD_LEAN, PAD_TOP)])
        add_prism(cutter, pad, face.nrm, PAD_DEPTH + 0.05, lift=-PAD_DEPTH)
        add_prism(floor, pad, face.nrm, 0.008, lift=-PAD_DEPTH)
        step = face.poly([(u0 + 0.004, PAD_FOOT), (u1 - 0.004, PAD_FOOT), (u1 - 0.016, PAD_STEP),
                          (u0 + 0.016, PAD_STEP)])
        add_prism(lip, step, face.nrm, PAD_DEPTH - 0.012, lift=-PAD_DEPTH + 0.008)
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


def draped(tree: BVHTree, pts: list[Vector], step: float = 0.004) -> list[Stretch]:
    """The polyline laid on the mesh: one stretch of points per flat piece of surface it crosses, so a line can
    run over a bevelled fold without leaving the surface."""
    targets = [(pts[0], True)]      # (point to lay on the mesh, is it a corner of the line?)
    for a, b in zip(pts, pts[1:]):
        count = max(1, math.ceil((b - a).length / step))
        targets += [(a.lerp(b, k / count), k == count) for k in range(1, count + 1)]
    loc, nrm, _, _ = tree.find_nearest(pts[0])
    run = Stretch([loc], nrm, [None, None])
    out = [run]
    for (before, _), (target, is_corner) in zip(targets, targets[1:]):
        loc, nrm, _, _ = tree.find_nearest(target)
        if nrm.dot(run.nrm) < SAME_FACE:
            edge, next_nrm = fold_crossing(tree, before, target, run.nrm)
            fold = run.nrm.cross(next_nrm).normalized()
            run.points.append(edge)
            run.folds[1] = fold
            run = Stretch([edge], next_nrm, [fold, None])
            out.append(run)
        if is_corner and (loc - run.points[-1]).length > 1e-5:
            run.points.append(loc)
    return [s for s in out if len(s.points) > 1 and (s.points[-1] - s.points[0]).length > 1e-4]


def fold_crossing(tree: BVHTree, a: Vector, b: Vector, nrm_a: Vector) -> tuple[Vector, Vector]:
    """Where a line laid on the mesh from a to b leaves the flat piece whose normal is nrm_a: the point on the
    fold (to 0.1 mm) and the next piece's normal."""
    for _ in range(6):
        mid = (a + b) / 2
        if tree.find_nearest(mid)[1].dot(nrm_a) < SAME_FACE:
            b = mid
        else:
            a = mid
    near, far = tree.find_nearest(a), tree.find_nearest(b)
    return (near[0] + far[0]) / 2, far[1]


@dataclass
class Cover:
    """The stretch of a seam's centre line that a recess is laid to (a to b, as drawn: mirrored on the right side)
    and the side of the line the recess lies on. The seam keeps only its other half along it."""
    a: Vector
    b: Vector
    inward: Vector

    def lies_on(self, p: Vector, q: Vector) -> bool:
        """Is the stretch part of the straight piece of line from p to q?"""
        heading = (q - p).normalized()
        along = [(end - p).dot(heading) for end in (self.a, self.b)]
        off = [((end - p) - heading * t).length for end, t in zip((self.a, self.b), along)]
        return max(off) < 1e-3 and min(along) > 0 and max(along) < (q - p).length


class Side:
    """Draws on the gun's left as given (sign 1) or mirrored onto its right (sign -1)."""

    def __init__(self, dec: Decals, tree: BVHTree, sign: int):
        self.dec, self.tree, self.sign = dec, tree, sign

    def m(self, v) -> Vector:
        return Vector((self.sign * v[0], v[1], v[2]))

    def seam(self, pts, nrm, **kw) -> None:
        self.dec.seam([self.m(p) for p in pts], self.m(nrm), **kw)

    def on_surface(self, p) -> tuple[Vector, Vector]:
        """The nearest point of the real plate to p and the surface normal there: decals are set on the mesh as
        built (chamfers, pockets), not on the planes it was designed from."""
        loc, nrm, _, _ = self.tree.find_nearest(self.m(p))
        return loc, nrm

    def bolt(self, p) -> None:
        if BOLTS:
            self.dec.bolt(*self.on_surface(p))

    def recess(self, a, b, inward, nrm) -> Cover:
        """A dark recess with its wide edge from a to b; returns the stretch of that edge it covers."""
        a, b, inward = self.m(a), self.m(b), self.m(inward)
        self.dec.recess(a, b, inward, self.m(nrm), LONG_RECESS)
        clear = (b - a) * (LONG_RECESS.clear_px / LONG_RECESS.length_px)
        return Cover(a + clear, b - clear, inward)

    def half_seam(self, cover: Cover, nrm) -> None:
        """The outer half of a seam along the stretch a recess covers."""
        self.dec.half_seam(cover.a, cover.b, -cover.inward, self.m(nrm))

    def fits(self, p, size: float = BOLT) -> bool:
        """Does a flat decal of this size at p lie on the surface (not over a chamfer or past an edge)?"""
        centre, nrm = self.on_surface(p)
        u = nrm.orthogonal().normalized() * (size / 2)
        v = nrm.cross(u)
        return all(self.tree.find_nearest(centre + a * u + b * v)[3] < FLAT_FIT
                   for a, b in ((1, 1), (1, -1), (-1, 1), (-1, -1)))

    def lies_on(self, p, nrm) -> bool:
        """Is p on the flat face with this normal, and not past the face's end on its neighbour?"""
        return self.on_surface(p)[1].dot(self.m(nrm)) > SAME_FACE

    def slot(self, p, along, length, width=None) -> None:
        loc, nrm = self.on_surface(p)
        self.dec.slot(loc, nrm, self.m(along), length, width)

    def sunk_slot(self, p, nrm, along, length, width) -> None:
        """A dark slot on a pocket's floor, which is not part of the plate's own mesh."""
        self.dec.slot(self.m(p), self.m(nrm), self.m(along), length, width, DARK_DETAILS)

    def over_folds(self, pts, tip: bool = False) -> None:
        """A line that crosses folds, laid on the bevelled mesh; tip: its end stops on another line. Whatever of it
        lies under the plate is dropped."""
        stretches = [s for s in draped(self.tree, [self.m(p) for p in pts]) if s.nrm.z > UNDERSIDE]
        for i, s in enumerate(stretches):
            self.dec.seam(s.points, s.nrm, tips=(False, tip and i == len(stretches) - 1), cuts=s.folds)


@dataclass
class Skirt:
    """A skirt face measured in metres: u along its top fold from its first corner, v down the face from the
    fold. The bottom edge need not be parallel to the top (the prow thins toward the nose)."""
    origin: Vector
    along: Vector
    down: Vector
    nrm: Vector
    length: float
    low: tuple[tuple[float, float], tuple[float, float]]    # the bottom corners as (u, v)

    def at(self, u: float, v: float) -> Vector:
        return self.origin + self.along * u + self.down * v

    def bottom(self, u: float) -> float:
        (u0, v0), (u1, v1) = self.low
        return v0 + (v1 - v0) * (u - u0) / (u1 - u0)

    def above(self, u: float, rise: float) -> Vector:
        """The point rise metres up the face from the bottom edge."""
        return self.at(u, self.bottom(u) - rise)

    def inward(self) -> Vector:
        """Level direction from the fold onto the deck."""
        return Vector((-self.down.x, -self.down.y, 0.0)).normalized()

    def hip(self, u: float) -> float:
        """How far the face's nearer end edge runs along the face per metre down it."""
        (u0, v0), (u1, v1) = self.low
        return u0 / v0 if u < self.length / 2 else (u1 - self.length) / v1

    def fall(self, u: float) -> "Fall":
        """The line down the face from u on its top fold."""
        return Fall(self, u, self.hip(u))

    def fall_through(self, u: float, rise: float, lean: float | None = None) -> "Fall":
        """The line down the face that passes u at rise metres above the bottom edge (0: on the edge): parallel
        to the face's nearer end edge, or leaning lean metres along the face per metre down it."""
        lean = self.hip(u) if lean is None else lean
        return Fall(self, u - lean * (self.bottom(u) - rise), lean)


def to_floor(foot: Vector, inward: Vector) -> list[Vector]:
    """From a point on a skirt's bottom edge, the way in under the plate, so a line draped along it runs to the
    end of the slope."""
    return [foot, foot + inward * UNDER_TURN]


@dataclass
class Fall:
    """A straight line down a skirt face, parallel to the face's nearer end edge, so lines follow the slope's
    own shape: u where it leaves the top fold, lean in metres along the face per metre down it."""
    skirt: Skirt
    u: float
    lean: float

    def at(self, v: float) -> Vector:
        return self.skirt.at(self.u + self.lean * v, v)

    def depth(self) -> float:
        """How far down the face the line meets the bottom edge."""
        (u0, v0), (u1, v1) = self.skirt.low
        slope = (v1 - v0) / (u1 - u0)
        return (v0 + slope * (self.u - u0)) / (1 - slope * self.lean)

    def above(self, rise: float) -> Vector:
        """The point rise metres up the face from the bottom edge."""
        return self.at(self.depth() - rise)

    def beside(self, gap: float) -> "Fall":
        return Fall(self.skirt, self.u + gap, self.lean)

    def to_floor(self) -> list[Vector]:
        return to_floor(self.at(self.depth()), self.skirt.inward())


def skirt_of(plate: Plate, edge: int) -> Skirt:
    j = (edge + 1) % plate.n
    top0, top1, low0, low1 = plate.top[edge], plate.top[j], plate.foot[edge], plate.foot[j]
    along = (top1 - top0).normalized()
    nrm = (low1 - low0).cross(top0 - low0).normalized()
    down = along.cross(nrm)
    if down.z > 0:
        down = -down
    low = tuple(((p - top0).dot(along), (p - top0).dot(down)) for p in (low0, low1))
    return Skirt(top0, along, down, nrm, (top1 - top0).length, low)


def deck_point(plate: Plate, x: float, y: float) -> Vector:
    return Vector((x, y, plate.deck_z(y)))


def deck_normal(plate: Plate, y: float) -> Vector:
    return plate.nrm(AXIS_Y - y)


def seam_recess(side: Side, on_line: Vector, along: Vector, inward: Vector, length: float, nrm: Vector) -> Cover:
    """A long dark recess on the inner side of a seam, centred on on_line, with its wide edge on the seam's centre
    line: the owner wanted them "even closer to the seam lines so they are on top, and the edge of the decal is
    at the center of the seam, not at the edge of the seam" (2026-12-12). Returns the stretch of the seam it
    covers, where the seam is to be drawn as its outer half only."""
    half = along.normalized() * (length / 2)
    return side.recess(on_line - half, on_line + half, inward, nrm)


def seam_past(dec: Decals, pts: list[Vector], nrm: Vector, covers: list[Cover]) -> None:
    """A seam along pts (as drawn, not mirrored) that keeps only its outer half along each stretch a recess
    covers."""
    run = [pts[0]]
    for p, q in zip(pts, pts[1:]):
        heading = (q - p).normalized()
        for cover in sorted((c for c in covers if c.lies_on(p, q)), key=lambda c: (c.a - p).dot(heading)):
            near, far = sorted((cover.a, cover.b), key=lambda end: (end - p).dot(heading))
            dec.seam(run + [near], nrm)
            dec.half_seam(near, far, -cover.inward, nrm)
            run = [far]
        run.append(q)
    dec.seam(run, nrm)


def foot_recess(side: Side, skirt: Skirt, length: float = RECESS_LENGTH) -> None:
    """A long dark recess at the foot of a skirt face, centred on the face, with its wide edge along the plate's
    bottom edge (where that edge's chamfer ends). The owner: "it needs to wrap to the bottom edge on the angled
    faces" (2026-12-12), said while an upright lip still stood under the slope."""
    low = [skirt.at(u, v) for u, v in skirt.low]
    along = (low[1] - low[0]).normalized()
    up = along.cross(skirt.nrm)
    if up.z < 0:
        up = -up
    mid, half = (low[0] + low[1]) / 2 + up * EDGE_GAP, along * (length / 2)
    side.recess(mid - half, mid + half, up, skirt.nrm)


SEAM_FINISH = {"past": SEAM_W / 2, "corner": 0.0, "butt": -SEAM_W / 2}


def meet(p: Vector, d: Vector, q: Vector, e: Vector) -> tuple[float, float]:
    """Where the line through p along d crosses the line through q along e, seen from above."""
    t = ((q.x - p.x) * e.y - (q.y - p.y) * e.x) / (d.x * e.y - d.y * e.x)
    return p.x + d.x * t, p.y + d.y * t


def cross_seam(side: Side, plate: Plate, skirt: Skirt, u: float, finish: str = "past") -> Vector:
    """A seam from the floor up a skirt face (parallel to the face's nearer end edge), over the fold at u and
    straight on across the deck, seen from above, to the border line, with a bolt each side of it near the foot
    and near the fold. It ends half a line width past the border line's place, so the border can start from its
    side ("past"), pointed on the line where the border turns a corner ("corner"), or against the border's near
    edge ("butt"). Returns its point on the border line."""
    fall = skirt.fall(u)
    fold = fall.at(0.0)
    heading = fold - fall.at(1.0)
    heading.z = 0.0
    heading.normalize()
    reach = BORDER_INSET / heading.dot(skirt.inward())
    on_border, end = fold + heading * reach, fold + heading * (reach + SEAM_FINISH[finish])
    side.over_folds(fall.to_floor()[::-1] + [fold, deck_point(plate, end.x, end.y)], tip=finish == "corner")
    flanks = (fall.beside(-BOLT_INSET), fall.beside(BOLT_INSET))
    # the foot pair moves up the face together until both heads lie flat; where one side
    # never clears (the rear block's short side), only the other side gets its foot bolt
    rises = [FOLD + BOLT_INSET + 0.03 * k for k in range(6)]
    rise = next((r for r in rises if all(side.fits(f.above(r)) for f in flanks)), rises[0])
    for f in flanks:
        if side.fits(f.above(rise)):
            side.bolt(f.above(rise))
        side.bolt(f.at(FOLD + BOLT_INSET))
    return deck_point(plate, on_border.x, on_border.y)


def bracket(side: Side, returns: tuple[Fall, Fall], rise: float, cover: Cover) -> None:
    """A three-sided panel on a skirt face, open to the floor: a long side rise metres above the face's bottom
    edge, and a return from each of its ends down to the floor. Its corners are sharp. Along cover, the stretch
    of the long side a recess is laid to, only the line's outer half is drawn."""
    first, last = returns
    corner = first.above(rise)
    near, far = sorted((side.m(cover.a), side.m(cover.b)), key=lambda end: (end - corner).length)
    side.over_folds(first.to_floor()[::-1] + [corner, near])
    side.half_seam(cover, first.skirt.nrm)
    side.over_folds([far, last.above(rise)] + last.to_floor())


def prow_recess_length(border_corner: Vector) -> float:
    """The length of the three recesses on the prow's deck: what fits on the border's nose side, between its two
    corners (border_corner is the left one). The owner: they "should all be the same size (the smaller size of
    the 3)" (2026-12-12)."""
    return min(RECESS_LENGTH, 2 * (border_corner.x - RECESS_MARGIN))


def prow_decals(side: Side, plate: Plate, channel_r: float) -> tuple[list[Vector], Cover]:
    """One side of the prow: the seam across the skirt at the neck, the seam from its end back to the channel,
    the seams beside the nose's corner bevel, the strip panel beside the border, the recess against the border
    and the skirt's bracket with a small recess under it. Returns that side's half of the border line, neck to
    nose (left side coordinates), and the stretch of it the recess covers."""
    flank, nose = skirt_of(plate, 1), skirt_of(plate, plate.n - 1)
    nrm = deck_normal(plate, plate.top[0].y)
    ahead = -flank.along
    # neck: the seam up the skirt ends half a line width past the border's start, so the corner is whole
    joint = cross_seam(side, plate, flank, flank.length - NECK_SEAM)
    start = joint + ahead * (SEAM_W / 2)
    rim_x = 0.65
    rim = Vector((rim_x, AXIS_Y - math.sqrt(channel_r ** 2 - rim_x ** 2), BASE_TOP))
    back = (rim - joint).normalized()
    side.over_folds([rim - back * RIM_GAP, joint], tip=True)
    for sideways in (-BOLT_INSET, BOLT_INSET):
        spot = rim - back * 0.07 + back.cross(UP) * sideways
        side.bolt(Vector((spot.x, spot.y, BASE_TOP)))
    side.bolt(joint + ahead * BOLT_INSET + flank.inward() * BOLT_INSET)
    side.bolt(joint - ahead * 0.07)
    # corner bevel: a seam beside each of its side edges. The nose's runs into the border's corner, and the
    # border cuts its corner parallel to the bevel from there; the flank's stands farther back and ends on the
    # border. A bolt on the deck inside each border corner.
    cross_seam(side, plate, flank, FLANK_CUT_SEAM, "butt")
    cut_front = cross_seam(side, plate, nose, nose.length - CUT_SEAM, "corner")
    cut_rear = deck_point(plate, *meet(cut_front, plate.top[1] - plate.top[0], joint, flank.along))
    side.bolt(cut_rear + Vector((-BOLT_INSET, 0.03, 0)))
    side.bolt(cut_front + Vector((-0.03, BOLT_INSET, 0)))

    def border_x(y: float) -> float:
        return joint.x + (cut_rear.x - joint.x) * (y - joint.y) / (cut_rear.y - joint.y)

    # strip panel between the border and a line inside it, closed at the root onto the seam to the channel
    y_root, y_end = joint.y + 0.10, joint.y - STRIP_LEN
    root_x = joint.x + (rim.x - joint.x) * (y_root - joint.y) / (rim.y - joint.y)
    inner = (border_x(y_root) - STRIP_W[0], border_x(y_end) - STRIP_W[1])
    strip = [deck_point(plate, root_x, y_root), deck_point(plate, inner[0], y_root),
             deck_point(plate, inner[1], y_end), deck_point(plate, border_x(y_end - 0.08), y_end - 0.08)]
    side.seam(strip, nrm, tips=(True, True))
    side.bolt(deck_point(plate, inner[0] + BOLT_INSET, y_root - BOLT_INSET))
    side.bolt(deck_point(plate, (inner[1] + border_x(y_end)) / 2, y_end + 0.07))
    side.bolt(deck_point(plate, (inner[1] + border_x(y_end)) / 2, y_end - 0.15))
    # skirt: a bracket with a recess hanging from its long side at the neck end
    u_rear, u_front, rise = flank.length - 0.75, 0.50, 0.25
    hung = side.recess(flank.above(u_rear - 0.70, rise), flank.above(u_rear - 0.10, rise), flank.down, flank.nrm)
    bracket(side, (flank.fall_through(u_front, rise, -SPLAY), flank.fall_through(u_rear, rise, SPLAY)), rise, hung)
    cover = seam_recess(side, joint + ahead * (STRIP_LEN / 2), ahead, flank.inward(),
                        prow_recess_length(cut_front), nrm)
    return [start, cut_rear, cut_front, deck_point(plate, 0.0, cut_front.y)], cover


def rear_decals(side: Side, plate: Plate, channel_r: float) -> list[Vector]:
    """One side of the rear block: the seams beside the corner bevel and their bolts, and the border from the
    channel's rim round the corner, which it cuts from one seam's end to the other's. Returns that side's half of
    the border line, channel to centre line."""
    half = plate.n // 2
    block, tail = skirt_of(plate, half - 3), skirt_of(plate, half - 1)
    cut_front = cross_seam(side, plate, block, block.length - CUT_SEAM, "corner")
    cut_rear = cross_seam(side, plate, tail, CUT_SEAM, "corner")
    # the border comes straight back from the channel's rim, steps out at 45 degrees and follows the block's side
    step_y = plate.top[half - 3].y + 0.02
    step = cut_front + block.along * ((step_y - cut_front.y) / block.along.y)
    run_x = step.x - 0.07
    rim_y = AXIS_Y + math.sqrt(channel_r ** 2 - run_x ** 2)
    for sideways in (-BOLT_INSET, BOLT_INSET):
        side.bolt(Vector((run_x + sideways, rim_y + 0.07, BASE_TOP)))
    side.bolt(Vector((cut_front.x - BOLT_INSET, cut_front.y - 0.03, BASE_TOP)))
    side.bolt(Vector((cut_rear.x - 0.03, cut_rear.y - BOLT_INSET, BASE_TOP)))
    return [Vector((run_x, rim_y + RIM_GAP, BASE_TOP)), Vector((run_x, step_y - 0.07, BASE_TOP)),
            step, cut_front, cut_rear, Vector((0.0, cut_rear.y, BASE_TOP))]


def diagonal_decals(side: Side, plate: Plate, edge: int, pad_first: bool) -> None:
    """A diagonal skirt face: a bolt as near each end of its foot as the face's ends allow, and between the
    bolts one long recess along the bottom edge. It takes the place of the bracket, two slots and cut recess
    that h10 had there (refs/footplate-markup-5-2026-12-12.png) and of h11's one big Atlas3 #8, whose resolution
    was too low at that size. Positions are metres from the face's pad end."""
    skirt = skirt_of(plate, edge)
    length = skirt.length
    foot = FOLD + BOLT_INSET

    def u_of(w: float) -> float:
        return w if pad_first else length - w

    def first_clear(start: float, step: float) -> float:
        """The first place along the foot, searching from the face's end at start, where a bolt head lies flat
        on this face with BOLT_INSET of the face to spare toward that end."""
        for k in range(60):
            w = start + k * step
            spots = [skirt.above(u_of(w - shift), foot) for shift in (0.0, math.copysign(BOLT_INSET, step))]
            if side.fits(spots[0]) and all(side.lies_on(p, skirt.nrm) for p in spots):
                return w
        raise ValueError("no flat place for a bolt on skirt face %d" % edge)

    near, far = first_clear(0.08, 0.01), first_clear(length - 0.08, -0.01)
    for w in (near, far):
        side.bolt(skirt.above(u_of(w), foot))
    foot_recess(side, skirt)


def pad_decals(side: Side, plate: Plate) -> None:
    """A side pad: a line round its two ends and its top, two slots on its floor and a bolt on the deck at each
    end."""
    face = plate.skirt(SIDE_FLAT)
    u0, u1 = PAD
    gap_s, foot = 0.03 / (face.corners[1] - face.corners[0]).length, PAD_FOOT - 0.0255
    top = PAD_TOP + 0.0595
    low = PAD_LEAN * foot / (top - foot)    # the legs keep their slant down to the skirt's bottom edge
    line = face.poly([(u0 - gap_s - low, 0.0), (u0 + PAD_LEAN - gap_s, top), (u1 - PAD_LEAN + gap_s, top),
                      (u1 + gap_s + low, 0.0)])
    inward = skirt_of(plate, SIDE_FLAT).inward()
    side.over_folds(to_floor(line[0], inward)[::-1] + line[1:-1] + to_floor(line[-1], inward))
    sunk = face.nrm * (0.008 - PAD_DEPTH)
    along = face.corners[1] - face.corners[0]
    for s in (u0 + 0.27 * (u1 - u0), u0 + 0.73 * (u1 - u0)):
        side.sunk_slot(face.at(s, PAD_TOP - 0.119) + sunk, face.nrm, along, 0.22, 0.05)
    deck_x = plate.top[SIDE_FLAT].x - 0.065
    for s in (u0, u1):
        side.bolt(Vector((deck_x, face.at(s, 1.0).y, BASE_TOP)))


def centre_decals(dec: Decals, tree: BVHTree, plate: Plate, foot) -> None:
    """What lies on the centre line: the prow hatch with a slot across each cut corner, and the recess at the
    foot of the nose's and of the tail's skirt (the nose's is scaled to fit between its corner seams)."""
    root = max(plate.neck, foot.front)
    a0, a1 = root + 0.22, root + 0.86
    nrm = plate.nrm(a1)
    dec.loop([plate.at(a0, HATCH_HALF), plate.at(a1, HATCH_HALF), plate.at(a1, -HATCH_HALF),
              plate.at(a0, -HATCH_HALF)], nrm, cut=HATCH_CUT)
    for a, da in ((a0, 1), (a1, -1)):
        for left, dl in ((HATCH_HALF, -1), (-HATCH_HALF, 1)):
            centre = plate.at(a + da * 0.085, left + dl * 0.085)
            dec.slot(centre, nrm, plate.at(a + da, left + dl) - plate.at(a, left), 0.09, 0.04)
    dec.text(plate.at((a0 + a1) / 2, 0), nrm, Vector((0, 1, 0)), "ACCESS 01", STENCIL)
    side = Side(dec, tree, 1)
    nose, tail = skirt_of(plate, plate.n - 1), skirt_of(plate, plate.n // 2 - 1)
    nose_foot = nose.low[1][0] - nose.low[0][0] - 2 * CUT_SEAM
    foot_recess(side, nose, min(RECESS_LENGTH, nose_foot - 2 * RECESS_MARGIN))
    foot_recess(side, tail)


def both_halves(left: list[Vector]) -> list[Vector]:
    """A line drawn on the gun's left up to the centre line, carried on across its mirror image; the point on
    the centre line itself is dropped, since the line runs straight through it."""
    return left[:-1] + [Vector((-p.x, p.y, p.z)) for p in reversed(left[:-1])]


def plate_decals(plate: Plate, plate_ob, dec: Decals, foot) -> None:
    """The footplate's lines, recesses, bolts and slots after the owner's drawings (2026-12-12): a border line on
    the prow and one on the rear block, each with dark trapezoid recesses against its inner side; seams across
    the skirt at the neck and beside each corner face, with bolts beside them; a strip panel each side of the
    prow; a hatch; a bracket on each long skirt face and a recess at the foot of the nose's, the tail's and
    the diagonal faces'; a line round each side pad. One line weight, sharp corners, and every line ends on an
    edge or on another line."""
    bpy.context.view_layer.update()
    tree = BVHTree.FromObject(plate_ob, bpy.context.evaluated_depsgraph_get())
    prows, rears = {}, {}
    for sign in (1, -1):
        side = Side(dec, tree, sign)
        prows[sign] = prow_decals(side, plate, foot.front)
        rears[sign] = rear_decals(side, plate, foot.rear)
        diagonal_decals(side, plate, SHOULDER, pad_first=False)
        diagonal_decals(side, plate, REAR_DIAGONAL, pad_first=True)
        pad_decals(side, plate)
    centre_decals(dec, tree, plate, foot)
    prow, rear = prows[1][0], rears[1]
    whole = Side(dec, tree, 1)
    nose_y, tail_y = prow[-1].y, rear[-1].y
    nose_nrm = deck_normal(plate, nose_y)
    nose = seam_recess(whole, deck_point(plate, 0.0, nose_y), ACROSS, Vector((0, 1, 0)),
                       prow_recess_length(prow[-2]), nose_nrm)
    seam_past(dec, both_halves(prow), nose_nrm, [prows[1][1], prows[-1][1], nose])
    tail = seam_recess(whole, Vector((0.0, tail_y, BASE_TOP)), ACROSS, Vector((0, -1, 0)), RECESS_LENGTH, UP)
    seam_past(dec, both_halves(rear), UP, [tail])


def build_plate(col, parent, foot):
    plate = Plate()
    plate_ob = build_plate_mesh(plate, col, parent)
    dec = Decals()
    build_pockets(plate, plate_ob, foot, col, parent)
    plate_decals(plate, plate_ob, dec, foot)
    dec.finish("Plate_", col, parent)
    return plate
