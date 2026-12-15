"""The armour shroud on the prow's deck, unioned into the footplate: a wedge that rises from the nose's border line to
0.42 m at its back, behind which the cone turns, with a louvred vent in its back.

The owner drew it over the h57 views and an AI concept sheet, none to scale ("It sits on top of the current front nose
surface", docs/design/apollo-turret/refs/footplate-markup-15-2026-12-14.png, footplate-markup-16-2026-12-14.png,
shroud-concept-2026-12-14.png), keeping "the verydark metal front toe plate" and the plate's sides as they were. On the
previews (2026-12-14 and 15): a flat top, one width all along ("I don't like how it narrows at the top"); each side
parallel to the skirt face under it, from the inner edge of the deck's border line ("continue the 45 degree angle from
the edges of the footplate, and they should start at the seam lines"); no lip at the nose. Those three leave two ways
(renders h59pre5): the owner picked A, 45 degree sides with the back lower than the drawn 0.58 m, over steeper sides.
The prow's deck details it covers are laid on it ("transfer and integrate all of the details that were underneath it
to the surface, try to keep a similar theme, but work it into the new shapes"), and its back is "a mechanical vent of
sorts with some simple structural bits": louvres in a dark pocket, two straps across them.
"""
from collections.abc import Iterator
from dataclasses import dataclass

import bmesh
from mathutils import Vector

from build_plate import (AXIS_MARK, BOLT_INSET, BORDER_INSET, FOLD, NOSE_CORNER, PLATE_BEVEL, SKIRT, STENCIL,
                         SUNK_REACH, HalfSpace, Plate, Side, Surface, across_fall, add_convex, concave_trim,
                         cut_from_plate, deck_normal, deck_point, flipped, neck_joint, prow_border, prow_corner,
                         skirt_bolts, skirt_of)
from common import add_prism, offset_poly_var
from decals import (ACCESS_HATCH, ARROW, BOLT, DETAILS, DL, HANDLE_POCKET, HATCH_CHAMFER, HATCH_CUT, HATCH_RECESS,
                    HATCH_SLOT, HINGE, LONG_RECESS, OVER_SEAM, SEAM_W, SIGNS, Decals)

ACROSS = Vector((1.0, 0.0, 0.0))
FOOT_IN = SEAM_W / 2 + DL   # the sides stand on the border line's inner edge, where its decal (DL up) meets them
LEAN = 0.27 / 0.58          # the back leans forward this far per metre up, as drawn
SINK = 0.03                 # the solid reaches this far under the deck; the union keeps what stands above it
STRIP_LEN = 1.84            # the second seam over it, this far ahead of the neck's: where the strip panel's line left
                            # the border on the deck
PROW_RECESS = 0.56          # the prow's three recesses: the owner, they "should all be the same size (the smaller size
                            # of the 3)" (2026-12-12)
PROW_RECESS_AT = 0.90       # one at each side's foot, its middle this far along the foot from the neck's seam
RECESS_UP = 0.003           # its wide edge this far up the face from the foot, off the border line's decal
TOP_BOLT = 0.075            # a bolt in each of the top's front corners, this far in from its folds
# The vent, in the back face's frame: across it, up it, out of it.
VENT_FRAME = (0.06, 0.07, 0.07)     # the face left round the pocket: at its foot, at its sides, at its top
VENT_DEPTH = 0.06
LOUVRE_PITCH = 0.045
LOUVRE_T = 0.01
LOUVRE_FALL = (-0.035, 0.06)        # a louvre falls this far down the face over this much of the pocket's depth, so
                                    # it sheds outward and hides the pocket's floor
LOUVRE_SHY = 0.003                  # its outer edge, inside the face
INTO = 0.01                         # a part reaches this far into what it stands on, so the union joins them
STRAP_U = 0.27                      # two straps across the louvres, this far each side of the middle
STRAP_W = 0.07                      # a bolt head (45 mm) with room each side
STRAP_H = 0.018                     # proud of the face (under decals.RAISE / 2, so its bolts are light ones)
STRAP_PAST = 0.055                  # each end runs this far onto the face round the pocket, room for a bolt head
STRAP_ROUND = 0.004
STRAP_BOLT = 0.028                  # a bolt this far in from each end, over the face


def mirror(h: HalfSpace) -> HalfSpace:
    return HalfSpace(flipped(h.n, -1), h.d)


def skirt_like(plate: Plate, edge: int, foot: Vector) -> HalfSpace:
    """Under the plane through foot parallel to the skirt face over an outline edge (45 degrees)."""
    n = -plate.skirt_plane(edge, SKIRT)[0].normalized()
    return HalfSpace(n, n.dot(foot))


def inward_of(a: Vector, b: Vector, toward: Vector) -> Vector:
    """The level direction square to the line a-b, on toward's side of it."""
    run = (b - a).to_2d().normalized()
    side = Vector((-run.y, run.x, 0.0))
    return side if side.to_2d().dot((toward - a).to_2d()) > 0 else -side


@dataclass(frozen=True)
class BackFrame:
    """The back face: across it (the gun's left), up it from the deck, out of it, and its height up the face."""
    origin: Vector
    up: Vector
    out: Vector
    height: float

    def at(self, u: float, v: float, w: float = 0.0) -> Vector:
        return self.origin + ACROSS * u + self.up * v + self.out * w

    def toward(self, u: float, v: float, w: float) -> Vector:
        return (ACROSS * u + self.up * v + self.out * w).normalized()


@dataclass(frozen=True)
class Shroud:
    """The shroud's planes (outward normals), the side and the nose's corner on the gun's left, and the plate."""
    plate: Plate
    y_front: float
    top: HalfSpace
    back: HalfSpace
    side: HalfSpace
    corner: HalfSpace
    front: HalfSpace
    bottom: HalfSpace

    def faces(self) -> list[HalfSpace]:
        return [self.top, self.back, self.front, self.bottom, self.side, mirror(self.side), self.corner,
                mirror(self.corner)]

    def bounds(self) -> list[HalfSpace]:
        """Its half-spaces, every convex edge rounded as the plate's folds are."""
        out = self.faces() + self.top.rounded(self.back, PLATE_BEVEL)
        for side, corner in ((self.side, self.corner), (mirror(self.side), mirror(self.corner))):
            for a, b in ((self.top, side), (self.back, side), (self.top, corner), (side, corner)):
                out += a.rounded(b, PLATE_BEVEL)
        return out

    def side_x(self, y: float, z: float) -> float:
        n = self.side.n
        return (self.side.d - n.y * y - n.z * z) / n.x

    def top_z(self, y: float) -> float:
        return (self.top.d - self.top.n.y * y) / self.top.n.z

    def on_top(self, x: float, y: float) -> Vector:
        return Vector((x, y, self.top_z(y)))

    def half(self) -> float:
        """The top's half-width: where the side's foot meets the nose's line."""
        return self.foot(self.y_front).x

    def foot(self, y: float) -> Vector:
        """The side's foot on the deck (gun's left)."""
        z = self.plate.deck_z(y)
        return Vector((self.side_x(y, z), y, z))

    def edge(self, y: float) -> Vector:
        """The top's side edge (gun's left)."""
        return self.on_top(self.half(), y)

    def up_side(self, y: float, s: float) -> Vector:
        """The point s metres up the side face from its foot, on the line straight across it at y."""
        foot = self.foot(y)
        return foot + (self.edge(y) - foot).normalized() * s

    def side_height(self, y: float) -> float:
        return (self.edge(y) - self.foot(y)).length

    def down_top(self) -> Vector:
        """Along the top toward the nose."""
        return Vector((0.0, -self.top.n.z, self.top.n.y)).normalized()

    def back_frame(self) -> BackFrame:
        origin = deck_point(self.plate, 0.0, self.plate.y_neck)
        up = Vector((0.0, -LEAN, 1.0)).normalized()
        height = (self.top.d - self.top.n.dot(origin)) / self.top.n.dot(up)
        return BackFrame(origin, up, self.back.n, height)


def make_shroud(plate: Plate) -> Shroud:
    y_front = plate.top[0].y + BORDER_INSET + FOOT_IN
    middle = deck_point(plate, 0.0, (plate.y_neck + y_front) / 2)
    border = (prow_border(plate, -1.0), prow_border(plate, 0.0))
    long_foot = border[1] + inward_of(*border, middle) * FOOT_IN
    cut_rear, cut_front = prow_corner(plate)
    corner_foot = cut_rear + inward_of(cut_rear, cut_front, middle) * FOOT_IN
    side = skirt_like(plate, 1, deck_point(plate, long_foot.x, long_foot.y))
    nose = deck_point(plate, 0.0, y_front)
    # the top holds the nose's line and the side's level-across direction, so its edges run straight back
    top = Vector((0.0, side.n.y, side.n.z)).normalized()
    back = Vector((0.0, 1.0, LEAN)).normalized()
    deck_up = Vector((0.0, -plate.slope, 1.0)).normalized()
    return Shroud(plate, y_front,
                  top=HalfSpace(top, top.dot(nose)),
                  back=HalfSpace(back, back.dot(deck_point(plate, 0.0, plate.y_neck))),
                  side=side,
                  corner=skirt_like(plate, NOSE_CORNER, deck_point(plate, corner_foot.x, corner_foot.y)),
                  front=skirt_like(plate, plate.n - 1, nose),
                  bottom=HalfSpace(-deck_up, -deck_up.dot(nose - deck_up * SINK)))


def build_shroud(plate_ob, shroud: Shroud) -> None:
    bm = bmesh.new()
    add_convex(bm, shroud.bounds())
    cut_from_plate(plate_ob, bm, "Helper_Shroud", "Shroud", 'UNION', material=0)


def vent_outline(frame: BackFrame, shroud: Shroud) -> list[tuple[float, float]]:
    """The pocket's mouth on the back face as (across, up), counter-clockwise: foot, sides, top."""
    def half(v: float) -> float:
        p = frame.at(0.0, v)
        return shroud.side_x(p.y, p.z)

    face = [(-half(0.0), 0.0), (half(0.0), 0.0), (half(frame.height), frame.height),
            (-half(frame.height), frame.height)]
    bottom, sides, top = VENT_FRAME
    return offset_poly_var(face, [bottom, sides, top, sides])


def vent_walls(frame: BackFrame, vent: list[tuple[float, float]], reach: float) -> list[HalfSpace]:
    """Inside the pocket's four walls, each moved reach out into the solid round it."""
    walls = []
    for (u0, v0), (u1, v1) in zip(vent, vent[1:] + vent[:1]):
        n = frame.toward(v1 - v0, u0 - u1, 0.0)
        walls.append(HalfSpace(n, n.dot(frame.at(u0, v0)) + reach))
    return walls


def louvres(frame: BackFrame, vent: list[tuple[float, float]]) -> Iterator[list[HalfSpace]]:
    floor_v, top_v = vent[0][1], vent[2][1]
    count = max(1, round((top_v - floor_v) / LOUVRE_PITCH))
    pitch = (top_v - floor_v) / count
    fall = Vector(LOUVRE_FALL).normalized()
    across = frame.toward(0.0, fall.y, -fall.x)
    held = vent_walls(frame, vent, INTO) + [
        HalfSpace(-frame.out, -frame.out.dot(frame.at(0.0, 0.0, -VENT_DEPTH - INTO))),
        HalfSpace(frame.out, frame.out.dot(frame.at(0.0, 0.0, -LOUVRE_SHY)))]
    for k in range(count):
        mid = across.dot(frame.at(0.0, floor_v + pitch * (k + 0.5), -VENT_DEPTH / 2))
        yield held + [HalfSpace(across, mid + LOUVRE_T / 2), HalfSpace(-across, -mid + LOUVRE_T / 2)]


def strap_ends(vent: list[tuple[float, float]]) -> tuple[float, float]:
    return vent[0][1] - STRAP_PAST, vent[2][1] + STRAP_PAST


def straps(frame: BackFrame, vent: list[tuple[float, float]]) -> Iterator[list[HalfSpace]]:
    low, high = strap_ends(vent)
    for u in (-STRAP_U, STRAP_U):
        top = HalfSpace(frame.out, frame.out.dot(frame.at(u, low, STRAP_H)))
        sides = [HalfSpace(ACROSS, u + STRAP_W / 2), HalfSpace(-ACROSS, -(u - STRAP_W / 2)),
                 HalfSpace(frame.up, frame.up.dot(frame.at(u, high))),
                 HalfSpace(-frame.up, -frame.up.dot(frame.at(u, low)))]
        rounds = [r for side in sides for r in top.rounded(side, STRAP_ROUND)]
        yield [top, HalfSpace(-frame.out, -frame.out.dot(frame.at(u, low, -INTO)))] + sides + rounds


def build_vent(plate_ob, shroud: Shroud) -> None:
    """The pocket cut into the back (dark, as every cut into the plate), then the louvres (dark) and the straps
    (the plate's own colour) joined to it, each set by its own boolean: no two solids in one boolean may overlap
    (cut_from_plate), and the straps cross the louvres."""
    frame = shroud.back_frame()
    vent = vent_outline(frame, shroud)
    pocket = bmesh.new()
    add_prism(pocket, [frame.at(u, v) for u, v in vent], frame.out, VENT_DEPTH + SUNK_REACH, lift=-VENT_DEPTH)
    cut_from_plate(plate_ob, pocket, "Helper_VentPocket", "VentPocket", after="Shroud")
    before = "VentPocket"
    for name, material, parts in (("VentLouvres", 1, louvres(frame, vent)), ("VentStraps", 0, straps(frame, vent))):
        bm = bmesh.new()
        for bounds in parts:
            add_convex(bm, bounds)
        cut_from_plate(plate_ob, bm, "Helper_" + name, name, 'UNION', material, after=before)
        before = name


def over_top(shroud: Shroud, y: float, rise: float = 0.0) -> list[Vector]:
    """A seam straight across the shroud at y: up the side face on the gun's left from rise above its foot, over
    the top and down the other side to the same height."""
    left = [shroud.up_side(y, rise), shroud.edge(y)]
    return left + [flipped(p, -1) for p in reversed(left)]


def flank_bolts(side: Side, shroud: Shroud, y: float) -> None:
    """A bolt each side of a seam across a side face, near its foot and near its top, as the skirt's seams have."""
    for at in (y - BOLT_INSET, y + BOLT_INSET):
        for s in (FOLD + BOLT_INSET, shroud.side_height(at) - FOLD - BOLT_INSET):
            side.bolt(shroud.up_side(at, s))


def side_decals(side: Side, shroud: Shroud, neck_y: float, strip_y: float) -> None:
    """One side: bolts beside the neck's seam on its face, one on the top inside the strip panel's front corner,
    where the strip's line turned in on the deck, and a recess against the face's foot, where the deck's recess lay
    against the border line."""
    flank_bolts(side, shroud, neck_y)
    side.bolt(shroud.on_top(shroud.half() - TOP_BOLT, strip_y + BOLT_INSET))
    start = shroud.up_side(neck_y, RECESS_UP)
    along = (shroud.foot(neck_y - 1.0) - shroud.foot(neck_y)).normalized()
    middle = start + along * PROW_RECESS_AT
    half = along * (PROW_RECESS / 2)
    side.recess(middle - half, middle + half, shroud.edge(neck_y) - start, shroud.side.n)


def front_corner_y(shroud: Shroud) -> float:
    """Where the top's side edge meets the nose's corner face."""
    c, t, x = shroud.corner, shroud.top, shroud.half()
    return (c.d - c.n.x * x - c.n.z * t.d / t.n.z) / (c.n.y - c.n.z * t.n.y / t.n.z)


def hatch(dec: Decals, at, nrm: Vector, up: Vector) -> None:
    """The prow's hatch, as it was on the deck, at(a, left) a point a metres down the top from its start: a slot
    into each cut corner, a recess against its side nearest the cone, ACCESS 01, and two hinges over its front side."""
    across, along = ACCESS_HATCH
    side = across / 2
    dec.loop([at(0.0, side), at(along, side), at(along, -side), at(0.0, -side)], nrm, cut=HATCH_CUT,
             small=HATCH_CHAMFER)
    inset, length, width = HATCH_SLOT
    for a, da in ((0.0, 1), (along, -1)):
        for left, dl in ((side, -1), (-side, 1)):
            dec.slot(at(a + da * inset, left + dl * inset), nrm, at(a + da, left + dl) - at(a, left), length, width)
    dec.text(at(along / 2, 0.0), nrm, up, "ACCESS 01", STENCIL)
    reach = HATCH_RECESS / 2
    dec.recess(at(0.0, reach), at(0.0, -reach), at(along, 0.0) - at(0.0, 0.0), nrm, LONG_RECESS)
    offset, hinge_w, hinge_h = HINGE
    for left in (offset, -offset):
        dec.quad(DETAILS, at(along, left), nrm, ACROSS, hinge_w, hinge_h, HANDLE_POCKET, lift=DL + OVER_SEAM)


def top_decals(dec: Decals, shroud: Shroud, neck_y: float, strip_y: float) -> None:
    """The top: the triangle that stood ahead of the dark ring, just ahead of the neck's seam and pointing at the
    turning axis; the hatch in the middle of the panel between the two seams (on the deck it started just ahead of
    the triangle, which crowded it there); and the nose's recess against the top's front edge."""
    nrm, down = shroud.top.n, shroud.down_top()
    start = shroud.on_top(0.0, neck_y)
    base, out = AXIS_MARK
    depth = base * (ARROW[2] - ARROW[0]) / (ARROW[3] - ARROW[1])
    dec.quad(SIGNS, start + down * out, nrm, down, depth, base, ARROW)
    panel = (shroud.on_top(0.0, strip_y) - start).length
    first = start + down * ((panel - ACCESS_HATCH[1]) / 2)
    hatch(dec, lambda a, left: first + down * a + ACROSS * left, nrm, -down)
    nose = PROW_RECESS / 2
    dec.recess(shroud.on_top(nose, shroud.y_front), shroud.on_top(-nose, shroud.y_front), -down, nrm, LONG_RECESS)


def vent_decals(dec: Decals, shroud: Shroud) -> None:
    """A bolt near each end of each strap."""
    frame = shroud.back_frame()
    low, high = strap_ends(vent_outline(frame, shroud))
    for u in (-STRAP_U, STRAP_U):
        for v in (low + STRAP_BOLT, high - STRAP_BOLT):
            dec.bolt(frame.at(u, v, STRAP_H), frame.out, BOLT, DETAILS, square_to=ACROSS)


def shroud_decals(dec: Decals, surface: Surface, shroud: Shroud) -> None:
    """The neck's seam from floor to floor: up each skirt and across the deck to the shroud's foot, and over the
    shroud from foot to foot; a second seam over it, from foot to foot, where the strip panel's line left the border
    (it meets the border line at its inner edge, where the side stands); then each side, the top and the vent. A
    line stops on each side of the shroud's foot (concave_trim), its ends cut along the foot."""
    plate = shroud.plate
    joint = neck_joint(plate)
    neck = across_fall(skirt_of(plate, 1), joint.y)
    whole = Side(dec, surface, 1)
    for y in (joint.y, joint.y - STRIP_LEN):
        foot_run = shroud.foot(y - 1.0) - shroud.foot(y)
        rise = concave_trim(deck_normal(plate, y), shroud.side.n)
        whole.over_folds(over_top(shroud, y, rise), end_cuts=(foot_run, flipped(foot_run, -1)))
    foot = shroud.foot(joint.y)
    foot_run = shroud.foot(joint.y - 1.0) - foot
    on_deck = foot + (neck.at(0.0) - foot).normalized() * concave_trim(deck_normal(plate, joint.y), shroud.side.n)
    strip_y = joint.y - STRIP_LEN
    for sign in (1, -1):
        side = Side(dec, surface, sign)
        side.over_folds(neck.to_floor()[::-1] + [neck.at(0.0), on_deck], end_cuts=(None, foot_run))
        skirt_bolts(side, [neck.beside(-BOLT_INSET), neck.beside(BOLT_INSET)])
        side_decals(side, shroud, joint.y, strip_y)
        corner_y = front_corner_y(shroud)
        side.bolt(shroud.on_top(shroud.half() - TOP_BOLT, corner_y + TOP_BOLT))
    top_decals(dec, shroud, joint.y, strip_y)
    vent_decals(dec, shroud)
