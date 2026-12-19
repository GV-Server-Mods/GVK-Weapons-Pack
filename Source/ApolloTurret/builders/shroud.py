"""The armour shrouds on the footplate's prow and tail, unioned into it. Each carries the 45 degree skirt faces under
it (its sides, its corners, its end) on up to a flat top, which comes down to the deck along the nose's or the tail's
edge; its face toward the cone, which turns close behind it, leans back off the cone and holds a louvred vent.

The prow's: the owner drew it over the h57 views and an AI concept sheet, none to scale ("It sits on top of the
current front nose surface", docs/design/apollo-turret/refs/footplate-markup-15-2026-12-14.png,
footplate-markup-16-2026-12-14.png, shroud-concept-2026-12-14.png), keeping "the verydark metal front toe plate". On
the previews (2026-12-14 and 15): a flat top of one width ("I don't like how it narrows at the top"), no lip at the
nose, then "widen the shroud so it matches the footplate edges and continues those slopes" (renders h60pre_wide):
its top is 1.32 m wide and 0.43 m over the deck at the vent. Then "I want to do the same for the tail end"
(h60pre_tail) and "keep it and detail it": the rear block's deck is 0.70 m long and narrows 7 cm a side, so the same
rules gave a top 1.91 m wide and 0.16 m over the deck at its vent, which holds one louvre. Then the rear block's deck
came down to the nose's height ("shrink the back height down so the top of those feet at the front and rear are the
same height", h62): the tail's vent face keeps its height (TAIL_FACE) and its top runs steeper to the lowered edge,
widening from 1.89 m to 2.13 m as its sides stay on the skirt's slopes. A fold across the top that levelled the rear
slab with the nose's was turned down for this single slope (h62fold).

The decks' details are laid on them ("transfer and integrate all of the details that were underneath it to the
surface, try to keep a similar theme, but work it into the new shapes"): their seams run from the floor over the top
to the floor, each dark slab's outline runs up the skirt, over the top's edge and round the border line, and the
prow's deck recesses hang from its top's edges. The vent is "a mechanical vent of sorts with some simple structural
bits of sorts": louvres in a dark pocket, two straps across them. The dark slabs at the nose and the tail follow the
top ("I want the top of the verydark metal foot slabs to integrate better with the sloped top surfaces now, because
like at the back the new ramp cuts through it", 2026-12-15): their tops lie RAISE over it out to the border line
(capped).
"""
from collections.abc import Iterator
from dataclasses import dataclass, replace

import bmesh
from mathutils import Vector

from build_plate import (AXIS_MARK, BLOCK_SIDE, BOLT_INSET, BORDER_INSET, FOLD, NECK_SEAM, NOSE_CORNER,
                         PLATE_BEVEL, SKIRT, SOLID_TOLERANCE, STENCIL, SUNK_REACH, TAIL_CORNER, Borders, Corners,
                         DarkFace, Fall, HalfSpace, Plate, Round, Side, Surface, across_fall, add_convex, both_halves,
                         bracket_panel, cut_corners, cut_from_plate, deck_normal, deck_point, flipped, meet, meet3,
                         nose_corner_seams, prow_corner, rear_corner, seam_recess, skirt_bolts, skirt_of, skirt_seam,
                         tail_corner_seams)
from common import FOOTPRINT, add_prism, offset_poly_var, unique
from decals import (ACCESS_HATCH, ARROW, BOLT, DETAILS, DL, HANDLE_POCKET, HATCH_CHAMFER, HATCH_CUT, HATCH_RECESS,
                    HATCH_SLOT, HINGE, LINE_RECESS, LONG_RECESS, OVER_SEAM, SEAM_W, SEAMS, SIGNS, Decals)
from terminal import Terminal

ACROSS = Vector((1.0, 0.0, 0.0))
LONG_SIDE = 1               # the prow's long side, on the gun's left (outline edge)
LEAN = 0.27 / 0.58          # the vent's face leans back off the cone this far per metre up, as drawn
SINK = 0.03                 # the solid reaches this far under the deck; the union keeps what stands above it
DETAIL_PANEL = 1.84 * FOOTPRINT     # the strip panel as it ran until h63, from the neck's seam to this far ahead of
                            # it (where its line left the border on the deck): the side recesses sit at its middle
                            # (the owner's blue marks, h64)
STRIP_X = 0.55 * FOOTPRINT  # the strip lines run on the top this far from the centre line, as on the deck,
STRIP_RUN = 0.035           # and at the nose end turn in at 45 degrees from this far in from the top's edge
INNER_START = 0.29 * FOOTPRINT      # the panel they bound round the hatch starts this far ahead of the neck's seam:
                            # one line runs across it there, out at 45 degrees each way and on along the round of
                            # the top's edge to the neck's seam, and the strip lines end in its corners (the
                            # owner's markup, 2026-12-15,
                            # their mitre line across the corner between the line across and the turn out, h64, and
                            # "this panel seam edge needs to be on the edge of the shroud bend", h65)
EDGE_RUN = 0.06             # a line up a side and over the top's edge is laid flat with the top from this far down
                            # the side (up_and_over)
TAIL_FACE = 0.176           # the tail's vent face, as tall as it stood before the tail's edge came down (h61): the top
                            # runs from its top edge, steeper, down to that edge, and widens toward it
REAR_SEAM = 0.28 * FOOTPRINT        # the tail's seam, behind the deck's fold where the block's side begins: the
                            # owner's red line on the h30 straight-down view (refs/footplate-markup-10-2026-12-12.png)
REAR_BOX_X = 0.66 * FOOTPRINT       # the two lines on the tail's top from that seam back to the border line, from
                            # the centre line: they boxed the middle of the rear deck, from the ring to the border
                            # (drawn 0.66)
PROW_RECESS = 0.56          # the prow's recesses: the owner, they "should all be the same size (the smaller size of
                            # the 3)" (2026-12-12)
TAIL_RECESS = 0.70          # the tail's recess, against the border line: 1.00 m until the owner circled it, "should be
                            # shrunk like 30%"
TOP_BOLT = 0.075            # a bolt on the prow's top this far in from its side edge, beside each seam over the edge
CORNER_BOLT = 0.03          # a bolt inside each corner of the tail slab's border, this far along the border's side
# The vent, in its face's frame: across it, up it, out of it.
VENT_FRAME = (0.06, 0.07, 0.07)     # the face left round the pocket: at its foot, at its sides, at its top
VENT_DEPTH = 0.06
LOUVRE_PITCH = 0.045
LOUVRE_T = 0.01
LOUVRE_FALL = (-0.035, 0.06)        # a louvre falls this far down the face over this much of the pocket's depth, so
                                    # it sheds outward and hides the pocket's floor
LOUVRE_SHY = 0.003                  # its outer edge, inside the face
LOUVRE_CLEAR = 0.006                # the lowest louvre's outer edge, at least this far over the pocket's floor: touching
                                    # it sealed a void under the louvre
INTO = 0.01                         # a part reaches this far into what it stands on, so the union joins them
STRAP_U = 0.27 * FOOTPRINT          # two straps across the louvres, this far each side of the middle
STRAP_W = 0.07                      # a bolt head (45 mm) with room each side
STRAP_H = 0.018                     # proud of the face (under decals.RAISE / 2, so its bolts are light ones)
STRAP_PAST = 0.055                  # each end runs this far onto the face round the pocket, room for a bolt head
STRAP_ROUND = 0.004
STRAP_BOLT = 0.028                  # a bolt this far in from each end, over the face


def mirror(h: HalfSpace) -> HalfSpace:
    return HalfSpace(flipped(h.n, -1), h.d)


def over_edges(dec: Decals, shroud: "Shroud", pts: list[Vector], tips: tuple[bool, bool],
               ends_at: tuple[float, ...]) -> None:
    """A line laid on the top as if both sides were folded up into its plane, then wrapped over the top's side edges:
    what lies past an edge's round turns down onto that side, and what lies over the round onto its facets, the round's
    width unrolled so the band keeps its width. So a line can run along an edge on its round; laid flat on the top it
    had to stop short of it, and moved to the nearest point of the round (as a line crossing an edge is) its band would
    bunch up there. ends_at: the y of seams straight across the plate the line ends on."""
    faces = dec.seam(pts, shroud.top.n, tips=tips)
    bm, _ = dec.meshes[SEAMS]
    for side in (shroud.side, mirror(shroud.side)):
        faces = Round.of(shroud.top, side).wrap(bm, faces, ends_at)


def skirt_face(plate: Plate, edge: int) -> HalfSpace:
    """Under the plane of the skirt face over an outline edge (45 degrees)."""
    n = -plate.skirt_plane(edge, SKIRT)[0].normalized()
    return HalfSpace(n, n.dot(plate.foot[edge]))



def at_y(a: Vector, b: Vector, y: float) -> Vector:
    """The point of the line through a and b at y."""
    return a.lerp(b, (y - a.y) / (b.y - a.y))


@dataclass(frozen=True)
class VentFrame:
    """The vent's face: across it (the gun's left on the prow, its right on the tail, so the frame turns the same
    way on both), up it from the deck, out of it, and its height up the face."""
    origin: Vector
    across: Vector
    up: Vector
    out: Vector
    height: float

    def at(self, u: float, v: float, w: float = 0.0) -> Vector:
        return self.origin + self.across * u + self.up * v + self.out * w

    def toward(self, u: float, v: float, w: float) -> Vector:
        return (self.across * u + self.up * v + self.out * w).normalized()


@dataclass(frozen=True)
class Shroud:
    """A shroud's planes (outward normals): its top, its vent's face toward the cone, the side and the corner on the
    gun's left, its end at the nose or the tail, and its bottom under the deck. y_end: where the top comes down to
    the deck, along the end's edge; face_y: where the vent's face stands on the deck; way: 1 on the prow (the vent
    faces +y), -1 on the tail; name: its booleans' prefix."""
    plate: Plate
    name: str
    y_end: float
    face_y: float
    way: int
    top: HalfSpace
    face: HalfSpace
    side: HalfSpace
    corner: HalfSpace
    end: HalfSpace
    bottom: HalfSpace

    def faces(self) -> list[HalfSpace]:
        return [self.top, self.face, self.end, self.bottom, self.side, mirror(self.side), self.corner,
                mirror(self.corner)]

    def bounds(self) -> list[HalfSpace]:
        """Its half-spaces, every convex edge rounded as the plate's folds are."""
        out = self.faces() + self.top.rounded(self.face, PLATE_BEVEL)
        for side, corner in ((self.side, self.corner), (mirror(self.side), mirror(self.corner))):
            for a, b in ((self.top, side), (self.face, side), (self.top, corner), (side, corner)):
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
        """The top's half-width at the end's edge: where the side's foot meets it."""
        return self.side_x(self.y_end, self.plate.deck_z(self.y_end))

    def half_at(self, y: float) -> float:
        """The top's half-width at y: the prow's is one width all along, the tail's widens toward its end."""
        return self.side_x(y, self.top_z(y))

    def edge(self, y: float) -> Vector:
        """The top's side edge (gun's left)."""
        return self.on_top(self.half_at(y), y)

    def away(self) -> Vector:
        """Along the top, away from the cone."""
        n = self.top.n
        return Vector((0.0, -self.way * n.z, self.way * n.y)).normalized()

    def holds(self, y: float) -> bool:
        """Is y between the vent's face and the end's edge?"""
        return min(self.face_y, self.y_end) <= y <= max(self.face_y, self.y_end)

    def lifted(self, p: Vector) -> Vector:
        """A point of the deck under the shroud, carried up onto it: straight up onto the top; from the deck's fold
        up the side to the top's edge; from the fold's corner with the corner face to where the side, the corner
        and the top meet."""
        sign = 1 if p.x >= 0 else -1
        q = flipped(p, sign)
        if q.x <= self.half_at(q.y):
            return self.on_top(p.x, p.y)
        if abs(self.corner.n.dot(q) - self.corner.d) < SOLID_TOLERANCE:
            return flipped(meet3(self.side, self.corner, self.top), sign)
        return flipped(self.edge(q.y), sign)

    def edge_v(self, fall: Fall) -> float:
        """How far down a skirt face from its top fold the line fall (gun's left) meets the top's edge over it:
        negative, the side carrying the face on up."""
        start, n = fall.at(0.0), self.top.n
        return (self.top.d - n.dot(start)) / n.dot(fall.at(1.0) - start)

    def vent_frame(self) -> VentFrame:
        origin = deck_point(self.plate, 0.0, self.face_y)
        up = Vector((0.0, -LEAN * self.way, 1.0)).normalized()
        height = (self.top.d - self.top.n.dot(origin)) / self.top.n.dot(up)
        return VentFrame(origin, ACROSS * self.way, up, self.face.n, height)


def make_shroud(plate: Plate, name: str, ends: tuple[float, float], way: int,
                edges: tuple[int, int, int], face_height: float | None = None) -> Shroud:
    """A shroud from the end's edge (y) to the vent's face (y), on the skirt faces over the outline edges given: the
    side's, the corner's and the end's (gun's left). Its top holds the end's edge and runs level across; it holds the
    side's level-across direction too, so its edges run straight back at one width, unless face_height sets how tall
    the vent's face stands."""
    y_end, face_y = ends
    side_edge, corner_edge, end_edge = edges
    side = skirt_face(plate, side_edge)
    end_line = deck_point(plate, 0.0, y_end)
    if face_height is None:
        top = Vector((0.0, side.n.y, side.n.z)).normalized()
    else:
        up = Vector((0.0, -LEAN * way, 1.0)).normalized()
        run = deck_point(plate, 0.0, face_y) + up * face_height - end_line
        top = Vector((0.0, -run.z, run.y)) * (1 if run.y > 0 else -1)
        top.normalize()
    face = Vector((0.0, way, LEAN)).normalized()
    deck_up = deck_normal(plate, y_end)
    return Shroud(plate, name, y_end, face_y, way,
                  top=HalfSpace(top, top.dot(end_line)),
                  face=HalfSpace(face, face.dot(deck_point(plate, 0.0, face_y))),
                  side=side,
                  corner=skirt_face(plate, corner_edge),
                  end=skirt_face(plate, end_edge),
                  bottom=HalfSpace(-deck_up, -deck_up.dot(end_line - deck_up * SINK)))


def prow_shroud(plate: Plate) -> Shroud:
    return make_shroud(plate, "Prow", (plate.top[0].y, plate.y_neck), 1, (LONG_SIDE, NOSE_CORNER, plate.n - 1))


def tail_shroud(plate: Plate) -> Shroud:
    tail = plate.n // 2 - 1
    return make_shroud(plate, "Tail", (plate.top[tail].y, plate.top[BLOCK_SIDE].y), -1,
                       (BLOCK_SIDE, TAIL_CORNER, tail), TAIL_FACE)


def build_shroud(plate_ob, shroud: Shroud) -> None:
    bm = bmesh.new()
    add_convex(bm, shroud.bounds())
    cut_from_plate(plate_ob, bm, "Helper_" + shroud.name + "Shroud", shroud.name + "Shroud", 'UNION', material=0)


def top_border(shroud: Shroud, deck: Corners) -> Corners:
    """A dark slab's border corners on the shroud's top (gun's left), laid as the deck's (deck) were on the deck:
    BORDER_INSET in from the top's side edge where the slab's seam crosses it, then parallel to the top's corner edge
    to the end's border line. The deck's carried straight up left the slab's top a sliver at its seam, as the top's
    edges stand in from the deck's (the owner: "this upper corner on the rear tail cover piece needs to evenly cover
    the corner better", 2026-12-15)."""
    seam, end = deck
    start, run = shroud.edge(seam.y), shroud.edge(shroud.face_y) - shroud.edge(seam.y)
    inward = Vector((-run.y, run.x, 0.0)).normalized()
    if inward.x > 0:
        inward = -inward
    line = start + inward * BORDER_INSET
    on_seam = line + run * ((seam.y - line.y) / run.y)
    corner_edge = meet3(shroud.end, shroud.corner, shroud.top) - meet3(shroud.side, shroud.corner, shroud.top)
    plate = shroud.plate
    return deck_point(plate, on_seam.x, seam.y), deck_point(plate, *meet(on_seam, corner_edge, end, ACROSS))


def slab_borders(prow: Shroud, tail: Shroud) -> Borders:
    plate = prow.plate
    return Borders(top_border(prow, prow_corner(plate)), top_border(tail, rear_corner(plate)))


def lift_onto(p: Vector, shrouds: list[Shroud]) -> Vector:
    for shroud in shrouds:
        if shroud.holds(p.y) and abs(p.z - shroud.plate.deck_z(p.y)) < SOLID_TOLERANCE:
            return shroud.lifted(p)
    return p


def capped(patches: list[list[DarkFace]], shrouds: list[Shroud]) -> list[list[DarkFace]]:
    """The dark pads with every deck point under a shroud carried up onto it (Shroud.lifted): a slab's top then
    lies RAISE over the shroud's top out to the border line, its skirt faces run on up to the top's edges, and its
    walls, upright, stand where they stood."""
    out = []
    for patch in patches:
        faces = []
        for face in patch:
            points = [lift_onto(p, shrouds) for p in face.points]
            faces.append(replace(face, points=points))
        out.append(faces)
    return out


def vent_outline(frame: VentFrame, shroud: Shroud) -> list[tuple[float, float]]:
    """The pocket's mouth on the vent's face as (across, up), counter-clockwise: foot, sides, top."""
    def half(v: float) -> float:
        p = frame.at(0.0, v)
        return shroud.side_x(p.y, p.z)

    face = [(-half(0.0), 0.0), (half(0.0), 0.0), (half(frame.height), frame.height),
            (-half(frame.height), frame.height)]
    bottom, sides, top = VENT_FRAME
    return offset_poly_var(face, [bottom, sides, top, sides])


def vent_walls(frame: VentFrame, vent: list[tuple[float, float]], reach: float) -> list[HalfSpace]:
    """Inside the pocket's four walls, each moved reach out into the solid round it."""
    walls = []
    for (u0, v0), (u1, v1) in zip(vent, vent[1:] + vent[:1]):
        n = frame.toward(v1 - v0, u0 - u1, 0.0)
        walls.append(HalfSpace(n, n.dot(frame.at(u0, v0)) + reach))
    return walls


def louvres(frame: VentFrame, vent: list[tuple[float, float]]) -> Iterator[list[HalfSpace]]:
    floor_v, top_v = vent[0][1], vent[2][1]
    count = max(1, round((top_v - floor_v) / LOUVRE_PITCH))
    pitch = (top_v - floor_v) / count
    fall = Vector(LOUVRE_FALL).normalized()
    across = frame.toward(0.0, fall.y, -fall.x)
    held = vent_walls(frame, vent, INTO) + [
        HalfSpace(-frame.out, -frame.out.dot(frame.at(0.0, 0.0, -VENT_DEPTH - INTO))),
        HalfSpace(frame.out, frame.out.dot(frame.at(0.0, 0.0, -LOUVRE_SHY)))]
    drop = (-fall.x * (VENT_DEPTH / 2 - LOUVRE_SHY) + LOUVRE_T / 2) / fall.y
    lift = max(0.0, drop + LOUVRE_CLEAR - pitch / 2)
    for k in range(count):
        mid = across.dot(frame.at(0.0, floor_v + lift + pitch * (k + 0.5), -VENT_DEPTH / 2))
        yield held + [HalfSpace(across, mid + LOUVRE_T / 2), HalfSpace(-across, -mid + LOUVRE_T / 2)]


def strap_ends(vent: list[tuple[float, float]]) -> tuple[float, float]:
    return vent[0][1] - STRAP_PAST, vent[2][1] + STRAP_PAST


def straps(frame: VentFrame, vent: list[tuple[float, float]]) -> Iterator[list[HalfSpace]]:
    low, high = strap_ends(vent)
    for u in (-STRAP_U, STRAP_U):
        top = HalfSpace(frame.out, frame.out.dot(frame.at(u, low, STRAP_H)))
        mid = frame.across.dot(frame.at(u, low))
        sides = [HalfSpace(frame.across, mid + STRAP_W / 2), HalfSpace(-frame.across, -mid + STRAP_W / 2),
                 HalfSpace(frame.up, frame.up.dot(frame.at(u, high))),
                 HalfSpace(-frame.up, -frame.up.dot(frame.at(u, low)))]
        rounds = [r for side in sides for r in top.rounded(side, STRAP_ROUND)]
        yield [top, HalfSpace(-frame.out, -frame.out.dot(frame.at(u, low, -INTO)))] + sides + rounds


def build_vent(plate_ob, shroud: Shroud) -> None:
    """The pocket cut into the vent's face (dark, as every cut into the plate), then the louvres (dark) and the
    straps (the plate's own colour) joined to it, each set by its own boolean: no two solids in one boolean may
    overlap (cut_from_plate), and the straps cross the louvres."""
    frame = shroud.vent_frame()
    vent = vent_outline(frame, shroud)
    pocket = bmesh.new()
    add_prism(pocket, [frame.at(u, v) for u, v in vent], frame.out, VENT_DEPTH + SUNK_REACH, lift=-VENT_DEPTH)
    before = shroud.name + "VentPocket"
    cut_from_plate(plate_ob, pocket, "Helper_" + before, before, after=shroud.name + "Shroud")
    for part, material, parts in (("VentLouvres", 1, louvres(frame, vent)), ("VentStraps", 0, straps(frame, vent))):
        bm = bmesh.new()
        for bounds in parts:
            add_convex(bm, bounds)
        name = shroud.name + part
        cut_from_plate(plate_ob, bm, "Helper_" + name, name, 'UNION', material, after=before)
        before = name


def over_top(shroud: Shroud, fall: Fall) -> list[Vector]:
    """A seam from the floor up a skirt face along fall (straight across the plate), on up the side and over the
    top to the centre line (gun's left; up_and_over carries it down the other side to the floor)."""
    y = fall.at(0.0).y
    return fall.to_floor()[::-1] + [shroud.edge(y), shroud.on_top(0.0, y)]


def slab_outline(shroud: Shroud, fall: Fall, corners: list[Vector]) -> list[Vector]:
    """A dark slab's outline: from the floor up the skirt along its seam's fall, on up the side and over the top's
    edge to the border line, round the border's corners (deck points) and across to the centre line (gun's left;
    up_and_over carries it down the other side to the floor), as one line."""
    left = fall.to_floor()[::-1] + [shroud.edge(corners[0].y)] + [shroud.lifted(p) for p in corners]
    return left + [shroud.on_top(0.0, corners[-1].y)]


def up_and_over(dec: Decals, surface: Surface, shroud: Shroud, left: list[Vector], tip: bool = False,
                across: bool = True) -> None:
    """A line from the floor up a side to the top's edge (left[2], gun's left) and on over the top: up the side to
    EDGE_RUN below the edge laid on the mesh (Side.over_folds), each side's; from there over the edge and on along
    the top laid flat with the top, the side unfolded into it, and wrapped over the edge's round (over_edges), so its
    band keeps its width over the round. Draped over the round, which a line straight across the plate crosses at a
    slant where the top slopes, its pieces on the facets showed a light wedge across it (h69, the tail's rear
    seam). across: the line runs on across the centre line and down the other side (both_halves); else each side's
    is its own line, ending in a point if tip says so."""
    corner = left[2]
    back = left[1] - corner
    below = corner + back.normalized() * min(EDGE_RUN, back.length / 2)
    for sign in (1, -1):
        Side(dec, surface, sign).over_folds(left[:2] + [below])
    top = [Round.of(shroud.top, shroud.side).flat(below)]
    for p in left[2:]:
        if (p - top[-1]).length > 1e-6:
            top.append(p)
    if across:
        over_edges(dec, shroud, both_halves(top), (False, False), ())
        return
    for sign in (1, -1):
        over_edges(dec, shroud, [flipped(p, sign) for p in top], (False, tip), ())


def seam_bolts(side: Side, shroud: Shroud, falls: list[Fall]) -> None:
    """Bolts on falls beside a seam: the skirt's two rows under the line along the old fold (fold_line), and one
    under the top's edge where the side over that line is tall enough to hold it."""
    skirt_bolts(side, falls)
    for fall in falls:
        v = shroud.edge_v(fall) + FOLD + BOLT_INSET
        if v <= -BOLT_INSET:
            side.bolt(fall.at(v))


def fold_line(side: Side, shroud: Shroud, edge: tuple[Vector, Vector], stops: list[Vector]) -> None:
    """A line along the side where the deck's fold ran before the shroud carried the skirt face on up (the owner:
    "seam lines where the top of the plate used to be located running along the sides longways on the shroud",
    2026-12-15): along edge (that fold's deck corners, gun's left, the vent's end second) from stops[0], on the dark
    slab's outline, through each seam crossing it (stops[1:]) to the corner where the vent's face meets the side and
    the deck (wrap_end). It ends in a point on each seam, so it is one piece between each two. It parts the shroud
    from the footplate: a gap (Decals.gaps). Until h92 it stopped 4 mm short of the round between the side and the
    face (the owner, of look test H: "this seam stops before the corner so it looks bad")."""
    face, nrm = shroud.face, shroud.side.n
    start, run = edge[0], edge[1] - edge[0]
    pts = stops + [start + run * ((face.d - face.n.dot(start)) / face.n.dot(run))]
    plane = shroud.side if side.sign == 1 else mirror(shroud.side)
    with side.dec.gaps():
        for k in range(len(pts) - 2):
            side.seam(pts[k:k + 2], nrm, tips=(True, True), onto=SEAM_W)
        wrap_end(side, Round.of(plane, face), side.m(pts[-2]), side.m(pts[-1]))


def wrap_end(side: Side, bend: Round, start: Vector, corner: Vector) -> None:
    """A fold line's last piece, from start to corner (on the sharp edge between the side and the vent's face, at the
    deck's height), laid flat with the side on to where bend's round meets the face: its band's upper half wrapped over
    the round (Round.wrap), so it runs round the corner onto the face; its lower half, under the deck's height, where
    the side runs on into the next skirt and not round the corner, stopping where the round begins. Draped over the
    corner, where the round, the deck and that skirt meet, its end broke into slivers; its lower half run on to the
    skirts' valley broke up there too (h92)."""
    dec = side.dec
    material = dec.line_material()
    way = (corner - start).normalized()
    ws = bend.offsets()
    end = corner + way * (ws[-1] / way.dot(bend.out))
    with dec.uncut():
        faces = dec.seam([start, end], bend.normals[0], tips=(True, False), cuts=(None, bend.axis), onto=SEAM_W)
    bm, _ = dec.meshes[material]
    down = bend.normals[0].cross(way)
    down = down if down.z < 0 else -down
    for co, no in ((corner, down), (bend.edge + bend.out * ws[0], bend.out)):
        geom = unique(v for f in faces for v in f.verts) + unique(e for f in faces for e in f.edges) + faces
        cut = bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-6, plane_co=co, plane_no=no)
        faces = [g for g in cut["geom"] if isinstance(g, bmesh.types.BMFace)]
    upper = [f for f in faces if (f.calc_center_median() - corner).dot(down) < 0]
    lower = [f for f in faces if f not in upper]
    bmesh.ops.delete(bm, geom=[f for f in lower if (f.calc_center_median() - bend.edge).dot(bend.out) > ws[0]],
                     context='FACES')
    lower = [f for f in lower if f.is_valid]
    middle = [e for e in unique(e for f in upper for e in f.edges) if any(g in lower for g in e.link_faces)]
    bmesh.ops.split_edges(bm, edges=middle)        # the halves part along the middle, so only the upper one bends
    upper = level(bm, bend, upper, Line(corner, way))
    dec.cut_holes(material, bend.wrap(bm, upper, ()) + lower)


@dataclass(frozen=True)
class Line:
    at: Vector
    way: Vector


def level(bm: bmesh.types.BMesh, bend: Round, faces: list, middle: Line) -> list:
    """The faces of a band laid flat past bend's edge, cut on its folds' offsets and slid along its axis so the band's
    middle keeps one height round the round. Carried round as laid (Round.wrap), a point keeps its distance along the
    round's axis, which leans: the fold lines' ends sank under the deck as they went round the vents' corners, up to
    2.4 mm at the face (the export's decal check of look test I, h92). Returns the faces after the cuts."""
    ws = bend.offsets()
    for w in ws:
        geom = unique(v for f in faces for v in f.verts) + unique(e for f in faces for e in f.edges) + faces
        cut = bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-6, plane_co=bend.edge + bend.out * w, plane_no=bend.out)
        faces = [g for g in cut["geom"] if isinstance(g, bmesh.types.BMFace)]
    rel = middle.at - bend.edge
    lean = middle.way.dot(bend.axis) / middle.way.dot(bend.out)

    def height(w: float) -> float:
        """The height of the band's middle w out from the edge, carried round."""
        return bend.at(w, 0.0).z + bend.axis.z * (rel.dot(bend.axis) + (w - rel.dot(bend.out)) * lean)

    base = height(ws[0])
    for v in unique(v for f in faces for v in f.verts):
        w = (v.co - bend.edge).dot(bend.out)
        if w > ws[0]:
            v.co += bend.axis * ((base - height(w)) / bend.axis.z)
    return faces


def rear_seam_y(plate: Plate) -> float:
    return plate.top[BLOCK_SIDE].y + REAR_SEAM


def tail_terminal(tail: Shroud) -> Terminal:
    """The terminal panel, centred on the rear seam on the tail's top, its screen's top edge toward the cone."""
    return Terminal(tail.on_top(0.0, rear_seam_y(tail.plate)), tail.top.n, -tail.away())


def fold_recess(side: Side, shroud: Shroud, fold: tuple[Vector, Vector], y: float) -> None:
    """A recess against the line along the old fold (fold_line, gun's left), centred at y, on the side above it (the
    owner moved them there from under the top's edge, 2026-12-15)."""
    along = (fold[1] - fold[0]).normalized()
    up = shroud.side.n.cross(along)
    if up.z < 0:
        up = -up
    seam_recess(side, at_y(*fold, y), along, up, PROW_RECESS, shroud.side.n)


def axis_arrow(dec: Decals, centre: Vector, nrm: Vector) -> None:
    """The white triangle centred at centre on the centre line of a face with normal nrm, pointing to the gun's
    front (-Y): on both shrouds' tops and under the plate (the owner: "I want the little white arrows pointing to
    the front of the gun too", 2026-12-15; until h71 each pointed at the turning axis, as it stood beside the dark
    ring)."""
    base = AXIS_MARK[0]
    depth = base * (ARROW[2] - ARROW[0]) / (ARROW[3] - ARROW[1])      # Atlas2 is square: box ratio = pixel ratio
    dec.quad(SIGNS, centre, nrm, Vector((0.0, 1.0, 0.0)), depth, base, ARROW)     # the piece points to -U


def hatch(dec: Decals, at, nrm: Vector, up: Vector) -> None:
    """The prow's hatch, as it was on the deck, at(a, left) a point a metres down the top from its start: a slot
    into each cut corner, a recess against its side nearest the cone, ACCESS 01, and two hinges over its front side.
    Its outline is a gap (Decals.gaps)."""
    across, along = ACCESS_HATCH
    side = across / 2
    with dec.gaps():
        dec.loop([at(0.0, side), at(along, side), at(along, -side), at(0.0, -side)], nrm, cut=HATCH_CUT,
                 small=HATCH_CHAMFER)
    inset, length, width = HATCH_SLOT
    for a, da in ((0.0, 1), (along, -1)):
        for left, dl in ((side, -1), (-side, 1)):
            dec.slot(at(a + da * inset, left + dl * inset), nrm, at(a + da, left + dl) - at(a, left), length, width)
    dec.text(at(along / 2, 0.0), nrm, up, "ACCESS 01", STENCIL)
    reach = HATCH_RECESS / 2
    dec.recess(at(0.0, reach), at(0.0, -reach), at(along, 0.0) - at(0.0, 0.0), nrm, LONG_RECESS, LINE_RECESS)
    offset, hinge_w, hinge_h = HINGE
    for left in (offset, -offset):
        dec.quad(DETAILS, at(along, left), nrm, ACROSS, hinge_w, hinge_h, HANDLE_POCKET, lift=DL + OVER_SEAM)


def vent_decals(dec: Decals, shroud: Shroud) -> None:
    """A bolt near each end of each strap."""
    frame = shroud.vent_frame()
    low, high = strap_ends(vent_outline(frame, shroud))
    for u in (-STRAP_U, STRAP_U):
        for v in (low + STRAP_BOLT, high - STRAP_BOLT):
            dec.bolt(frame.at(u, v, STRAP_H), frame.out, BOLT, DETAILS, square_to=ACROSS)


def prow_decals(dec: Decals, surface: Surface, prow: Shroud, corners: Corners) -> None:
    """The prow, its deck's and its long sides' lines carried onto the shroud: the nose slab's outline (the long
    side's seam behind the corner bevel, over the top's edge and round the border line); the seam straight ahead
    down the nose's skirt to the border's corner; the neck's seam from floor to floor; on each side the strip line,
    from the floor midway between the bracket's end and the slab's seam, up the side, over the top's edge, in at 45
    degrees and back along the top to INNER_START ahead of the neck's seam; there one line across the top, out at 45
    degrees each way and on along the round of the top's edge to the neck's seam, the strip lines ending in its
    corners (the owner: "I
    want more interesting seam lines on the front like we used to have", then their markup of h63, 2026-12-15); the
    line along the old fold (fold_line), a recess against it on each side; bolts beside the seams that run up the
    sides, near the foot and under the top's edge, and on the top beside the slab's outline; on the top the triangle
    just ahead of the neck's seam, the hatch centred in the panel the strip lines bound, and the nose's recess
    against the slab's border line; and the vent."""
    plate = prow.plate
    whole = Side(dec, surface, 1)
    flank = skirt_of(plate, LONG_SIDE)
    cut_rear, cut_front = corners
    nose_seam, long_seam = nose_corner_seams(plate, corners)
    neck_y = plate.y_neck - NECK_SEAM
    detail_y = neck_y - DETAIL_PANEL
    neck = across_fall(flank, neck_y)
    up_and_over(dec, surface, prow, slab_outline(prow, long_seam, [cut_rear, cut_front]))
    up_and_over(dec, surface, prow, over_top(prow, neck))
    strip_y = (min(p.y for p in bracket_panel(plate).line()) + cut_rear.y) / 2
    inner_y = neck_y - INNER_START
    half = prow.half()
    turn = half - STRIP_RUN
    panel_end = strip_y + turn - STRIP_X
    to_inner = cut_corners([prow.edge(strip_y), prow.on_top(turn, strip_y), prow.on_top(STRIP_X, panel_end),
                            prow.on_top(STRIP_X, inner_y)])
    strip = across_fall(flank, strip_y).to_floor()[::-1] + to_inner
    out = [cut_corners([prow.on_top(s * STRIP_X, inner_y), prow.on_top(s * half, inner_y + half - STRIP_X),
                        prow.on_top(s * half, neck_y)]) for s in (-1, 1)]
    over_edges(dec, prow, out[0][::-1] + out[1], (True, True), (neck_y,))
    up_and_over(dec, surface, prow, strip, tip=True, across=False)
    fold = (plate.top[LONG_SIDE], plate.top[LONG_SIDE + 1])
    for sign in (1, -1):
        side = Side(dec, surface, sign)
        fold_line(side, prow, fold, [long_seam.at(0.0), at_y(*fold, strip_y), neck.at(0.0)])
        fold_recess(side, prow, fold, (neck_y + detail_y) / 2)
        skirt_seam(side, nose_seam, [prow.lifted(cut_front)], tip=True)
        for fall in (neck, long_seam):
            seam_bolts(side, prow, [fall.beside(-BOLT_INSET), fall.beside(BOLT_INSET)])
        side.bolt(prow.on_top(half - TOP_BOLT, cut_rear.y + BOLT_INSET))
    start, away = prow.on_top(0.0, neck_y), prow.away()
    axis_arrow(dec, start + away * AXIS_MARK[1], prow.top.n)
    near, far = ((prow.on_top(0.0, y) - start).length for y in (inner_y, panel_end))
    first = start + away * ((near + far - ACCESS_HATCH[1]) / 2)
    hatch(dec, lambda a, left: first + away * a + ACROSS * left, prow.top.n, -away)
    seam_recess(whole, prow.on_top(0.0, cut_front.y), ACROSS, -away, PROW_RECESS, prow.top.n)
    vent_decals(dec, prow)


def tail_decals(dec: Decals, surface: Surface, tail: Shroud, corners: Corners) -> None:
    """The tail, its deck's and its block sides' lines carried onto the shroud: the tail slab's outline (the
    block's seam ahead of the corner bevel, over the top's edge and round the border line); the seam straight back
    down the tail's skirt to the border's corner; the rear seam from floor to floor, stopping at the terminal's
    recess; the line along the old fold (fold_line); their bolts as on the deck (the rear seam's on its near side, the
    slab seam's on its far side, one centred between them: the owner, of the pairs there, "a few bolts too close to
    each other inside a panel", 2026-12-12); a bolt inside each of the border's corners; on the top two lines from the
    rear seam back to the border line, the triangle between the terminal and the tail's recess against the border
    line; and the vent."""
    plate = tail.plate
    whole = Side(dec, surface, 1)
    block = skirt_of(plate, BLOCK_SIDE)
    cut_front, cut_rear = corners
    block_seam, tail_seam = tail_corner_seams(plate, corners)
    rear_y = rear_seam_y(plate)
    rear = across_fall(block, rear_y)
    up_and_over(dec, surface, tail, slab_outline(tail, block_seam, [cut_front, cut_rear]))
    up_and_over(dec, surface, tail, over_top(tail, rear))
    between = Fall(block, (rear.u + block_seam.u) / 2, (rear.lean + block_seam.lean) / 2)
    fold = (plate.top[TAIL_CORNER], plate.top[BLOCK_SIDE])
    for sign in (1, -1):
        side = Side(dec, surface, sign)
        fold_line(side, tail, fold, [block_seam.at(0.0), rear.at(0.0)])
        skirt_seam(side, tail_seam, [tail.lifted(cut_rear)], tip=True)
        for falls in ([rear.beside(-BOLT_INSET)], [block_seam.beside(BOLT_INSET)], [between]):
            seam_bolts(side, tail, falls)
        side.bolt(tail.on_top(cut_front.x - BOLT_INSET, cut_front.y - CORNER_BOLT))
        side.bolt(tail.on_top(cut_rear.x - CORNER_BOLT, cut_rear.y - BOLT_INSET))
        side.seam([tail.on_top(REAR_BOX_X, rear_y), tail.on_top(REAR_BOX_X, cut_rear.y)], tail.top.n,
                  tips=(True, True))
    terminal, away = tail_terminal(tail), tail.away()
    recess_edge = (tail.on_top(0.0, cut_rear.y) - terminal.centre).dot(away) - LONG_RECESS.depth(TAIL_RECESS)
    axis_arrow(dec, terminal.centre + away * ((terminal.reach() + recess_edge) / 2), tail.top.n)
    seam_recess(whole, tail.on_top(0.0, cut_rear.y), ACROSS, -away, TAIL_RECESS, tail.top.n)
    vent_decals(dec, tail)


def shroud_decals(dec: Decals, surface: Surface, prow: Shroud, tail: Shroud, borders: Borders) -> None:
    prow_decals(dec, surface, prow, borders.prow)
    tail_decals(dec, surface, tail, borders.tail)
