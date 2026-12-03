"""The last build step before export: se-dev-seut decal_snap.py in every scene of the frozen AvengerTurret.blend.

Run it after every edit that moves geometry (z-fight fixes included), so no decal rounds into its surface in game.
Each scene is snapped with that scene active, on its own coordinates, and again while anything is left (the heavy
mount's seams over the bottom deck's edges clear only on a second run; split_subparts.py). Saves the file.

    blender -b AvengerTurret.blend --python tools/snap_decals.py
"""
import os

import bpy

SNAP = os.path.join(os.path.expanduser("~"), ".agents", "skills", "se-dev-seut", "scripts", "decal_snap.py")

if __name__ == "__main__":
    ns = {}
    exec(open(SNAP, encoding="utf-8").read(), ns)
    win = bpy.context.window_manager.windows[0]
    for sc in bpy.data.scenes:
        col = next((c for c in sc.collection.children_recursive if c.name.startswith("Main (")), None)
        if col is None:
            continue
        win.scene = sc
        sc.view_layers[0].update()
        with bpy.context.temp_override(window=win, scene=sc, view_layer=sc.view_layers[0]):
            rep = ns["snap"](col)
            for _ in range(2):
                if not any(v[1] for v in rep.values()):
                    break
                again = ns["snap"](col)
                rep = {k: (rep[k][0], again[k][1], again[k][2]) for k in rep}
        left = sum(v[1] for v in rep.values())
        design = {k: v[2] for k, v in rep.items() if v[2]}
        print("DECAL_SNAP %s objects %d fixed %d left %d design %s" % (
            sc.name, len(rep), sum(v[0] for v in rep.values()), left, design))
    bpy.ops.wm.save_mainfile()
    print("SAVED", bpy.data.filepath)
