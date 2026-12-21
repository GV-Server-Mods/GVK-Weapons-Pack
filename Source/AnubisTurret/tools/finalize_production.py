"""Stage 2's model for the new Anubis (hub GVK-Settings#866): the frozen h97 build as the real block's three SEUT scenes,
with LODs, build stages, collision, dummies and highlights, ready to export into the mod.

    blender -b AnubisTurret_before_freeze.blend --python finalize_production.py -- <out>.blend [--subtype S] [--mod M]
    blender -b <out>.blend --python export_turret.py -- --sbc none

Defaults: subtype GVK_AnubisTurret, the model files' name (the blocks are KharakArsenal_AnubisTurret and its _NPC
copy, and the turret's future name is Anubis), and this repo's Content folder as the mod, so the export lands in
Content/Models/GVK_AnubisTurret. Steps: `build_stages.capture` reads the one-scene build in block space, then
`function_test.split_turret` makes the base, turning and pitching scenes with their dummies, detectors and collision,
`turret_lods.build` gives each scene LOD1 to LOD3, `build_stages.build` fills the base's BS1 to BS3 and
`turret_lods.build_stage_lods` gives each stage LOD1 to LOD3.
"""
import os
import sys

import bpy

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)
sys.path.insert(0, os.path.join(os.path.dirname(TOOLS), "builders"))
import build_stages  # noqa: E402
import function_test  # noqa: E402
import turret_lods  # noqa: E402
from common import link_vanilla_materials  # noqa: E402

SUBTYPE = "GVK_AnubisTurret"
CONTENT = os.path.abspath(os.path.join(TOOLS, "..", "..", "..", "Content"))


def main() -> None:
    argv = sys.argv[sys.argv.index("--") + 1:]
    subtype = argv.pop(argv.index("--subtype") + 1) if "--subtype" in argv else SUBTYPE
    argv = [a for a in argv if a != "--subtype"]
    mod = argv.pop(argv.index("--mod") + 1) if "--mod" in argv else CONTENT
    argv = [a for a in argv if a != "--mod"]
    out = os.path.abspath(argv[0])

    base = next(sc for sc in bpy.data.scenes if sc.seut.sceneType == 'mainScene')
    proxies = build_stages.capture(base)
    split = function_test.split_turret(subtype, mod, out)
    window = function_test.window()
    for scene in (split.elevation, split.azimuth, split.base):
        turret_lods.build(scene, window)
    link_vanilla_materials(["Construction"])
    window.scene = split.base
    build_stages.build(split.base, proxies, bpy.data.materials["Construction"], turret_lods.seut_col,
                       lambda ob, scene: turret_lods.shade(ob, scene, from_angle=False))
    turret_lods.build_stage_lods(split.base, build_stages.box_uv)
    bpy.ops.wm.save_as_mainfile(filepath=out)
    print("FINALIZE saved %s" % out)


main()
