"""Markings, zone by zone (owner, 2026-11-29: industrial density, every label where a crew would need it).

Zone 1 (X frames, braces, bearings, equipment box) has none. Its data plates, warning signs and grease points were
built and then removed (owner, 2026-11-30: "I don't like any of them"); earlier the L / R side letters and the
outriggers' hazard stripes were dropped (owner, 2026-11-29: "look dumb").

Zone 2 (radome, pods, drums), from the sketch (owner, 2026-11-30): LIFT between each pod's lifting eyes and the
drum numbers on the loading lids only; no pod side numbers and no radome designation. The MAGNET, AMMO and HIGH
VOLTAGE signs already there stay. Text runs to +y on a +x face, -y on a -x face, +x on a -y face, -x on a +y face,
upright.
"""
import bmesh
from mathutils import Vector
import common as C
import build_decals as D
import build_pod_details as PD

# TextAtlas (1024 px): letters and digits share a 123 px cap height (atlas-regions.md, "TextAtlas").
GLYPHS = {
    "A": (0.0205, 0.8604, 0.0977, 0.9805), "B": (0.1709, 0.8604, 0.249, 0.9805), "C": (0.3203, 0.8604, 0.3994, 0.9805),
    "D": (0.4639, 0.8604, 0.542, 0.9805), "E": (0.6143, 0.8604, 0.6855, 0.9805), "F": (0.752, 0.8604, 0.8242, 0.9805),
    "G": (0.8828, 0.8604, 0.9609, 0.9805), "H": (0.0205, 0.6943, 0.0918, 0.8164), "I": (0.168, 0.6943, 0.1836, 0.8145),
    "J": (0.248, 0.6943, 0.3125, 0.8164), "K": (0.3857, 0.6943, 0.46, 0.8164), "L": (0.5215, 0.6943, 0.5801, 0.8164),
    "M": (0.6348, 0.6943, 0.75, 0.8164), "N": (0.8164, 0.6943, 0.8926, 0.8164), "O": (0.0195, 0.5283, 0.0986, 0.6484),
    "P": (0.1709, 0.5283, 0.2471, 0.6484), "Q": (0.3154, 0.5107, 0.3984, 0.6484), "R": (0.4668, 0.5283, 0.5439, 0.6484), "S": (0.6094, 0.5283, 0.7031, 0.6484),
    "T": (0.7539, 0.5283, 0.8389, 0.6484), "U": (0.8984, 0.5283, 0.9746, 0.6504), "V": (0.0156, 0.3623, 0.0986, 0.4844),
    "W": (0.1641, 0.3623, 0.2871, 0.4844), "X": (0.3516, 0.3623, 0.4375, 0.4844), "Y": (0.4961, 0.3623, 0.5811, 0.4844),
    "Z": (0.6416, 0.3623, 0.7266, 0.4824),
    "1": (0.041, 0.1963, 0.0752, 0.3164), "2": (0.1602, 0.1963, 0.2461, 0.3164), "3": (0.3037, 0.1963, 0.3867, 0.3164),
    "4": (0.4521, 0.1963, 0.5342, 0.3164), "5": (0.5879, 0.1963, 0.6768, 0.3164), "6": (0.7402, 0.1963, 0.8281, 0.3164),
    "7": (0.8779, 0.1963, 0.9648, 0.3164), "8": (0.0156, 0.0215, 0.1016, 0.1416), "9": (0.1572, 0.0215, 0.2422, 0.1416),
    "0": (0.3027, 0.0215, 0.3877, 0.1416),
}
CAP_PX, GAP, SPACE = 123.0 / 1024.0, 0.14, 0.5     # letter gap and word space in cap heights
OFF = 0.0015                                      # flat decals stand this far off their face
LIFT_CAP, DRUM_CAP = 0.022, 0.085
SIDES = {"+x": (Vector((0, 1, 0)), Vector((1, 0, 0))), "-x": (Vector((0, -1, 0)), Vector((-1, 0, 0))),
         "+y": (Vector((-1, 0, 0)), Vector((0, 1, 0))), "-y": (Vector((1, 0, 0)), Vector((0, -1, 0)))}
UP = Vector((0.0, 0.0, 1.0))


def text_width(s, cap):
    w = 0.0
    for i, ch in enumerate(s):
        w += (GAP * cap if i else 0.0) + (SPACE * cap if ch == " " else (GLYPHS[ch][2] - GLYPHS[ch][0]) / CAP_PX * cap)
    return w


def lay_text(bm, uvl, s, c, right, up, cap):
    """One line of capitals and digits centred on c, its cap height cap; tops on the cap line (Q's tail drops)."""
    x = -0.5 * text_width(s, cap)
    for i, ch in enumerate(s):
        x += GAP * cap if i else 0.0
        if ch == " ":
            x += SPACE * cap
            continue
        u0, v0, u1, v1 = GLYPHS[ch]
        gw, gh = (u1 - u0) / CAP_PX * cap, (v1 - v0) / CAP_PX * cap
        D._add_flat_quad(bm, uvl, c + right * (x + 0.5 * gw) + up * (0.5 * cap - 0.5 * gh), right, up, gw, gh, GLYPHS[ch])
        x += gw


def build_zone2_markings(col, d):
    """LIFT on each pod's top between its lifting eyes, upright for someone standing outboard; the drum numbers, 1 on
    the +x drum and 2 on the -x one, under the AMMO sign on each loading lid."""
    for pfx in ("AzB_Mark", "ElL_Mark", "ElR_Mark"):
        C.clear_collection_objects(col, prefix=pfx)
    C.ensure_materials(["TextAtlas"])
    _, _, _, zt, _, gx, _ = PD.pod_frame(d)
    for side, sx in (("L", 1), ("R", -1)):
        bm = bmesh.new()
        uvl = bm.loops.layers.uv.verify()
        lay_text(bm, uvl, "LIFT", Vector((sx * gx, PD.EYE_Y, zt + OFF)), Vector((0, sx, 0)), Vector((-sx, 0, 0)), LIFT_CAP)
        D._new_decal_obj(bm, "El%s_MarkLift" % side, col, "TextAtlas", "AvengerElevCenter")
    _, _, y1, zd = d["ammo_drum"]
    lid = y1 + 0.028                    # the loading lid's face: 3 cm thick, 2 mm into the drum end (build_ammo_drums)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.verify()
    for sx, s in ((1, "1"), (-1, "2")):
        lay_text(bm, uvl, s, Vector((sx * d["ammo_drum_x"], lid + OFF, zd - 0.10)), Vector((-1, 0, 0)), UP, DRUM_CAP)
    D._new_decal_obj(bm, "AzB_MarkDrums", col, "TextAtlas", "AvengerAzimuth")
