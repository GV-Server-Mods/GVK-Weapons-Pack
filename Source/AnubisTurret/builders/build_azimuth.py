"""New azimuth parts of the Anubis: the turning plate under the drum on its collar (version A) or cone (version B),
the drum's floor between its halves, and the conical radome on the gun's right.

The radome rides the azimuth part: it bolts to the right drum half, which turns but does not pitch. On the
elevation part it would hang outside the drum halves (the supports) and its arm would have to pass through the
drum wall as the gun pitches.
"""
import math
import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_line_line
from dataclasses import dataclass
from breech_pit import LINER, Profile, carve_pit, cut_pit, measure_pit, pit_outline
from build_plate import HalfSpace, Round
from common import (AXIS_Y, CONE_BOTTOM, CONE_BOTTOM_R, ROTOR_BOTTOM, ROTOR_TOP, TURNING_PLATE_H, VERSION, Z_BORE,
                    ARTEMIS_GUN, finalize, add_box, add_cyl, add_prism, loft_loops, offset_poly, unique)
from decals import (ACCESS_HATCH, ACCESS_PANEL, BOLT, CAUTION_MOVING, DARK_BANDS, DARK_DETAILS, DETAILS, DL,
                    HANDLE_POCKET, HATCH_CHAMFER, HATCH_CUT, HATCH_RECESS, HATCH_SLOT, HAZARD, HAZARD_PAIRS, HINGE, KEYED_BORE,
                    LINE_RECESS, LONG_RECESS, OVER_SEAM, VENT_COVER, faceted,
                    LIGHT_BANDS, LIGHT_DETAILS, PILL_SLOT, RECT_VENT, SEAM_U_PER_M, SEAM_W, SEAMS, SIGNS,
                    STEEL_DETAILS, THIN_CORNER_CUT, THIN_W, BOLT_CLEAR, Decals, line_piece, line_width)
from import_gun import KEEN_V, SEAM_DECALS
from revolved import ConePatch, Revolved, wrap_uv
from sensor_pod import sensor_pod

ROTOR_R = 1.235             # inside the gear's tooth roots, so the teeth show from above
PIT_TOP = Z_BORE - 0.57     # what the gun sweeps below this height is cut away as the breech pit
# The drum's floor between its halves, rebuilt closed: the Artemis's is an open shell 9 cm over the turning plate,
# so where the breech pit cuts it, and round the flange its saddle post left, it showed its inside (the owner:
# "missing and inverted textures letting me see inside parts that are not meant to be seen", 2026-12-13).
CHANNEL_FLOOR = (Z_BORE - 0.97, 0.935)      # its top, as the Artemis's; its front edge's radius round the turning
                                            # axis, as the Artemis's lip
DRUM = "Receiver_Core"      # the Artemis drum (gunhouse) halves and their floor, on the azimuth part
COLLAR_SEAMS = (32.5, 92.5, 147.5)          # upright seams, degrees each way from the front; the pit is behind
# Version B's cone takes its seams from the drum above it (the owner: "follow the seams on the barrel body of the
# gun rather than 5 arbitrary mismatched panels"): the drum has a belt seam 0.08 m above its foot, upright seams
# at 28 and 152 degrees each way, bolts just inside its belts about 3.7 degrees in from the upright seams (import_gun
# moves the Artemis's lines to 5 cm from the drum's edges, as the cone's).
CONE_TOP = ROTOR_TOP - TURNING_PLATE_H
CONE_SEGS = 90                              # 4 degree facets: every bolt below is on a facet's middle
CONE_SEAMS = (28.0, 90.0)                   # the clamp columns each way from the front (the upright seams until h70):
                                            # under the drum's seams, and about halfway to the pit's (the owner: "too
                                            # repetitive")
PIT_FRAME = 0.045                           # the lines up beside the breech pit, from the foot belt to the top belt,
                                            # parallel to its walls and this far outside them, 5 cm along the face
                                            # (4.8 at the foot) as every line from its edge, 1.4 cm short of the
                                            # drum's 152 degree seams at the top (the owner: "needs to work around the
                                            # gun pit better")
BELT_IN = 0.05                              # the panels' tops and feet (the belts until h70), metres along the
                                            # slope from the cone's top edge and from the ring (the owner: "reach
                                            # closer to the top and bottom edges of the cone (and be evenly spaced
                                            # from top to bottom too)")
BOLT_IN = (0.08, BOLT / 2 + SEAM_W / 2 + BOLT_CLEAR)   # a bolt in each panel corner: metres from its side
                                            # (the drum's 3.7 degrees) and from its top or foot
# Each pair of panels carries its own detail: the front an access hatch, those beside it the drum's vent slots, the
# rear ones two steel ports and a #36 pull on their front side.
FRONT_HATCH = 0.113                         # the hatch's foot, metres above the foot belt: it stood midway between
                                            # that belt and the drive's stencil, and stayed when the belt came back
                                            # 3.7 cm higher, as the vents and ports did
PULL_LENGTH = 0.45
VENT = (0.068, 0.1447, 24.0, (-1.5, -0.5, 0.5, 1.5), 0.183)  # the drum's four slanted slots (Atlas3 #15) on the
                                            # panel's middle, a facet's edge: width, length (the piece's own 110 x
                                            # 234 px, as the drum's now are: 160 stretched it 11%), tilt (top toward
                                            # the front), facets from the middle (each on a facet's middle), metres
                                            # above the foot belt
PORTS = (122.0, (0.283, 0.523), 0.13)         # round ports (Atlas3 #10, steel) on the rear panels: the facet middle
                                            # nearest theirs, metres above the foot belt, size
# The foot ring: a separate metal band clamped round the cone's foot, its face upright and RING_OUT out from the
# cone's at its top, its back RING_BACK inside the cone (the owner: "that ring should look like a separate metal
# part rather than grafted onto the cone", then "the stripe plate outer edge should also be vertical"), deep enough to
# floor the foot clamps' pockets. Above it the cone's panels stop where a foot belt ran and overhang an
# undercut, a vertical wall UNDERCUT_IN behind their foot edge, so the ring's flat top is a ledge for the foot clamps
# to stand on (the owner, 2026-12-14: "The cone panels should have a small overhang, then the warning strip plate
# sticks out a little further, and that gives a horizontal face for these lower brackets to attach to", then of a
# 7.5 cm ring under a lip: "the stripe plate sticks out too far now", "undercut a few CM back from the face of the
# cone (and have a vertical face)", marked over the foot belt; 12 mm was once "a little too far", before the undercut).
RING_H, RING_OUT, RING_BACK = 0.08, 0.046, 0.12  # 3.3 cm out, then 1 cm more for prouder foot clamps (the owner)
                                                 # and 3 mm over the clamps' buried feet
UNDERCUT_IN = 0.04
UNDERCUT_CLEAR = 0.012                      # the panels' foot edge this far under the panel lines' ends, clear of
                                            # its bevel
UNDERCUT_MAT = "PaintedMetal_Darker"
UNDERCUT_SINK = 0.002                       # its wall's foot this far into the ring, so no two faces lie on one
                                            # another
UNDERCUT_BACK = 0.03                        # the wall's thickness
RING_MAT = "Metal_Dull"                     # (the owner: "maybe chrome or a brighter metallic texture", then
                                            # "metal dull" of chrome, shiny and dull metal)
RING_BEVEL = 0.003
STRIPE_H = 0.06                             # the foot band's hazard stripe at the piece's own 45 degrees, 60 mm
                                            # tall (the owner's pick of 40 and 60 mm, "This looks better"); it was
                                            # 40 mm stretched 1.5 times along, which the skill's keen_check flags
# The breech pit's lining as plates, every line closed or running from edge to edge (the owner, of loose seams on
# it: "lazy and incomplete, lines just arbitrarily end, they're all the same and its boring"). Seams cross the floor
# where it passes from the drum's floor to the turning plate and from that to the cone, the second running on along
# both walls, with a row of bolts in the turning plate's band between them.
# Below, each wall is one plate with an access panel, and the floor two: the upper, under the gun's rear end as it
# swings down, with a CAUTION MOVING PARTS sign (its two hazard bands gone, the owner: "I dont like those two extra
# warning hazard stripes inside the gun pit"), the lower with a drain grate. The wider cone (common.FOOTPRINT) adds a
# third, level at the foot, too short for the grate.
PIT_INSET = 0.05                            # the plates' outlines this far inside their edges and the seams
PIT_BOLT_IN = 0.045                         # a bolt this far inside an outline's corners
PIT_EDGE_BEVEL = 0.01                       # a seam ends this short of an edge the part's bevel rounds off
PIT_MIN_PLATE = 0.25                        # a stretch of floor shorter than this (the lip at the cone's face) stays
                                            # plain
BAND_BOLTS = (5, 0.10, 0.08)                # the band's bolts across the floor, and how far the rows stop from the
                                            # walls (from the floor on the walls) and from the band's rim
PIT_SIGN = 0.30                             # the sign (Atlas2 #17) across, its height from the piece
PIT_GRATE = 0.34                            # the drain grate (Atlas3 #22, square vent cover) across
WALL_PANEL = (0.20, 0.04)                   # the access panel (Atlas3 #33): tall, its top this far under the outline
CHANNEL_HALF_W = 0.545      # the drum's central channel, where the breech pitches
PIT_HALF_W = CHANNEL_HALF_W + 0.002     # the breech pit cut through the turning parts under it
# Radome, as on the Aryx turret: a drum at the rear, a cone narrowing forward to a flat grey face.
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
# Its fixed white shell's panel lines: LIGHT_BANDS (decals.py).
RADOME_SEAMS = (45.0, 135.0)                # four seams, each way from the top, on facet middles: the outboard
                                            # side's middle is a panel's middle, the service hatch (the owner, of
                                            # eight: "way too many radial seam lines on that radome")
RADOME_REAR_BELT = 0.10                     # the drum's belt seam, metres ahead of its rear end. At the front the
                                            # seams run on from the cone over the edge onto the drum, one line each
                                            # (the owner, of cone seams that stopped at the edge and drum seams behind
                                            # a belt: "they STILL don't connect with the barrel portion")
RADOME_BEVEL = 0.006                        # the shell's bevel: a seam crosses the cone's edge onto the drum on it
KNEE = 0.002                                # the radome seams' runs turn down to the bevel this far before their
                                            # points' bases (over_edge)
CONE_BELT = 0.14                            # the cone's belt, metres up the slope from its front edge, where its
                                            # seams start
DRUM_FRONT = 0.015                          # the drum's front edge with its bevel: the hatch's pulls are centred
                                            # between it and the rear belt
RADOME_BOLT_IN = 0.045                      # a bolt in each panel's corners, this far from the cone's belt and the
                                            # drum's rear belt and one facet from the seams
REAR_COVER = (0.60, 0.55)                   # the rear face's round cover: its seam's radius, and its eight bolts',
                                            # four in line with the drum's seams
RADOME_SLAB = (0.36, 0.016, 0.008)          # the front, as on the Aryx turret's screenshots: a plain grey slab this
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
FOOT_LEN, FOOT_T = 0.50, 0.05  # along the drum, thick
FOOT_Z = (-0.27, 0.15)      # the foot plate's bottom and top, metres from MOUNT_Z: its top stays under z 0.86, where
                            # the drum's wall turns in to its top chamfer; it reaches down past the beam to take the
                            # conduits' fittings (the drum's wall is upright from z 0.30 to 0.82 there)
BEAM_W, BEAM_H = 0.24, 0.24
ELBOW_CUT = 0.10            # the elbow's outer corner is cut off this far along each leg
ELBOW_ROUND = 0.035         # and both corners of the cut rounded in 3 facets from this far back along each face, the
                            # size the beam's bevel came out there (the owner's pick from h43_preview_rounds.png)
MOUNT_BOLT = (0.20, 0.05)   # the foot plate's bolts, metres along the drum from its middle and in from its top and
                            # bottom
PRONG_REACH = 0.02          # a line's free end this close to a pitching slab (Prongs_Hull) at rest runs on to it
PRONG_GAP = 0.0005          # left between the run-on end and the slab
PRONG_STEP = 0.0005         # the run on is searched this finely for the slab coming first under the line,
PRONG_LIFT = 0.0002         # looking down from this far under the line's face
PRONG_DEPTH = 0.01          # and this far
BACK_BOLT = (0.17, 0.12)    # the back plate's bolts, metres across and up from the radome's axis, either side of the
                            # beam, which meets the plate in its middle
ARM_BEVEL = 0.012           # the beam's edge bevel; its rings fold over it
ARM_JOINT = 0.03            # the elbow is a corner piece: a ring round each leg this far past the last of the elbow's
                            # corners on that leg (the inner corner or the start of the outer cut-off)
ARM_COLLAR = 0.044          # a ring round the beam this far from each plate it enters: Keen's inset for a ring near
                            # a part's end, 2.4 line widths (the owner, of a ring on each leg by the elbow, each
                            # stopping short of the beam's edges: "dumbass random seams on the radome arm, looks
                            # bad, incomplete, do better")
ARM_BOLT_IN = (BOLT / 2 + SEAM_W / 2 + BOLT_CLEAR, 0.07)   # a pair of bolts beside each ring on the beam's top and
                                # sides, on the side of the panel between the leg's rings: metres from the ring and
                                # from the face's middle (0.045 from the 16 mm line; the
                                # owner, of two on the corner piece's cut-off face: "put the bolts in more logical
                                # places next to the seams")
# Conduits under the beam carry power and data to the radome (the owner: "power conduit running underneath the arm so
# it looks like data and electrical connections to the radome"), with a fitting at each end and clamps on the way.
CONDUITS = ((0.0, 0.032, 0), (0.062, 0.018, 1), (-0.062, 0.018, 1))  # a power conduit between two data cables:
                                # metres across from the beam's middle, radius, material slot
CONDUIT_MATS = ["PaintedMetal_VeryDark", "Rubber"]
CONDUIT_DROP = 0.044        # their middles below the beam's bottom: a clamp's 12 mm above the power conduit
CONDUIT_BEND = 0.15         # the middle conduit's bend radius round the elbow
CONDUIT_SEGS, CONDUIT_ARC_STEPS = 16, 8
CLAMP = (0.04, 0.012, 0.015, 0.02)  # a clamp in each leg's panel and one under the corner piece: its length along
                                # the conduits, and how far it reaches under them and past the outer ones, its
                                # bottom corners' chamfer
FITTING = (0.016, 0.012, 0.014, 0.035)  # at each end a round flange on the plate this much wider than its conduit
                                # and this thick, then a hex gland nut this much wider at its corners and this long
FITTING_SIDE_SHORT = 0.004      # the data cables' flanges and nuts this much shorter than the power conduit's, which
                                # they overlap: level with its, their caps flickered (z-fight scan, h76)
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
    return finalize(bm, name, col, ["PaintedMetal_Colorable", LINER], parent, bevel=0.01)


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


def cone_radius(z: float) -> float:
    return CONE_BOTTOM_R + (ROTOR_R - CONE_BOTTOM_R) * (z - CONE_BOTTOM) / (CONE_TOP - CONE_BOTTOM)


def on_cone(z0: float, z1: float, out: float = 0.0) -> Revolved:
    """Version B's cone from height z0 to z1, moved out metres square to its slope."""
    rise = CONE_TOP - CONE_BOTTOM
    shift = out * math.hypot(ROTOR_R - CONE_BOTTOM_R, rise) / rise
    return Revolved(cone_radius(z0) + shift, z0, cone_radius(z1) + shift, z1, CONE_SEGS)


def cone_face() -> Revolved:
    """The cone above its foot ring: what shows, and what its decals lie on."""
    return on_cone(CONE_BOTTOM + RING_H, CONE_TOP)


def ring_face() -> Revolved:
    top = CONE_BOTTOM + RING_H
    radius = cone_radius(top) + RING_OUT
    return Revolved(radius, CONE_BOTTOM, radius, top, CONE_SEGS)


def panel_edge() -> float:
    """The height of the cone panels' foot edge over the undercut: UNDERCUT_CLEAR under where the first foot belt
    ran, BELT_IN up the slope from the ring."""
    cone = cone_face()
    return cone.z0 + (cone.z1 - cone.z0) * BELT_IN / cone.slant - UNDERCUT_CLEAR


def foot_belt(cone: Revolved) -> float:
    """The foot belt's height fraction on the cone: BELT_IN up the slope from the panels' foot edge, as the top belt
    is under the top edge (the owner, of a cone with none: "Foot belt line back")."""
    return (panel_edge() - cone.z0) / (cone.z1 - cone.z0) + BELT_IN / cone.slant


def undercut_radius() -> float:
    """The undercut's wall: UNDERCUT_IN behind the panels' foot edge."""
    return cone_radius(panel_edge()) - UNDERCUT_IN


def build_band(face: Revolved, back: Revolved, name: str, material: str, col, parent):
    """A band round the cone: its face, a flat top in to its back, the back and the bottom."""
    bm = bmesh.new()
    rings = [[bm.verts.new(p) for p in loop] for loop in (face.ring(0), face.ring(1), back.ring(1), back.ring(0))]
    for a, b in zip(rings, rings[1:] + rings[:1]):
        for i in range(CONE_SEGS):
            j = (i + 1) % CONE_SEGS
            bm.faces.new((a[i], a[j], b[j], b[i]))
    ob = finalize(bm, name, col, material, parent, bevel=RING_BEVEL)
    wrap_uv(ob, face)
    return ob


def build_foot_ring(col, parent):
    """The foot ring, and the undercut's wall standing on it up into the cone."""
    ring = ring_face()
    build_band(ring, on_cone(ring.z0, ring.z1, -RING_BACK), "Az_ConeRing", RING_MAT, col, parent)
    z0, z1, r = ring.z1 - UNDERCUT_SINK, panel_edge() + UNDERCUT_BACK, undercut_radius()
    build_band(Revolved(r, z0, r, z1, CONE_SEGS), Revolved(r - UNDERCUT_BACK, z0, r - UNDERCUT_BACK, z1, CONE_SEGS),
               "Az_ConeUndercut", UNDERCUT_MAT, col, parent)


def cone_decals(dec: Decals) -> None:
    """Version B's cone, but for its panels, laid between the clamps (cone_clamps.cone_panels): the lines framing
    the breech pit, from the foot belt to the top belt; an access hatch on the front panel under the drive's stencil,
    the drum's vent slots on the panels beside it, two steel ports on the rear panels, and a hazard stripe all round
    the foot ring."""
    cone = cone_face()
    top, foot = 1 - BELT_IN / cone.slant, foot_belt(cone)
    rows = 6
    for hand in (1, -1):
        cone.path(dec, [(hand * pit_frame_deg(cone, t), t) for t in (foot + (top - foot) * i / rows
                                                                     for i in range(rows + 1))])
    front_hatch(cone, dec, foot)
    port_deg, heights, size = PORTS
    for hand in (1, -1):
        fold = cone.edge(round((sum(CONE_SEAMS) / 2 - cone.phase) / cone.step))   # the panel's middle's nearest:
        side_vent(cone, dec, hand * fold, foot + VENT[4] / cone.slant, hand)        # each slot on a facet's middle
        for h in heights:
            cone.wrapped(dec, STEEL_DETAILS, hand * port_deg, foot + h / cone.slant, (size, size), KEYED_BORE)
    cone.text(dec, 0.0, top - (BOLT_IN[1] + 0.07) / cone.slant, "AZIMUTH DRIVE", 0.05)
    ring = ring_face()
    t0, t1 = 0.5 - STRIPE_H / ring.slant / 2, 0.5 + STRIPE_H / ring.slant / 2
    hazard_band(dec, ring.band(-180.0, 180.0, t0, t1), closed=True)


def front_hatch(cone: Revolved, dec: Decals, foot: float) -> None:
    """The front panel's access hatch, laid out as the footplate's: its outline with the corners cut, a slot into
    each corner, its stencil in the middle, a recess against its top and two hinges over its foot. Its outline is a
    gap (Decals.gaps)."""
    across, along = ACCESS_HATCH
    t0 = foot + FRONT_HATCH / cone.slant
    t1 = t0 + along / cone.slant
    half = math.degrees(across / 2 / cone.radius((t0 + t1) / 2))
    with dec.gaps():
        ConePatch(cone, -half, half).loop(dec, [(0, t0), (1, t0), (1, t1), (0, t1)], cut=HATCH_CUT,
                                          small=HATCH_CHAMFER)
    inset, length, width = HATCH_SLOT
    for t, rise in ((t0, 1), (t1, -1)):
        t_slot = t + rise * inset / cone.slant
        for hand in (1, -1):
            deg = hand * (half - math.degrees(inset / cone.radius(t_slot)))
            centre = cone.point(deg, t_slot)
            dec.slot(centre, cone.facet_normal(cone.facet(deg)), centre - cone.point(hand * half, t), length, width)
    cone.text(dec, 0.0, (t0 + t1) / 2, "ACCESS 02", 0.03)
    cone.ring_recess(dec, 0.0, t1, t0, HATCH_RECESS, LONG_RECESS, LINE_RECESS)
    offset, *size = HINGE
    for hand in (1, -1):
        cone.wrapped(dec, DETAILS, hand * math.degrees(offset / cone.radius(t0)), t0, tuple(size), HANDLE_POCKET,
                     lift=DL + OVER_SEAM)


def pit_frame_deg(cone: Revolved, t: float) -> float:
    """Where the frame's rear line on the gun's left crosses height t: PIT_FRAME outside the breech pit's wall."""
    return 180.0 - math.degrees(math.asin((PIT_HALF_W + PIT_FRAME) / cone.radius(t)))




def panel_bolts(cone: Revolved, dec: Decals, d0: float, d1: float, t: float) -> None:
    """A bolt at height t BOLT_IN in from each end of the panel from angle d0 to d1, slid off any fold it would
    hang over, so it lies flat on one facet."""
    turn = math.degrees(BOLT_IN[0] / cone.radius(t))
    clear = math.degrees(BOLT / 2 / cone.radius(t))
    for deg in (d0 + turn, d1 - turn):
        lo = cone.edge(cone.facet(deg))
        cone.bolt(dec, min(max(deg, lo + clear), lo + cone.step - clear), t, BOLT)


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


def hazard_band(dec: Decals, band: list[tuple[list[Vector], Vector]], closed: bool = False,
                height: float = STRIPE_H) -> None:
    """Yellow and black stripes along a band of quads height wide (each bottom edge first, in order), running on
    unbroken from quad to quad; on a closed band evened out to a whole number of pairs, so they run on where it
    meets itself. A quad takes several decal faces, each within the piece's five pairs."""
    u0, v0, u1, v1 = HAZARD
    span = (u1 - u0) / HAZARD_PAIRS                   # one stripe pair along U
    pair_len = height * (u1 - u0) / (v1 - v0) / HAZARD_PAIRS
    if closed:
        around = sum((pts[1] - pts[0]).length for pts, _ in band)
        pair_len = around / round(around / pair_len)
    run = 0.0
    for pts, nrm in band:
        length, done = (pts[1] - pts[0]).length, 0.0
        while done < length - 1e-6:
            u_a = u0 + (run / pair_len % 1.0) * span
            step = min(length - done, (u1 - u_a) / span * pair_len)
            f0, f1 = done / length, (done + step) / length
            quad = [pts[0].lerp(pts[1], f0), pts[0].lerp(pts[1], f1), pts[3].lerp(pts[2], f1),
                    pts[3].lerp(pts[2], f0)]
            u_b = u_a + step / pair_len * span
            dec.face(SIGNS, quad, [(u_a, v0), (u_b, v0), (u_b, v1), (u_a, v1)], nrm)
            run, done = run + step, done + step


def build_rotor(col, parent):
    """The turning plate and what carries it: a short collar on the fixed ring (A) or the cone that stands on the
    footplate's ring (B). Returns the parts the breech pit cuts."""
    plate_bottom = ROTOR_TOP - TURNING_PLATE_H
    parts = [turning_plate(col, parent)]
    dec = Decals()
    if VERSION == "B":
        shell_surface = on_cone(panel_edge(), CONE_TOP)
        parts.append(shell(shell_surface, "Az_Cone", col, parent))
        wrap_uv(parts[-1], shell_surface)
        build_foot_ring(col, parent)            # the pit's floor stays 0.12 m above it
        cone_decals(dec)
    elif plate_bottom - ROTOR_BOTTOM > 0.05:
        collar = Revolved(ROTOR_R, ROTOR_BOTTOM, ROTOR_R, plate_bottom, 72)
        parts.append(shell(collar, "Az_Collar", col, parent))
        collar_decals(collar, dec)
    dec.finish("Rotor_", col, parent)
    return parts


def build_breech_pit(parts, parent, elevation):
    """Cut the pit the gun's rear end swings into at high elevation through the turning parts under it: the drum's
    floor between its halves, the turning plate and the collar or cone, and carve it out of the Artemis drum. In A it
    stops just above the fixed ring. It is as wide as the channel between the drum halves."""
    bpy.context.view_layer.update()
    top = PIT_TOP
    pit = measure_pit(elevation, top, CHANNEL_HALF_W)
    pit.half_width = PIT_HALF_W
    if VERSION == "B":
        outline = pit_outline(pit, CONE_BOTTOM + 0.04, top, open_to=CONE_BOTTOM_R + 0.05, level_rear=True)
    else:
        outline = pit_outline(pit, ROTOR_BOTTOM + 0.02, top)
    cut_pit(parts, pit, outline, parent)
    pit.half_width = CHANNEL_HALF_W - 0.001
    carve_pit(bpy.data.objects[DRUM], pit, outline)
    print("ANUBIS pit half width %.2f, floor %s" % (pit.half_width, [(round(y, 2), round(z, 2)) for y, z in pit.floor]))
    return outline


@dataclass
class FloorPoint:
    """A point on the breech pit's floor: metres along its side view from the front, behind the turning axis and
    up, and the floor's normal there."""
    s: float
    y: float
    z: float
    normal: Vector

    @property
    def centre(self) -> Vector:
        return Vector((0.0, AXIS_Y + self.y, self.z))


def floor_points(outline: Profile, step: float = 0.002) -> list[FloorPoint]:
    """The pit's floor, its outline between the front and the rear wall, every step metres and at each fold."""
    floor = outline[1:-1]
    points: list[FloorPoint] = []
    s = 0.0
    for (ay, az), (by, bz) in zip(floor, floor[1:]):
        length = math.hypot(by - ay, bz - az)
        if length < 1e-9:
            continue
        normal = Vector((0.0, az - bz, by - ay)) / length
        for i in range(math.ceil(length / step)):
            f = i * step / length
            points.append(FloorPoint(s + i * step, ay + (by - ay) * f, az + (bz - az) * f, normal))
        s += length
    return points


def folds(points: list[FloorPoint]) -> list[FloorPoint]:
    """The floor's folds, each with the normal of the stretch after it."""
    return [p for before, p in zip(points, points[1:]) if p.normal != before.normal]


def nearest(floor: list[FloorPoint], s: float) -> FloorPoint:
    return min(floor, key=lambda p: abs(p.s - s))


def floor_at(floor: list[FloorPoint], z: float) -> FloorPoint:
    """Where the floor first comes down to height z."""
    return next(p for p in floor if p.z <= z)


def wall_y(z: float) -> float:
    """How far behind the turning axis the cone's outer face meets the pit's walls at height z."""
    return math.sqrt(cone_radius(z) ** 2 - PIT_HALF_W ** 2)


def wall_point(side: int, y: float, z: float) -> Vector:
    return Vector((side * PIT_HALF_W, AXIS_Y + y, z))


def inset(pts: list[Vector], d: float) -> list[Vector]:
    """A convex polygon's corners moved d inside both of their edges."""
    out = []
    for i, p in enumerate(pts):
        a, b = (pts[i - 1] - p).normalized(), (pts[(i + 1) % len(pts)] - p).normalized()
        out.append(p + (a + b).normalized() * (d / math.sin(a.angle(b) / 2)))
    return out


def plate(dec: Decals, pts: list[Vector], nrm: Vector, bolts: tuple[int, ...]) -> None:
    """A plate's outline PIT_INSET inside its edges, its corners chamfered, and a bolt inside the corners named."""
    dec.seam(faceted(inset(pts, PIT_INSET), THIN_CORNER_CUT), nrm, closed=True, material=DARK_BANDS)
    for i, p in enumerate(inset(pts, PIT_INSET + PIT_BOLT_IN)):
        if i in bolts:
            dec.bolt(p, nrm, BOLT, DARK_DETAILS)


def pit_decals(col, parent, outline: Profile) -> None:
    """The pit's lining as plates: seams across the floor at the turning plate's top and foot, a bolt row in its
    band, the floor's two plates below it and a plate on each wall."""
    dec = Decals()
    floor = floor_points(outline)
    top, joint = floor_at(floor, ROTOR_TOP), floor_at(floor, CONE_TOP)
    tip = next(p for p in floor if p.y >= wall_y(p.z))
    stops = [joint] + [p for p in folds(floor) if joint.s < p.s < tip.s] + [tip]
    plates = [(a, b) for a, b in zip(stops, stops[1:]) if b.s - a.s >= PIT_MIN_PLATE]
    floor_seam(dec, top, CHANNEL_HALF_W - PIT_EDGE_BEVEL)  # the floor's bevel rounds its corners with the walls
    joint_seam(dec, joint)
    band_bolts(dec, floor, top, joint)
    for a, b in plates:
        across = Vector((PIT_HALF_W, 0.0, 0.0))
        plate(dec, [a.centre - across, a.centre + across, b.centre + across, b.centre - across], a.normal,
              (0, 1, 2, 3))
    swing_marking(dec, *plates[0])
    drain_grate(dec, *grate_plate(plates))
    for side in (1, -1):
        wall_plate(dec, side, joint, tip, plates)
    dec.finish("Pit_", col, parent)


def floor_seam(dec: Decals, p: FloorPoint, half: float) -> None:
    """A seam across the floor at p, wall to wall."""
    across = Vector((half, 0.0, 0.0))
    dec.seam([p.centre - across, p.centre + across], p.normal, material=DARK_BANDS)


def joint_seam(dec: Decals, joint: FloorPoint) -> None:
    """The seam across the floor at the turning plate's foot and up each wall to the rim, one line: laid flat in the
    floor's plane, each wall unfolded into it, mitred there and folded up onto the walls (Round.wrap). Laid as three
    lines each cut on its fold, the floor's end met each wall's (crossing the fold at 46 degrees) with their edges
    3.3 mm apart (h68)."""
    floor = HalfSpace(joint.normal, joint.normal.dot(joint.centre))
    corners = {side: Round.sharp(floor, HalfSpace(Vector((-side, 0.0, 0.0)), -PIT_HALF_W), joint.centre, valley=True)
               for side in (-1, 1)}
    rim = wall_point(1, wall_y(CONE_TOP) - PIT_EDGE_BEVEL, CONE_TOP)
    ends = {side: corners[side].flat(Vector((side * rim.x, rim.y, rim.z))) for side in (-1, 1)}
    faces = dec.seam([ends[-1], corners[-1].edge, corners[1].edge, ends[1]], joint.normal, material=DARK_BANDS)
    bm, _ = dec.meshes[DARK_BANDS]
    for side in (-1, 1):
        faces = corners[side].wrap(bm, faces, ())


def band_bolts(dec: Decals, floor: list[FloorPoint], top: FloorPoint, joint: FloorPoint) -> None:
    """A row of bolts along the middle of the turning plate's band, across the floor and along each wall to its
    rim, about as far apart."""
    count, from_floor, from_rim = BAND_BOLTS
    mid = nearest(floor, (top.s + joint.s) / 2)
    reach = PIT_HALF_W - from_floor
    pitch = 2 * reach / (count - 1)
    for i in range(count):
        dec.bolt(mid.centre + Vector((-reach + pitch * i, 0.0, 0.0)), mid.normal, BOLT, DARK_DETAILS)
    z = (ROTOR_TOP + CONE_TOP) / 2
    y0, y1 = floor_at(floor, z).y + from_floor, wall_y(CONE_TOP) - from_rim
    n = round((y1 - y0) / pitch) + 1
    for side in (1, -1):
        for i in range(n):
            dec.bolt(wall_point(side, y0 + (y1 - y0) * i / (n - 1), z), Vector((-side, 0.0, 0.0)), BOLT,
                     DARK_DETAILS)


def swing_marking(dec: Decals, a: FloorPoint, b: FloorPoint) -> None:
    """The plate under the gun's rear end as it swings down: a CAUTION MOVING PARTS sign on its middle, upright to
    someone behind the gun."""
    down = (b.centre - a.centre).normalized()
    u0, v0, u1, v1 = CAUTION_MOVING
    dec.quad(SIGNS, (a.centre + b.centre) / 2, a.normal, (-down).cross(a.normal), PIT_SIGN,
             PIT_SIGN * (v1 - v0) / (u1 - u0), CAUTION_MOVING)


def grate_plate(plates: list[tuple[FloorPoint, FloorPoint]]) -> tuple[FloorPoint, FloorPoint]:
    """The lowest plate under the sign's with room for the drain grate, a bolt's room clear of its outline."""
    room = PIT_GRATE + 2 * (PIT_INSET + PIT_BOLT_IN)
    return next((p for p in reversed(plates[1:]) if p[1].s - p[0].s >= room), plates[-1])


def drain_grate(dec: Decals, a: FloorPoint, b: FloorPoint) -> None:
    """The lower plate's drain grate on its middle."""
    up = (a.centre - b.centre).normalized()
    dec.quad(DARK_DETAILS, (a.centre + b.centre) / 2, a.normal, up.cross(a.normal), PIT_GRATE, PIT_GRATE,
             VENT_COVER)


def wall_plate(dec: Decals, side: int, joint: FloorPoint, tip: FloorPoint,
               plates: list[tuple[FloorPoint, FloorPoint]]) -> None:
    """A wall below the turning plate: one plate between the joint's seam (joint_seam), the cone's face and the
    floor's plates, bolted at its three corners, with an access panel in its wide top. The plate's tip is where the
    cone's face and the floor's lowest plate meet, below the lip, so its outline runs clear of that."""
    nrm = Vector((-side, 0.0, 0.0))
    rim = wall_y(CONE_TOP)
    fold, low = plates[-1]
    corner = wall_point(side, rim, CONE_TOP)
    face_end = wall_point(side, tip.y, tip.z)
    fold3, low3 = wall_point(side, fold.y, fold.z), wall_point(side, low.y, low.z)
    tip3 = intersect_line_line(corner, face_end, fold3, low3)[0]
    floor_folds = [wall_point(side, a.y, a.z) for a, _ in reversed(plates[1:])]
    pts = [wall_point(side, joint.y, joint.z), corner, tip3] + floor_folds
    plate(dec, pts, nrm, (0, 1, 2))
    height = WALL_PANEL[0]
    z = CONE_TOP - PIT_INSET - WALL_PANEL[1] - height / 2
    front = pts[0].lerp(pts[-1], (z - pts[0].z) / (pts[-1].z - pts[0].z))
    rear = pts[1].lerp(pts[2], (z - pts[1].z) / (pts[2].z - pts[1].z))
    u0, v0, u1, v1 = ACCESS_PANEL
    dec.quad(DARK_DETAILS, (front + rear) / 2, nrm, Vector((0.0, 0.0, 1.0)).cross(nrm),
             height * (u1 - u0) / (v1 - v0), height, ACCESS_PANEL)


def build_channel_floor(col, parent):
    """The drum's floor between its halves, from the turning plate up to the Artemis's floor height: a closed slab, so
    the breech pit cuts a lined edge into it. Nothing stands on it under the gun (the owner: "I don't want any of
    this crap you added here under the gun", "make this part go away, I never asked for that either", 2026-12-13)."""
    top, radius = CHANNEL_FLOOR
    side = CHANNEL_HALF_W - 0.001
    reach = math.asin(side / radius)
    front = [(radius * math.sin(a), AXIS_Y - radius * math.cos(a))
             for a in (reach * (2 * i / 16 - 1) for i in range(17))]
    outline = front + [(side, AXIS_Y + radius), (-side, AXIS_Y + radius)]   # the pit takes all of it behind its floor
    bm = bmesh.new()
    loft_loops(bm, [[(x, y, z) for x, y in outline] for z in (ROTOR_TOP, top)])
    return finalize(bm, "Az_ChannelFloor", col, "PaintedMetal_Darker", parent, bevel=0.01)


def build_radome(col, parent):
    """The radome's white shell, the grey slab on its front and the round plate on its back, its mount, and their
    decals."""
    bm = bmesh.new()
    loft_loops(bm, [radome_surface(r, y, r, y).ring(0) for y, r in radome_profile()])
    finalize(bm, "Az_RadomeShell", col, "PlasticWhite", parent, bevel=RADOME_BEVEL)
    bm = bmesh.new()
    loft_loops(bm, slab_loops())
    finalize(bm, "Az_RadomeFace", col, "PaintedMetal_Darker", parent, bevel=0.003)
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
        dec.bolt(radome_point(45.0 * k, cover_bolt_r, cap_y), (0, 1, 0), BOLT, LIGHT_DETAILS)
    for d0, d1 in zip(seams, seams[1:] + [seams[0] + 360.0]):
        for surface, t in ((cone, belt + RADOME_BOLT_IN / cone.slant), (drum, back - RADOME_BOLT_IN / drum.slant)):
            for deg in (d0 + surface.step, d1 - surface.step):
                surface.bolt(dec, deg, t, BOLT, LIGHT_DETAILS)
    hatch(drum, dec, seams)


def over_edge(cone: Revolved, drum: Revolved, dec: Decals, deg: float, start: float, end: float) -> None:
    """One seam from start up the cone to the edge belt and on from it along the drum to end, each run closing in a
    point on the belt's centre line, the bevel's middle (the drape folds the points over the bevel). Laid through it,
    the seam crossed the belt with the two over each other, and cut there, the one cut stopped short of the other's
    groove, as the other's band is wider than its groove (h68). Each run lies on its face up to KNEE short of the
    point's base and only then turns down to the bevel: run straight to the bevel it sank 1 mm into its face along its
    length. Its point lies on the bevel's slope, not on the face's plane: laid on the drum's plane, the point cut the
    belt's edge strip there, and the point's clear edge showed as a light slit beside the seam. Its far ends close in
    points on the cone's belt and the drum's rear belt too: until h92 they ended square across the belt's middle, a T
    (the owner, of look test H: "The radome has seams that are not properly mitered")."""
    on_cone, on_drum = 1 - RADOME_BEVEL / cone.slant, RADOME_BEVEL / drum.slant
    middle = (cone.point(deg, on_cone) + drum.point(deg, on_drum)) / 2
    for face, t, rearward in ((cone, start, True), (drum, end, False)):
        far, nrm = face.point(deg, t), face.facet_normal(face.facet(deg))
        over = middle + nrm * nrm.dot(far - middle)
        knee = over + (far - over).normalized() * (line_width(LIGHT_BANDS) / 2 + KNEE)
        pts = [far, knee, middle]
        dec.seam(pts if rearward else pts[::-1], nrm, material=LIGHT_BANDS, tips=(True, True))


def edge_belt(cone: Revolved, drum: Revolved, dec: Decals) -> None:
    """A belt centred on the cone's edge onto the drum (the owner: "a seam centered on that edge between the barrel
    and the cone transition"), folded over the shell's bevel there: per facet a strip on the cone, one on the bevel
    and one on the drum, sharing the line's width by their length across it. The folds are mitred, so the strips
    meet without a crack."""
    on_cone, on_drum = 1 - RADOME_BEVEL / cone.slant, RADOME_BEVEL / drum.slant
    chord = (cone.rim(cone.edge(0), on_cone) - drum.rim(drum.edge(0), on_drum)).length
    width = line_width(LIGHT_BANDS)
    rest = (width - chord) / 2
    rows = ((cone, on_cone - rest / cone.slant), (cone, on_cone), (drum, on_drum),
            (drum, on_drum + rest / drum.slant))
    u0, v0, _, v1 = line_piece(LIGHT_BANDS)
    across = (v0, v0 + (v1 - v0) * rest / width, v1 - (v1 - v0) * rest / width, v1)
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
    its seams, reaching into it, paintable as the seams are (h94)."""
    spread, at, size = HATCH_PORTS
    for side in (1, -1):
        drum.wrapped(dec, STEEL_DETAILS, HATCH + side * spread, at / drum.slant, (size, size), KEYED_BORE)
    u0, v0, u1, v1 = RECT_VENT
    along = drum.rim(HATCH, 1) - drum.rim(HATCH, 0)
    vent_t = 1 - (RADOME_REAR_BELT + (THIN_W + HATCH_VENT) / 2) / drum.slant
    dec.quad(DARK_DETAILS, drum.point(HATCH, vent_t), drum.facet_normal(drum.facet(HATCH)), along,
             HATCH_VENT, HATCH_VENT * (v1 - v0) / (u1 - u0), RECT_VENT)
    mid = (DRUM_FRONT + RADOME_DRUM_LEN - RADOME_REAR_BELT) / 2 / drum.slant
    half = HATCH_PULL / 2 / drum.slant
    for seam in (max(d for d in seams if d < HATCH), min(d for d in seams if d > HATCH)):
        drum.recess(dec, seam, mid - half, mid + half, HATCH, LONG_RECESS, LINE_RECESS)


def beam_outline(start: Vector, elbow: Vector, end: Vector) -> list[Vector]:
    """Plan outline of the beam along start-elbow-end (2D), counter-clockwise, its outer elbow corner cut off."""
    d1, d2 = (elbow - start).normalized(), (end - elbow).normalized()
    l1, l2 = Vector((-d1.y, d1.x)), Vector((-d2.y, d2.x))
    half = BEAM_W / 2
    mitre = (l1 + l2) * (half / (1 + l1.dot(l2)))
    outer = elbow + mitre
    return [start - l1 * half, elbow - mitre, end - l2 * half, end + l2 * half, outer + d2 * ELBOW_CUT,
            outer - d1 * ELBOW_CUT, start + l1 * half]


CUT_CORNERS = (4, 5)        # the beam outline's corners at the ends of the elbow's cut


def round_corner(before: Vector, corner: Vector, after: Vector, back: float, segs: int = 3) -> list[Vector]:
    """A plan corner as a round of segs facets: points on the arc tangent to both sides, back from the corner."""
    a, b = (before - corner).normalized(), (after - corner).normalized()
    turn = math.pi - a.angle(b)
    start, end = corner + a * back, corner + b * back
    inward = Vector((-a.y, a.x))
    if inward.dot(b) < 0:
        inward = -inward
    centre = start + inward * (back / math.tan(turn / 2))
    arm = start - centre
    hand = 1.0 if arm.cross(end - centre) > 0 else -1.0
    return [centre + Matrix.Rotation(hand * turn * k / segs, 2) @ arm for k in range(segs + 1)]


def rounded_outline(outline: list[Vector]) -> list[Vector]:
    """The beam's plan outline with the elbow's cut corners rounded."""
    out = []
    for i, p in enumerate(outline):
        if i in CUT_CORNERS:
            out += round_corner(outline[i - 1], p, outline[(i + 1) % len(outline)], ELBOW_ROUND)
        else:
            out.append(p)
    return out


def _under_foot(p: Vector, margin: float = 0.0) -> bool:
    """Is a point, in the foot's frame, on the drum under the foot plate (or within margin of it)?"""
    return (abs(p.x - DRUM_R) < 0.08 and abs(p.y) < FOOT_LEN / 2 + margin
            and FOOT_Z[0] - margin < p.z - MOUNT_Z < FOOT_Z[1] + margin)


def _cut_at_foot(bm: bmesh.types.BMesh, to_foot: Matrix) -> None:
    """Cut a line decal's faces near the foot plate along the plate's four sides; to_foot takes the mesh's
    coordinates to the foot's frame."""
    to_local = to_foot.inverted()
    normals_to_local = to_foot.to_3x3().transposed()
    for axis, value in ((1, -FOOT_LEN / 2), (1, FOOT_LEN / 2), (2, MOUNT_Z + FOOT_Z[0]), (2, MOUNT_Z + FOOT_Z[1])):
        near = [f for f in bm.faces if _under_foot(to_foot @ f.calc_center_median(), margin=0.1)]
        if not near:
            return
        co, no = Vector((0.0, 0.0, 0.0)), Vector((0.0, 0.0, 0.0))
        co[axis], no[axis] = value, 1.0
        geom = unique(v for f in near for v in f.verts) + unique(e for f in near for e in f.edges) + near
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=to_local @ co, plane_no=(normals_to_local @ no).normalized())


def clear_decals_under(frame: Matrix) -> None:
    """Delete the Artemis decal faces the mount's foot plate covers (the long side vent and two panel bolts). A line
    running under the plate is cut at its sides first, so it ends at the plate's edge as if it ran on beneath it:
    deleting its pieces whole by their middles left the drum's top seam 9 and 11 mm short of the plate (h83, the
    owner: lines appear "to pass under something like the radome mount")."""
    to_foot = frame.inverted()
    for ob in bpy.data.objects:
        if ob.type != 'MESH' or not ob.name.startswith("Decals_"):
            continue
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        if ob.name.startswith(tuple(SEAM_DECALS)):
            _cut_at_foot(bm, to_foot @ ob.matrix_world)
        covered = [face for face in bm.faces
                   if _under_foot(to_foot @ (ob.matrix_world @ face.calc_center_median()))]
        if covered:
            bmesh.ops.delete(bm, geom=covered, context='FACES')
            bm.to_mesh(ob.data)
        bm.free()


@dataclass
class SeamEnd:
    """A classic seam face's square end: its edge's two loops, the edge's middle and the line's direction out of the
    face there (world), the face's length, its texture's run along it toward the end and its normal (world)."""
    loops: tuple[bmesh.types.BMLoop, bmesh.types.BMLoop]
    mid: Vector
    out: Vector
    length: float
    du: float
    nrm: Vector

    @staticmethod
    def of(loop: bmesh.types.BMLoop, uv, mw: Matrix) -> "SeamEnd":
        cap = (loop, loop.link_loop_next)
        rest = [other for other in loop.face.loops if other not in cap]
        mid = mw @ ((cap[0].vert.co + cap[1].vert.co) / 2)
        back = mw @ ((rest[0].vert.co + rest[1].vert.co) / 2)
        du = loop[uv].uv.x - (rest[0][uv].uv.x + rest[1][uv].uv.x) / 2
        nrm = (mw.to_3x3() @ loop.face.normal).normalized()
        return SeamEnd(cap, mid, (mid - back).normalized(), (mid - back).length, du, nrm)


def _cap_loops(f: bmesh.types.BMFace, uv) -> list[bmesh.types.BMLoop]:
    """The loops starting a quad's edges across the classic seam's band: its square ends."""
    band = KEEN_V[1] - KEEN_V[0]
    if len(f.verts) != 4 or not all(KEEN_V[0] - 0.004 < loop[uv].uv.y < KEEN_V[1] + 0.004 for loop in f.loops):
        return []
    return [loop for loop in f.loops if loop.edge.is_boundary
            and abs(loop[uv].uv.x - loop.link_loop_next[uv].uv.x) < 0.002
            and abs(loop[uv].uv.y - loop.link_loop_next[uv].uv.y) > 0.8 * band]


def _first_under(p: Vector, nrm: Vector) -> str | None:
    """The first solid object straight under a point on a line (decals passed through), within PRONG_DEPTH."""
    scene, dg = bpy.context.scene, bpy.context.evaluated_depsgraph_get()
    start, left = p, PRONG_DEPTH
    while left > 0:
        hit, loc, _, _, ob, _ = scene.ray_cast(dg, start, -nrm, distance=left)
        if not hit:
            return None
        if not ob.name.startswith("Decals_"):
            return ob.name
        left -= (loc - start).length + 1e-5
        start = loc - nrm * 1e-5
    return None


def _gap_to(end: SeamEnd, tree: BVHTree, prong: bpy.types.Object) -> float | None:
    """How far the line runs on from its end before it meets the slab, if within PRONG_REACH: where a ray at the
    line's height hits it, or where the slab is the first thing under the line, for a slab that lies in a cut in the
    drum, its face level with the drum's (the one behind the radome mount's foot plate, which the drum's top seam
    stopped 4 mm short of, under the ray: the owner, of look test H, "this seam at the top behind the radome mount
    stops too early on the left", h92)."""
    to_part = prong.matrix_world.inverted()
    origin, target = to_part @ end.mid, to_part @ (end.mid + end.out * PRONG_REACH)
    hit = tree.ray_cast(origin, (target - origin).normalized(), (target - origin).length)[0]
    gaps = [] if hit is None else [(prong.matrix_world @ hit - end.mid).length]
    near = tree.find_nearest(to_part @ end.mid)[0]
    if near is None or (prong.matrix_world @ near - end.mid).length > PRONG_REACH + PRONG_DEPTH:
        return min(gaps, default=None)
    lift = end.mid - end.nrm * PRONG_LIFT
    for k in range(1, round(PRONG_REACH / PRONG_STEP) + 1):
        if _first_under(lift + end.out * (k * PRONG_STEP), end.nrm) == prong.name:
            gaps.append(k * PRONG_STEP)
            break
    return min(gaps, default=None)


def _is_free(end: SeamEnd, bm: bmesh.types.BMesh, mw: Matrix) -> bool:
    """No other line face has a corner near the end (a joint between two pieces of one line is not an end)."""
    mine = {loop.vert for loop in end.loops[0].face.loops}
    return all((mw @ v.co - end.mid).length > 0.6 * SEAM_W for v in bm.verts if v not in mine)


def meet_prongs() -> None:
    """Run each free end of the gun's and drum's lines that stops short of the dark slabs on the drum's sides
    (`Prongs_Hull`, which pitch with the gun) on to the slab, so with the gun at rest the line meets it as if it ran
    on beneath it. It cannot run under: the slab lies on the drum. The Gemini critic found the two drum lines behind
    the breech 9.5 mm short (h84); the owner: "Close gaps, then lock". As the gun lifts, the slab moves off them."""
    bpy.context.view_layer.update()
    prong = bpy.data.objects["Prongs_Hull"]
    tree = BVHTree.FromObject(prong, bpy.context.evaluated_depsgraph_get())
    for ob in [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(tuple(SEAM_DECALS))]:
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        uv, mw = bm.loops.layers.uv.active, ob.matrix_world
        ends = [SeamEnd.of(loop, uv, mw) for f in bm.faces for loop in _cap_loops(f, uv)]
        runs = [(end, gap) for end in ends if (gap := _gap_to(end, tree, prong)) is not None]
        runs = [(end, gap - PRONG_GAP) for end, gap in runs if gap > PRONG_GAP and _is_free(end, bm, mw)]
        for end, reach in runs:
            for loop in end.loops:
                loop.vert.co = mw.inverted() @ (mw @ loop.vert.co + end.out * reach)
                loop[uv].uv.x += end.du * reach / end.length
            print("ANUBIS %s line end at %s run on %.1f mm to the slab" % (ob.name, tuple(round(c, 3) for c in end.mid),
                                                                        reach * 1000))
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
    path = (Vector((RADOME_X, slab_back - 0.01)), elbow, axis + out * (DRUM_R + FOOT_T / 2 - 0.01))
    outline = beam_outline(*path)
    bm = bmesh.new()
    add_prism(bm, [(p.x, p.y, MOUNT_Z - BEAM_H / 2) for p in rounded_outline(outline)], (0, 0, 1), BEAM_H)
    finalize(bm, "Az_RadomeArm", col, "PaintedMetal_Colorable", parent, bevel=ARM_BEVEL)
    bm = bmesh.new()
    add_box(bm, FOOT_T, FOOT_LEN, FOOT_Z[1] - FOOT_Z[0], (DRUM_R, 0, MOUNT_Z + sum(FOOT_Z) / 2))
    bm.transform(frame)
    finalize(bm, "Az_RadomeMountBase", col, "PaintedMetal_VeryDark", parent, bevel=0.008)
    rings = arm_rings(outline, path)
    build_conduits(col, parent, (Vector((RADOME_X, slab_back)), elbow, axis + out * (DRUM_R + FOOT_T / 2)), rings)
    mount_decals(dec, frame, slab_back, rings)


Ring = tuple[Vector, Vector, int]      # a ring round the beam: its centre and the leg's direction from the elbow
                                       # (plan), and which way along it the leg's panel between its rings lies


def arm_rings(outline: list[Vector], path: tuple[Vector, Vector, Vector]) -> list[Ring]:
    """The beam's rings, by leg: the elbow made a corner piece, a ring round each leg this side of its last
    corner, and a ring round the beam near each of its ends. path: the beam's centre line, from its end in the
    back plate through the elbow to its end in the foot plate, each end 1 cm inside its plate."""
    tip_back, elbow, tip_foot = path
    inner = outline[1]
    rings: list[Ring] = []
    for tip, chamfer_start in ((tip_back, outline[CUT_CORNERS[1]]), (tip_foot, outline[CUT_CORNERS[0]])):
        along = (tip - elbow).normalized()
        past = max((inner - elbow).dot(along), (chamfer_start - elbow).dot(along) + ELBOW_ROUND)
        rings.append((elbow + along * (past + ARM_JOINT), along, 1))
        rings.append((tip - along * (0.01 + ARM_COLLAR), along, -1))
    return rings


def mount_decals(dec: Decals, frame: Matrix, slab_back: float, rings: list[Ring]) -> None:
    """Bolts round the foot plate's corners and the radome's back plate, clear of the beam and the conduits; the
    beam's rings, each with bolts beside it."""
    out = frame.to_3x3() @ Vector((1, 0, 0))
    for y in (MOUNT_BOLT[0], -MOUNT_BOLT[0]):
        for z in (FOOT_Z[1] - MOUNT_BOLT[1], FOOT_Z[0] + MOUNT_BOLT[1]):
            dec.bolt(frame @ Vector((DRUM_R + FOOT_T / 2, y, MOUNT_Z + z)), out, BOLT, DARK_DETAILS)
    for x in (BACK_BOLT[0], -BACK_BOLT[0]):
        for z in (BACK_BOLT[1], -BACK_BOLT[1]):
            dec.bolt(Vector((RADOME_X + x, slab_back, RADOME_Z + z)), (0, 1, 0), BOLT, DARK_DETAILS)
    for centre, along, into in rings:
        beam_ring(dec, centre, along)
        ring_bolts(dec, centre, along, into)


def ring_bolts(dec: Decals, centre: Vector, along: Vector, into: int) -> None:
    """A pair of bolts beside a ring on the beam's top and on each side, on the panel's side of it; the conduits
    run under the beam."""
    away, spread = ARM_BOLT_IN
    c = at_height(centre + along * (into * away), MOUNT_Z)
    side, up = Vector((-along.y, along.x, 0.0)), Vector((0.0, 0.0, 1.0))
    for nrm, across, depth in ((up, side, BEAM_H / 2), (side, up, BEAM_W / 2), (-side, up, BEAM_W / 2)):
        for s in (spread, -spread):
            dec.bolt(c + nrm * depth + across * s, nrm, BOLT, DETAILS)


def left(d: Vector) -> Vector:
    """The plan direction a quarter turn counter-clockwise from d."""
    return Vector((-d.y, d.x))


def rotated(d: Vector, angle: float) -> Vector:
    c, s = math.cos(angle), math.sin(angle)
    return Vector((d.x * c - d.y * s, d.x * s + d.y * c))


Sample = tuple[Vector, Vector]       # a plan point and direction on a conduit's line


def conduit_line(back: Vector, elbow: Vector, foot: Vector) -> tuple[list[Sample], Sample]:
    """The middle conduit's line in plan as (point, direction) samples, from 1 cm inside the back plate's face (back)
    round the elbow on an arc to 1 cm inside the foot plate's face (foot), and the arc's middle sample."""
    d1, d2 = (elbow - back).normalized(), (foot - elbow).normalized()
    turn = math.acos(max(-1.0, min(1.0, d1.dot(d2))))
    hand = 1.0 if d1.x * d2.y - d1.y * d2.x > 0 else -1.0       # +1 turning counter-clockwise
    start = elbow - d1 * (CONDUIT_BEND * math.tan(turn / 2))
    centre = start + left(d1) * (CONDUIT_BEND * hand)
    arc = []
    for i in range(CONDUIT_ARC_STEPS + 1):
        d = rotated(d1, hand * turn * i / CONDUIT_ARC_STEPS)
        arc.append((centre - left(d) * (CONDUIT_BEND * hand), d))
    return [(back - d1 * 0.01, d1)] + arc + [(foot + d2 * 0.01, d2)], arc[CONDUIT_ARC_STEPS // 2]


def tube_ring(p: Vector, d: Vector, z: float, r: float) -> list[Vector]:
    """A conduit's cross-section at plan point p, square to plan direction d, its middle at height z."""
    across, up = left(d).to_3d(), Vector((0.0, 0.0, 1.0))
    centre = Vector((p.x, p.y, z))
    angles = [2 * math.pi * k / CONDUIT_SEGS for k in range(CONDUIT_SEGS)]
    return [centre + (across * math.cos(a) + up * math.sin(a)) * r for a in angles]


def build_conduits(col, parent, ends: tuple[Vector, Vector, Vector], rings: list[Ring]) -> None:
    """The conduits under the beam, from fittings on the radome's back plate round the elbow to fittings on the
    foot plate, held by a clamp in the middle of each leg's panel and one under the corner piece. ends: the back
    plate's face, the elbow and the foot plate's face (plan)."""
    line, bend_middle = conduit_line(*ends)
    z = MOUNT_Z - BEAM_H / 2 - CONDUIT_DROP
    bm = bmesh.new()
    for across, r, slot in CONDUITS:
        before = set(bm.faces)
        loft_loops(bm, [tube_ring(p + left(d) * across, d, z, r) for p, d in line])
        for f in set(bm.faces) - before:
            f.material_index = slot
    finalize(bm, "Az_RadomeConduits", col, CONDUIT_MATS, parent)
    bm = bmesh.new()
    for (a, along, _), (b, _, _) in (rings[0:2], rings[2:4]):
        conduit_clamp(bm, (a + b) / 2, along, z)
    conduit_clamp(bm, *bend_middle, z)
    finalize(bm, "Az_RadomeConduitClamps", col, "PaintedMetal_VeryDark", parent, bevel=0.004)
    bm = bmesh.new()
    back, _, foot = ends
    for face, travel, outward in ((back, line[0][1], line[0][1]), (foot, line[-1][1], -line[-1][1])):
        for across, r, _ in CONDUITS:
            p = face + left(travel) * across
            conduit_fitting(bm, Vector((p.x, p.y, z)), outward.to_3d(), r, FITTING_SIDE_SHORT if across else 0.0)
    finalize(bm, "Az_RadomeConduitFittings", col, "PaintedMetal_Darker", parent, bevel=0.002)


def conduit_clamp(bm, p: Vector, d: Vector, z: float) -> None:
    """A block hanging from the beam's bottom round the conduits at plan point p, square to plan direction d; z is
    the conduits' middle."""
    length, below, past, chamfer = CLAMP
    half = max(abs(a) + r for a, r, _ in CONDUITS) + past
    top, bottom = MOUNT_Z - BEAM_H / 2 + 0.003, z - max(r for _, r, _ in CONDUITS) - below
    profile = [(-half, top), (half, top), (half, bottom + chamfer), (half - chamfer, bottom),
               (-half + chamfer, bottom), (-half, bottom + chamfer)]
    across = left(d).to_3d()
    add_prism(bm, [Vector((p.x, p.y, h)) + across * a for a, h in profile], d.to_3d(), length, lift=-length / 2)


def conduit_fitting(bm, p: Vector, outward: Vector, r: float, short: float = 0.0) -> None:
    """A conduit's fitting on a plate's face at p: a flange, then a gland nut, each short shorter."""
    flange_w, flange_t, gland_w, gland_l = FITTING
    for radius, length, segs in ((r + flange_w, flange_t - short, CONDUIT_SEGS), (r + gland_w, gland_l - short, 6)):
        start = p - outward * 0.002
        turn = outward.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        m = Matrix.Translation(start + outward * ((length + 0.002) / 2)) @ turn
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=radius,
                              radius2=radius, depth=length + 0.002, matrix=m)


def beam_ring(dec: Decals, centre: Vector, along: Vector) -> None:
    """A seam round the beam, square to it at centre (plan), over all four faces and folded over the four bevels
    between them; the folds are mitred, so the ring closes without a gap."""
    side = Vector((-along.y, along.x)).to_3d()
    up = Vector((0.0, 0.0, 1.0))
    hw, hh, b = BEAM_W / 2, BEAM_H / 2, ARM_BEVEL
    folds = [(hw - b, hh), (-hw + b, hh), (-hw, hh - b), (-hw, -hh + b), (-hw + b, -hh), (hw - b, -hh),
             (hw, -hh + b), (hw, hh - b)]                  # round the section: top, bevel, side, bevel, ...
    points = [at_height(centre, MOUNT_Z) + side * a + up * h for a, h in folds]
    normals = []
    for (a0, h0), (a1, h1) in zip(folds, folds[1:] + folds[:1]):
        normals.append((side * (h1 - h0) - up * (a1 - a0)).normalized())     # outward, square to the face
    lifted = [mitred_lift(p, normals[i - 1], normals[i]) for i, p in enumerate(points)]
    half = along.to_3d() * (SEAM_W / 2)
    u0, v0, _, v1 = line_piece(SEAMS)
    u = u0
    for i, nrm in enumerate(normals):
        p, q = lifted[i], lifted[(i + 1) % len(lifted)]
        u_next = u + (q - p).length * SEAM_U_PER_M
        dec.face(SEAMS, [p - half, q - half, q + half, p + half], [(u, v0), (u_next, v0), (u_next, v1), (u, v1)],
                 nrm, lift=0.0)
        u = u_next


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
    print("ANUBIS sensor at x %.2f y %.2f z %.2f, size %.2f x %.2f x %.2f" % (*target, *size))


def build_azimuth(col, parent, elevation):
    parts = build_rotor(col, parent)
    parts.append(build_channel_floor(col, parent))
    outline = build_breech_pit(parts, parent, elevation)
    if VERSION == "B":
        pit_decals(col, parent, outline)
    if not ARTEMIS_GUN:
        build_radome(col, parent)
    meet_prongs()
    move_sensor()
    sensor_pod()
