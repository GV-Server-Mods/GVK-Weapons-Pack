"""Export the Apollo's SEUT scenes with se-dev-blender's export_scenes.py, after two extra passes its decal snap needs
on this model: the zero-area faces the snap leaves are dropped, and a lifting snap pass runs on every collection that
holds decals (the look tests' exports, 2026-12-15 to 2026-12-19; the plain exporter stops on those faces).

    blender -b <file>.blend --python export_turret.py -- [scene ...] [--sbc none|update|new]

Arguments as export_scenes.py; run it in a fresh background Blender for every export.
"""
import importlib.abc
import importlib.machinery
import os
import runpy
import sys
from types import ModuleType

import bpy

SKILL_SCRIPTS = os.path.expandvars(r"%USERPROFILE%\.agents\skills\se-dev-blender\scripts")


def drop(prep: ModuleType, when: str) -> None:
    found = prep.drop_degenerate.scan()
    for name, (_, tiny, short, _) in found.items():
        prep.drop_degenerate.fix(bpy.data.meshes[name], tiny, short)
    print("EXPORT_TURRET degenerate %s: %s" % (when, {n: (len(t), s, z) for n, (_, t, s, z) in found.items()}))


def lift(prep: ModuleType, col: bpy.types.Collection) -> None:
    """One lifting snap pass on col with its scene shown, then its Main's decal faults set from what is left."""
    ns = prep._snap_ns()
    win = bpy.context.window_manager.windows[0]
    sc = col.seut.scene
    win.scene = sc
    sc.view_layers[0].update()
    with bpy.context.temp_override(window=win, scene=sc, view_layer=sc.view_layers[0]):
        rep = ns["snap"](col, passes=10, lift=True)
    print("EXPORT_TURRET lift pass on %s: %s" % (col.name, {k: v for k, v in rep.items() if any(v)}))
    if col.seut.col_type != "main":
        return
    left = sum(v[1] for v in rep.values())
    prep._LAST_MAIN_DECAL_FAULTS.pop(col.name, None)
    if left:
        prep._LAST_MAIN_DECAL_FAULTS[col.name] = "left=%d after the lifting pass" % left


def patch(prep: ModuleType) -> None:
    """prep.prepare, then the drop and lift passes."""
    skill_prepare = prep.prepare

    def prepare(log=print) -> dict:
        out = skill_prepare(log)
        drop(prep, "after the snap")
        for col in [c for c in bpy.data.collections if hasattr(c, "seut") and c.seut.col_type in ("main", "lod")
                    and any(o.type == "MESH" and o.get("is_decal") for o in c.all_objects)]:
            lift(prep, col)
        drop(prep, "after the lift")
        return out

    prep.prepare = prepare


class PatchPrep(importlib.abc.MetaPathFinder):
    """export_scenes.py drops any cached export_prep and imports it afresh, so the patch goes on at that import."""

    def find_spec(self, name, path, target=None):
        if name != "export_prep":
            return None
        spec = importlib.machinery.PathFinder.find_spec(name, [SKILL_SCRIPTS])
        run = spec.loader.exec_module

        def exec_module(module: ModuleType) -> None:
            run(module)
            patch(module)

        spec.loader.exec_module = exec_module
        return spec


sys.meta_path.insert(0, PatchPrep())
runpy.run_path(os.path.join(SKILL_SCRIPTS, "export_scenes.py"), run_name="__main__")
