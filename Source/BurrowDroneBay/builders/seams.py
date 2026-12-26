"""Panel lines as one network: corners chamfered, a line that runs into another mitred into it, nothing stacked.

Points are metres on a drawing board. Rules: se-dev-blender, atlas-regions/seams.md, "Joins and ends".
"""
import math
from collections.abc import Sequence
from dataclasses import dataclass, field

from mathutils import Vector

from common import Point2

LINE_W = 0.016                      # Keen's panel line on newer large blocks
LINE_U_PER_M = 0.5
LINE_V = (0.4834, 0.5166)           # Atlas4 #3
SHARPEST = math.radians(46)         # a line turning more than this at one point gets a chamfer
CHAMFER = 0.030
REACH = 0.030                       # a line ending this close to another runs into it
CROSS_MIN = math.radians(25)        # a flatter meeting would leave a sliver
TINY = 1e-8                         # square metres

Polygon = list[Vector]


@dataclass
class Line:
    points: list[Vector]
    closed: bool = False

    def runs(self) -> list[tuple[Vector, Vector]]:
        ahead = self.points[1:] + (self.points[:1] if self.closed else [])
        return list(zip(self.points, ahead))


@dataclass
class Strip:
    """One straight run: where its texture starts, and the convex pieces left of it."""
    start: Vector
    ahead: Vector
    travelled: float
    pieces: list[Polygon] = field(default_factory=list)

    @property
    def left(self) -> Vector:
        return Vector((-self.ahead.y, self.ahead.x))

    def uv(self, place: Vector) -> Point2:
        off = place - self.start
        return line_uv(self.travelled + off.dot(self.ahead), off.dot(self.left))


@dataclass
class Meeting:
    """Where the end of one line runs into another: the tip on the other's middle, and which run it is."""
    tip: Vector
    line: int
    run: int


def line_uv(along: float, across: float) -> Point2:
    """Where on the atlas a place on a line lies, from how far along it and how far to the left of its middle it is."""
    return along * LINE_U_PER_M, sum(LINE_V) / 2 + across / LINE_W * (LINE_V[1] - LINE_V[0])


def weave(outlines: Sequence[tuple[Sequence[Point2], bool]]) -> list[tuple[list[Point2], list[Point2]]]:
    """Every line's pieces with their UVs: convex, counter-clockwise, side by side."""
    lines = [Line(_chamfered([Vector(p) for p in points], closed), closed) for points, closed in outlines]
    meetings: dict[tuple[int, int], Meeting] = {}
    for i, line in enumerate(lines):
        for end in () if line.closed else (0, -1):
            meeting = _meeting(lines, i, end)
            if meeting:
                meetings[i, end] = meeting
    for (i, end), meeting in meetings.items():
        lines[i].points[end] = meeting.tip
    strips = [_strips(line) for line in lines]
    for (i, end), meeting in meetings.items():
        _mitre_in(strips[i][end], end, strips[meeting.line][meeting.run], meeting.tip)
    return [([tuple(p) for p in piece], [strip.uv(p) for p in piece]) for row in strips for strip in row for piece in strip.pieces]


def drawn(outline: Sequence[Point2]) -> list[Point2]:
    """A closed line's outline with its sharp corners chamfered, as weave lays it."""
    return [tuple(p) for p in _chamfered([Vector(p) for p in outline], True)]


def _chamfered(points: Polygon, closed: bool) -> Polygon:
    out = []
    for i, corner in enumerate(points):
        if not closed and i in (0, len(points) - 1):
            out.append(corner)
            continue
        back, ahead = points[i - 1] - corner, points[(i + 1) % len(points)] - corner
        if math.pi - back.angle(ahead) <= SHARPEST:
            out.append(corner)
            continue
        out += [corner + way.normalized() * min(CHAMFER, 0.4 * way.length) for way in (back, ahead)]
    return out


def _meeting(lines: Sequence[Line], index: int, end: int) -> Meeting | None:
    """The nearest run of any line that this end stops at, just short of, or just past."""
    place, inner = lines[index].points[end], lines[index].points[1 if end == 0 else -2]
    ahead = (place - inner).normalized()
    last = len(lines[index].points) - 2
    own = (0, 1) if end == 0 else (last, last - 1)          # the end's own run, and the one it turned out of
    best: tuple[float, Meeting] | None = None
    for j, line in enumerate(lines):
        for k, (a, b) in enumerate(line.runs()):
            if j == index and k in own:
                continue
            along = (b - a).normalized()
            across = ahead.cross(along)
            if abs(across) < math.sin(CROSS_MIN):
                continue
            tip = place + ahead * ((a - place).cross(along) / across)
            inside = -1e-3 <= (tip - a).dot(along) <= (b - a).length + 1e-3
            away = (tip - place).length
            if inside and away <= REACH and (best is None or away < best[0]):
                best = (away, Meeting(tip, j, k))
    return best[1] if best else None


def _strips(line: Line) -> list[Strip]:
    """Straight runs, mitred where one runs on into the next."""
    runs = line.runs()
    ways = [(b - a).normalized() for a, b in runs]
    strips, travelled = [], 0.0
    for i, (a, b) in enumerate(runs):
        strip = Strip(a, ways[i], travelled)
        before = ways[i - 1] if line.closed or i else ways[i]
        after = ways[(i + 1) % len(runs)] if line.closed or i < len(runs) - 1 else ways[i]
        side = strip.left * LINE_W / 2
        start, stop = (ways[i] * _slide(p, q) * LINE_W / 2 for p, q in ((before, ways[i]), (ways[i], after)))
        strip.pieces.append([a - side - start, b - side + stop, b + side - stop, a + side + start])
        strips.append(strip)
        travelled += (b - a).length
    return strips


def _slide(before: Vector, after: Vector) -> float:
    """How far a run's side slides along it to meet the next run's, per half width."""
    return before.cross(after) / (1.0 + before.dot(after))


def _mitre_in(stem: Strip, end: int, cross: Strip, tip: Vector) -> None:
    """Point the stem's end at the tip, and take the same wedge out of the line it runs into."""
    out = stem.ahead if end else -stem.ahead            # off the stem's end
    near = cross.left if out.dot(cross.left) < 0 else -cross.left         # towards the stem
    corners = []
    for side in (-1, 1):
        edge = tip + stem.left * side * LINE_W / 2
        corners.append(edge + out * ((LINE_W / 2 - (edge - tip).dot(near)) / out.dot(near)))
    middle = (corners[0] + corners[1]) / 2
    walls = [_facing(corner, tip, middle) for corner in corners]            # each wedge side, facing into the wedge
    for corner, inward in zip(corners, walls):
        stem.pieces = [q for q in (_clip(p, corner, inward) for p in stem.pieces) if q]
    split = []
    for piece in cross.pieces:
        if not _clip(_clip(_clip(piece, tip, walls[0]), tip, walls[1]), tip, near):
            split.append(piece)
            continue
        split += [_clip(_clip(piece, tip, stem.left * side), tip, -wall) for side, wall in zip((-1, 1), walls)]
    cross.pieces = [p for p in split if p]


def _facing(a: Vector, b: Vector, towards: Vector) -> Vector:
    """The normal of the line through a and b that points towards a place."""
    along = (b - a).normalized()
    normal = Vector((-along.y, along.x))
    return normal if normal.dot(towards - a) > 0 else -normal


def _clip(polygon: Polygon, place: Vector, inward: Vector) -> Polygon:
    """The part of a convex polygon on the inward side of a line; empty when only a sliver is left."""
    out: Polygon = []
    for a, b in zip(polygon, polygon[1:] + polygon[:1]):
        high, low = (a - place).dot(inward), (b - place).dot(inward)
        if high >= -1e-7:
            out.append(a)
        if (high > 1e-7) != (low > 1e-7) and abs(high) > 1e-7 and abs(low) > 1e-7:
            out.append(a.lerp(b, high / (high - low)))
    return out if len(out) > 2 and _area(out) > TINY else []


def _area(polygon: Polygon) -> float:
    return abs(sum(a.cross(b) for a, b in zip(polygon, polygon[1:] + polygon[:1]))) / 2
