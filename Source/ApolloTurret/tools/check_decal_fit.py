"""Decal fit: does every decal corner sit its stand-off above the surface it belongs to?

    blender.exe -b ApolloTurret.blend --python check_decal_fit.py -- [--decals Decals_Plate_] [--surface Base_]

A decal quad is flat, so one laid over a rounded corner or past an edge floats at some corners and is buried at
others. Measures each decal vertex's distance to the nearest point of the surface meshes (modifiers applied) and
prints FIT lines: the count checked, then each decal face with a corner more than TOLERANCE off the stand-off.
"""
import sys

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
STAND_OFF = 0.0015
TOLERANCE = 0.0009


def opt(name: str, default: str) -> str:
    return argv[argv.index(name) + 1] if name in argv else default


def surface_tree(prefix: str) -> BVHTree:
    """One tree over every mesh whose name starts with prefix, in world space."""
    depsgraph = bpy.context.evaluated_depsgraph_get()
    verts: list[Vector] = []
    polys: list[tuple[int, ...]] = []
    for ob in bpy.context.scene.objects:
        if ob.type != 'MESH' or not ob.name.startswith(prefix):
            continue
        evaluated = ob.evaluated_get(depsgraph)
        mesh = evaluated.to_mesh()
        base = len(verts)
        verts += [ob.matrix_world @ v.co for v in mesh.vertices]
        polys += [tuple(base + i for i in p.vertices) for p in mesh.polygons]
        evaluated.to_mesh_clear()
    return BVHTree.FromPolygons(verts, polys)


def check(decal_prefix: str, surface_prefix: str) -> None:
    tree = surface_tree(surface_prefix)
    checked, bad = 0, 0
    for ob in sorted(bpy.context.scene.objects, key=lambda o: o.name):
        if ob.type != 'MESH' or not ob.name.startswith(decal_prefix):
            continue
        for poly in ob.data.polygons:
            corners = [ob.matrix_world @ ob.data.vertices[i].co for i in poly.vertices]
            gaps = [tree.find_nearest(c)[3] for c in corners]
            checked += 1
            if max(abs(g - STAND_OFF) for g in gaps) > TOLERANCE:
                bad += 1
                centre = sum(corners, Vector()) / len(corners)
                print("FIT off %-28s at (%.2f, %.2f, %.2f) gaps mm %s" % (
                    ob.name, *centre, [round(g * 1000, 1) for g in gaps]))
    print("FIT checked %d decal faces, %d off the surface" % (checked, bad))


check(opt("--decals", "Decals_Plate_"), opt("--surface", "Base_"))
