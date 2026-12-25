"""Drop the faces nobody can see, those lying wholly inside another solid of the same moving piece, and join level ones."""
import math
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass

import bmesh
import bpy
import numpy as np
from bmesh.types import BMLayerItem
from mathutils import Vector
from mathutils.bvhtree import BVHTree


STEP = 0.020                        # metres between the points tried along a face's sides
NUDGE = 0.0005                      # metres: a face counts as hidden when points this far in front of it are inside
LEVEL, FLAT = math.radians(0.2), 0.00005         # two faces are one plane when they turn less than this and lie this close, in metres
EVEN = math.radians(1.0)            # shading that leans less than this reads as flat
MAPPED = 0.0002                     # of the texture's width
KEPT = "kept_shading"
RAYS = (Vector((0.31, 0.52, 0.80)).normalized(), Vector((-0.62, 0.21, -0.75)).normalized())


@dataclass
class Solid:
    """One closed island of faces: its tree and its bounds."""
    tree: BVHTree
    low: np.ndarray
    high: np.ndarray

    def holds(self, places: Sequence[Vector]) -> bool:
        return all(self._crossings(p, ray) % 2 for p in places for ray in RAYS)

    def _crossings(self, place: Vector, ray: Vector) -> int:
        count = 0
        hit = self.tree.ray_cast(place, ray)
        while hit[0] is not None and count < 64:
            count += 1
            hit = self.tree.ray_cast(hit[0] + ray * 1e-6, ray)
        return count


def drop_buried(obs: Sequence[bpy.types.Object]) -> int:
    """Cut the hidden faces out of objects that never move against each other; returns the triangles saved."""
    solids: list[Solid] = []
    owners: list[dict[int, int]] = []
    for ob in obs:
        owners.append(_islands(ob, solids))
    return sum(_cut(ob, solids, owner) for ob, owner in zip(obs, owners))


def _islands(ob: bpy.types.Object, solids: list[Solid]) -> dict[int, int]:
    """Add the object's closed islands to solids; gives the solid each face belongs to."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.transform(ob.matrix_world)
    owner: dict[int, int] = {}
    seen: set[bmesh.types.BMFace] = set()
    for first in bm.faces:
        if first in seen:
            continue
        island = _spread(first, seen)
        if any(len(e.link_faces) != 2 for f in island for e in f.edges):
            continue
        owner.update((f.index, len(solids)) for f in island)
        solids.append(_solid(island))
    bm.free()
    return owner


def _spread(first: bmesh.types.BMFace, seen: set[bmesh.types.BMFace]) -> list[bmesh.types.BMFace]:
    seen.add(first)
    island = [first]
    for face in island:                 # grows while it runs
        fresh = {g for e in face.edges for g in e.link_faces} - seen
        seen |= fresh
        island.extend(sorted(fresh, key=lambda f: f.index))
    return island


def _solid(island: Sequence[bmesh.types.BMFace]) -> Solid:
    verts = list(dict.fromkeys(v for f in island for v in f.verts))
    index = {v: i for i, v in enumerate(verts)}
    places = [v.co.copy() for v in verts]
    bounds = np.array(places)
    tree = BVHTree.FromPolygons(places, [[index[v] for v in f.verts] for f in island])
    return Solid(tree, bounds.min(0) - 1e-4, bounds.max(0) + 1e-4)


def _probes(mesh: bpy.types.Mesh, polygon: bpy.types.MeshPolygon) -> list[Vector]:
    """Centre, corners and points all along the sides: a big face can still show in a wedge between covered corners."""
    corners = [mesh.vertices[v].co for v in polygon.vertices]
    middle = polygon.center
    sides = list(zip(corners, [*corners[1:], corners[0]]))
    along = [a.lerp(b, i / count) for a, b in sides for count in (1 + int((b - a).length / STEP),) for i in range(count)]
    places = [middle, *along, *((middle + a + b) / 3 for a, b in sides), *((middle + p) / 2 for p in along)]
    return [p + polygon.normal * NUDGE for p in places]


def _cut(ob: bpy.types.Object, solids: Sequence[Solid], owner: dict[int, int]) -> int:
    mesh, hidden = ob.data, set()
    for polygon in mesh.polygons:
        places = _probes(mesh, polygon)
        spread = np.array(places)
        low, high = spread.min(0), spread.max(0)
        near = (s for i, s in enumerate(solids) if i != owner.get(polygon.index) and (low >= s.low).all() and (high <= s.high).all())
        if any(s.holds(places) for s in near):
            hidden.add(polygon.index)
    saved = sum(len(mesh.polygons[i].vertices) - 2 for i in hidden)
    if hidden:
        drop_faces(mesh, hidden)
    return saved


def drop_faces(mesh: bpy.types.Mesh, hidden: set[int]) -> None:
    """Take the faces out; every corner that stays keeps its shading."""
    with _edited(mesh) as bm:
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index in hidden], context='FACES')


def join_level(mesh: bpy.types.Mesh) -> None:
    """Join faces that lie level and carry on in texture and shading, wherever that frees a corner; then drop those corners."""
    before = _surface(mesh)
    with _edited(mesh) as bm:
        bent = len(_bent(bm))
        shading, uv = bm.loops.layers.float_vector[KEPT], bm.loops.layers.uv.verify()
        level = {edge for edge in bm.edges if _carries_on(edge, shading, uv)}
        idle = {vert for vert in bm.verts if _falls_idle(vert, level)}
        for edge in bm.edges:
            edge.seam = edge not in level or idle.isdisjoint(edge.verts)          # a join that frees no corner saves nothing
        bmesh.ops.dissolve_limit(bm, angle_limit=LEVEL, use_dissolve_boundaries=False, verts=[], edges=bm.edges[:], delimit={'SEAM'})
        for edge in bm.edges:
            edge.seam = False
        while spare := [v for v in bm.verts if _is_spare(v, shading, uv)]:
            chosen: set[bmesh.types.BMVert] = set()
            for vert in spare:              # never two neighbours at once: each is judged by the corners beside it
                if not any(e.other_vert(vert) in chosen for e in vert.link_edges):
                    chosen.add(vert)
            bmesh.ops.dissolve_verts(bm, verts=list(chosen))
        bm.normal_update()
        if len(_bent(bm)) > bent:
            raise ValueError(f"{mesh.name}: joined faces aren't flat, some of these: {[tuple(f.calc_center_median()) for f in _bent(bm)]}")
    after = _surface(mesh)
    if abs(after - before) > 1e-4 * max(before, 1):
        raise ValueError(f"{mesh.name}: joining changed its surface from {before} to {after} square metres")


def _surface(mesh: bpy.types.Mesh) -> float:
    """What the mesh's triangles cover: more than its faces do wherever one folds over itself."""
    mesh.calc_loop_triangles()
    return sum(t.area for t in mesh.loop_triangles)


def _bent(bm: bmesh.types.BMesh) -> list[bmesh.types.BMFace]:
    """The faces of more than four corners that aren't flat."""
    return [f for f in bm.faces if len(f.verts) > 4 and any(abs((v.co - f.verts[0].co).dot(f.normal)) > FLAT * 3 for v in f.verts)]


@contextmanager
def _edited(mesh: bpy.types.Mesh) -> Iterator[bmesh.types.BMesh]:
    """The mesh to edit; every corner that comes through keeps its shading."""
    bm = bmesh.new()
    bm.from_mesh(mesh)
    shading = bm.loops.layers.float_vector.new(KEPT)
    corners = [loop for face in bm.faces for loop in face.loops]
    for loop, normal in zip(corners, mesh.corner_normals, strict=True):
        loop[shading] = normal.vector
    yield bm
    shading = bm.loops.layers.float_vector[KEPT]
    normals = [loop[shading].copy() for face in bm.faces for loop in face.loops]
    bm.loops.layers.float_vector.remove(shading)
    bm.to_mesh(mesh)
    bm.free()
    mesh.normals_split_custom_set(normals)


def _carries_on(edge: bmesh.types.BMEdge, shading: BMLayerItem, uv: BMLayerItem) -> bool:
    """Do the two faces at this edge look like one?"""
    if len(edge.link_faces) != 2:
        return False
    a, b = edge.link_faces
    if a.material_index != b.material_index or a.normal.angle(b.normal, 1.0) > LEVEL:
        return False
    if any(abs((v.co - a.verts[0].co).dot(a.normal)) > FLAT for v in b.verts) or any(abs((v.co - b.verts[0].co).dot(b.normal)) > FLAT for v in a.verts):
        return False
    if any(loop[shading].angle(face.normal, 1.0) > EVEN for face in (a, b) for loop in face.loops):
        return False
    return _same_mapping(a, b, uv) and _same_mapping(b, a, uv)


def _same_mapping(a: bmesh.types.BMFace, b: bmesh.types.BMFace, uv: BMLayerItem) -> bool:
    """Does the texture laid on a run on over b?"""
    start = a.loops[0]
    corners = max(((p, q) for p, q in zip(a.loops[1:], a.loops[2:])),
                  key=lambda c: (c[0].vert.co - start.vert.co).cross(c[1].vert.co - start.vert.co).length)
    one, two = (c.vert.co - start.vert.co for c in corners)
    square = one.dot(one) * two.dot(two) - one.dot(two) ** 2
    if square < 1e-14:
        return False
    for loop in b.loops:
        way = loop.vert.co - start.vert.co
        s = (way.dot(one) * two.dot(two) - way.dot(two) * one.dot(two)) / square
        t = (way.dot(two) * one.dot(one) - way.dot(one) * one.dot(two)) / square
        laid = start[uv].uv + (corners[0][uv].uv - start[uv].uv) * s + (corners[1][uv].uv - start[uv].uv) * t
        if (laid - loop[uv].uv).length > MAPPED:
            return False
    return True


def _falls_idle(vert: bmesh.types.BMVert, level: set[bmesh.types.BMEdge]) -> bool:
    """Would joining the level faces round this corner leave it inside a face, or in the middle of a straight side?"""
    kept = [edge for edge in vert.link_edges if edge not in level]
    if len(kept) == len(vert.link_edges):
        return False
    if len(kept) != 2:
        return not kept
    a, b = (edge.other_vert(vert).co - vert.co for edge in kept)
    return a.angle(-b, 1.0) < LEVEL


def _is_spare(vert: bmesh.types.BMVert, shading: BMLayerItem, uv: BMLayerItem) -> bool:
    """A corner in the middle of a straight side, where texture and shading only pass through."""
    if len(vert.link_edges) != 2 or not vert.link_loops or any(len(f.verts) < 4 for f in vert.link_faces):
        return False
    a, b = (e.other_vert(vert).co for e in vert.link_edges)
    along = b - a
    if along.length < 1e-6:
        return False
    share = (vert.co - a).dot(along) / along.length_squared
    if not 0 < share < 1 or (a + along * share - vert.co).length > FLAT / 5:
        return False
    for loop in vert.link_loops:
        last, after = loop.link_loop_prev, loop.link_loop_next
        part = (vert.co - last.vert.co).length / along.length
        if last[shading].lerp(after[shading], part).angle(loop[shading], 1.0) > EVEN:
            return False
        if (last[uv].uv.lerp(after[uv].uv, part) - loop[uv].uv).length > MAPPED:
            return False
    return True
