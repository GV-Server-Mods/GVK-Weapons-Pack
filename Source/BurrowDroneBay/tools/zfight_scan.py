"""Find faces that would flicker in game: two of one moving piece lying within a hair of each other. Read-only.

    blender -b BurrowDroneBay.blend --python zfight_scan.py -- [--packed] [--all]

Every face is probed at its triangles' centres and 15% in from their corners; a probe counts only straight over the
other face. SAME: within 0.3 mm, facing the same way. FLUSH: the same within 1.5 mm, decals left out (they stand
1.5 mm off on purpose). PRESSED (--all): within 0.3 mm, facing the other way: cannot flicker. --packed rounds every
corner the way the game stores it, about its own piece's origin. Pieces are read at rest, one at a time.
"""
import sys
from collections import defaultdict
from dataclasses import dataclass, field

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

SAME, FLUSH, ALIGN = 0.0003, 0.0015, 0.998
GROUPS = ("Drone_Body", "Drone_Wing", "Drone_Fin", "Bay", "Door_Upper", "Door_Lower", "Sled", "Carton")


@dataclass
class Face:
    ob: str
    material: str
    decal: bool
    normal: Vector
    middle: Vector
    probes: list[Vector]
    area: float
    corners: set[tuple[float, ...]]


@dataclass
class Find:
    faces: set[int] = field(default_factory=set)
    area: float = 0.0
    places: list[tuple[float, ...]] = field(default_factory=list)
    materials: set[tuple[str, str]] = field(default_factory=set)


def packed(place: Vector) -> Vector:
    """A corner as the game stores it: half floats times floor(max |x|, |y|, |z|)."""
    v = np.array(place, np.float32)
    scale = np.float32(max(min(np.floor(np.abs(v).max()), 2048), 1))
    return Vector((v / scale).astype(np.float16).astype(np.float32) * scale)


def read(ob: bpy.types.Object, pack: bool, verts: list[Vector], polygons: list[list[int]]) -> list[Face]:
    mesh = ob.data
    base = len(verts)
    verts += [packed(v.co) if pack else v.co.copy() for v in mesh.vertices]
    mesh.calc_loop_triangles()
    probes: dict[int, list[Vector]] = defaultdict(list)
    for triangle in mesh.loop_triangles:
        corners = [verts[base + i] for i in triangle.vertices]
        middle = sum(corners, Vector()) / 3
        probes[triangle.polygon_index] += [middle, *(middle.lerp(c, 0.85) for c in corners)]
    faces = []
    for p in mesh.polygons:
        polygons.append([base + i for i in p.vertices])
        faces.append(Face(ob.name, mesh.materials[p.material_index].name, ob.name.endswith("Decals"), p.normal.copy(), p.center.copy(),
                          probes[p.index], p.area, {tuple(round(x, 5) for x in mesh.vertices[i].co) for i in p.vertices}))
    return faces


def kind_of(a: Face, b: Face, distance: float) -> str | None:
    facing = a.normal.dot(b.normal)
    if distance <= SAME and abs(facing) > ALIGN:
        return "SAME" if facing > 0 else "PRESSED"
    return "FLUSH" if facing > ALIGN and not a.decal and not b.decal else None


def _straight_over(probe: Vector, hit: Vector, normal: Vector) -> bool:
    off = probe - hit
    return (off - off.dot(normal) * normal).length <= 1e-5


def pairs(tree: BVHTree, faces: list[Face]) -> set[tuple[int, int, str]]:
    found = set()
    for i, a in enumerate(faces):
        for probe in a.probes:
            for hit, normal, j, distance in tree.find_nearest_range(probe, FLUSH):
                b = faces[j]
                if j == i or (a.decal and b.decal) or (a.ob == b.ob and a.corners & b.corners) or not _straight_over(probe, hit, normal):
                    continue
                kind = kind_of(a, b, distance)
                if kind:
                    found.add((i, j, kind))
    return found


def scan(group: str, pack: bool, everything: bool) -> int:
    """Print one line per pair of objects; gives the number of pairs that would flicker."""
    verts: list[Vector] = []
    polygons: list[list[int]] = []
    faces: list[Face] = []
    for ob in sorted(bpy.data.collections[group].objects, key=lambda o: o.name):
        faces += read(ob, pack, verts, polygons)
    finds: dict[tuple[str, str, str], Find] = defaultdict(Find)
    for i, j, kind in pairs(BVHTree.FromPolygons(verts, polygons), faces):
        a, b = faces[i], faces[j]
        find = finds[(kind, a.ob, b.ob)]
        find.materials.add((a.material, b.material))
        if i not in find.faces:
            find.faces.add(i)
            find.area += a.area
            find.places.append(tuple(round(x, 3) for x in a.middle))
    flickers = {k: v for k, v in finds.items() if k[0] != "PRESSED"}
    for (kind, a, b), find in sorted((finds if everything else flickers).items(), key=lambda kv: (kv[0][0], -kv[1].area)):
        print(f"ZF {kind:7} {a} / {b}: {len(find.faces)} faces, {find.area * 1e4:.1f} cm2 at {sorted(find.places)[:6]} {sorted(find.materials)[:2]}")
    print(f"ZSCAN {group}: {len(faces)} faces, {len(flickers)} pairs that would flicker")
    return len(flickers)


if __name__ == "__main__":
    options = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    total = sum(scan(g, "--packed" in options, "--all" in options) for g in GROUPS)
    print("ZSCAN", "CLEAR" if not total else f"{total} pairs")
