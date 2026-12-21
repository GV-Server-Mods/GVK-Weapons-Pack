"""The terminal access panel: Keen's Terminal keypad screen in a recess with 45 degree walls, on the tail shroud's top
over the rear seam, facing up and back at an engineer behind the turret (the owner: "we need a terminal access panel
on the back", then "Tail shroud top" and "Flush screen", 2026-12-15). Lying across the seam was the owner's call ("Why
isn't putting it over the seam an option?"): the seam stops at the recess's mouth on each side, as lines stop at every
recess. The screen is its own mesh section, which detector_terminal_1 outlines (se-dev-blender, "Flush vanilla
Terminal keypad screen in a simple beveled deboss" and interaction-highlights: detectors only work on the fixed
base).
"""
import math
from dataclasses import dataclass

import bmesh
import bpy
from mathutils import Matrix, Vector

from build_plate import MOUTH_BAND, SUNK_REACH, HalfSpace, add_convex, cut_from_plate
from decals import Hole

SCREEN = (0.146, 0.250)             # Keen's keypad screen, across and up, portrait
SCREEN_UV = ((0.015, 0.052), (0.530, 0.990))    # its part of terminal_panel_cm: the left half; below v 0.04 the blue
                                                # bleeds across the bottom edge
DEPTH = 0.018                       # the recess, its walls at 45 degrees
FLOOR_MARGIN = 0.010                # the recess's floor round the screen
DETECTOR_PAST = 0.010               # the detector box past the screen's edges
DETECTOR_REACH = (0.030, 0.020)     # and out of the top, and under the screen: the aim ray must enter it
SCREEN_NAME = "TerminalScreen_section_1"
SCREEN_LIFT = 0.0035                # the screen over the floor: it writes depth as the plate does, so not a decal's
                                    # 1.5 mm but that plus the game's 2 mm position step there and 0.5 mm (z-fight scan,
                                    # h76; se-dev-blender "Fixing a flush pair")


@dataclass(frozen=True)
class Terminal:
    """Where the panel sits: its mouth's centre on the top, the top's normal, toward the screen's top edge and to its
    right (as read from outside: right x up = nrm, so its 1 2 3 read left to right)."""
    centre: Vector
    nrm: Vector
    up: Vector

    @property
    def right(self) -> Vector:
        return self.up.cross(self.nrm).normalized()

    def half(self, grow: float) -> tuple[float, float]:
        """The screen's half-sizes (across, up) grown by grow on every side."""
        return SCREEN[0] / 2 + grow, SCREEN[1] / 2 + grow

    def rect(self, grow: float, lift: float) -> list[Vector]:
        """The screen grown by grow, lift along nrm from the top, counter-clockwise from outside."""
        a, b = self.half(grow)
        o = self.centre + self.nrm * lift
        return [o + self.right * (sa * a) + self.up * (sb * b) for sa, sb in ((-1, -1), (1, -1), (1, 1), (-1, 1))]

    def mouth(self) -> list[Vector]:
        return self.rect(FLOOR_MARGIN + DEPTH, 0.0)

    def reach(self) -> float:
        """How far the mouth reaches from the centre toward the screen's top and bottom edges."""
        return self.half(FLOOR_MARGIN + DEPTH)[1]

    def hole(self) -> Hole:
        return Hole(tuple(self.mouth()), self.nrm, MOUTH_BAND)


def recess_bounds(t: Terminal) -> list[HalfSpace]:
    """The cutter: from the floor, DEPTH down, to SUNK_REACH over the top, between four walls at 45 degrees."""
    c, n = t.centre, t.nrm
    out = [HalfSpace(n, n.dot(c) + SUNK_REACH), HalfSpace(-n, -n.dot(c) + DEPTH)]
    across, up = t.half(FLOOR_MARGIN)
    for w, h in ((t.right, across), (-t.right, across), (t.up, up), (-t.up, up)):
        m = (w - n) / math.sqrt(2.0)
        out.append(HalfSpace(m, m.dot(c) + (h + DEPTH) / math.sqrt(2.0)))
    return out


def build_screen(t: Terminal, col, parent) -> bpy.types.Object:
    """The screen, a quad SCREEN_LIFT over the recess's floor on the Terminal material, mapped to the keypad."""
    bm = bmesh.new()
    face = bm.faces.new([bm.verts.new(p) for p in t.rect(0.0, -DEPTH + SCREEN_LIFT)])
    uv = bm.loops.layers.uv.verify()
    (u0, v0), (u1, v1) = SCREEN_UV
    for loop, (u, v) in zip(face.loops, ((u0, v0), (u1, v0), (u1, v1), (u0, v1))):
        loop[uv].uv = (u, v)
    me = bpy.data.meshes.new(SCREEN_NAME)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(bpy.data.materials.get("Terminal"))
    ob = bpy.data.objects.new(SCREEN_NAME, me)
    ob["is_decal"] = True
    ob.visible_shadow = False
    col.objects.link(ob)
    ob.parent = parent
    ob.matrix_parent_inverse = parent.matrix_world.inverted()
    return ob


def build_detector(t: Terminal, screen: bpy.types.Object, col, parent) -> None:
    """detector_terminal_1: a box over the screen and past it, which outlines the screen when aimed into; the
    highlight key and SEUT's list both name the screen (se-dev-blender, interaction-highlights build steps). The
    box is SEUT's: display size 0.5, so its scale is its size."""
    out, under = DETECTOR_REACH
    a, b = t.half(DETECTOR_PAST)
    depth = (out + DEPTH + under) / 2
    centre = t.centre + t.nrm * (out - depth)
    turn = Matrix((t.right, t.up, t.nrm)).transposed().to_4x4()
    e = bpy.data.objects.new("detector_terminal_1", None)
    e.empty_display_type, e.empty_display_size = 'CUBE', 0.5
    col.objects.link(e)
    e.parent = parent
    e.matrix_parent_inverse = parent.matrix_world.inverted()
    e.matrix_basis = Matrix.Translation(centre) @ turn @ Matrix.Diagonal((2 * a, 2 * b, 2 * depth, 1.0))
    e["highlight"] = screen.name
    if hasattr(e, "seut"):
        e.seut.highlight_objects.add().obj = screen


def build_terminal(plate_ob, t: Terminal, col, parent, after: str) -> None:
    bm = bmesh.new()
    add_convex(bm, recess_bounds(t))
    cut_from_plate(plate_ob, bm, "Helper_TerminalRecess", "TerminalRecess", after=after)
    build_detector(t, build_screen(t, col, parent), col, parent)
