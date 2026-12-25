"""Distance models of one SEUT scene, made from its Main: small pieces drop out, what is left is simplified.

Points under a decal that stays never move, so no decal sinks in or floats, nor do the edges of colour stripes. Meshes the
game outlines stay whole.
"""
import math
from collections.abc import Iterable, Sequence
from dataclasses import dataclass, replace

import bmesh
import bpy
from mathutils import Vector
from mathutils.kdtree import KDTree

from build_all import CREASED
from finish import SMOOTH_DEG
from seut_scene import drop_tucked, seut_collection, triangles, window


@dataclass(frozen=True)
class Level:
    distance: int                       # metres
    ratio: float                        # the share of triangles left in detailed objects
    min_part: float                     # metres: pieces smaller than this across drop out
    min_decal: float                    # metres: decals narrower than this drop out


NO_DECALS = math.inf
BAY_LEVELS = (Level(25, 0.55, 0.03, 0.03), Level(70, 0.28, 0.12, 0.09), Level(170, 0.14, 0.40, NO_DECALS))
MOVING_LEVELS = (*BAY_LEVELS[:2], Level(170, 0.28, 0.30, NO_DECALS))              # doors, wings and parked drones: smaller, and striped
FLYING_LEVELS = (Level(25, 0.50, 0.03, 0.03), Level(70, 0.22, 0.10, 0.08), Level(170, 0.18, 0.25, NO_DECALS))
BOXED_LEVELS = (Level(8, 0.55, 0.02, 0.02), Level(25, 0.28, 0.05, 0.05), Level(45, 0.12, 0.15, NO_DECALS))
SMALL_LEVELS = (Level(70, 0.40, 0.05, NO_DECALS),)
SMALL = ("_Sled", "_FinL", "_FinR")     # too few faces for three
FEW = (200, 130, 60)                    # objects with no more triangles than this are left as they are, by level
SUNK, MOSTLY = 0.040, 0.5               # metres: a decal this far under a simplified surface goes, if half of it is
UNDER_DECAL = 0.012                     # metres: this near a decal that stays, a point is held
STAGE_FULL = 9000                       # triangles: a build stage is thinned out to this
STAGE_PARTS = (0.03, 0.10, 0.20)        # metres: what drops out of a stage, whose bars are all it has
LEVEL = math.radians(5.0)               # two colours meeting on a surface no more bent than this are a painted stripe
WELD = 1000.0                           # points closer than a millimetre count as one


def levels(name: str) -> Sequence[Level]:
    if name.endswith(SMALL):
        return SMALL_LEVELS
    if name.endswith("_Boxed"):
        return BOXED_LEVELS
    if name.startswith("GVK_Marmot"):
        return FLYING_LEVELS
    return BAY_LEVELS if name.endswith("Bay") else MOVING_LEVELS


def build(scene: bpy.types.Scene) -> None:
    window().scene = scene
    main = seut_collection(scene, 'main')
    sources = [o for o in main.objects if o.type == 'MESH']
    counts = [sum(triangles(o.data) for o in sources)]
    for index, level in enumerate(levels(scene.name), 1):
        counts.append(_level(scene, seut_collection(scene, 'lod', index, main), sources, level, index))
    print("LODS", scene.name, counts, "at", [level.distance for level in levels(scene.name)])


def finish_stage(ob: bpy.types.Object, scene: bpy.types.Scene) -> None:
    """Thin out a build stage's detailed pieces, whose backs count twice, and shade it like the distance models."""
    if triangles(ob.data) > STAGE_FULL:
        _simplify(ob, scene, STAGE_FULL / triangles(ob.data), None)
    _shade(ob, scene, SMOOTH_DEG)


def build_stage(scene: bpy.types.Scene, stage: bpy.types.Collection, ob: bpy.types.Object, number: int) -> list[int]:
    """The stage's own distance models, at the finished bay's distances."""
    counts = []
    for index, level in enumerate(BAY_LEVELS, 1):
        collection = seut_collection(scene, 'lod', index, stage)
        if collection is None:
            collection = bpy.data.collections.new(f"BS{number}_LOD{index} ({scene.name})")
            seut_collection(scene, 'seut').children.link(collection)
            settings = collection.seut
            settings.scene, settings.col_type, settings.type_index, settings.ref_col = scene, 'lod', index, stage
        counts.append(_level(scene, collection, [ob], replace(level, min_part=STAGE_PARTS[index - 1]), index))
        collection.objects[0].name = f"{ob.name}_LOD{index}"
    return counts


def _level(scene: bpy.types.Scene, collection: bpy.types.Collection, sources: Iterable[bpy.types.Object], level: Level, index: int) -> int:
    collection.seut.lod_distance = level.distance
    decals, shells, whole = [], [], []
    for ob in sources:
        if "_section" in ob.name:
            whole.append(_copy(ob, collection))
            continue
        flat = "Decals" in ob.name or ob.name.endswith("_Tape")
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        _drop_small(bm, flat, level)
        (decals if flat else shells).append((ob, bm))
    held = _points(bm for _, bm in decals)
    made = [_object(ob, bm, collection) for ob, bm in decals if bm.faces]
    for ob, bm in shells:
        if not bm.faces:
            continue
        copy = _object(ob, bm, collection)
        if triangles(copy.data) > FEW[index - 1]:
            _simplify(copy, scene, level.ratio, held)
            _shade(copy, scene, next((deg for name, deg in CREASED.items() if ob.name.startswith(name)), SMOOTH_DEG))
        made.append(copy)
    made.sort(key=lambda o: "Decals" in o.name)
    drop_tucked(made, SUNK, MOSTLY)
    for ob in (*made[1:], *whole):
        ob.parent = made[0]
    made[0].name = f"{scene.name}_LOD{index}"
    return sum(triangles(o.data) for o in (*made, *whole))


def _copy(ob: bpy.types.Object, collection: bpy.types.Collection) -> bpy.types.Object:
    copy = ob.copy()
    copy.data = ob.data.copy()
    copy.parent = None
    collection.objects.link(copy)
    return copy


def _object(ob: bpy.types.Object, bm: bmesh.types.BMesh, collection: bpy.types.Collection) -> bpy.types.Object:
    copy = _copy(ob, collection)
    bm.to_mesh(copy.data)
    return copy


def _drop_small(bm: bmesh.types.BMesh, flat: bool, level: Level) -> None:
    gone = []
    for faces in pieces(bm):
        spots = [v.co for f in faces for v in f.verts]
        size = [max(c) - min(c) for c in zip(*spots)]
        if flat:
            small = sum(f.calc_area() for f in faces) / max(*size, 1e-6) < level.min_decal
        else:
            small = max(size) < level.min_part
        gone += faces if small else []
    if gone:
        bmesh.ops.delete(bm, geom=gone, context='FACES')


def pieces(bm: bmesh.types.BMesh) -> list[list[bmesh.types.BMFace]]:
    """Faces that hang together by points in the same place."""
    head: dict[tuple[int, ...], tuple[int, ...]] = {}

    def first(key: tuple[int, ...]) -> tuple[int, ...]:
        while head.setdefault(key, key) != key:
            head[key] = head[head[key]]
            key = head[key]
        return key

    def spot(vert: bmesh.types.BMVert) -> tuple[int, ...]:
        return tuple(round(c * WELD) for c in vert.co)

    for face in bm.faces:
        start, *rest = (first(spot(v)) for v in face.verts)
        for key in rest:
            head[first(key)] = first(start)
    found: dict[tuple[int, ...], list[bmesh.types.BMFace]] = {}
    for face in bm.faces:
        found.setdefault(first(spot(face.verts[0])), []).append(face)
    return list(found.values())


def _points(meshes: Iterable[bmesh.types.BMesh]) -> KDTree | None:
    spots: list[Vector] = [v.co for bm in meshes for v in bm.verts if v.link_faces]
    if not spots:
        return None
    tree = KDTree(len(spots))
    for i, spot in enumerate(spots):
        tree.insert(spot, i)
    tree.balance()
    return tree


def _simplify(ob: bpy.types.Object, scene: bpy.types.Scene, ratio: float, held: KDTree | None) -> None:
    free, stripes = ob.vertex_groups.new(name="free"), _stripe_edges(ob.data)
    loose = [v.index for v in ob.data.vertices if v.index not in stripes and (held is None or held.find(v.co)[2] > UNDER_DECAL)]
    free.add(loose, 1.0, 'REPLACE')
    change = ob.modifiers.new("Decimate", 'DECIMATE')
    change.ratio, change.use_collapse_triangulate = ratio, True
    change.vertex_group, change.vertex_group_factor = free.name, 1000.0
    _apply(ob, scene)
    ob.vertex_groups.clear()


def _stripe_edges(mesh: bpy.types.Mesh) -> set[int]:
    """The points along every painted stripe: where two materials meet on one surface."""
    bm = bmesh.new()
    bm.from_mesh(mesh)
    found = set()
    for edge in bm.edges:
        if len(edge.link_faces) == 2 and edge.calc_face_angle() < LEVEL and len({f.material_index for f in edge.link_faces}) == 2:
            found.update(v.index for v in edge.verts)
    bm.free()
    return found


def _shade(ob: bpy.types.Object, scene: bpy.types.Scene, smooth_deg: float) -> None:
    if "custom_normal" in ob.data.attributes:
        ob.data.attributes.remove(ob.data.attributes["custom_normal"])
    ob.data.polygons.foreach_set("use_smooth", [True] * len(ob.data.polygons))
    ob.data.set_sharp_from_angle(angle=math.radians(smooth_deg))
    change = ob.modifiers.new("WeightedNormal", 'WEIGHTED_NORMAL')
    change.mode, change.weight, change.keep_sharp = 'FACE_AREA', 100, True
    _apply(ob, scene)


def _apply(ob: bpy.types.Object, scene: bpy.types.Scene) -> None:
    """Work the modifiers into the mesh, through the scene's own collection, which the view never hides."""
    scene.collection.objects.link(ob)
    scene.view_layers[0].update()
    ready = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    if not ready.is_evaluated:
        raise ValueError(f"{ob.name} isn't drawn, so its modifiers would be lost")
    old, name = ob.data, ob.data.name
    ob.data = bpy.data.meshes.new_from_object(ready)
    ob.modifiers.clear()
    bpy.data.meshes.remove(old)
    ob.data.name = name
    scene.collection.objects.unlink(ob)
