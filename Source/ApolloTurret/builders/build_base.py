"""The Apollo's fixed base: footplate (build_plate), eight-sided pedestal and the toothed ring on top of it.

After docs/design/apollo-turret/concept-sheet-base-only.png (an AI drawing, not to scale: it sets the look, not
sizes). Real geometry only where the sheet shows depth: the pedestal's planes, the channel round its foot, two
hollow latch clasps and the ring, which is a plain disc. Every panel outline, pocket, bolt, tick and label is a
decal, and so are the ring's teeth.
"""
import math
from dataclasses import dataclass
import bmesh
from mathutils import Vector
from common import (AXIS_Y, BASE_TOP, PED_TOP, PEDESTAL, add_cyl, finalize, loft_closed, loft_loops, octagon_xy,
                    offset_poly, Face)
from build_plate import CHANNEL_DEPTH, Footprint, build_plate
from decals import DARK_BANDS, GEAR_BAND, THIN_W, Decals

UP = Vector((0, 0, 1))
THIN = THIN_W


@dataclass
class Foot:
    """The pedestal foot's size on the deck."""
    length: float
    width: float


# The top keeps the toothed ring's size in every variant; common.PEDESTAL (env APOLLO_PEDESTAL) picks the foot.
PEDESTALS = {"sheet": Foot(3.60, 3.34), "stage1": Foot(3.51, 3.51), "long380": Foot(3.80, 3.10),
             "long410": Foot(4.10, 3.00), "long440": Foot(4.40, 2.90)}
HEAD = (1.36, 1.37, 0.54, 0.58)     # half width, half length, half side flat, half end flat
END_FLAT_GROWTH = 0.2               # how much of the side flare the end flats' width takes up
CHANNEL_OUT = 0.12                  # dark channel round the foot, sunk into the deck

GEAR_R, GEAR_H, GEAR_SEGS = 1.34, 0.23, 96      # the ring: a plain disc
TEETH_PER_SEGMENT = 2                           # the band decal carries eight teeth per repeat: 192 teeth
RACE_R, RACE_H = 1.23, 0.03
TURNING_PLATE_R = 1.235                         # build_azimuth.ROTOR_R: what covers the disc's top

FLAT_PANEL = [(0.10, 0.07), (0.20, 0.07), (0.27, 0.19), (0.73, 0.19), (0.80, 0.07), (0.90, 0.07), (0.90, 0.93),
              (0.70, 0.93), (0.66, 0.86), (0.34, 0.86), (0.30, 0.93), (0.10, 0.93)]
DIAG_PANEL = [(0.10, 0.07), (0.90, 0.07), (0.90, 0.55), (0.76, 0.70), (0.76, 0.93), (0.10, 0.93)]   # s from the side flat
FRONT_PANEL = [(0.22, 0.10), (0.78, 0.10), (0.78, 0.38), (0.89, 0.53), (0.89, 0.88), (0.77, 0.88), (0.72, 0.94),
               (0.28, 0.94), (0.23, 0.88), (0.11, 0.88), (0.11, 0.53), (0.22, 0.38)]


def pedestal_dims(name=PEDESTAL):
    """The foot's (half width, half length, half side flat, half end flat); the diagonal faces stay flat because
    the foot's diagonal edges run parallel to the head's."""
    foot = PEDESTALS[name]
    ax_h, ay_h, hs_h, hf_h = HEAD
    ax, ay = foot.width / 2, foot.length / 2
    ratio = (ay_h - hs_h) / (ax_h - hf_h)
    hf = hf_h + END_FLAT_GROWTH * (ax - ax_h)
    return ax, ay, ay - ratio * (ax - hf), hf


def flank_angles(name=PEDESTAL):
    """(side, front and back) flank angles in degrees from vertical."""
    ax, ay, _, _ = pedestal_dims(name)
    height = PED_TOP - BASE_TOP
    return math.degrees(math.atan2(ax - HEAD[0], height)), math.degrees(math.atan2(ay - HEAD[1], height))


def ped_ring(t, z, name=PEDESTAL):
    """The pedestal's outline at fraction t from foot (0) to head (1)."""
    dims = [f + (h - f) * t for f, h in zip(pedestal_dims(name), HEAD)]
    return octagon_xy(*dims, z)


def footprint():
    foot = [(x, y) for x, y, _ in ped_ring(0, 0)]
    _, ay, _, _ = pedestal_dims()
    return Footprint(front=ay + CHANNEL_OUT, rear=ay + CHANNEL_OUT, channel=offset_poly(foot, -CHANNEL_OUT))


def face_axes(face):
    """(across, up) unit directions on a pedestal face."""
    return (face.at(1, 0.5) - face.at(0, 0.5)).normalized(), (face.at(0.5, 1) - face.at(0.5, 0)).normalized()


def flat_panel(dec, face):
    """A side or rear flat: notched double outline, a thin line in each notch, four bolts, two edge ticks."""
    across, up = face_axes(face)
    outline = face.poly(FLAT_PANEL)
    dec.loop(outline, face.nrm, cut=0.012)
    dec.loop(outline, face.nrm, inset=0.03, width=THIN)
    dec.tick(face.at(0.5, 0.895), face.nrm, across, 0.22)
    dec.tick(face.at(0.5, 0.13), face.nrm, across, 0.36)
    for s, t in ((0.165, 0.15), (0.835, 0.15), (0.165, 0.85), (0.835, 0.85)):
        dec.bolt(face.at(s, t), face.nrm)
    for s in (0.05, 0.95):
        dec.tick(face.at(s, 0.5), face.nrm, up, 0.16)


def diag_panel(dec, face, mirrored):
    """A diagonal face: stepped double outline, a slim tick along each edge, a tab tick, three bolts."""
    def st(s, t):
        return face.at(1 - s if mirrored else s, t)
    across, _ = face_axes(face)
    outline = [st(s, t) for s, t in DIAG_PANEL]
    dec.loop(outline, face.nrm, cut=0.012)
    dec.loop(outline, face.nrm, inset=0.03, width=THIN)
    for s in (0.185, 0.815):
        dec.tick(st(s, 0.38), face.nrm, st(s, 0.5) - st(s, 0.3), 0.20, 0.014)
    dec.tick(st(0.43, 0.965), face.nrm, across, 0.14)
    for s, t in ((0.19, 0.15), (0.81, 0.15), (0.19, 0.85)):
        dec.bolt(st(s, t), face.nrm)


def front_panel(dec, face):
    """The front flat: keyhole double outline with a raised tab, label, a seam across its waist, two low ticks, and
    the label strip between the clasps at the foot."""
    _, up = face_axes(face)
    outline = face.poly(FRONT_PANEL)
    dec.loop(outline, face.nrm, cut=0.012)
    dec.loop(outline, face.nrm, inset=0.03, width=THIN)
    dec.text(face.at(0.60, 0.80), face.nrm, up, "AZIMUTH DRIVE", 0.035)
    dec.seam([face.at(0.255, 0.38), face.at(0.745, 0.38)], face.nrm, width=THIN)
    for s in (0.31, 0.69):
        dec.tick(face.at(s, 0.24), face.nrm, up, 0.09, 0.014)
    strip = face.poly([(0.34, 0.022), (0.66, 0.022), (0.66, 0.072), (0.34, 0.072)])
    dec.loop(strip, face.nrm, cut=0.008, width=0.008)
    dec.text(face.at(0.5, 0.047), face.nrm, up, "TRAVERSE LOCK", 0.02)


def latch_clasps(col, parent):
    """Two low hollow clasps at the foot of the front flat, standing in the channel."""
    foot = [Vector(p) for p in ped_ring(0, BASE_TOP - CHANNEL_DEPTH)]
    a, b = foot[6], foot[7]
    along = (b - a).normalized()
    out = along.cross(UP)
    bm = bmesh.new()
    for s in (0.25, 0.75):
        centre = a.lerp(b, s) + out * 0.05

        def rect(half_w, half_d, z):
            return [centre + along * sx * half_w + out * sy * half_d + UP * z
                    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        loft_closed(bm, [rect(0.03, 0.035, 0.0), rect(0.065, 0.075, 0.0), rect(0.065, 0.075, 0.09),
                         rect(0.03, 0.035, 0.09)])
    finalize(bm, "Base_PedestalClasps", col, "PaintedMetal_VeryDark", parent, bevel=0.012, bevel_segments=3)


def channel_slots(dec):
    """A lighter outlined insert in the channel at each side flat and at the rear flat."""
    foot = [Vector(p) for p in ped_ring(0, BASE_TOP - CHANNEL_DEPTH + 0.006)]
    for i in (0, 2, 4):
        a, b = foot[i], foot[i + 1]
        along = (b - a).normalized()
        dec.outlined_slot((a + b) / 2 + along.cross(UP) * (CHANNEL_OUT / 2), UP, along, 0.55, 0.05)


def build_pedestal(col, parent):
    bm = bmesh.new()
    loft_loops(bm, [ped_ring(0, BASE_TOP - CHANNEL_DEPTH), ped_ring(1, PED_TOP)])
    finalize(bm, "Base_Pedestal", col, "PaintedMetal_Colorable", parent, bevel=0.02, bevel_segments=3)
    latch_clasps(col, parent)
    lo, hi = ped_ring(0, BASE_TOP), ped_ring(1, PED_TOP)
    dec = Decals()
    for i in range(8):
        j = (i + 1) % 8
        face = Face(lo[i], lo[j], hi[i], hi[j])
        if i == 6:
            front_panel(dec, face)
        elif i % 2 == 0:
            flat_panel(dec, face)
        else:
            diag_panel(dec, face, mirrored=i in (3, 7))
        if i != 6:
            dec.seam([face.at(0.03, 0.03), face.at(0.97, 0.03)], face.nrm, width=THIN)
    channel_slots(dec)
    dec.finish("Pedestal_", col, parent)


def rim_point(radius, angle, z):
    return Vector((radius * math.cos(angle), AXIS_Y + radius * math.sin(angle), z))


def build_gear(col, parent, z0=PED_TOP):
    """The toothed ring: a plain disc whose rim carries the vanilla gear band decal (Atlas4 cell 6, a band of
    raised square blocks), with the same band on the part of its top that shows round the turning plate."""
    top = z0 + GEAR_H
    bm = bmesh.new()
    add_cyl(bm, GEAR_R, GEAR_R, GEAR_H + 0.01, (0, AXIS_Y, z0 + (GEAR_H - 0.01) / 2), 'Z', GEAR_SEGS)
    add_cyl(bm, RACE_R, RACE_R, RACE_H, (0, AXIS_Y, top + RACE_H / 2), 'Z', GEAR_SEGS)
    finalize(bm, "Base_BullGear", col, "PaintedMetal_VeryDark", parent, bevel=0.008, bevel_segments=2)
    dec = Decals()
    u0, v0, u1, v1 = GEAR_BAND
    step = 2 * math.pi / GEAR_SEGS
    z_lo, z_hi = z0 + 0.045, top - 0.035
    r_in, r_out = TURNING_PLATE_R + 0.002, GEAR_R - 0.012
    for k in range(GEAR_SEGS):
        a, b = k * step, (k + 1) * step
        ua, ub = (u0 + (u1 - u0) * i * TEETH_PER_SEGMENT / 8 for i in (k, k + 1))
        uvs = [(ua, v0), (ub, v0), (ub, v1), (ua, v1)]
        outward = rim_point(1.0, (a + b) / 2, 0) - Vector((0, AXIS_Y, 0))
        dec.face(DARK_BANDS, [rim_point(GEAR_R, a, z_lo), rim_point(GEAR_R, b, z_lo), rim_point(GEAR_R, b, z_hi),
                              rim_point(GEAR_R, a, z_hi)], uvs, outward)
        dec.face(DARK_BANDS, [rim_point(r_in, a, top), rim_point(r_in, b, top), rim_point(r_out, b, top),
                              rim_point(r_out, a, top)], uvs, UP)
    dec.finish("Gear_", col, parent)


def build_base(col, parent):
    build_plate(col, parent, footprint())
    build_pedestal(col, parent)
    build_gear(col, parent)
