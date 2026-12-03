"""Side bracket vents stand 3.8 mm off their brackets (owner, 2026-11-29), not Keen's 5.3 mm. They are vanilla's
Atlas3_Darker vents, moved whole from the platform by build_sides_optionA with Keen's offset. Out at |x| or |y| =
3.75 the game stores positions on a 2.9 mm grid, so from 5.3 mm the decal snap could only leave them at the nearest
grid point, 6.7 mm, where they read as floating. Run after install_sides.install() and before the decal snap.
Rerunnable: a vent already within LIMIT is left alone.

    exec(open(r"<this file>").read()); lower()
"""
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

SUB = "GVK_HeavyTurretMount_3x3x1"
OBJ = "Decals_Atlas3_Darker"
TARGET, LIMIT = 0.0038, 0.0045
SIDE = 3.7                   # side faces: |x| or |y| beyond this, facing out along that axis


def _opaque_bvh():
    V, T = [], []
    for o in list(bpy.data.collections["Main (%s)" % SUB].all_objects):
        if o.type != "MESH" or o.name.startswith("Decals_"):
            continue
        M = o.matrix_world
        b = len(V)
        V += [M @ v.co for v in o.data.vertices]
        T += [[b + i for i in p.vertices] for p in o.data.polygons]
    return BVHTree.FromPolygons(V, T)


def lower():
    """Move every side vent face more than LIMIT off its surface to TARGET. Returns the number of faces moved."""
    ob = bpy.data.objects[OBJ]
    me = ob.data
    M = ob.matrix_world
    Mi = M.inverted()
    N = Mi.transposed().to_3x3()
    bvh = _opaque_bvh()
    shift = {}
    for p in me.polygons:
        c = M @ p.center
        n = (N @ p.normal).normalized()
        k = 0 if abs(n.x) > 0.99 else 1 if abs(n.y) > 0.99 else None
        if k is None or abs(c[k]) < SIDE:
            continue
        h = bvh.ray_cast(c + n * 0.02, -n, 0.05)
        if h[0] is None or h[3] - 0.02 <= LIMIT:
            continue
        for i in p.vertices:
            shift[i] = -n * (h[3] - 0.02 - TARGET)
    for i, d in shift.items():
        me.vertices[i].co = Mi @ (M @ me.vertices[i].co + d)
    me.update()
    return len({p.index for p in me.polygons if all(i in shift for i in p.vertices)})
