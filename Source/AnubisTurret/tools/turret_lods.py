"""LOD1 to LOD3 for one of the Anubis's SEUT scenes, built from the scene's Main (se-dev-blender, block-scenes.md
"LODs"; bpy-recipes/moving-parts.md "Decimated LODs on a detailed model"). Per piece (faces joined by position):
pieces under a size drop out per level, the rest is decimated with every vertex under a kept decal locked, and
emissive parts and highlight sections stay whole at every level. Each level is one shell mesh plus its kept
emissive, section and decal parts as children; the shell is shaded smooth with sharp edges from the angle and a
WeightedNormal, as the builders shade Main. `build_stage_lods` gives each build stage the same three levels.
"""
import math
from dataclasses import dataclass
from typing import Callable

import bmesh
import bpy
from mathutils import Vector
from mathutils.kdtree import KDTree


@dataclass(frozen=True)
class Level:
    index: int
    distance: int       # metres (SEUT stores whole metres)
    ratio: float        # collapse ratio on detailed parts
    min_part: float     # shell pieces whose largest extent is under this (m) drop out
    min_decal: float    # decal pieces narrower than this (m) drop out
    drop: tuple[str, ...] = ()    # parts left out by name (the bottom conveyor ports at 300 m)


LEVELS = (Level(1, 40, 0.5, 0.0, 0.0),
          Level(2, 120, 0.25, 0.15, 0.12),
          Level(3, 300, 0.12, 0.40, math.inf, ("ConveyorPort_",)))
SMOOTH_ANGLE = math.radians(35.0)   # builders' common.KEEN_SMOOTH
COARSE_AREA = 0.09                  # mean triangle area (m2) from which a part is kept whole
FEW_TRIS = 150                      # parts this small are kept whole
DECAL_LOCK = 0.012                  # shell vertices this close to a kept decal never move
WELD = 1000.0                       # position key: 1 mm
STAGE_THIN = {3: 0.08}              # stage pieces thinner than this across (m) drop out at that level: the 4.8 to
                                    # 6.4 cm frame bars, under a pixel at 300 m
STAGE_FEW = {2: FEW_TRIS, 3: 24}    # stage pieces over this many triangles are collapsed at that level, coarse or not


@dataclass
class Part:
    name: str
    bm: bmesh.types.BMesh           # in scene space, materials as in `materials`
    materials: list[bpy.types.Material]
    decal: bool


def seut_col(scene: bpy.types.Scene, kind: str, index: int = 0,
             ref: bpy.types.Collection | None = None) -> bpy.types.Collection | None:
    for c in bpy.data.collections:
        s = getattr(c, "seut", None)
        if s and s.scene is scene and s.col_type == kind and s.type_index == index and (ref is None or s.ref_col == ref):
            return c
    return None


def is_kept_whole(ob: bpy.types.Object) -> bool:
    """Highlight sections and emissive parts stay whole at every level."""
    return "_section" in ob.name or any(s.material and s.material.name.startswith("Emissive") for s in ob.material_slots)


def is_decal(ob: bpy.types.Object) -> bool:
    return bool(ob.get("is_decal")) or ob.name.startswith("Decals_")


def world_part(ob: bpy.types.Object, dg: bpy.types.Depsgraph) -> Part:
    ev = ob.evaluated_get(dg)
    if ob.modifiers and not ev.is_evaluated:
        raise SystemExit("%s is not in the depsgraph: its modifiers would be lost" % ob.name)
    me = ev.to_mesh()
    bm = bmesh.new()
    bm.from_mesh(me)
    ev.to_mesh_clear()
    bmesh.ops.transform(bm, matrix=ob.matrix_world, verts=bm.verts)
    if ob.matrix_world.determinant() < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    return Part(ob.name, bm, [s.material for s in ob.material_slots], is_decal(ob))


def pieces(bm: bmesh.types.BMesh) -> list[list[bmesh.types.BMFace]]:
    """Faces grouped by vertices that share a position (1 mm), so a part split at its UV seams stays one piece."""
    parent: dict[tuple, tuple] = {}

    def find(k: tuple) -> tuple:
        while parent.setdefault(k, k) != k:
            parent[k] = parent[parent[k]]
            k = parent[k]
        return k

    def key(v: bmesh.types.BMVert) -> tuple:
        return (round(v.co.x * WELD), round(v.co.y * WELD), round(v.co.z * WELD))

    for f in bm.faces:
        ks = [find(key(v)) for v in f.verts]
        for k in ks[1:]:
            parent[find(k)] = ks[0]
    groups: dict[tuple, list] = {}
    for f in bm.faces:
        groups.setdefault(find(key(f.verts[0])), []).append(f)
    return list(groups.values())


def extent(faces: list[bmesh.types.BMFace]) -> Vector:
    pts = [v.co for f in faces for v in f.verts]
    return Vector([max(p[i] for p in pts) - min(p[i] for p in pts) for i in range(3)])


def width(faces: list[bmesh.types.BMFace]) -> float:
    """A flat piece's width across its length: area over its largest extent."""
    return sum(f.calc_area() for f in faces) / max(max(extent(faces)), 1e-6)


def drop_faces(bm: bmesh.types.BMesh, faces: list[bmesh.types.BMFace]) -> None:
    if faces:
        bmesh.ops.delete(bm, geom=faces, context='FACES')


def filter_part(part: Part, level: Level) -> None:
    for group in pieces(part.bm):
        small = width(group) < level.min_decal if part.decal else max(extent(group)) < level.min_part
        if small:
            drop_faces(part.bm, group)


def decimate(part: Part, ratio: float, locks: KDTree | None, scene: bpy.types.Scene) -> None:
    """Collapse part.bm to ratio, the vertices within DECAL_LOCK of a kept decal held."""
    me = bpy.data.meshes.new("tmp_lod_" + part.name)
    part.bm.to_mesh(me)
    ob = bpy.data.objects.new(me.name, me)
    scene.collection.objects.link(ob)
    mod = ob.modifiers.new("Decimate", 'DECIMATE')
    mod.decimate_type, mod.ratio, mod.use_collapse_triangulate = 'COLLAPSE', ratio, True
    mod.delimit = {'MATERIAL'}
    if locks is not None:
        free = [v.index for v in me.vertices if locks.find(v.co)[2] > DECAL_LOCK]
        group = ob.vertex_groups.new(name="free")
        group.add(free, 1.0, 'REPLACE')
        mod.vertex_group, mod.vertex_group_factor = group.name, 1000.0
    dg = bpy.context.evaluated_depsgraph_get()
    out = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    part.bm.free()
    part.bm = bmesh.new()
    part.bm.from_mesh(out)
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    bpy.data.meshes.remove(out)


def tris(bm: bmesh.types.BMesh) -> int:
    return sum(len(f.verts) - 2 for f in bm.faces)


def needs_decimation(part: Part) -> bool:
    n = tris(part.bm)
    return n > FEW_TRIS and sum(f.calc_area() for f in part.bm.faces) / max(n, 1) < COARSE_AREA


def to_mesh(name: str, parts: list[Part]) -> bpy.types.Mesh:
    """parts joined into one mesh, their materials merged into one list."""
    materials: list[bpy.types.Material] = []
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    for part in parts:
        remap = []
        for m in part.materials:
            if m not in materials:
                materials.append(m)
            remap.append(materials.index(m))
        src_uv = part.bm.loops.layers.uv.active
        verts = {v: bm.verts.new(v.co) for v in part.bm.verts}
        for f in part.bm.faces:
            try:
                nf = bm.faces.new([verts[v] for v in f.verts])
            except ValueError:    # the same face twice
                continue
            nf.material_index = remap[f.material_index] if f.material_index < len(remap) else 0
            nf.smooth = f.smooth
            if src_uv is not None:
                for a, b in zip(f.loops, nf.loops):
                    b[uv].uv = a[src_uv].uv
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for m in materials:
        me.materials.append(m)
    return me


def shade(ob: bpy.types.Object, scene: bpy.types.Scene, from_angle: bool = True) -> None:
    """Smooth with sharp edges from the angle (or the mesh's own, from_angle False), then a WeightedNormal, applied
    (evaluated from the scene's own collection, which the view layer never hides)."""
    me = ob.data
    if from_angle:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        me.set_sharp_from_angle(angle=SMOOTH_ANGLE)
    mod = ob.modifiers.new("WeightedNormal", 'WEIGHTED_NORMAL')
    mod.mode, mod.weight, mod.keep_sharp = 'FACE_AREA', 100, True
    scene.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get()
    out = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    scene.collection.objects.unlink(ob)
    ob.modifiers.remove(mod)
    old = ob.data
    ob.data = out
    out.name = old.name
    bpy.data.meshes.remove(old)


def clear(col: bpy.types.Collection) -> None:
    for ob in list(col.objects):
        me = ob.data if ob.type == 'MESH' else None
        bpy.data.objects.remove(ob)
        if me is not None and me.users == 0:
            bpy.data.meshes.remove(me)


def build_level(scene: bpy.types.Scene, sources: list[bpy.types.Object], level: Level) -> dict[str, int]:
    main = seut_col(scene, 'main')
    col = seut_col(scene, 'lod', level.index, ref=main)
    clear(col)
    col.seut.lod_distance = level.distance
    dg = bpy.context.evaluated_depsgraph_get()
    sources = [o for o in sources if not o.name.startswith(level.drop or ("\0",))]
    whole = [world_part(o, dg) for o in sources if is_kept_whole(o)]
    decals = [world_part(o, dg) for o in sources if not is_kept_whole(o) and is_decal(o)]
    shell = [world_part(o, dg) for o in sources if not is_kept_whole(o) and not is_decal(o)]
    for part in decals + shell:
        filter_part(part, level)
    decals = [p for p in decals if p.bm.faces]
    shell = [p for p in shell if p.bm.faces]
    held = [v.co for p in decals for v in p.bm.verts]
    locks = None
    if held:
        locks = KDTree(len(held))
        for i, co in enumerate(held):
            locks.insert(co, i)
        locks.balance()
    for part in shell:
        if needs_decimation(part):
            decimate(part, level.ratio, locks, scene)
    root = bpy.data.objects.new("%s_LOD%d" % (scene.seut.subtypeId, level.index),
                                to_mesh("%s_LOD%d" % (scene.seut.subtypeId, level.index), shell))
    col.objects.link(root)
    shade(root, scene)
    for part in whole + decals:
        child = bpy.data.objects.new(part.name, to_mesh(part.name, [part]))
        col.objects.link(child)
        child.parent = root
        if part.decal:
            child["is_decal"] = True
        else:
            shade(child, scene)
    count = {"shell": mesh_tris(root.data), "whole": sum(tris(p.bm) for p in whole),
             "decals": sum(tris(p.bm) for p in decals)}
    for part in whole + decals + shell:
        part.bm.free()
    return count


def stage_lod_col(scene: bpy.types.Scene, bs: bpy.types.Collection, index: int) -> bpy.types.Collection:
    """Build stage bs's LOD collection at index, made as SEUT makes BS1_LOD1 when the scene has none."""
    col = seut_col(scene, 'lod', index, ref=bs)
    if col is not None:
        return col
    col = bpy.data.collections.new("BS%d_LOD%d (%s)" % (bs.seut.type_index, index, scene.seut.subtypeId))
    seut_col(scene, 'seut').children.link(col)
    col.seut.scene = scene
    col.seut.col_type = 'lod'
    col.seut.type_index = index
    col.seut.ref_col = bs
    return col


def split(part: Part) -> list[Part]:
    """part's pieces (pieces()), each a part of its own with its UVs."""
    src_uv = part.bm.loops.layers.uv.active
    out: list[Part] = []
    for group in pieces(part.bm):
        bm = bmesh.new()
        uv = bm.loops.layers.uv.new("UVMap")
        verts: dict[bmesh.types.BMVert, bmesh.types.BMVert] = {}
        for f in group:
            for v in f.verts:
                if v not in verts:
                    verts[v] = bm.verts.new(v.co)
            try:
                nf = bm.faces.new([verts[v] for v in f.verts])
            except ValueError:    # the same face twice
                continue
            nf.smooth = f.smooth
            if src_uv is not None:
                for a, b in zip(f.loops, nf.loops):
                    b[uv].uv = a[src_uv].uv
        out.append(Part(part.name, bm, part.materials, False))
    return out


def build_stage_lods(scene: bpy.types.Scene, box_uv: Callable[[bmesh.types.BMesh], None]) -> None:
    """LOD1 to LOD3 of each filled build stage at Main's levels (Keen's newer models give every stage its own LODs at
    the main model's distances: se-dev-blender block-scenes.md). Per piece, as Main's: small pieces drop out and
    detailed ones are collapsed; from LOD2 the coarse pieces are collapsed too (STAGE_FEW), and at LOD3 the frame bars
    drop out (STAGE_THIN). box_uv maps each piece again, as the stage was mapped."""
    dg = bpy.context.evaluated_depsgraph_get()
    for bs_index in (1, 2, 3):
        bs = seut_col(scene, 'bs', bs_index)
        stage = next((o for o in bs.objects if o.type == 'MESH'), None) if bs else None
        if stage is None:
            continue
        before = mesh_tris(stage.data)
        for level in LEVELS:
            col = stage_lod_col(scene, bs, level.index)
            clear(col)
            col.seut.lod_distance = level.distance
            whole = world_part(stage, dg)
            kept: list[Part] = []
            for part in split(whole):
                size = sorted(extent(list(part.bm.faces)))
                if size[2] < level.min_part or size[1] < STAGE_THIN.get(level.index, 0.0):
                    part.bm.free()
                    continue
                if needs_decimation(part) or tris(part.bm) > STAGE_FEW.get(level.index, math.inf):
                    decimate(part, level.ratio, None, scene)
                box_uv(part.bm)
                kept.append(part)
            whole.bm.free()
            name = "%s_BS%d_LOD%d" % (scene.seut.subtypeId, bs_index, level.index)
            ob = bpy.data.objects.new(name, to_mesh(name, kept))
            col.objects.link(ob)
            shade(ob, scene)
            for part in kept:
                part.bm.free()
            print("STAGE LODS %s at %d m: %d of the stage's %d triangles" % (
                name, level.distance, mesh_tris(ob.data), before))


def mesh_tris(me: bpy.types.Mesh) -> int:
    return sum(len(p.vertices) - 2 for p in me.polygons)


def evaluated_tris(ob: bpy.types.Object, dg: bpy.types.Depsgraph) -> int:
    ev = ob.evaluated_get(dg)
    if ob.modifiers and not ev.is_evaluated:
        raise SystemExit("%s is not in the depsgraph: its modifiers would be lost" % ob.name)
    n = mesh_tris(ev.to_mesh())
    ev.to_mesh_clear()
    return n


def build(scene: bpy.types.Scene, window: bpy.types.Window) -> None:
    """Every level of scene, with the scene shown in window (the depsgraph the decimation reads is the window's)."""
    window.scene = scene
    layer = scene.view_layers[0]
    with bpy.context.temp_override(window=window, scene=scene, view_layer=layer):
        main = seut_col(scene, 'main')
        sources = [o for o in main.all_objects if o.type == 'MESH']
        dg = bpy.context.evaluated_depsgraph_get()
        before = sum(evaluated_tris(o, dg) for o in sources)
        for level in LEVELS:
            count = build_level(scene, sources, level)
            print("LODS %s LOD%d at %d m: %s, %d in all, of Main's %d" % (
                scene.name, level.index, level.distance, count, sum(count.values()), before))
