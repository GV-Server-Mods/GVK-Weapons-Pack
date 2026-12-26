"""Decals from Keen's atlases: draped over the drone's skin, or laid flat on the bay's panels.

Pieces are named by their number in se-dev-blender's atlas-regions.json.
"""
import json
import math
import os
from collections.abc import Sequence
from dataclasses import dataclass

import bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

from common import BLACK, HULL, PAINT, UNDER, Part, Point2
from seams import weave

REGIONS_JSON = os.path.expanduser(r"~\.agents\skills\se-dev-blender\references\atlas-regions.json")
LIFT = 0.0015                       # off the surface, as on the other GVK models
BOLT_M = 0.045                      # the owner's one bolt size (Anubis, 2026-12-13)
LONG_BAR_M = (0.320, 0.0405)        # Atlas3 #36 at its own proportions

Box = tuple[float, float, float, float]
HAZARD: Box = (0.0, 0.0, 0.25, 0.0498)                   # Atlas2 #66
STRIPES: Box = (0.75, 0.0, 1.0, 0.0498)                  # Atlas2 #69: the same in black alone, with see-through gaps
HAZARD_PAIRS = 5                    # stripe pairs in either box
STRIPE_GAPS = (1.39, 0.41)          # the black ones' first gap that leans clear through the box, in stripe pairs: at its foot and its head
HOLE: Box = (0.534, 0.140, 0.553, 0.159)                 # one hole of Atlas3 #37, as Keen uses it for small screws
HOLE_M = 0.028
CHEVRON = {"low": (0.7932, 0.6090), "low_out": (0.8176, 0.6090), "tip": (0.8438, 0.6420), "high_out": (0.8176, 0.6750), "high": (0.7932, 0.6750),
           "notch": (0.8199, 0.6422)}      # Atlas2 #84, just inside its edges
CHEVRON_MID, CHEVRON_ASPECT = (0.8185, 0.6420), 1.0


def _load_regions() -> tuple[dict[str, dict[int, Box]], dict[str, dict[int, list[Point2]]]]:
    """Each sheet's numbered pieces: their boxes, and the outlines of those whose box also holds bits of their neighbours."""
    with open(REGIONS_JSON, encoding="utf-8") as file:
        sheets = {name: [r for r in sheet["regions"] if isinstance(r["id"], int)] for name, sheet in json.load(file).items()}
    boxes = {name: {r["id"]: (r["u0"], r["v0"], r["u1"], r["v1"]) for r in regions} for name, regions in sheets.items()}
    outlines = {name: {r["id"]: [(u, v) for u, v in r["outline"]] for r in regions if "outline" in r} for name, regions in sheets.items()}
    return boxes, outlines


REGIONS, OUTLINES = _load_regions()

TRIANGLE = 44                       # Atlas3's pressed triangle, its point at the box's left; its sides lean 45 degrees
TRIANGLE_M = 0.190                  # along its base
TRIANGLE_GAP = 0.006                # between the sides of two in a row
TRIANGLE_IN = 0.070                 # a row lies this far in from the lines beside it
TRIANGLE_H = TRIANGLE_M * (REGIONS["Atlas3"][TRIANGLE][2] - REGIONS["Atlas3"][TRIANGLE][0]) / (REGIONS["Atlas3"][TRIANGLE][3] - REGIONS["Atlas3"][TRIANGLE][1])
TRIANGLE_HALF = 0.282 * TRIANGLE_M  # half its width at half its height
TRIANGLE_STEP = 2 * TRIANGLE_HALF + math.sqrt(2) * TRIANGLE_GAP


def piece(material: str, number: int) -> Box:
    """The UV box of a numbered atlas piece."""
    sheet = "Decals_Atlas_A_01" if material == "Decals" else material.split("_")[0].replace("Colorable", "")
    return REGIONS[sheet][number]


def in_proportion(material: str, number: int, width: float) -> Point2:
    """Width and height in metres of a numbered piece as Keen drew it, never stretched."""
    u0, v0, u1, v1 = piece(material, number)
    return width, width * (v1 - v0) / (u1 - u0)


SLIVER = 0.0015                     # metres: a strip this narrow, left where a piece just crosses a crease, is dropped
CREASE = math.radians(20)           # a flatter bend is no crease: a strip dropped there would show as a nick in a line's corner
HAIR = 0.0001                       # metres: narrower than this it goes even from inside a piece, where it leaves no visible gap
GRID = 0.002                        # metres: the coarsest step the game stores positions on in this block
STRETCH = 1.06                      # what the atlas boxes' own rounding can account for


def weld(part: Part) -> None:
    """Join corners the game would store as one, before its rounding turns the faces between them into nothing."""
    bmesh.ops.remove_doubles(part.bm, verts=part.bm.verts[:], dist=GRID)
    bmesh.ops.dissolve_degenerate(part.bm, dist=HAIR, edges=part.bm.edges[:])


def _refuse_stretch(size: Point2, box: Box, turns: int) -> None:
    """The owner wants no stretched ovals, vents or signs; only plain strips (lines, frames cut in nine) may stretch."""
    across, up = size if turns % 2 == 0 else size[::-1]
    ratio = across * (box[3] - box[1]) / (up * (box[2] - box[0]))
    if not 1 / STRETCH < ratio < STRETCH:
        raise ValueError(f"decal {box} stretched {ratio:.2f} times at {size}")


@dataclass
class Frame:
    """A flat drawing board in space: its middle, and unit directions right and up; it faces right x up."""
    middle: Vector
    right: Vector
    up: Vector

    @property
    def normal(self) -> Vector:
        return self.right.cross(self.up)

    @property
    def upside_down(self) -> "Frame":
        return Frame(self.middle, -self.right, -self.up)

    @property
    def matrix(self) -> Matrix:
        """Takes a part drawn right, up and out into the frame's place."""
        turn = Matrix((self.right, self.up, self.normal)).transposed().to_4x4()
        return Matrix.Translation(self.middle) @ turn

    def at(self, x: float, y: float, lift: float = 0.0) -> Vector:
        return self.middle + self.right * x + self.up * y + self.normal * lift


def uv_at(box: Box, s: float, t: float) -> Point2:
    return box[0] + (box[2] - box[0]) * s, box[1] + (box[3] - box[1]) * t


class FlatDecals:
    """Decals on flat panels: quads with their own vertices."""

    def __init__(self, part: Part) -> None:
        self.part = part
        self.uv = part.bm.loops.layers.uv.verify()

    def face(self, frame: Frame, points: Sequence[Point2], uvs: Sequence[Point2], material: str,
             lift: float = LIFT) -> None:
        verts = [self.part.bm.verts.new(frame.at(x, y, lift)) for x, y in points]
        made = self.part.bm.faces.new(verts)
        made.material_index = self.part.slot(material)
        for loop, coordinate in zip(made.loops, uvs):
            loop[self.uv].uv = coordinate

    def quad(self, frame: Frame, centre: Point2, size: Point2, material: str, box: Box, turns: int = 0) -> None:
        """One atlas piece, turned by quarter turns."""
        _refuse_stretch(size, box, turns)
        (x, y), (w, h) = centre, size
        points = [(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)]
        corners = [uv_at(box, s, t) for s, t in ((0, 0), (1, 0), (1, 1), (0, 1))]
        self.face(frame, points, corners[turns % 4:] + corners[:turns % 4], material)

    def mark(self, frame: Frame, x: float, y: float, width: float, number: int, material: str, turns: int = 0) -> None:
        """A numbered piece at its own proportions; the width is its own, before any quarter turns."""
        size = in_proportion(material, number, width)
        self.quad(frame, (x, y), size if turns % 2 == 0 else size[::-1], material, piece(material, number), turns)

    def lines(self, frame: Frame, outlines: Sequence[tuple[Sequence[Point2], bool]], material: str) -> None:
        """All panel lines of one face, each a row of points and whether it closes, joined into one network."""
        for points, uvs in weave(outlines):
            self.face(frame, points, uvs, material)

    def text(self, frame: Frame, centre: Point2, words: str, height: float, material: str = "TextAtlasDark") -> None:
        """Stencil lettering, centred."""
        for x, width, box in _lettering(words, height):
            self.quad(frame, (centre[0] + x, centre[1]), (width, height), material, box)

    def hole(self, frame: Frame, x: float, y: float, material: str) -> None:
        self.quad(frame, (x, y), (HOLE_M, HOLE_M), material, HOLE)

    def chevron(self, frame: Frame, x: float, y: float, width: float) -> None:
        """A white chevron pointing up. Its box on the sheet also holds the corner of its neighbour, so it is cut to its own outline."""
        spots = {k: ((v - CHEVRON_MID[1]) * -CHEVRON_ASPECT, u - CHEVRON_MID[0]) for k, (u, v) in CHEVRON.items()}
        scale = width / (spots["low"][0] - spots["high"][0])
        for wing in (("low", "low_out", "tip", "notch"), ("notch", "tip", "high_out", "high")):
            self.face(frame, [(x + spots[k][0] * scale, y + spots[k][1] * scale) for k in wing], [CHEVRON[k] for k in wing], "Atlas2")

    def triangles(self, frame: Frame, x: float, y: float, count: int, material: str) -> None:
        """A centred row of pressed triangles, side to side; the outer two point down. Each is cut to its own outline."""
        u0, v0, u1, v1 = REGIONS["Atlas3"][TRIANGLE]
        outline = OUTLINES["Atlas3"][TRIANGLE]
        scale = TRIANGLE_M / (v1 - v0)
        for i in range(count):
            up = 1 if i % 2 else -1
            middle = x + (i - (count - 1) / 2) * TRIANGLE_STEP
            points = [(middle + up * (v - (v0 + v1) / 2) * scale, y - up * (u - (u0 + u1) / 2) * scale) for u, v in outline]
            self.face(frame, points, outline, material)

    def bolt(self, frame: Frame, x: float, y: float, material: str) -> None:
        """One bolt head, turned its own way; its corners stay inside the size."""
        a = (x * 37.1 + y * 91.7) % (2 * math.pi)
        half = BOLT_M / 2
        box = piece(material, 14)
        corners = [(-half, -half), (half, -half), (half, half), (-half, half)]
        points = [(x + px * math.cos(a) - py * math.sin(a), y + px * math.sin(a) + py * math.cos(a))
                  for px, py in corners]
        self.face(frame, points, [uv_at(box, s, t) for s, t in ((0, 0), (1, 0), (1, 1), (0, 1))], material)

    def slot(self, frame: Frame, x: float, y: float, angle_deg: float, material: str, width: float = 0.0423) -> None:
        """A black pill slot lying along an angle from the frame's up."""
        a = math.radians(angle_deg)
        w, h = (side / 2 for side in in_proportion(material, 15, width))
        points = [(x + px * math.cos(a) - py * math.sin(a), y + px * math.sin(a) + py * math.cos(a))
                  for px, py in ((-w, -h), (w, -h), (w, h), (-w, h))]
        box = piece(material, 15)
        self.face(frame, points, [uv_at(box, s, t) for s, t in ((0, 0), (1, 0), (1, 1), (0, 1))], material)

    def hazard(self, frame: Frame, start: float, end: float, y: float, height: float) -> None:
        """Diagonal stripes along the frame's right: whole stripe pairs at their own proportions, centred in the span."""
        pair = height * (HAZARD[2] - HAZARD[0]) / (HAZARD[3] - HAZARD[1]) / HAZARD_PAIRS
        left = int((end - start) / pair + 1e-6)
        x = (start + end - left * pair) / 2
        while left:
            count = min(left, HAZARD_PAIRS)
            box = (HAZARD[0], HAZARD[1], HAZARD[0] + (HAZARD[2] - HAZARD[0]) * count / HAZARD_PAIRS, HAZARD[3])
            self.quad(frame, (x + count * pair / 2, y), (count * pair, height), "Atlas2", box)
            x += count * pair
            left -= count

    def black_stripes(self, frame: Frame, x: float, y: float, height: float, threes: int) -> None:
        """A centred row of black diagonal stripes, cut through the gaps between them, so none is clipped."""
        pair = height * (STRIPES[2] - STRIPES[0]) / (STRIPES[3] - STRIPES[1]) / HAZARD_PAIRS
        middle = sum(STRIPE_GAPS) / 2 + 1.5
        for i in range(threes):
            spots = [(gap + more, level) for gap, level, more in ((STRIPE_GAPS[0], 0, 0), (STRIPE_GAPS[0], 0, 3), (STRIPE_GAPS[1], 1, 3), (STRIPE_GAPS[1], 1, 0))]
            points = [(x + (at - middle + 3 * i - 1.5 * (threes - 1)) * pair, y + (level - 0.5) * height) for at, level in spots]
            self.face(frame, points, [uv_at(STRIPES, at / HAZARD_PAIRS, level) for at, level in spots], "Atlas2")


def triangle_in_corner(x: float, y: float) -> Point2:
    """The middle of a row's first triangle, as far from a plate's lower line as from the 45 degree cut that rises to the left of its end at x, y."""
    return x + (math.sqrt(2) - 1) * TRIANGLE_IN - TRIANGLE_H / 2 + TRIANGLE_HALF, y + TRIANGLE_IN + TRIANGLE_H / 2


def _lettering(words: str, height: float) -> list[tuple[float, float, Box]]:
    """Each letter's middle from the middle of the words, its width and its UV box."""
    gap, space = 0.20 * height, 0.55 * height
    boxes = [None if c == " " else glyph(c) for c in words]
    widths = [space if b is None else height * (b[2] - b[0]) / (b[3] - b[1]) for b in boxes]
    x = -(sum(widths) + gap * (len(words) - 1)) / 2
    letters = []
    for box, width in zip(boxes, widths):
        if box is not None:
            letters.append((x + width / 2, width, box))
        x += width + gap
    return letters


def glyph(character: str) -> Box:
    """The UV box of a letter or digit."""
    return REGIONS["TextAtlas"][_glyph(character)]


def _glyph(character: str) -> int:
    """TextAtlas piece number: A to Z are 1 to 26, the digits 1 to 9 and 0 are 28 to 37."""
    if character.isdigit():
        return 27 + (int(character) or 10)
    return ord(character) - ord("A") + 1


def clip_skin(skin: bmesh.types.BMesh, frame: Frame, outline: Sequence[Point2],
              facing: float = 0.35) -> bmesh.types.BMesh:
    """A copy of the skin faces that look back at the frame, cut to a convex counter-clockwise outline."""
    bm = skin.copy()
    normal = frame.normal
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.dot(normal) < facing], context='FACES')
    corners = [frame.at(x, y) for x, y in outline]
    for i, corner in enumerate(corners):
        outward = (corners[(i + 1) % len(corners)] - corner).cross(normal)
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-6, plane_co=corner,
                               plane_no=outward, clear_outer=True)
    if not bm.faces:
        raise ValueError(f"outline at {tuple(frame.at(*outline[0]))} misses the skin")
    return bm


LINE_TONES = {PAINT: "Atlas4_Colorable", HULL: "Atlas4_Darker", UNDER: "Atlas4_VeryDark", BLACK: "Atlas4_VeryDark"}      # a panel line takes the tone of what it lies on


class DrapedDecals:
    """Decals that follow a bent skin: each piece is cut out of a copy of the skin and lifted off it.

    Draw a line past the rim it should reach: the skin's own edge cuts it. Round a wide bend, stop it on the bend's middle and
    draw the rest from the next board."""

    def __init__(self, part: Part, skin: bmesh.types.BMesh, materials: Sequence[str]) -> None:
        self.part = part
        self.skin = skin
        self.materials = materials              # by the skin's material slots
        self.tree = BVHTree.FromBMesh(skin)
        self.uv = part.bm.loops.layers.uv.verify()

    def drape(self, frame: Frame, quad: Sequence[Point2], uvs: Sequence[Point2], material: str | None,
              lift: float = LIFT, facing: float = 0.35) -> None:
        """Lay a convex piece, seen along the frame's normal, on the skin faces that look back at the frame; with no material, in the tone of a line."""
        bm = clip_skin(self.skin, frame, quad, facing)
        bm.normal_update()
        shells = {v: v.normal * v.calc_shell_factor() for v in bm.verts}
        faces = _without_slivers({f for f in bm.faces if self._open(f, frame.normal)})
        copies = {}
        for vert, normal_out in shells.items():
            if not any(f in faces for f in vert.link_faces):
                continue
            offset = vert.co - frame.middle
            flat = (offset.dot(frame.right), offset.dot(frame.up))
            copies[vert] = (self.part.bm.verts.new(vert.co + normal_out * lift), warp(flat, quad, uvs))
        for face in (f for f in bm.faces if f in faces):
            made = self.part.bm.faces.new([copies[v][0] for v in face.verts])
            made.material_index = self.part.slot(material or LINE_TONES[self.materials[face.material_index]])
            for loop, vert in zip(made.loops, face.verts):
                loop[self.uv].uv = copies[vert][1]
        bm.free()

    def _open(self, face: bmesh.types.BMFace, towards: Vector) -> bool:
        """Whether nothing stands between the face and the board; a piece must not come out again on the walls behind."""
        return self.tree.ray_cast(face.calc_center_median() + towards * LIFT, towards)[0] is None

    def quad(self, frame: Frame, size: Point2, material: str, box: Box, turns: int = 0, lift: float = LIFT) -> None:
        _refuse_stretch(size, box, turns)
        w, h = size
        points = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
        corners = [uv_at(box, s, t) for s, t in ((0, 0), (1, 0), (1, 1), (0, 1))]
        self.drape(frame, points, corners[turns % 4:] + corners[:turns % 4], material, lift)

    def lines(self, frame: Frame, outlines: Sequence[tuple[Sequence[Point2], bool]], facing: float = 0.35) -> None:
        """All panel lines of one side, each a row of points and whether it closes, joined into one network."""
        for piece, uvs in weave(outlines):
            self.drape(frame, piece, uvs, None, facing=facing)


def _without_slivers(faces: set[bmesh.types.BMFace]) -> set[bmesh.types.BMFace]:
    """The faces without the slivers that hang over a crease on the piece's own outline; one between two other faces stays, or the piece would split."""
    while True:
        loose = {f for f in faces if _width(f) < HAIR or _width(f) < SLIVER and _on_outline(f, faces) and _over_crease(f, faces)}
        if not loose:
            return faces
        faces = faces - loose


def _width(face: bmesh.types.BMFace) -> float:
    return face.calc_area() / max(e.calc_length() for e in face.edges)


def _on_outline(face: bmesh.types.BMFace, faces: set[bmesh.types.BMFace]) -> bool:
    """Whether one of the face's long sides has no other face of the piece beyond it."""
    longest = max(e.calc_length() for e in face.edges)
    return any(e.calc_length() > longest / 2 and not any(f in faces for f in e.link_faces if f is not face) for e in face.edges)


def _over_crease(face: bmesh.types.BMFace, faces: set[bmesh.types.BMFace]) -> bool:
    """Whether the rest of the piece lies across a crease from the face, or nowhere near it."""
    beside = [f for e in face.edges for f in e.link_faces if f is not face and f in faces]
    return not beside or any(face.normal.angle(f.normal) > CREASE for f in beside)


def warp(point: Point2, quad: Sequence[Point2], uvs: Sequence[Point2]) -> Point2:
    """The UV at a point of a piece, linear through its first, second and last corners."""
    a, b, d = Vector(quad[0]), Vector(quad[1]), Vector(quad[-1])
    p = Vector(point) - a
    e, f = b - a, d - a
    area = e.x * f.y - e.y * f.x
    s, t = (p.x * f.y - p.y * f.x) / area, (e.x * p.y - e.y * p.x) / area
    ua, ub, ud = Vector(uvs[0]), Vector(uvs[1]), Vector(uvs[-1])
    return tuple(ua + (ub - ua) * s + (ud - ua) * t)
