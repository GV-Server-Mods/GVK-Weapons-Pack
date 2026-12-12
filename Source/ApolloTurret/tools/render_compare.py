"""Render one version of the Apollo for the A/B comparison sheet. Never saves the .blend.

    blender.exe -b <version>.blend --python render_compare.py -- <out_dir> --prefix B [--only behind45] [--heading 90]

At rest: side, front, top (orthographic, 60 px/m) and a three-quarter view. At 45 degrees up: the side
(orthographic), a view from directly behind and a rear three-quarter view. --heading turns the turret on its base
and the cameras with it, so the views stay the gun's own side and rear while the base turns under them.
compose_compare.py lays the images out on one sheet.
"""
import math
import os
import sys
import bpy
from mathutils import Matrix, Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render_common import add_camera, paint_for_render, setup_scene, shoot_ortho, shoot_persp

argv = sys.argv[sys.argv.index("--") + 1:]
OUT = argv[0]
PREFIX = argv[argv.index("--prefix") + 1]
ONLY = argv[argv.index("--only") + 1].split(",") if "--only" in argv else None
HEADING = float(argv[argv.index("--heading") + 1]) if "--heading" in argv else 0.0
PPM = 60
UP_DEG = 45.0
PERSP_SIZE = (900, 580)

ORTHO = {   # name: (elevation, location, rotation deg, width m, height m)
    "side": (0.0, (-20, 0, 0.15), (90, 0, -90), 13.2, 5.6),
    "front": (0.0, (-0.4, -20, 0.15), (90, 0, 0), 6.8, 5.6),
    "top": (0.0, (0, 0, 20), (0, 0, -90), 13.2, 6.6),
    "side45": (UP_DEG, (-20, 1.0, 2.6), (90, 0, -90), 9.8, 10.6),
}
PERSP = {   # name: (elevation, eye, target, lens)
    "persp": (0.0, (12.5, -12.0, 6.0), (0, -0.9, -0.3), 50),
    "behind45": (UP_DEG, (-5.6, 10.2, 2.6), (0, 2.7, -0.9), 50),      # rear three-quarter
    "rear45": (UP_DEG, (0.0, 12.5, 0.6), (0, 2.5, -0.9), 50),         # directly behind
}

sc = bpy.context.scene
os.makedirs(OUT, exist_ok=True)
el = bpy.data.objects["subpart_ApolloElevation"]
az = bpy.data.objects["subpart_ApolloAzimuth"]
az.rotation_euler.z = math.radians(HEADING)
axis = Vector((az.matrix_world.translation.x, az.matrix_world.translation.y, 0.0))
TURN = Matrix.Translation(axis) @ Matrix.Rotation(math.radians(HEADING), 4, 'Z') @ Matrix.Translation(-axis)
paint_for_render()
setup_scene(sc)
cam = add_camera(sc)


def wanted(name):
    return ONLY is None or name in ONLY


for name, (elev, loc, rot, w, h) in ORTHO.items():
    if wanted(name):
        el.rotation_euler.x = math.radians(-elev)
        shoot_ortho(sc, cam, os.path.join(OUT, "%s_%s.png" % (PREFIX, name)), TURN @ Vector(loc),
                    (rot[0], rot[1], rot[2] + HEADING), w, h, PPM)
for name, (elev, eye, target, lens) in PERSP.items():
    if wanted(name):
        el.rotation_euler.x = math.radians(-elev)
        shoot_persp(sc, cam, os.path.join(OUT, "%s_%s.png" % (PREFIX, name)), TURN @ Vector(eye),
                    TURN @ Vector(target), lens, PERSP_SIZE)
print("RENDERED", OUT, PREFIX)
