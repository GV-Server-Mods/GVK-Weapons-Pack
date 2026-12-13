"""The Apollo's footplate: outline, sloping skirt (hard folds, every face at 45 degrees, a small bevel across
each of the nose's corners and each of the rear block's, about 45 degrees off the edges it joins, on the
deck's edge as on the foot's), two dark side pads and the channel round the cone's
foot as geometry; its panel lines, dark trapezoid recesses, bolts, slots and stencil as decals, laid out after
the owner's drawings (docs/design/apollo-turret/refs/footplate-mockup-2026-12-12.png and
footplate-markup-2-2026-12-12.png, not to scale; the prow's lines after the red lines the owner drew over a
straight-down view, footplate-markup-6-2026-12-12.png). The lines keep Keen's habits as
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
FLAT_FIT = 0.0004           # a decal corner this near the surface counts as lying on it
CUT_SEAM = 0.12             # the rear block's corner bevels: their seams across the skirt, from the bevel's ends
SPLAY = 0.36                # a bracket's two returns spread apart toward the floor, this far along the face per
                            # metre down it (20 degrees): every bracket in the owner's markup is this trapezoid
# The prow's lines are measured off the red lines the owner drew over the h14 straight-down view ("redraw the
# seams according to my redlines (not exactly to scale but very close to what I want)", 2026-12-12,
# refs/footplate-markup-6-2026-12-12.png; the two sides of the drawing agree to about a centimetre). Its three
# seams up the skirt run straight across the plate or straight ahead, seen from above, where they used to run
# parallel to the faces' end edges.
NECK_SEAM = 0.32            # the neck's seam, ahead of the deck's fold at the neck
NECK_PAST = 0.16            # it runs on this far inside the border before it turns for the channel
NECK_RIM = 0.70             # where it meets the channel's rim, from the centre line
FLANK_CUT_SEAM = 0.12       # the seam on the prow's long side, behind the end of the nose's corner bevel. The
                            # border cuts its corner parallel to the bevel from this seam's end, and the nose's
                            # seam stands where that cut meets the border's nose side
STRIP_X = 0.55              # the strip panel's inner line, from the centre line
STRIP_LEN = 1.84            # where that line leaves the border, ahead of the neck's seam
STRIP_SLANT = 0.07          # and how far back it runs on its way in from the border
BRACKET_U = (0.47, 2.19)    # the skirt bracket's corners, along the face's top fold
BRACKET_RISE = 0.15         # its long side above the bottom edge
BRACKET_RECESS = (0.38, 0.045)      # the recess under each end of its long side: length, gap from the corner
                            # (the owner's blue marks: 0.34 to 0.42 m long, drawn in place of one 0.60 m recess)
PROW_RECESS = 0.56          # the three recesses on the prow's deck: the owner, they "should all be the same size
                            # (the smaller size of the 3)" (2026-12-12), which was 0.56 m; no blue mark on them
PROW_RECESS_AT = 0.90       # the two against the border's long sides, ahead of the neck's seam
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

    def recess(self, a, b, inward, nrm) -> None:
        self.dec.recess(self.m(a), self.m(b), self.m(inward), self.m(nrm), LONG_RECESS)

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

    def fall_heading(self, u: float, heading: Vector) -> "Fall":
        """The line down the face from u on its top fold that runs along heading (level) seen from above."""
        turn_down = self.down.x * heading.y - self.down.y * heading.x
        turn_along = self.along.x * heading.y - self.along.y * heading.x
        return Fall(self, u, -turn_down / turn_along)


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


def seam_recess(side: Side, on_line: Vector, along: Vector, inward: Vector, length: float, nrm: Vector) -> None:
    """A long dark recess on the inner side of a seam, centred on on_line, with its wide edge on the seam's centre
    line, over the seam's inner half: the owner wanted them "even closer to the seam lines so they are on top,
    and the edge of the decal is at the center of the seam, not at the edge of the seam" (2026-12-12)."""
    half = along.normalized() * (length / 2)
    side.recess(on_line - half, on_line + half, inward, nrm)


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
    skirt_seam(side, fall, [deck_point(plate, end.x, end.y)], tip=finish == "corner")
    return deck_point(plate, on_border.x, on_border.y)


def skirt_seam(side: Side, fall: Fall, onward: list[Vector], tip: bool = False) -> None:
    """A seam from the floor up a skirt face along fall, over the fold and on through the deck points onward, with
    a bolt each side of it near the foot and near the fold. tip: its end stops on another line."""
    side.over_folds(fall.to_floor()[::-1] + [fall.at(0.0)] + onward, tip=tip)
    flanks = (fall.beside(-BOLT_INSET), fall.beside(BOLT_INSET))
    # the foot pair moves up the face together until both heads lie flat; where one side
    # never clears (the rear block's short side), only the other side gets its foot bolt
    rises = [FOLD + BOLT_INSET + 0.03 * k for k in range(6)]
    rise = next((r for r in rises if all(side.fits(f.above(r)) for f in flanks)), rises[0])
    for f in flanks:
        if side.fits(f.above(rise)):
            side.bolt(f.above(rise))
        side.bolt(f.at(FOLD + BOLT_INSET))


def bracket(side: Side, returns: tuple[Fall, Fall], rise: float) -> None:
    """A three-sided panel on a skirt face, open to the floor: a long side rise metres above the face's bottom
    edge, and a return from each of its ends down to the floor. Its corners are sharp."""
    first, last = returns
    side.over_folds(first.to_floor()[::-1] + [first.above(rise), last.above(rise)] + last.to_floor())


def prow_decals(side: Side, plate: Plate, channel_r: float) -> list[Vector]:
    """One side of the prow, after the owner's red lines: the neck's seam straight across the skirt and on inside
    the border, where it turns for the channel; a seam straight across the skirt behind the nose's corner bevel
    and one straight ahead down the nose's skirt, each ending on a corner of the border; the strip panel's line
    from the border in and back to the channel; the recess against the border; the skirt's bracket with a small
    recess under each end of its long side. Returns that side's half of the border line, neck to nose (left side
    coordinates)."""
    flank, nose = skirt_of(plate, 1), skirt_of(plate, plate.n - 1)
    nrm = deck_normal(plate, plate.top[0].y)
    ahead = -flank.along
    edge = flank.origin + flank.inward() * BORDER_INSET

    def border(y: float) -> Vector:
        """The border line's point at y, beside the flank's fold."""
        return deck_point(plate, edge.x + flank.along.x / flank.along.y * (y - edge.y), y)

    def rim(x: float) -> Vector:
        """The point of the channel's rim ahead of the cone, this far from the centre line."""
        return Vector((x, AXIS_Y - math.sqrt(channel_r ** 2 - x ** 2), BASE_TOP))

    def across(y: float) -> Fall:
        """The line down the flank's skirt at y, straight across the plate seen from above."""
        return flank.fall_heading((y - flank.origin.y) / flank.along.y, ACROSS)

    # neck: straight across the skirt and the border, then a turn for the channel's rim
    joint = border(plate.y_neck - NECK_SEAM)
    turn = deck_point(plate, joint.x - NECK_PAST, joint.y)
    back = (rim(NECK_RIM) - turn).normalized()
    skirt_seam(side, across(joint.y), [turn, rim(NECK_RIM) - back * RIM_GAP])
    for sideways in (-BOLT_INSET, BOLT_INSET):
        spot = rim(NECK_RIM) - back * 0.07 + back.cross(UP) * sideways
        side.bolt(Vector((spot.x, spot.y, BASE_TOP)))
    side.bolt(joint + ahead * BOLT_INSET + flank.inward() * BOLT_INSET)
    # corner bevel: the flank's seam ends on the border's corner, the border cuts its corner parallel to the
    # bevel from there, and the nose's seam comes straight up to the corner that cut ends on
    cut_rear = border(plate.top[1].y + FLANK_CUT_SEAM)
    nose_line = deck_point(plate, 0.0, plate.top[0].y + BORDER_INSET)
    cut_front = deck_point(plate, *meet(cut_rear, plate.top[1] - plate.top[0], nose_line, ACROSS))
    skirt_seam(side, across(cut_rear.y), [cut_rear], tip=True)
    skirt_seam(side, nose.fall_heading(cut_front.x - nose.origin.x, Vector((0, 1, 0))), [cut_front], tip=True)
    side.bolt(cut_rear + Vector((-BOLT_INSET, 0.03, 0)))
    side.bolt(cut_front + Vector((-0.03, BOLT_INSET, 0)))
    # strip panel: one line from the border in, then straight back to the channel
    leave = border(joint.y - STRIP_LEN)
    inner = deck_point(plate, STRIP_X, leave.y + STRIP_SLANT)
    side.over_folds([rim(STRIP_X) - Vector((0, RIM_GAP, 0)), inner, leave], tip=True)
    side.bolt(inner + Vector((BOLT_INSET, BOLT_INSET, 0)))
    # skirt: a bracket with a recess hanging from each end of its long side
    returns = (flank.fall_through(BRACKET_U[0], BRACKET_RISE, -SPLAY),
               flank.fall_through(BRACKET_U[1], BRACKET_RISE, SPLAY))
    bracket(side, returns, BRACKET_RISE)
    first, last = (fall.above(BRACKET_RISE) for fall in returns)
    run = (last - first).normalized()
    length, gap = BRACKET_RECESS
    side.recess(first + run * gap, first + run * (gap + length), flank.down, flank.nrm)
    side.recess(last - run * (gap + length), last - run * gap, flank.down, flank.nrm)
    seam_recess(side, joint + ahead * PROW_RECESS_AT, ahead, flank.inward(), PROW_RECESS, nrm)
    return [joint, cut_rear, cut_front, deck_point(plate, 0.0, cut_front.y)]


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
    foot of the tail's skirt."""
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
    foot_recess(Side(dec, tree, 1), skirt_of(plate, plate.n // 2 - 1))


def both_halves(left: list[Vector]) -> list[Vector]:
    """A line drawn on the gun's left up to the centre line, carried on across its mirror image; the point on
    the centre line itself is dropped, since the line runs straight through it."""
    return left[:-1] + [Vector((-p.x, p.y, p.z)) for p in reversed(left[:-1])]


def plate_decals(plate: Plate, plate_ob, dec: Decals, foot) -> None:
    """The footplate's lines, recesses, bolts and slots after the owner's drawings (2026-12-12): a border line on
    the prow and one on the rear block, each with dark trapezoid recesses against its inner side; seams across
    the skirt at the neck and beside each corner face, with bolts beside them; a strip panel each side of the
    prow; a hatch; a bracket on each long skirt face and a recess at the foot of the nose's, the tail's and
    the diagonal faces' (the nose's fits between its two seams, RECESS_MARGIN clear of each: the owner's blue
    mark there is that size); a line round each side pad. One line weight, sharp corners, and every line ends
    on an edge or on another line."""
    bpy.context.view_layer.update()
    tree = BVHTree.FromObject(plate_ob, bpy.context.evaluated_depsgraph_get())
    halves = {}
    for sign in (1, -1):
        side = Side(dec, tree, sign)
        halves[sign] = (prow_decals(side, plate, foot.front), rear_decals(side, plate, foot.rear))
        diagonal_decals(side, plate, SHOULDER, pad_first=False)
        diagonal_decals(side, plate, REAR_DIAGONAL, pad_first=True)
        pad_decals(side, plate)
    centre_decals(dec, tree, plate, foot)
    prow, rear = halves[1]
    whole = Side(dec, tree, 1)
    nose_y, tail_y = prow[-1].y, rear[-1].y
    nose_nrm = deck_normal(plate, nose_y)
    dec.seam(both_halves(prow), nose_nrm, tips=(True, True))    # each end stops on a neck seam
    seam_recess(whole, deck_point(plate, 0.0, nose_y), ACROSS, Vector((0, 1, 0)), PROW_RECESS, nose_nrm)
    foot_recess(whole, skirt_of(plate, plate.n - 1), min(RECESS_LENGTH, 2 * (prow[-2].x - RECESS_MARGIN)))
    dec.seam(both_halves(rear), UP)
    seam_recess(whole, Vector((0.0, tail_y, BASE_TOP)), ACROSS, Vector((0, -1, 0)), RECESS_LENGTH, UP)


def build_plate(col, parent, foot):
    plate = Plate()
    plate_ob = build_plate_mesh(plate, col, parent)
    dec = Decals()
    build_pockets(plate, plate_ob, foot, col, parent)
    plate_decals(plate, plate_ob, dec, foot)
    dec.finish("Plate_", col, parent)
    return plate
