"""New azimuth parts of the Apollo: the turning plate under the drum, the trunnion saddle between the drum
halves, and the conical radome on the gun's right.

The radome rides the azimuth part: it bolts to the right drum half, which turns but does not pitch. On the
elevation part it would hang outside the drum halves (the supports) and its arm would have to pass through the
drum wall as the gun pitches.
"""
import math
import bmesh
from common import AXIS_Y, ROTOR_BOTTOM, ROTOR_TOP, Z_BORE, finalize, add_cyl, loft_loops

ROTOR_R = 1.26
ROTOR_BOLTS, ROTOR_BOLT_R = 24, 1.19
CHANNEL_HALF_W = 0.545      # the drum's central channel, where the breech pitches
# Radome, as on the old Apollo: a drum at the rear, a cone narrowing forward to a flat grey face.
RADOME_R = 0.75
RADOME_FACE_R = 0.375
RADOME_CONE_LEN, RADOME_DRUM_LEN = 0.54, 0.55
RADOME_X = -2.33            # axis of the cone (gun's right = -X): 0.20 m clear of the drum half
RADOME_Z = Z_BORE + 0.25
RADOME_Y_FRONT = 1.13       # 0.25 m ahead of the drum front
RADOME_SEGS = 32
ARM_Y = 1.95


def radome_profile():
    """(y, radius) front to rear: recessed grey face, rim, cone, drum, rear chamfer."""
    y0 = RADOME_Y_FRONT
    y1 = y0 + RADOME_CONE_LEN
    y2 = y1 + RADOME_DRUM_LEN
    return [(y0 + 0.025, RADOME_FACE_R - 0.05), (y0, RADOME_FACE_R - 0.03), (y0, RADOME_FACE_R),
            (y1, RADOME_R), (y2, RADOME_R), (y2 + 0.03, RADOME_R - 0.04)]


def build_rotor(col, parent):
    bm = bmesh.new()
    depth = ROTOR_TOP - ROTOR_BOTTOM
    add_cyl(bm, ROTOR_R, ROTOR_R, depth, (0, AXIS_Y, ROTOR_BOTTOM + depth / 2), 'Z', 72)
    finalize(bm, "Az_TurningPlate", col, "PaintedMetal_VeryDark", parent, bevel=0.012)
    bm = bmesh.new()
    for k in range(ROTOR_BOLTS):
        a = 2 * math.pi * (k + 0.5) / ROTOR_BOLTS
        add_cyl(bm, 0.04, 0.04, 0.035, (ROTOR_BOLT_R * math.cos(a), AXIS_Y + ROTOR_BOLT_R * math.sin(a),
                                        ROTOR_TOP + 0.0175), 'Z', 6)
    finalize(bm, "Az_TurningPlateBolts", col, "Metal_Dull", parent)


def build_saddle(col, parent):
    """Low ridge across the channel under the trunnion axis; its 24 degree flanks clear the gun at +-20."""
    profile = [(AXIS_Y - 0.70, Z_BORE - 0.93), (AXIS_Y - 0.06, Z_BORE - 0.62), (AXIS_Y + 0.06, Z_BORE - 0.62),
               (AXIS_Y + 0.70, Z_BORE - 0.93)]
    bm = bmesh.new()
    loft_loops(bm, [[(x, y, z) for y, z in profile] for x in (-CHANNEL_HALF_W, CHANNEL_HALF_W)])
    finalize(bm, "Az_TrunnionSaddle", col, "PaintedMetal_Colorable", parent, bevel=0.01)


def _ring(y, r, segs=RADOME_SEGS):
    return [(RADOME_X + r * math.cos(2 * math.pi * i / segs), y, RADOME_Z + r * math.sin(2 * math.pi * i / segs))
            for i in range(segs)]


def build_radome(col, parent):
    bm = bmesh.new()
    loft_loops(bm, [_ring(y, r) for y, r in radome_profile()])
    face_y = RADOME_Y_FRONT + 0.025
    finalize(bm, "Az_RadomeShell", col, ["PaintedMetal_Colorable", "PaintedMetal_Darker"], parent, bevel=0.006,
             smooth_deg=25.0, mat_index_fn=lambda f: 1 if f.normal.y < -0.99 and
             abs(f.calc_center_median().y - face_y) < 0.005 else 0)
    bm = bmesh.new()
    add_cyl(bm, 0.075, 0.06, 0.06, (RADOME_X, face_y - 0.03, RADOME_Z), 'Y', 16)
    finalize(bm, "Az_RadomeEmitter", col, "Metal_Dull", parent, bevel=0.004)
    # Short body-coloured arm from the right drum half into the radome's drum, a dark collar at each end.
    arm_x0, arm_x1 = -0.90, RADOME_X + RADOME_R - 0.06
    bm = bmesh.new()
    add_cyl(bm, 0.14, 0.14, arm_x0 - arm_x1, ((arm_x0 + arm_x1) / 2, ARM_Y, RADOME_Z), 'X', 20)
    finalize(bm, "Az_RadomeArm", col, "PaintedMetal_Colorable", parent, bevel=0.006)
    bm = bmesh.new()
    add_cyl(bm, 0.19, 0.19, 0.06, (arm_x1 + 0.09, ARM_Y, RADOME_Z), 'X', 20)
    add_cyl(bm, 0.19, 0.19, 0.06, (-1.04, ARM_Y, RADOME_Z), 'X', 20)
    rear_y = RADOME_Y_FRONT + RADOME_CONE_LEN + RADOME_DRUM_LEN + 0.03
    add_cyl(bm, 0.30, 0.26, 0.05, (RADOME_X, rear_y + 0.025, RADOME_Z), 'Y', RADOME_SEGS)
    finalize(bm, "Az_RadomeMount", col, "PaintedMetal_VeryDark", parent, bevel=0.008)


def build_azimuth(col, parent):
    build_rotor(col, parent)
    build_saddle(col, parent)
    build_radome(col, parent)
