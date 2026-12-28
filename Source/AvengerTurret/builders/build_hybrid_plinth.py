"""Avenger plinth: the finished Heavy Turret Mount (Source/HeavyTurretMount/GVK_HeavyTurretMount_3x3x1.blend),
kitbashed, with the Thor plinth's cargo ports (owner, 2026-11-29: "rebuild the plinth using the latest
version of the heavy turret mount", only the trough and cargo-style ports changing).

- Body and decals: the heavy mount's own, moved down 2.5 m so the plinth spans z -3.75..-1.25.
- Side ports: each side's centre is cut along the old shroud's outline and given the Thor's surround
  (plinth_surround.py), with a backing plate behind the port; the Thor's cargo ports and keypads go in it.
- Top: the heavy mount's top port goes; a ring trench in the Thor's profile takes the azimuth coin
  (plinth_trench.py).
- Bottom: the Thor's cargo port (Pl_Port_D_section_1) in the heavy mount's bottom port opening.
The Thor's port keypads are gone from its .blend (2026-12-28); take them from commit c3f82190 to run this again.
Run from tools/rebuild_plinth.py, then tools/split_subparts.py.
"""
import math
import os

import bpy
import bmesh
from mathutils import Matrix, Vector

import common as C
import plinth_surround as PS
import plinth_trench as PT

HTM_BLEND = os.path.join(C.REPO_DIR, "Source", "HeavyTurretMount", "GVK_HeavyTurretMount_3x3x1.blend")
THOR_BLEND = os.path.join(C.REPO_DIR, "Source", "ThorTurret", "ThorTurret.blend")
HTM_OBJECTS = ("Body", "Decals_Atlas4_Colorable", "Decals_Atlas3_Colorable", "Decals_Atlas3_Darker", "Decals_Atlas2",
               "Decals_Atlas4_Darker", "Decals_Durability_Atlas3_Colorable")
# Thor objects and the shift that brings each from its 6.25 m faces to the plinth's 3.75 m
PORTS = {"F": (0.0, 2.5, 0.0), "B": (0.0, -2.5, 0.0), "L": (-2.5, 0.0, 0.0), "R": (2.5, 0.0, 0.0)}
BACKING = (3.40, 3.44, 0.98)      # plate behind each side port: n from, n to, half size


def _append_objects(blend_path, names, col):
    with bpy.data.libraries.load(blend_path, link=False) as (src, dst):
        avail = set(src.objects)
        dst.objects = [n for n in names if n in avail]
    loaded = {}
    for name, obj in zip([n for n in names if n in avail], dst.objects):
        if obj is not None:
            col.objects.link(obj)
            loaded[name] = obj
    return loaded


def _remap_materials_to_library(obj):
    if obj.type != 'MESH':
        return
    for i, m in enumerate(obj.data.materials):
        if not m:
            continue
        base_name = m.name.split(".")[0]
        if base_name not in bpy.data.materials:
            C.ensure_materials([base_name])
        if base_name in bpy.data.materials:
            obj.data.materials[i] = bpy.data.materials[base_name]


def _world(obj):
    """World matrix from the parent chain: an appended object's matrix_world reads identity until evaluated."""
    if obj.parent is None:
        return obj.matrix_basis.copy()
    return _world(obj.parent) @ obj.matrix_parent_inverse @ obj.matrix_basis


def _bake_shift(obj, delta):
    m = Matrix.Translation(delta) @ _world(obj)
    obj.parent = None
    obj.data.transform(m)
    obj.matrix_basis = Matrix.Identity(4)


def _add_backing(body_ob):
    """A dark plate behind each side port, so no light shows through the plinth past the port; then the faces
    are put in a fixed order."""
    me = body_ob.data
    dark = [m.name for m in me.materials].index("PaintedMetal_Darker")
    n0, n1, h = BACKING
    bm, cnl, uvl = PS.open_bm(me)
    frames = PS.side_frames()
    for M in frames.values():
        box = M @ Matrix.Translation((0.0, -(n0 + n1) / 2, 0.0)) @ Matrix.Diagonal((2 * h, n1 - n0, 2 * h, 1.0))
        res = bmesh.ops.create_cube(bm, size=1.0, matrix=box)
        for f in {f for v in res["verts"] for f in v.link_faces}:
            f.material_index = dark
            f.normal_update()
            ax = max(range(3), key=lambda i: abs(f.normal[i]))
            u, v = [i for i in range(3) if i != ax]
            for l in f.loops:
                l[uvl].uv = (l.vert.co[u] * PS.UV, l.vert.co[v] * PS.UV)
                l[cnl] = f.normal
    C.sort_bm_faces(bm)
    PS.close_bm(bm, me)
    return len(frames)


def _merge_flat(body_ob):
    """Merge the coplanar faces the surround and trench cuts split (2026-12-01 trim: about 1,400 of the body's
    7,400 triangles), keeping material and UV borders. Surviving corners keep their custom normals."""
    me = body_ob.data
    bm, cnl, uvl = PS.open_bm(me)
    t0 = sum(len(f.verts) - 2 for f in bm.faces)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(0.5), use_dissolve_boundaries=False, verts=list(bm.verts),
                             edges=list(bm.edges), delimit={'MATERIAL', 'SEAM', 'SHARP', 'UV'})
    C.sort_bm_faces(bm)
    t1 = sum(len(f.verts) - 2 for f in bm.faces)
    PS.close_bm(bm, me)
    return t0, t1


def _seat_decals(obj, solids, gap=0.0015, reach=0.03):
    """Move each loose decal island of `obj` along its normal to `gap` over the surface behind it. The Thor's
    keypad frame screws float about 9 mm over their plate, and decal_snap.py only lifts decals that sit too low.
    Objects are baked (identity world), so mesh coordinates are world."""
    from mathutils.bvhtree import BVHTree
    P, T = [], []
    for o in solids:
        mats = [m.name if m else "" for m in o.data.materials]
        b0 = len(P)
        P += [v.co.copy() for v in o.data.vertices]
        T += [tuple(b0 + i for i in p.vertices) for p in o.data.polygons if PS.opaque(mats, p)]
    bvh = BVHTree.FromPolygons(P, T)
    me = obj.data
    mats = [m.name if m else "" for m in me.materials]
    bm, cnl, uvl = PS.open_bm(me)
    todo = {f for f in bm.faces if not PS.opaque(mats, f)}
    moved = 0
    while todo:
        isl, stack = set(), [todo.pop()]
        while stack:
            f = stack.pop()
            isl.add(f)
            for v in f.verts:
                for g in v.link_faces:
                    if g in todo:
                        todo.discard(g)
                        stack.append(g)
        verts = {v for f in isl for v in f.verts}
        if any(PS.opaque(mats, g) for v in verts for g in v.link_faces):
            continue
        n = sum((f.normal for f in isl), Vector()).normalized()
        hits = [bvh.ray_cast(f.calc_center_median() + n * 1e-4, -n, reach) for f in isl]
        if any(h[0] is None for h in hits):
            continue
        dist = min(h[3] for h in hits) - 1e-4
        if dist > gap + 1e-3:
            for v in verts:
                v.co -= n * (dist - gap)
            moved += 1
    PS.close_bm(bm, me)
    return moved


def build_hybrid_plinth(col, d):
    """Build the plinth body, its decals, the side surrounds, the ring trench, and the cargo ports and keypads."""
    for pfx in ("Base_Plinth", "Base_Port", "Base_Keypad", "Pl_Port", "Pl_Keypad"):
        C.clear_collection_objects(col, prefix=pfx)

    htm = _append_objects(HTM_BLEND, HTM_OBJECTS, col)
    body_ob = htm.pop("Body")
    body_ob.name = "Base_PlinthBody"
    decal_objs = []
    for name, ob in [("Body", body_ob)] + list(htm.items()):
        if ob is not body_ob:
            ob.name = "Base_Plinth_" + name
            ob.visible_shadow = False
            decal_objs.append(ob)
        _bake_shift(ob, Vector((0.0, 0.0, -2.5)))
        ob["part"] = "Base"
        _remap_materials_to_library(ob)

    rep = {"surround": PS.surround(body_ob, decal_objs),
           "trench": PT.trench(body_ob, decal_objs, d["trench_r_out"], d["z_plinth_top"])}
    rep["backing"] = _add_backing(body_ob)
    rep["merged_tris"] = _merge_flat(body_ob)

    wanted = {"Pl_Port_D_section_1": (0.0, 0.0, 0.0)}
    for s, sh in PORTS.items():
        for pre in ("Pl_Port_", "Pl_Keypad_", "Pl_KeypadFrame_"):
            wanted[pre + s + ("" if pre == "Pl_KeypadFrame_" else "_section_1")] = sh
    loaded = _append_objects(THOR_BLEND, list(wanted), col)
    for name, obj in loaded.items():
        obj.name = name.removesuffix("_section_1")
        _bake_shift(obj, Vector(wanted[name]))
        obj["part"] = "Base"
        _remap_materials_to_library(obj)
    solids = [body_ob] + list(loaded.values())
    rep["screws_seated"] = {n: _seat_decals(o, solids) for n, o in loaded.items() if n.startswith("Pl_KeypadFrame_")}
    rep["ports"] = sorted(loaded)
    rep["missing"] = sorted(set(wanted) - set(loaded))
    return rep
