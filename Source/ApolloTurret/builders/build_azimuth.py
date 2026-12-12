"""New azimuth parts of the Apollo: the turning plate under the drum, the trunnion saddle between the drum
halves, and the conical radome on the gun's right.

The radome rides the azimuth part: it bolts to the right drum half, which turns but does not pitch. On the
elevation part it would hang outside the drum halves (the supports) and its arm would have to pass through the
drum wall as the gun pitches.
"""
import math
import bmesh
from mathutils import Matrix, Vector
from common import (AXIS_Y, ROTOR_BOTTOM, ROTOR_TOP, Z_BORE, finalize, add_bolt, add_box, add_cyl, add_prism,
                    add_ring, loft_loops, strip)

ROTOR_R = 1.235             # inside the gear's tooth roots, so the teeth show from above
ROTOR_BOLTS, ROTOR_BOLT_R = 16, 1.18
CHANNEL_HALF_W = 0.545      # the drum's central channel, where the breech pitches
# Radome, as on the old Apollo: a drum at the rear, a cone narrowing forward to a flat grey face.
RADOME_R = 0.825
RADOME_FACE_R = 0.415
RADOME_CONE_LEN, RADOME_DRUM_LEN = 0.59, 0.61
RADOME_INNER_X = -1.47      # 0.22 m outside the boom line
RADOME_X = RADOME_INNER_X - RADOME_R   # axis of the cone (gun's right = -X)
RADOME_Z = Z_BORE + 0.33
RADOME_Y_FRONT = 0.38       # 1.00 m ahead of the drum front; the radome's rear is 0.22 m behind it
RADOME_SEGS = 48
DRUM_R = 1.12               # the Artemis drum (gunhouse) radius
MOUNT_ANGLE = math.radians(33)   # the mount leaves the drum radially, this far forward of the gun's right
MANTLET_R = 0.58


def radome_profile():
    """(y, radius) front to rear: recessed grey face, rim, cone, drum, rear chamfer."""
    y0 = RADOME_Y_FRONT
    y1 = y0 + RADOME_CONE_LEN
    y2 = y1 + RADOME_DRUM_LEN
    return [(y0 + 0.03, RADOME_FACE_R - 0.017), (y0, RADOME_FACE_R - 0.015), (y0, RADOME_FACE_R),
            (y1, RADOME_R), (y2, RADOME_R), (y2 + 0.03, RADOME_R - 0.04)]


def build_rotor(col, parent):
    bm = bmesh.new()
    depth = ROTOR_TOP - ROTOR_BOTTOM
    add_cyl(bm, ROTOR_R, ROTOR_R, depth, (0, AXIS_Y, ROTOR_BOTTOM + depth / 2), 'Z', 72)
    for k in range(ROTOR_BOLTS):
        a = 2 * math.pi * (k + 0.5) / ROTOR_BOLTS
        add_cyl(bm, 0.05, 0.035, 0.04, (ROTOR_BOLT_R * math.cos(a), AXIS_Y + ROTOR_BOLT_R * math.sin(a),
                                        ROTOR_TOP + 0.02), 'Z', 8)
    finalize(bm, "Az_TurningPlate", col, "PaintedMetal_VeryDark", parent, bevel=0.01)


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
    face_y = RADOME_Y_FRONT + 0.03
    finalize(bm, "Az_RadomeShell", col, ["PlasticWhite", "PaintedMetal_Darker"], parent, bevel=0.006,
             smooth_deg=25.0, mat_index_fn=lambda f: 1 if f.normal.y < -0.99 and
             abs(f.calc_center_median().y - face_y) < 0.005 else 0)

    # Band details: a seam ahead of the rear rim, and two ports and a slot on the outboard side.
    drum_y0 = RADOME_Y_FRONT + RADOME_CONE_LEN
    rear_y = drum_y0 + RADOME_DRUM_LEN
    out_x = RADOME_X - RADOME_R
    bm = bmesh.new()
    for y in (rear_y - 0.10, drum_y0):
        add_cyl(bm, RADOME_R + 0.002, RADOME_R + 0.002, 0.012, (RADOME_X, y, RADOME_Z), 'Y', RADOME_SEGS)
    add_ring(bm, (RADOME_X, RADOME_Z), RADOME_FACE_R - 0.012, RADOME_FACE_R + 0.045, RADOME_Y_FRONT - 0.008,
             RADOME_Y_FRONT + 0.012, RADOME_SEGS)
    slope = math.atan2(RADOME_R - RADOME_FACE_R, RADOME_CONE_LEN)
    seams = bmesh.new()
    for k in range(8):
        a = 2 * math.pi * (6 * k + 0.5) / RADOME_SEGS
        radial = Vector((math.cos(a), 0, math.sin(a)))
        chord = math.cos(math.pi / RADOME_SEGS)
        axis = Vector((RADOME_X, 0, RADOME_Z))
        p = axis + radial * ((RADOME_FACE_R + 0.06) * chord) + Vector((0, RADOME_Y_FRONT + 0.06 / math.tan(slope), 0))
        q = axis + radial * ((RADOME_R - 0.01) * chord) + Vector((0, drum_y0 - 0.01 / math.tan(slope), 0))
        strip(seams, p, q, radial * math.cos(slope) + Vector((0, -math.sin(slope), 0)), w=0.012, h=0.003)
        rim = axis + radial * (RADOME_FACE_R + 0.018) + Vector((0, RADOME_Y_FRONT - 0.008, 0))
        add_bolt(seams, rim, (0, -1, 0), 0.016, 0.008)
    for z in (0.16, -0.16):
        add_cyl(seams, 0.085, 0.085, 0.02, (out_x + 0.006, drum_y0 + 0.14, RADOME_Z + z), 'X', 12)
    finalize(seams, "Az_RadomeSeams", col, "PaintedMetal_Darker", parent)
    add_cyl(bm, 0.30, 0.26, 0.05, (RADOME_X, rear_y + 0.055, RADOME_Z), 'Y', RADOME_SEGS)
    for z in (0.16, -0.16):
        add_cyl(bm, 0.06, 0.06, 0.03, (out_x + 0.008, drum_y0 + 0.14, RADOME_Z + z), 'X', 12)
    add_box(bm, 0.03, 0.25, 0.06, (out_x + 0.008, drum_y0 + 0.38, RADOME_Z))
    build_radome_mount(col, parent, bm)
    finalize(bm, "Az_RadomeTrim", col, "PaintedMetal_VeryDark", parent, bevel=0.004)


def build_radome_mount(col, parent, trim):
    """Bolted base plate on the right drum half, a stub arm with a gusset, a flange on the radome's drum and two
    lens pods on the arm. Built in a frame whose +X leaves the drum radially."""
    frame = Matrix.Translation((0, AXIS_Y, 0)) @ Matrix.Rotation(math.pi + MOUNT_ANGLE, 4, 'Z')
    reach = -RADOME_INNER_X / math.cos(MOUNT_ANGLE) + 0.10
    bm = bmesh.new()
    add_box(bm, reach - DRUM_R + 0.10, 0.40, 0.40, ((reach + DRUM_R - 0.10) / 2, 0, RADOME_Z))
    add_prism(bm, [(DRUM_R + 0.04, -0.03, RADOME_Z - 0.20), (DRUM_R + 0.50, -0.03, RADOME_Z - 0.20),
                   (DRUM_R + 0.04, -0.03, RADOME_Z - 0.55)], (0, -1, 0), 0.06)
    bm.transform(frame)
    finalize(bm, "Az_RadomeArm", col, "PaintedMetal_Colorable", parent, bevel=0.012)
    bm = bmesh.new()
    add_box(bm, 0.07, 0.62, 0.66, (DRUM_R + 0.025, 0, RADOME_Z - 0.10))
    bm.transform(frame)
    finalize(bm, "Az_RadomeMountBase", col, "PaintedMetal_VeryDark", parent, bevel=0.008)
    bolts = bmesh.new()
    for y in (-0.26, 0.26):
        for z in (-0.38, 0.18):
            add_bolt(bolts, (DRUM_R + 0.06, y, RADOME_Z + z), (1, 0, 0), 0.025, 0.012)
    bolts.transform(frame)
    flange_y = RADOME_Y_FRONT + RADOME_CONE_LEN + RADOME_DRUM_LEN - 0.26
    for y in (-0.19, 0.19):
        for z in (-0.25, 0.25):
            add_bolt(bolts, (RADOME_INNER_X + 0.06, flange_y + y, RADOME_Z + z), (1, 0, 0), 0.025, 0.012)
    finalize(bolts, "Az_RadomeBolts", col, "Metal_Dull", parent, recalc=False)
    add_box(trim, 0.10, 0.48, 0.62, (RADOME_INNER_X + 0.01, flange_y, RADOME_Z))

    pods = bmesh.new()
    lens = bmesh.new()
    # twin scope tubes: lenses beside the radome, bodies running back along the drum top, thicker at the rear
    pod_z, pod_front, pod_step, pod_rear = RADOME_Z + 0.36, flange_y - 0.09, AXIS_Y - 0.40, AXIS_Y
    for x in (-1.13, -1.37):
        add_cyl(pods, 0.11, 0.11, pod_step - pod_front, (x, (pod_front + pod_step) / 2, pod_z), 'Y', 16)
        add_cyl(pods, 0.135, 0.135, pod_rear - pod_step, (x, (pod_step + pod_rear) / 2, pod_z), 'Y', 16)
        add_cyl(lens, 0.085, 0.085, 0.012, (x, pod_front - 0.005, pod_z), 'Y', 16)
    finalize(pods, "Az_RadomePods", col, "PaintedMetal_Colorable", parent, bevel=0.012)
    clamp = bmesh.new()
    for y in (pod_step - 0.30, pod_rear - 0.10):
        add_box(clamp, 0.50, 0.07, 0.34, (-1.27, y, pod_z - 0.15))
    finalize(clamp, "Az_RadomePodClamps", col, "PaintedMetal_VeryDark", parent, bevel=0.008)
    finalize(lens, "Az_RadomePodLenses", col, "BlackMetal", parent)


def build_azimuth(col, parent, elevation):
    build_rotor(col, parent)
    build_saddle(col, parent)
    build_mantlet(col, elevation)
    build_radome(col, parent)
