"""Build the Anubis railgun turret (GVK_AnubisTurret) stage 1 model from scratch.

Retired at the freeze (h97, 2026-12-19): the model's source is now AnubisTurret_before_freeze.blend in the
reference folder, edited by hand. Kept for the record; a run rebuilds h97.

    blender.exe -b --factory-startup --addons space_engineers --python Source/AnubisTurret/builders/build_all.py

One scene; the parts a WeaponCore turret needs are parent chains under marker empties that become the subpart
empties at the stage 2 split:
    GVK_AnubisTurret (fixed base)
      subpart_AnubisAzimuth   at the turning plate, on the azimuth axis (0, 2.50, GEAR_TOP)
        subpart_AnubisElevation  at the trunnion axis (0, 2.50, Z_BORE); muzzle_projectile_1 under it
Saves BLEND_PATH (outside git).
"""
import math
import os
import sys
import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (BASE_TOP, BLEND_PATH, CONE_BOTTOM, FOOT_RING_SINK, SUBTYPE_ID, AXIS_Y, GEAR_TOP, PEDESTAL, PIVOT,
                    ARTEMIS_GUN, RISER, VERSION, Z_BORE, Z_BOTTOM, link_vanilla_materials)
from import_gun import import_gun, match_hosts
from build_base import build_base
from build_azimuth import CONE_TOP, build_azimuth
from build_plate import SUNK
from cone_clamps import build_cone_clamps
from cull import Cap, cull_buried, drop_caps
from decals import MATERIALS as DECAL_MATERIALS
from drape import drape
from grooves import tidy_classic_seams
from joins import clip_under_tips
from overlays import cut_under_covers

MATS = ["PaintedMetal_Colorable", "PaintedMetal_Darker", "PaintedMetal_VeryDark", "Metal_Dull", "BlackMetal",
        "PlasticWhite", "Rubber", "Terminal"] + DECAL_MATERIALS


def seut_scene():
    sc = bpy.context.scene
    sc.name = "tmp_anubis"
    if hasattr(sc, "seut"):
        s = sc.seut
        s.sceneType = 'mainScene'
        s.subtypeId = SUBTYPE_ID
        s.gridScale = 'large'
        s.bBox_X, s.bBox_Y, s.bBox_Z = 3, 5, 2
        sc = bpy.data.scenes[SUBTYPE_ID]
        with bpy.context.temp_override(scene=sc, view_layer=sc.view_layers[0]):
            bpy.ops.scene.recreate_collections()
        main = next(c for c in bpy.data.collections if c.seut.scene is sc and c.seut.col_type == 'main')
    else:
        sc.name = SUBTYPE_ID
        main = bpy.data.collections.new("Main (%s)" % SUBTYPE_ID)
        sc.collection.children.link(main)
    return sc, main


def empty(name, col, loc, parent=None, kind='PLAIN_AXES', size=0.5, rot=(0, 0, 0)):
    e = bpy.data.objects.new(name, None)
    e.empty_display_type, e.empty_display_size = kind, size
    col.objects.link(e)
    if parent is not None:
        e.parent = parent
    e.location, e.rotation_euler = loc, rot
    return e


def covered_caps() -> list[Cap]:
    """Version B's flat ends that no turn or view shows: the toothed ring's foot on the sunk floor and its top inside
    the cone's foot band, and the cone's top under the turning plate (the owner, before the lock: trim the faces
    that lie flat against another part, h91)."""
    return [Cap("Base_BullGear", BASE_TOP - SUNK, up=False),
            Cap("Base_BullGear", CONE_BOTTOM + FOOT_RING_SINK, up=True),
            Cap("Az_Cone", CONE_TOP, up=True)]


def build_all():
    bpy.ops.wm.read_homefile(use_empty=True)
    sc, main = seut_scene()
    link_vanilla_materials(MATS)
    root = empty(SUBTYPE_ID, main, (0, 0, 0))
    az = empty("subpart_AnubisAzimuth", main, (0, AXIS_Y, GEAR_TOP), root, 'SINGLE_ARROW', 1.0)
    el = empty("subpart_AnubisElevation", main, (0, 0, Z_BORE - GEAR_TOP), az, 'ARROWS', 0.8)
    bpy.context.view_layer.update()

    import_gun(main, root, az, el)
    build_base(main, root)
    build_azimuth(main, az, el)
    if VERSION == "B":
        build_cone_clamps(main, az)
    m = empty("muzzle_projectile_1", main, (0, -5.95 - AXIS_Y, 0), el, 'ARROWS', 0.4, (0, 0, math.pi))
    meshes = [o for o in main.objects if o.type == 'MESH' and not o.hide_render]
    decals = [o for o in meshes if o.name.startswith("Decals_")]
    print("ANUBIS draped %s" % drape(decals, [o for o in meshes if o not in decals]))
    print("ANUBIS line tips %s" % clip_under_tips(decals))
    print("ANUBIS classic seams %s" % tidy_classic_seams(decals))
    print("ANUBIS lines cut under decals %s" % cut_under_covers(decals))
    cut = {} if ARTEMIS_GUN else cull_buried(main)
    print("ANUBIS buried tris cut %d %s" % (sum(cut.values()), cut))
    if VERSION == "B" and not ARTEMIS_GUN:
        print("ANUBIS covered caps cut %s" % drop_caps(covered_caps()))
    solids = [o for o in main.objects if o.type == 'MESH' and not o.hide_render and not o.name.startswith("Decals_")]
    decals = [o for o in main.objects if o.type == 'MESH' and o.name.startswith("Decals_")]
    print("ANUBIS gun decals on their host's variant %s" % match_hosts(decals, solids))

    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=False, do_recursive=True)
    os.makedirs(os.path.dirname(BLEND_PATH), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
    dg = bpy.context.evaluated_depsgraph_get()
    tris = {"base": 0, "az": 0, "el": 0}
    top = Z_BOTTOM
    for o in main.objects:
        if o.type != 'MESH':
            continue
        me = o.evaluated_get(dg).to_mesh()
        t = sum(len(p.vertices) - 2 for p in me.polygons)
        top = max([top] + [(o.matrix_world @ v.co).z for v in me.vertices])
        o.evaluated_get(dg).to_mesh_clear()
        p = o.parent
        tris["el" if p is el else "az" if p is az else "base"] += t
    print("ANUBIS saved %s version=%s pedestal=%s riser=%.2f pivot=%s height=%.2f tris=%s" % (
        BLEND_PATH, VERSION, PEDESTAL, RISER, PIVOT, top - Z_BOTTOM, tris))


if __name__ == "__main__":
    build_all()
