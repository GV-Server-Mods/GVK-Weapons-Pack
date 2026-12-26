"""LODs for the Sentinel turret (an editor): the Thor turret's method, ThorTurret/tools/lods.py, at the
Avenger's levels. Per scene and level, one mesh <scene>_LODn in the scene's LODn collection:

- decals kept by material and size per level; panel lines and weld beads (Paneling, Atlas4) only in LOD1
- pieces (faces joined by position) under the level's `part` size left out, lamps (Emissive) kept at every level
- shells collapse-decimated to `ratio`, every vertex under a kept decal locked; coarse parts and parts under
  `floor` triangles kept whole
- decimated corners take the full part's shading under them (sampler)

    blender -b SentinelTurret.blend --python tools/lods.py

Running it again replaces the LOD meshes. Switch distances 30 / 90 / 220 m, as the Avenger's (se-dev-blender
block-scenes.md, LODs). Switch scores (se-dev-blender scripts/lod_switch.py), 2026-12-02: every switch 1.1% of the
model's pixels or less on average, but the barrel's LOD3 at 3.9% of its 20 pixels. Replaced the 2026-11-27 LODs (25 / 60 m, no LOD3), whose LOD1 radome was faceted with
scrambled shading (owner, 2026-12-02: "looks like broken trash").
"""
import os

import bpy

HERE = os.path.dirname(os.path.abspath(__file__))
HUR = os.path.join(os.path.dirname(os.path.dirname(HERE)), "ThorTurret", "tools", "lods.py")
SCENES = ("GVK_SentinelTurret", "GVK_SentinelTurret_Az", "GVK_SentinelTurret_El", "GVK_SentinelTurret_Barrel")
LINES = ("Paneling", "Atlas4")
LEVELS = {
    1: dict(dist=30, ratio=0.5, floor=150, part=0.04, decal=0.05, drop=()),
    2: dict(dist=90, ratio=0.2, floor=60, part=0.12, decal=0.25, drop=LINES + ("TextAtlas", "ButtonsAtlas")),
    # The Avenger's 0.06 / 0.4 m changed up to 8.9% of the El's pixels at 220 m; 0.12 / 0.25 m keeps every part
    # under 3% (the barrel's worst view, 3 of 23 pixels, aside).
    3: dict(dist=220, ratio=0.12, floor=32, part=0.25, decal=None, drop=()),
}
# Parts that break at the level's own ratio: the kitbashed port's thin frame (Thor, 2026-11); the slew gear is a plain
# 32-sided rim (64 triangles) that would collapse out of round, so it stays whole.
RATIO = {"Base_ConveyorPort_": {2: 0.6, 3: 0.3}, "Base_SlewGear": {2: 1.0, 3: 1.0}}


def load():
    src = open(HUR, encoding="utf-8").read()
    patched = src.replace("sc = bpy.context.window.scene", "sc = bpy.context.scene")   # background Blender
    assert patched != src, "ThorTurret/tools/lods.py changed: the decimate scene line was not found"
    L = {"__name__": "lods_hurricane"}
    exec(patched, L)
    L["LEVELS"], L["RATIO"] = LEVELS, RATIO
    return L


if __name__ == "__main__":
    L = load()
    rep = L["build_all"](levels=(1, 2, 3), scenes=SCENES)
    for (s, n), r in rep.items():
        print("LOD %-26s %d %s" % (s, n, {k: r[k] for k in sorted(r)}))
    for n in (1, 2, 3):
        print("LOD_TOTAL %d main %d lod %d" % (n, sum(r["main_tris"] for (s, k), r in rep.items() if k == n),
                                               sum(r["tris"] for (s, k), r in rep.items() if k == n)))
    bpy.ops.wm.save_mainfile()
    print("SAVED", bpy.data.filepath)
