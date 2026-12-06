"""Master Stage 3 + Stage 4 Modular Builder for Artemis Fixed Railgun (GVK_ArtemisRailgun).

Rebuilds the entire refined model cleanly from individual per-part builders (pipeline.md rules 1-3):
  - build_kitbash.py        (Stage 3: slimmed vanilla bottom conveyor port + side terminal keypad + detectors)
  - build_pedestal.py       (Stage 4A: Cell 3 circular base, port surround, clamp lugs, rear gussets, conduits)
  - build_receiver.py       (Stage 4B: round white barrel body, top/bottom chamfers, keypad niche, hubs, optics)
  - build_breech_and_prongs (Stage 4C: coaxial cylindrical breech, perforated coupler, lowered rear capacitor boxes)
  - build_barrel.py         (Stage 4D: 3-blade railgun barrel, flank inlays, coil clamps, Emissive3 rails)

Run headless via:
    blender.exe -b --python Source/ArtemisRailgun/builders/build_all.py
"""
import math
import os
import sys
import bpy

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
if THIS_DIR not in sys.path:
    sys.path.insert(0, THIS_DIR)

from common import (
    BLEND_PATH, SUBTYPE_ID, get_dims,
    ensure_seut_scene, seut_col, link_vanilla_materials, clear_collection_objects,
)
from build_kitbash import build_kitbash
from build_pedestal import build_pedestal
from build_receiver import build_receiver
from build_breech_and_prongs import build_breech, build_rear_prongs
from build_barrel import build_barrel
from build_decals import build_decals

NEEDED_MATS = [
    "PaintedMetal_Colorable",
    "PaintedMetal_Darker",
    "PaintedMetal_VeryDark",
    "BlackMetal",
    "Chrome",
    "ExhaustPipe",
    "Metal_Dull",
    "Metal_Shiny",
    "GlassOutside",
    "PaintedMetal_Yellow",
    "Conveyor",
    "Terminal",
    "ButtonsAtlas_Darker",
    "Decals",
    "Emissive",
    "Emissive3",
]


def build_all():
    sc = ensure_seut_scene(SUBTYPE_ID)
    main_col = seut_col(sc, 'main')
    link_vanilla_materials(NEEDED_MATS)
    clear_collection_objects(main_col)

    d = get_dims()
    # One unparented root empty in Main (E031 rule)
    root = bpy.data.objects.new(SUBTYPE_ID, None)
    root.empty_display_type = 'PLAIN_AXES'
    root.empty_display_size = 0.5
    main_col.objects.link(root)

    # Stage 3: Kitbash real vanilla bottom conveyor port (slimmed interior) & side terminal keypad + detectors
    build_kitbash(sc, main_col, root, d)

    # Stage 4: Detailed hard-surface part builders
    build_pedestal(main_col, root, d)
    build_receiver(sc, main_col, root, d)
    build_breech(main_col, root, d)
    build_rear_prongs(sc, main_col, root, d)
    build_barrel(main_col, root, d)

    # Stage 7: Vanilla DECAL_CUTOUT surface details + ray-cast gap/obstruction check
    build_decals(sc, main_col, root, d)

    # Muzzle dummy (local +Y pointing world -Y forward! Checked against WeaponCore & vanilla)
    muzzle = bpy.data.objects.new("muzzle_projectile_1", None)
    muzzle.empty_display_type = 'ARROWS'
    muzzle.empty_display_size = 0.4
    muzzle.location = (0.0, -5.95, d["z_bore"])
    muzzle.rotation_euler = (0.0, 0.0, math.pi)
    muzzle.parent = root
    main_col.objects.link(muzzle)

    # Purge any stray orphan data from kitbash append
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=False, do_recursive=True)

    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
    # Print clean summary + triangle count
    dg = sc.view_layers[0].depsgraph
    dg.update()
    total_tris = 0
    for o in main_col.objects:
        if o.type == 'MESH':
            ev = o.evaluated_get(dg)
            me = ev.to_mesh()
            tris = sum(len(p.vertices) - 2 for p in me.polygons)
            total_tris += tris
            ev.to_mesh_clear()
    print(f"Saved Stage 3+4 refined build to {BLEND_PATH} ({len(main_col.objects)} objects, {total_tris:,} evaluated tris)")


if __name__ == "__main__":
    build_all()
