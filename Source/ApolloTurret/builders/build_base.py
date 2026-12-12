"""The Apollo's fixed base: footplate (build_plate), eight-sided pedestal, toothed ring and the drive inside it.

Follows docs/design/apollo-turret/concept-sheet-base-only.png. Real geometry only where the sheet shows depth
(the pedestal's planes, the foot channel, the latch wedges, the teeth, the drive parts); every panel outline, seam,
bolt, slot and label is a decal.
"""
import math
from dataclasses import dataclass
import bmesh
from mathutils import Vector
from common import (AXIS_Y, BASE_TOP, PED_TOP, PEDESTAL, add_box, add_cyl, add_prism, add_tube, circle, finalize,
                    loft_closed, loft_loops, octagon_xy, offset_poly, Face)
from build_plate import Footprint, build_plate
from decals import DARK_DETAILS, KEYED_BORE, Decals, chamfered

UP = Vector((0, 0, 1))


@dataclass
class Foot:
    """The pedestal foot's size on the deck."""
    length: float
    width: float


# The top keeps the toothed ring's size in every variant; common.PEDESTAL (env APOLLO_PEDESTAL) picks the foot.
PEDESTALS = {"sheet": Foot(3.45, 3.20), "stage1": Foot(3.51, 3.51), "long380": Foot(3.80, 3.10),
             "long410": Foot(4.10, 3.00), "long440": Foot(4.40, 2.90)}
HEAD = (1.30, 1.31, 0.52, 0.56)     # half width, half length, half side flat, half end flat
END_FLAT_GROWTH = 0.2               # how much of the side flare the end flats' width takes up
CHANNEL_OUT = 0.20                  # dark channel around the foot, sunk into the deck

GEAR_R_ROOT, GEAR_R_TIP, GEAR_TEETH = 1.25, 1.31, 100
RIM_H, TEETH_H, FLANGE_H, RACE_H = 0.07, 0.12, 0.04, 0.03
RING_R_IN, FLANGE_R_IN = 1.10, 1.03

FLAT_PANEL = [(0.10, 0.07), (0.20, 0.07), (0.27, 0.19), (0.73, 0.19), (0.80, 0.07), (0.90, 0.07), (0.90, 0.93),
              (0.70, 0.93), (0.66, 0.86), (0.34, 0.86), (0.30, 0.93), (0.10, 0.93)]
DIAG_PANEL = [(0.10, 0.07), (0.90, 0.07), (0.90, 0.55), (0.76, 0.70), (0.76, 0.93), (0.10, 0.93)]   # s from the side flat
FRONT_PANEL = [(0.24, 0.06), (0.76, 0.06), (0.76, 0.38), (0.89, 0.53), (0.89, 0.94), (0.77, 0.94), (0.75, 0.89),
               (0.25, 0.89), (0.23, 0.94), (0.11, 0.94), (0.11, 0.53), (0.24, 0.38)]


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


def flat_panel(dec, face):
    dec.seam(chamfered(face.poly(FLAT_PANEL), 0.012), face.nrm, closed=True)
    dec.seam([face.at(0.38, 0.225), face.at(0.62, 0.225)], face.nrm, width=0.012)
    for s, t in ((0.155, 0.13), (0.845, 0.13), (0.155, 0.87), (0.845, 0.87)):
        dec.bolt(face.at(s, t), face.nrm)


def diag_panel(dec, face, mirrored):
    def st(s, t):
        return face.at(1 - s if mirrored else s, t)
    up = face.at(0.5, 1) - face.at(0.5, 0)
    dec.seam(chamfered([st(s, t) for s, t in DIAG_PANEL], 0.012), face.nrm, closed=True)
    for s in (0.155, 0.845):
        dec.slot(st(s, 0.40), face.nrm, up, 0.20, 0.028)
    dec.slot(st(0.43, 0.895), face.nrm, st(1, 0.9) - st(0, 0.9), 0.16, 0.028)
    for s, t in ((0.17, 0.13), (0.83, 0.13), (0.17, 0.87)):
        dec.bolt(st(s, t), face.nrm)


def front_panel(dec, face):
    up = face.at(0.5, 1) - face.at(0.5, 0)
    dec.seam(chamfered(face.poly(FRONT_PANEL), 0.012), face.nrm, closed=True)
    dec.text(face.at(0.575, 0.83), face.nrm, up, "AZIMUTH DRIVE", 0.035)
    for s in (0.17, 0.83):
        dec.slot(face.at(s, 0.74), face.nrm, up, 0.13, 0.028)
        dec.bolt(face.at(s, 0.60), face.nrm)
    for s in (0.33, 0.67):
        dec.slot(face.at(s, 0.21), face.nrm, up, 0.11, 0.026)
        dec.bolt(face.at(s, 0.11), face.nrm)


def latch_wedges(col, parent):
    """Two wedge brackets at the foot of the front and of the rear flat, standing in the channel."""
    foot = [Vector(p) for p in ped_ring(0, BASE_TOP - 0.02)]
    bm = bmesh.new()
    for i in (2, 6):
        a, b = foot[i], foot[i + 1]
        along = (b - a).normalized()
        out = along.cross(UP)
        for s in (0.2, 0.8):
            p = a.lerp(b, s)
            wedge = [p - out * 0.10, p + out * 0.15, p - out * 0.10 + UP * 0.21]
            loft_loops(bm, [[q + along * k for q in wedge] for k in (-0.07, 0.07)])
    finalize(bm, "Base_PedestalLatches", col, "PaintedMetal_Darker", parent, bevel=0.012, bevel_segments=2)


def build_pedestal(col, parent):
    bm = bmesh.new()
    loft_loops(bm, [ped_ring(0, BASE_TOP - 0.02), ped_ring(1, PED_TOP)])
    finalize(bm, "Base_Pedestal", col, "PaintedMetal_Colorable", parent, bevel=0.025, bevel_segments=3)
    latch_wedges(col, parent)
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
    dec.finish("Pedestal_", col, parent)


def tooth_ring(r_root, r_tip, teeth, z, centre=(0.0, AXIS_Y)):
    pts = []
    step = 2 * math.pi / teeth
    for k in range(teeth):
        for frac, r in ((0.0, r_root), (0.10, r_tip), (0.50, r_tip), (0.60, r_root)):
            a = (k + frac) * step
            pts.append((centre[0] + r * math.cos(a), centre[1] + r * math.sin(a), z))
    return pts


def bolt_circle(dec, radius, z, count, size, start_deg=0.0, sweep_deg=360.0):
    for k in range(count):
        a = math.radians(start_deg + sweep_deg * k / count)
        dec.bolt((radius * math.cos(a), AXIS_Y + radius * math.sin(a), z), UP, size, DARK_DETAILS)


def build_gear(col, parent, z0=PED_TOP):
    """The toothed ring on a dark rim with a bolted flange on top; the teeth show from above and from the side."""
    z1 = z0 + RIM_H
    z2 = z1 + TEETH_H
    top = z2 + FLANGE_H
    bm = bmesh.new()
    loft_closed(bm, [tooth_ring(RING_R_IN, RING_R_IN, GEAR_TEETH, z1), tooth_ring(GEAR_R_ROOT, GEAR_R_TIP, GEAR_TEETH, z1),
                     tooth_ring(GEAR_R_ROOT, GEAR_R_TIP, GEAR_TEETH, z2), tooth_ring(RING_R_IN, RING_R_IN, GEAR_TEETH, z2)])

    def steel(f):
        c = f.calc_center_median()
        return 1 if math.hypot(c.x, c.y - AXIS_Y) > GEAR_R_ROOT + 0.005 else 0
    finalize(bm, "Base_BullGear", col, ["BlackMetal", "PaintedMetal_VeryDark"], parent, smooth_deg=20.0,
             mat_index_fn=steel)
    bm = bmesh.new()
    add_cyl(bm, GEAR_R_TIP - 0.02, GEAR_R_TIP - 0.02, RIM_H + 0.01, (0, AXIS_Y, z0 + (RIM_H - 0.01) / 2), 'Z', 96)
    add_tube(bm, FLANGE_R_IN, GEAR_R_ROOT, z2, top, 96)
    finalize(bm, "Base_BullGearRims", col, "PaintedMetal_VeryDark", parent, bevel=0.006, bevel_segments=2)
    bm = bmesh.new()
    add_tube(bm, 1.17, 1.23, top, top + RACE_H, 96)
    finalize(bm, "Base_BearingRace", col, "BlackMetal", parent)
    dec = Decals()
    bolt_circle(dec, 1.10, top, 12, 0.07)
    build_drive(col, parent, dec, z1)
    dec.finish("Drive_", col, parent)


def arc(radius, z, start_deg, end_deg, steps):
    return [(radius * math.cos(math.radians(a)), AXIS_Y + radius * math.sin(math.radians(a)), z)
            for a in (start_deg + (end_deg - start_deg) * k / steps for k in range(steps + 1))]


def build_drive(col, parent, dec, floor):
    """The drive inside the ring, all of it under the turning plate: hub, bolted C-plate, motor and two pinions.
    Rear of the axis is +Y; the C-plate opens to the rear where the motor and pinions sit."""
    dark, steel = bmesh.new(), bmesh.new()
    add_prism(dark, arc(0.98, floor, 150, 390, 40) + arc(0.56, floor, 390, 150, 40), UP, 0.05)
    bolt_circle(dec, 0.77, floor + 0.05, 9, 0.06, 165, 236.25)
    for bm, radius, height, segs in ((steel, 0.565, 0.08, 48), (dark, 0.41, 0.12, 48), (steel, 0.245, 0.16, 32)):
        add_cyl(bm, radius, radius, height, (0, AXIS_Y, floor + height / 2), 'Z', segs)
    bolt_circle(dec, 0.49, floor + 0.08, 8, 0.05, 22.5)
    bolt_circle(dec, 0.33, floor + 0.12, 12, 0.035)
    dec.quad(DARK_DETAILS, (0, AXIS_Y, floor + 0.16), UP, (1, 0, 0), 0.40, 0.40, KEYED_BORE)

    motor_y = AXIS_Y + 0.77
    for radius, length, x in ((0.16, 0.50, 0.0), (0.175, 0.07, -0.25), (0.175, 0.07, 0.25), (0.11, 0.07, -0.31),
                              (0.11, 0.07, 0.31)):
        add_cyl(steel, radius, radius, length, (x, motor_y, floor), 'X', 32)
    for side in (1, -1):
        centre = (side * 0.60, AXIS_Y + 0.59)
        loft_loops(steel, [tooth_ring(0.135, 0.18, 12, z, centre) for z in (floor, floor + 0.06)])
        add_cyl(steel, 0.09, 0.09, 0.09, (centre[0], centre[1], floor + 0.045), 'Z', 24)
        add_cyl(dark, 0.05, 0.05, 0.11, (centre[0], centre[1], floor + 0.055), 'Z', 16)
    add_box(dark, 0.22, 0.22, 0.04, (0, AXIS_Y - 0.78, floor + 0.07))
    add_cyl(steel, 0.05, 0.05, 0.03, (0, AXIS_Y - 0.78, floor + 0.105), 'Z', 16)
    finalize(dark, "Base_DriveDark", col, "PaintedMetal_VeryDark", parent, bevel=0.006)
    finalize(steel, "Base_DriveSteel", col, "Metal_Dull", parent, bevel=0.005, smooth_deg=40.0)


def build_base(col, parent):
    build_plate(col, parent, footprint())
    build_pedestal(col, parent)
    build_gear(col, parent)
