"""Turn an Anubis build into a working test turret: the base, the turning part and the pitching part as three SEUT
scenes, for a WeaponCore test in game before the freeze (the owner, 2026-12-19: "what if we run into issues with the
emissives or dummy positions?", then "build the test block first").

    blender -b <build>.blend --python function_test.py -- <out>.blend [<mod folder>] [--subtype <SubtypeId>]

A vanilla LargeMissileTurret like the Aryx turret (`ARYXRailgunTurret`): the subparts are `subpart_MissileTurretBase1`
(azimuth) and `subpart_MissileTurretBarrels` (elevation). Each part's objects move to their own scene with its pivot
at the origin and turned 180 degrees about Z, so the muzzle points +Y; the azimuth empty in the main scene is turned
180 degrees back, so the placement ghost faces forward (se-dev-blender, modeling-rules.md, "Which way a subpart
faces"). Dummies on the elevation part: muzzle_projectile_1 at the launch ring's centre inside the barrel (the owner,
2026-12-19: "make the projectile muzzle inside the barrel right at the round emissive part"), scope 3 cm past the
barrel's tip, where WeaponCore's line-of-sight checks start, and camera; the conveyor and
terminal detectors stay on the base, and detector_inventory_1 covers the prow's ACCESS 01 hatch (stage 2 decision 6),
outlined by the hatch's own seam ring split off as AccessHatch_section_1 (se-dev-blender, interaction-highlights,
"Flush decal-only highlight meshes"). collision.py's hulls go on the base, which holds all of a vanilla turret's
collision. The block's SBC and its WeaponCore definition live in the test mod, written by hand.
`finalize_production.py` runs the same split (`split_turret`) for the real block. Then export in a fresh background
Blender, subparts first:

    blender -b <out>.blend --python export_turret.py -- --sbc none
"""
import math
import os
import sys
from dataclasses import dataclass

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import collision  # noqa: E402

for _module in list(sys.modules.values()):    # SEUT's popups crash a background Blender (ui::popup_menu_end)
    if hasattr(_module, "show_popup_report"):
        _module.show_popup_report = lambda context, title, text: print("SEUT_POPUP", title, text)

BASE_ROOT = "Base_Plate"
AZIMUTH, ELEVATION = "subpart_AnubisAzimuth", "subpart_AnubisElevation"    # the build's marker empties
AZ_ROOT, EL_ROOT = "Az_Cone", "Barrel_ThreeBlades"
AZ_SUBPART, EL_SUBPART = "MissileTurretBase1", "MissileTurretBarrels"     # vanilla LargeMissileTurret names
ELEVATION_RANGE = (-15, 45)              # CoreParts/Ballistics_Railgun_Weapons.cs, the Anubis
CAMERA_AHEAD, CAMERA_ABOVE = 0.35, 0.12   # metres ahead of the drum's front and over the gun's top there
HATCH = (0.88, 0.64)                      # decals.ACCESS_HATCH: across, along its slope
HATCH_PAST, HATCH_DEPTH = 0.02, 0.10      # the inventory detector past the hatch's edges, and its depth
TEXT_MATERIAL = "TextAtlasDark"
RING = "Breech_LaunchRingEmissive"      # the muzzle sits at its centre
SCOPE_PAST = 0.03                        # the scope ahead of the barrel's tip, clear of the gun
R180 = Matrix.Rotation(math.pi, 4, 'Z')
HATCH_SECTION = "AccessHatch_section_1"
HATCH_SEAMS = "Decals_Plate_Atlas4_Colorable"   # the hatch's seam ring lies in it
TEST_MOD = r"%APPDATA%\SpaceEngineers\Mods\GVK_ApolloTest"


@dataclass
class Split:
    base: bpy.types.Scene
    azimuth: bpy.types.Scene
    elevation: bpy.types.Scene


def window() -> bpy.types.Window:
    return bpy.context.window or bpy.context.window_manager.windows[0]


def seut_collection(scene: bpy.types.Scene, kind: str) -> bpy.types.Collection:
    return next(c for c in bpy.data.collections if c.seut.scene is scene and c.seut.col_type == kind)


def configure(scene: bpy.types.Scene, subtype: str, kind: str, mod: str, export: str) -> bpy.types.Scene:
    """SEUT settings for one exported scene; SEUT's subtypeId handler renames the window's scene, so name it here."""
    s = scene.seut
    s.sceneType, s.subtypeId, s.gridScale = kind, subtype, 'large'
    scene = next(sc for sc in bpy.data.scenes if sc.seut.subtypeId == subtype)
    scene.name = subtype
    s = scene.seut
    s.mod_path, s.export_exportPath = mod, export
    s.export_sbc_type, s.export_deleteLooseFiles = 'none', True
    s.export_largeGrid, s.export_smallGrid = True, False
    s.linkSubpartInstances = False
    if not any(c.seut.scene is scene and c.seut.col_type == 'hkt' for c in bpy.data.collections):
        window().scene = scene
        with bpy.context.temp_override(window=window(), scene=scene, view_layer=scene.view_layers[0]):
            bpy.ops.scene.recreate_collections()
    return scene


def part_of(ob: bpy.types.Object) -> str:
    p = ob.parent
    while p is not None:
        if p.name in (AZIMUTH, ELEVATION):
            return p.name
        p = p.parent
    return ""


def place(objects: list[bpy.types.Object], root: bpy.types.Object, world: dict[str, Matrix]) -> None:
    """Every object under root where world puts it (root first)."""
    root.parent = None
    root.matrix_world = world[root.name]
    for ob in objects:
        if ob is root:
            continue
        ob.parent = root
        ob.matrix_parent_inverse = Matrix()
        ob.matrix_world = world[ob.name]


def move_part(objects: list[bpy.types.Object], scene: bpy.types.Scene, pivot: Vector, root_name: str) -> None:
    """The part's objects into scene's Main, its pivot at the origin and turned 180 degrees about Z."""
    to_part = R180 @ Matrix.Translation(-pivot)
    world = {ob.name: to_part @ ob.matrix_world for ob in objects}
    main = seut_collection(scene, 'main')
    for ob in objects:
        for col in list(ob.users_collection):
            col.objects.unlink(ob)
        main.objects.link(ob)
    place(objects, bpy.data.objects[root_name], world)


def new_empty(name: str, col: bpy.types.Collection, world: Matrix, parent: bpy.types.Object,
              kind: str = 'PLAIN_AXES', size: float = 0.35) -> bpy.types.Object:
    e = bpy.data.objects.new(name, None)
    e.empty_display_type, e.empty_display_size = kind, size
    col.objects.link(e)
    e.parent = parent
    e.matrix_parent_inverse = Matrix()
    e.matrix_world = world
    return e


def link_subpart(empty: bpy.types.Object, scene: bpy.types.Scene, target: bpy.types.Scene) -> None:
    """SEUT's crash-safe recipe: the empty the only selected and active object of its scene, then linkedScene."""
    win = window()
    win.scene = scene
    layer = scene.view_layers[0]
    for ob in layer.objects:
        ob.select_set(False)
    empty.select_set(True)
    layer.objects.active = empty
    with bpy.context.temp_override(window=win, scene=scene, view_layer=layer, active_object=empty, object=empty,
                                   selected_objects=[empty]):
        empty.seut.linkedScene = target
    empty["file"] = target.seut.subtypeId


def top_over(objects: list[bpy.types.Object], y: float) -> float:
    """The highest surface of objects straight down the middle line at y."""
    hits = []
    for ob in objects:
        tree = BVHTree.FromPolygons([ob.matrix_world @ v.co for v in ob.data.vertices],
                                    [p.vertices[:] for p in ob.data.polygons])
        loc = tree.ray_cast(Vector((0.0, y, 10.0)), Vector((0.0, 0.0, -1.0)))[0]
        if loc is not None:
            hits.append(loc.z)
    return max(hits)


def bounds_centre(ob: bpy.types.Object) -> Vector:
    pts = [ob.matrix_world @ v.co for v in ob.data.vertices]
    return Vector([(min(p[i] for p in pts) + max(p[i] for p in pts)) / 2 for i in range(3)])


def front_of(objects: list[bpy.types.Object], z: float) -> float:
    """The frontmost (lowest y) point of the drum halves around height z."""
    return min((ob.matrix_world @ v.co).y for ob in objects for v in ob.data.vertices
               if abs((ob.matrix_world @ v.co).x) < 1.0 and abs((ob.matrix_world @ v.co).z - z) < 0.3)


def hatch_frame(base: list[bpy.types.Object]) -> Matrix:
    """The ACCESS 01 hatch's frame, read off its lettering on the prow: the letters' middle, their face normal, and
    the hatch's across direction (x)."""
    pts, nrm = [], Vector()
    for ob in base:
        if not ob.name.startswith("Decals_") or TEXT_MATERIAL not in [s.material.name for s in ob.material_slots
                                                                      if s.material]:
            continue
        slot = [s.material.name if s.material else "" for s in ob.material_slots].index(TEXT_MATERIAL)
        for poly in ob.data.polygons:
            c = ob.matrix_world @ poly.center
            up = (ob.matrix_world.to_3x3() @ poly.normal).normalized()
            if poly.material_index == slot and c.y < 0.0 and abs(c.x) < HATCH[0] / 2 and up.z > 0.5:
                pts.append(c)
                nrm += ob.matrix_world.to_3x3() @ poly.normal
    if not pts:
        raise SystemExit("ACCESS 01 lettering not found on the prow")
    centre = sum(pts, Vector()) / len(pts)
    z = nrm.normalized()
    x = Vector((1.0, 0.0, 0.0))
    y = z.cross(x).normalized()
    frame = Matrix((x, y, z)).transposed().to_4x4()
    frame.translation = centre
    return frame


def keep_faces(me: bpy.types.Mesh, keep: set[int]) -> bpy.types.Mesh:
    """A copy of me holding only the faces in keep (materials, UVs and attributes kept)."""
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index not in keep], context='FACES')
    out = me.copy()
    bm.to_mesh(out)
    bm.free()
    return out


def hatch_section(base: list[bpy.types.Object], frame: Matrix) -> bpy.types.Object:
    """The hatch's seam ring split off its decal object: the flush mesh the inventory point outlines."""
    src = next(o for o in base if o.name == HATCH_SEAMS)
    if src.modifiers:
        raise SystemExit("%s has modifiers; the split would lose them" % src.name)
    to_hatch = frame.inverted() @ src.matrix_world
    half_x, half_y = HATCH[0] / 2 + 0.02, HATCH[1] / 2 + 0.02
    ring = set()
    for p in src.data.polygons:
        c = to_hatch @ p.center
        if abs(c.x) <= half_x and abs(c.y) <= half_y and abs(c.z) < 0.02:
            ring.add(p.index)
    if not ring:
        raise SystemExit("the ACCESS 01 hatch's seam ring was not found in %s" % src.name)
    section = bpy.data.objects.new(HATCH_SECTION, keep_faces(src.data, ring))
    for col in src.users_collection:
        col.objects.link(section)
    for key in src.keys():  # noqa: SIM118 (an ID's custom properties)
        section[key] = src[key]
    section.matrix_world = src.matrix_world.copy()
    src.data = keep_faces(src.data, set(range(len(src.data.polygons))) - ring)
    print("FUNCTEST hatch outline: %d seam faces from %s" % (len(ring), src.name))
    return section


def add_collision(scene: bpy.types.Scene, points: dict[str, list[Vector]]) -> list[bpy.types.Object]:
    """collision.py's hulls; the window shows the scene first, or the rigid body operator crashes Blender."""
    window().scene = scene
    hkt = seut_collection(scene, 'hkt')
    made = []
    for shape in collision.shapes(points):
        collision.box_uv(shape.bm)
        me = bpy.data.meshes.new(shape.name)
        shape.bm.to_mesh(me)
        shape.bm.free()
        ob = bpy.data.objects.new(shape.name, me)
        hkt.objects.link(ob)
        made.append(ob)
        with bpy.context.temp_override(window=window(), scene=scene, view_layer=scene.view_layers[0],
                                       active_object=ob, object=ob, selected_objects=[ob],
                                       selected_editable_objects=[ob]):
            bpy.ops.rigidbody.object_add()
        ob.rigid_body.collision_shape = 'CONVEX_HULL'
    return made


def wire_highlights(main: bpy.types.Collection) -> None:
    """Each detector's highlight list as SEUT stores it, from its `highlight` property (both are read)."""
    for e in main.all_objects:
        name = e.get("highlight")
        if e.type == 'EMPTY' and name and not len(e.seut.highlight_objects):
            e.seut.highlight_objects.add().obj = bpy.data.objects[name]


def split_turret(subtype: str, mod: str, out: str) -> Split:
    """The one-scene build as the turret's three SEUT scenes, with its dummies, detectors and collision, saved to out."""
    export = os.path.join(mod, "Models", subtype)
    base_scene = next(sc for sc in bpy.data.scenes if sc.seut.sceneType == 'mainScene')
    base_main = seut_collection(base_scene, 'main')
    for ob in [o for o in base_main.all_objects if o.type == 'MESH' and o.hide_render]:
        bpy.data.objects.remove(ob)    # the builders' cutters and helpers
    az_pivot = bpy.data.objects[AZIMUTH].matrix_world.translation.copy()
    el_pivot = bpy.data.objects[ELEVATION].matrix_world.translation.copy()
    bore = bpy.data.objects["muzzle_projectile_1"].matrix_world.translation.copy()    # the build's, near the tip
    muzzle = bounds_centre(bpy.data.objects[RING])
    barrel = bpy.data.objects[EL_ROOT]
    tip = min((barrel.matrix_world @ v.co).y for v in barrel.data.vertices)
    scope = Vector((bore.x, tip - SCOPE_PAST, bore.z))
    meshes = [o for o in base_main.all_objects if o.type == 'MESH']
    parts = {AZIMUTH: [], ELEVATION: [], "": []}
    for ob in meshes:
        parts[part_of(ob)].append(ob)
    camera_y = front_of(parts[AZIMUTH], el_pivot.z) - CAMERA_AHEAD
    camera = Vector((0.0, camera_y, top_over(parts[ELEVATION], camera_y) + CAMERA_ABOVE))
    hatch = hatch_frame(parts[""])
    parts[""].append(hatch_section(parts[""], hatch))
    hull_points = collision.part_points(meshes)     # block space, before the turning parts move

    base_scene = configure(base_scene, subtype, 'mainScene', mod, export)
    az_scene = configure(bpy.data.scenes.new("tmp_az"), subtype + "_Azimuth", 'subpart', mod, export)
    el_scene = configure(bpy.data.scenes.new("tmp_el"), subtype + "_Elevation", 'subpart', mod, export)
    move_part(parts[AZIMUTH], az_scene, az_pivot, AZ_ROOT)
    move_part(parts[ELEVATION], el_scene, el_pivot, EL_ROOT)

    detectors = [o for o in base_main.all_objects if o.type == 'EMPTY' and o.name.startswith("detector_")]
    world = {o.name: o.matrix_world.copy() for o in parts[""] + detectors}
    for name in ("muzzle_projectile_1", ELEVATION, AZIMUTH, subtype if subtype in bpy.data.objects else "",
                 "GVK_AnubisTurret"):
        if name in bpy.data.objects:
            bpy.data.objects.remove(bpy.data.objects[name])
    base_root = bpy.data.objects[BASE_ROOT]
    place(parts[""] + detectors, base_root, world)
    size = Matrix.Diagonal((HATCH[0] + 2 * HATCH_PAST, HATCH[1] + 2 * HATCH_PAST, HATCH_DEPTH, 1.0))  # the unit box
    inventory = new_empty("detector_inventory_1", base_main, hatch @ size, base_root, 'CUBE', 0.5)
    inventory["highlight"] = HATCH_SECTION
    wire_highlights(base_main)

    az_main, el_main = seut_collection(az_scene, 'main'), seut_collection(el_scene, 'main')
    az_root, el_root = bpy.data.objects[AZ_ROOT], bpy.data.objects[EL_ROOT]
    turret = new_empty("subpart_" + AZ_SUBPART, base_main, Matrix.Translation(az_pivot) @ R180, base_root,
                       'ARROWS', 1.0)
    barrels = new_empty("subpart_" + EL_SUBPART, az_main, Matrix.Translation(R180 @ (el_pivot - az_pivot)), az_root,
                        'ARROWS', 0.8)
    muzzle_ob = new_empty("muzzle_projectile_1", el_main, Matrix.Translation(R180 @ (muzzle - el_pivot)), el_root)
    scope_ob = new_empty("scope", el_main, Matrix.Translation(R180 @ (scope - el_pivot)), el_root)
    camera_ob = new_empty("camera", el_main, Matrix.Translation(R180 @ (camera - el_pivot)), el_root)
    hulls = add_collision(base_scene, hull_points)
    half = Vector((base_scene.seut.bBox_X, base_scene.seut.bBox_Y, base_scene.seut.bBox_Z)) * 1.25
    report = collision.check(hulls, scope, el_pivot, ELEVATION_RANGE, half)
    print("FUNCTEST collision %s; scope inside a shape %d times %s, %.2f m clear at closest; outside the block %s" % (
        report.shapes, len(report.scope_hits), report.scope_hits, report.scope_gap, report.out_of_box))

    os.makedirs(os.path.dirname(out), exist_ok=True)
    os.makedirs(export, exist_ok=True)    # SEUT refuses a mod path that does not exist
    window().scene = base_scene
    bpy.ops.wm.save_as_mainfile(filepath=out)
    link_subpart(barrels, az_scene, el_scene)
    link_subpart(turret, base_scene, az_scene)
    for scene in (el_scene, az_scene, base_scene):    # the moved objects' world matrices, as saved and read back
        window().scene = scene
        scene.view_layers[0].update()
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print("FUNCTEST scenes %s: base %d meshes, azimuth %d, elevation %d; pivots az %s el %s" % (
        [base_scene.name, az_scene.name, el_scene.name], len(parts[""]), len(parts[AZIMUTH]), len(parts[ELEVATION]),
        tuple(round(c, 3) for c in az_pivot), tuple(round(c, 3) for c in el_pivot)))
    block = {camera_ob: camera, muzzle_ob: muzzle, scope_ob: scope, inventory: hatch.translation}
    for e in (turret, barrels, muzzle_ob, scope_ob, camera_ob, inventory):
        print("FUNCTEST empty %s in %s at %s (block %s)" % (
            e.name, e.users_collection[0].name, tuple(round(c, 3) for c in e.matrix_world.translation),
            tuple(round(c, 3) for c in block.get(e, e.matrix_world.translation))))
    print("FUNCTEST export to %s" % export)
    return Split(base_scene, az_scene, el_scene)


def main() -> None:
    argv = sys.argv[sys.argv.index("--") + 1:]
    subtype = argv.pop(argv.index("--subtype") + 1) if "--subtype" in argv else "GVK_ApolloTestTurret"
    argv = [a for a in argv if a != "--subtype"]
    mod = argv[1] if len(argv) > 1 else os.path.expandvars(TEST_MOD)
    split_turret(subtype, mod, os.path.abspath(argv[0]))


if __name__ == "__main__":
    main()
