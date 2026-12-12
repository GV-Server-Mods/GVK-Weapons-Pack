"""New azimuth parts of the Apollo: the turning plate under the drum, the trunnion saddle between the drum
halves, and the conical radome on the gun's right.

The radome rides the azimuth part: it bolts to the right drum half, which turns but does not pitch. On the
elevation part it would hang outside the drum halves (the supports) and its arm would have to pass through the
drum wall as the gun pitches.
"""
import math
import bmesh
from mathutils import Matrix
from common import AXIS_Y, ROTOR_BOTTOM, ROTOR_TOP, Z_BORE, finalize, add_box, add_cyl, loft_loops

ROTOR_R = 1.22              # inside the gear's 1.30 m tips, so the teeth show from above
ROTOR_BOLTS, ROTOR_BOLT_R = 24, 1.165
CHANNEL_HALF_W = 0.545      # the drum's central channel, where the breech pitches
# Radome, as on the old Apollo: a drum at the rear, a cone narrowing forward to a flat grey face.
RADOME_R = 0.825
RADOME_FACE_R = 0.41
RADOME_CONE_LEN, RADOME_DRUM_LEN = 0.59, 0.61
RADOME_X = -1.43 - RADOME_R  # axis of the cone (gun's right = -X): 0.18 m outside the boom line
RADOME_Z = Z_BORE + 0.25
RADOME_Y_FRONT = 0.83       # 0.55 m ahead of the drum front
RADOME_SEGS = 32
BRACKET_Y = 1.78
MANTLET_R = 0.58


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
    for k in range(ROTOR_BOLTS):
        a = 2 * math.pi * (k + 0.5) / ROTOR_BOLTS
        add_cyl(bm, 0.045, 0.03, 0.03, (ROTOR_BOLT_R * math.cos(a), AXIS_Y + ROTOR_BOLT_R * math.sin(a),
                                        ROTOR_TOP + 0.015), 'Z', 8)
    finalize(bm, "Az_TurningPlate", col, "PaintedMetal_Darker", parent, bevel=0.01)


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


def build_mantlet(col, elevation):
    """Dark belly under the breech, round about the trunnion axis so it clears the saddle at every elevation."""
    arc = [math.radians(200 + 140 * i / 12) for i in range(13)]
    profile = [(AXIS_Y + MANTLET_R * math.cos(a), Z_BORE + MANTLET_R * math.sin(a)) for a in arc]
    bm = bmesh.new()
    loft_loops(bm, [[(x, y, z) for y, z in profile] for x in (-0.48, 0.48)])
    finalize(bm, "El_MantletBelly", col, "PaintedMetal_VeryDark", elevation, bevel=0.008)


def build_radome(col, parent):
    bm = bmesh.new()
    loft_loops(bm, [_ring(y, r) for y, r in radome_profile()])
    face_y = RADOME_Y_FRONT + 0.025
    finalize(bm, "Az_RadomeShell", col, ["PlasticWhite", "PaintedMetal_Darker"], parent, bevel=0.006,
             smooth_deg=25.0, mat_index_fn=lambda f: 1 if f.normal.y < -0.99 and
             abs(f.calc_center_median().y - face_y) < 0.005 else 0)

    # Band details: a seam ahead of the rear rim, and two ports and a slot on the outboard side.
    drum_y0 = RADOME_Y_FRONT + RADOME_CONE_LEN
    rear_y = drum_y0 + RADOME_DRUM_LEN
    out_x = RADOME_X - RADOME_R
    bm = bmesh.new()
    add_cyl(bm, RADOME_R + 0.002, RADOME_R + 0.002, 0.014, (RADOME_X, rear_y - 0.10, RADOME_Z), 'Y', RADOME_SEGS)
    add_cyl(bm, 0.30, 0.26, 0.05, (RADOME_X, rear_y + 0.055, RADOME_Z), 'Y', RADOME_SEGS)
    for z in (0.16, -0.16):
        add_cyl(bm, 0.06, 0.06, 0.03, (out_x + 0.008, drum_y0 + 0.14, RADOME_Z + z), 'X', 12)
    add_box(bm, 0.03, 0.25, 0.06, (out_x + 0.008, drum_y0 + 0.38, RADOME_Z))
    finalize(bm, "Az_RadomeTrim", col, "PaintedMetal_VeryDark", parent, bevel=0.004)

    # Boxy body-coloured bracket from the right drum half into the radome's drum, two sensor balls above it.
    x0, x1 = -0.72, RADOME_X + RADOME_R - 0.06
    bm = bmesh.new()
    add_box(bm, x0 - x1, 0.35, 0.25, ((x0 + x1) / 2, BRACKET_Y, RADOME_Z))
    finalize(bm, "Az_RadomeBracket", col, "PaintedMetal_Colorable", parent, bevel=0.012)
    bm = bmesh.new()
    top = RADOME_Z + 0.125
    for y in (BRACKET_Y - 0.09, BRACKET_Y + 0.09):
        add_cyl(bm, 0.022, 0.022, 0.12, (-1.34, y, top + 0.06), 'Z', 8)
        bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.075,
                                  matrix=Matrix.Translation((-1.34, y, top + 0.17)))
    finalize(bm, "Az_RadomeSensors", col, "Metal_Dull", parent)


def build_azimuth(col, parent, elevation):
    build_rotor(col, parent)
    build_saddle(col, parent)
    build_mantlet(col, elevation)
    build_radome(col, parent)
