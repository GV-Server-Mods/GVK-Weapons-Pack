"""Render the proof that the cone turns with the gun, and the cone and ring at rest. Never saves the .blend.

    blender.exe -b AnubisTurret.blend --python render_turning.py -- <out_dir> --prefix t1

The cameras never move. For each heading in HEADINGS: <prefix>_top_<deg>.png and <prefix>_persp_<deg>.png with the
whole turret, <prefix>_up_<deg>.png from behind and above with the gun 45 degrees up, and <prefix>_cone_<deg>.png
with everything above the turning plate hidden, so the pit and the cone's front panel show. At rest: <prefix>_side.png, _front.png, _rest.png (three-quarter) and _ring.png (low close-up of
the ring under the cone's edge). compose_compare.py lays them out.
"""
import math
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from render_common import add_camera, paint_for_render, setup_scene, shoot_ortho, shoot_persp

HEADINGS = (0, 45, 90, 135)
ROTOR = ("Az_TurningPlate", "Az_Cone", "Decals_Rotor_")     # the turning parts that stay in the cone-only views
TOP = ((0, 2.5, 20), (0, 0, -90), 12.0, 12.0, 60)           # location, rotation, width m, height m, px per m
PERSP_EYE, PERSP_TARGET, PERSP_LENS = (10.5, -9.5, 6.5), (0, 1.8, -0.6), 50
CONE_EYE, CONE_TARGET, CONE_LENS = (5.6, -3.4, 2.6), (0, 2.4, -1.5), 50
UP_EYE, UP_TARGET, UP_LENS, UP_DEG = (-6.5, 9.5, 6.5), (0, 2.4, -0.6), 50, 45.0
PERSP_SIZE = (900, 640)
REST_ORTHO = {   # name: (location, rotation deg, width m, height m)
    "side": ((-20, 0, 0.15), (90, 0, -90), 13.2, 5.6),
    "front": ((-0.4, -20, 0.15), (90, 0, 0), 6.8, 5.6),
}
REST_PERSP = {   # name: (eye, target, lens)
    "rest": ((12.5, -12.0, 6.0), (0, -0.9, -0.3), 50),
    "ring": ((3.3, -0.9, -1.78), (1.15, 1.25, -2.0), 60),
}


def under(ob: bpy.types.Object, root: bpy.types.Object) -> bool:
    while ob is not None:
        if ob is root:
            return True
        ob = ob.parent
    return False


def main() -> None:
    argv = sys.argv[sys.argv.index("--") + 1:]
    out = argv[0]
    prefix = argv[argv.index("--prefix") + 1]
    os.makedirs(out, exist_ok=True)
    scene = bpy.context.scene
    az = bpy.data.objects["subpart_AnubisAzimuth"]
    el = bpy.data.objects["subpart_AnubisElevation"]
    paint_for_render()
    setup_scene(scene)
    cam = add_camera(scene)

    def path(name: str) -> str:
        return os.path.join(out, "%s_%s.png" % (prefix, name))

    for name, (loc, rot, width, height) in REST_ORTHO.items():
        shoot_ortho(scene, cam, path(name), loc, rot, width, height, 60)
    for name, (eye, target, lens) in REST_PERSP.items():
        shoot_persp(scene, cam, path(name), eye, target, lens, PERSP_SIZE)
    for deg in HEADINGS:
        az.rotation_euler.z = math.radians(deg)
        loc, rot, width, height, ppm = TOP
        shoot_ortho(scene, cam, path("top_%d" % deg), loc, rot, width, height, ppm)
        shoot_persp(scene, cam, path("persp_%d" % deg), PERSP_EYE, PERSP_TARGET, PERSP_LENS, PERSP_SIZE)
        el.rotation_euler.x = math.radians(-UP_DEG)
        shoot_persp(scene, cam, path("up_%d" % deg), UP_EYE, UP_TARGET, UP_LENS, PERSP_SIZE)
        el.rotation_euler.x = 0.0
    for ob in scene.objects:
        if under(ob, az) and not ob.name.startswith(ROTOR):
            ob.hide_render = True
    for deg in HEADINGS:
        az.rotation_euler.z = math.radians(deg)
        shoot_persp(scene, cam, path("cone_%d" % deg), CONE_EYE, CONE_TARGET, CONE_LENS, PERSP_SIZE)
    print("RENDERED", out, prefix)


main()
