"""Bottom deck decals = the top deck's, mirrored (owner, 2026-11-29: the bottom's seams "are incomplete and don't
match the ones on the top"). Rerunnable; run after durability_decals.install() and before the decal snap.

Every decal face with all its corners at z <= -Z0 is deleted, then every one with all its corners at z >= Z0 is
copied to -z with its winding reversed and its corner normals mirrored. Body is its own mirror image for
|z| >= 0.95 (deck, moat, rim and the rim band's outer faces), so each copy sits as far off the bottom as its original
sits off the top. This replaces vanilla's bottom rim decals, whose joint and corner lines sit elsewhere (|u| 1.2 and
2.76 against the top's 1.49 and 3.02) and stop short of each other, and gives the bottom the top's corner plates,
joint lines through the clamps, and bolts. Decals_Atlas2 is left alone: mirrored signs would read backwards.

    exec(open(r"<this file>").read()); apply()
"""
import os
import bpy, bmesh
from mathutils import Vector

REPO = os.path.abspath(globals().get("__file__") or bpy.data.filepath).rpartition(os.sep + "Source" + os.sep)[0]
TOOLS = os.path.join(REPO, "Source", "HeavyTurretMount", "tools") + "\\"
SUB = "GVK_HeavyTurretMount_3x3x1"
Z0 = 1.0                     # no decal face crosses |z| = 1.0
SKIP = ("Decals_Atlas2",)


def _ins():
    ns = {"__name__": "installer"}
    exec(open(TOOLS + "install_sides.py").read(), ns)
    return ns


def apply():
    ins = _ins()
    out = {}
    for ob in list(bpy.data.collections["Main (%s)" % SUB].objects):
        if ob.type != "MESH" or not ob.name.startswith("Decals_") or ob.name in SKIP:
            continue
        bm = ins["bm_with_cn"](ob)                          # world space, corner normals in '_cn'
        uvs = list(bm.loops.layers.uv.values())
        cnl = bm.loops.layers.float_vector["_cn"]
        side = lambda f, s: all(v.co.z * s >= Z0 for v in f.verts)
        old = [f for f in bm.faces if side(f, -1)]
        bmesh.ops.delete(bm, geom=old, context="FACES")
        top = [f for f in bm.faces if side(f, 1)]          # mesh order: the copies keep the top's draw order
        vmap = {}
        for f in top:
            loops = list(f.loops)[::-1]
            vs = []
            for l in loops:
                v = vmap.get(l.vert)
                if v is None:
                    v = vmap[l.vert] = bm.verts.new(Vector((l.vert.co.x, l.vert.co.y, -l.vert.co.z)))
                vs.append(v)
            g = bm.faces.new(vs)
            g.material_index, g.smooth = f.material_index, f.smooth
            for lg, lf in zip(g.loops, loops):
                for uv in uvs:
                    lg[uv].uv = lf[uv].uv
                n = Vector(lf[cnl])
                lg[cnl] = (n.x, n.y, -n.z)
        ins["write_back"](ob, bm, list(ob.data.materials))
        bm.free()
        out[ob.name] = (len(old), len(top))
    return out
