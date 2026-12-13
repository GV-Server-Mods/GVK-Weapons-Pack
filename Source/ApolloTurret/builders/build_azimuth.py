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
                    finalize, add_box, add_cyl, add_prism, loft_loops, offset_poly)
from decals import (BOLT, DARK_BANDS, DARK_DETAILS, DETAILS, DL, HAZARD, HAZARD_PAIRS, KEYED_BORE, LONG_RECESS,
                    LIGHT_BANDS, LIGHT_DETAILS, PILL_SLOT, RECT_VENT, SEAM_U_PER_M, SEAM_W, SIGNS, THIN_W, Decals,
                    line_piece)
from panels import CORNER
from revolved import ConePatch, Revolved, wrap_uv

ROTOR_R = 1.235             # inside the gear's tooth roots, so the teeth show from above
SADDLE_TOP = Z_BORE - 0.62
DRUM = "Receiver_Core"      # the Artemis drum (gunhouse) halves and their floor, on the azimuth part
COLLAR_SEAMS = (32.5, 92.5, 147.5)          # upright seams, degrees each way from the front; the pit is behind
# Version B's cone takes its seams from the drum above it (the owner: "follow the seams on the barrel body of the
# gun rather than 5 arbitrary mismatched panels"): the drum has a belt seam 0.115 m above its foot, upright seams
# at 29.7 and 150.3 degrees each way, bolts just inside its belts about 3.7 degrees in from the upright seams.
CONE_SEGS = 90                              # 4 degree facets: every upright seam and bolt below is on a facet's middle
CONE_SEAMS = (30.0, 70.0, 110.0, 150.0)     # upright seams each way from the front: under the drum's, two between
BELT_TOP, BELT_FOOT = 0.115, 0.15           # belt seams, metres along the slope below the top and above the lip
PANEL_BOLT = 0.045                          # the footplate's bolt size (the owner's pick)
BOLT_IN = (0.08, 0.045)                     # a bolt in each panel corner: metres from the upright seam (the drum's
                                            # 3.7 degrees) and from the belt
PULL_LENGTH = 0.45                          # a #36 pull recess at mid-height on the front side of each upright seam,
                                            # its wide edge on the seam, as the footplate lays #36 beside its seams
VENT = (0.068, 0.160, 24.0, (-1, 0, 1), 0.22)  # the drum's slanted slots (Atlas3 #15), three centred low on each
                                            # side's middle panel: width, length, tilt (top toward the front), facets
                                            # from the panel's middle (each on a facet's middle), metres above the
                                            # foot belt. Four would sit off the middle: an even group's middle is a
                                            # facet's edge
LIP_R, LIP_H, LIP_CHAMFER = 1.755, 0.07, 0.012     # the lip round the cone's foot (the owner: "a small lip at the
                                                   # bottom edge of the cone with a hazard stripe decal")
STRIPE_H = 0.04
STRIPE_STRETCH = 1.5                        # the stripes laid half as long again as the piece's own 45 degrees, so
                                            # they read as stripes, not a dotted line, on a band this narrow
STRIPE_CLEAR = 0.005                        # the stripe runs round to under the breech pit's walls, which end about
                                            # 0.2 m above the lip (the owner: "run the stripe right to the slot"), and
                                            # stops this far short of each
CHANNEL_HALF_W = 0.545      # the drum's central channel, where the breech pitches
PIT_HALF_W = CHANNEL_HALF_W + 0.002     # the breech pit cut through the turning parts under it
# Radome, as on the old Apollo: a drum at the rear, a cone narrowing forward to a flat grey face.
RADOME_R = 0.875
RADOME_FACE_R = 0.44
RADOME_CONE_LEN, RADOME_DRUM_LEN = 0.49, 0.56
RADOME_INNER_X = -1.12      # the radome's near side; the gun and the drum ahead of its middle stay inside 0.90
RADOME_X = RADOME_INNER_X - RADOME_R   # axis of the cone (gun's right = -X)
RADOME_Z = Z_BORE + 0.27    # 6 cm lower than first placed, so the arm can meet its middle with a flat foot plate on
                            # the drum's upright wall (the owner's pick of three, 2026-12-13)
RADOME_Y_FRONT = 0.38       # the cone's front edge, 1.00 m ahead of the drum front; the radome's rear is 0.05 m
                            # behind it
RADOME_SEGS = 48
RADOME_PHASE = 180.0 / RADOME_SEGS          # half a facet: a facet's middle at the top, the sides and the bottom
# Radome angles in degrees: 0 the top, -90 the outboard side, 90 the inboard side; its heights run rearward (+Y).
RADOME_FRAME = (Matrix.Translation((RADOME_X, 0.0, RADOME_Z)) @ Matrix.Rotation(-math.pi / 2, 4, 'X')
                @ Matrix.Translation((0.0, -AXIS_Y, 0.0)))
# Its panel lines are the dark decal variant on its fixed white (the owner's pick: "Keep fixed white, dark seams").
RADOME_SEAMS = (45.0, 135.0)                # four seams, each way from the top, on facet middles: the outboard
                                            # side's middle is a panel's middle, the service hatch (the owner, of
                                            # eight: "way too many radial seam lines on that radome")
RADOME_REAR_BELT = 0.10                     # the drum's belt seam, metres ahead of its rear end. At the front the
                                            # seams run on from the cone over the edge onto the drum, one line each
                                            # (the owner, of cone seams that stopped at the edge and drum seams behind
                                            # a belt: "they STILL don't connect with the barrel portion")
RADOME_BEVEL = 0.006                        # the shell's bevel: a seam crosses the cone's edge onto the drum on it
CONE_BELT = 0.14                            # the cone's belt, metres up the slope from its front edge, where its
                                            # seams start
DRUM_FRONT = 0.015                          # the drum's front edge with its bevel: the hatch's pulls are centred
                                            # between it and the rear belt
RADOME_BOLT_IN = 0.045                      # a bolt in each panel's corners, this far from the cone's belt and the
                                            # drum's rear belt and one facet from the seams
REAR_COVER = (0.60, 0.55)                   # the rear face's round cover: its seam's radius, and its eight bolts',
                                            # four in line with the drum's seams
RADOME_SLAB = (0.36, 0.016, 0.008)          # the front, as on the old Apollo's screenshots: a plain grey slab this
                                            # radius, an 8 cm white margin of the cone's front face round it, standing
                                            # this far proud, its front edge chamfered this far, which shows as the
                                            # bright rim round the old face (the owner: "more of a slab rather than a
                                            # clamp plate"; "the slab is too large, too thick, and needs the 4 notches
                                            # around it", of one flush with the cone's edge, 3 cm thick)
SLAB_NOTCH = 0.025                          # the four notches: the slab's facet at the top, the bottom and each side
                                            # (between the seams) cut this deep, straight in
SLAB_RING_IN = 0.06                         # the dark line inside the rim: a seam ring this far in from the slab's
                                            # edge, clear of the notches
HATCH = -90.0
HATCH_PORTS = (10.0, 0.145, 0.13)           # two round ports (Atlas3 #10): degrees each way from the hatch's middle,
                                            # metres behind the drum's front edge, across
HATCH_VENT = 0.22                           # a rectangular vent hole (Atlas3 #38's opening) lying along the drum
                                            # on the hatch's middle facet, this long, its height following the piece
                                            # (0.076 m), its rear end butted against the rear belt (the owner: "move
                                            # it left so it is butted up against the seam")
                                            # (the owner: "remove the 3 angled pill vents, I want a rectangular
                                            # looking vent hole")
HATCH_PULL = 0.32                           # a #36 pull on each of the hatch's seams, reaching into it
DRUM_R = 1.245              # the Artemis drum (gunhouse) radius at the height of its side vents
# The radome's mount: a foot plate on the right drum half where its long side vent was, a beam straight out from
# it and an elbow forward to the round plate on the radome's back.
MOUNT_DEG = 15.0            # the foot's place on the drum, forward of the gun's right
MOUNT_Z = RADOME_Z          # the beam level with the radome's middle (the owner: "the arm is too low")
FOOT_LEN, FOOT_H, FOOT_T = 0.50, 0.30, 0.05     # along the drum, tall, thick: its top stays under z 0.86, where the
                                                # drum's wall turns in to its top chamfer
BEAM_W, BEAM_H = 0.24, 0.24
ELBOW_CUT = 0.10            # the elbow's outer corner is cut off this far along each leg
MOUNT_BOLT = (0.20, 0.10)   # the foot plate's bolts, metres along the drum and up from its middle
BACK_BOLT = (0.17, 0.12)    # the back plate's bolts, metres across and up from the radome's axis, either side of the
                            # beam, which meets the plate in its middle
ARM_SEAM_END = 0.015        # the beam's seams stop this far short of each edge, clear of its 12 mm bevels
ARM_JOINT = 0.03            # the elbow is a corner piece: a seam round each leg this far beyond the inner corner
ARM_BOLT_Z = 0.07           # two bolts on the corner piece's cut-off face, this far above and below its middle
MANTLET_R = 0.58
# The Artemis sensor pair, moved from the right drum half's top to the left one's and doubled in size.
SENSOR = ("Receiver_SensorAperture", "Receiver_SensorHoods", "Receiver_SensorHousing", "Receiver_SensorScanner",
          "Receiver_SensorYoke", "Receiver_ShinyHardware")
SENSOR_SCALE = 2.0


def radome_surface(r0: float, y0: float, r1: float, y1: float) -> Revolved:
    """A surface about the radome's axis, radius r0 at y0 to r1 at y1, on the shell's facets."""
    return Revolved(r0, y0, r1, y1, RADOME_SEGS, RADOME_PHASE, RADOME_FRAME)


def radome_profile():
    """(y, radius) front to rear: cone, drum, rear chamfer."""
    y0 = RADOME_Y_FRONT
    y1 = y0 + RADOME_CONE_LEN
    y2 = y1 + RADOME_DRUM_LEN
    return [(y0, RADOME_FACE_R), (y1, RADOME_R), (y2, RADOME_R), (y2 + 0.03, RADOME_R - 0.04)]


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


def cone_surfaces() -> tuple[Revolved, Revolved]:
    """Version B's cone above its lip's ledge, and the lip's upright face."""
    whole = Revolved(CONE_BOTTOM_R, CONE_BOTTOM, ROTOR_R, ROTOR_TOP - TURNING_PLATE_H, CONE_SEGS)
    ledge = CONE_BOTTOM + LIP_H + LIP_CHAMFER
    cone = Revolved(whole.radius((ledge - whole.z0) / (whole.z1 - whole.z0)), ledge, whole.r1, whole.z1, CONE_SEGS)
    return cone, Revolved(LIP_R, CONE_BOTTOM, LIP_R, CONE_BOTTOM + LIP_H, CONE_SEGS)


def cone_shell(cone: Revolved, lip: Revolved, col, parent):
    """The cone on its lip: the lip's upright face, a 45 degree chamfer and a flat ledge in to the cone."""
    chamfered = Revolved(LIP_R - LIP_CHAMFER, cone.z0, LIP_R - LIP_CHAMFER, cone.z0, CONE_SEGS)
    bm = bmesh.new()
    loft_loops(bm, [lip.ring(0), lip.ring(1), chamfered.ring(0), cone.ring(0), cone.ring(1)])
    return finalize(bm, "Az_Cone", col, ["PaintedMetal_Colorable", "PaintedMetal_VeryDark"], parent, bevel=0.01)


def cone_decals(cone: Revolved, lip: Revolved, dec: Decals) -> None:
    """Version B's cone: one frame of belt seams round the top and the foot, closed by the rearmost upright seams
    beside the breech pit, the other upright seams between the belts; a bolt in each panel corner, a #36 pull
    recess on the front side of each upright seam, the drum's slanted vent slots on each side's middle panel, the
    drive's stencil on the front panel and a hazard stripe round the lip."""
    top, foot = 1 - BELT_TOP / cone.slant, BELT_FOOT / cone.slant
    rear = CONE_SEAMS[-1]
    ConePatch(cone, -rear, rear).loop(dec, [(0, foot), (1, foot), (1, top), (0, top)], cut=CORNER)
    mid, half = (foot + top) / 2, PULL_LENGTH / 2 / cone.slant
    for deg in CONE_SEAMS:
        for hand in (1, -1):
            if deg != rear:
                cone.path(dec, [(hand * deg, foot), (hand * deg, top)])
            cone.recess(dec, hand * deg, mid - half, mid + half, hand * (deg - 10.0), LONG_RECESS)
    edges = [-d for d in reversed(CONE_SEAMS)] + list(CONE_SEAMS)
    for d0, d1 in zip(edges, edges[1:]):
        corner_bolts(cone, dec, d0, d1, (foot, top))
    for hand in (1, -1):
        side_vent(cone, dec, hand * (CONE_SEAMS[1] + CONE_SEAMS[2]) / 2, foot + VENT[4] / cone.slant, hand)
    cone.text(dec, 0.0, top - (BOLT_IN[1] + 0.07) / cone.slant, "AZIMUTH DRIVE", 0.05)
    hazard_stripe(lip, dec)


def corner_bolts(cone: Revolved, dec: Decals, d0: float, d1: float, belts: tuple[float, float]) -> None:
    """A bolt in each corner of the cone panel from d0 to d1, as far from the upright seams at the top as at the
    foot."""
    across, up = BOLT_IN
    foot, top = belts
    for t in (foot + up / cone.slant, top - up / cone.slant):
        turn = math.degrees(across / cone.radius(t))
        for deg in (d0 + turn, d1 - turn):
            cone.bolt(dec, deg, t, PANEL_BOLT)


def side_vent(surface: Revolved, dec: Decals, middle: float, t: float, hand: int, material: str = DETAILS,
              scale: float = 1.0) -> None:
    """The drum's three slanted slots, each on its own facet, tops leaning toward the front."""
    width, length, tilt, offsets, _ = VENT
    width, length = width * scale, length * scale
    slope = surface.rim(middle, 1) - surface.rim(middle, 0)
    for offset in offsets:
        deg = middle + hand * offset * surface.step
        nrm = surface.facet_normal(surface.facet(deg))
        u_dir, turn = surface.tangent(deg) * hand, tilt         # u along the facet toward the rear
        if nrm.cross(u_dir).dot(slope) < 0:                     # keep the slot's V up the slope
            u_dir, turn = -u_dir, -tilt
        dec.quad(material, surface.point(deg, t), nrm, u_dir, width, length, PILL_SLOT, turn)


def hazard_stripe(lip: Revolved, dec: Decals) -> None:
    """Yellow and black stripes round the lip's face, one quad per facet, the stripes running on unbroken from
    facet to facet, round the front from under one wall of the breech pit's slot to under the other."""
    u0, v0, u1, v1 = HAZARD
    span = (u1 - u0) / HAZARD_PAIRS                   # one stripe pair along U
    pair_len = STRIPE_H * STRIPE_STRETCH * (u1 - u0) / (v1 - v0) / HAZARD_PAIRS     # its length on the lip
    t0, t1 = 0.5 - STRIPE_H / LIP_H / 2, 0.5 + STRIPE_H / LIP_H / 2
    end = 180.0 - math.degrees(math.asin((PIT_HALF_W + STRIPE_CLEAR) / LIP_R))
    run = 0.0
    for k in range(lip.facet(-end), lip.facet(end) + 1):
        a, b = max(lip.edge(k), -end), min(lip.edge(k + 1), end)
        if b <= a:
            continue
        pts = [lip.point(a, t0), lip.point(b, t0), lip.point(b, t1), lip.point(a, t1)]
        u_a = u0 + (run / pair_len % 1.0) * span
        u_b = u_a + (pts[1] - pts[0]).length / pair_len * span
        dec.face(SIGNS, pts, [(u_a, v0), (u_b, v0), (u_b, v1), (u_a, v1)], lip.facet_normal(k))
        run += (pts[1] - pts[0]).length


def build_rotor(col, parent):
    """The turning plate and what carries it: a short collar on the fixed ring (A) or the cone that stands on the
    footplate's ring (B). Returns the parts."""
    plate_bottom = ROTOR_TOP - TURNING_PLATE_H
    parts = [turning_plate(col, parent)]
    dec = Decals()
    if VERSION == "B":
        cone, lip = cone_surfaces()
        parts.append(cone_shell(cone, lip, col, parent))
        wrap_uv(parts[-1], cone)
        cone_decals(cone, lip, dec)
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
    pit.half_width = PIT_HALF_W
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


def build_mantlet(col, elevation):
    """Dark belly under the breech, round about the trunnion axis so it clears the saddle at every elevation."""
    arc = [math.radians(200 + 140 * i / 12) for i in range(13)]
    profile = [(AXIS_Y + MANTLET_R * math.cos(a), Z_BORE + MANTLET_R * math.sin(a)) for a in arc]
    bm = bmesh.new()
    loft_loops(bm, [[(x, y, z) for y, z in profile] for x in (-0.48, 0.48)])
    finalize(bm, "El_MantletBelly", col, "PaintedMetal_VeryDark", elevation, bevel=0.008)


def build_radome(col, parent):
    """The radome's white shell, the grey slab on its front and the round plate on its back, its mount, and their
    decals."""
    bm = bmesh.new()
    loft_loops(bm, [radome_surface(r, y, r, y).ring(0) for y, r in radome_profile()])
    finalize(bm, "Az_RadomeShell", col, "PlasticWhite", parent, bevel=RADOME_BEVEL, smooth_deg=25.0)
    bm = bmesh.new()
    loft_loops(bm, slab_loops())
    finalize(bm, "Az_RadomeFace", col, "PaintedMetal_Darker", parent, bevel=0.003, smooth_deg=25.0)
    rear_y = RADOME_Y_FRONT + RADOME_CONE_LEN + RADOME_DRUM_LEN
    bm = bmesh.new()
    add_cyl(bm, 0.30, 0.26, 0.05, (RADOME_X, rear_y + 0.055, RADOME_Z), 'Y', RADOME_SEGS)
    finalize(bm, "Az_RadomeBackPlate", col, "PaintedMetal_VeryDark", parent, bevel=0.004)
    dec = Decals()
    radome_decals(dec)
    build_radome_mount(col, parent, rear_y + 0.08, dec)
    dec.finish("Radome_", col, parent, smooth=True)


def radome_dir(deg: float) -> Vector:
    """The unit direction of radome degree deg in the radome's plane, as Revolved.rim lays it."""
    a = math.radians(deg - 90.0)
    return Vector((math.cos(a), math.sin(a)))


def slab_outline() -> list[Vector]:
    """The front slab's outline in the radome's plane, counter-clockwise: its facet corners, the facet at the top,
    the bottom and each side notched by two corners straight in."""
    r, step = RADOME_SLAB[0], 360.0 / RADOME_SEGS
    pts: list[Vector] = []
    for k in range(RADOME_SEGS):
        a = RADOME_PHASE + k * step
        pts.append(radome_dir(a) * r)
        if (k + 1) % (RADOME_SEGS // 4) == 0:
            inward = radome_dir(a + step / 2) * SLAB_NOTCH
            pts += [radome_dir(a) * r - inward, radome_dir(a + step) * r - inward]
    return pts


def slab_loops() -> list[list[Vector]]:
    """The slab's rings back to front. Its side starts 1 cm inside the cone, so its back is hidden and never lies
    on the cone's front face."""
    _, proud, chamfer = RADOME_SLAB
    outline = slab_outline()
    inset = [Vector(p) for p in offset_poly(outline, chamfer)]
    y0 = RADOME_Y_FRONT
    rows = ((outline, y0 + 0.01), (outline, y0 - proud + chamfer), (inset, y0 - proud))
    return [[RADOME_FRAME @ Vector((p.x, AXIS_Y + p.y, y)) for p in pts] for pts, y in rows]


def radome_point(deg: float, r: float, y: float) -> Vector:
    return radome_surface(r, y, r, y).rim(deg, 0)


def radome_decals(dec: Decals) -> None:
    """A seam ring inside the front slab's rim; four seams from a belt on the cone over its edge and along the drum
    to its rear belt; a bolt in each panel's corners and eight round a cover on the rear face;
    the outboard panel made a service hatch."""
    y1 = RADOME_Y_FRONT + RADOME_CONE_LEN
    y2 = y1 + RADOME_DRUM_LEN
    cone = radome_surface(RADOME_FACE_R, RADOME_Y_FRONT, RADOME_R, y1)
    drum = radome_surface(RADOME_R, y1, RADOME_R, y2)
    cap_y, (cover_r, cover_bolt_r) = y2 + 0.03, REAR_COVER
    rear = radome_surface(cover_r + 0.1, cap_y, cover_r, cap_y)        # outer edge first: faces rearward
    seams = [-d for d in reversed(RADOME_SEAMS)] + list(RADOME_SEAMS)
    face_y, ring_r = RADOME_Y_FRONT - RADOME_SLAB[1], RADOME_SLAB[0] - SLAB_RING_IN
    face = radome_surface(ring_r - 0.05, face_y, ring_r, face_y)        # inner edge first: faces forward
    belt = CONE_BELT / cone.slant
    back = 1 - RADOME_REAR_BELT / drum.slant
    face.path(dec, [(-180.0, 1.0), (180.0, 1.0)], material=DARK_BANDS)        # the dark slab's own variant
    for surface, t in ((cone, belt), (drum, back), (rear, 1.0)):
        surface.path(dec, [(-180.0, t), (180.0, t)], material=LIGHT_BANDS)
    edge_belt(cone, drum, dec)
    for deg in seams:
        over_edge(cone, drum, dec, deg, belt, back)
    for k in range(8):
        dec.bolt(radome_point(45.0 * k, cover_bolt_r, cap_y), (0, 1, 0), PANEL_BOLT, LIGHT_DETAILS)
    for d0, d1 in zip(seams, seams[1:] + [seams[0] + 360.0]):
        for surface, t in ((cone, belt + RADOME_BOLT_IN / cone.slant), (drum, back - RADOME_BOLT_IN / drum.slant)):
            for deg in (d0 + surface.step, d1 - surface.step):
                surface.bolt(dec, deg, t, PANEL_BOLT, LIGHT_DETAILS)
    hatch(drum, dec, seams)


def over_edge(cone: Revolved, drum: Revolved, dec: Decals, deg: float, start: float, end: float) -> None:
    """One seam from start up the cone, over the bevel of its edge onto the drum and along it to end: a run on each
    face, meeting where the bevel meets the cone and the drum."""
    on_cone, on_drum = 1 - RADOME_BEVEL / cone.slant, RADOME_BEVEL / drum.slant
    cone.path(dec, [(deg, start), (deg, on_cone)], material=LIGHT_BANDS)
    bevel = cone.facet_normal(cone.facet(deg)) + drum.facet_normal(drum.facet(deg))
    dec.seam([cone.point(deg, on_cone), drum.point(deg, on_drum)], bevel.normalized(), material=LIGHT_BANDS)
    drum.path(dec, [(deg, on_drum), (deg, end)], material=LIGHT_BANDS)


def edge_belt(cone: Revolved, drum: Revolved, dec: Decals) -> None:
    """A belt centred on the cone's edge onto the drum (the owner: "a seam centered on that edge between the barrel
    and the cone transition"), folded over the shell's bevel there: per facet a strip on the cone, one on the bevel
    and one on the drum, sharing the line's width by their length across it. The folds are mitred, so the strips
    meet without a crack."""
    on_cone, on_drum = 1 - RADOME_BEVEL / cone.slant, RADOME_BEVEL / drum.slant
    chord = (cone.rim(cone.edge(0), on_cone) - drum.rim(drum.edge(0), on_drum)).length
    rest = (SEAM_W - chord) / 2
    rows = ((cone, on_cone - rest / cone.slant), (cone, on_cone), (drum, on_drum),
            (drum, on_drum + rest / drum.slant))
    u0, v0, _, v1 = line_piece(LIGHT_BANDS)
    across = (v0, v0 + (v1 - v0) * rest / SEAM_W, v1 - (v1 - v0) * rest / SEAM_W, v1)
    for k in range(RADOME_SEGS):
        a, b = cone.edge(k), cone.edge(k + 1)
        on_cone_n, on_drum_n = cone.facet_normal(k), drum.facet_normal(k)
        bevel_n = (on_cone_n + on_drum_n).normalized()
        normals = (on_cone_n, bevel_n, on_drum_n)
        row_normals = ((on_cone_n, on_cone_n), (on_cone_n, bevel_n), (bevel_n, on_drum_n), (on_drum_n, on_drum_n))
        lifted = [[mitred_lift(s.rim(d, t), *pair) for d in (a, b)] for (s, t), pair in zip(rows, row_normals)]
        length = (cone.rim(b, on_cone) - cone.rim(a, on_cone)).length * SEAM_U_PER_M
        ua, ub = u0 + k * length, u0 + (k + 1) * length
        for j in range(3):
            (pa, pb), (qa, qb) = lifted[j], lifted[j + 1]
            dec.face(LIGHT_BANDS, [pa, pb, qb, qa],
                     [(ua, across[j]), (ub, across[j]), (ub, across[j + 1]), (ua, across[j + 1])], normals[j], lift=0.0)


def mitred_lift(p: Vector, n1: Vector, n2: Vector) -> Vector:
    """p lifted DL off both faces meeting at it: off a fold between faces with normals n1 and n2, along their
    mean."""
    mean = (n1 + n2).normalized()
    return p + mean * (DL / mean.dot(n1))


def hatch(drum: Revolved, dec: Decals, seams: list[float]) -> None:
    """The outboard panel: two round ports ahead, a rectangular vent hole behind them and a #36 pull on each of
    its seams, reaching into it."""
    spread, at, size = HATCH_PORTS
    for side in (1, -1):
        drum.wrapped(dec, DARK_DETAILS, HATCH + side * spread, at / drum.slant, (size, size), KEYED_BORE)
    u0, v0, u1, v1 = RECT_VENT
    along = drum.rim(HATCH, 1) - drum.rim(HATCH, 0)
    vent_t = 1 - (RADOME_REAR_BELT + (SEAM_W + HATCH_VENT) / 2) / drum.slant
    dec.quad(DARK_DETAILS, drum.point(HATCH, vent_t), drum.facet_normal(drum.facet(HATCH)), along,
             HATCH_VENT, HATCH_VENT * (v1 - v0) / (u1 - u0), RECT_VENT)
    mid = (DRUM_FRONT + RADOME_DRUM_LEN - RADOME_REAR_BELT) / 2 / drum.slant
    half = HATCH_PULL / 2 / drum.slant
    for seam in (max(d for d in seams if d < HATCH), min(d for d in seams if d > HATCH)):
        drum.recess(dec, seam, mid - half, mid + half, HATCH, LONG_RECESS)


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


def build_radome_mount(col, parent, slab_back: float, dec: Decals) -> None:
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
    mount_decals(dec, frame, outline, slab_back)


def mount_decals(dec: Decals, frame: Matrix, outline: list[Vector], slab_back: float) -> None:
    """Bolts round the foot plate's corners and the radome's back plate, clear of the beam; the beam's elbow made
    a corner piece, a seam round each leg beside it and two bolts on its cut-off face."""
    out = frame.to_3x3() @ Vector((1, 0, 0))
    for y in (MOUNT_BOLT[0], -MOUNT_BOLT[0]):
        for z in (MOUNT_BOLT[1], -MOUNT_BOLT[1]):
            dec.bolt(frame @ Vector((DRUM_R + FOOT_T / 2, y, MOUNT_Z + z)), out, PANEL_BOLT, DARK_DETAILS)
    for x in (BACK_BOLT[0], -BACK_BOLT[0]):
        for z in (BACK_BOLT[1], -BACK_BOLT[1]):
            dec.bolt(Vector((RADOME_X + x, slab_back, RADOME_Z + z)), (0, 1, 0), PANEL_BOLT, DARK_DETAILS)
    inner, cut = outline[1], (outline[4] + outline[5]) / 2
    d1, d2 = (outline[1] - outline[0]).normalized(), (outline[2] - outline[1]).normalized()
    top, bottom, end = MOUNT_Z + BEAM_H / 2, MOUNT_Z - BEAM_H / 2, ARM_SEAM_END
    for d, near in ((d1, inner - d1 * ARM_JOINT), (d2, inner + d2 * ARM_JOINT)):
        side = Vector((-d.y, d.x))                  # toward the leg's outer side
        far = near + side * BEAM_W
        for z, nrm in ((top, (0, 0, 1)), (bottom, (0, 0, -1))):
            dec.seam([at_height(near + side * end, z), at_height(far - side * end, z)], nrm)
        for p, nrm in ((near, -side), (far, side)):
            dec.seam([at_height(p, bottom + end), at_height(p, top - end)], nrm.to_3d())
    corner = (cut - inner).normalized().to_3d()
    for z in (ARM_BOLT_Z, -ARM_BOLT_Z):
        dec.bolt(at_height(cut, MOUNT_Z + z), corner, BOLT, DETAILS)


def at_height(p: Vector, z: float) -> Vector:
    return Vector((p.x, p.y, z))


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
