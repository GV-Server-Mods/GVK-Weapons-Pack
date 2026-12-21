"""Winding check: every closed loose part of the Anubis's own meshes must have a positive signed volume.

    blender.exe -b AnubisTurret.blend --python check_winding.py -- [--all]

--all checks every mesh in the scene's Main collection but the decals (the Artemis, whose names carry no prefix).
Prints WINDING lines: one per inside-out part, then a summary. Open parts (flat lettering) are skipped.
"""
import sys

import bpy
import bmesh

PREFIXES = ("Base_", "Az_", "El_")
ALL = "--all" in sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else False


def wanted(ob: bpy.types.Object) -> bool:
    if ob.type != 'MESH':
        return False
    if ALL:
        main = bpy.data.collections["Main (%s)" % bpy.context.scene.seut.subtypeId]
        return ob.name in main.all_objects and not ob.name.startswith("Decals_")
    return ob.name.startswith(PREFIXES)


def islands(bm):
    seen = set()
    for start in bm.faces:
        if start.index in seen:
            continue
        stack, part = [start], []
        seen.add(start.index)
        while stack:
            f = stack.pop()
            part.append(f)
            for e in f.edges:
                for g in e.link_faces:
                    if g.index not in seen:
                        seen.add(g.index)
                        stack.append(g)
        yield part


def signed_volume(faces):
    total = 0.0
    for f in faces:
        v = [lp.vert.co for lp in f.loops]
        for i in range(1, len(v) - 1):
            total += v[0].dot(v[i].cross(v[i + 1])) / 6.0
    return total


depsgraph = bpy.context.evaluated_depsgraph_get()
bad = checked = 0
for ob in bpy.data.objects:
    if not wanted(ob):
        continue
    bm = bmesh.new()
    bm.from_object(ob, depsgraph)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.faces.index_update()
    for part in islands(bm):
        if any(len(e.link_faces) != 2 for f in part for e in f.edges):
            continue
        checked += 1
        vol = signed_volume(part)
        if vol < 0:
            bad += 1
            c = part[0].calc_center_median()
            print("WINDING inside out: %s near (%.2f, %.2f, %.2f) volume %.6f" % (ob.name, c.x, c.y, c.z, vol))
    bm.free()
print("WINDING checked %d closed parts, %d inside out" % (checked, bad))
