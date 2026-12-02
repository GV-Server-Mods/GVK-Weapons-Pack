"""Bevel trim (owner, 2026-12-01: "trim bevels first", after the triangle trim). The bevel modifiers made 25,000 of
the 74,500 solid triangles. This pass keeps the bevel on every edge that shows and drops it on edges that are:

- buried: inside another solid of the same moving part, or inside another island of the same object (fin roots
  in the motor core, collars in their plates);
- contact: lying on another solid's surface with one of their faces on it (the chamfer there only cuts a groove,
  as the owner found on the gussets, 2026-11-29).

Short end edges keep theirs: dropping them left notches at the foot plates' corners (trial, 2026-12-01).

Each bevelled object goes to a weight-limited bevel: weight 1 on the edges its angle limit picked (or its own
weight, if it was weight-limited already) and 0 on the dropped ones. Dropping edges can change the bevels next to
them: it loosens the clamp (the X legs) or reshapes a corner where a kept bevel ends (the saddle's wall corners
under its flange). Where a kept bevel changes, the dropped edges that touch it get their bevel back, and the rest
stay dropped (owner, 2026-12-01: the saddle had kept every bevel over two such corners). An object that still
changes after ROUNDS tries takes the next of LEVELS, and stays as built after the last. Run after every solid is
built and before the decals and welds, which read the surfaces (tools/rebuild_upper.py).

Bevels of SMALL or less go entirely, on every edge (owner, 2026-12-01: "drop them all", 4,500 triangles on 12
hardware parts: clamps, brackets, chute ribs, hatch hardware, caps, pod fittings). Their sharp edges and the
weighted normals keep them shading flat."""
import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

TOL = 0.0005
SAMPLES = (0.25, 0.5, 0.75)
CHECK_TOL = 0.0003
LEVELS = (("buried", "contact"), ("buried",), None)
ROUNDS = 6
SMALL = 0.003


DECAL_TECHNIQUES = {"DECAL", "DECAL_NOPREMULT", "DECAL_CUTOUT"}


def model_solids(col):
    """The opaque meshes under col; decal sheets would read as surfaces the edges under them are buried in."""
    return [o for o in list(col.all_objects) if o.type == 'MESH' and not (o.data.materials and all(
        m and getattr(m.seut, "technique", "") in DECAL_TECHNIQUES for m in o.data.materials))]


def _islands(o):
    """Per island of o: (world BVH, world bbox min, max, set of vertex indices)."""
    me, M = o.data, o.matrix_world
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    seen, out = set(), []
    for v0 in bm.verts:
        if v0.index in seen:
            continue
        st, vs = [v0], set()
        seen.add(v0.index)
        while st:
            v = st.pop()
            vs.add(v.index)
            for e in v.link_edges:
                w = e.other_vert(v)
                if w.index not in seen:
                    seen.add(w.index)
                    st.append(w)
        faces = {f for i in vs for f in bm.verts[i].link_faces}
        idx = sorted(vs)
        remap = {i: k for k, i in enumerate(idx)}
        pts = [M @ bm.verts[i].co for i in idx]
        tris = [tuple(remap[v.index] for v in f.verts) for f in faces]
        if not tris:
            continue
        lo = Vector([min(p[k] for p in pts) for k in range(3)]) - Vector((TOL,) * 3)
        hi = Vector([max(p[k] for p in pts) for k in range(3)]) + Vector((TOL,) * 3)
        out.append((BVHTree.FromPolygons(pts, tris), lo, hi, vs))
    bm.free()
    return out


def _inside_box(p, lo, hi):
    return all(lo[k] <= p[k] <= hi[k] for k in range(3))


def _kind(pts, fnorms, cands):
    """'buried' if every sample is inside one candidate island, 'contact' if every sample is on its surface with a
    face lying on it, else None."""
    for b, lo, hi in cands:
        if not all(_inside_box(p, lo, hi) for p in pts):
            continue
        ds, ns = [], []
        for p in pts:
            h = b.find_nearest(p, 0.05)
            if h[0] is None:
                break
            ds.append((p - h[0]).dot(h[1]))
            ns.append(h[1])
        else:
            if all(d < -TOL for d in ds):
                return "buried"
            if all(abs(d) <= TOL for d in ds) and any(fn.dot(ns[1]) < -0.95 for fn in fnorms):
                return "contact"
    return None


def _snap(o, dg):
    """Evaluated surface of o in world space: BVH and face centres."""
    oe = o.evaluated_get(dg)
    me, M = oe.to_mesh(), o.matrix_world
    vs = [M @ v.co for v in me.vertices]
    out = (BVHTree.FromPolygons(vs, [tuple(p.vertices) for p in me.polygons]), [M @ p.center for p in me.polygons])
    oe.to_mesh_clear()
    return out


def _kd(pts_by_key):
    """KDTree over {key: [points]}, each point indexed by its key's position in the returned list."""
    keys = list(pts_by_key)
    kd = KDTree(max(1, sum(len(p) for p in pts_by_key.values())))
    for j, key in enumerate(keys):
        for p in pts_by_key[key]:
            kd.insert(p, j)
    kd.balance()
    return kd, keys


def _changed(before, after, dropped, near):
    """Face centres farther than near from a dropped edge that are off the other surface (both ways): where a
    kept bevel came out different."""
    kd, keys = _kd(dropped)
    out = []
    for (bvh, _), (_, cents) in ((before, after), (after, before)):
        for c in cents:
            if keys and kd.find(c)[2] <= near:
                continue
            h = bvh.find_nearest(c, 0.01)
            if h[0] is None or (h[0] - c).length > CHECK_TOL:
                out.append(c)
    return out


def _culprits(changed, segs, verts, drop):
    """Dropped edges that share a vertex with the kept bevels nearest the changed face centres."""
    kd, keys = _kd({i: segs[i] for i in segs if i not in drop})
    if not keys:
        return set(drop)
    back = set()
    for c in changed:
        for _, j, _ in kd.find_n(c, 4):
            vs = verts[keys[j]]
            back |= {i for i in drop if verts[i] & vs}
    return back


def trim_bevels(objs):
    """objs: the solids of the model. Drops bevels by LEVELS, per object the most it can while its kept bevels come
    out unchanged. Returns dropped edges per kind, edges given back, objects per level, and the objects left as
    they were."""
    small = []
    for o in objs:
        for bv in [m for m in o.modifiers if m.type == 'BEVEL' and m.width <= SMALL + 1e-6]:
            me, slot = o.data, bv.material
            o.modifiers.remove(bv)
            small.append(o.name)
            if 0 < slot == len(me.materials) - 1 and not any(p.material_index == slot for p in me.polygons):
                me.materials.pop(index=slot)          # the worn-edge material only the bevel's faces used
    by_part = {}
    for o in objs:
        by_part.setdefault(o.get("part", "?"), []).append(o)
    isl = {o.name: _islands(o) for o in objs}
    plan = {}                       # name -> (bevel, was weighted, w0 list, {edge: kind}, {edge: samples}, {edge: verts})
    for o in objs:
        bv = next((m for m in o.modifiers if m.type == 'BEVEL'), None)
        if bv is None:
            continue
        me, M = o.data, o.matrix_world
        R = M.to_3x3()
        # bmesh only reads here (edge order matches the mesh); the weights go straight into the mesh attribute, so
        # kitbashed parts keep their custom normals.
        bm = bmesh.new()
        bm.from_mesh(me)
        bw = bm.edges.layers.float.get("bevel_weight_edge")
        weighted = bv.limit_method == 'WEIGHT'
        own = isl[o.name]
        others = [(b, lo, hi) for q in by_part[o.get("part", "?")] if q is not o for b, lo, hi, _ in isl[q.name]]
        w0 = [0.0] * len(me.edges)
        on = set()
        for e in bm.edges:
            if bw:
                w0[e.index] = e[bw]
            if len(e.link_faces) == 2:
                f0, f1 = e.link_faces
                if (e[bw] > 0.0 if (weighted and bw) else (not weighted and f0.normal.angle(f1.normal, 0.0) > bv.angle_limit)):
                    on.add(e.index)
        kinds, segs, verts = {}, {}, {}
        for e in bm.edges:
            if e.index not in on:
                continue
            a, b = M @ e.verts[0].co, M @ e.verts[1].co
            pts = [a.lerp(b, t) for t in SAMPLES]
            fn = [(R @ f.normal).normalized() for f in e.link_faces]
            cands = [(t, lo, hi) for t, lo, hi, vs in own if e.verts[0].index not in vs] + others
            kinds[e.index] = _kind(pts, fn, cands)
            n = max(2, int((a - b).length / (0.5 * bv.width)) + 1)
            segs[e.index] = [a.lerp(b, t / (n - 1)) for t in range(n)]
            verts[e.index] = {e.verts[0].index, e.verts[1].index}
        bm.free()
        plan[o.name] = (bv, weighted, w0, kinds, segs, verts)
    if not plan:
        return {"small removed": sorted(small)}
    sc = objs[0].users_scene[0]
    vl = sc.view_layers[0]
    vl.update()
    before = {n: _snap(bpy.data.objects[n], vl.depsgraph) for n in plan}

    def level_drop(n, lv):
        return {i for i, k in plan[n][3].items() if k in lv} if lv else set()
    state = {n: [0, level_drop(n, LEVELS[0]), 0] for n in plan}           # level index, dropped edges, rounds
    given = {n: 0 for n in plan}
    todo, level_of = list(plan), {}
    while todo:
        for n in todo:
            bv, weighted, w0, kinds, _, _ = plan[n]
            me = bpy.data.objects[n].data
            if LEVELS[state[n][0]] is None:            # nothing dropped: as built
                bv.limit_method = 'WEIGHT' if weighted else 'ANGLE'
                w = w0
            else:
                drop = state[n][1]
                w = [0.0] * len(me.edges)
                for i in kinds:
                    w[i] = 0.0 if i in drop else (w0[i] if weighted else 1.0)
                bv.limit_method = 'WEIGHT'
            at = me.attributes.get("bevel_weight_edge") or me.attributes.new("bevel_weight_edge", 'FLOAT', 'EDGE')
            at.data.foreach_set("value", w)
        vl.update()
        left = []
        for n in todo:
            bv, _, _, kinds, segs, verts = plan[n]
            lvl, drop, rounds = state[n]
            if LEVELS[lvl] is None or not drop:
                level_of[n] = LEVELS[lvl]
                continue
            ch = _changed(before[n], _snap(bpy.data.objects[n], vl.depsgraph), {i: segs[i] for i in drop},
                          2.0 * bv.width + 0.001)
            if not ch:
                level_of[n] = LEVELS[lvl]
                continue
            back = _culprits(ch, segs, verts, drop)
            if back and back != drop and rounds < ROUNDS:
                state[n] = [lvl, drop - back, rounds + 1]
                given[n] += len(back)
            else:
                state[n] = [lvl + 1, level_drop(n, LEVELS[lvl + 1]), 0]
                given[n] = 0
            left.append(n)
        todo = left
    stats = {"buried": 0, "contact": 0, "kept": 0}
    for n, (_, _, _, kinds, _, _) in plan.items():
        drop = state[n][1] if level_of.get(n) else set()
        for i, k in kinds.items():
            stats[k if i in drop else "kept"] += 1
    stats["given back"] = {n: g for n, g in given.items() if g and level_of.get(n)}
    stats["levels"] = {"+".join(lv) if lv else "none": sum(1 for v in level_of.values() if v == lv) for lv in LEVELS}
    stats["as_built"] = sorted(n for n, v in level_of.items() if not v)
    stats["small removed"] = sorted(small)
    return stats
