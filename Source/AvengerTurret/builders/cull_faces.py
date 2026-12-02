"""Contact-face cull (owner, 2026-12-01: "hidden faces that are sandwiched with larger faces can be removed").

A face goes when it lies flat against a closed, opaque solid of the same moving part, facing into it: every sample
over the face is on that solid's surface (within TOL) where the surface faces back (the saddle's flange top under
the radome plate, its walls' tops under the flange, a foot plate on the deck). No camera can get between the two,
and no rotation can, since both move together. A solid only covers if it is closed (an open sheet can be seen
through from behind) and every material on it is opaque. Faces are found on the intact meshes first, then
deleted, so two faces that cover each other both go.

Run on the applied meshes (modifiers applied, stage 10: the cull reads the final surface), from
tools/split_subparts.py before the split. Custom normals survive through plinth_surround's open_bm / close_bm.
"""
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import plinth_surround as PS

TOL = 0.0003
FACING = -0.95
BARY = ((0.98, 0.01, 0.01), (0.01, 0.98, 0.01), (0.01, 0.01, 0.98), (1 / 3, 1 / 3, 1 / 3),
        (0.49, 0.49, 0.02), (0.02, 0.49, 0.49), (0.49, 0.02, 0.49))
OPAQUE = {"MESH"}


def _opaque(me):
    return bool(me.materials) and all(m and getattr(m.seut, "technique", "MESH") in OPAQUE for m in me.materials)


def _islands(o):
    """Per island of o: (world BVH, bbox lo, hi, face index set, closed)."""
    me, M = o.data, o.matrix_world
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    seen, out = set(), []
    for f0 in bm.faces:
        if f0.index in seen:
            continue
        st, fs = [f0], set()
        seen.add(f0.index)
        while st:
            f = st.pop()
            fs.add(f.index)
            for e in f.edges:
                for g in e.link_faces:
                    if g.index not in seen:
                        seen.add(g.index)
                        st.append(g)
        edges = {e for i in fs for e in bm.faces[i].edges}
        closed = all(len(e.link_faces) == 2 for e in edges)
        vids = sorted({v.index for i in fs for v in bm.faces[i].verts})
        remap = {v: k for k, v in enumerate(vids)}
        bm.verts.ensure_lookup_table()
        pts = [M @ bm.verts[v].co for v in vids]
        tris = [tuple(remap[v.index] for v in bm.faces[i].verts) for i in fs]
        lo = Vector([min(p[k] for p in pts) for k in range(3)]) - Vector((TOL,) * 3)
        hi = Vector([max(p[k] for p in pts) for k in range(3)]) + Vector((TOL,) * 3)
        out.append((BVHTree.FromPolygons(pts, tris), lo, hi, fs, closed))
    bm.free()
    return out


def _covered(pts, n, cover):
    for p in pts:
        h = cover.find_nearest(p, 4.0 * TOL)
        if h[0] is None or (h[0] - p).length > TOL or h[1].dot(n) > FACING:
            return False
    return True


def contact_faces(objs):
    """{object name: [face indices]} of the faces in objs pressed against a covering solid of the same part."""
    isl = {o.name: _islands(o) for o in objs}
    covers = {}
    for o in objs:
        if _opaque(o.data):
            covers.setdefault(o.get("part", "?"), []).extend(
                (o.name, b, lo, hi, fs) for b, lo, hi, fs, closed in isl[o.name] if closed)
    out = {}
    for o in objs:
        me, M = o.data, o.matrix_world
        R = M.inverted().transposed().to_3x3()          # normals, right under mirrored scales too
        cands = covers.get(o.get("part", "?"), [])
        if not cands or me.users > 1:                   # a shared mesh would lose the faces on every user
            continue
        vs = [M @ v.co for v in me.vertices]
        hits = []
        for f in me.polygons:
            P = [vs[i] for i in f.vertices]
            lo = Vector([min(p[k] for p in P) for k in range(3)])
            hi = Vector([max(p[k] for p in P) for k in range(3)])
            n = (R @ f.normal).normalized()
            pts = None
            for name, b, clo, chi, fs in cands:
                if name == o.name and f.index in fs:
                    continue
                if any(lo[k] < clo[k] or hi[k] > chi[k] for k in range(3)):
                    continue
                if pts is None:
                    pts = [P[0] * w0 + P[j] * w1 + P[j + 1] * w2 for j in range(1, len(P) - 1) for w0, w1, w2 in BARY]
                if _covered(pts, n, b):
                    hits.append(f.index)
                    break
        if hits:
            out[o.name] = hits
    return out


def cull(objs):
    """Delete the contact faces of objs (and the edges and verts left loose). Returns faces and triangles cut per
    object."""
    found = contact_faces(objs)
    rep = {}
    for name, idx in found.items():
        me = next(o for o in objs if o.name == name).data
        tris = sum(len(me.polygons[i].vertices) - 2 for i in idx)
        bm, _cn, _uv = PS.open_bm(me)
        bm.faces.ensure_lookup_table()
        kill = [bm.faces[i] for i in idx]
        bmesh.ops.delete(bm, geom=kill, context="FACES_ONLY")
        loose_e = [e for e in bm.edges if not e.link_faces]
        bmesh.ops.delete(bm, geom=loose_e, context="EDGES")
        loose_v = [v for v in bm.verts if not v.link_edges]
        bmesh.ops.delete(bm, geom=loose_v, context="VERTS")
        PS.close_bm(bm, me)
        rep[name] = (len(idx), tris)
    return rep
