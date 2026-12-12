"""New azimuth parts of the Apollo: the turning plate under the drum and the conical radome on the gun's right.

The radome rides the azimuth part: it bolts to the right drum half, which turns but does not pitch. On the
elevation part it would hang outside the drum halves (the supports) and its arm would have to pass through the
drum wall as the gun pitches.
"""
import math
import bmesh
from common import AXIS_Y, GEAR_TOP, ROTOR_TOP, Z_BORE, finalize, add_box, add_cyl, loft_loops

ROTOR_R = 1.32
RADOME_X = -2.02            # axis of the cone (gun's right = -X)
RADOME_Z = Z_BORE
RADOME_Y_FRONT = 1.70
RADOME_PROFILE = [          # (y, radius) front to rear; the first ring is the recessed grey face
    (RADOME_Y_FRONT + 0.03, 0.58), (RADOME_Y_FRONT, 0.61), (RADOME_Y_FRONT, 0.645),
    (RADOME_Y_FRONT + 0.015, 0.66), (RADOME_Y_FRONT + 0.11, 0.66), (RADOME_Y_FRONT + 0.13, 0.65),
    (2.72, 0.31), (2.74, 0.29)]
RADOME_SEGS = 24


def build_rotor(col, parent):
    bm = bmesh.new()
    add_cyl(bm, ROTOR_R, ROTOR_R, ROTOR_TOP - GEAR_TOP, (0, AXIS_Y, (ROTOR_TOP + GEAR_TOP) / 2), 'Z', 72)
    finalize(bm, "Az_TurningPlate", col, "PaintedMetal_Darker", parent, bevel=0.01)
    bm = bmesh.new()
    for k in range(36):
        a = 2 * math.pi * (k + 0.5) / 36
        add_cyl(bm, 0.028, 0.028, 0.025, (1.285 * math.cos(a), AXIS_Y + 1.285 * math.sin(a), ROTOR_TOP + 0.0125),
                'Z', 6)
    finalize(bm, "Az_TurningPlateBolts", col, "Metal_Dull", parent)


def _ring(y, r, segs=RADOME_SEGS):
    return [(RADOME_X + r * math.cos(2 * math.pi * i / segs), y, RADOME_Z + r * math.sin(2 * math.pi * i / segs))
            for i in range(segs)]


def build_radome(col, parent):
    # White cone shell with its front rim; the flat grey face sits 3 cm inside the rim.
    bm = bmesh.new()
    loft_loops(bm, [_ring(y, r) for y, r in RADOME_PROFILE])
    face_y = RADOME_Y_FRONT + 0.03
    finalize(bm, "Az_RadomeShell", col, ["PaintedMetal_Colorable", "PaintedMetal_Darker"], parent, bevel=0.006,
             smooth_deg=25.0, mat_index_fn=lambda f: 1 if f.normal.y < -0.99 and
             abs(f.calc_center_median().y - face_y) < 0.005 else 0)
    bm = bmesh.new()
    add_cyl(bm, 0.09, 0.09, 0.02, (RADOME_X, face_y - 0.01, RADOME_Z), 'Y', 16)
    finalize(bm, "Az_RadomeFaceBoss", col, "Metal_Dull", parent)
    # Rear cap, and the mounting arm into the right drum half with a collar and a gusset below it.
    bm = bmesh.new()
    add_cyl(bm, 0.27, 0.22, 0.10, (RADOME_X, 2.79, RADOME_Z), 'Y', RADOME_SEGS)
    add_cyl(bm, 0.15, 0.15, 0.62, (-1.38, 2.38, RADOME_Z), 'X', 20)
    add_cyl(bm, 0.21, 0.21, 0.06, (-1.27, 2.38, RADOME_Z), 'X', 20)
    add_box(bm, 0.50, 0.08, 0.36, (-1.42, 2.38, RADOME_Z - 0.26))
    finalize(bm, "Az_RadomeMount", col, "PaintedMetal_VeryDark", parent, bevel=0.01)


def build_azimuth(col, parent):
    build_rotor(col, parent)
    build_radome(col, parent)
