"""Render the Apollo critic views: orthographic top / side / front framed like the concept sheet, a perspective
3/4 view and a radome-side view. Never saves the .blend.

    blender.exe -b ApolloTurret.blend --python render_views.py -- <out_dir> [--prefix r01] [--elev DEG] [--az DEG]
                                                                   [--final] [--only top,side] [--base]

Top: barrel to the right, gun's left up. Side: from the gun's right (barrel to the right, as on the sheet).
Front: looking into the muzzle. All three at 100 px/m, so they compose into one sheet (compose_sheet.py).
--base hides the turret (the gun and the azimuth parts above the turning plate), as the base-only concept sheet
draws it, fits its orthographic views to the base and adds base close-ups; the turning plate with its collar or cone
stays. Paintable materials get a light grey-white paint, as on the concept sheet (render-only copies).
"""
import math
import os
import sys
import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "builders"))
from render_common import add_camera, paint_for_render, setup_scene, shoot_ortho, shoot_persp
from common import AXIS_Y, FOOTPRINT

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0]
PREFIX = argv[argv.index("--prefix") + 1] if "--prefix" in argv else "view"
ELEV = float(argv[argv.index("--elev") + 1]) if "--elev" in argv else 0.0
AZ = float(argv[argv.index("--az") + 1]) if "--az" in argv else 0.0
ONLY = argv[argv.index("--only") + 1].split(",") if "--only" in argv else None
FINAL = "--final" in argv       # full-quality renders: finer scale, more samples
BASE_ONLY = "--base" in argv
PPM = 200 if BASE_ONLY else 160 if FINAL else 100     # the base views are small and carry thin decal seams

sc = bpy.context.scene
os.makedirs(OUT, exist_ok=True)

az = bpy.data.objects.get("subpart_ApolloAzimuth")
el = bpy.data.objects.get("subpart_ApolloElevation")
if az:
    az.rotation_euler.z = math.radians(AZ)
if el:
    el.rotation_euler.x = math.radians(-ELEV)     # muzzle toward -Y: negative X rotation raises it


def under(o, root):
    while o is not None:
        if o is root:
            return True
        o = o.parent
    return False


ROTOR = ("Az_TurningPlate", "Az_Collar", "Az_Cone", "Decals_Rotor_")
if BASE_ONLY:
    for o in sc.objects:
        if under(o, az) and not o.name.startswith(ROTOR):
            o.hide_render = True

paint_for_render()
setup_scene(sc, samples=96 if FINAL else 24)
cam = add_camera(sc)

ORTHO = {   # name: (location, rotation deg, width m, height m)
    "top": ((0, 0, 20), (0, 0, -90), 13.2, 6.6),
    "side": ((-20, 0, -0.65), (90, 0, -90), 13.2, 4.6),
    "front": ((-0.4, -20, -0.65), (90, 0, 0), 6.8, 4.6),
}
PERSP = {   # name: (eye, target, lens)
    "persp": ((12.5, -12.0, 6.0), (0, -0.9, -0.5), 50),
    "radome": ((-9.5, -6.0, 3.2), (-0.8, 1.6, -0.3), 40),
    "low": ((9.5, -8.5, -0.9), (0, 0.5, -0.6), 50),          # low three-quarter: under the turning plate
}

def shown_bounds() -> tuple[Vector, Vector]:
    """The corners of the box round every mesh that renders."""
    pts = [o.matrix_world @ Vector(c) for o in sc.objects if o.type == 'MESH' and not o.hide_render
           and o.visible_get() for c in o.bound_box]
    return (Vector([min(p[i] for p in pts) for i in range(3)]),
            Vector([max(p[i] for p in pts) for i in range(3)]))


def wide(p: tuple[float, float, float]) -> tuple[float, float, float]:
    """A point placed at the old footprint, where common.FOOTPRINT puts it (h89)."""
    x, y, z = p
    return x * FOOTPRINT, AXIS_Y + (y - AXIS_Y) * FOOTPRINT, z


FRAME_MARGIN = 0.25     # metres round the base in its orthographic views
if BASE_ONLY:
    # Fitted to the base, so a wider footprint stays in frame (the h89 plate was cropped at both ends).
    lo, hi = shown_bounds()
    mid, span = (lo + hi) / 2, hi - lo + Vector([2 * FRAME_MARGIN] * 3)
    ORTHO = {
        "top": ((mid.x, mid.y, 20), (0, 0, -90), span.y, span.x),
        "side": ((-20, mid.y, mid.z), (90, 0, -90), span.y, span.z),
        "front": ((mid.x, -20, mid.z), (90, 0, 0), span.x, span.z),
    }
    PERSP = {name: (wide(eye), wide(tgt), lens) for name, (eye, tgt, lens) in {
        "persp": ((8.5, -7.5, 4.2), (0, 1.3, -1.7), 50),
        "deck": ((2.6, -2.6, 0.6), (0.9, 0.6, -2.0), 50),        # prow seams, latch brackets, hatch
        "pedestal": ((3.6, -1.6, -0.9), (0.4, 1.9, -1.5), 50),   # pedestal panels and plate skirt pads
        "drive": ((1.6, 0.4, 0.9), (0, 2.5, -0.9), 50),          # the top of the ring
        "ring": ((2.4, -0.3, -0.35), (0.75, 1.7, -0.95), 50),    # the ring's teeth band, close
        "rear": ((-2.4, 7.2, 0.9), (-0.3, 4.2, -2.1), 50),       # rear block and rear diagonal skirt
    }.items()}
for name, (loc, rot, w, h) in ORTHO.items():
    if ONLY and name not in ONLY:
        continue
    shoot_ortho(sc, cam, os.path.join(OUT, "%s_%s.png" % (PREFIX, name)), loc, rot, w, h, PPM)
for name, (eye, tgt, lens) in PERSP.items():
    if ONLY and name not in ONLY:
        continue
    shoot_persp(sc, cam, os.path.join(OUT, "%s_%s.png" % (PREFIX, name)), eye, tgt, lens,
                (2240, 1440) if FINAL or BASE_ONLY else (1400, 900))
print("RENDERED", OUT, PREFIX)
