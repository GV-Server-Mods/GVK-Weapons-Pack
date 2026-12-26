"""List square line ends on every decal strip of the frozen model (errors.md checklist item 7; a checker).

se-dev-blender atlas-regions.md, "Joins and ends" and "Inherited seams": a seam stem ends in a point on the cross
seam's centre line, and a free end gets the same pointed cap; a square end looks pasted on. This walks every decal
island in every scene's Main collection (the Barrel scene once), finds the boundary corners (turn of 70 degrees or
more in the face plane) and reports each short boundary edge whose two corners turn the same way: a square end. Only
strips count (the island is at least 6 times longer than the end is wide), so square panels, labels and bolts are
left out; weld beads (objects named *Weld*) have their own rule (toed ends) and are skipped.

    blender -b AvengerTurret.blend --python tools/seam_ends.py

Prints one line per object with square ends: count, end width, and up to 6 end centres in block space. Read-only.
"""
import math
import os
import sys
from collections import defaultdict

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import zfight_scan as Z  # noqa: E402

TURN, END_MAX, STRIP = 70.0, 0.06, 6.0


def islands(me, faces):
    key = lambda i: tuple(round(c, 5) for c in me.vertices[i].co)
    parent = {f: f for f in faces}

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a
    first = {}
    for f in faces:
        for vi in me.polygons[f].vertices:
            k = key(vi)
            if k in first:
                parent[find(f)] = find(first[k])
            else:
                first[k] = f
    out = defaultdict(list)
    for f in faces:
        out[find(f)].append(f)
    return list(out.values())


def square_ends(me, faces, M):
    """[(end centre, width, face normal)] for one island, in the object's own space (M only sizes the island)."""
    key = lambda i: tuple(round(c, 5) for c in me.vertices[i].co)
    pos = {}
    count = defaultdict(int)
    normal = {}
    for f in faces:
        p = me.polygons[f]
        vs = list(p.vertices)
        for a, b in zip(vs, vs[1:] + vs[:1]):
            ka, kb = key(a), key(b)
            pos[ka], pos[kb] = me.vertices[a].co, me.vertices[b].co
            count[frozenset((ka, kb))] += 1
            normal.setdefault(ka, p.normal)
    nxt = defaultdict(list)
    for f in faces:
        vs = list(me.polygons[f].vertices)
        for a, b in zip(vs, vs[1:] + vs[:1]):
            ka, kb = key(a), key(b)
            if count[frozenset((ka, kb))] == 1:
                nxt[ka].append(kb)
    prev = defaultdict(list)
    for a, bs in nxt.items():
        for b in bs:
            prev[b].append(a)
    pts = [M @ v for v in pos.values()]
    extent = max((max(p[k] for p in pts) - min(p[k] for p in pts)) for k in range(3))
    turn = {}
    for v, bs in nxt.items():
        if len(bs) != 1 or len(prev[v]) != 1:
            continue
        d0 = (pos[v] - pos[prev[v][0]]).normalized()
        d1 = (pos[bs[0]] - pos[v]).normalized()
        ang = math.degrees(math.atan2(d0.cross(d1).dot(normal[v]), d0.dot(d1)))
        turn[v] = ang
    out = []
    for a, bs in nxt.items():
        b = bs[0] if len(bs) == 1 else None
        if b is None or a not in turn or b not in turn:
            continue
        w = (pos[a] - pos[b]).length
        if abs(turn[a]) >= TURN and abs(turn[b]) >= TURN and turn[a] * turn[b] > 0 and w <= END_MAX \
                and extent >= STRIP * w:
            out.append(((pos[a] + pos[b]) / 2, w, normal[a]))
    return out


def find():
    """yield (scene, object, chain, object matrix in its scene, [(centre, width, normal) in object space])."""
    for sc, o, chain, Wo, tag in Z.placed():
        if "Weld" in o.name or tag == "R":
            continue
        me = o.data
        mats = [m.name if m else "" for m in me.materials]
        faces = [p.index for p in me.polygons if mats and mats[p.material_index].startswith(Z.DECAL)]
        if faces:
            ends = [e for isl in islands(me, faces) for e in square_ends(me, isl, chain @ Wo)]
            if ends:
                yield sc, o, chain, Wo, ends


if __name__ == "__main__":
    total = 0
    for sc, o, chain, Wo, ends in find():
        total += len(ends)
        ws = sorted(round(w * 100, 1) for _, w, _ in ends)
        print("SEAM %-36s square ends %3d width %s..%s cm at %s" % (
            o.name, len(ends), ws[0], ws[-1], [tuple(round(x, 2) for x in chain @ Wo @ c) for c, _, _ in ends[:6]]))
    print("SEAMS square ends", total)
