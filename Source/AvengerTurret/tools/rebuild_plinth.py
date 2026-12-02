"""Rebuild the plinth (Base_Plinth*, Pl_Port_*, Pl_Keypad*, and the Base_Slew* race in its trench) in the single-scene freeze file from the finished
Heavy Turret Mount and the Hurricane plinth's ports. The upper turret stays as built. Run headless:
  blender -b AvengerTurret_before_freeze.blend --python tools/rebuild_plinth.py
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
import build_hybrid_plinth as P

FREEZE_PATH = C.FREEZE_PATH


def run():
    if os.path.normcase(bpy.data.filepath) != os.path.normcase(FREEZE_PATH):
        bpy.ops.wm.open_mainfile(filepath=FREEZE_PATH)
    C.ensure_materials(U.MATS_NEEDED)
    sc, main = U.setup_scene("GVK_AvengerTurret")
    d = C.get_dims()
    before = {o.name for o in main.objects}
    rep = P.build_hybrid_plinth(main, d)
    U.build_slew_race(main, d)       # it sits in the plinth's trench
    after = {o.name for o in main.objects}
    for k, v in rep.items():
        print("PLINTH", k, v)
    print("REMOVED", sorted(before - after))
    print("ADDED", sorted(after - before))
    bpy.ops.wm.save_as_mainfile(filepath=FREEZE_PATH)
    print("SAVED", FREEZE_PATH)


run()
