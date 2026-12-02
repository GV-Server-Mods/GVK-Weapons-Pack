"""Rebuild the coin, radome plate, azimuth body, elevation axle, gun pods, barrels, markers and upper
decals in the single-scene freeze file.

The plinth (Base_* objects from build_hybrid_plinth) stays as built. Run headless:
  blender -b AvengerTurret_before_freeze.blend --python tools/rebuild_upper.py
then tools/split_subparts.py to write the 8-scene AvengerTurret.blend.
"""
import os
import sys
import bpy

BUILDERS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "builders")
if BUILDERS_DIR not in sys.path:
    sys.path.insert(0, BUILDERS_DIR)
import common as C
import build_upper_turret as U
import build_azimuth_body as AB
import build_decals as D
import build_equipment as EQ
import build_pod_details as PD
import build_welds as WD
import build_markings as MK
import trim_bevels as TB

FREEZE_PATH = C.FREEZE_PATH


def run():
    if os.path.normcase(bpy.data.filepath) != os.path.normcase(FREEZE_PATH):
        bpy.ops.wm.open_mainfile(filepath=FREEZE_PATH)
    C.ensure_materials(U.MATS_NEEDED)
    sc, main = U.setup_scene("GVK_AvengerTurret")
    d = C.get_dims()
    before = {o.name for o in main.objects}
    U.build_coin_and_deck(main, d)
    U.build_radome_plate(main, d)
    chutes = AB.build_azimuth_body(main, d)
    print("EQUIPMENT power-box faces", EQ.build_equipment(main, d))
    U.build_elev_center(main, d)
    U.build_gimbals_pods_and_sentinel_mantlets(main, d)
    PD.build_pod_details(main, d)
    U.build_sentinel_barrels(main, d)
    U.build_markers(main, d)
    print("BEVELS trimmed", TB.trim_bevels(TB.model_solids(main)))   # after every solid, before decals and welds
    D.build_upper_decals(main, d)
    print("WELDS zone 1", WD.build_zone1_welds(main, d))
    print("WELDS pod drives", WD.build_pod_welds(main, d))
    MK.build_zone2_markings(main, d)                       # zone 1 has none (owner, 2026-11-30)
    after = {o.name for o in main.objects}
    print("REMOVED", sorted(before - after))
    print("ADDED", sorted(after - before))
    print("CHUTES (length, links, max y)", chutes)
    print("CLEARANCES", U.check_clearances(d))
    bpy.ops.wm.save_as_mainfile(filepath=FREEZE_PATH)
    print("SAVED", FREEZE_PATH)


run()
