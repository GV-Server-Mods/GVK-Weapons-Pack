"""Elevation sweep: which azimuth or base meshes the pitching gun cuts into, angle by angle.

    blender.exe -b ApolloTurret.blend --python sweep_check.py -- [--min -20] [--max 50] [--step 2.5]

Pairs that already touch at 0 degrees (trunnion axles in their housings) are listed once and skipped.
Prints SWEEP lines: angle, then the new (elevation object, other object) pairs that overlap.
"""
import math
import sys
import bpy
from mathutils import Matrix
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []


def opt(name, default):
    return float(argv[argv.index(name) + 1]) if name in argv else default


lo, hi, step = opt("--min", -20.0), opt("--max", 50.0), opt("--step", 2.5)
el = bpy.data.objects["subpart_ApolloElevation"]
dg = bpy.context.evaluated_depsgraph_get()


def tree(o, extra=Matrix.Identity(4)):
    ev = o.evaluated_get(dg)
    me = ev.to_mesh()
    mw = extra @ o.matrix_world
    verts = [mw @ v.co for v in me.vertices]
    polys = [tuple(p.vertices) for p in me.polygons]
    ev.to_mesh_clear()
    return BVHTree.FromPolygons(verts, polys, epsilon=0.0)


def under(o, root):
    while o is not None:
        if o is root:
            return True
        o = o.parent
    return False


meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
gun = [o for o in meshes if under(o, el)]
rest = [o for o in meshes if not under(o, el)]
rest_trees = {o.name: tree(o) for o in rest}
pivot = el.matrix_world.translation.copy()


def overlaps(deg):
    rot = Matrix.Translation(pivot) @ Matrix.Rotation(math.radians(-deg), 4, 'X') @ Matrix.Translation(-pivot)
    found = set()
    for g in gun:
        t = tree(g, rot)
        for n, rt in rest_trees.items():
            if t.overlap(rt):
                found.add((g.name, n))
    return found


base = overlaps(0.0)
print("SWEEP baseline (touching at 0, skipped): %s" % sorted(base))
a = lo
while a <= hi + 1e-6:
    new = sorted(overlaps(a) - base)
    print("SWEEP %+6.1f %s" % (a, new if new else "clear"))
    a += step
