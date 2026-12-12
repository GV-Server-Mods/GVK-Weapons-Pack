"""Decal quads on the vanilla atlases: panel seams, sunken bolts, slots and lettering.

Every piece is a flat face 1.5 mm off its surface with UVs on a vanilla decal material, as on the Artemis
(Source/ArtemisRailgun/builders/build_decals.py). Nothing here adds depth: real steps stay in the part builders.
"""
import math
import random
import bpy
import bmesh
from mathutils import Vector

DL = 0.0015                 # stand-off from the surface
SEAM_W = 0.016              # panel line width
SEAM_U_PER_M = 0.5          # the line texture repeats along U

PANEL_LINE = (0.0, 0.4834, 1.0, 0.5166)             # Atlas4 #3, 1024 x 34 px
SUNKEN_BOLT = (0.9399, 0.7520, 0.9990, 0.8105)      # Atlas3 #14, domed head in a counterbore
PILL_SLOT = (0.0049, 0.6929, 0.0586, 0.8071)        # Atlas3 #15, 110 x 234 px
LONG_SLOT = (0.0049, 0.4429, 0.0586, 0.6826)        # Atlas3 #20, 110 x 491 px
KEYED_BORE = (0.3774, 0.6899, 0.4976, 0.8105)       # Atlas3 #10, round bore with keyways

SEAMS, DETAILS, DARK_DETAILS, TEXT = "Atlas4_Colorable", "Atlas3_Colorable", "Atlas3_Darker", "TextAtlasDark"
MATERIALS = [SEAMS, DETAILS, DARK_DETAILS, TEXT]

GLYPH_CAP_PX = 123.0
GLYPHS = {   # TextAtlas: letter -> (u0, v0, u1, v1, width px)
    "A": (0.0205, 0.8604, 0.0977, 0.9805, 79), "D": (0.4639, 0.8604, 0.5420, 0.9805, 80),
    "E": (0.6143, 0.8604, 0.6855, 0.9805, 73), "H": (0.0205, 0.6943, 0.0918, 0.8164, 73),
    "I": (0.1680, 0.6943, 0.1836, 0.8145, 16), "M": (0.6348, 0.6943, 0.7500, 0.8164, 118),
    "R": (0.4668, 0.5283, 0.5439, 0.6484, 79), "T": (0.7539, 0.5283, 0.8389, 0.6484, 87),
    "U": (0.8984, 0.5283, 0.9746, 0.6504, 78), "V": (0.0156, 0.3623, 0.0986, 0.4844, 85),
    "Z": (0.6416, 0.3623, 0.7266, 0.4824, 87),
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


class Decals:
    """One bmesh per decal material."""

    def __init__(self, seed=866):
        self.meshes = {}
        self.random = random.Random(seed)

    def _mesh(self, material):
        if material not in self.meshes:
            bm = bmesh.new()
            self.meshes[material] = (bm, bm.loops.layers.uv.verify())
        return self.meshes[material]

    def face(self, material, pts, uvs, nrm):
        """One decal face on a surface with normal nrm; pts lie on the surface."""
        bm, uv = self._mesh(material)
        nrm = Vector(nrm).normalized()
        pts = [Vector(p) + nrm * DL for p in pts]
        newell = sum((a.cross(b) for a, b in zip(pts, pts[1:] + pts[:1])), Vector())
        if newell.dot(nrm) < 0:
            pts, uvs = pts[::-1], uvs[::-1]
        f = bm.faces.new([bm.verts.new(p) for p in pts])
        for loop, st in zip(f.loops, uvs):
            loop[uv].uv = st

    def seam(self, pts, nrm, closed=False, width=SEAM_W, material=SEAMS):
        """A panel line along pts with mitred corners."""
        pts = [Vector(p) for p in pts]
        nrm = Vector(nrm).normalized()
        n = len(pts)
        sides = []
        for i, p in enumerate(pts):
            before = pts[i - 1] if (closed or i > 0) else None
            after = pts[(i + 1) % n] if (closed or i < n - 1) else None
            d_in = (p - before).normalized() if before is not None else (after - p).normalized()
            d_out = (after - p).normalized() if after is not None else d_in
            s_in, s_out = nrm.cross(d_in), nrm.cross(d_out)
            bisector = (s_in + s_out).normalized()
            sides.append(bisector * (width / 2 / max(bisector.dot(s_in), 0.3)))
        u0, v0, _, v1 = PANEL_LINE
        u = u0
        for i in range(n if closed else n - 1):
            j = (i + 1) % n
            u_next = u + (pts[j] - pts[i]).length * SEAM_U_PER_M
            self.face(material, [pts[i] - sides[i], pts[j] - sides[j], pts[j] + sides[j], pts[i] + sides[i]],
                      [(u, v0), (u_next, v0), (u_next, v1), (u, v1)], nrm)
            u = u_next

    def quad(self, material, centre, nrm, u_dir, width, height, box, turn_deg=0.0):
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
                  [(bu0, bv0), (bu1, bv0), (bu1, bv1), (bu0, bv1)], nrm)

    def bolt(self, p, nrm, size=0.045, material=DETAILS):
        """A sunken bolt head, turned to a random angle so the heads look individually tightened."""
        nrm = Vector(nrm).normalized()
        self.quad(material, p, nrm, nrm.orthogonal(), size, size, SUNKEN_BOLT, self.random.uniform(0, 360))

    def slot(self, p, nrm, along, length, width=None, material=DETAILS):
        """A pill slot lying along a direction (a handle slot or a slot mark)."""
        box = LONG_SLOT if length / (width or length / 4.4) > 3.2 else PILL_SLOT
        width = width or length * (box[2] - box[0]) / (box[3] - box[1])
        nrm = Vector(nrm).normalized()
        self.quad(material, p, nrm, nrm.cross(Vector(along)), width, length, box)

    def text(self, centre, nrm, up, string, height):
        """Dark stencil lettering centred on a point; up is the direction of the letters' tops."""
        nrm = Vector(nrm).normalized()
        read = Vector(up).cross(nrm).normalized()
        gap, space = 0.20 * height, 0.55 * height
        widths = [space if ch == " " else height * GLYPHS[ch][4] / GLYPH_CAP_PX for ch in string]
        x = -(sum(widths) + gap * (len(string) - 1)) / 2
        for ch, w in zip(string, widths):
            if ch != " ":
                self.quad(TEXT, Vector(centre) + read * (x + w / 2), nrm, read, w, height, GLYPHS[ch][:4])
            x += w + gap

    def finish(self, prefix, col, parent):
        for material, (bm, _) in self.meshes.items():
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
