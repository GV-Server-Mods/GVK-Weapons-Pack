"""Whole-model z-fight scan of a built Anubis .blend, read-only (se-dev-blender pipeline stage 10).

    blender.exe -b AnubisTurret.blend --python zfight_scan.py -- [--packed] [--top N]

Every Main mesh is read as it stands (live modifiers applied in memory) into one BVH. Each face is probed at each of
its triangles' centres and 15% in from their corners; a probe counts only straight over the other face.
- same: another face within 0.3 mm facing the same way (within about 3.6 degrees): flickers in game.
- flush: the same at 1.5 mm, decals left out (they stand 1.5 mm off on purpose).
- back: within 0.3 mm facing the other way: pressed together, cannot flicker; listed only.
A decal is a face of a Decals_ object or on a decal atlas material; two decals over each other are skipped (decals
write no depth), and so are a face's own neighbours (a shared corner in the same object). --packed rounds every
corner as the game stores it, about its part's origin (half floats times floor(max |x|, |y|, |z|)): run it too,
since it finds flush pairs the export's rounding closes.
Prints ZSCAN (counts) and one ZF line per pair of objects, worst first.
"""
import sys
from collections import defaultdict
from dataclasses import dataclass, field

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ROOT = bpy.context.scene.seut.subtypeId  # GVK_AnubisTurret, or GVK_ArtemisRailgun (one part)
PARTS = ("subpart_AnubisElevation", "subpart_AnubisAzimuth", ROOT)
DECAL = ("Atlas", "ButtonsAtlas", "Decals", "Paneling", "TextAtlas")
SAME, FLUSH = 0.0003, 0.0015
ALIGN = 0.998


@dataclass
class Face:
    obj: str
    mat: str
    decal: bool
    n: Vector
    c: Vector
    probes: list[Vector]
    area: float
    base: int
    corners: set[tuple[float, ...]]


@dataclass
class Group:
    faces: set[int] = field(default_factory=set)
    area: float = 0.0
    at: tuple[float, ...] | None = None
    mats: set[tuple[str, str]] = field(default_factory=set)


def pack(p: Vector) -> Vector:
    v = np.array(p, np.float32)
    s = np.float32(max(min(np.floor(np.abs(v).max()), 2048), 1))
    return Vector((v * (np.float32(1) / s)).astype(np.float16).astype(np.float32) * s)


def part_of(ob: bpy.types.Object) -> bpy.types.Object:
    p = ob.parent
    while p is not None and p.name not in PARTS:
        p = p.parent
    return p if p is not None else ob


def probes(tris: list[list[Vector]]) -> list[Vector]:
    out = []
    for t in tris:
        tc = (t[0] + t[1] + t[2]) / 3
        out += [tc] + [tc.lerp(x, 0.85) for x in t]
    return out


def read_object(ob: bpy.types.Object, dg, packed: bool, verts: list[Vector], polys: list[list[int]]) -> list[Face]:
    """The object's faces in world space; its corners and faces appended to verts and polys."""
    oe = ob.evaluated_get(dg)
    me = oe.to_mesh()
    mw = oe.matrix_world.copy()
    pw = part_of(ob).matrix_world.copy()
    pinv = pw.inverted()
    rot = mw.to_3x3().inverted().transposed()
    base = len(verts)
    verts += [pw @ pack(pinv @ mw @ v.co) if packed else mw @ v.co for v in me.vertices]
    mats = [m.name if m else "" for m in me.materials]
    me.calc_loop_triangles()
    tris: list[list[list[Vector]]] = [[] for _ in me.polygons]
    for t in me.loop_triangles:
        tris[t.polygon_index].append([verts[base + i] for i in t.vertices])
    faces = []
    for p in me.polygons:
        polys.append([base + i for i in p.vertices])
        mat = mats[p.material_index] if mats else ""
        faces.append(Face(ob.name, mat, ob.name.startswith("Decals_") or mat.startswith(DECAL),
                          (rot @ p.normal).normalized(),
                          sum((verts[base + i] for i in p.vertices), Vector()) / p.loop_total,
                          probes(tris[p.index]), p.area, base,
                          {tuple(round(x, 5) for x in me.vertices[i].co) for i in p.vertices}))
    oe.to_mesh_clear()
    return faces


def build(packed: bool) -> tuple[BVHTree, list[Face]]:
    dg = bpy.context.evaluated_depsgraph_get()
    main = bpy.data.collections["Main (%s)" % ROOT]
    verts: list[Vector] = []
    polys: list[list[int]] = []
    faces: list[Face] = []
    for ob in sorted((o for o in main.all_objects if o.type == "MESH"), key=lambda o: o.name):
        faces += read_object(ob, dg, packed, verts, polys)
    return BVHTree.FromPolygons(verts, polys, all_triangles=False, epsilon=0.0), faces


def kind_of(a: Face, b: Face, d: float) -> str | None:
    dot = a.n.dot(b.n)
    if d <= SAME and dot > ALIGN:
        return "same"
    if d <= SAME and dot < -ALIGN:
        return "back"
    if dot > ALIGN and not a.decal and not b.decal:
        return "flush"
    return None


def over(q: Vector, loc: Vector, nb: Vector) -> bool:
    """The probe lies straight over the face it found, not off its edge."""
    off = q - loc
    nb = nb.normalized()
    return (off - off.dot(nb) * nb).length <= 1e-5


def pairs(bvh: BVHTree, faces: list[Face]) -> list[tuple[int, int, str]]:
    out = []
    for i, a in enumerate(faces):
        seen: set[int] = set()
        for q in a.probes:
            for loc, nb, j, d in bvh.find_nearest_range(q, FLUSH):
                b = faces[j]
                if j == i or j in seen or (b.base == a.base and a.corners & b.corners) or (a.decal and b.decal):
                    continue
                if not over(q, loc, nb):
                    continue
                seen.add(j)
                kind = kind_of(a, b, d)
                if kind:
                    out.append((i, j, kind))
    return out


def groups(found: list[tuple[int, int, str]], faces: list[Face]) -> dict[tuple[str, str, str], Group]:
    g: dict[tuple[str, str, str], Group] = defaultdict(Group)
    for i, j, kind in found:
        a, b = faces[i], faces[j]
        e = g[(a.obj, b.obj, kind)]
        if i not in e.faces:
            e.faces.add(i)
            e.area += a.area
        e.at = e.at or tuple(round(x, 3) for x in a.c)
        e.mats.add((a.mat, b.mat))
    return g


def main() -> None:
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    top = int(argv[argv.index("--top") + 1]) if "--top" in argv else 80
    bvh, faces = build("--packed" in argv)
    g = groups(pairs(bvh, faces), faces)
    print("ZSCAN faces", len(faces), "groups", len(g),
          {k: sum(1 for x in g if x[2] == k) for k in ("same", "flush", "back")})
    order = sorted(g.items(), key=lambda kv: (kv[0][2] == "back", kv[0][2] != "same", -kv[1].area))
    for (a, b, kind), e in order[:top]:
        print("ZF %-5s %-36s %-36s faces %4d area %8.2f cm2 at %s %s" % (kind, a, b, len(e.faces), e.area * 1e4,
                                                                       e.at, sorted(e.mats)[:2]))


main()
