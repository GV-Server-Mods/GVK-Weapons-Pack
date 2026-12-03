"""Split every face with more than three corners into triangles in the frozen AvengerTurret.blend (an editor; run
before each export, before drop_degenerate.py).

The export splits faces into triangles itself and gets some wrong [HARD, 2026-12-02, .mwm read back against the
.blend]: ElR_GunPod's 12-cornered front bevel strip, with 8 corners in a line along one edge, reached the .mwm as one
real triangle and a fan of zero-area ones from a corner on that line, so half the strip was missing in game (owner's
screenshot: a wedge of sky beside the mantlet). The LODs lost far more (concave n-gons and bent quads). Blender's
own split covers every face, so the exporter gets triangles only. Every corner keeps its normal, UVs and material;
collision meshes are left alone (Havok builds its own shapes from them).

    blender -b AvengerTurret.blend --python tools/triangulate.py -- [--apply]

Without --apply it only reports. With it, it splits the faces and saves the file.
"""
import math
import sys

import bmesh
import bpy

KEEP = "tri_keep_normal"


def meshes():
    """-> {mesh: first object using it} for every exported, non-collision mesh with a face over three corners."""
    out = {}
    for sc in bpy.data.scenes:
        for c in sc.collection.children_recursive:
            if c.name.startswith("Collision") or not hasattr(c, "seut") or c.seut.scene is not sc:
                continue
            for o in c.all_objects:
                me = o.data if o.type == "MESH" else None
                if me is None or me.library or me in out:
                    continue
                if any(p.loop_total > 3 for p in me.polygons):
                    out[me] = o
    return out


def split(me):
    """Triangulate me in place; -> (faces before, faces after, area change m², worst normal change in degrees)."""
    n0, a0 = len(me.polygons), sum(p.area for p in me.polygons)
    cn = [c.vector[:] for c in me.corner_normals]
    att = me.attributes.new(KEEP, "FLOAT_VECTOR", "CORNER")
    att.data.foreach_set("vector", [x for v in cn for x in v])
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3], quad_method="BEAUTY",
                          ngon_method="BEAUTY")
    bm.to_mesh(me)
    bm.free()
    att = me.attributes[KEEP]
    flat = [0.0] * (3 * len(me.loops))
    att.data.foreach_get("vector", flat)
    keep = [tuple(flat[i:i + 3]) for i in range(0, len(flat), 3)]
    me.attributes.remove(att)
    me.normals_split_custom_set(keep)
    me.update()
    worst = max((math.degrees(c.vector.angle(k, 0.0)) for c, k in zip(me.corner_normals, keep)
                 if sum(x * x for x in k) > 0.5), default=0.0)
    return n0, len(me.polygons), sum(p.area for p in me.polygons) - a0, worst


if __name__ == "__main__":
    apply = "--apply" in sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else False
    todo = meshes()
    print("TRIANGULATE meshes %d, faces over 3 corners %d" % (
        len(todo), sum(1 for me in todo for p in me.polygons if p.loop_total > 3)))
    if apply:
        tot = [0, 0, 0.0, 0.0]
        for me in sorted(todo, key=lambda m: m.name):
            r = split(me)
            tot = [tot[0] + r[0], tot[1] + r[1], tot[2] + abs(r[2]), max(tot[3], r[3])]
            if abs(r[2]) > 1e-6 or r[3] > 0.5:
                print("  CHECK %-34s faces %d -> %d  area change %.2e m2  normal change %.2f deg" % ((me.name,) + r))
        print("DONE faces %d -> %d, total area change %.2e m2, worst normal change %.3f deg" % tuple(tot))
        bpy.ops.wm.save_mainfile()
        print("SAVED", bpy.data.filepath)
