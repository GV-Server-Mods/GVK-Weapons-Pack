"""Drop zero-area faces from every mesh in the frozen AvengerTurret.blend (an editor; run before each export).

MwmBuilder loads the exported FBX with Assimp's FindInvalidData step [HARD, MwmBuilder MyModelBuilder.cs]: one
zero-length normal in a material's mesh makes Assimp throw that mesh's whole normal array away and rebuild it from
the faces. Base_PlinthBody had 64 zero-area faces in PaintedMetal_Darker after the stage 10 cull, so the plinth
frame exported with about half its normals pointing in and drew near black in SE Icon Studio (owner, 2026-12-02).
A zero-area face covers nothing, so deleting it changes no surface; every kept corner keeps its normal
(cull_buried._delete). A zero-length edge leaves its corners with no normal at all (a 19-sided plinth face had
six), so its two ends are merged and every other corner keeps its normal.

    blender -b AvengerTurret.blend --python tools/drop_degenerate.py -- [--apply]

Without --apply it only reports. With it, it deletes the faces and saves the file.
"""
import os
import sys

import bmesh
import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cull_buried import _delete  # noqa: E402

AREA = 1e-8     # m²; the smallest real face here (bevel strips, decal pieces) is far larger
EDGE = 1e-6     # m; an edge this short joins two vertices on one point


def scan():
    """-> {mesh name: (object name, [face indices under AREA], zero-length edges, kept corners with a zero normal)}"""
    out = {}
    for o in list(bpy.data.objects):
        if o.type != "MESH" or o.data.name in out:
            continue
        me = o.data
        tiny = [p.index for p in me.polygons if p.area < AREA]
        bad = set(tiny)
        short = sum(1 for e in me.edges if (me.vertices[e.vertices[0]].co - me.vertices[e.vertices[1]].co).length < EDGE)
        zero = sum(1 for p in me.polygons if p.index not in bad
                   for li in p.loop_indices if me.corner_normals[li].vector.length < 0.5)
        if tiny or short or zero:
            out[me.name] = (o.name, tiny, short, zero)
    return out


def _weld(me):
    """Merge the ends of zero-length edges (a 19-sided plinth face had six: no corner normal there)."""
    key = lambda c, v: (tuple(round(x, 4) for x in c), tuple(round(x, 5) for x in v))
    cn = {}
    for p in me.polygons:
        for li in p.loop_indices:
            cn[key(p.center, me.vertices[me.loops[li].vertex_index].co)] = me.corner_normals[li].vector.copy()
    bm = bmesh.new()
    bm.from_mesh(me)
    ends = {v for e in bm.edges if e.calc_length() < EDGE for v in e.verts}
    bmesh.ops.remove_doubles(bm, verts=list(ends), dist=EDGE)
    bm.to_mesh(me)
    bm.free()
    me.update()
    out = []
    for p in me.polygons:
        for li in p.loop_indices:
            n = cn.get(key(p.center, me.vertices[me.loops[li].vertex_index].co))
            out.append(tuple(n if n is not None and n.length > 0.5 else p.normal))
    me.normals_split_custom_set(out)
    me.update()


def fix(me, tiny, short):
    if tiny:
        _delete(me, set(tiny))
    if short:
        _weld(me)
    cn = [c.vector.copy() for c in me.corner_normals]
    if any(v.length < 0.5 for v in cn):
        for p in me.polygons:
            for li in p.loop_indices:
                if cn[li].length < 0.5:
                    cn[li] = p.normal.copy()
        me.normals_split_custom_set([tuple(v) for v in cn])
        me.update()


if __name__ == "__main__":
    apply = "--apply" in sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else False
    found = scan()
    for name, (obj, tiny, short, zero) in sorted(found.items()):
        print("DEGENERATE %s (%s): zero-area faces %d, zero-length edges %d, zero-normal corners %d"
              % (obj, name, len(tiny), short, zero))
    if apply and found:
        for name, (_, tiny, short, _) in found.items():
            fix(bpy.data.meshes[name], tiny, short)
        left = scan()
        print("LEFT", {n: (len(t), s, z) for n, (_, t, s, z) in left.items()})
        bpy.ops.wm.save_mainfile()
        print("SAVED", bpy.data.filepath)
