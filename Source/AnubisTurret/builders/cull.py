"""Buried-face cull, the build's last step (se-dev-blender pipeline stage 10; bpy-recipes/shaped-parts.md,
"Buried faces"; ported from AvengerTurret/tools/cull_buried.py).

The cull reads the final surface, so every solid's modifiers are applied first. It ran on every build, so the
builders stayed the model's source of truth until the freeze at h97. A face goes when its corners, centre, fan-triangle
middles and side middles, nudged 0.5 mm out along its normal, all lie inside one closed island (odd hits along two
rays) of another solid of the same moving part, so no turn can show it. Closed island: a connected piece whose
every edge has two faces. Decals are never solid; a decal face goes when it lies wholly inside a solid of its own
part. Screens and interaction highlight meshes (the game outlines the whole mesh) are never cut, but hide others.
Kitbashed vanilla parts are cut like the rest (the owner: trim vanilla parts too). Every kept corner keeps the normal
it had, so no shading moves; an object left with no faces is removed. tools/check_buried.py runs the same test.
"""
from dataclasses import dataclass

import bmesh
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from common import SUBTYPE_ID

PARTS = ("subpart_AnubisElevation", "subpart_AnubisAzimuth", SUBTYPE_ID)
NUDGE = 0.0005
RAYS = (Vector((0.31, 0.52, 0.80)).normalized(), Vector((-0.62, 0.21, -0.75)).normalized())
NEVER_CUT = {"Terminal"}     # screen materials
CAP_FLAT = 0.999            # a cap's faces face straight up or down
CAP_TOL = 0.0005            # and lie this close to its height


@dataclass
class Solid:
    bvh: BVHTree
    lo: np.ndarray
    hi: np.ndarray


@dataclass
class Piece:
    """One mesh object in world space: its faces' closed islands, and which island each face is on."""
    ob: bpy.types.Object
    bm: bmesh.types.BMesh
    part: str
    first: int                      # index of its first island in its part's solid list
    island: dict[int, int | None]


def apply_modifiers(objs: list[bpy.types.Object]) -> None:
    """Each object's mesh replaced by its evaluated mesh (custom normals kept), its modifiers cleared."""
    dg = bpy.context.evaluated_depsgraph_get()
    for ob in objs:
        if not ob.modifiers:
            continue
        old = ob.data
        ob.data = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        ob.modifiers.clear()
        if old.users == 0:
            bpy.data.meshes.remove(old)


def part_of(ob: bpy.types.Object) -> str:
    p = ob.parent
    while p is not None and p.name not in PARTS:
        p = p.parent
    return p.name if p is not None else SUBTYPE_ID


def _hits(bvh: BVHTree, p: Vector, d: Vector) -> int:
    n = 0
    for _ in range(64):
        hit = bvh.ray_cast(p, d)
        if hit[0] is None:
            return n
        n += 1
        p = hit[0] + d * 1e-6
    return n


def _island_faces(f0: bmesh.types.BMFace, seen: set[int]) -> list[bmesh.types.BMFace]:
    stack, faces = [f0], []
    seen.add(f0.index)
    while stack:
        f = stack.pop()
        faces.append(f)
        for g in (g for e in f.edges for g in e.link_faces if g.index not in seen):
            seen.add(g.index)
            stack.append(g)
    return faces


def _solid(faces: list[bmesh.types.BMFace]) -> Solid:
    verts = list(dict.fromkeys(v for f in faces for v in f.verts))
    index = {v: i for i, v in enumerate(verts)}
    co = [v.co.copy() for v in verts]
    a = np.array(co)
    return Solid(BVHTree.FromPolygons(co, [[index[v] for v in f.verts] for f in faces]), a.min(0) - 1e-4,
                 a.max(0) + 1e-4)


def islands(bm: bmesh.types.BMesh) -> tuple[list[Solid], dict[int, int | None]]:
    """bm's closed islands, and each face's island among them (None: on an open one)."""
    bm.faces.ensure_lookup_table()
    seen: set[int] = set()
    solids: list[Solid] = []
    owner: dict[int, int | None] = {}
    for f0 in bm.faces:
        if f0.index in seen:
            continue
        faces = _island_faces(f0, seen)
        ids = {f.index for f in faces}
        closed = all(sum(1 for g in e.link_faces if g.index in ids) == 2 for f in faces for e in f.edges)
        for f in faces:
            owner[f.index] = len(solids) if closed else None
        if closed:
            solids.append(_solid(faces))
    return solids, owner


def probes(f: bmesh.types.BMFace) -> list[Vector]:
    """Corners, centre, each fan triangle's middle and each side's middle, nudged out: a big n-gon whose corners and
    centre are covered can still show between them (a disc over a ring and a hub)."""
    vs = [v.co for v in f.verts]
    c = f.calc_center_median()
    n = len(vs)
    pts = vs + [c] + [(c + vs[i] + vs[i - 1]) / 3.0 for i in range(n)] + [(vs[i] + vs[i - 1]) / 2.0 for i in range(n)]
    return [q + f.normal * NUDGE for q in pts]


def inside(pts: list[Vector], solids: list[Solid], skip: int | None = None) -> bool:
    a = np.array(pts)
    lo, hi = a.min(0), a.max(0)
    for k, s in enumerate(solids):
        if k == skip or (lo < s.lo).any() or (hi > s.hi).any():
            continue
        if all(_hits(s.bvh, q, d) % 2 for q in pts for d in RAYS):
            return True
    return False


def world_bmesh(ob: bpy.types.Object) -> bmesh.types.BMesh:
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.transform(ob.matrix_world)
    bm.normal_update()
    bm.faces.ensure_lookup_table()
    return bm


def delete_faces(ob: bpy.types.Object, cut: set[int]) -> None:
    """The faces deleted with the edges and vertices they leave loose; every kept corner keeps its normal."""
    me = ob.data
    normals = [tuple(c.vector) for c in me.corner_normals]
    kept = [normals[li] for p in me.polygons if p.index not in cut for li in p.loop_indices]
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.faces[i] for i in sorted(cut)], context='FACES_ONLY')
    bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context='EDGES')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_edges], context='VERTS')
    bm.to_mesh(me)
    bm.free()
    me.normals_split_custom_set(kept)
    me.update()


def highlights(main: bpy.types.Collection) -> set[str]:
    """The meshes an interaction empty outlines (the game draws the whole mesh), and every *_section_* mesh, the
    game's name for one."""
    named = {o.name for o in main.all_objects if o.type == 'MESH' and "_section_" in o.name}
    for e in (o for o in main.all_objects if o.type == 'EMPTY'):
        named |= {h.obj.name for h in getattr(getattr(e, "seut", None), "highlight_objects", []) if h.obj}
        named |= {e["highlight"]} if "highlight" in e else set()
    return named


def buried(piece: Piece, solids: list[Solid]) -> set[int]:
    never = {i for i, m in enumerate(piece.ob.data.materials) if m and m.name.split(".")[0] in NEVER_CUT}
    out = set()
    for f in piece.bm.faces:
        if f.material_index in never:
            continue
        own = piece.island.get(f.index)
        if inside(probes(f), solids, None if own is None else piece.first + own):
            out.add(f.index)
    return out


def find_buried(main: bpy.types.Collection) -> dict[str, set[int]]:
    """Each object's buried faces, read from its mesh as it stands (modifiers not applied)."""
    meshes = sorted((o for o in main.all_objects if o.type == 'MESH' and not o.hide_render), key=lambda o: o.name)
    solids: dict[str, list[Solid]] = {name: [] for name in PARTS}
    pieces: list[Piece] = []
    for ob in meshes:
        bm = world_bmesh(ob)
        part = part_of(ob)
        if ob.name.startswith("Decals_"):
            pieces.append(Piece(ob, bm, part, 0, {}))
            continue
        isl, owner = islands(bm)
        pieces.append(Piece(ob, bm, part, len(solids[part]), owner))
        solids[part] += isl
    kept = highlights(main)
    found: dict[str, set[int]] = {}
    for piece in pieces:
        cut = buried(piece, solids[piece.part]) if piece.ob.name not in kept else set()
        piece.bm.free()
        if cut:
            found[piece.ob.name] = cut
    return found


@dataclass(frozen=True)
class Cap:
    """A part's flat end that another part covers whole at every turn, where the two lie back to back
    (tools/zfight_scan.py): the cull keeps it, as it closes its solid and its rim lies on the other's edge."""
    name: str
    z: float
    up: bool


def drop_caps(caps: list[Cap]) -> dict[str, int]:
    """Each cap's faces deleted, after the cull, which reads them as closing their solids; returns the triangles cut."""
    cut_tris: dict[str, int] = {}
    for cap in caps:
        ob = bpy.data.objects[cap.name]
        world, rot, sign = ob.matrix_world, ob.matrix_world.to_3x3(), 1.0 if cap.up else -1.0
        verts = ob.data.vertices
        cut = {p.index for p in ob.data.polygons if (rot @ p.normal).normalized().z * sign > CAP_FLAT
               and all(abs((world @ verts[i].co).z - cap.z) < CAP_TOL for i in p.vertices)}
        cut_tris[cap.name] = cut_tris.get(cap.name, 0) + sum(len(ob.data.polygons[i].vertices) - 2 for i in cut)
        delete_faces(ob, cut)
    return cut_tris


def cull_buried(main: bpy.types.Collection) -> dict[str, int]:
    """Apply every Main mesh's modifiers and cut its buried faces; returns the triangles cut per object."""
    apply_modifiers([o for o in main.all_objects if o.type == 'MESH' and not o.hide_render])
    cut_tris: dict[str, int] = {}
    for name, cut in find_buried(main).items():
        ob = bpy.data.objects[name]
        cut_tris[name] = sum(len(ob.data.polygons[i].vertices) - 2 for i in cut)
        if len(cut) == len(ob.data.polygons):
            bpy.data.objects.remove(ob)
        else:
            delete_faces(ob, cut)
    return cut_tris
