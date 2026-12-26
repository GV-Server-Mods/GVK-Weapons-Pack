"""Whole-model z-fight and flush-joint scan of the frozen AvengerTurret.blend (stage 10; a checker, run before export).

se-dev-blender bpy-recipes.md, "Buried faces": the inside cull misses faces that lie level with another face. This
assembles every Main mesh of every scene in its rest pose (subpart empties chained as the game places them, the
Barrel scene once per mantlet), puts every face in one BVH, and looks around each face's centre:
- same: another face within 0.3 mm facing the same way (normals within ~3.6 degrees, ALIGN). They flicker in game.
  Decals included.
- flush: the same at 1.5 mm, decals left out (decals stand 1.5 mm off on purpose): end caps and chamfers flush
  with another part's face.
- back: another face within 0.3 mm facing the other way: pressed together. The game never draws a
  face from behind, so these cannot flicker; listed only.
Each face is probed at the centre of each of its triangles and 15% in from their corners; a probe counts only where it lies straight over the
other face (faces side by side with a small gap cannot fight). A face's own neighbours (sharing a vertex position
in the same object, so split edges count as joined) are skipped, and so are two decals over each other: decals
write no depth (decal_snap.py), so one draws over the other and nothing flickers. --packed first rounds every vertex as
the game stores it in its own model (half floats times floor(max |x|, |y|, |z|); se-dev-blender decal_snap.py), so
faces a millimetre or two apart far from a model's origin show up as they will in game.

    blender -b AvengerTurret.blend --python tools/zfight_scan.py -- [--packed] [--top N]

Prints one line per (object, object, kind) group: faces, area, a sample point in block space. Read-only.
"""
import sys
from collections import defaultdict

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ROOT = "GVK_AvengerTurret"
DECAL = ("Atlas", "ButtonsAtlas", "Decals", "Paneling", "TextAtlas")
SAME, FLUSH = 0.0003, 0.0015
ALIGN = 0.998          # faces more than ~3.6 degrees apart touch in a band under 5 mm wide (0.3 mm / tan): a sliver


def pack(p):
    """A scene-local point as the game stores it (VRage.Import.PositionPacker)."""
    v = np.array(p, np.float32)
    s = np.float32(max(min(np.floor(np.abs(v).max()), 2048), 1))
    return Vector((v * (np.float32(1) / s)).astype(np.float16).astype(np.float32) * s)


def main_col(sc):
    return next(c for c in sc.collection.children_recursive if c.name.startswith("Main ("))


def world(sc):
    """{object name: evaluated world matrix} for one scene (non-active scenes read stale matrices otherwise)."""
    vl = sc.view_layers[0]
    vl.update()
    dg = vl.depsgraph
    return {o.name: o.evaluated_get(dg).matrix_world.copy() for o in sc.objects}


def placed(sc_name=ROOT, chain=Matrix(), tag=""):
    """yield (scene, object, chain matrix (scene to block), object's matrix in its scene, tag)."""
    sc = bpy.data.scenes[sc_name]
    W = world(sc)
    for o in list(main_col(sc).all_objects):
        if o.type == "MESH":
            yield sc, o, chain, W[o.name], tag
    for o in sc.objects:
        ls = getattr(o.seut, "linkedScene", None) if o.type == "EMPTY" else None
        if ls is not None:
            side = "L" if o.name.endswith("_L") else "R" if o.name.endswith("_R") else ""
            yield from placed(ls.name, chain @ W[o.name], tag + side)


def build(packed=False):
    verts, polys, meta = [], [], []
    for sc, o, chain, Wo, tag in placed():
        me = o.data
        M = chain @ Wo
        R = M.to_3x3().inverted().transposed()
        base = len(verts)
        verts += [chain @ pack(Wo @ v.co) if packed else M @ v.co for v in me.vertices]
        mats = [m.name if m else "" for m in me.materials]
        me.calc_loop_triangles()
        tris = [[] for _ in me.polygons]
        for t in me.loop_triangles:
            tris[t.polygon_index].append([verts[base + i] for i in t.vertices])
        for p in me.polygons:
            polys.append([base + i for i in p.vertices])
            mat = mats[p.material_index] if mats else ""
            c = sum((verts[base + i] for i in p.vertices), Vector()) / p.loop_total
            probes = []                # each triangle's centre and 15% in from its corners: on the face even when
            for t in tris[p.index]:    # the face is concave (a ring's average point lies in its hole)
                tc = (t[0] + t[1] + t[2]) / 3
                probes += [tc] + [tc.lerp(x, 0.85) for x in t]
            meta.append(dict(obj=o.name + ("[%s]" % tag if sc.name.endswith("Barrel") else ""), name=o.name,
                             scene=sc.name, chain=chain, Wo=Wo, face=p.index, mat=mat, decal=mat.startswith(DECAL),
                             n=(R @ p.normal).normalized(), c=c, probes=probes, area=p.area, base=base,
                             vs={tuple(round(x, 5) for x in me.vertices[i].co) for i in p.vertices}))
    print("ZBOX block-space bounds", [tuple(round(f(v[k] for v in verts), 3) for k in range(3)) for f in (min, max)])
    return BVHTree.FromPolygons(verts, polys, all_triangles=False, epsilon=0.0), meta


def pairs(bvh, meta):
    """[(i, j, kind, distance, offset)]: a probe of face i lies over face j, within reach; offset is how far face i
    stands in front of face j along face i's normal (negative: behind it)."""
    out = []
    for i, a in enumerate(meta):
        seen = set()
        for q, (loc, nb, j, d) in ((q, h) for q in a["probes"] for h in bvh.find_nearest_range(q, FLUSH)):
            if j == i or j in seen:
                continue
            b = meta[j]
            if b["base"] == a["base"] and a["vs"] & b["vs"]:
                continue
            if a["decal"] and b["decal"]:
                continue                   # decals write no depth (decal_snap.py): stacked decals cannot fight
            off = q - loc
            nb = nb.normalized()
            if (off - off.dot(nb) * nb).length > 1e-5:
                continue                   # nearest point on j's edge: side by side, not one over the other
            seen.add(j)
            dot = a["n"].dot(b["n"])
            if d <= SAME and dot > ALIGN:
                kind = "same"
            elif d <= SAME and dot < -ALIGN:
                kind = "back"
            elif dot > ALIGN and not a["decal"] and not b["decal"]:
                kind = "flush"
            else:
                continue
            out.append((i, j, kind, d, off.dot(a["n"])))
    return out


def groups(found, meta):
    g = defaultdict(lambda: [set(), 0.0, None, set()])
    for i, j, kind, *_ in found:
        a, b = meta[i], meta[j]
        e = g[(a["obj"], b["obj"], kind)]
        if i not in e[0]:
            e[0].add(i)
            e[1] += a["area"]
        e[2] = e[2] or tuple(round(x, 3) for x in a["c"])
        e[3].add((a["mat"], b["mat"]))
    return g


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    top = int(argv[argv.index("--top") + 1]) if "--top" in argv else 80
    bvh, meta = build("--packed" in argv)
    g = groups(pairs(bvh, meta), meta)
    print("ZSCAN faces", len(meta), "groups", len(g), {k: sum(1 for x in g if x[2] == k) for k in ("same", "flush", "back")})
    for (a, b, kind), (fs, area, at, mats) in sorted(g.items(), key=lambda kv: (kv[0][2] == "back", kv[0][2] != "same", -kv[1][1]))[:top]:
        print("ZF %-5s %-34s %-34s faces %4d area %8.1f cm2 at %s %s" % (kind, a, b, len(fs), area * 1e4, at, sorted(mats)[:2]))
