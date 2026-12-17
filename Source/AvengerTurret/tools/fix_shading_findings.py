"""Fix the Avenger's 8 shading findings in place (owner, 2026-12-14: "explain ... that doesn't mean it was made right").
Every fix rewrites only the corner normals it names and keeps every other corner's normal as it was.
blender -b <blend> --python sh8_fix.py [-- save]"""
import math, sys
import bpy, bmesh
from mathutils import Vector
sys.path.insert(0, r"C:\Users\blayl\AppData\Roaming\orca\claude-profiles\76b84d57-eb6b-453f-9663-5990038b5194\home\skills\se-dev-blender\scripts")
import shading_check as SC
SAVE = "save" in sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else False


def corner_normals(me):
    return [Vector(c.vector) for c in me.corner_normals]


def edge_faces(me):
    ef = {}
    for p in me.polygons:
        for k in p.edge_keys:
            ef.setdefault(k, []).append(p.index)
    return ef


def set_sharp(me, keys):
    a = me.attributes.get("sharp_edge") or me.attributes.new("sharp_edge", "BOOLEAN", "EDGE")
    idx = {e.key: e.index for e in me.edges}
    for k in keys:
        a.data[idx[k]].value = True


def weighted_copy(o, smooth_faces=(), sharp_keys=()):
    """Corner normals of a copy of o with the given faces smooth, edges sharp and WeightedNormal (FACE_AREA,
    weight 100, keep_sharp) applied."""
    me2 = o.data.copy()
    for f in smooth_faces:
        me2.polygons[f].use_smooth = True
    set_sharp(me2, sharp_keys)
    if me2.has_custom_normals:
        me2.normals_split_custom_set([(0, 0, 0)] * len(me2.loops))  # zero = back to auto normals before the modifier
    tmp = bpy.data.objects.new("_wn_tmp", me2)
    bpy.context.scene.collection.objects.link(tmp)
    m = tmp.modifiers.new("WN", "WEIGHTED_NORMAL"); m.mode = "FACE_AREA"; m.weight = 100; m.keep_sharp = True
    dg = bpy.context.evaluated_depsgraph_get()
    ev = tmp.evaluated_get(dg).to_mesh()
    out = corner_normals(ev)
    tmp.evaluated_get(dg).to_mesh_clear()
    bpy.data.objects.remove(tmp); bpy.data.meshes.remove(me2)
    return out


def apply(o, new, loops, smooth_faces=(), sharp_keys=()):
    me = o.data
    old = corner_normals(me)
    for f in smooth_faces:
        me.polygons[f].use_smooth = True
    set_sharp(me, sharp_keys)
    want = [new[i] if i in loops else old[i] for i in range(len(old))]
    me.normals_split_custom_set([tuple(v) for v in want])
    got = corner_normals(me)
    kept = max((got[i].angle(old[i], 0) for i in range(len(old)) if i not in loops), default=0)
    hit = max((got[i].angle(want[i], 0) for i in loops), default=0)
    print("FIX %-24s loops %4d  others moved max %.2f deg  target miss max %.2f deg" % (o.name, len(loops), math.degrees(kept), math.degrees(hit)))


def flat_strips(o):
    """Flat faces in curved strips (rounded corners, rings): smooth inside the strip, sharp at its border."""
    me = o.data
    adj, _ = SC._edge_adjacency(me)
    F = SC._curved_components(me, adj, want_smooth=False, min_deg=4.0, max_deg=34.0, min_faces=4)
    border = [k for k, fs in edge_faces(me).items() if len([f for f in fs if f in F]) == 1]
    new = weighted_copy(o, F, border)
    loops = {li for f in F for li in me.polygons[f].loop_indices}
    apply(o, new, loops, F, border)


def whole(o):
    new = weighted_copy(o)
    apply(o, new, set(range(len(o.data.loops))))


def soft_fold(o, faces, min_deg, loop_faces):
    """A groove's edge faces bent by the wide panels beside it: its edges with the panels (turns of min_deg or
    more) go sharp, so the groove shades as one even curve between crisp edges."""
    me = o.data
    keys = [k for k, fs in edge_faces(me).items() if len(fs) == 2 and (fs[0] in faces or fs[1] in faces)
            and math.degrees(me.polygons[fs[0]].normal.angle(me.polygons[fs[1]].normal, 0)) >= min_deg]
    new = weighted_copy(o, (), keys)
    loops = {li for f in loop_faces for li in me.polygons[f].loop_indices}
    apply(o, new, loops, (), keys)


def slivers(o):
    """Merge the short edge of each decal sliver whose UVs collapse to a line; keep every other corner normal."""
    me = o.data
    uv = me.uv_layers.active.data
    bad = []
    for p in me.polygons:
        us = [uv[li].uv.x for li in p.loop_indices]; vs = [uv[li].uv.y for li in p.loop_indices]
        if max(us) - min(us) < 1e-6 or max(vs) - min(vs) < 1e-6:
            bad.append(p.index)
    old = {}
    for p in me.polygons:
        for li in p.loop_indices:
            old.setdefault(tuple(round(c, 5) for c in me.vertices[me.loops[li].vertex_index].co), []).append(
                (Vector(p.normal), Vector(me.corner_normals[li].vector)))
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
    pairs = []
    for fi in bad:
        f = bm.faces[fi]
        e = min(f.edges, key=lambda e: e.calc_length())
        pairs.append((e.verts[0], e.verts[1]))
    for a, b in pairs:
        if a.is_valid and b.is_valid:
            bmesh.ops.pointmerge(bm, verts=[a, b], merge_co=a.co.copy())
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=1e-5)
    bm.to_mesh(me); bm.free()
    want = []
    for p in me.polygons:
        for li in p.loop_indices:
            cands = old.get(tuple(round(c, 5) for c in me.vertices[me.loops[li].vertex_index].co))
            want.append(tuple(max(cands, key=lambda t: t[0].dot(p.normal))[1]) if cands else tuple(p.normal))
    me.normals_split_custom_set(want)
    got = corner_normals(me)
    miss = max(Vector(want[i]).angle(got[i], 0) for i in range(len(got)))
    print("FIX %-24s slivers %d merged, faces now %d, normal miss max %.2f deg" % (o.name, len(bad), len(me.polygons), math.degrees(miss)))


O = bpy.data.objects
for n in ("Base_PlinthBody", "AzB_Pwr_El_ElecBox", "AzB_Pwr_El_StatusLamp"):
    flat_strips(O[n])
slivers(O["AzB_WeldsFrame"])
soft_fold(O["Az_RadomeShell"], {525, 545}, 12.0, {525, 524, 546, 545})
for n in ("Barrels_FlashHiders", "Sgt_El_CameraIR", "Sgt_El_CameraLens"):
    whole(O[n])
bpy.context.window.scene = bpy.data.scenes["GVK_AvengerTurret"]
if SAVE:
    bpy.ops.wm.save_mainfile()
    print("SAVED", bpy.data.filepath)
