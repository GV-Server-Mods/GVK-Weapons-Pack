"""Buried-face cull on the frozen AvengerTurret.blend (stage 10; an editor, run after the freeze).

A face goes when its centre and every corner, nudged 0.5 mm out along its normal, lie inside one closed solid of
the same scene (se-dev-seut bpy-recipes.md, "Buried faces"; ported from HurricanePlatform/tools/cull.py). Each
scene holds one moving part, so no turn can show a face cut here. Closed solid: a connected island whose every
edge has two faces. Inside: an odd number of hits along two rays. Decal and glass faces are never cut and never
count as solid. Highlight meshes (the ones a detector names) are never cut but still hide faces of other parts.
Kitbashed vanilla parts are cut like the rest (owner: trim vanilla parts too). Every kept corner keeps the normal
it had, so no shading moves.

    blender -b AvengerTurret.blend --python tools/cull_buried.py -- [--apply]

Without --apply it only reports. With it, it deletes the faces (plus the loose edges and vertices left), lists
the decal triangles that lost the surface under them, and saves the file.
"""
import os
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

SNAP = os.path.join(os.path.expanduser("~"), ".agents", "skills", "se-dev-seut", "scripts", "decal_snap.py")
NUDGE = 0.0005
RAYS = (Vector((0.31, 0.52, 0.80)).normalized(), Vector((-0.62, 0.21, -0.75)).normalized())


def _hits(bvh, p, d):
    n = 0
    for _ in range(64):
        hit = bvh.ray_cast(p, d)
        if hit[0] is None:
            return n
        n += 1
        p = hit[0] + d * 1e-6
    return n


def _islands(o, skip):
    """Closed islands of o's solid faces: [(bvh, lo, hi)], and each solid face's island id."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.transform(o.matrix_world)
    bm.faces.ensure_lookup_table()
    solid = [f for f in bm.faces if not skip(f.material_index)]
    seen, out, owner = set(), [], {}
    for f0 in solid:
        if f0.index in seen:
            continue
        stack, faces = [f0], []
        seen.add(f0.index)
        while stack:
            f = stack.pop()
            faces.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g.index not in seen and not skip(g.material_index):
                        seen.add(g.index)
                        stack.append(g)
        ids = {f.index for f in faces}
        closed = all(len([g for g in e.link_faces if g.index in ids]) == 2 for f in faces for e in f.edges)
        k = len(out) if closed else None
        for f in faces:
            owner[f.index] = k
        if closed:
            vs = list({v for f in faces for v in f.verts})
            ix = {v: i for i, v in enumerate(vs)}
            co = [v.co.copy() for v in vs]
            bvh = BVHTree.FromPolygons(co, [[ix[v] for v in f.verts] for f in faces])
            a = np.array(co)
            out.append((bvh, a.min(0) - 1e-4, a.max(0) + 1e-4))
    bm.free()
    return out, owner


def main_col(sc):
    return next((c for c in bpy.data.collections if c.seut.scene is sc and c.name.startswith("Main (")), None)


def _bare(S, col):
    """Decal triangles with no opaque surface under them, per object."""
    _, tb, dec = S["surfaces"](col)
    return {o.name: sum(1 for v, g in S["gaps"](tb, o, kind, False).values() if g is None) for o, kind in dec}


def cull(dry=True):
    S = {"__name__": "decal_snap"}
    exec(open(SNAP, encoding="utf-8").read(), S)
    report, bare = {}, {}
    for sc in bpy.data.scenes:
        col = main_col(sc)
        if col is None:
            continue
        objs = sorted((o for o in col.all_objects if o.type == "MESH"), key=lambda o: o.name)
        keep = {o.get("highlight") for o in col.all_objects if o.type == "EMPTY"}
        keep |= {h.obj.name for o in col.all_objects if o.type == "EMPTY" for h in o.seut.highlight_objects if h.obj}
        before = _bare(S, col) if not dry else {}
        skips, solids, owners = {}, [], {}
        for o in objs:
            k = [S["tech"](m) for m in o.data.materials]
            skips[o.name] = lambda i, k=k: (k[i] if i < len(k) else "") in S["DEC"] | {"GLASS"}
            isl, own = _islands(o, skips[o.name])
            owners[o.name] = (len(solids), own)
            solids += isl
        per = {}
        for o in objs:
            if o.name in keep or o.data.users > 1:
                continue
            base, own = owners[o.name]
            me, M = o.data, o.matrix_world
            R = M.inverted().transposed().to_3x3()
            cut = []
            for p in me.polygons:
                if skips[o.name](p.material_index):
                    continue
                mine = None if own.get(p.index) is None else base + own[p.index]
                n = (R @ p.normal).normalized()
                vs = [M @ me.vertices[v].co for v in p.vertices]
                c = M @ p.center
                # corners, centre, and the middle of each fan triangle and of each side: a big n-gon whose corners
                # and centre are covered can still show between them (a disc over a ring and a hub)
                pts = [q + n * NUDGE for q in vs + [c] + [(c + vs[i] + vs[i - 1]) / 3.0 for i in range(len(vs))]
                       + [(vs[i] + vs[i - 1]) / 2.0 for i in range(len(vs))]]
                a = np.array(pts)
                lo, hi = a.min(0), a.max(0)
                for j, (bvh, blo, bhi) in enumerate(solids):
                    if j == mine or (lo < blo).any() or (hi > bhi).any():
                        continue
                    if all(_hits(bvh, q, d) % 2 for q in pts for d in RAYS):
                        cut.append(p.index)
                        break
            if cut:
                per[o.name] = (len(cut), sum(len(me.polygons[i].vertices) - 2 for i in cut))
                if not dry:
                    _delete(me, set(cut))
        report[sc.name] = per
        if not dry:
            after = _bare(S, col)
            bare[sc.name] = {n: (before.get(n, 0), a) for n, a in after.items() if a != before.get(n, 0)}
    return report, bare


def _delete(me, cut):
    cn = [tuple(c.vector) for c in me.corner_normals]
    keep = [tuple(cn[li] for li in p.loop_indices) for p in me.polygons if p.index not in cut]
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.faces[i] for i in sorted(cut)], context="FACES_ONLY")
    bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context="EDGES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_edges], context="VERTS")
    bm.to_mesh(me)
    bm.free()
    me.normals_split_custom_set([n for f in keep for n in f])     # every kept corner shades as before
    me.update()


if __name__ == "__main__":
    apply = "--apply" in sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else False
    rep, bare = cull(dry=not apply)
    for sc, per in rep.items():
        print("BURIED %s faces %d tris %d" % (sc, sum(v[0] for v in per.values()), sum(v[1] for v in per.values())),
              sorted(per.items(), key=lambda kv: -kv[1][1])[:12])
    print("BURIED_TOTAL tris", sum(v[1] for per in rep.values() for v in per.values()))
    if apply:
        print("BARE decal tris (before, after):", bare)
        bpy.ops.wm.save_mainfile()
        print("SAVED", bpy.data.filepath)
