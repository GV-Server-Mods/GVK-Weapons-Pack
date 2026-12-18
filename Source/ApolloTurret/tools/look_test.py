"""Turn an Apollo build into a one-block look test: the whole turret at rest as one fixed block, for a look in game
before the freeze (the owner, 2026-12-16: "I want to see a test block in-game before freezing the model").

    blender -b <build>.blend --python look_test.py -- <out>.blend [<mod folder>] [--subtype <SubtypeId>]

Every mesh of Main is parented under Base_Plate where it stands; the subpart, muzzle and detector empties go (no
turning, no terminal: a plain decorative block). Two convex boxes, the plate and the cone with the drum, stand in for
the collision. SEUT exports Main to <mod folder>\\Models\\<SubtypeId> (default GVK_ApolloLookTest, in the local test
mod %APPDATA%\\SpaceEngineers\\Mods\\GVK_ApolloTest); the blocks' SBC lives in that mod, written by hand. A test of two
looks side by side is two builds, each with its own SubtypeId. Then export with the skill's tool in a fresh background
Blender:

    blender -b <out>.blend --python <se-dev-blender>/scripts/export_scenes.py -- <SubtypeId> --sbc none
"""
import os
import sys

import bmesh
import bpy
from mathutils import Matrix

ROOT = "Base_Plate"
# (x half-width, y from, y to, z from, z to), metres, block origin: inside the 3 x 2 x 5 cell box
COLLISION = {"Collision_Plate": (2.20, -2.50, 5.35, -2.50, -1.62),
             "Collision_Turret": (1.65, 0.85, 4.15, -1.62, 0.95)}

for _module in list(sys.modules.values()):    # SEUT's popups crash a background Blender (ui::popup_menu_end)
    if hasattr(_module, "show_popup_report"):
        _module.show_popup_report = lambda context, title, text: print("SEUT_POPUP", title, text)

argv = sys.argv[sys.argv.index("--") + 1:]
SUBTYPE = argv.pop(argv.index("--subtype") + 1) if "--subtype" in argv else "GVK_ApolloLookTest"
argv = [a for a in argv if a != "--subtype"]
OUT = os.path.abspath(argv[0])
MOD = argv[1] if len(argv) > 1 else os.path.expandvars(r"%APPDATA%\SpaceEngineers\Mods\GVK_ApolloTest")


def seut_collection(scene: bpy.types.Scene, kind: str) -> bpy.types.Collection:
    return next(c for c in bpy.data.collections if c.seut.scene is scene and c.seut.col_type == kind)


def flatten(main: bpy.types.Collection) -> int:
    """Every mesh under the root where it stands; every empty and render-hidden helper deleted."""
    root = bpy.data.objects[ROOT]
    world = {o.name: o.matrix_world.copy() for o in main.all_objects}
    gone = [o for o in main.all_objects if o.type != 'MESH' or o.hide_render]
    for o in main.all_objects:
        if o.type != 'MESH' or o.hide_render:
            continue
        o.parent = None if o is root else root
        o.matrix_parent_inverse = Matrix()
        o.matrix_world = world[o.name]
    for o in gone:
        bpy.data.objects.remove(o)
    return len(gone)


def add_collision(scene: bpy.types.Scene, hkt: bpy.types.Collection) -> None:
    for name, (hw, y0, y1, z0, z1) in COLLISION.items():
        me = bpy.data.meshes.new(name)
        bm = bmesh.new()
        m = Matrix.Translation((0.0, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Diagonal((2 * hw, y1 - y0, z1 - z0, 1.0))
        bmesh.ops.create_cube(bm, size=1.0, matrix=m)
        bm.to_mesh(me)
        bm.free()
        me.uv_layers.new(name="UVMap")
        ob = bpy.data.objects.new(name, me)
        hkt.objects.link(ob)
        win = bpy.context.window or bpy.context.window_manager.windows[0]
        with bpy.context.temp_override(window=win, scene=scene, view_layer=scene.view_layers[0], active_object=ob,
                                       object=ob, selected_objects=[ob], selected_editable_objects=[ob]):
            bpy.ops.rigidbody.object_add()
        ob.rigid_body.collision_shape = 'CONVEX_HULL'


def main() -> None:
    scene = next(sc for sc in bpy.data.scenes if sc.seut.sceneType == 'mainScene')
    scene.seut.subtypeId = SUBTYPE
    scene = next(sc for sc in bpy.data.scenes if sc.seut.subtypeId == SUBTYPE)
    win = bpy.context.window or bpy.context.window_manager.windows[0]
    win.scene = scene
    main_col = seut_collection(scene, 'main')
    removed = flatten(main_col)
    if not any(c.seut.scene is scene and c.seut.col_type == 'hkt' for c in bpy.data.collections):
        with bpy.context.temp_override(window=win, scene=scene, view_layer=scene.view_layers[0]):
            bpy.ops.scene.recreate_collections()
    add_collision(scene, seut_collection(scene, 'hkt'))
    s = scene.seut
    os.makedirs(os.path.join(MOD, "Models", SUBTYPE), exist_ok=True)    # SEUT refuses a mod path that does not exist
    s.mod_path = MOD
    s.export_exportPath = os.path.join(MOD, "Models", SUBTYPE)
    s.export_largeGrid, s.export_smallGrid = True, False
    s.export_sbc_type = 'none'
    s.export_deleteLooseFiles = True
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
    meshes = sum(1 for o in main_col.all_objects if o.type == 'MESH')
    print("LOOKTEST scene %s: %d meshes under %s, %d empties and helpers removed, export to %s" % (
        scene.name, meshes, ROOT, removed, s.export_exportPath))


main()
