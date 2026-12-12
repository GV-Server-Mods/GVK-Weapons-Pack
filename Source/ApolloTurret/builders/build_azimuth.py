"""New azimuth parts of the Apollo: the turning plate under the drum on its collar (version A) or cone (version B),
the trunnion saddle between the drum halves, and the conical radome on the gun's right.

The radome rides the azimuth part: it bolts to the right drum half, which turns but does not pitch. On the
elevation part it would hang outside the drum halves (the supports) and its arm would have to pass through the
drum wall as the gun pitches.
"""
import math
import bmesh
import bpy
from mathutils import Matrix, Vector
from breech_pit import carve_pit, cut_pit, measure_pit, pit_outline
from common import (AXIS_Y, CONE_BOTTOM, CONE_BOTTOM_R, ROTOR_BOTTOM, ROTOR_TOP, TURNING_PLATE_H, VERSION, Z_BORE,
                    finalize, add_bolt, add_box, add_cyl, add_prism, add_ring, loft_loops, strip)
from decals import THIN_W, Decals
from panels import diag_panel, flat_panel, front_panel
from revolved import ConePatch, Revolved, wrap_uv

ROTOR_R = 1.235             # inside the gear's tooth roots, so the teeth show from above
SADDLE_TOP = Z_BORE - 0.62
DRUM = "Receiver_Core"      # the Artemis drum (gunhouse) halves and their floor, on the azimuth part
COLLAR_SEAMS = (32.5, 92.5, 147.5)          # upright seams, degrees each way from the front; the pit is behind
CONE_SEAMS = (25.3125, 87.1875, 143.4375)   # the same on the cone, on facet centres
CHANNEL_HALF_W = 0.545      # the drum's central channel, where the breech pitches
# Radome, as on the old Apollo: a drum at the rear, a cone narrowing forward to a flat grey face.
RADOME_R = 0.875
RADOME_FACE_R = 0.44
RADOME_CONE_LEN, RADOME_DRUM_LEN = 0.49, 0.56
RADOME_INNER_X = -1.12      # the radome's near side; the gun and the drum ahead of its middle stay inside 0.90
RADOME_X = RADOME_INNER_X - RADOME_R   # axis of the cone (gun's right = -X)
RADOME_Z = Z_BORE + 0.33
RADOME_Y_FRONT = 0.38       # 1.00 m ahead of the drum front; the radome's rear is 0.05 m behind it
RADOME_SEGS = 48
DRUM_R = 1.245              # the Artemis drum (gunhouse) radius at the height of its side vents
# The radome's mount: a foot plate on the right drum half where its long side vent was, a beam straight out from
# it and an elbow forward to the round plate on the radome's back.
MOUNT_DEG = 15.0            # the foot's place on the drum, forward of the gun's right
MOUNT_Z = Z_BORE + 0.21
FOOT_LEN, FOOT_H, FOOT_T = 0.50, 0.36, 0.05     # along the drum, tall, thick
BEAM_W, BEAM_H = 0.24, 0.24
ELBOW_CUT = 0.10            # the elbow's outer corner is cut off this far along each leg
MANTLET_R = 0.58
# The Artemis sensor pair, moved from the right drum half's top to the left one's and doubled in size.
SENSOR = ("Receiver_SensorAperture", "Receiver_SensorHoods", "Receiver_SensorHousing", "Receiver_SensorScanner",
          "Receiver_SensorYoke", "Receiver_ShinyHardware")
SENSOR_SCALE = 2.0


def radome_profile():
    """(y, radius) front to rear: recessed grey face, rim, cone, drum, rear chamfer."""
    y0 = RADOME_Y_FRONT
    y1 = y0 + RADOME_CONE_LEN
    y2 = y1 + RADOME_DRUM_LEN
    return [(y0 + 0.03, RADOME_FACE_R - 0.017), (y0, RADOME_FACE_R - 0.015), (y0, RADOME_FACE_R),
            (y1, RADOME_R), (y2, RADOME_R), (y2 + 0.03, RADOME_R - 0.04)]


def turning_plate(col, parent):
    """The dark plate the drum stands on; the drum covers its top, so it carries no bolts."""
    bm = bmesh.new()
    add_cyl(bm, ROTOR_R, ROTOR_R, TURNING_PLATE_H, (0, AXIS_Y, ROTOR_TOP - TURNING_PLATE_H / 2), 'Z', 72)
    return finalize(bm, "Az_TurningPlate", col, "PaintedMetal_VeryDark", parent, bevel=0.01)


def shell(surface, name, col, parent):
    """A Revolved surface as a closed, painted part."""
    bm = bmesh.new()
    loft_loops(bm, [surface.ring(0), surface.ring(1)])
    return finalize(bm, name, col, ["PaintedMetal_Colorable", "PaintedMetal_VeryDark"], parent, bevel=0.01)


def collar_decals(surface, dec):
    """Version A's collar: two belt lines, upright seams, and in each panel a double outline with corner bolts."""
    for t in (0.10, 0.90):
        surface.path(dec, [(-COLLAR_SEAMS[-1], t), (COLLAR_SEAMS[-1], t)], width=THIN_W)
    for side in (1, -1):
        for deg in COLLAR_SEAMS:
            surface.path(dec, [(side * deg, 0.10), (side * deg, 0.90)])
    edges = [-d for d in reversed(COLLAR_SEAMS)] + list(COLLAR_SEAMS)
    outline = [(0.10, 0.24), (0.90, 0.24), (0.90, 0.76), (0.10, 0.76)]
    for d0, d1 in zip(edges, edges[1:]):
        patch = ConePatch(surface, d0, d1)
        patch.loop(dec, outline, cut=0.03)
        patch.loop(dec, outline, inset=0.025, cut=0.02, width=THIN_W)
        for s, t in ((0.05, 0.18), (0.95, 0.18), (0.05, 0.82), (0.95, 0.82)):
            patch.bolt(dec, s, t)
        patch.tick(dec, 0.5, 0.17, True, 0.20)
    surface.text(dec, 0.0, 0.83, "TRAVERSE 01", 0.03)


def cone_decals(surface, dec):
    """Version B's cone: one outlined panel on the front, on each side and on each rear quarter, each a single
    line; the cone between and behind them is plain."""
    for hand in (1, -1):
        flat_panel(dec, ConePatch(surface, hand * CONE_SEAMS[0], hand * CONE_SEAMS[1], mirrored=hand < 0))
        diag_panel(dec, ConePatch(surface, hand * CONE_SEAMS[1], hand * CONE_SEAMS[2], mirrored=hand < 0))
    front_panel(dec, ConePatch(surface, -CONE_SEAMS[0], CONE_SEAMS[0]))


def build_rotor(col, parent):
    """The turning plate and what carries it: a short collar on the fixed ring (A) or the cone that stands on the
    footplate's ring (B). Returns the parts."""
    plate_bottom = ROTOR_TOP - TURNING_PLATE_H
    parts = [turning_plate(col, parent)]
    dec = Decals()
    if VERSION == "B":
        cone = Revolved(CONE_BOTTOM_R, CONE_BOTTOM, ROTOR_R, plate_bottom, 64)
        parts.append(shell(cone, "Az_Cone", col, parent))
        wrap_uv(parts[-1], cone)
        cone_decals(cone, dec)
    elif plate_bottom - ROTOR_BOTTOM > 0.05:
        collar = Revolved(ROTOR_R, ROTOR_BOTTOM, ROTOR_R, plate_bottom, 72)
        parts.append(shell(collar, "Az_Collar", col, parent))
        collar_decals(collar, dec)
    dec.finish("Rotor_", col, parent)
    return parts


def build_breech_pit(parts, parent, elevation):
    """Cut the pit the gun's rear end swings into at high elevation through the turning parts under it: the drum's
    floor, the saddle, the turning plate and the collar or cone. In A it stops just above the fixed ring. It is as
    wide as the channel between the drum halves."""
    bpy.context.view_layer.update()
    top = SADDLE_TOP + 0.05
    pit = measure_pit(elevation, top, CHANNEL_HALF_W)
    pit.half_width = CHANNEL_HALF_W + 0.002
    if VERSION == "B":
        outline = pit_outline(pit, CONE_BOTTOM + 0.04, top, open_to=CONE_BOTTOM_R + 0.05)
    else:
        outline = pit_outline(pit, ROTOR_BOTTOM + 0.02, top)
    cut_pit(parts, pit, outline, parent)
    pit.half_width = CHANNEL_HALF_W - 0.001
    carve_pit(bpy.data.objects[DRUM], pit, outline)
    print("APOLLO pit half width %.2f, floor %s" % (pit.half_width, [(round(y, 2), round(z, 2)) for y, z in pit.floor]))


def build_saddle(col, parent):
    """Low ridge across the channel under the trunnion axis; its 24 degree flanks clear the gun at +-20."""
    profile = [(AXIS_Y - 0.70, Z_BORE - 0.93), (AXIS_Y - 0.06, SADDLE_TOP), (AXIS_Y + 0.06, SADDLE_TOP),
               (AXIS_Y + 0.70, Z_BORE - 0.93)]
    bm = bmesh.new()
    loft_loops(bm, [[(x, y, z) for y, z in profile] for x in (-CHANNEL_HALF_W, CHANNEL_HALF_W)])
    return finalize(bm, "Az_TrunnionSaddle", col, "PaintedMetal_Colorable", parent, bevel=0.01)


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
        strip(seams, p, q, radial * math.cos(slope) + Vector((0, -math.sin(slope), 0)), w=0.008, h=0.003)
        rim = axis + radial * (RADOME_FACE_R + 0.018) + Vector((0, RADOME_Y_FRONT - 0.008, 0))
        add_bolt(seams, rim, (0, -1, 0), 0.016, 0.008)
    for z in (0.16, -0.16):
        add_cyl(seams, 0.085, 0.085, 0.02, (out_x + 0.006, drum_y0 + 0.14, RADOME_Z + z), 'X', 12)
    finalize(seams, "Az_RadomeSeams", col, "PaintedMetal_Darker", parent)
    add_cyl(bm, 0.30, 0.26, 0.05, (RADOME_X, rear_y + 0.055, RADOME_Z), 'Y', RADOME_SEGS)
    for z in (0.16, -0.16):
        add_cyl(bm, 0.06, 0.06, 0.03, (out_x + 0.008, drum_y0 + 0.14, RADOME_Z + z), 'X', 12)
    add_box(bm, 0.03, 0.25, 0.06, (out_x + 0.008, drum_y0 + 0.38, RADOME_Z))
    build_radome_mount(col, parent, rear_y + 0.08)
    finalize(bm, "Az_RadomeTrim", col, "PaintedMetal_VeryDark", parent, bevel=0.004)


def beam_outline(start: Vector, elbow: Vector, end: Vector) -> list[Vector]:
    """Plan outline of the beam along start-elbow-end (2D), counter-clockwise, its outer elbow corner cut off."""
    d1, d2 = (elbow - start).normalized(), (end - elbow).normalized()
    l1, l2 = Vector((-d1.y, d1.x)), Vector((-d2.y, d2.x))
    half = BEAM_W / 2
    mitre = (l1 + l2) * (half / (1 + l1.dot(l2)))
    outer = elbow + mitre
    return [start - l1 * half, elbow - mitre, end - l2 * half, end + l2 * half, outer + d2 * ELBOW_CUT,
            outer - d1 * ELBOW_CUT, start + l1 * half]


def clear_decals_under(frame: Matrix) -> None:
    """Delete the Artemis decal faces the mount's foot plate covers (the long side vent and two panel bolts)."""
    to_foot = frame.inverted()
    for ob in bpy.data.objects:
        if ob.type != 'MESH' or not ob.name.startswith("Decals_"):
            continue
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        covered = []
        for face in bm.faces:
            p = to_foot @ (ob.matrix_world @ face.calc_center_median())
            if abs(p.x - DRUM_R) < 0.08 and abs(p.y) < FOOT_LEN / 2 and abs(p.z - MOUNT_Z) < FOOT_H / 2:
                covered.append(face)
        if covered:
            bmesh.ops.delete(bm, geom=covered, context='FACES')
            bm.to_mesh(ob.data)
        bm.free()


def build_radome_mount(col, parent, slab_back: float) -> None:
    """The radome's mount: a bolted foot plate on the right drum half in place of its long side vent, and a beam
    from it straight out, then forward through an elbow to the round plate on the radome's back (slab_back is
    that plate's rear face, y). The foot's frame has +X leaving the drum radially."""
    frame = Matrix.Translation((0, AXIS_Y, 0)) @ Matrix.Rotation(math.pi + math.radians(MOUNT_DEG), 4, 'Z')
    clear_decals_under(frame)
    out = (frame.to_3x3() @ Vector((1, 0, 0))).to_2d()
    axis = Vector((0.0, AXIS_Y))
    elbow = axis + out * (RADOME_X / out.x)
    outline = beam_outline(Vector((RADOME_X, slab_back - 0.01)), elbow, axis + out * (DRUM_R + FOOT_T / 2 - 0.01))
    bm = bmesh.new()
    add_prism(bm, [(p.x, p.y, MOUNT_Z - BEAM_H / 2) for p in outline], (0, 0, 1), BEAM_H)
    finalize(bm, "Az_RadomeArm", col, "PaintedMetal_Colorable", parent, bevel=0.012)
    bm = bmesh.new()
    add_box(bm, FOOT_T, FOOT_LEN, FOOT_H, (DRUM_R, 0, MOUNT_Z))
    bm.transform(frame)
    finalize(bm, "Az_RadomeMountBase", col, "PaintedMetal_VeryDark", parent, bevel=0.008)
    bolts = bmesh.new()
    for y in (0.05 - FOOT_LEN / 2, FOOT_LEN / 2 - 0.05):
        for z in (0.05 - FOOT_H / 2, FOOT_H / 2 - 0.05):
            add_bolt(bolts, (DRUM_R + FOOT_T / 2, y, MOUNT_Z + z), (1, 0, 0), 0.025, 0.012)
    bolts.transform(frame)
    for x in (-0.165, 0.165):
        for z in (-0.165, 0.165):
            add_bolt(bolts, (RADOME_X + x, slab_back, RADOME_Z + z), (0, 1, 0), 0.025, 0.012)
    finalize(bolts, "Az_RadomeBolts", col, "Metal_Dull", parent, recalc=False)


def move_sensor() -> None:
    """Move the Artemis sensor pair to the same spot on the left drum half and enlarge it about its base centre.
    The change goes into the mesh data, so the objects keep unit scale."""
    parts = [bpy.data.objects[name] for name in SENSOR]
    corners = [ob.matrix_world @ Vector(c) for ob in parts for c in ob.bound_box]
    lo = Vector((min(p[i] for p in corners) for i in range(3)))
    hi = Vector((max(p[i] for p in corners) for i in range(3)))
    pivot = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z))
    target = Vector((-pivot.x, pivot.y, pivot.z))
    move = Matrix.Translation(target) @ Matrix.Scale(SENSOR_SCALE, 4) @ Matrix.Translation(-pivot)
    for ob in parts:
        ob.data.transform(ob.matrix_world.inverted() @ move @ ob.matrix_world)
        ob.data.update()
    size = (hi - lo) * SENSOR_SCALE
    print("APOLLO sensor at x %.2f y %.2f z %.2f, size %.2f x %.2f x %.2f" % (*target, *size))


def build_azimuth(col, parent, elevation):
    parts = build_rotor(col, parent)
    parts.append(build_saddle(col, parent))
    build_breech_pit(parts, parent, elevation)
    build_mantlet(col, elevation)
    build_radome(col, parent)
    move_sensor()
