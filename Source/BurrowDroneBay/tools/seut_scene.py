"""SEUT scenes for the bay's game models: making them, filling them with built parts, solid shapes and marker empties."""
import os
import sys
from collections.abc import Sequence
from dataclasses import dataclass, field

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "builders"))
import cleanup  # noqa: E402
from decals import LIFT  # noqa: E402

TUCKED = 0.015                      # metres: a decal with something this close over all of it can't be seen
HALF_TURN = Matrix.Diagonal((-1, -1, 1, 1))        # SEUT exports a scene that isn't a moving part facing the other way

Built = dict[str, list[bpy.types.Object]]


@dataclass(frozen=True)
class Piece:
    """One of the build's collections, and where it goes in a model."""
    group: str
    matrix: Matrix = field(default_factory=lambda: Matrix.Identity(4))
    only: str = ""                  # just the object whose name ends in this
    skip: str = ""                  # all but that one


@dataclass(frozen=True)
class Marker:
    """An empty the game reads: its place and turn in the model, and what it carries."""
    name: str
    matrix: Matrix
    carries: dict[str, str] = field(default_factory=dict)


def window() -> bpy.types.Window:
    return bpy.context.window or bpy.context.window_manager.windows[0]


def seut_collection(scene: bpy.types.Scene, kind: str, index: int = 0, of: bpy.types.Collection | None = None) -> bpy.types.Collection | None:
    return next((c for c in bpy.data.collections if c.seut.scene is scene and c.seut.col_type == kind and index in (0, c.seut.type_index)
                 and (of is None or c.seut.ref_col is of)), None)


def silence_popups() -> None:
    """SEUT's popups crash a background Blender."""
    for module in list(sys.modules.values()):
        if hasattr(module, "show_popup_report"):
            module.show_popup_report = lambda context, title, text: print("SEUT_POPUP", title, text)


def new_scene(subtype: str, kind: str, cells: tuple[int, int, int], mod: str, folder: str) -> bpy.types.Scene:
    window().scene = bpy.data.scenes.new(subtype)
    settings = window().scene.seut
    settings.sceneType, settings.gridScale = kind, 'large'
    settings.subtypeId = subtype                # renames the scene
    scene = window().scene
    settings = scene.seut
    settings.bBox_X, settings.bBox_Y, settings.bBox_Z = cells
    with bpy.context.temp_override(window=window(), scene=scene, view_layer=scene.view_layers[0]):
        bpy.ops.scene.recreate_collections()
    path = os.path.join(mod, "Models", folder)
    os.makedirs(path, exist_ok=True)            # SEUT refuses a path that does not exist
    settings.mod_path, settings.export_exportPath = mod, path
    settings.export_largeGrid, settings.export_smallGrid = True, False
    settings.export_sbc_type, settings.export_deleteLooseFiles = 'none', True
    settings.linkSubpartInstances = False
    return scene


def facing(scene: bpy.types.Scene) -> Matrix:
    """What turns a model with its front towards +Y the way SEUT exports this kind of scene."""
    return Matrix.Identity(4) if scene.seut.sceneType == 'subpart' else HALF_TURN


def placed(source: bpy.types.Object, matrix: Matrix) -> bpy.types.Object:
    """A copy of a built object with the matrix worked into its mesh, the right way out when mirrored."""
    ob = source.copy()
    mesh = ob.data = source.data.copy()
    if matrix == Matrix.Identity(4):
        return ob
    turn = matrix.to_3x3()
    normals = [{mesh.loops[i].vertex_index: turn @ mesh.corner_normals[i].vector for i in p.loop_indices} for p in mesh.polygons]
    mesh.transform(matrix)
    if matrix.determinant() < 0:
        mesh.flip_normals()             # it turns the corners round without their custom normals, so those go back on below
    mesh.normals_split_custom_set([normals[p.index][mesh.loops[i].vertex_index] for p in mesh.polygons for i in p.loop_indices])
    return ob


def fill(scene: bpy.types.Scene, pieces: Sequence[Piece], built: Built) -> list[bpy.types.Object]:
    """Copy the pieces into the scene's Main, all under one root."""
    main, turn, made = seut_collection(scene, 'main'), facing(scene), []
    for piece in pieces:
        for source in built[piece.group]:
            if not source.name.endswith(piece.only) or piece.skip and source.name.endswith(piece.skip):
                continue
            ob = placed(source, turn @ piece.matrix)
            main.objects.link(ob)
            ob.parent = made[0] if made else None
            made.append(ob)
    return made


def add_markers(scene: bpy.types.Scene, markers: Sequence[Marker]) -> None:
    main = seut_collection(scene, 'main')
    root = next(o for o in main.objects if o.parent is None)
    for marker in markers:
        empty = bpy.data.objects.new(marker.name, None)
        empty.empty_display_type = 'CUBE' if marker.name.startswith("detector") else 'ARROWS'
        empty.empty_display_size = 0.5
        main.objects.link(empty)
        empty.parent = root
        empty.matrix_world = facing(scene) @ marker.matrix
        for key, value in marker.carries.items():
            empty[key] = value


def split_off(ob: bpy.types.Object, chosen: set[int], name: str) -> bpy.types.Object:
    """Move the chosen faces into an object of their own, beside the one they came from."""
    rest = set(range(len(ob.data.polygons))) - chosen
    part = ob.copy()
    part.data = ob.data.copy()
    part.name = part.data.name = name
    cleanup.drop_faces(part.data, rest)
    cleanup.drop_faces(ob.data, chosen)
    for collection in ob.users_collection:
        collection.objects.link(part)
    return part


def drop_tucked(objects: Sequence[bpy.types.Object], deep: float = TUCKED, share: float = 1.0) -> None:
    """Take out decal faces with at least this share of them covered by another part, such as the lines under a folded wing."""
    tree = tree_of([ob for ob in objects if "Decals" not in ob.name])
    for ob in (ob for ob in objects if "Decals" in ob.name):
        covered = {p.index for p in ob.data.polygons if _covered(ob.data, p, tree, deep) >= share}
        if covered:
            cleanup.drop_faces(ob.data, covered)


def tree_of(objects: Sequence[bpy.types.Object]) -> BVHTree:
    points: list[Vector] = []
    faces: list[tuple[int, ...]] = []
    for ob in objects:
        base = len(points)
        points += [v.co.copy() for v in ob.data.vertices]
        faces += [tuple(base + i for i in p.vertices) for p in ob.data.polygons]
    return BVHTree.FromPolygons(points, faces)


def _covered(mesh: bpy.types.Mesh, face: bpy.types.MeshPolygon, tree: BVHTree, deep: float) -> float:
    places = [face.center.copy(), *(mesh.vertices[i].co.lerp(face.center, 0.05) for i in face.vertices)]
    return sum(tree.ray_cast(place - face.normal * LIFT / 2, face.normal, deep)[0] is not None for place in places) / len(places)


def _convex_mesh(name: str, points: Sequence[Vector]) -> bpy.types.Mesh:
    bm = bmesh.new()
    for point in {tuple(p) for p in points}:
        bm.verts.new(point)
    hull = bmesh.ops.convex_hull(bm, input=bm.verts[:])
    spare = {v for v in hull["geom_interior"] + hull["geom_unused"] if isinstance(v, bmesh.types.BMVert)}
    bmesh.ops.delete(bm, geom=list(spare), context='VERTS')
    bmesh.ops.dissolve_limit(bm, angle_limit=0.01, verts=bm.verts[:], edges=bm.edges[:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    uv = bm.loops.layers.uv.new("UVMap")        # MwmBuilder needs a real one on a solid shape too
    for face in bm.faces:
        along = max(range(3), key=lambda i: abs(face.normal[i]))
        for loop in face.loops:
            loop[uv].uv = [0.37 + 0.4 * c for i, c in enumerate(loop.vert.co) if i != along]
    mesh = bpy.data.meshes.new(name)
    bm.to_mesh(mesh)
    bm.free()
    return mesh


def add_shape(scene: bpy.types.Scene, name: str, points: Sequence[Vector]) -> None:
    """A solid shape round these points, given in the model's own space with its front towards +Y."""
    turn = facing(scene)
    ob = bpy.data.objects.new(name, _convex_mesh(name, [turn @ p for p in points]))
    seut_collection(scene, 'hkt').objects.link(ob)
    with bpy.context.temp_override(window=window(), scene=scene, view_layer=scene.view_layers[0], active_object=ob, object=ob,
                                   selected_objects=[ob], selected_editable_objects=[ob]):
        bpy.ops.rigidbody.object_add()
    ob.rigid_body.collision_shape = 'CONVEX_HULL'


def triangles(mesh: bpy.types.Mesh) -> int:
    return sum(len(p.vertices) - 2 for p in mesh.polygons)
