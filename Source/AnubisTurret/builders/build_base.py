"""The Anubis's fixed base: footplate (footplate: the plate and its shroud) and, in version A, the eight-sided
pedestal with the toothed ring on top of it; in version B only the toothed ring, on the footplate under the turning
cone (build_azimuth).

After docs/design/anubis-turret/concept-sheet-base-only.png (an AI drawing, not to scale: it sets the look, not
sizes). Real geometry only where the sheet shows depth: the pedestal's planes, the channel round its foot, two
hollow latch clasps and the ring, which is a plain disc. Every panel outline, pocket, bolt, tick and label is a
decal, and so are the ring's teeth.
"""
import math
from dataclasses import dataclass
import bmesh
from mathutils import Vector
from common import (AXIS_Y, BASE_TOP, CONE_BOTTOM, FOOT_CHANNEL_R, FOOT_RING_R, FOOT_RING_SINK, FOOT_TEETH_CLEAR,
                    PED_TOP, PEDESTAL,
                    VERSION, add_cyl, finalize, loft_closed, loft_loops, octagon_xy, offset_poly, Face)
from build_plate import CHANNEL_DEPTH, FLOOR_LINE_GAP, SUNK, Footprint
from footplate import build_footplate
from decals import DARK_BANDS, GEAR_BAND, THIN_W, Decals
from panels import FlatPatch, diag_panel, flat_panel, front_panel

UP = Vector((0, 0, 1))
THIN = THIN_W


@dataclass
class Foot:
    """The pedestal foot's size on the deck."""
    length: float
    width: float


# The top keeps the toothed ring's size in every variant; common.PEDESTAL (env ANUBIS_PEDESTAL) picks the foot.
PEDESTALS = {"sheet": Foot(3.60, 3.34), "stage1": Foot(3.51, 3.51), "long380": Foot(3.80, 3.10),
             "long410": Foot(4.10, 3.00), "long440": Foot(4.40, 2.90)}
HEAD = (1.36, 1.37, 0.54, 0.58)     # half width, half length, half side flat, half end flat
END_FLAT_GROWTH = 0.2               # how much of the side flare the end flats' width takes up
CHANNEL_OUT = 0.12                  # dark channel round the foot, sunk into the deck

GEAR_R, GEAR_H, GEAR_SEGS = 1.34, 0.23, 96      # the ring: a plain disc
TEETH = 8                                       # the band decal's blocks per repeat
TOOTH_ASPECT = (GEAR_BAND[2] - GEAR_BAND[0]) / TEETH / (GEAR_BAND[3] - GEAR_BAND[1])     # a block's spacing over
                                                # the band's height, unstretched (Atlas4 is square): the owner's
                                                # pick, "This also looks better", over blocks squeezed 3 times
RACE_H = 0.03
TURNING_PLATE_R = 1.235                         # build_azimuth.ROTOR_R: what covers the disc's top
FOOT_RING_SEGS = 100                            # version B's thin ring under the cone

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
    if VERSION == "B":
        # no channel of its own: the cone turns over the footplate's dark ring, which is sunk (build_plate.SUNK),
        # with a line round the toothed ring on its floor
        return Footprint(front=FOOT_CHANNEL_R, rear=FOOT_CHANNEL_R, channel=[],
                         floor_line=FOOT_RING_R + FLOOR_LINE_GAP)
    foot = [(x, y) for x, y, _ in ped_ring(0, 0)]
    _, ay, _, _ = pedestal_dims()
    return Footprint(front=ay + CHANNEL_OUT, rear=ay + CHANNEL_OUT, channel=offset_poly(foot, -CHANNEL_OUT))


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
        patch = FlatPatch(face, mirrored=i in (3, 7))
        if i == 6:
            front_panel(dec, patch)
        elif i % 2 == 0:
            flat_panel(dec, patch)
        else:
            diag_panel(dec, patch)
        if i != 6:
            dec.seam([face.at(0.03, 0.03), face.at(0.97, 0.03)], face.nrm, width=THIN)
    channel_slots(dec)
    dec.finish("Pedestal_", col, parent)


def rim_point(radius, angle, z):
    return Vector((radius * math.cos(angle), AXIS_Y + radius * math.sin(angle), z))


@dataclass
class Ring:
    """The toothed ring: where it stands, its size, the teeth band's height on its rim (from, to) and the radius of
    the turning part on its top; None when that part hides the whole top."""
    z0: float
    height: float
    radius: float
    segs: int
    band: tuple[float, float]
    covered_r: float | None = None


def build_gear(col, parent, ring):
    """The toothed ring: a plain disc whose rim carries the vanilla gear band decal (Atlas4 cell 6, a band of
    raised square blocks), with the same band on the part of its top that shows round the turning part."""
    z0, radius = ring.z0, ring.radius
    top = z0 + ring.height
    bm = bmesh.new()
    add_cyl(bm, radius, radius, ring.height + 0.01, (0, AXIS_Y, z0 + (ring.height - 0.01) / 2), 'Z', ring.segs)
    if ring.covered_r is not None:
        add_cyl(bm, ring.covered_r - 0.005, ring.covered_r - 0.005, RACE_H, (0, AXIS_Y, top + RACE_H / 2), 'Z',
                ring.segs)
    finalize(bm, "Base_BullGear", col, "PaintedMetal_VeryDark", parent, bevel=0.008, bevel_segments=2)
    dec = Decals()
    u0, v0, u1, v1 = GEAR_BAND
    step = 2 * math.pi / ring.segs
    z_lo, z_hi = ring.band
    teeth = round(2 * math.pi * radius / ((z_hi - z_lo) * TOOTH_ASPECT))     # whole blocks round the ring
    for k in range(ring.segs):
        a, b = k * step, (k + 1) * step
        ua, ub = (u0 + (u1 - u0) * i * teeth / ring.segs / TEETH for i in (k, k + 1))
        uvs = [(ua, v0), (ub, v0), (ub, v1), (ua, v1)]
        outward = rim_point(1.0, (a + b) / 2, 0) - Vector((0, AXIS_Y, 0))
        dec.face(DARK_BANDS, [rim_point(radius, a, z_lo), rim_point(radius, b, z_lo), rim_point(radius, b, z_hi),
                              rim_point(radius, a, z_hi)], uvs, outward)
        if ring.covered_r is not None:
            r_in, r_out = ring.covered_r + 0.002, radius - 0.012
            dec.face(DARK_BANDS, [rim_point(r_in, a, top), rim_point(r_in, b, top), rim_point(r_out, b, top),
                                  rim_point(r_out, a, top)], uvs, UP)
    dec.finish("Gear_", col, parent, smooth=True)


def foot_ring():
    """Version B's ring: from the floor of the footplate's sunk dark ring up into the cone's foot band, teeth
    from deck level up."""
    z0 = BASE_TOP - SUNK + 0.01     # build_gear starts the disc 0.01 below z0: on the sunk floor
    top = CONE_BOTTOM + FOOT_RING_SINK
    return Ring(z0, top - z0, FOOT_RING_R, FOOT_RING_SEGS, (BASE_TOP + 0.002, CONE_BOTTOM - FOOT_TEETH_CLEAR))


def build_base(col, parent):
    build_footplate(col, parent, footprint())
    if VERSION == "B":
        build_gear(col, parent, foot_ring())
        return
    build_pedestal(col, parent)
    build_gear(col, parent, Ring(PED_TOP, GEAR_H, GEAR_R, GEAR_SEGS, (PED_TOP + 0.045, PED_TOP + GEAR_H - 0.035),
                                 TURNING_PLATE_R))
