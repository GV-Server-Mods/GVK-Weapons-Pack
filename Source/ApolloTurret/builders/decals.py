"""Decal quads on the vanilla atlases: panel seams, sunken bolts, slots and lettering.

Every piece is a flat face 1.5 mm off its surface with UVs on a vanilla decal material, as on the Artemis
(Source/ArtemisRailgun/builders/build_decals.py). Nothing here adds depth: real steps stay in the part builders.
"""
import math
import os
import random
from collections.abc import Callable
from contextlib import contextmanager
from dataclasses import dataclass
import bpy
import bmesh
from mathutils import Vector

UP = Vector((0, 0, 1))
DL = 0.0015                # stand-off from the surface
THIN_W = 0.016              # on the dark faces and the radome's fixed white: Keen's median on newer blocks (13 to 23 mm)
# The line on painted faces. "classic": Keen's classic seam (the owner: "can we look at using the keen seam on all
# of the painted surfaces?", then "Keen seam, 37 mm", 2026-12-14). "thin": Keen's panel line, as the h86 look test's
# gap lines (the owner, in game: the classic seams "look more like a hard V shape groove, but not really separate
# panels", "I like the thin line seams more and I kinda just want to use them everywhere", then of look test C, "I
# like C", 2026-12-17).
PAINT_LINE = os.environ.get("APOLLO_PAINT_LINE", "thin")
THIN_PAINT = PAINT_LINE == "thin"
SEAM_W = THIN_W if THIN_PAINT else 0.037   # the classic seam at the median of Keen's classic blocks (29 to 51 mm)
BOLT = 0.045                # every bolt head, across: the owner chose 45 mm over the cone's 30 mm for
                            # the footplate (2026-12-12), then for the gun's 26 mm ones too: "I want all
                            # of those rivets on same paintable textures to be similar in size" (2026-12-13)
BOLT_CLEAR = 0.0145         # a bolt head's edge from a line's edge beside it: a head 45 mm from a 16 mm line's middle
SEAM_U_PER_M = 0.5          # the line texture repeats along U

PANEL_LINE = (0.0, 0.4834, 1.0, 0.5166)             # Atlas4 #3, all 34 px across, as the Artemis drum lays its seams
SUNKEN_BOLT = (0.9399, 0.7520, 0.9990, 0.8105)      # Atlas3 #14, domed head in a counterbore
PILL_SLOT = (0.0049, 0.6929, 0.0586, 0.8071)        # Atlas3 #15, 110 x 234 px
LONG_SLOT = (0.0049, 0.4429, 0.0586, 0.6826)        # Atlas3 #20, 110 x 491 px
KEYED_BORE = (0.3774, 0.6899, 0.4976, 0.8105)       # Atlas3 #10, round bore with keyways
RECT_VENT = (0.6543, 0.1543, 0.8457, 0.2207)        # the black rectangular opening inside Atlas3 #38 (0.6274,
                                                    # 0.1274 to 0.8726, 0.2476, a rounded frame round it), 392 x 136
                                                    # px with its inner wall, without the frame (the owner: "get the
                                                    # inner black rect opening of #1, cut out the outline")
# Atlas3 pieces that read as shallow recesses in the paint (light, not black); tall pieces run along V
POCKET = (0.1782, 0.6880, 0.2480, 0.8105)           # #9, plain pocket, bottom corners clipped, 143 x 251 px
PILL_POCKET = (0.5703, 0.6904, 0.6177, 0.8096)      # #12, plain pill pocket, 97 x 244 px
CHANNEL_POCKET = (0.3164, 0.4404, 0.3730, 0.6846)   # #21, tall plain channel with rounded ends, 116 x 500 px
HANDLE_POCKET = (0.9443, 0.5679, 0.9951, 0.6826)    # #27, pill pocket with a bar across it, 104 x 235 px
LONG_BAR = (0.0088, 0.1890, 0.4912, 0.2485)         # #36, long bar with clipped ends, 988 x 122 px (long along U)
WEDGE = (0.6504, 0.8179, 0.7310, 0.9946)            # #8, trapezoid wedge, one side clipped, 165 x 362 px
STEP_RECESS = (0.8867, 0.2617, 0.9883, 0.3633)      # #35, square stepped recess
VENT_COVER = (0.3804, 0.4429, 0.6196, 0.6821)       # #22, square vent cover: chamfered frame, mesh grille
HINGED_LID = (0.3799, 0.2559, 0.4951, 0.4312)       # #31, hinged lid with a handle slot and two screws
ACCESS_PANEL = (0.6245, 0.2544, 0.7505, 0.4331)     # #33, access panel: two inset rectangles, screw, tab, rivets
SCREW_PLATE = (0.5049, 0.2534, 0.6201, 0.4331)      # #32, plate with four corner screws and a tall slot
GROOVE_PLATE = (0.7637, 0.2554, 0.8613, 0.4321)     # #34, tall plate with a groove and four corner screws
HEX_TAB = (0.0864, 0.6924, 0.1631, 0.8076)          # #16, tab with a hex socket bolt
SCREW_CAP = (0.2554, 0.6929, 0.3706, 0.8076)        # #17, cross-head screw cap
GEAR_BAND = (0.0, 0.0322, 1.0, 0.0869)              # Atlas4 #6, eight raised square blocks per repeat, without its rails
BOLT_BAND = (0.0, 0.5693, 1.0, 0.6689)              # Atlas4 #2, band with eight recessed bolt holes, 1024 x 102 px

ARROW = (0.8794, 0.897, 0.9312, 0.9766)             # Atlas2 #7, white triangle pointing to -U, 106 x 163 px
CAUTION_MOVING = (0.4131, 0.6899, 0.5869, 0.813)     # Atlas2 #17, CAUTION MOVING PARTS, black on yellow, 356 x 252 px
CODE_MXS = (0.0126, 0.3857, 0.1285, 0.4034)          # Atlas2 #41, white stencil code MXS-2859-B, 237 x 36 px
CODE_SERIAL = (0.0132, 0.2373, 0.123, 0.2495)        # Atlas2 #49, white serial D0124D0000E4, 225 x 25 px
HAZARD = (0.0, 0.0, 0.25, 0.0498)                    # Atlas2 #66, yellow and black stripes at 45 degrees, 512 x 102 px:
HAZARD_PAIRS = 5                                     # it holds five stripe pairs along U and tiles along U
# Painted faces' lines (PAINT_LINE): Keen's classic panel seam (Decals_Atlas_A_01 #58, below) on that atlas's paintable
# variant, or Keen's panel line (Atlas4 #3, PANEL_LINE) on Atlas4's
CLASSIC_PAINT = "PanelingColorable"
SEAMS = "Atlas4_Colorable" if THIN_PAINT else CLASSIC_PAINT
DETAILS, DARK_DETAILS, TEXT = "Atlas3_Colorable", "Atlas3_Darker", "TextAtlasDark"
DARK_BANDS, SIGNS = "Atlas4_Darker", "Atlas2"
# A #36 recess laid on a painted line takes the paint as the line does (the owner: "these #36 decals feel misplaced
# now if they are on a keen seam, is there a paintable version", 2026-12-15). Dark ones with the thin line (look
# test C) "just don't fit in with the seams on paintable textures", over dark lines either (2026-12-17).
LINE_RECESS = DETAILS
# The radome's fixed white shell: Keen's classic panel seam (Decals_Atlas_A_01 #58, a groove with one bevelled
# side, 2048 x 34 px) on the plain decal material, a fixed mid grey lighter than Atlas4 #3 in its Darker variant
# (the owner: "they look too contrasted right now", "go with Keen's classic seam", 2026-12-13). In game it vanishes a
# few metres off (the owner: "the seam lines on the radome disappear when i pull back only a few meters", h89): the
# game clips a cutout decal under alpha 0.5, and Decals_Atlas_A_01's alpha mask carries every mip, so from mip 5 its
# line averages to 0.47; Atlas3's and Atlas4's masks stop at mip 4, so their lines hold at any distance.
# APOLLO_RADOME_LINE picks: "classic" as above; "wide", the classic seam at Keen's own width, which keeps it 2.3 times
# as far; "darker" and "chrome", Keen's thin panel line (Atlas4 #3) in those fixed colours; "paint", that line in
# its paintable variant, the turret's own painted lines. The owner picked chrome from the h89 sheet, then in look
# test F put the 16 mm classic seam back, fade and all ("I don't like the color of the chrome seams on the radome,
# lets put that back to the classic seam", h90); of look test H asked for "a lighter seam we could use that is the
# same thickness" that holds, and of the h92 sheet (no fixed light grey holds at 16 mm) picked "paint".
RADOME_LINE = os.environ.get("APOLLO_RADOME_LINE", "paint")
LIGHT_BANDS = {"darker": "Atlas4_Darker", "chrome": "Atlas4_Chrome", "paint": "Atlas4_Colorable"}.get(RADOME_LINE,
                                                                                                    "Decals")
CLASSIC_SEAM = (0.0, 0.0073, 1.0, 0.0239)
# Its scratches: light marks across the strip at u 0.13 and 0.14, 0.96, and fainter from 0.75 to 0.86 and under 0.14
# (read from the atlas's cm and add alpha), which read as broken lines where a line's U crossed them (the owner's
# "broken miters", 2026-12-14). Every line's U is kept in the clean run between (grooves.py).
CLASSIC_CLEAN_U = (0.15, 0.74)
LINE_PIECES = {"Decals": CLASSIC_SEAM, CLASSIC_PAINT: CLASSIC_SEAM}  # each material's line piece; else PANEL_LINE
LINE_WIDTHS = {LIGHT_BANDS: 0.037 if RADOME_LINE == "wide" else THIN_W, DARK_BANDS: THIN_W,
               "Atlas4_Colorable": THIN_W}  # else SEAM_W
# A gap between two plates, where Keen's classic seam reads as a bead roll pressed into one sheet: Decals_Atlas_A_01
# #49, a groove with near-symmetric walls (2048 x 27 px, transparent round its box, even along U), on SEAMS at the
# classic seam's texel size, 29 mm. On the access hatches and the lines splitting the shrouds from the footplate (the
# owner, from the h70 sheet: "I want the access hatches to be 49", "the horizontal lines that split the raised
# shrouds from the footplate to be 49 too", 2026-12-15). Drawn inside Decals.gaps().
GAP_SEAM = (0.0, 0.2954, 1.0, 0.3086)
GAP_W = 0.029
# In game #49 drew as a wide doubled line, a dark rim each side of a light middle, not the thin dark gap Blender showed
# (the owner, of the h85 look test: "some of the decals look like the wrong type", marking a hatch and a fold line,
# 2026-12-17). Of the two lines offered in game (h86 look test) the owner picked A, "thin", Keen's panel line (Atlas4
# #3, a V groove with a dark centre) on its paintable variant at THIN_W: "thinner but cleaner and more like a panel
# split"; B, "classic", Keen's classic seam as on the rest of the paint, "just looks like all keen seams"
# (2026-12-17). APOLLO_GAP_LINE picks; "gap" is #49 as through h85.
THIN_GAP = "Atlas4_Colorable"
GAP_LINE = os.environ.get("APOLLO_GAP_LINE", "thin")
GAP_LINES = {"thin": (THIN_GAP, None, None), "gap": (None, GAP_SEAM, GAP_W)}   # material, piece, width (None: SEAMS')
# Its bolts, on the same material and atlas: bolt head #1, a round head with two opposed notches (Decals_Atlas_A_01,
# 50 x 53 px), light bare metal (the owner: "make the bolts lighter to match the seams", then "number 1" from the
# sheet of the eleven heads, 2026-12-13)
LIGHT_DETAILS = "Decals"
CLASSIC_BOLT = (0.0034, 0.9712, 0.0278, 0.9971)
BOLT_PIECES = {LIGHT_DETAILS: CLASSIC_BOLT}          # the bolt head each material draws; else SUNKEN_BOLT
# The radome hatch's ports in brushed steel, like those bolts (the owner: "What are you gonna do about the still dark
# bits?", 2026-12-13); the vent stays black, an opening. Its #36 pulls take the paint, as its lines do (h94)
STEEL_DETAILS = "Atlas3_Chrome"
MATERIALS = list(dict.fromkeys([SEAMS, CLASSIC_PAINT, DETAILS, DARK_DETAILS, TEXT, DARK_BANDS, SIGNS, LIGHT_BANDS,
                                 LIGHT_DETAILS, STEEL_DETAILS, THIN_GAP]))


def line_piece(material: str) -> tuple[float, float, float, float]:
    """The atlas box a seam on this material is drawn with."""
    return LINE_PIECES.get(material, PANEL_LINE)


def line_width(material: str) -> float:
    return LINE_WIDTHS.get(material, SEAM_W)


@dataclass(frozen=True)
class RecessPiece:
    """A trapezoid recess on Atlas3 as it is laid against a line: s runs along its wide edge, t from the wide edge
    to the narrow one. A piece keeps its own proportions and is only ever scaled as a whole: pieces with a
    stretched middle (round h10) the owner found "apparent and ugly", asking to "leave them vanilla length and
    only scale them if needed" (2026-12-12)."""
    origin: tuple[float, float]     # uv at s 0, t 0
    along: tuple[float, float]      # uv step over the whole of s
    across: tuple[float, float]     # uv step over the whole of t
    length_px: float
    depth_px: float

    def depth(self, length: float) -> float:
        """How far the piece reaches from its wide edge when that edge is length long."""
        return length * self.depth_px / self.length_px

    def uv(self, s: float, t: float) -> tuple[float, float]:
        return (self.origin[0] + self.along[0] * s + self.across[0] * t,
                self.origin[1] + self.along[1] * s + self.across[1] * t)

    def handed(self) -> float:
        return self.along[0] * self.across[1] - self.along[1] * self.across[0]


# Atlas3 #36, long bar with slanted ends, 988 x 122 px: an even floor with a wall all round. Keen lays it along
# edges at 329 x 41 mm (199 to 498 long) on large grid (se-dev-blender, keen-style/standard-parts). Here the wall
# on its wide side, the last 30 px, is cut off, so the floor runs out to the seam or edge it lies against: the
# owner, "all of those #36 decals need to be cut along the long edge just enough so the slope is hidden"
# (2026-12-12). The cut lies on the wall's crease, where the piece is at its full 988 px.
LONG_RECESS = RecessPiece((0.0088, 0.2036), (0.4824, 0.0), (0.0, 0.0449), 988, 92)
# The whole piece, its wall all round, where a recess lies against no seam or edge: the #36 at the foot of each of
# the six dark trapezoid pads round the cone (the owner: "the #36 decal on those same plates should be adjusted so
# they are uncut", 2026-12-19, h96).
WHOLE_RECESS = RecessPiece((0.0088, 0.1890), (0.4824, 0.0), (0.0, 0.0595), 988, 122)
# A recess lies this far above the other decals, so it covers the half of a panel line it is laid over. The owner
# chose the overlap over a line cut to half its width under the recess (round h13): "I can see white texture in
# between, just let it overlap" (2026-12-12). The game does not sort overlapping decals by height (se-dev-blender,
# references/decals.md: depth test without depth write), and in the h85 look test the lines drew over the recesses
# and the hinges, so each line is cut away under what the game draws of a decal over it (overlays.py). The lift
# only shows them on top in Blender.
OVER_SEAM = 0.0005
# Atlas3 #8 (the trapezoid wedge, uv box 0.6504, 0.8179 to 0.731, 0.9946, 165 x 362 px, wide edge on the left) is
# not used on the footplate: it has too few pixels to be laid large (a whole one 0.88 m wide, round h11, was "too
# low" in resolution, "that needs to stay small"), and the owner then set it aside, "just use 36" (2026-12-12).

# The two access hatches, ACCESS 01 on the footplate's prow and ACCESS 02 on the cone's front, are alike (the owner:
# "Make that access 2 panel match the access 1 panel in size and decals", 2026-12-13). The hatch's top and bottom
# are its stencil's.
ACCESS_HATCH = (0.88, 0.64) # across, top to bottom (on the cone: across at its middle height, then up the slope)
HATCH_CUT = 0.07            # the corners are cut off from this far before the corner; every other line's corner that
                            # turns 45 degrees or more and is no join has the small chamfer (CORNER_CUT)
HATCH_CHAMFER = 0.010       # the cut's own two corners' chamfer: at CORNER_CUT the corners read as round (the owner:
                            # "the Access panels corners are too close to the chamfers so they look too round", then
                            # 10 mm, the least a SEAM_W line's 45 degree turn takes without folding over, 2026-12-14)
HATCH_SLOT = (0.0925, 0.09, 0.0423)  # a pill slot pointing into each cut corner: its centre this far in from both
                            # sides, its length and width (the piece's own 110 x 234 px; 40 mm stretched it 6%)
HATCH_RECESS = 0.48         # a #36 recess against the top: the owner's blue mark on the footplate's h24 straight-down
                            # view, 0.48 m long ("add a 36 decal at the blue marks", 2026-12-12,
                            # refs/footplate-markup-8-2026-12-12.png)
HINGE = (0.25, 0.075, 0.1695)  # two hinges, #27 pockets laid over the bottom seam across it: this far each side of
                            # the middle, across, along the hatch (the owner: "put them centered on the bottom of both
                            # of those panels, over the seam decal. My hope is it looks like a hinge", 2026-12-13;
                            # "I want the hinge decals on the access panels 50% larger", 2026-12-15, from 5 x 11.3 cm)

GLYPH_CAP_PX = 123.0
GLYPHS = {   # TextAtlas: character -> (u0, v0, u1, v1, width px)
    "A": (0.0205, 0.8604, 0.0977, 0.9805, 79), "B": (0.1709, 0.8604, 0.2490, 0.9805, 80),
    "C": (0.3203, 0.8604, 0.3994, 0.9805, 81), "D": (0.4639, 0.8604, 0.5420, 0.9805, 80),
    "E": (0.6143, 0.8604, 0.6855, 0.9805, 73), "F": (0.7520, 0.8604, 0.8242, 0.9805, 74),
    "G": (0.8828, 0.8604, 0.9609, 0.9805, 80), "H": (0.0205, 0.6943, 0.0918, 0.8164, 73),
    "I": (0.1680, 0.6943, 0.1836, 0.8145, 16), "J": (0.2480, 0.6943, 0.3125, 0.8164, 66),
    "K": (0.3857, 0.6943, 0.4600, 0.8164, 76), "L": (0.5215, 0.6943, 0.5801, 0.8164, 60),
    "M": (0.6348, 0.6943, 0.7500, 0.8164, 118), "N": (0.8164, 0.6943, 0.8926, 0.8164, 78),
    "O": (0.0195, 0.5283, 0.0986, 0.6484, 81), "P": (0.1709, 0.5283, 0.2471, 0.6484, 78),
    "R": (0.4668, 0.5283, 0.5439, 0.6484, 79), "S": (0.6094, 0.5283, 0.7031, 0.6484, 96),
    "T": (0.7539, 0.5283, 0.8389, 0.6484, 87), "U": (0.8984, 0.5283, 0.9746, 0.6504, 78),
    "V": (0.0156, 0.3623, 0.0986, 0.4844, 85), "W": (0.1641, 0.3623, 0.2871, 0.4844, 126),
    "X": (0.3516, 0.3623, 0.4375, 0.4844, 88), "Y": (0.4961, 0.3623, 0.5811, 0.4844, 87),
    "Z": (0.6416, 0.3623, 0.7266, 0.4824, 87),
    "1": (0.0410, 0.1963, 0.0752, 0.3164, 35), "2": (0.1602, 0.1963, 0.2461, 0.3164, 88),
    "3": (0.3037, 0.1963, 0.3867, 0.3164, 85), "4": (0.4521, 0.1963, 0.5342, 0.3164, 84),
    "5": (0.5879, 0.1963, 0.6768, 0.3164, 91), "6": (0.7402, 0.1963, 0.8281, 0.3164, 90),
    "7": (0.8779, 0.1963, 0.9648, 0.3164, 89), "8": (0.0156, 0.0215, 0.1016, 0.1416, 88),
    "9": (0.1572, 0.0215, 0.2422, 0.1416, 87), "0": (0.3027, 0.0215, 0.3877, 0.1416, 87),
}


def chamfered(pts, cut):
    """The polygon with every corner clipped by cut along both of its edges."""
    pts = [Vector(p) for p in pts]
    out = []
    for i, p in enumerate(pts):
        before, after = pts[i - 1], pts[(i + 1) % len(pts)]
        out.append(p + (before - p).normalized() * cut)
        out.append(p + (after - p).normalized() * cut)
    return out


SHARP_TURN = 44.0           # degrees: a line's corner that turns this much or more is cut off by a chamfer. The
                            # owner: "I want every decal seam that is 45 degrees or sharper that isn't an a join to
                            # have a small clean chamfer" (2026-12-12); the degree is room for rounding and for a 45
                            # degree corner laid on a sloping face (the prow's top turns its panel's 44.4, h65)
THIN_CORNER_CUT = 0.0075    # that chamfer starts this far before the corner, about half a line width. At 0.03 the
                            # owner found it "too large, I want it even smaller", and at 0.015 "halve them again"
                            # (2026-12-12), on a 16 mm line
CORNER_CUT = THIN_CORNER_CUT if THIN_PAINT else 0.0175   # on a SEAM_W line: half its width as before, and long
                            # enough that the classic seam's inner edge does not fold over on a square corner (10.8 mm)


def corner_cut(width: float) -> float:
    """The chamfer of a line this wide."""
    return CORNER_CUT if width > (THIN_W + SEAM_W) / 2 else THIN_CORNER_CUT


def faceted(pts, start, closed=True, small=CORNER_CUT, stretch: Callable[[Vector], float] | None = None):
    """The polyline with each corner cut off by one straight piece, from start before the corner to start after
    it: a hard 45 degree cut on a square corner (the owner found turns in 22.5 degree steps too soft,
    2026-12-12). A corner that turns less than SHARP_TURN stays a plain kink, and so do an open line's two ends,
    where it joins an edge or another line. A cut longer than small leaves corners of its own that turn 45
    degrees, and each of those gets a small chamfer of that size too (the owner: "I want that 7.5mm chamfer on
    those 45 degree angles too", 2026-12-13). stretch, for points in a frame whose x is not true metres
    everywhere (a cone panel's), gives the true metres per unit of x at a point; each corner is cut in those."""
    pts = [Vector(p) for p in pts]
    n = len(pts)
    out = []
    for i, p in enumerate(pts):
        if not closed and i in (0, n - 1):
            out.append(p)
            continue
        k = stretch(p) if stretch else 1.0
        to_prev, to_next = (_stretched(q - p, k) for q in (pts[i - 1], pts[(i + 1) % n]))
        a, b = to_prev.normalized(), to_next.normalized()
        turn = math.pi - a.angle(b)
        reach = min(start, 0.45 * to_prev.length, 0.45 * to_next.length)
        if turn < math.radians(SHARP_TURN) or reach < 1e-4:
            out.append(p)
            continue
        out += [p + _stretched(d * reach, 1 / k) for d in (a, b)]
    return out if start <= small else faceted(out, small, closed, small, stretch)


def _stretched(v: Vector, k: float) -> Vector:
    """v with its x times k."""
    v = v.copy()
    v.x *= k
    return v


Corner = tuple[Vector, tuple[float, float]]     # a decal face's corner: its point on the surface and its uv
SMALLEST_PIECE = 1e-7       # m2: a cut-off piece of a decal face smaller than this is dropped


@dataclass(frozen=True)
class Hole:
    """A recess's mouth (or a raised pad's foot): a flat convex outline (counter-clockwise seen from outside) on a
    surface with normal nrm, whose walls stand square to that surface, or upright. A decal on the surface round it
    is cut off at its edge. Decals farther than depth from the mouth's plane (on the recess's floor, on the pad's
    top) are left alone."""
    points: tuple[Vector, ...]
    nrm: Vector
    depth: float
    upright: bool = False

    def walls(self) -> list[tuple[Vector, Vector]]:
        """Each wall as a point on it and the direction square to it, into the hole."""
        pts = self.points
        centre = sum(pts, Vector()) / len(pts)
        out = []
        for a, b in zip(pts, pts[1:] + pts[:1]):
            inward = (UP if self.upright else self.nrm).cross(b - a).normalized()
            out.append((a, inward if inward.dot(centre - a) > 0 else -inward))
        return out

    def at_mouth(self, corners: list[Corner]) -> bool:
        """Does a decal face lie at the height of the mouth?"""
        heights = [(p - self.points[0]).dot(self.nrm) for p, _ in corners]
        return min(heights) > -self.depth and max(heights) < self.depth

    def outside(self, corners: list[Corner]) -> list[list[Corner]]:
        """A convex decal face less what lies over the hole: itself if it clears the hole, else its pieces."""
        if not self.at_mouth(corners):
            return [corners]
        pieces, rest = [], corners
        for on_wall, inward in self.walls():
            pieces.append(cut(rest, on_wall, -inward))
            rest = cut(rest, on_wall, inward)
        if area(rest) < SMALLEST_PIECE:
            return [corners]
        return [piece for piece in pieces if area(piece) >= SMALLEST_PIECE]


def cut(corners: list[Corner], on_line: Vector, keep: Vector) -> list[Corner]:
    """The part of a convex face on the side of a plane that keep points to (the plane passes through on_line,
    square to keep)."""
    out = []
    for (p, uv), (q, uv_q) in zip(corners, corners[1:] + corners[:1]):
        side_p, side_q = (p - on_line).dot(keep), (q - on_line).dot(keep)
        if side_p >= 0:
            out.append((p, uv))
        if side_p * side_q < 0:
            t = side_p / (side_p - side_q)
            out.append((p.lerp(q, t), (uv[0] + (uv_q[0] - uv[0]) * t, uv[1] + (uv_q[1] - uv[1]) * t)))
    return out


def area(corners: list[Corner]) -> float:
    """Measured from the first corner: mathutils vectors are single precision, and summed about the origin, 4 m out,
    the rounding (about 1e-6 m2) hid pieces of no size from SMALLEST_PIECE."""
    pts = [p for p, _ in corners]
    if len(pts) < 3:
        return 0.0
    o = pts[0]
    return sum(((a - o).cross(b - o) for a, b in zip(pts[1:], pts[2:])), Vector()).length / 2


class Decals:
    """One bmesh per decal material. holes: the recesses in the surface the decals lie on; a decal face is cut
    off at the edge of each."""

    def __init__(self, seed=866, holes: tuple[Hole, ...] = ()):
        self.meshes = {}
        self.random = random.Random(seed)
        self.holes = holes
        self.gap = False

    def _mesh(self, material):
        if material not in self.meshes:
            bm = bmesh.new()
            self.meshes[material] = (bm, bm.loops.layers.uv.verify())
        return self.meshes[material]

    def face(self, material, pts, uvs, nrm, lift=DL) -> list[bmesh.types.BMFace]:
        """One decal face on a surface with normal nrm; pts lie on the surface. What of it lies over a hole is
        cut off. Returns the faces made."""
        bm, uv = self._mesh(material)
        made = []
        nrm = Vector(nrm).normalized()
        pieces = [list(zip((Vector(p) for p in pts), uvs))]
        for hole in self.holes:
            pieces = [part for piece in pieces for part in hole.outside(piece)]
        for piece in pieces:
            if area(piece) < SMALLEST_PIECE:      # a seam's end tip of no size: its UVs have no area, which the
                continue                          # skill's shading_check faults (the normal map flips)
            pts = [p + nrm * lift for p, _ in piece]
            uvs = [st for _, st in piece]
            newell = sum((a.cross(b) for a, b in zip(pts, pts[1:] + pts[:1])), Vector())
            if newell.dot(nrm) < 0:
                pts, uvs = pts[::-1], uvs[::-1]
            f = bm.faces.new([bm.verts.new(p) for p in pts])
            for loop, st in zip(f.loops, uvs):
                loop[uv].uv = st
            made.append(f)
        return made

    @contextmanager
    def uncut(self):
        """Faces made inside are not cut at the holes: they are moved after (a line laid flat, then wrapped round an
        edge), and cut where they lie (cut_holes). Cut while flat, the band's part of a run to the floor lay under
        the skirt's side of a bracket's pad and lost a slanting strip (h67)."""
        holes, self.holes = self.holes, ()
        try:
            yield
        finally:
            self.holes = holes

    @contextmanager
    def gaps(self):
        """Lines on SEAMS made inside part plates (GAP_LINE: Keen's panel line, or #49) instead of Keen's classic
        seam; with GAP_LINE "classic" they stay classic seams."""
        self.gap = True
        try:
            yield
        finally:
            self.gap = False

    def cut_holes(self, material, faces: list[bmesh.types.BMFace]) -> None:
        """Faces moved after they were made (uncut) cut at the holes where they lie, as face() cuts a new one."""
        bm, uv = self._mesh(material)
        for f in faces:
            f.normal_update()
            corners = [(loop.vert.co - f.normal * DL, tuple(loop[uv].uv)) for loop in f.loops]
            if all(hole.outside(corners) == [corners] for hole in self.holes):
                continue
            nrm = f.normal.copy()
            bmesh.ops.delete(bm, geom=[f], context='FACES')
            self.face(material, [p for p, _ in corners], [st for _, st in corners], nrm)

    def line_material(self, material=SEAMS) -> str:
        """The material seam() lays a line of material in: GAP_LINE's inside gaps()."""
        if self.gap and material == SEAMS and GAP_LINE in GAP_LINES:
            return GAP_LINES[GAP_LINE][0] or material
        return material

    def seam(self, pts, nrm, closed=False, width=None, material=SEAMS, tips=(False, False), cuts=(None, None),
             onto=None):
        """A panel line along pts with mitred corners, width wide (default: its material's). tips: does the (start,
        end) stop on another line's centre? Such an end closes in a point there instead of a square cut, from that
        line's edge: onto is its width (default this line's). cuts: the direction the (start, end) is cut along
        instead of square across, for a line that goes on over a fold: the fold's direction, so the line does not hang
        over the fold where it crosses at a slant. Returns its faces."""
        gap = self.gap and material == SEAMS and GAP_LINE in GAP_LINES
        material = self.line_material(material)
        box =(GAP_LINES[GAP_LINE][1] if gap else None) or line_piece(material)
        width = width or (GAP_LINES[GAP_LINE][2] if gap else None) or line_width(material)
        point = (onto or width) / 2
        ends = [Vector(p) for p in pts]
        nrm = Vector(nrm).normalized()
        n = len(ends)
        pts = list(ends)
        if tips[0]:
            pts[0] = ends[0] + (ends[1] - ends[0]).normalized() * point
        if tips[1]:
            pts[-1] = ends[-1] + (ends[-2] - ends[-1]).normalized() * point
        sides = []
        for i, p in enumerate(pts):
            before = pts[i - 1] if (closed or i > 0) else None
            after = pts[(i + 1) % n] if (closed or i < n - 1) else None
            d_in = (p - before).normalized() if before is not None else (after - p).normalized()
            d_out = (after - p).normalized() if after is not None else d_in
            s_in, s_out = nrm.cross(d_in), nrm.cross(d_out)
            bisector = (s_in + s_out).normalized()
            cut = cuts[0] if i == 0 else cuts[1] if i == n - 1 else None
            if cut is not None and not closed:
                along_fold = Vector(cut) - nrm * nrm.dot(cut)
                bisector = along_fold.normalized() * (1.0 if along_fold.dot(s_in) > 0 else -1.0)
            sides.append(bisector * (width / 2 / max(bisector.dot(s_in), 0.3)))
        u0, v0, _, v1 = box
        u = u0
        made = []
        for i in range(n if closed else n - 1):
            j = (i + 1) % n
            u_next = u + (pts[j] - pts[i]).length * SEAM_U_PER_M
            made += self.face(material, [pts[i] - sides[i], pts[j] - sides[j], pts[j] + sides[j], pts[i] + sides[i]],
                              [(u, v0), (u_next, v0), (u_next, v1), (u, v1)], nrm)
            u = u_next
        reach = point * SEAM_U_PER_M
        for wanted, i, u_base, u_tip in ((tips[0], 0, u0, u0 - reach), (tips[1], n - 1, u, u + reach)):
            if wanted:
                made += self.face(material, [pts[i] - sides[i], pts[i] + sides[i], ends[i]],
                                  [(u_base, v0), (u_base, v1), (u_tip, (v0 + v1) / 2)], nrm)
        return made

    def quad(self, material, centre, nrm, u_dir, width, height, box, turn_deg=0.0, lift=DL):
        """An atlas piece width (along u_dir) by height, turned turn_deg about the normal."""
        nrm = Vector(nrm).normalized()
        u_dir = (Vector(u_dir) - nrm * Vector(u_dir).dot(nrm)).normalized()
        v_dir = nrm.cross(u_dir)
        ca, sa = math.cos(math.radians(turn_deg)), math.sin(math.radians(turn_deg))
        u_dir, v_dir = u_dir * ca + v_dir * sa, v_dir * ca - u_dir * sa
        c = Vector(centre)
        a, b = u_dir * (width / 2), v_dir * (height / 2)
        bu0, bv0, bu1, bv1 = box
        self.face(material, [c - a - b, c + a - b, c + a + b, c - a + b],
                  [(bu0, bv0), (bu1, bv0), (bu1, bv1), (bu0, bv1)], nrm, lift)

    def piece(self, p, nrm, along, box, length, width=None, material=DETAILS):
        """An atlas piece whose texture V runs along a direction: length along it, width across (default: the
        piece's own proportion)."""
        nrm = Vector(nrm).normalized()
        width = width or length * (box[2] - box[0]) / (box[3] - box[1])
        self.quad(material, p, nrm, Vector(along).cross(nrm), width, length, box)

    def loop(self, pts, nrm, inset=0.0, cut=0.0, width=None, small=CORNER_CUT):
        """A closed panel line round a polygon, optionally moved inward by inset; cut is how far before each corner
        its turn begins, small the chamfer on the cut's own corners."""
        pts = self.inset_points(pts, nrm, inset) if inset else [Vector(p) for p in pts]
        self.seam(faceted(pts, cut, small=small) if cut else pts, nrm, closed=True, width=width)

    @staticmethod
    def inset_points(pts, nrm, inset):
        """A planar polygon's corners moved inward by inset."""
        pts = [Vector(p) for p in pts]
        newell = sum((a.cross(b) for a, b in zip(pts, pts[1:] + pts[:1])), Vector())
        inward = Vector(nrm).normalized() * (1.0 if newell.dot(nrm) > 0 else -1.0)
        moved = []
        for i, p in enumerate(pts):
            before, after = pts[i - 1], pts[(i + 1) % len(pts)]
            s_in, s_out = inward.cross((p - before).normalized()), inward.cross((after - p).normalized())
            bisector = (s_in + s_out).normalized()
            moved.append(p + bisector * (inset / max(bisector.dot(s_in), 0.3)))
        return moved

    def tick(self, p, nrm, along, length, width=None):
        """A short thin line centred on p (the sheet's grey tick marks)."""
        half = Vector(along).normalized() * (length / 2)
        self.seam([Vector(p) - half, Vector(p) + half], nrm, width=width)

    def outlined_slot(self, p, nrm, along, length, width, line=THIN_W):
        """The outline of a shallow slot: a thin closed line round a long rectangle with clipped ends."""
        nrm = Vector(nrm).normalized()
        a = Vector(along).normalized() * (length / 2)
        b = nrm.cross(Vector(along)).normalized() * (width / 2)
        p = Vector(p)
        self.seam(chamfered([p - a - b, p + a - b, p + a + b, p - a + b], width * 0.3), nrm, closed=True, width=line)

    def bolt(self, p, nrm, size=BOLT, material=DETAILS, square_to=None):
        """A sunken bolt head size tall and as wide as its piece's own proportion (bolt head #1 is 50 x 53 px),
        turned to a random angle so the heads look individually tightened. square_to: lay it square to that
        direction, turned a random number of quarter turns, on a strip too narrow for its corners at any angle."""
        nrm = Vector(nrm).normalized()
        box = BOLT_PIECES.get(material, SUNKEN_BOLT)
        if square_to is None:
            u_dir, turn = nrm.orthogonal(), self.random.uniform(0, 360)
        else:
            u_dir, turn = Vector(square_to), 90.0 * self.random.randrange(4)
        self.quad(material, p, nrm, u_dir, size * (box[2] - box[0]) / (box[3] - box[1]), size, box, turn)

    def slot(self, p, nrm, along, length, width=None, material=DETAILS):
        """A pill slot lying along a direction (a handle slot or a slot mark)."""
        box = LONG_SLOT if length / (width or length / 4.4) > 3.2 else PILL_SLOT
        width = width or length * (box[2] - box[0]) / (box[3] - box[1])
        nrm = Vector(nrm).normalized()
        self.quad(material, p, nrm, nrm.cross(Vector(along)), width, length, box)

    def recess(self, a, b, inward, nrm, piece: RecessPiece, material=DARK_DETAILS):
        """A dark trapezoid recess on a flat surface with its wide edge from a to b, reaching toward inward as far
        as the piece's own proportions take it."""
        a, b, nrm = Vector(a), Vector(b), Vector(nrm).normalized()
        run = b - a
        reach = Vector(inward) - nrm * nrm.dot(inward)
        reach = (reach - run * (reach.dot(run) / run.length_squared)).normalized() * piece.depth(run.length)
        if piece.handed() * run.cross(reach).dot(nrm) < 0:
            a, run = b, -run        # the piece reads the same from both ends; unmirrored, its relief stays a recess
        self.face(material, [a, a + run, a + run + reach, a + reach],
                  [piece.uv(0, 0), piece.uv(1, 0), piece.uv(1, 1), piece.uv(0, 1)], nrm, lift=DL + OVER_SEAM)

    @staticmethod
    def _letters(string, height):
        """(letter, offset of its centre along the line, width), with the string centred on offset 0."""
        gap, space = 0.20 * height, 0.55 * height
        widths = [space if ch == " " else height * GLYPHS[ch][4] / GLYPH_CAP_PX for ch in string]
        x = -(sum(widths) + gap * (len(string) - 1)) / 2
        letters = []
        for ch, w in zip(string, widths):
            if ch != " ":
                letters.append((ch, x + w / 2, w))
            x += w + gap
        return letters

    def text(self, centre, nrm, up, string, height):
        """Dark stencil lettering centred on a point; up is the direction of the letters' tops."""
        nrm = Vector(nrm).normalized()
        read = Vector(up).cross(nrm).normalized()
        for ch, x, w in self._letters(string, height):
            self.quad(TEXT, Vector(centre) + read * x, nrm, read, w, height, GLYPHS[ch][:4])

    def text_on(self, string, height, locate):
        """Lettering along a line that is not straight: locate(offset) gives (point, normal, reading direction)."""
        for ch, x, w in self._letters(string, height):
            p, nrm, read = locate(x)
            self.quad(TEXT, p, nrm, read, w, height, GLYPHS[ch][:4])

    def finish(self, prefix, col, parent, smooth=False):
        """One object per material. smooth welds the faces and shades them smooth, for a band round a curve."""
        for material, (bm, _) in self.meshes.items():
            if smooth:
                bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
                for f in bm.faces:
                    f.smooth = True
            me = bpy.data.meshes.new(prefix + material)
            bm.to_mesh(me)
            bm.free()
            me.materials.append(bpy.data.materials.get(material))
            ob = bpy.data.objects.new("Decals_%s%s" % (prefix, material), me)
            ob["is_decal"] = True
            ob.visible_shadow = False
            col.objects.link(ob)
            ob.parent = parent
            ob.matrix_parent_inverse = parent.matrix_world.inverted()
