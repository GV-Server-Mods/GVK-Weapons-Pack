"""Stage 9 Subpart Split, Detector/Highlight Wiring, and Per-Scene Decal Snap for GVK_AvengerTurret.

Reads frozen single-scene checkpoint Source/AvengerTurret/AvengerTurret_before_freeze.blend and writes
the 6-scene SEUT exportable Source/AvengerTurret/AvengerTurret.blend for the ConveyorSorter WeaponCore
multiturret: Main -> Azimuth -> ElevCenter (shaft and both pods, pitch only) -> MantletL/R (cone, toe-in
yaw about the pod's up axis through the well floor) -> Barrels_L/R (shared Barrel scene, spin).
"""
import math
import os
import sys
import bpy
from mathutils import Matrix, Vector

BUILDERS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "builders")
if BUILDERS_DIR not in sys.path:
    sys.path.insert(0, BUILDERS_DIR)
import common as C
import build_equipment as EQ
import cull_faces as CF
import trim_bevels as TB

DECAL_SNAP_PATH = os.path.join(os.path.expanduser("~"), ".agents", "skills", "se-dev-blender", "scripts", "decal_snap.py")
FREEZE_PATH = C.FREEZE_PATH
OUT_BLEND = C.BLEND_PATH
MOD_PATH = os.path.join(C.REPO_DIR, "Content")
EXPORT_PATH = os.path.join(MOD_PATH, "Models", "GVK_AvengerTurret")


def _ov(sc, active=None, selected=None):
    win = bpy.context.window or (bpy.context.window_manager.windows[0] if bpy.context.window_manager.windows else None)
    if win:
        win.scene = sc
    vl = sc.view_layers[0]
    kw = {"scene": sc, "view_layer": vl}
    if win:
        kw["window"] = win
    if active is not None:
        vl.objects.active = active
        kw["active_object"] = active
    if selected is not None:
        for o in list(vl.objects):
            o.select_set(False)
        for o in selected:
            o.select_set(True)
        kw["selected_objects"] = list(selected)
    return bpy.context.temp_override(**kw)


def _seut_col(sc, col_type, index=0):
    for c in bpy.data.collections:
        if c.seut.scene is sc and c.seut.col_type == col_type and c.seut.type_index == index:
            return c
    return None


def _configure_seut_scene(sc, subtype_id, scene_type='subpart', bbox=(3, 3, 3)):
    s = sc.seut
    s.sceneType = scene_type
    s.subtypeId = subtype_id
    s.gridScale = 'large'
    if scene_type == 'mainScene':
        s.bBox_X, s.bBox_Y, s.bBox_Z = bbox
    s.mod_path = MOD_PATH
    s.export_exportPath = EXPORT_PATH
    s.export_sbc_type = 'none'
    s.export_deleteLooseFiles = True
    s.export_largeGrid = True
    s.export_smallGrid = False
    s.linkSubpartInstances = False
    s.export_lod1Distance = 30
    s.export_lod2Distance = 90
    s.export_lod3Distance = 220

    main = _seut_col(sc, 'main')
    if main is None:
        with _ov(sc):
            bpy.ops.scene.recreate_collections()
        main = _seut_col(sc, 'main')
    return main


def _apply_all_modifiers(sc, col):
    """Apply Bevel + WeightedNormal modifiers cleanly on every mesh in col."""
    for ob in list(col.objects):
        if ob.type != 'MESH' or not ob.modifiers:
            continue
        for mod in list(ob.modifiers):
            with _ov(sc, active=ob, selected=[ob]):
                try:
                    bpy.ops.object.modifier_apply(modifier=mod.name)
                except Exception as ex:
                    print(f"WARN modifier_apply {ob.name}.{mod.name}: {ex}")


def _make_subpart_empty(name, loc, rot, parent, col, linked_scene):
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = 'PLAIN_AXES'
    e.empty_display_size = 0.5
    e.location = loc
    e.rotation_euler = rot
    col.objects.link(e)
    e.parent = parent
    e.seut.linkedScene = linked_scene
    e["file"] = linked_scene.seut.subtypeId
    return e


def _make_dummy_empty(name, loc, parent, col):
    e = bpy.data.objects.new(name, None)
    e.empty_display_type = 'PLAIN_AXES'
    e.empty_display_size = 0.35
    e.location = loc
    e.rotation_euler = (0.0, 0.0, 0.0)
    col.objects.link(e)
    e.parent = parent
    return e


def _add_highlight_detector(name, target_ob, parent, col, pad=0.015, depth_axis=1, depth_half=0.12, center_override=None, size_override=None):
    """Create a CUBE detector empty covering 100% of target_ob and wire BOTH e['highlight'] and highlight_objects."""
    vs = [target_ob.matrix_world @ v.co for v in target_ob.data.vertices]
    mins = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
    maxs = Vector((max(v.x for v in vs), max(v.y for v in vs), max(v.z for v in vs)))
    ctr = center_override if center_override is not None else 0.5 * (mins + maxs)
    if size_override is not None:
        half = Vector(size_override) * 0.5
    else:
        half = 0.5 * (maxs - mins) + Vector((pad, pad, pad))
        half[depth_axis] = max(half[depth_axis], depth_half)

    e = bpy.data.objects.new(name, None)
    e.empty_display_type = 'CUBE'
    e.empty_display_size = 0.5
    scale = Vector((half.x / 0.5, half.y / 0.5, half.z / 0.5))
    col.objects.link(e)
    e.parent = parent
    # Single-matrix assignment per interaction-highlights.md HARD rule
    e.matrix_world = Matrix.Translation(ctr) @ Matrix.Diagonal((scale.x, scale.y, scale.z, 1.0))

    # Wire BOTH custom property AND highlight_objects list (interaction-highlights.md HARD rule!)
    e["highlight"] = target_ob.name
    h = e.seut.highlight_objects.add()
    h.obj = target_ob

    # Verify numerical coverage
    for ax, ax_name in enumerate(("X", "Y", "Z")):
        em_lo = ctr[ax] - half[ax]
        em_hi = ctr[ax] + half[ax]
        if mins[ax] < em_lo - 1e-4 or maxs[ax] > em_hi + 1e-4:
            print(f"WARN detector {name} {ax_name}: mesh [{mins[ax]:.3f},{maxs[ax]:.3f}] outside empty [{em_lo:.3f},{em_hi:.3f}]")
    return e


def run_split():
    bpy.ops.wm.open_mainfile(filepath=FREEZE_PATH)
    d = C.get_dims()
    sc_main = bpy.data.scenes["GVK_AvengerTurret"]
    main_col = _configure_seut_scene(sc_main, "GVK_AvengerTurret", scene_type='mainScene', bbox=(3, 3, 3))

    # 1. Apply all modifiers cleanly BEFORE splitting
    _apply_all_modifiers(sc_main, main_col)
    # 1b. Faces pressed flat against a solid of their own part (owner, 2026-12-01), read on the final surface.
    cut = CF.cull([o for o in TB.model_solids(main_col) if o.get("part") not in ("Marker", "Barrels_R")])
    print("CULL contact faces", sum(v[0] for v in cut.values()), "tris", sum(v[1] for v in cut.values()), cut)

    # Remove Marker empties and Barrels_R (since Barrels_L and Barrels_R share ONE symmetric _Barrel scene!)
    for ob in list(main_col.objects):
        if ob.get("part") in ("Marker", "Barrels_R") or ob.name.startswith("MKR_"):
            me = ob.data if ob.type == 'MESH' else None
            bpy.data.objects.remove(ob, do_unlink=True)
            if me and me.users == 0:
                bpy.data.meshes.remove(me)

    # 2. Define the 6 subpart scenes. Each subpart's origin is its pivot, in freeze (world) coordinates.
    zp = d["z_pivot"]               # +0.30
    zg = d["gun_z"]                 # +0.36: barrel axis, above the trunnion axis
    z_plinth = d["z_plinth_top"]    # -1.25
    gx = d["gun_x"]                 # L at +x, R at -x
    y_bstart = d["barrel_y_start"]
    y_piv = d["mantlet_pivot_y"]    # toe-in axis through the well floor centre

    pivots = {
        "AvengerAzimuth":    Vector((0.0, 0.0, z_plinth)),
        "AvengerElevCenter": Vector((0.0, 0.0, zp)),
        "AvengerMantletL":   Vector(( gx, y_piv, zg)),
        "AvengerMantletR":   Vector((-gx, y_piv, zg)),
        "Barrels_L":         Vector(( gx, y_bstart, zg)),
        "Barrels_R":         Vector((-gx, y_bstart, zg)),
        "AvengerSight":      Vector((0.0, EQ.SIGHT_AXIS[0], EQ.SIGHT_AXIS[1])),   # tilt axis of the sight head
    }
    subpart_specs = [
        ("GVK_AvengerTurret_Azimuth",    "AvengerAzimuth",    pivots["AvengerAzimuth"],    "Az_Coin"),
        ("GVK_AvengerTurret_ElevCenter", "AvengerElevCenter", pivots["AvengerElevCenter"], "ElC_CrossTrunnion"),
        ("GVK_AvengerTurret_MantletL",   "AvengerMantletL",   pivots["AvengerMantletL"],   "ElL_Mantlet"),
        ("GVK_AvengerTurret_MantletR",   "AvengerMantletR",   pivots["AvengerMantletR"],   "ElR_Mantlet"),
        ("GVK_AvengerTurret_Barrel",     "Barrels_L",         pivots["Barrels_L"],         "SpL_Sp_Barrels"),
        ("GVK_AvengerTurret_Sight",      "AvengerSight",      pivots["AvengerSight"],      "Sgt_Drum"),
    ]

    rot180 = Matrix.Rotation(math.pi, 4, 'Z')

    def local(world, parent_part):
        """A freeze-space point in the parent subpart's space (its content is turned 180 deg about Z)."""
        return tuple(rot180 @ (Vector(world) - pivots[parent_part]))

    sub_scenes = {}
    sub_mains = {}
    sub_roots = {}

    for sname, part_tag, piv, root_name in subpart_specs:
        sc = bpy.data.scenes.new(sname)
        mcol = _configure_seut_scene(sc, sname, scene_type='subpart')
        sub_scenes[sname] = sc
        sub_mains[sname] = mcol

        M_sub = rot180 @ Matrix.Translation(-piv)
        moved = []
        for ob in list(main_col.objects):
            if ob.get("part") != part_tag:
                continue
            main_col.objects.unlink(ob)
            mcol.objects.link(ob)
            # Bake M_sub into mesh vertices so origin sits cleanly at (0,0,0) with identity matrix!
            ob.parent = None
            ob.data.transform(M_sub @ ob.matrix_world)
            ob.matrix_world = Matrix.Identity(4)
            moved.append(ob)

        # Rename Barrel objects cleanly (shared L/R scene)
        if sname == "GVK_AvengerTurret_Barrel":
            for ob in moved:
                if ob.name.startswith("SpL_Sp_"):
                    ob.name = "Barrels_" + ob.name[len("SpL_Sp_"):]
                elif ob.name.startswith("SpL_"):
                    ob.name = "Barrels_" + ob.name[len("SpL_"):]
            root_name = "Barrels_Barrels"

        root_ob = bpy.data.objects.get(root_name) or (moved[0] if moved else None)
        sub_roots[sname] = root_ob
        for ob in moved:
            if ob is not root_ob:
                ob.parent = root_ob
        print(f"SPLIT {sname}: {len(moved)} meshes, root={root_ob.name if root_ob else None}")

    # 3. Parent all remaining Base objects under Base_PlinthBody in Main scene
    base_root = bpy.data.objects["Base_PlinthBody"]
    base_objs = list(main_col.objects)
    for ob in base_objs:
        if ob is not base_root:
            ob.parent = base_root

    # 4. Wire exact Subpart Empties & Muzzle/Scope Dummies (matching GVK_AvengerTest*.mwm byte-for-byte!)
    # Main -> subpart_AvengerAzimuth (rot 180 deg Z so +Y-forward subparts face -Y Main front!)
    _make_subpart_empty(
        "subpart_AvengerAzimuth",
        (0.0, 0.0, z_plinth), (0.0, 0.0, math.pi),
        base_root, main_col, sub_scenes["GVK_AvengerTurret_Azimuth"]
    )

    # Azimuth -> ElevCenter (unrotated in subpart space)
    _make_subpart_empty(
        "subpart_AvengerElevCenter", local(pivots["AvengerElevCenter"], "AvengerAzimuth"), (0.0, 0.0, 0.0),
        sub_roots["GVK_AvengerTurret_Azimuth"], sub_mains["GVK_AvengerTurret_Azimuth"],
        sub_scenes["GVK_AvengerTurret_ElevCenter"]
    )
    # Azimuth -> Sight (the aim weapon's elevation part; the guns follow its target), muzzle_sight / scope_sight at the lens
    _make_subpart_empty(
        "subpart_AvengerSight", local(pivots["AvengerSight"], "AvengerAzimuth"), (0.0, 0.0, 0.0),
        sub_roots["GVK_AvengerTurret_Azimuth"], sub_mains["GVK_AvengerTurret_Azimuth"],
        sub_scenes["GVK_AvengerTurret_Sight"]
    )
    ys, zs = EQ.SIGHT_AXIS
    _make_dummy_empty("muzzle_sight", local((0.0, ys - 0.27, zs), "AvengerSight"),
                      sub_roots["GVK_AvengerTurret_Sight"], sub_mains["GVK_AvengerTurret_Sight"])
    _make_dummy_empty("scope_sight", local((0.0, ys - 0.36, zs), "AvengerSight"),
                      sub_roots["GVK_AvengerTurret_Sight"], sub_mains["GVK_AvengerTurret_Sight"])

    # ElevCenter -> MantletL / R, at the toe-in pivots
    for side in ("L", "R"):
        part = "AvengerMantlet" + side
        _make_subpart_empty(
            "subpart_" + part, local(pivots[part], "AvengerElevCenter"), (0.0, 0.0, 0.0),
            sub_roots["GVK_AvengerTurret_ElevCenter"], sub_mains["GVK_AvengerTurret_ElevCenter"],
            sub_scenes["GVK_AvengerTurret_Mantlet" + side]
        )

    # ElevCenter -> muzzle_center, scope_center (+Y forward in subpart space!), level with the bottom barrel, which
    # fires (owner, 2026-11-29: keeps the line of fire near the trunnion axis now the gun sits higher).
    ym = d["barrel_y_muzzle"]
    zm = zg - d["barrel_pitch_r"]
    _make_dummy_empty("muzzle_center", local((0.0, ym, zm), "AvengerElevCenter"),
                      sub_roots["GVK_AvengerTurret_ElevCenter"], sub_mains["GVK_AvengerTurret_ElevCenter"])
    _make_dummy_empty("scope_center", local((0.0, ym - 0.16, zm), "AvengerElevCenter"),
                      sub_roots["GVK_AvengerTurret_ElevCenter"], sub_mains["GVK_AvengerTurret_ElevCenter"])

    # MantletL / R -> subpart_Barrels_L / R (shared _Barrel scene), muzzle_missile_1 / 2, scope_L / R
    for side, sx, n in (("L", 1, 1), ("R", -1, 2)):
        part = "AvengerMantlet" + side
        scn = "GVK_AvengerTurret_Mantlet" + side
        _make_subpart_empty(
            "subpart_Barrels_" + side, local(pivots["Barrels_" + side], part), (0.0, 0.0, 0.0),
            sub_roots[scn], sub_mains[scn], sub_scenes["GVK_AvengerTurret_Barrel"]
        )
        _make_dummy_empty(f"muzzle_missile_{n}", local((sx * gx, ym, zm), part), sub_roots[scn], sub_mains[scn])
        _make_dummy_empty(f"scope_{side}", local((sx * gx, ym - 0.16, zm), part), sub_roots[scn], sub_mains[scn])

    # 5. Wire 5 Conveyor Detectors + 4 Terminal Keypad Detectors in Main scene (with _section_N highlight names!)
    port_defs = [
        ("Pl_Port_L", "Pl_Port_L_section_1", "detector_conveyor_1", 0, Vector(( 3.60,  0.00, -2.50)), (0.40, 1.44, 1.44)),
        ("Pl_Port_R", "Pl_Port_R_section_2", "detector_conveyor_2", 0, Vector((-3.60,  0.00, -2.50)), (0.40, 1.44, 1.44)),
        ("Pl_Port_B", "Pl_Port_B_section_3", "detector_conveyor_3", 1, Vector(( 0.00,  3.60, -2.50)), (1.44, 0.40, 1.44)),
        ("Pl_Port_F", "Pl_Port_F_section_4", "detector_conveyor_4", 1, Vector(( 0.00, -3.60, -2.50)), (1.44, 0.40, 1.44)),
        ("Pl_Port_D", "Pl_Port_D_section_5", "detector_conveyor_5", 2, Vector(( 0.00,  0.00, -3.60)), (1.44, 1.44, 0.40)),
    ]
    for old_n, new_n, det_n, d_ax, ctr, sz in port_defs:
        ob = bpy.data.objects[old_n]
        ob.name = new_n
        _add_highlight_detector(det_n, ob, base_root, main_col, depth_axis=d_ax, center_override=ctr, size_override=sz)

    kp_defs = [
        ("Pl_Keypad_F", "Pl_Keypad_F_section_1", "detector_terminal_1", 1),
        ("Pl_Keypad_B", "Pl_Keypad_B_section_2", "detector_terminal_2", 1),
        ("Pl_Keypad_L", "Pl_Keypad_L_section_3", "detector_terminal_3", 0),
        ("Pl_Keypad_R", "Pl_Keypad_R_section_4", "detector_terminal_4", 0),
    ]
    for old_n, new_n, det_n, d_ax in kp_defs:
        ob = bpy.data.objects[old_n]
        ob.name = new_n
        _add_highlight_detector(det_n, ob, base_root, main_col, pad=0.035, depth_axis=d_ax, depth_half=0.08)

    # 6. Run decal_snap.py in EVERY scene with decals (with that scene active!)
    ns = {}
    exec(open(DECAL_SNAP_PATH, encoding="utf-8").read(), ns)
    snap_fn = ns["snap"]

    for sname, sc, mcol in [
        ("GVK_AvengerTurret", sc_main, main_col),
        ("GVK_AvengerTurret_Azimuth", sub_scenes["GVK_AvengerTurret_Azimuth"], sub_mains["GVK_AvengerTurret_Azimuth"]),
        ("GVK_AvengerTurret_ElevCenter", sub_scenes["GVK_AvengerTurret_ElevCenter"], sub_mains["GVK_AvengerTurret_ElevCenter"]),
        ("GVK_AvengerTurret_MantletL", sub_scenes["GVK_AvengerTurret_MantletL"], sub_mains["GVK_AvengerTurret_MantletL"]),
        ("GVK_AvengerTurret_MantletR", sub_scenes["GVK_AvengerTurret_MantletR"], sub_mains["GVK_AvengerTurret_MantletR"]),
        ("GVK_AvengerTurret_Barrel", sub_scenes["GVK_AvengerTurret_Barrel"], sub_mains["GVK_AvengerTurret_Barrel"]),
        ("GVK_AvengerTurret_Sight", sub_scenes["GVK_AvengerTurret_Sight"], sub_mains["GVK_AvengerTurret_Sight"]),
    ]:
        with _ov(sc):
            bpy.context.view_layer.update()
            # Again while any are left: the heavy mount's seams over the bottom deck's edges round on a coarser
            # grid at z -3.75 than in its own file, and clear only when a second snap starts from the first's result.
            rep = snap_fn(mcol)
            for _ in range(2):
                if not any(v[1] for v in rep.values()):
                    break
                again = snap_fn(mcol)
                rep = {k: (rep[k][0], again[k][1], again[k][2]) for k in rep}
        print(f"DECAL_SNAP {sname}:", rep)

    # Return active window to Main scene and save
    win = bpy.context.window or (bpy.context.window_manager.windows[0] if bpy.context.window_manager.windows else None)
    if win:
        win.scene = sc_main
    bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND)
    print("SPLIT_AND_SNAP_COMPLETE:", OUT_BLEND)


if __name__ == "__main__":
    run_split()
