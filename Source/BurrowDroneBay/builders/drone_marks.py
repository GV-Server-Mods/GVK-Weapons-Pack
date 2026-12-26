"""The drone's decals: panel lines, bolts, hatches and small signs, all on vanilla atlases."""
import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass

from mathutils import Vector

from bay_shapes import clip
from common import Part, Point2, chamfered, shrink
from decals import LONG_BAR_M, Box, DrapedDecals, Frame, in_proportion, piece
from drone_hull import Skin
from drone_size import FIN_CANT_DEG, HALF_SPAN, at, lead_y, points, wing_z
from seams import CHAMFER, LINE_W, line_uv

SLIT_M = 0.013                      # how wide the thin black slits are
BOLT_M = 0.032                      # smaller than the box's 45 mm: Keen's largest on a small block
DETAILS, SIGNS, METAL = "Atlas3_Darker", "Atlas2", "Atlas4_Chrome"
RAIL = 4                            # bright metal with a dark line along each edge
TABS, TAB = "Atlas3_Chrome", 16     # a tab with a hex socket bolt, round at its far end
TAB_OVER = 1.10                     # how much wider than the rail
SLATS_U, SLATS_V = (0.71168, 0.78883), (0.578, 0.659)           # the upper bank of slots in Atlas3 #24, seven of them, without its frame
SLATS = 7
SLATS_PX = (158.0, 2048.0)          # how wide that is on the sheet, and the sheet
SLATS_M = 0.284                     # how long seven slots run on the drone, as the concept's vents have them
HAIR = 0.0002                       # metres: keeps a pattern off its seam
HINGE_M = 0.032                     # how much seam one hinge takes
HINGE = 27                          # a pin across a pocket, the pin in line with the seam
TOP = Frame(Vector((0, 0, 0)), Vector((1, 0, 0)), Vector((0, 1, 0)))
BOTTOM = Frame(Vector((0, 0, 0)), Vector((-1, 0, 0)), Vector((0, 1, 0)))
STEEP = 0.25                        # lines cross the belly ridge's steep sides too
RIM_CUT = 0.0052                    # metres: the cut along the hull's hard edges; the paint reaches this far round
RIM_IN = 0.030                      # metres: this far in from the rim, a line that goes round it changes board
UP = Vector((0, 0, 1))
FORWARD, BACKWARD = Vector((0.58, 0.81, 0)), Vector((0, -1, 0))
Way = Callable[..., list[Point2]]


def board(x: float, y: float, below: bool = False, turn_deg: float = 0.0) -> Frame:
    """A drawing board over (or under) a point of the wing, turned about the vertical."""
    side = -1.0 if below else 1.0
    a = math.radians(turn_deg)
    return Frame(Vector((x, y, 0)), Vector((side * math.cos(a), side * math.sin(a), 0)),
                 Vector((-math.sin(a), math.cos(a), 0)))


@dataclass(frozen=True)
class Crossing:
    """Where a line goes round the hull's rim: a place on it, and the way out."""
    place: Vector
    out: Vector

    def inside(self, by: float) -> Point2:
        """A place on the line this far in from the rim; below zero it lies past it."""
        spot = self.place - self.out * by
        return spot.x, spot.y


def crossing(skin: Skin, inside: Sequence[float], towards: Vector) -> Crossing:
    """The rim square ahead of a place inside the hull."""
    normal = skin.tree.ray_cast(Vector(inside), towards)[1]
    out = Vector((normal.x, normal.y, 0)).normalized()
    return Crossing(skin.tree.ray_cast(Vector(inside), out)[0], out)


def round_rim(part: Part, skin: Skin, spot: Crossing, below: float) -> None:
    """Carry a top line round the hull's rim, and on underneath for this far in: one board looks down on to the rim, one up at it, and
    they meet halfway down it, on flat ground. The far ends are cut to the skin's slope along the rim, to meet the lines there."""
    drape, right = DrapedDecals(part, skin.bm, skin.materials), UP.cross(spot.out)
    for way, height, by in ((1, skin.top, RIM_IN), (-1, skin.bottom, below)):
        up = (spot.out + UP * way).normalized().cross(right)
        x, y = spot.inside(by)
        half = way * LINE_W / 2             # the lower board's line runs down it, the upper one's up
        corners = [(x + right.x * off, y + right.y * off) for off in (half, -half)]
        reach = [(Vector((*corner, height(*corner))) - spot.place).dot(up) for corner in corners]
        outline = [(-half, 0.0), (half, 0.0), (half, reach[0]), (-half, reach[1])]
        drape.drape(Frame(spot.place, right, up), outline, [line_uv(way * b, -way * a) for a, b in outline], None, facing=0.5)


@dataclass(frozen=True)
class Band:
    """A pattern that repeats along a strip."""
    material: str
    box: Box
    tile: float                     # metres of strip one repeat covers
    parts: int = 1                  # it may end after any of this many equal parts


class Marks:
    """The drone's decal vocabulary: lines, one bolt size, hatches with corner slots, as on the Anubis."""

    def __init__(self, part: Part, skin: Skin, below: bool = False) -> None:
        self.drape = DrapedDecals(part, skin.bm, skin.materials)
        self.below = below
        self.frame = BOTTOM if below else TOP
        self.turn = 17.0
        self.outlines: list[tuple[list[Point2], bool]] = []

    def line(self, outline: Sequence[Point2], closed: bool = False) -> None:
        """Note a panel line; finish() lays them all."""
        self.outlines.append(([(-x, y) for x, y in reversed(outline)] if self.below else list(outline), closed))

    def finish(self) -> None:
        self.drape.lines(self.frame, self.outlines, facing=STEEP if self.below else 0.35)

    def put(self, x: float, y: float, width: float, number: int, material: str = DETAILS, turn: float = 0.0) -> None:
        """One atlas piece at its own proportions."""
        self.drape.quad(board(x, y, self.below, turn), in_proportion(material, number, width), material, piece(material, number))

    def bolt(self, x: float, y: float) -> None:
        """One bolt head at a turn of its own."""
        self.turn = (self.turn * 7.3 + 41.0) % 360.0
        self.put(x, y, BOLT_M, 14, turn=self.turn)

    def bolts(self, start: Point2, end: Point2, count: int) -> None:
        for i in range(count):
            t = i / (count - 1)
            self.bolt(start[0] + (end[0] - start[0]) * t, start[1] + (end[1] - start[1]) * t)

    def louvre(self, inner: Point2, outer: Point2, half: float) -> None:
        """A long vent between two points: one unbroken row of slots across it, in a seam."""
        tall = 2 * half / SLATS_M * SLATS_PX[0] / SLATS_PX[1]                # as much of the slots' length as keeps their proportions
        low = (sum(SLATS_V) - tall) / 2
        if low < SLATS_V[0]:
            raise ValueError("the vent is too wide for its slots")
        self._band(inner, outer, half, Band(DETAILS, (SLATS_U[0], low, SLATS_U[1], low + tall), SLATS_M, SLATS))

    def rail(self, start: Point2, end: Point2, half: float) -> None:
        """A bright metal rail between two points, held by a bolted tab at either end."""
        box, way = piece(METAL, RAIL), (Vector(end) - Vector(start)).normalized()
        width, long = in_proportion(TABS, TAB, 2 * half * TAB_OVER)
        turn = math.degrees(math.atan2(way.y, way.x)) - 90
        for place, out in ((Vector(start), -way), (Vector(end), way)):
            middle = place - out * long / 2
            self.put(middle.x, middle.y, width, TAB, TABS, turn + (0 if out == way else 180))
        inner = [tuple(place + way * by) for place, by in ((Vector(start), long + HAIR), (Vector(end), -long - HAIR))]
        self._band(*inner, half, Band(METAL, box, 2 * half * (box[2] - box[0]) / (box[3] - box[1])), framed=False)

    def _band(self, start: Point2, end: Point2, half: float, band: Band, framed: bool = True) -> None:
        """A pattern along a strip between two points, right up to a seam of its own if it is framed."""
        a, b = sorted((Vector(start), Vector(end)), key=lambda p: p.x)
        middle, way = (a + b) / 2, (b - a).normalized()
        long, edge = (b - a).length / 2, half + LINE_W / 2
        field = [(-long, -half), (long, -half), (long, half), (-long, half)]
        if framed:
            rim = chamfered(-long - LINE_W / 2, -edge, long + LINE_W / 2, edge, CHAMFER)
            self.line([tuple(middle + way * x + way.orthogonal() * y) for x, y in rim], closed=True)
            field = shrink(rim, LINE_W / 2 + HAIR)
        parts = round(2 * long / band.tile * band.parts)
        step, (u0, v0, u1, v1) = 2 * long / parts * band.parts, band.box
        frame = board(middle.x, middle.y, self.below, math.degrees(math.atan2(way.y, way.x)))
        for k in range(math.ceil(parts / band.parts)):
            left = -long + k * step
            tile = clip(clip(field, (left, 0), (1, 0)), (left + step, 0), (-1, 0))
            uvs = [(u0 + (x - left) / step * (u1 - u0), v0 + (y + half) / (2 * half) * (v1 - v0)) for x, y in tile]
            self.drape.drape(frame, tile, uvs, band.material)

    def panel(self, outline: Sequence[Point2], hinges: Sequence[float], side: int = 0, closed: bool = True) -> None:
        """A hinged panel: a seam round it, broken by hinges at these fractions of one of its sides."""
        a, b = Vector(outline[side]), Vector(outline[(side + 1) % len(outline)])
        way = (b - a).normalized()
        gaps = [tuple(tuple(a.lerp(b, t) + way * off) for off in (-HINGE_M / 2, HINGE_M / 2)) for t in hinges]
        before, after = list(outline[:side + 1]), list(outline[side + 1:])
        if closed:
            self.line([gaps[-1][1], *after, *before, gaps[0][0]])
        else:
            self.line([*before, gaps[0][0]])
            self.line([gaps[-1][1], *after])
        for (_, start), (stop, _) in zip(gaps, gaps[1:]):
            self.line([start, stop])
        for t in hinges:
            place = a.lerp(b, t)
            self.put(place.x, place.y, HINGE_M, HINGE, turn=math.degrees(math.atan2(way.y, way.x)))

    def hatch(self, x: float, y: float, size: Point2) -> None:
        """An access hatch: cut-corner line and a black slot pointing into each corner."""
        w, h = size[0] / 2, size[1] / 2
        self.line([(x + a, y + b) for a, b in chamfered(-w, -h, w, h, 0.06)], closed=True)
        for a, b in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            self.put(x + a * (w - 0.075), y + b * (h - 0.075), 0.034, 15, turn=-45.0 * a * b)


def _sided(side: int) -> tuple[Way, Callable[[float, float], Point2]]:
    """Right-wing half-span coordinates to metres on either side: for lines, and for single spots."""
    def way(*pairs: Point2) -> list[Point2]:
        return [(side * x, y) for x, y in points(*pairs)]

    def spot(x: float, y: float) -> Point2:
        px, py = at(x, y)
        return side * px, py
    return way, spot


def body_marks(part: Part, skin: Skin) -> None:
    top, under = Marks(part, skin), Marks(part, skin, below=True)
    px, py = at(*OUTER_END)
    ends = [crossing(skin, (side * px, py, -0.020), Vector((0, 1, 0))) for side in (-1, 1)]
    for end in ends:
        round_rim(part, skin, end, RIM_CUT)
    top.line([ends[0].inside(RIM_IN), *((-x, y) for x, y in reversed(OUTER_LINE)), *OUTER_LINE, ends[1].inside(RIM_IN)])
    x, y = at(0, 0.280)
    top.line([(x + a, y + b) for a, b in chamfered(-0.155, -0.235, 0.155, 0.235, 0.045)], closed=True)
    top.put(x, y + 0.140, 0.210, 41, SIGNS)
    for side in (1, -1):
        ahead = Vector((side * FORWARD.x, FORWARD.y, 0))
        px, py = at(0.2650, 0.955)
        nose = crossing(skin, (side * px, py, -0.025), ahead)
        px, py = at(0.3600, 0.8900)
        wing = crossing(skin, (side * px, py, -0.025), ahead)
        round_rim(part, skin, nose, RIM_CUT)
        round_rim(part, skin, wing, RIM_IN)
        _wing_top(top, side, nose, wing)
        _hinged_panels(top, side, part, skin)
        _wing_under(under, side, wing)
    top.panel(points((-0.058, 0.166), (0.058, 0.166), (0.058, 0.088), (-0.058, 0.088)), (0.22, 0.78))
    _ridge(under)
    top.line([(-x, y) for x, y in reversed(DECK_LINE)] + DECK_LINE)
    top.finish()
    under.finish()


OUTER_LINE = points((0.122, 0.392), (0.2005, 0.765), (0.193, 0.875), (0.178, 0.958))     # from the deck round the windows towards the front edge
OUTER_END = (0.166, 1.030)
VENT_INNER, VENT_OUTER, VENT_HALF = (0.142, 0.3290), (0.545, 0.3420), 0.0385          # the vent across each wing root
VENT_BELOW = ((0.1995, 0.4350), (0.545, 0.4350))                 # the one underneath: close behind the seam from hinge to hinge, to leave the engine its long ramp
DECK_LINE = points((0.108, 0.640), (0.1922, 0.7259))


def _wing_top(marks: Marks, side: int, nose: Crossing, wing: Crossing) -> None:
    """The body's top: the outer panel line, the vent's border with its jog, the edge line, slots and signs."""
    way, spot = _sided(side)
    marks.line(way((0.1973, 0.812), (0.1655, 0.838), (0.1214, 0.8337)))                                 # to the side window's corner
    marks.line([*way((0.2230, 0.404), (0.2470, 0.780), (0.2650, 0.955)), nose.inside(RIM_IN)])
    marks.put(*spot(0.0785, 0.9830), SLIT_M, 20, turn=-33.0 * side)         # the slit beside the gun housing
    marks.louvre(spot(*VENT_INNER), spot(*VENT_OUTER), VENT_HALF * HALF_SPAN)
    marks.line(way((0.5785, 0.2621), (0.520, 0.2596)))                                                  # a piece of its own, left out where the folded wing lies on it
    marks.line(way((0.520, 0.2596), (0.300, 0.250), (0.262, 0.222), (0.138, 0.217), (0.0868, 0.2150)))
    marks.line(way((0.5785, 0.417), (0.250, 0.404), (0.215, 0.404), (0.196, 0.424), (0.130, 0.424)))
    marks.line(way((0.26234, lead_y(0.26234, LEAD_LINE)), (0.5785, lead_y(0.5785, LEAD_LINE))))                                                 # along the leading edge, behind the pod to the fold
    marks.line([wing.inside(0.125), wing.inside(RIM_IN)])                                               # from it round the edge
    marks.line(way((0.2440, 0.640), (0.394, 0.700), (0.430, lead_y(0.430, LEAD_LINE))))
    marks.put(*spot(0.1712, 0.4008), SLIT_M, 20, turn=90.0)
    marks.bolts(spot(0.160, 0.170), spot(0.160, 0.200), 2)
    marks.bolts(spot(0.566, 0.560), spot(0.566, 0.680), 3)
    marks.put(*spot(0.262, 0.182), 0.107, 17, SIGNS)
    marks.put(*spot(0.1760, 0.480), 0.064, 54, SIGNS)
    if side < 0:
        marks.put(*spot(0.468, 0.520), 0.240, 41, SIGNS)
        marks.put(*spot(0.1378, 0.885), 0.037, 24, SIGNS, turn=45.0)
        marks.put(*spot(0.2185, 0.9165), 0.050, 54, SIGNS, turn=30.0)
    else:                               # where the concept has its orange flag, stickers and diamonds
        marks.put(*spot(0.174, 0.862), 0.040, 33, SIGNS, turn=40.0)
        marks.put(*spot(0.228, 0.900), 0.037, 24, SIGNS, turn=45.0)
        marks.put(*spot(0.305, 0.860), 0.067, 16, SIGNS, turn=-20.0)


FLAPS, FLAP_FRONT = (0.187, 0.363, 0.524), (0.1371, 0.1458)     # the two flaps' sides, and their front edge from the inner end to the outer
FLAP_HINGES = (0.075, 0.445, 0.600, 0.880)                      # along that front edge


def _hinged_panels(marks: Marks, side: int, part: Part, skin: Skin) -> None:
    """The two flaps along the trailing edge, hinged at the front, and the bright rail along the deck's edge."""
    way, _ = _sided(side)

    def front(x: float) -> float:
        return FLAP_FRONT[0] + (x - FLAPS[0]) / (FLAPS[-1] - FLAPS[0]) * (FLAP_FRONT[1] - FLAP_FRONT[0])
    ends = []
    for x in FLAPS:
        (px, py), = way((x, front(x)))
        ends.append(crossing(skin, (px, py, wing_z(x) * HALF_SPAN - 0.012), BACKWARD))
        round_rim(part, skin, ends[-1], RIM_CUT)
    inner, middle, outer = (end.inside(RIM_IN) for end in ends)
    corners = way((FLAPS[0], front(FLAPS[0])), (FLAPS[2], front(FLAPS[2])))
    marks.panel([inner, *corners, outer], FLAP_HINGES, side=1, closed=False)
    marks.line([middle, *way((FLAPS[1], front(FLAPS[1])))])
    marks.rail(*way((0.0836, 0.080), (0.0761, 0.376)), 0.018)


def _wing_under(marks: Marks, side: int, wing: Crossing) -> None:
    way, spot = _sided(side)
    marks.line([*way((0.3600, 0.490), (0.3600, 0.8900)), wing.inside(RIM_IN)])
    marks.line(way((0.1750, 0.545), (0.3450, 0.545), (0.3450, 0.760), (0.2550, 0.895), (0.1750, 0.895)), closed=True)
    marks.put(*spot(0.260, 0.660), 0.42, 30)
    marks.louvre(spot(*VENT_BELOW[0]), spot(*VENT_BELOW[1]), VENT_HALF * HALF_SPAN)
    marks.put(*spot(0.467, 0.583), 0.165, 24)
    marks.bolts(spot(0.562, 0.180), spot(0.562, 0.460), 4)


def _ridge(marks: Marks) -> None:
    """The ridge: the seam from hinge to hinge crosses it, one joins the plates either side and one ends at its foot; a small hatch, and a vent at either end."""
    for y, x in ((0.490, 0.5785), (0.285, 0.1058), (0.850, 0.1750)):
        marks.line(points((-x, y), (x, y)))
    marks.put(*at(0, 0.3875), 0.22, 30)
    for y in (0.170, 0.670):
        marks.put(*at(0, y), 0.125, 24)


LEAD_IN = 0.137                     # metres from the wing's leading edge in to the line along it
LEAD_LINE = 0.0588                  # that line, this far behind the edge


WING_PANEL = ((0.655, 0.195), (0.845, 0.195), (0.845, 0.480), (0.655, 0.480))         # the plain panel under each outer wing


def wing_marks(part: Part, skin: Skin) -> None:
    top, under = Marks(part, skin), Marks(part, skin, below=True)
    x, y = at(0.880, 0.5295)
    lead = crossing(skin, (x, y, -0.022), FORWARD)
    x, y = at(0.805, 0.110)
    trail = crossing(skin, (x, y, 0.030), BACKWARD)
    for spot in (lead, trail):
        round_rim(part, skin, spot, RIM_IN)
    top.line(points(*((x, lead_y(x, LEAD_LINE)) for x in (0.5812, 0.9990))))
    top.line([lead.inside(LEAD_IN), lead.inside(RIM_IN)])
    top.line([trail.inside(RIM_IN), *points((0.805, 0.110), (0.845, 0.150), (0.9965, 0.150))])
    top.bolts(at(0.600, 0.420), at(0.600, 0.670), 4)
    top.put(*at(0.915, 0.126), LONG_BAR_M[0], 36)
    under.line(points((0.9965, 0.160), (0.5812, 0.160)))
    under.line([*points((0.880, 0.160), (0.880, 0.5295)), lead.inside(RIM_IN)])
    under.line([trail.inside(RIM_IN), *points((0.805, 0.160))])
    under.line(points(*WING_PANEL), closed=True)
    under.bolts(at(0.600, 0.230), at(0.600, 0.685), 5)
    top.finish()
    under.finish()


def fin_marks(part: Part, skin: Skin) -> None:
    """A rudder line on both faces, from the wing line's end to the pod; drawn past the rims, which cut it. The foot
    stays off the lower rim and the wing's top: the wing tip lies over both when the stabilizer is flat."""
    a = math.radians(FIN_CANT_DEG)
    up = Vector((math.sin(a), 0, math.cos(a)))
    drape = DrapedDecals(part, skin.bm, skin.materials)
    for out, foot in ((1, (0.1705, -0.016)), (-1, (0.1565, 0.0024))):
        frame = Frame(Vector((HALF_SPAN, 0, 0)), Vector((0, out, 0)), up)
        rudder = [(out * at(0, y)[1], z * HALF_SPAN) for y, z in (foot, (0.0636, 0.125))]
        drape.lines(frame, [(rudder, False)], facing=0.9)

