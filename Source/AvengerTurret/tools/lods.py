"""LODs for the frozen Avenger (stage 10; an editor): the Thor turret's method, ThorTurret/tools/lods.py,
run with the Avenger's levels. Per scene and level, one mesh <scene>_LODn in the scene's LODn collection:

- decals kept by material and size per level; panel lines and weld beads (Paneling, Atlas4) only in LOD1
- pieces (faces joined by position) under the level's `part` size left out, lamps (Emissive) kept at every level
- shells collapse-decimated to `ratio`, every vertex under a kept decal locked; coarse parts and parts under
  `floor` triangles kept whole
- decimated corners take the full part's shading under them (sampler)

    blender -b AvengerTurret.blend --python tools/lods.py [-- <scene> ...]

Running it again replaces the LOD meshes of the named scenes, or of all. Switch distances 30 / 90 / 220 m: LOD1 (bevels, bolts, small parts) near
vanilla's 20 m, the later ones pushed out for a block three cells wide (se-dev-blender block-scenes.md, LODs).
"""
import os
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
HUR = os.path.join(os.path.dirname(os.path.dirname(HERE)), "ThorTurret", "tools", "lods.py")
LINES = ("Paneling", "Atlas4")
LEVELS = {
    1: dict(dist=30, ratio=0.5, floor=150, part=0.04, decal=0.05, drop=()),
    2: dict(dist=90, ratio=0.2, floor=60, part=0.12, decal=0.25, drop=LINES + ("TextAtlas", "ButtonsAtlas")),
    3: dict(dist=220, ratio=0.06, floor=24, part=0.4, decal=None, drop=()),
}
# Kitbashed vanilla parts whose thin frames or seam-split meshes break at the level's own ratio (Thor, 2026-11).
RATIO = {"Pl_Port_": {2: 0.6, 3: 0.3}, "Pl_PortFrame_": {2: 0.5, 3: 0.25}, "Base_PlinthBody": {2: 0.5, 3: 0.3}}


def load():
    src = open(HUR, encoding="utf-8").read()
    patched = src.replace("sc = bpy.context.window.scene", "sc = bpy.context.scene")   # background Blender
    assert patched != src, "ThorTurret/tools/lods.py changed: the decimate scene line was not found"
    L = {"__name__": "lods_hurricane"}
    exec(patched, L)
    L["LEVELS"], L["RATIO"], L["DECK"] = LEVELS, RATIO, "Base_PlinthBody"
    return L


def scenes():
    return [sc.name for sc in bpy.data.scenes
            if any(c.seut.scene is sc and c.name.startswith("Main (") for c in bpy.data.collections)]


if __name__ == "__main__":
    L = load()
    named = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    rep = L["build_all"](levels=(1, 2, 3), scenes=named or scenes())
    for (s, n), r in rep.items():
        print("LOD %-30s %d %s" % (s, n, {k: r[k] for k in sorted(r)}))
    for n in (1, 2, 3):
        print("LOD_TOTAL %d main %d lod %d" % (n, sum(r["main_tris"] for (s, k), r in rep.items() if k == n),
                                               sum(r["tris"] for (s, k), r in rep.items() if k == n)))
    bpy.ops.wm.save_mainfile()
    print("SAVED", bpy.data.filepath)
