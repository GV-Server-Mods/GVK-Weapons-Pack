"""The Apollo's footplate: outline, an upright band all round its foot, the sloping skirt above it (hard folds,
every face at 45 degrees, a small bevel across
each of the nose's corners and each of the rear block's, about 45 degrees off the edges it joins, on the
deck's edge as on the foot's) as geometry, and its dark faces: the eight-sided ring on the deck round the cone
sunk 2 cm into it; the four corners, the nose's and the tail's faces between them, six trapezoid panels and the
prow's two brackets standing 4 cm proud of it (the owner's red marks, footplate-markup-13-2026-12-13.png and
footplate-markup-14-2026-12-13.png: "the entire front and back edges of the footplate are the raised verydark
panel"; the deck strips that drawing also marked were built and turned down, 2026-12-13); its panel lines, dark
trapezoid recesses, bolts, vents, slots and stencil as decals, laid out after
the owner's drawings (docs/design/apollo-turret/refs/footplate-mockup-2026-12-12.png and
footplate-markup-2-2026-12-12.png, not to scale; the prow's lines after the red lines the owner drew over a
straight-down view, footplate-markup-6-2026-12-12.png). The lines keep Keen's habits as
the se-dev-blender skill measured them (keen-style/panel-lines-bolts): one line weight, long strokes, every end
on an edge or on another line.

Deck positions are plan coordinates: metres ahead of the turning axis (toward the muzzle) and metres toward the
gun's left. Everything is laid out on the gun's left and mirrored.
"""
import itertools
import math
from dataclasses import dataclass
import bpy
import bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import convex_hull_2d
from common import (AXIS_Y, BASE_TOP, FOOTPRINT, PORTS, SUBTYPE_ID, Z_BOTTOM, add_prism, apply_box_uv, finalize,
                    offset_poly_var, unique, wide)
from decals import (BOLT, CODE_MXS, CODE_SERIAL, CORNER_CUT, DARK_DETAILS, DETAILS, DL, LINE_RECESS, LONG_RECESS,
                    PILL_SLOT, SEAM_W, SEAMS, SIGNS, WHOLE_RECESS, Decals, Hole, RecessPiece, faceted, line_width)

UP = Vector((0, 0, 1))
DOWN = Vector((0, 0, -1))
ACROSS = Vector((1, 0, 0))

# Outline (half-width on the gun's left, y), nose to rear; mirrored for the right side. The nose's corner bevel
# (the first edge) stays about 45 degrees off the nose's edge: a bevel turned to 22 degrees, to face mostly
# forward, was built at the owner's request and put back at the owner's request the same day (2026-12-12;
# renders h6_*).
# The four inside corners (where the prow and the rear block join the wide middle) stand 1.52 m out, the front
# ones 0.19 m and the rear ones 0.10 m farther than before, and the rear block narrows 7 cm a side toward the
# tail: the owner's outline drawing, "move these corners outward a little to give the center of the turret base a
# wider look without changing the outermost dimensions" (2026-12-12, refs/footplate-markup-3-2026-12-12.png).
# The wide middle is the same ahead of the turning axis (y 2.50) as behind it: side flats 0.79 m each way, inside
# corners 1.95 m each way. The axis is the centre of a block cell (3 x 5 cells, origin at the block's centre), and
# the first conveyor port lies straight under it.
# Each side flat ends 0.15 m nearer its middle than it did, so the diagonal faces turn 3.6 degrees and the six
# faces round the cone are about one length along the deck (1.35 m the flats, 1.32 m the diagonals; they were
# 1.62 m and 1.19 m): the owner, "adjust the angle of the faces to make the green faces a little longer and the
# red faces a little shorter, without changing the outermost width of the model", the diagonals circled green
# and a side flat red (2026-12-12).
# These points are the slope's line OUTLINE_RISE above the floor, where the slope ended on an upright lip at first,
# as drawn; common.FOOTPRINT widens them about the axis.
PLATE_LEFT = [wide(x, y) for x, y in ((0.66, -2.54), (0.93, -2.29), (1.52, 0.55), (2.23, 1.71), (2.23, 3.29),
                                      (1.52, 4.45), (1.35, 5.10), (1.05, 5.40))]
# The plate is 0.48 m thick, 20% more than the 0.40 m it began with (the owner, 2026-12-12), and the prow's
# thinning grew by the same fifth.
OUTLINE_RISE = 0.072        # the first lip's height. The owner had it taken off ("why is there a small vertical edge
                            # around the entire perimeter? can we get rid of that so the angled faces all the way
                            # around the foot plate go all the way to the bottom edge", 2026-12-12) and put back
                            # taller as the band; the deck stayed where it was both times
# An upright band all round the foot, under the slope: the owner, "I want to add that vertical edge all the way
# around the foot again. Lets make it so the top of that vertical edge is just above all of the number 36 decals
# around the perimeter so they all sit on a vertical face. They grey panels should protrude out the same distance on
# that vertical face too" (2026-12-13). The slope ends on the band's top, so the foot stands BAND_H - OUTLINE_RISE in
# from the drawn outline.
BAND_H = 0.125              # the tallest #36 round the foot (the tail's, 93 mm deep from EDGE_GAP up) clears the
                            # 12 mm round on the band's top fold by 6 mm
BAND_TOP = Z_BOTTOM + BAND_H
# Slope width seen from above, from the band's top to the plate's full height, the same on every edge: every face
# slopes 45 degrees and every corner edge halves its corner (the owner found faces of differing slope made the
# "corners angling in different directions", and rejected the wide pads that flatter corner bevels came out as,
# 2026-12-12).
SKIRT = BASE_TOP - BAND_TOP
NECK = 2                    # outline index where the prow starts; ahead of it the deck slopes down
PROW_SLOPE = 0.0462 / FOOTPRINT    # the plate thins from 0.48 m at the neck to 0.36 m at the nose, 3.1 m ahead
PLATE_BEVEL = 0.012         # a bevel on every fold, 12 mm back from the fold on each face (22 mm across on a 45
                            # degree fold; the owner kept it over a 9 mm one, 2026-12-12), rounded in ROUND_SEGS
                            # facets; on the band's top and bottom edges too.
PLATE_BEVEL_ANGLE = 10.0    # folds sharper than this get the bevel: every fold of the skirt and the band, 12 to 45
                            # degrees; only the prow's 2.6 degree fold in the deck is left, shaded smooth. The skirt's
                            # valleys at the four inside corners (12 and 14 degrees) and the band's inside corners (17
                            # and 20) were left hard, and a hard crease ran on soft through the rounds at its ends
                            # (shading_check, once the band came)
ROUND_SEGS = 3              # the folds' and pads' bevels are rounds of this many facets (Keen rounds bevels over
                            # about 20 mm with 3, keen_check; the owner picked it from h43_preview_rounds.png)
SIDE_FLAT, SHOULDER, REAR_DIAGONAL, BLOCK_SIDE = 3, 2, 4, 5     # left outline edges
NOSE_CORNER, TAIL_CORNER = 0, 6     # the corner bevels' faces, left outline edges
DARK_METAL = "PaintedMetal_VeryDark"
# The plate's four corners (two at the nose, two at the tail) are dark: the owner, "I want the 4 main footplate
# corners to be dark metal", boxed as marks 1 to 4 on a straight-down view (2026-12-12,
# refs/footplate-markup-7-2026-12-12.png). The dark covers everything inside the seams round the corner (the
# bevel's face, the skirt each side of it as far as the seam down that face, and the deck out to the border
# line's cut corner): "i want the dark to go to those seams that encompass the corners, not only on that single
# face" (the owner, on a preview with only the bevel's face dark).
# A dark trapezoid panel on each of the six skirt faces round the cone (the two side flats and the four diagonal
# faces, marks 5 to 10 on that view), built one way: the owner, "I want the 6 angled sides to have a trapezoid
# panel on them that is filled in with dark metal, it should be the same style on all 6 faces", and of each face
# "a trapezoidal shape inside this face that is dark metal, not the ENTIRE face". The panel is a line up each leg
# from the floor and along the top, the legs leaning apart toward the floor at SPLAY (the outline the side flats
# had from the start) and running straight down the band, and everything inside the line is dark, the face down to
# the slope's foot and the band under it. Build h18
# had a sunk pad inside the line, with a lighter step along its foot and two slots; the owner: "these faces look
# stupid af", "The entire trapezoid should be dark grey". A diagonal face is shorter and one of its ends draws in
# toward the floor, so its panel is narrower: 0.72 m between the line's top corners against the side flat's 0.97 m.
# Each panel has a #36 recess at its foot, its wide edge along the plate's bottom edge: the owner, "I want a #36
# decal on the bottom of those 6 dark trapezoids too" (2026-12-12). All six are one size, the one that keeps
# RECESS_MARGIN clear of each leg on the narrowest panel (0.83 m), as the owner had the prow's three made one
# size, the smallest's.
PANEL_FACES = (SHOULDER, SIDE_FLAT, REAR_DIAGONAL)
PANEL_FOOT_END = 0.148      # each leg meets the slope's foot this far in from the face's bottom corner
PANEL_LINE_DROP = 0.19      # the line's top side, below the face's top fold. It was 0.075 until the owner drew the
                            # panels shorter in green on the h26 straight-down view: "shorten the 6 side face
                            # trapezoids to the mark up in green" (2026-12-12, refs/footplate-markup-9-2026-12-12.png;
                            # the three drawn measure 0.18 to 0.21 m)
CHANNEL_DEPTH = 0.02
PORT_BELOW = 0.05            # the port pocket's cutter reaches this far under the plate's bottom
# The dark ring: the deck round the cone is dark metal inside an eight-sided line. The owner drew it in red and
# dark grey on the same view, in place of the round rim of the channel that showed round the cone's foot: "adjust
# the seams and grey ring below the pedestal to match the red and dark grey markups", "not precisely to scale".
# Six of its sides run along the folds of the six faces round the cone; the other two run straight across the
# deck ahead of the cone and behind it, as far from the turning axis as the two beside the side flats (the
# drawing's four are 1.76 to 1.77 m from it).
RING_INSET = 0.06           # the ring's line, in from each of those six folds (drawn 0.06 to 0.07 m in)
# The dark ring under the cone is sunk into the plate: the owner, "Can we make all of the dark metal panels and
# corners 3D recessed by like a 1cm?", and on the 1 cm preview "make it 2cm instead, can cut he seam decal at the
# center right on the edge of the recess" (2026-12-12). The recess's wall stands on the centre of the line round
# it, and the half of the line that would hang over the recess is cut off (decals.Hole). The plate's own mesh is
# all one colour: the dark metal is what the cutters leave and the pads add (their faces' material).
SUNK = 0.02
SUNK_REACH = 0.03           # a recess's cutter reaches this far past an edge with no wall (a fold shared with another
                            # dark face, the plate's bottom edge) and this far above the face
MOUTH_BAND = 0.75 * SUNK    # a decal within this height of a recess's mouth lies on the surface round it (a line
                            # crossing a fold's chamfer dips 9 mm under the face beside it); a recess's floor or a
                            # pad's top, and the decals on it, lie farther off
FLOOR_LINE_GAP = 0.03       # the line round the ring's floor, out from the toothed ring (FOOT_RING_R): the owner, "I
                            # still want a circle decal ring inside the recessed grey area just outside of the azimuth
                            # gear ring" (2026-12-12)
FLOOR_LINE_SEGS = 128
# The six panels and the four corners stand proud of the plate instead, on the same outlines (each corner's four
# faces one pad), their sides on the centre of the line round them: the owner, "I kinda want to experiment with a
# version that has those 2cm faces actually raised 4cm above the surface rather than sunk down", "I didn't want the
# area underneath the cone pedestal raised too, I want that to stay recessed", and on the result (h30), "yeah I
# like that more" (2026-12-12). Every edge of a pad is chamfered, its folds and its foot on the floor too: "The
# raised dark metal pads need larger chamfers though all around, plus the outer corners are missing chamfers
# entirely" (h30 had 8 mm, on the sides' top edges only).
RAISE = 0.04
PAD_CHAMFER = 0.016         # back from each of a pad's edges, on both faces
PAD_EDGE_GAP = PAD_CHAMFER + 0.003      # a decal against a pad's foot starts this far up its face
WHOLE_AIR = 0.018           # a whole #36 on a bracket keeps this clear of the pad's rounded edge, as the six pads'
                            # centred ones do (h96)
PAD_SLIT = 0.001            # between two pads that meet at a seam: pads whose walls touch broke the booleans
# An oval vent (Atlas3 #15, the black pill slot, at its own proportions) inside each top corner of the six panels,
# at 45 degrees to the panel's top line and pointing at the corner: the owner's cyan marks, "I want to add the oval
# vent decals where these cyan marks are located. They should be at 45 degree angles on the face" (2026-12-12,
# refs/footplate-markup-11-2026-12-12.png)
VENT_LENGTH = 0.12
VENT_INSET = 0.10           # a vent's centre, in from the panel's top line and from its leg
BORDER_INSET = 0.085        # deck border line from the deck's sharp edge: 44 mm in from where its bevel starts
BOLT_INSET = BOLT / 2 + SEAM_W / 2 + 0.0195   # a bolt's centre from the lines beside it: 19.5 mm clear of a SEAM_W
                            # line, as 0.05 was of the 16 mm line (0.0605 on the classic seam)
SEAT_REACH = 0.06           # a bolt is seated on the plate as built from this far above the plain surface (past a
                            # pad's top)
STENCIL = 0.03              # stencil height (Keen: 20 to 35 mm)
# Markings (the owner, 2026-12-13, shown a sheet of candidates, h34_decal_candidates.png: "idk. definitely
# not 4, 14, 17, or 18"). Keen's sizes: skill se-dev-blender keen-style/signs.md
AXIS_MARK = (0.10, 0.13)    # a white triangle each side of the ring on the centre line, pointing to the gun's
                            # front (shroud.axis_arrow): its base across, and its centre out from the ring's line
PANEL_CODE = 0.028          # a white stencil code's height on a dark side panel, just under its top line
FOLD = 0.045                # a bolt on a skirt face keeps this far from a fold
FOOT_RISES = [FOLD + BOLT_INSET + 0.03 * k for k in range(6)]   # a bolt near the slope's foot: the first of these
                            # heights up the face from the band's top where its head lies flat
UNDERSIDE = -0.3            # a surface normal this far down (z) faces the floor (the bottom edge's chamfer, the
                            # underside): no decal there, or it would hang below the block
EDGE_GAP = 0.014            # a decal against the bottom edge starts where that edge's round ends, 12 mm up the band
SAME_FACE = 0.9995          # two surface normals this alike (dot) are one flat face
ON_FOLD = 1e-5              # a point of a line this near a fold of an edge's round lies on it
END_REACH = 0.06            # a line's points this near a seam straight across the plate that it ends on keep their
                            # place along the plate when wrapped onto a side, so its end meets that seam as on the top
ROUND_REACH = 0.04          # a round is measured across from this far each side of its sharp edge, clear of it
FLOOR_RUN = 0.06            # a line's run to the floor is laid flat from this far up the skirt from the bottom edge
FLOOR_END = PLATE_BEVEL / 2  # and ends this far above the floor, on the built floor bevel's first facet: ended at the
                            # floor, its last piece's middle lay on the next fold and the drape left it flat (h67)
FLAT_MARGIN = 0.005         # and only where the surface is flat this far past each side of the line
# Dark trapezoid recesses (Atlas3 #36 in the darker metal), each with its wide edge against a seam or along the
# plate's bottom edge. The owner circled where h8 had a seam drawn round a trapezoid or a long oval vent instead:
# "all of these circled decals are supposed to be the dark metal trapezoid recess decal, butted up against the
# edge or seam" (2026-12-12, refs/footplate-markup-4-2026-12-12.png). Each is the piece at its own proportions,
# unstretched, less the wall on its wide side (decals.py, LONG_RECESS).
RECESS_LENGTH = 1.00        # a recess's wide edge (93 mm deep, about 1 px per mm), smaller only where this has no
                            # room: the owner, "only scale them if needed" (2026-12-12)
RECESS_MARGIN = 0.12        # a recess scaled to fit keeps this clear of the line's corner at each end
FLAT_FIT = 0.0004           # a decal corner this near the surface counts as lying on it
SPLAY = 0.36               # a bracket's two returns spread apart toward the floor, this far along the face per
                            # metre down it (20 degrees): every bracket in the owner's markup is this trapezoid
# The prow's lines are measured off the red lines the owner drew over the h14 straight-down view ("redraw the
# seams according to my redlines (not exactly to scale but very close to what I want)", 2026-12-12,
# refs/footplate-markup-6-2026-12-12.png; the two sides of the drawing agree to about a centimetre). Its three
# seams up the skirt run straight across the plate or straight ahead, seen from above, where they used to run
# parallel to the faces' end edges.
NECK_SEAM = 0.32 * FOOTPRINT       # the neck's seam, ahead of the deck's fold at the neck; over the shroud (shroud.py)
CUT_SEAM = 0.12 * FOOTPRINT        # the seam on the prow's long side, behind the end of the nose's corner bevel. The
                            # border cuts its corner parallel to the bevel from this seam's end, and the nose's
                            # seam stands where that cut meets the border's nose side. The rear block's corners
                            # are laid out the same way, the block's side for the prow's and the tail for the
                            # nose: the owner, "do the same style on the tail of the footplate" (2026-12-12)
BRACKET_U = (0.47 * FOOTPRINT, 2.19 * FOOTPRINT)      # the skirt bracket's corners, along the face's top fold
BRACKET_RISE = 0.15         # its long side above the slope's foot
BRACKET_RECESS = (0.38, 0.045)      # the recess under each end of its long side: length, gap from the corner
                            # (the owner's blue marks: 0.34 to 0.42 m long, drawn in place of one 0.60 m recess).
                            # They hang from the long side: h48 moved them down onto the band and the owner had them
                            # put back, "those were not on the bottom before, put them back!" (2026-12-13)


@dataclass
class Stretch:
    """The part of a line that lies on one flat piece of surface: its points, that piece's normal, and the
    direction of the fold it crosses at its start and at its end (None where the line itself ends)."""
    points: list[Vector]
    nrm: Vector
    folds: list


@dataclass
class DarkFace:
    """A flat dark face of the plate, sunk into it (the ring) or standing proud of it (the panels and corners): its
    corners (counter-clockwise seen from outside), and whether each edge (from a corner to the next) is the centre
    of a line, where the recess or the pad has a wall."""
    points: list[Vector]
    walled: list[bool]
    upright: bool = False   # raised, its walls stand upright, not square to it: a corner's seam runs up the skirt and
                            # on over the deck in one upright plane, so one wall stands on both halves
    seam_heading: Vector | None = None  # on the band under a corner's seam: the seam's level direction, so the wall
                                        # on its plumb edge stands in the seam's upright plane too
    slits: tuple[int, ...] = ()     # walled edges standing PAD_SLIT in from another pad's wall (between_seams)

    def mirrored(self) -> "DarkFace":
        """The same face on the gun's other side."""
        count = len(self.points)
        walled = [self.walled[(count - 2 - k) % count] for k in range(count)]
        heading = None if self.seam_heading is None else flipped(self.seam_heading, -1)
        slits = tuple(sorted((count - 2 - k) % count for k in self.slits))
        return DarkFace([flipped(p, -1) for p in reversed(self.points)], walled, self.upright, heading, slits)

    def normal(self) -> Vector:
        pts = self.points
        return sum((a.cross(b) for a, b in zip(pts, pts[1:] + pts[:1])), Vector()).normalized()

    def top(self, height: float) -> "HalfSpace":
        """Under the face's plane lifted height."""
        nrm = self.normal()
        return HalfSpace(nrm, nrm.dot(self.points[0]) + height)

    def walls(self) -> list["HalfSpace"]:
        """Inside the wall on each walled edge."""
        nrm = self.normal()
        centre = sum(self.points, Vector()) / len(self.points)
        out = []
        for a, b, walled in zip(self.points, self.points[1:] + self.points[:1], self.walled):
            if not walled:
                continue
            if self.seam_heading is not None:
                away = self.seam_heading.cross(UP).normalized()
            else:
                away = (b - a).cross(UP if self.upright else nrm).normalized()
            if away.dot(centre - a) > 0:
                away = -away
            out.append(HalfSpace(away, away.dot(a)))
        return out

    def on_floor(self) -> bool:
        """Does an edge of the face lie on the floor (the plate's bottom edge)?"""
        low = [abs(p.z - Z_BOTTOM) < 1e-6 for p in self.points]
        return any(a and b for a, b in zip(low, low[1:] + low[:1]))

    def shares_fold(self, other: "DarkFace") -> bool:
        keys = {tuple(round(c, 5) for c in p) for p in self.points}
        return sum(tuple(round(c, 5) for c in p) in keys for p in other.points) >= 2

    def mouth(self) -> tuple[list[Vector], Vector]:
        """Where the face's recess opens on the surface, and the surface's normal: the face itself, drawn out by
        SUNK_REACH past each edge with no wall, and by PAD_SLIT over each slit to the next pad's wall: the line under
        the slit is cut off there with the rest of it (a 1 mm strip of it in the slit, buried between the pads' walls,
        stopped the export's decal snap, h85)."""
        origin = self.points[0]
        nrm = self.normal()
        u = (self.points[1] - origin).normalized()
        v = nrm.cross(u)
        flat = [((p - origin).dot(u), (p - origin).dot(v)) for p in self.points]
        insets = [-PAD_SLIT if k in self.slits else 0.0 if walled else -SUNK_REACH
                  for k, walled in enumerate(self.walled)]
        outline = [origin + u * x + v * y for x, y in offset_poly_var(flat, insets)]
        # every dark face looks up and out (one on the band straight out), and decals.Hole cuts a line off only at a
        # convex mouth
        if nrm.z < -1e-6 or not convex(outline, nrm):
            raise ValueError("a dark face must be convex and wound counter-clockwise seen from outside")
        return outline, nrm


def convex(outline: list[Vector], nrm: Vector) -> bool:
    """Does a flat outline, counter-clockwise seen from nrm, turn left at every corner?"""
    corners = zip(outline, outline[1:] + outline[:1], outline[2:] + outline[:2])
    return all((b - a).cross(c - b).dot(nrm) > -1e-9 for a, b, c in corners)


SOLID_TOLERANCE = 1e-5      # m: a point this near a half-space's plane counts as on it (mathutils works in floats)


@dataclass(frozen=True)
class HalfSpace:
    """The points p with n . p <= d (n of unit length)."""
    n: Vector
    d: float

    def rounded(self, other: "HalfSpace", cut: float) -> list["HalfSpace"]:
        """The half-spaces that round the edge where this plane meets other's with ROUND_SEGS facets, cut back
        along both planes: each facet is a chord of the arc tangent to both planes there."""
        turn = math.acos(max(-1.0, min(1.0, self.n.dot(other.n))))
        if turn < 1e-4:
            return []
        radius = cut / math.tan(turn / 2)
        facets = []
        for k in range(ROUND_SEGS):
            f = (k + 0.5) / ROUND_SEGS
            a, b = (math.sin(w * turn) / math.sin(turn) for w in (1 - f, f))
            facets.append(HalfSpace(self.n * a + other.n * b, a * (self.d - radius) + b * (other.d - radius)
                                    + radius * math.cos(turn / (2 * ROUND_SEGS))))
        return facets


def add_convex(bm: bmesh.types.BMesh, bounds: list[HalfSpace]) -> None:
    """The convex solid where all the half-spaces meet, added to bm as a closed mesh, outward, its flat faces
    whole."""
    points = []
    for a, b, c in itertools.combinations(bounds, 3):
        rows = Matrix([a.n, b.n, c.n])
        if abs(rows.determinant()) < 1e-9:
            continue
        p = rows.inverted() @ Vector((a.d, b.d, c.d))
        if all(h.n.dot(p) <= h.d + SOLID_TOLERANCE for h in bounds):
            points.append(p)
    verts = [bm.verts.new(p) for p in points]
    bmesh.ops.remove_doubles(bm, verts=verts, dist=SOLID_TOLERANCE)
    hull = bmesh.ops.convex_hull(bm, input=[v for v in verts if v.is_valid])
    spare = unique(g for g in hull["geom_interior"] + hull["geom_unused"] if isinstance(g, bmesh.types.BMVert))
    bmesh.ops.delete(bm, geom=spare, context='VERTS')
    faces = [g for g in hull["geom"] if isinstance(g, bmesh.types.BMFace) and g.is_valid]
    edges = unique(e for f in faces for e in f.edges)
    edge_verts = unique(v for e in edges for v in e.verts)
    merged = bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(0.1), verts=edge_verts, edges=edges)
    bmesh.ops.recalc_face_normals(bm, faces=merged["region"])


@dataclass
class Footprint:
    """What stands on the deck: how far it reaches from the turning axis, the outline of the dark channel sunk
    into the deck round its foot (2D points, counter-clockwise; empty for none: version B's cone turns over the
    dark ring's own recess), and the radius of a line round the turning axis on the ring's sunk floor (0 for
    none)."""
    front: float
    rear: float
    channel: list
    floor_line: float = 0.0


def plate_outline():
    right = [(-x, y) for x, y in reversed(PLATE_LEFT)]
    return PLATE_LEFT + right          # counter-clockwise seen from above


class Plate:
    """The plate's edge loops, skirt faces and deck surface."""

    def __init__(self):
        drawn = plate_outline()
        self.n = len(drawn)
        self.outline = offset_poly_var(drawn, [BAND_H - OUTLINE_RISE] * self.n)    # the band's, seen from above
        insets = [SKIRT] * self.n
        self.base = [Vector((x, y, Z_BOTTOM)) for x, y in self.outline]       # the band's foot, on the floor
        self.foot = [Vector((x, y, BAND_TOP)) for x, y in self.outline]       # the slope's foot, on the band's top
        self.slope = PROW_SLOPE
        self.y_neck = offset_poly_var(self.outline, insets)[NECK][1]
        # the rear block's deck slopes down from where its sides begin, so the tail's edge stands as high as the
        # nose's (the owner: "shrink the back height down so the top of those feet at the front and rear are the same
        # height", 2026-12-15); its skirts keep their slope, so the footprint stays where it is
        self.tail_slope, self.y_tail = 0.0, 0.0
        level = [self.deck_corner(i, insets) for i in range(self.n)]
        self.y_tail = level[self.n // 2 - 3].y
        self.tail_slope = self.tail_slope_to(level[0].z, insets)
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
        planes = [self.skirt_plane((i - 1) % self.n, insets[i - 1]), self.skirt_plane(i, insets[i]),
                  self.deck_plane(i)]
        rows = Matrix([p[0] for p in planes])
        return rows.inverted() @ Vector([p[1] for p in planes])

    def deck_plane(self, i):
        """(normal, offset) of the deck at outline corner i: the prow's slope up to the neck, the tail's slope from
        where the rear block's sides begin, else level."""
        if i < NECK or i > self.n - 1 - NECK:
            return Vector((0.0, -self.slope, 1.0)), BASE_TOP - self.slope * self.y_neck
        if self.n // 2 - 2 <= i <= self.n // 2 + 1:
            return Vector((0.0, self.tail_slope, 1.0)), BASE_TOP + self.tail_slope * self.y_tail
        return UP, BASE_TOP

    def tail_slope_to(self, z, insets):
        """The tail's slope that brings the tail's edge, along its skirt planes, down to height z."""
        i = self.n // 2 - 1
        planes = [self.skirt_plane(i - 1, insets[i - 1]), self.skirt_plane(i, insets[i]), (UP, z)]
        corner = Matrix([p[0] for p in planes]).inverted() @ Vector([p[1] for p in planes])
        return (BASE_TOP - z) / (corner.y - self.y_tail)

    def deck_z(self, y):
        return BASE_TOP - self.slope * max(self.y_neck - y, 0.0) - self.tail_slope * max(y - self.y_tail, 0.0)

    def at(self, ahead, left):
        y = AXIS_Y - ahead
        return Vector((left, y, self.deck_z(y)))

    def nrm(self, ahead):
        if ahead > self.neck:
            return Vector((0, -self.slope, 1)).normalized()
        if AXIS_Y - ahead > self.y_tail:
            return Vector((0, self.tail_slope, 1)).normalized()
        return UP

    def mirror_edge(self, edge):
        return self.n - 2 - edge


def build_plate_mesh(plate: Plate, col, parent):
    """The plate as one closed mesh in its own colour: a face per skirt face and per band face under it, the floor,
    the prow's deck and the main deck in two convex pieces (the wide middle, the rear block). Its dark faces are cut
    into it or added to it afterwards (build_recesses, build_pads), so no edge of this mesh lies under a recess's or a
    pad's wall."""
    n = plate.n
    bm = bmesh.new()
    base = [bm.verts.new(p) for p in plate.base]
    foot = [bm.verts.new(p) for p in plate.foot]
    top = [bm.verts.new(p) for p in plate.top]
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new([base[i], base[j], foot[j], foot[i]])
        bm.faces.new([foot[i], foot[j], top[j], top[i]])
    bm.faces.new(base[::-1])
    left_neck, right_neck = NECK, n - 1 - NECK
    left_block, right_block = n // 2 - 3, n // 2 + 2        # where the rear block's sides leave the wide middle
    bm.faces.new(top[right_neck:] + top[:left_neck + 1])
    bm.faces.new(top[left_neck:left_block + 1] + top[right_block:right_neck + 1])
    bm.faces.new(top[left_block:right_block + 1])
    # no rounded corners in plan and no wider bevels: the owner found them too soft (2026-12-12); the folds' bevels
    # keep their size as 3-facet rounds (the owner's pick, 2026-12-13)
    plate_ob = finalize(bm, "Base_Plate", col, ["PaintedMetal_Colorable", DARK_METAL], parent, bevel=PLATE_BEVEL,
                        smooth_deg=PLATE_BEVEL_ANGLE, bevel_angle=PLATE_BEVEL_ANGLE, bevel_segments=ROUND_SEGS)
    return plate_ob


def corner_faces(plate: Plate, corner: "DarkCorner") -> list[DarkFace]:
    """A dark corner's faces: its piece of the deck (three folds, then the two seams and the border line between
    them), the bevel's face and the skirt strip each side of it, out to its seam, and the band under those three.
    A shroud over the deck carries the deck's piece up onto its top (shroud.capped)."""
    first, last = corner.bevel, (corner.bevel + 1) % plate.n
    base, foot, top = plate.base, plate.foot, plate.top
    before, after = corner.before, corner.after
    deck = [before.fold, top[first], top[last], after.fold, after.border, before.border]
    return [DarkFace(deck, [False, False, False, True, True, True], upright=True),
            DarkFace([foot[first], foot[last], top[last], top[first]], [False] * 4, upright=True),
            DarkFace([foot[last], after.foot, after.fold, top[last]], [False, True, False, False], upright=True),
            DarkFace([before.foot, foot[first], top[first], before.fold], [False, False, False, True], upright=True),
            DarkFace([base[first], base[last], foot[last], foot[first]], [False] * 4),
            DarkFace([base[last], after.base, after.foot, foot[last]], [False, True, False, False],
                     seam_heading=after.heading()),
            DarkFace([before.base, base[first], foot[first], before.foot], [False, False, False, True],
                     seam_heading=before.heading())]


def between_seams(start: "SeamEnd", end: "SeamEnd") -> list[DarkFace]:
    """The nose's or the tail's face between its dark corners' seams (start to end along the face), as one pad as
    the corners are: its deck in to the border line, its skirt and its band. Its seams stand PAD_SLIT in from the
    corners' (the face runs straight across the plate)."""
    inward = (end.foot - start.foot).normalized() * PAD_SLIT
    start, end = start.shifted(inward), end.shifted(-inward)
    return [DarkFace([start.fold, end.fold, end.border, start.border], [False, True, True, True], upright=True,
                     slits=(1, 3)),
            DarkFace([start.foot, end.foot, end.fold, start.fold], [False, True, False, True], upright=True,
                     slits=(1, 3)),
            DarkFace([start.base, end.base, end.foot, start.foot], [False, True, False, True],
                     seam_heading=start.heading(), slits=(1, 3))]


def ring_face(plate: Plate) -> DarkFace:
    """The dark ring under the cone, its edges the centre of the line round it, chamfers included."""
    ring = ring_line(plate)
    return DarkFace(ring, [True] * len(ring))


def dark_patches(plate: Plate, borders: "Borders") -> list[list[DarkFace]]:
    """The plate's raised dark faces, in the groups that stand as one pad: each of the six panels and the two
    brackets with its piece of the band (no wall along the slope's foot between them, or along the plate's bottom
    edge), each corner's faces together, and the nose's and the tail's face between their corners."""
    patches = []
    for panel in ring_panels(plate) + [bracket_panel(plate)]:
        outline = panel.outline()
        left = [DarkFace(outline, [False] + [True] * (len(outline) - 1)),
                DarkFace(panel.band(), [False, True, False, True])]
        patches += [left, [face.mirrored() for face in left]]
    nose, tail = dark_corners(plate, borders)
    for left_corner in (nose, tail):
        patches += [corner_faces(plate, left_corner), corner_faces(plate, left_corner.mirrored(plate))]
    patches += [between_seams(nose.before.mirrored(), nose.before), between_seams(tail.after, tail.after.mirrored())]
    return patches


def flipped(v: Vector, sign: int) -> Vector:
    """v on the gun's left as given (sign 1), or mirrored onto its right (sign -1)."""
    return Vector((sign * v.x, v.y, v.z))


def floor_below(p: Vector) -> Vector:
    """The point on the floor straight under p (on the band's foot under a point on its top)."""
    return Vector((p.x, p.y, Z_BOTTOM))


def cut_from_plate(plate_ob, cutter: bmesh.types.BMesh, helper_name: str, modifier: str,
                   operation: str = 'DIFFERENCE', material: int | None = 1, after: str | None = None) -> None:
    """One boolean on the plate (operation 'UNION' adds the cutter to it instead); the cutter stays out of the
    export. What it cuts or adds is on the plate's material index material, dark metal unless given (None: each
    cutter face keeps its own): the cutter's faces are on it, shaded smooth and mapped as the plate's are, and the
    new faces take all three from them;
    finalize's Smooth by Angle, which the booleans go ahead of, then hardens its folds past KEEN_SMOOTH. Flat shaded,
    every edge of the pads' rounds came out hard. The boolean goes right after the bevel, or right after the boolean
    named after (a cut into what another boolean added). No two solids in one cutter may touch or overlap: the
    booleans then left the plate open."""
    for f in cutter.faces:
        if material is not None:
            f.material_index = material
        f.smooth = True
    cutter.normal_update()
    apply_box_uv(cutter)
    me = bpy.data.meshes.new(helper_name)
    cutter.to_mesh(me)
    cutter.free()
    for material in plate_ob.data.materials:
        me.materials.append(material)
    helper = bpy.data.objects.new(helper_name, me)
    bpy.data.scenes[SUBTYPE_ID].collection.objects.link(helper)
    helper.hide_render = True
    helper.display_type = 'WIRE'
    mod = plate_ob.modifiers.new(modifier, 'BOOLEAN')
    mod.operation, mod.solver, mod.object, mod.material_mode = operation, 'EXACT', helper, 'INDEX'
    index = plate_ob.modifiers.find(after) if after else 0
    if index < 0:
        raise KeyError(after)
    plate_ob.modifiers.move(len(plate_ob.modifiers) - 1, index + 1)     # before the weighted normals


def build_channel(plate_ob, foot, col, parent):
    """The dark channel under the pedestal's foot, sunk into the deck."""
    cutter, floor = bmesh.new(), bmesh.new()
    channel = [(x, y, BASE_TOP - CHANNEL_DEPTH) for x, y in foot.channel]
    add_prism(cutter, channel, UP, CHANNEL_DEPTH + 0.05)
    add_prism(floor, channel, UP, 0.006)
    finalize(floor, "Base_PlateChannel", col, DARK_METAL, parent)
    cut_from_plate(plate_ob, cutter, "Helper_ChannelCutter", "ChannelPocket")


def build_port_pocket(plate_ob) -> None:
    """Each of the base's bottom conveyor ports (import_gun) in a pocket of its outline, from under the plate's bottom
    up to the port's top: its walls and roof lie on the port's sides and top, so the cull takes them, and its yellow
    frame and hatch show from below as a vanilla port's do (h77, the owner, of a preview: "Open the plate"; in the
    solid plate two strips of its frame lay level with the plate's bottom and flickered)."""
    cutter = bmesh.new()
    for name in PORTS:
        port = bpy.data.objects[name]
        pts = [port.matrix_world @ v.co for v in port.data.vertices]
        flat = [p.to_2d() for p in pts]
        outline = [(flat[i].x, flat[i].y, Z_BOTTOM - PORT_BELOW) for i in convex_hull_2d(flat)]
        add_prism(cutter, outline, UP, max(p.z for p in pts) - Z_BOTTOM + PORT_BELOW)
    cut_from_plate(plate_ob, cutter, "Helper_PortPocket", "PortPocket")


def build_recesses(plate_ob, faces: list[DarkFace]) -> None:
    """Each face sunk SUNK into the plate by one boolean. A face's slab is its recess's mouth, from SUNK below the
    surface to SUNK_REACH above it."""
    cutter = bmesh.new()
    for outline, nrm in (face.mouth() for face in faces):
        add_prism(cutter, outline, nrm, SUNK + SUNK_REACH, lift=-SUNK)
    cut_from_plate(plate_ob, cutter, "Helper_SunkCutter", "SunkDark")


def pad_bounds(patch: list[DarkFace]) -> list[HalfSpace]:
    """The half-spaces whose meet is the pad over a patch of dark faces: each face's plane lifted RAISE, the walls,
    the floor, and a round PAD_CHAMFER back across every edge of the pad's top: along each wall, along each fold
    between two of the patch's faces and along the pad's foot on the floor."""
    floor = HalfSpace(DOWN, -Z_BOTTOM)
    bounds = [floor]
    tops = [face.top(RAISE) for face in patch]
    for face, top in zip(patch, tops):
        bounds.append(top)
        for wall in face.walls():
            bounds += [wall] + wall.rounded(top, PAD_CHAMFER)
        if face.on_floor():
            bounds += floor.rounded(top, PAD_CHAMFER)
    for (i, a), (j, b) in itertools.combinations(enumerate(patch), 2):
        if a.shares_fold(b):
            bounds += tops[i].rounded(tops[j], PAD_CHAMFER)
    return bounds


def build_pads(plate_ob, patches: list[list[DarkFace]]) -> None:
    """Each patch of dark faces as one pad standing RAISE proud of the plate, down to the floor, joined to the
    plate by one boolean. A pad is convex (the plate is convex under each patch), so it is the meet of half-spaces
    (pad_bounds); it fills the plate under it, which the union swallows. No two pads touch or overlap: where two
    walls met, or two pieces of one pad overlapped, the booleans left the plate open."""
    pads = bmesh.new()
    for patch in patches:
        add_convex(pads, pad_bounds(patch))
    cut_from_plate(plate_ob, pads, "Helper_DarkPads", "RaisedDark", 'UNION')


def recess_holes(faces: list[DarkFace]) -> tuple[Hole, ...]:
    """Each recess's mouth (or each pad's foot), for cutting the plate's lines off at its edge."""
    holes = []
    for face in faces:
        outline, nrm = face.mouth()
        holes.append(Hole(tuple(outline), nrm, MOUTH_BAND, upright=face.upright))
    return tuple(holes)


def surface_tree(plate_ob) -> BVHTree:
    """The plate's surface as it stands, modifiers applied."""
    bpy.context.view_layer.update()
    return BVHTree.FromObject(plate_ob, bpy.context.evaluated_depsgraph_get())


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


def meet3(a: HalfSpace, b: HalfSpace, c: HalfSpace) -> Vector:
    """The point on all three planes."""
    return Matrix([a.n, b.n, c.n]).inverted() @ Vector((a.d, b.d, c.d))


@dataclass(frozen=True)
class Round:
    """The round where a top meets a side (any two faces at an edge): the sharp edge it replaces, the directions
    square to that edge in the top's and the side's planes, the folds between the top, the facets and the side (on a
    cross-section through edge), and their normals."""
    edge: Vector
    axis: Vector
    out: Vector
    down: Vector
    folds: tuple[Vector, ...]
    normals: tuple[Vector, ...]

    @classmethod
    def of(cls, top: HalfSpace, side: HalfSpace) -> "Round":
        """As a solid cuts it with HalfSpace.rounded (the shrouds)."""
        planes = [top] + top.rounded(side, PLATE_BEVEL) + [side]
        axis = top.n.cross(side.n).normalized()
        edge = meet3(top, side, HalfSpace(axis, 0.0))
        across = HalfSpace(axis, 0.0)
        folds = tuple(meet3(a, b, across) for a, b in zip(planes, planes[1:]))
        out, down = cls.square(axis, top, side)
        return cls(edge, axis, out, down, folds, tuple(p.n for p in planes))

    @classmethod
    def measured(cls, tree: BVHTree, on_top: Vector, on_side: Vector, near: Vector) -> "Round":
        """As the mesh has it, by its Bevel modifier (the plate's own edges, whose facets do not turn by equal
        angles): the faces under on_top and on_side, measured across the edge at near."""
        top, side = (HalfSpace(n, n.dot(p)) for p, n, _, _ in (tree.find_nearest(on_top), tree.find_nearest(on_side)))
        axis = top.n.cross(side.n).normalized()
        edge = meet3(top, side, HalfSpace(axis, axis.dot(near)))
        out, down = cls.square(axis, top, side)
        ends = (tree.find_nearest(edge - out * ROUND_REACH)[0], tree.find_nearest(edge + down * ROUND_REACH)[0])
        stretches = draped(tree, list(ends), step=0.001)
        folds = tuple(s.points[-1] - axis * (s.points[-1] - edge).dot(axis) for s in stretches[:-1])
        return cls(edge, axis, out, down, folds, tuple(s.nrm for s in stretches))

    @classmethod
    def sharp(cls, top: HalfSpace, side: HalfSpace, near: Vector, valley: bool = False) -> "Round":
        """A sharp edge (one fold) through the cross-section at near; valley: the faces meet in an inside corner (the
        breech pit's floor and its walls)."""
        axis = top.n.cross(side.n).normalized()
        edge = meet3(top, side, HalfSpace(axis, axis.dot(near)))
        out, down = cls.square(axis, top, side, valley)
        return cls(edge, axis, out, down, (edge,), (top.n, side.n))

    @staticmethod
    def square(axis: Vector, top: HalfSpace, side: HalfSpace, valley: bool = False) -> tuple[Vector, Vector]:
        """Square to the edge: out in the top's plane toward the side, down in the side's plane away from the top."""
        out, down = axis.cross(top.n), axis.cross(side.n)
        sign = -1.0 if valley else 1.0
        return out if sign * out.dot(side.n) > 0 else -out, down if sign * down.dot(top.n) < 0 else -down

    def flat(self, p: Vector) -> Vector:
        """A point on the side's plane, unfolded about the edge into the top's plane."""
        rel = p - self.edge
        return self.edge + self.axis * rel.dot(self.axis) + self.out * rel.dot(self.down)

    def offsets(self) -> list[float]:
        """Where each fold lies on a line laid flat across the edge, from the edge outward: the round's length spread
        evenly over the stretch of the flat line it takes the place of. A sharp edge (the plain surface's floor edge,
        which only the built plate rounds) folds on itself."""
        if len(self.folds) == 1:
            return [0.0]
        before, after = (self.folds[0] - self.edge).length, (self.folds[-1] - self.edge).length
        runs = [(b - a).length for a, b in zip(self.folds, self.folds[1:])]
        done = [sum(runs[:k]) for k in range(len(runs) + 1)]
        return [-before + (before + after) * d / done[-1] for d in done]

    def at(self, w: float, lift: float) -> Vector:
        """The point w out from the edge on a flat line, carried onto the round and lift off it, mitred on a fold."""
        ws = self.offsets()
        for k, wk in enumerate(ws):
            if abs(w - wk) < ON_FOLD:
                m = (self.normals[k] + self.normals[k + 1]).normalized()
                return self.folds[k] + m * (lift / m.dot(self.normals[k]))
        if w < ws[0]:
            return self.edge + self.out * w + self.normals[0] * lift
        if w > ws[-1]:
            return self.edge + self.down * w + self.normals[-1] * lift
        k = next(k for k in range(len(ws) - 1) if w < ws[k + 1])
        return self.folds[k].lerp(self.folds[k + 1], (w - ws[k]) / (ws[k + 1] - ws[k])) + self.normals[k + 1] * lift

    def wrap(self, bm: bmesh.types.BMesh, faces: list[bmesh.types.BMFace],
             ends_at: tuple[float, ...]) -> list[bmesh.types.BMFace]:
        """The faces, lying DL over the top's plane, cut on each fold's offset and carried onto the round and the
        side, each piece flat on one facet; returns the faces after the cuts. Points near a y in ends_at slide along
        the edge back to their own y: square to the edge, a line's end leans off a seam straight across the plate by
        the side's slope (h66: by 3 mm at the band's edge)."""
        ws = self.offsets()
        for w in ws:
            geom = unique(v for f in faces for v in f.verts) + unique(e for f in faces for e in f.edges) + faces
            cut = bmesh.ops.bisect_plane(bm, geom=geom, dist=ON_FOLD / 10, plane_co=self.edge + self.out * w,
                                         plane_no=self.out)
            faces = [g for g in cut["geom"] if isinstance(g, bmesh.types.BMFace)]
        for v in unique(v for f in faces for v in f.verts):
            rel = v.co - self.edge
            w = rel.dot(self.out)
            if w <= ws[0] - ON_FOLD:
                continue
            p = self.at(w, DL) + self.axis * rel.dot(self.axis)
            if any(abs(v.co.y - y) < END_REACH for y in ends_at):
                p += self.axis * ((v.co.y - p.y) / self.axis.y)
            v.co = p
        return faces


@dataclass
class Surface:
    """The plate's surface before its dark faces are sunk or raised (lines are laid out on it) and as built, with
    them (bolts sit on it)."""
    plain: BVHTree
    built: BVHTree


@dataclass
class Seat:
    """Where a bolt head sits on the plate as built, and its sheet: dark on a dark pad's top."""
    at: Vector
    nrm: Vector
    material: str


class Side:
    """Draws on the gun's left as given (sign 1) or mirrored onto its right (sign -1)."""

    def __init__(self, dec: Decals, surface: Surface, sign: int):
        self.dec, self.tree, self.built, self.sign = dec, surface.plain, surface.built, sign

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
        """A bolt head over the plain surface's point nearest p, left out where it would not lie flat."""
        seat = self.seat(p)
        if seat:
            self.dec.bolt(seat.at, seat.nrm, BOLT, seat.material)

    def fits(self, p) -> bool:
        """Would a bolt head over p lie flat (not over a chamfer, a pad's wall or past an edge)?"""
        return self.seat(p) is not None

    def seat(self, p) -> Seat | None:
        """The plate as built, straight out from the plain surface's point nearest p: on a pad's top where p lies
        under a pad. None where a bolt head there would not lie flat."""
        loc, nrm = self.on_surface(p)
        at, at_nrm, _, _ = self.built.ray_cast(loc + nrm * SEAT_REACH, -nrm, 2 * SEAT_REACH)
        if at is None:
            return None
        u = at_nrm.orthogonal().normalized() * (BOLT / 2)
        v = at_nrm.cross(u)
        if any(self.built.find_nearest(at + a * u + b * v)[3] > FLAT_FIT
               for a, b in ((1, 1), (1, -1), (-1, 1), (-1, -1))):
            return None
        raised = (at - loc).dot(nrm) > RAISE / 2
        return Seat(at, at_nrm, DARK_DETAILS if raised else DETAILS)

    def recess(self, a, b, inward, nrm, material: str = DARK_DETAILS, piece: RecessPiece = LONG_RECESS) -> None:
        self.dec.recess(self.m(a), self.m(b), self.m(inward), self.m(nrm), piece, material)

    def slot(self, p, along, length, width=None) -> None:
        loc, nrm = self.on_surface(p)
        self.dec.slot(loc, nrm, self.m(along), length, width)

    def slot_on(self, p: Vector, nrm: Vector, along: Vector, length: float, width: float,
                material: str = DETAILS) -> None:
        """A slot at p on a flat face with normal nrm, placed as given: a pad's top is not in the surface tree."""
        self.dec.slot(self.m(p), self.m(nrm), self.m(along), length, width, material)

    def over_folds(self, pts, tip: bool = False, start_tip: bool = False,
                   end_cuts: tuple[Vector | None, Vector | None] = (None, None)) -> None:
        """A line that crosses folds, laid on the bevelled mesh; tip: its end stops on another line, start_tip:
        its start does; end_cuts: the directions its start and its end are cut along, for an end at a fold it does
        not cross (the fold's direction). Whatever of it lies under the plate is dropped. A run to the floor at either
        end (to_floor) is laid by floor_run."""
        pts = [self.m(p) for p in pts]
        if is_floor_run(pts[1::-1]):
            start = self.floor_run(pts[2::-1], upward=True)
            pts = [start] + pts[2:] if start else pts
        if is_floor_run(pts[-2:]):
            start = self.floor_run(pts[-3:], upward=False)
            pts = pts[:-2] + [start] if start else pts
        stretches = [s for s in draped(self.tree, pts) if s.nrm.z > UNDERSIDE]
        if not stretches:
            return
        for s, end, cut in ((stretches[0], 0, end_cuts[0]), (stretches[-1], 1, end_cuts[1])):
            if s.folds[end] is None and cut is not None:
                s.folds[end] = self.m(cut)
        for i, s in enumerate(stretches):
            tips = (start_tip and i == 0, tip and i == len(stretches) - 1)
            self.dec.seam(s.points, s.nrm, tips=tips, cuts=s.folds)

    def floor_run(self, run: list[Vector], upward: bool) -> Vector | None:
        """A line's run [on up the skirt, foot, floor] down a skirt, over its bottom edge and down the band
        to the floor, laid flat in the skirt's plane and wrapped round the edge (Round.wrap), so its pieces on the
        edge's facets meet at every fold; upward: the line runs up from the floor. Laid on the mesh piece by piece
        (draped) it bent at each fold, its corners missed by up to 4 mm and the band narrowed (h67, 19 joints). It
        ends square FLOOR_END above the floor, as the plain surface's floor edge is sharp; the drape lays its end on
        the built plate's bevel. Returns where the rest of the line starts: FLOOR_RUN up the skirt from the edge;
        None, laying nothing, for a run down a corner of the skirt and the band (the nose's and the tail's corner
        seams), which cannot be laid flat: draped, it bends round the corner."""
        up_skirt, foot, floor = run
        floor = floor + Vector((0.0, 0.0, FLOOR_END))
        start = foot + (up_skirt - foot).normalized() * min(FLOOR_RUN, (up_skirt - foot).length / 2)
        band = foot.lerp(floor, 0.5)
        skirt_band = Round.measured(self.tree, start, band, foot)
        on_faces = ((start, skirt_band.normals[0]), (band, skirt_band.normals[-1]))
        if not all(self.flat_beside(p, n, skirt_band.axis) for p, n in on_faces):
            return None
        flat = [start] + [skirt_band.flat(p) for p in (foot, floor)]
        with self.dec.uncut():
            faces = self.dec.seam(flat[::-1] if upward else flat, skirt_band.normals[0])
        bm, _ = self.dec.meshes[SEAMS]
        self.dec.cut_holes(SEAMS, skirt_band.wrap(bm, faces, ()))
        return start

    def flat_beside(self, p: Vector, nrm: Vector, across: Vector) -> bool:
        """Is the plain surface flat a line's width each side of p (no corner under the line)?"""
        reach = line_width(SEAMS) / 2 + FLAT_MARGIN
        return all(self.tree.find_nearest(p + across * s * reach)[1].dot(nrm) > SAME_FACE for s in (-1, 1))


@dataclass
class Skirt:
    """A skirt face measured in metres: u along its top fold from its first corner, v down the face from the
    fold. Its bottom edge is the slope's foot, on the band's top, and need not be parallel to the top (the prow thins
    toward the nose)."""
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

    def inward(self) -> Vector:
        """Level direction from the fold onto the deck."""
        return Vector((-self.down.x, -self.down.y, 0.0)).normalized()

    def hip(self, u: float) -> float:
        """How far the face's nearer end edge runs along the face per metre down it."""
        (u0, v0), (u1, v1) = self.low
        return u0 / v0 if u < self.length / 2 else (u1 - self.length) / v1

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


def is_floor_run(run: list[Vector]) -> bool:
    """Is run (foot, floor) a run to the floor as to_floor lays it?"""
    return len(run) == 2 and abs(run[1].z - Z_BOTTOM) < 1e-6 and run[0].z > Z_BOTTOM + 1e-3


def to_floor(foot: Vector) -> list[Vector]:
    """From a point on a skirt's bottom edge straight down the band to the floor (Side.floor_run lays it)."""
    return [foot, floor_below(foot)]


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
        return to_floor(self.at(self.depth()))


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


def meet(p: Vector, d: Vector, q: Vector, e: Vector) -> tuple[float, float]:
    """Where the line through p along d crosses the line through q along e, seen from above."""
    t = ((q.x - p.x) * e.y - (q.y - p.y) * e.x) / (d.x * e.y - d.y * e.x)
    return p.x + d.x * t, p.y + d.y * t


def prow_border(plate: Plate, y: float) -> Vector:
    """The prow's border line at y, beside the long side's fold (gun's left)."""
    flank = skirt_of(plate, 1)
    edge = flank.origin + flank.inward() * BORDER_INSET
    return deck_point(plate, edge.x + flank.along.x / flank.along.y * (y - edge.y), y)


def prow_corner(plate: Plate) -> tuple[Vector, Vector]:
    """The two corners of the prow's border line at the nose's corner bevel (gun's left): where the long side's
    seam ends, and where the nose's does. The border cuts its corner parallel to the bevel between them."""
    cut_rear = prow_border(plate, plate.top[1].y + CUT_SEAM)
    nose_line = deck_point(plate, 0.0, plate.top[0].y + BORDER_INSET)
    return cut_rear, deck_point(plate, *meet(cut_rear, plate.top[1] - plate.top[0], nose_line, ACROSS))


def neck_joint(plate: Plate) -> Vector:
    """Where the neck's seam crosses the prow's border line (gun's left)."""
    return prow_border(plate, plate.y_neck - NECK_SEAM)


def rear_corner(plate: Plate) -> tuple[Vector, Vector]:
    """The two corners of the rear block's border line at the tail's corner bevel (gun's left): where the block's
    seam ends, and where the tail's does."""
    half = plate.n // 2
    bevel = (plate.top[half - 2], plate.top[half - 1])
    cut_front = block_border(plate, bevel[0].y - CUT_SEAM)
    tail_line = Vector((0.0, bevel[1].y - BORDER_INSET, BASE_TOP))
    return cut_front, deck_point(plate, *meet(cut_front, bevel[1] - bevel[0], tail_line, ACROSS))


def block_border(plate: Plate, y: float) -> Vector:
    """The rear block's border line at y, beside the fold along the block's side (gun's left)."""
    block = skirt_of(plate, plate.n // 2 - 3)
    edge = block.origin + block.inward() * BORDER_INSET
    return deck_point(plate, edge.x + block.along.x / block.along.y * (y - edge.y), y)


def ring_outline(plate: Plate) -> list[Vector]:
    """The dark ring's four corners on the gun's left, front to rear; the other four are their mirror images. Its
    sides run RING_INSET in from the folds of the three faces round the cone, and its front and rear sides run
    straight across the deck, as far from the turning axis as the side beside the side flat."""
    folds = [skirt_of(plate, edge) for edge in PANEL_FACES]
    sides = [(fold.origin + fold.inward() * RING_INSET, fold.along) for fold in folds]
    reach = sides[1][0].x
    front, rear = (Vector((0.0, AXIS_Y + sign * reach, BASE_TOP)) for sign in (-1, 1))
    sides = [(front, ACROSS)] + sides + [(rear, ACROSS)]
    return [Vector((*meet(p, d, q, e), BASE_TOP)) for (p, d), (q, e) in zip(sides, sides[1:])]


def ring_line(plate: Plate) -> list[Vector]:
    """The centre of the line round the dark ring, all the way round (counter-clockwise seen from above), with
    the small chamfer across each of its sharper corners."""
    left = ring_outline(plate)
    return faceted(left + [flipped(p, -1) for p in reversed(left)], CORNER_CUT)


def across_fall(skirt: Skirt, y: float) -> Fall:
    """The line down a skirt face from its top fold at y, straight across the plate seen from above."""
    return skirt.fall_heading((y - skirt.origin.y) / skirt.along.y, ACROSS)


def lengthwise_fall(skirt: Skirt, x: float) -> Fall:
    """The line down a skirt face from its top fold at x, straight along the plate seen from above."""
    return skirt.fall_heading((x - skirt.origin.x) / skirt.along.x, Vector((0, 1, 0)))


Corners = tuple[Vector, Vector]


@dataclass(frozen=True)
class Borders:
    """The border line's two corners at each dark corner (gun's left), as deck points: the prow's (where the long
    side's seam ends, where the nose's does) and the tail's (the block side's, the tail's). prow_corner and
    rear_corner lay them on the deck; the shrouds over it move them (shroud.slab_borders)."""
    prow: Corners
    tail: Corners


def nose_corner_seams(plate: Plate, corners: Corners) -> tuple[Fall, Fall]:
    """The seams down the skirt each side of the nose's corner bevel (gun's left), in the outline's order: the
    nose's, then the long side's. Each ends on its corner of the border."""
    cut_rear, cut_front = corners
    return lengthwise_fall(skirt_of(plate, plate.n - 1), cut_front.x), across_fall(skirt_of(plate, 1), cut_rear.y)


def tail_corner_seams(plate: Plate, corners: Corners) -> tuple[Fall, Fall]:
    """The seams down the skirt each side of the tail's corner bevel (gun's left), in the outline's order: the
    block's side's, then the tail's. Each ends on its corner of the border."""
    half = plate.n // 2
    cut_front, cut_rear = corners
    return across_fall(skirt_of(plate, half - 3), cut_front.y), lengthwise_fall(skirt_of(plate, half - 1), cut_rear.x)


@dataclass
class SeamEnd:
    """Where a seam that ends a dark corner meets the floor, the band's top, the deck's fold and the border line."""
    base: Vector
    foot: Vector
    fold: Vector
    border: Vector

    @classmethod
    def of(cls, fall: Fall, border: Vector) -> "SeamEnd":
        foot = fall.at(fall.depth())
        return cls(floor_below(foot), foot, fall.at(0.0), border)

    def heading(self) -> Vector:
        """The seam's level direction up the skirt."""
        up_skirt = self.fold - self.foot
        return Vector((up_skirt.x, up_skirt.y, 0.0)).normalized()

    def mirrored(self) -> "SeamEnd":
        return SeamEnd(*(flipped(p, -1) for p in (self.base, self.foot, self.fold, self.border)))

    def shifted(self, by: Vector) -> "SeamEnd":
        return SeamEnd(*(p + by for p in (self.base, self.foot, self.fold, self.border)))


@dataclass
class DarkCorner:
    """A dark corner of the plate: its bevel's outline edge, and the seam on the skirt face before that edge and
    on the one after it, in the outline's order."""
    bevel: int
    before: SeamEnd
    after: SeamEnd

    def mirrored(self, plate: Plate) -> "DarkCorner":
        return DarkCorner(plate.mirror_edge(self.bevel), self.after.mirrored(), self.before.mirrored())


def dark_corners(plate: Plate, borders: Borders) -> list[DarkCorner]:
    """The two dark corners on the gun's left; the other two are their mirror images."""
    (long_side_cut, nose_cut), (block_cut, tail_cut) = borders.prow, borders.tail
    nose_seam, long_side_seam = nose_corner_seams(plate, borders.prow)
    block_seam, tail_seam = tail_corner_seams(plate, borders.tail)
    return [DarkCorner(NOSE_CORNER, SeamEnd.of(nose_seam, nose_cut), SeamEnd.of(long_side_seam, long_side_cut)),
            DarkCorner(TAIL_CORNER, SeamEnd.of(block_seam, block_cut), SeamEnd.of(tail_seam, tail_cut))]


def cut_corners(pts: list[Vector]) -> list[Vector]:
    """An open line with a small chamfer across each corner that turns 45 degrees or more. Its two ends stay as
    they are: an end on an edge or on another line is a join. Give it the corner's two neighbours on the same
    flat face as the corner."""
    return faceted(pts, CORNER_CUT, closed=False)


@dataclass
class Panel:
    """A dark trapezoid panel on a skirt face: the two legs of its line, which lean apart toward the floor, and its
    top side: PANEL_LINE_DROP below the face's top fold, or rise metres above its bottom edge (a bracket's long
    side)."""
    skirt: Skirt
    legs: tuple[Fall, Fall]
    rise: float | None = None

    def feet(self) -> list[Vector]:
        """Where the two legs meet the face's bottom edge (the band's top)."""
        return [leg.at(leg.depth()) for leg in self.legs]

    def band(self) -> list[Vector]:
        """The dark face's piece of the band: the legs run on straight down it from their feet to the floor."""
        first, last = self.feet()
        return [floor_below(first), floor_below(last), last, first]

    def line(self) -> list[Vector]:
        """The line between the legs' feet: up the first leg, across the chamfer on each top corner and along the
        top side between them, and down the last leg (four points)."""
        first_foot, last_foot = self.feet()
        corners = [leg.at(PANEL_LINE_DROP) if self.rise is None else leg.above(self.rise) for leg in self.legs]
        return cut_corners([first_foot] + corners + [last_foot])[1:-1]

    def outline(self) -> list[Vector]:
        """The dark face's corners: the two legs' feet on the bottom edge, then the line back to the first."""
        return self.feet() + self.line()[::-1]


def ring_panel(skirt: Skirt) -> Panel:
    """The panel on one of the faces round the cone: each leg meets the face's bottom edge PANEL_FOOT_END in from
    its corner, so the panel stands centred on that edge."""
    (first_u, _), (last_u, _) = skirt.low
    return Panel(skirt, (skirt.fall_through(first_u + PANEL_FOOT_END, 0.0, -SPLAY),
                         skirt.fall_through(last_u - PANEL_FOOT_END, 0.0, SPLAY)))


def ring_panels(plate: Plate) -> list[Panel]:
    """The three panels on the gun's left, front to rear; the other three are their mirror images."""
    return [ring_panel(skirt_of(plate, edge)) for edge in PANEL_FACES]


def bracket_panel(plate: Plate) -> Panel:
    """The bracket on the prow's long skirt face (gun's left): a long side BRACKET_RISE above the face's bottom edge
    and a return from each of its ends down to the floor."""
    flank = skirt_of(plate, 1)
    return Panel(flank, (flank.fall_through(BRACKET_U[0], BRACKET_RISE, -SPLAY),
                         flank.fall_through(BRACKET_U[1], BRACKET_RISE, SPLAY)), BRACKET_RISE)


def panel_recess_length(panels: list[Panel]) -> float:
    """The one length of the recess at every panel's foot: the whole piece's, or what the narrowest panel has room
    for between its legs."""
    narrowest = min((foot1 - foot0).length for foot0, foot1 in (panel.feet() for panel in panels))
    return min(RECESS_LENGTH, narrowest - 2 * RECESS_MARGIN)


def seam_recess(side: Side, on_line: Vector, along: Vector, inward: Vector, length: float, nrm: Vector,
                material: str = LINE_RECESS) -> None:
    """A long recess on the inner side of a seam, centred on on_line, with its wide edge on the seam's centre
    line, over the seam's inner half: the owner wanted them "even closer to the seam lines so they are on top,
    and the edge of the decal is at the center of the seam, not at the edge of the seam" (2026-12-12). Painted, as
    the paint it lies on: the owner found the dark ones on Keen's classic seam "misplaced" (2026-12-15), then had
    those on the fold lines made paintable too (2026-12-17, of the skill's rule that a decal's variant follows the
    metal under it)."""
    half = along.normalized() * (length / 2)
    side.recess(on_line - half, on_line + half, inward, nrm, material)


def band_recess(side: Side, skirt: Skirt, start: Vector, end: Vector, raised: float = 0.0) -> None:
    """A long dark recess on the band under a skirt face, its wide edge along the plate's bottom edge (where that
    edge's round ends) from under start to under end. raised: how far the band stands proud there (a pad's)."""
    out = -skirt.inward()
    rise = Vector((0.0, 0.0, PAD_EDGE_GAP if raised else EDGE_GAP))
    first, last = (floor_below(p) + rise + out * raised for p in (start, end))
    side.recess(first, last, UP, out)


def foot_recess(side: Side, skirt: Skirt, length: float = RECESS_LENGTH, raised: float = 0.0) -> None:
    """A long dark recess on the band under a skirt face, centred on the face, with its wide edge along the plate's
    bottom edge. The owner: "it needs to wrap to the bottom edge on the angled faces" (2026-12-12), and of the
    band, that every #36 round the foot sits on it (BAND_H)."""
    low = [skirt.at(u, v) for u, v in skirt.low]
    mid, half = (low[0] + low[1]) / 2, (low[1] - low[0]).normalized() * (length / 2)
    band_recess(side, skirt, mid - half, mid + half, raised)


def pad_foot_recess(side: Side, skirt: Skirt, length: float) -> None:
    """The whole #36 (WHOLE_RECESS, its wall all round) on a dark pad's band, centred along the face and centred
    up the band between the pad's rounded foot and its rounded fold with the slope (the owner wanted these uncut,
    2026-12-19)."""
    low = [skirt.at(u, v) for u, v in skirt.low]
    mid, half = (low[0] + low[1]) / 2, (low[1] - low[0]).normalized() * (length / 2)
    flat = math.hypot(skirt.nrm.x, skirt.nrm.y)
    fold = mid.z - floor_below(mid).z + RAISE * (1.0 - flat) / skirt.nrm.z     # the pad's band meets its slope
    up = Vector((0.0, 0.0, (fold - WHOLE_RECESS.depth(length)) / 2))
    out = -skirt.inward()
    first, last = (floor_below(p) + up + out * RAISE for p in (mid - half, mid + half))
    side.recess(first, last, UP, out, piece=WHOLE_RECESS)


def skirt_seam(side: Side, fall: Fall, onward: list[Vector], tip: bool = False,
               flanks: tuple[bool, bool] = (True, True)) -> None:
    """A seam from the floor up a skirt face along fall, over the fold and on through the deck points onward, with
    a bolt each side of it (each side flanks names, before and after it along the face) near the foot and near the
    fold. tip: its end stops on another line."""
    side.over_folds(fall.to_floor()[::-1] + [fall.at(0.0)] + onward, tip=tip)
    skirt_bolts(side, [fall.beside(gap) for gap, bolted in zip((-BOLT_INSET, BOLT_INSET), flanks) if bolted])


def skirt_bolts(side: Side, falls: list[Fall]) -> None:
    """A bolt on each fall near the fold and near the foot. The foot row moves up the face together until every
    head lies flat; where one never clears, the others still get theirs."""
    rise = next((r for r in FOOT_RISES if all(side.fits(f.above(r)) for f in falls)), FOOT_RISES[0])
    for f in falls:
        side.bolt(f.above(rise))
        side.bolt(f.at(FOLD + BOLT_INSET))


def panel_decals(side: Side, panel: Panel) -> None:
    """A bolt on the skirt outside each leg's foot (the owner's red dots at the face's bottom corners,
    refs/footplate-mockup-2026-12-12.png; the drawing's dots on the deck above the face's ends have no room since
    the dark ring came to 6 cm from the fold), and an oval vent on the pad's top inside each of its top corners, at
    45 degrees to the top line and pointing at the corner. The pad has no line round it: its foot hid the inner
    half of one, and the pad's own wall marks the edge (the owner: "I believe we have half hidden seams around the
    verydark trapezoid plates on the footer, I think those are worth omitting", 2026-12-19, h96)."""
    first, last = panel.legs
    skirt = panel.skirt
    for leg, out in ((first, -1.0), (last, 1.0)):
        beside = leg.beside(out * BOLT_INSET * math.hypot(1.0, leg.lean))
        rise = next((r for r in FOOT_RISES if side.fits(beside.above(r))), FOOT_RISES[0])
        side.bolt(beside.above(rise))
    v = PANEL_LINE_DROP + VENT_INSET
    width = VENT_LENGTH * (PILL_SLOT[2] - PILL_SLOT[0]) / (PILL_SLOT[3] - PILL_SLOT[1])
    for leg, inward in ((first, 1.0), (last, -1.0)):
        u = leg.u + leg.lean * v + inward * VENT_INSET * math.hypot(1.0, leg.lean)
        centre = skirt.at(u, v) + skirt.nrm * RAISE
        side.slot_on(centre, skirt.nrm, skirt.along * inward + skirt.down, VENT_LENGTH, width, DARK_DETAILS)


def bracket_decals(side: Side, plate: Plate) -> None:
    """The bracket on one of the prow's long skirt faces, with a whole recess under each end of its long side, on
    the pad's top, WHOLE_AIR clear of the pad's rounded edge. Like the six pads round the cone it has no line round
    it, and its recesses are uncut (the owner, 2026-12-19, h96). The seams and what lay on the deck are the
    shrouds' (shroud.py)."""
    flank = skirt_of(plate, 1)
    bracket = bracket_panel(plate)
    first, last = (fall.above(BRACKET_RISE) for fall in bracket.legs)
    run = (last - first).normalized()
    length, gap = BRACKET_RECESS
    lift = flank.down * (PAD_CHAMFER + WHOLE_AIR) + flank.nrm * RAISE
    for a, b in ((first + run * gap, first + run * (gap + length)), (last - run * (gap + length), last - run * gap)):
        side.recess(a + lift, b + lift, flank.down, flank.nrm, piece=WHOLE_RECESS)


def marking_decals(dec: Decals, plate: Plate, panels: list[Panel]) -> None:
    """The plate's printed markings: a white stencil code on the top of two dark side panels, one each side, front
    left and rear right. The triangles that point at the turning axis are on the shrouds' tops. The rear deck's
    CAUTION MOVING PARTS sign is gone (the owner: "remove the one on the foot", 2026-12-13)."""
    for panel, sign, box in ((panels[0], 1, CODE_MXS), (panels[-1], -1, CODE_SERIAL)):
        skirt = panel.skirt
        first, last = panel.legs
        v = PANEL_LINE_DROP + PAD_EDGE_GAP + 0.02 + PANEL_CODE / 2
        u = (first.u + first.lean * v + last.u + last.lean * v) / 2
        length = PANEL_CODE * (box[2] - box[0]) / (box[3] - box[1])
        centre = flipped(skirt.at(u, v) + skirt.nrm * RAISE, sign)
        nrm = flipped(skirt.nrm, sign)
        read = nrm.cross(flipped(skirt.down, sign))
        dec.quad(SIGNS, centre, nrm, read, length, PANEL_CODE, box)


def both_halves(left: list[Vector]) -> list[Vector]:
    """A line drawn on the gun's left up to the centre line, carried on across its mirror image; the point on
    the centre line itself is dropped, since the line runs straight through it."""
    return left[:-1] + [Vector((-p.x, p.y, p.z)) for p in reversed(left[:-1])]


def plate_decals(plate: Plate, surface: Surface, dec: Decals, foot, borders: Borders) -> None:
    """The footplate's lines, recesses, bolts, slots and vents after the owner's drawings (2026-12-12), laid out on
    the plain surface (before its dark faces are sunk or raised: a line round a dark face runs along the foot of
    that pad's wall or the top of that recess's wall, and dec cuts off the half that would lie under the pad or over
    the recess), the bolts seated on the plate as built (Side.seat): the line round the dark ring and the circle on
    its sunk floor; a bracket on each of the prow's long skirt faces and a recess at the foot of the nose's and the
    tail's (each fits between its two seams, RECESS_MARGIN clear of each: the owner's blue mark on the nose's is that
    size); on each of the six dark pads round the cone, the whole recess at its foot and its two vents (no line round
    it, h96). The prow's and the rear block's seams, border lines and what lay on their decks are the shrouds'
    (shroud.shroud_decals). One line weight, and every line ends on an edge or on another line. A corner that turns
    45 degrees or more has a small chamfer across it, unless another line ends on it (the owner, 2026-12-12)."""
    panels = ring_panels(plate)
    for sign in (1, -1):
        side = Side(dec, surface, sign)
        bracket_decals(side, plate)
        for panel in panels:
            panel_decals(side, panel)
            pad_foot_recess(side, panel.skirt, panel_recess_length(panels))
    marking_decals(dec, plate, panels)
    dec.seam(ring_line(plate), UP, closed=True)
    if foot.floor_line:
        turns = [2 * math.pi * k / FLOOR_LINE_SEGS for k in range(FLOOR_LINE_SEGS)]
        dec.seam([Vector((foot.floor_line * math.cos(a), AXIS_Y + foot.floor_line * math.sin(a), BASE_TOP - SUNK))
                  for a in turns], UP, closed=True)
    whole = Side(dec, surface, 1)
    nose_x, tail_x = borders.prow[1].x, borders.tail[1].x
    for skirt, seam_x in ((skirt_of(plate, plate.n - 1), nose_x), (skirt_of(plate, plate.n // 2 - 1), tail_x)):
        foot_recess(whole, skirt, min(RECESS_LENGTH, 2 * (seam_x - RECESS_MARGIN)), RAISE)
