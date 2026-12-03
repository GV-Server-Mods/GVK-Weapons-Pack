"""Fix what tools/zfight_scan.py finds, on the game-rounded positions (stage 10; an editor, run before export).

se-dev-seut bpy-recipes.md, "Buried faces" ("Nudge rather than cut when in doubt"):
- A face that, as built, another face covers completely (every corner and its centre within 0.3 mm of a
  same-facing face), in the same object, or in the same placed part with the same material (it looks the same
  either way), is a doubled face: delete it, keeping every other corner's normal (cull_buried._delete).
- Otherwise the smaller face (the detail sitting on the other) moves along its normal, with every face of its
  welded island in the same plane, until it stands 1.5 mm plus one step of the game's position grid plus 0.5 mm
  clear of the other face, on the side it was already on (in front stays in front, behind stays behind; level
  stands out, unless that leaves the block's bounding box), so the game's rounding cannot bring the two back
  within reach. An opening's dark face (RECESSED) never moves; the frame round it does. Repeated until the packed
  scan finds no "same" or "flush" pair.
Pairs inside the kitbashed vanilla keypad frames are Keen's own layering and are left alone (KEEP).

    blender -b AvengerTurret.blend --python tools/fix_zfight.py -- [--apply]

Without --apply it prints the plan for the first round only.
"""
import math
import os
import sys
from collections import defaultdict

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zfight_scan as Z  # noqa: E402
from cull_buried import _delete  # noqa: E402

KEEP = ("Pl_KeypadFrame_",)
RECESSED = ("AzB_ChuteOutletMouth",)    # an opening's dark face: the frame round it moves, never the opening
ROUNDS = 4


def step(p):
    """The game's position grid step at a scene-local point (the coarsest axis)."""
    s = max(min(math.floor(max(abs(x) for x in p)), 2048), 1)
    m = max(abs(x) for x in p) / s
    return s * 2.0 ** (math.floor(math.log2(m)) - 10) if m > 0 else 0.0


def islands(me):
    """face index -> island id, faces joined where they share a vertex position (split vertices welded)."""
    key = lambda v: tuple(round(c, 5) for c in v.co)
    parent = list(range(len(me.polygons)))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    first = {}
    for p in me.polygons:
        for vi in p.vertices:
            k = key(me.vertices[vi])
            if k in first:
                parent[find(p.index)] = find(first[k])
            else:
                first[k] = p.index
    return [find(i) for i in range(len(me.polygons))]


def half_box():
    """Half the block's bounding box, in metres."""
    s = bpy.data.scenes[Z.ROOT].seut
    return Vector((s.bBox_X, s.bBox_Y, s.bBox_Z)) * (2.5 if s.gridScale == "large" else 0.5) / 2


def twin(a, b):
    """Same object, or the same material in the same placed part: either face looks the same."""
    return a["base"] == b["base"] or (a["scene"] == b["scene"] and a["chain"] == b["chain"] and a["mat"] == b["mat"])


def covered(rbvh, rmeta, i, gone):
    """Every corner and the centre of face i lie on a twin face facing the same way, as built (not rounded)."""
    a = rmeta[i]
    me = bpy.data.objects[a["name"]].data
    M = a["chain"] @ a["Wo"]
    for q in [M @ me.vertices[v].co for v in me.polygons[a["face"]].vertices] + [a["c"]]:
        if not any(j != i and j not in gone and twin(a, rmeta[j]) and a["n"].dot(rmeta[j]["n"]) > Z.ALIGN
                   for _, _, j, _ in rbvh.find_nearest_range(q, Z.SAME)):
            return False
    return True


def plan(meta, raw, found):
    rbvh, rmeta = raw
    deletes = defaultdict(set)         # mesh name -> faces
    moves = {}                         # (mesh name, island, plane) -> (object name, face, why, Wo, offset as built)
    left, gone, cache = [], set(), {}
    for i, j, kind, *_ in found:
        a, b = meta[i], meta[j]
        if kind == "back" or (a["name"] == b["name"] and a["name"].startswith(KEEP)) or i in gone or j in gone:
            continue
        why = "%s %s vs %s" % (kind, a["obj"], b["obj"])
        if twin(a, b) and abs((rmeta[i]["c"] - rmeta[j]["c"]).dot(rmeta[j]["n"])) <= Z.SAME:
            x = next((x for x in (j, i) if covered(rbvh, rmeta, x, gone | {x})), None)
            if x is not None:
                gone.add(x)
                deletes[bpy.data.objects[meta[x]["name"]].data.name].add(meta[x]["face"])
                continue
        isl = []
        for k in (i, j):
            me = bpy.data.objects[meta[k]["name"]].data
            if me.name not in cache:
                cache[me.name] = islands(me)
            isl.append((me.name, cache[me.name][meta[k]["face"]]))
        # The smaller face is the detail sitting on the other: it moves (never an opening's dark face).
        k = min([k for k in (i, j) if not meta[k]["name"].startswith(RECESSED)] or [i, j], key=lambda k: meta[k]["area"])
        o = j if k == i else i
        u = (rmeta[k]["c"] - rmeta[o]["c"]).dot(rmeta[o]["n"])       # how far it stands in front, as built
        if isl[0] == isl[1] and abs(u) < 5e-5:
            left.append(why + " (one plane of one part)")
            continue
        w = meta[k]
        mname, iid = isl[0] if k == i else isl[1]
        plane = (tuple(round(c, 3) for c in w["n"]), round(w["n"].dot(rmeta[k]["c"]), 4))
        moves.setdefault((mname, iid, plane), (w["name"], w["face"], why, w["Wo"], u, w["chain"]))
    return deletes, moves, cache, left


def nudge(obj_name, face, isl, Wo, u, chain):
    """Move the face's plane in its island so it stands gap clear of the other face on the side it is on now (a
    face level with it stands out, unless that leaves the block's bounding box: then it sinks)."""
    o = bpy.data.objects[obj_name]
    me = o.data
    p0 = me.polygons[face]
    n, c0 = p0.normal.copy(), p0.center.copy()
    region = [p for p in me.polygons if isl[p.index] == isl[face] and p.normal.dot(n) > 0.999
              and abs((p.center - c0).dot(n)) < 5e-5]
    keys = {tuple(round(c, 5) for c in me.vertices[v].co) for p in region for v in p.vertices}
    same_isl = {v for p in me.polygons if isl[p.index] == isl[face] for v in p.vertices}
    verts = [v for v in me.vertices if v.index in same_isl and tuple(round(c, 5) for c in v.co) in keys]
    # Each face rounds by up to half a grid step, so this gap stays past the flush reach after rounding.
    gap = Z.FLUSH + max(step(Wo @ v.co) for v in verts) + 0.0005
    level = abs(u) < 5e-5              # -0.00 is level too: both sides of a symmetric part must move alike
    d = (gap - u) if u >= 0 or level else (-gap - u)
    if abs(d) < 1e-6 or abs(u) >= gap:
        return len(region), len(verts), 0.0
    M, h = chain @ Wo, half_box()
    if level and any(abs((M @ (v.co + n * d))[k]) > max(h[k], abs((M @ v.co)[k])) + 1e-4
                             for v in verts for k in range(3)):
        d = -gap - u
    cn = [c.vector.copy() for c in me.corner_normals]
    for v in verts:
        v.co += n * d
    me.normals_split_custom_set([tuple(x) for x in cn])
    me.update()
    return len(region), len(verts), round(d * 1e3, 2)


def run(apply):
    for r in range(ROUNDS):
        raw = Z.build(packed=False)
        bvh, meta = Z.build(packed=True)
        deletes, moves, cache, left = plan(meta, raw, Z.pairs(bvh, meta))
        print("ROUND", r, "deletes", {k: len(v) for k, v in deletes.items()}, "moves", len(moves))
        for (obj, face, why, _, u, _) in sorted(moves.values(), key=lambda m: m[0]):
            print("  MOVE %s face %d (%.2f mm in front as built) %s" % (obj, face, u * 1e3, why))
        for why in left:
            print("  LEFT", why)
        if not apply or not (deletes or moves):
            return
        for (mname, iid, _), (obj, face, why, Wo, u, chain) in moves.items():
            print("  MOVED", obj, face, "(faces, verts, mm)", nudge(obj, face, cache[mname], Wo, u, chain))
        for mname, faces in deletes.items():
            _delete(bpy.data.meshes[mname], faces)
    print("ROUNDS used up; rescan")


if __name__ == "__main__":
    apply = "--apply" in sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else False
    run(apply)
    if apply:
        bpy.ops.wm.save_mainfile()
        print("SAVED", bpy.data.filepath)
