"""Industrial clamps round version B's cone, after the owner's concept (docs/design/anubis-turret/refs/
cone-clamps-concept-2026-12-13.png, AI generated and not to scale): "I want to do some more industrial
clamps/brackets/braces like this concept art around the cone pedestal" (2026-12-13). A first set of small parts kept
inside the panel corner bolts was rejected ("those look like utter garbage"); these take the concept's proportions,
its cone being ours within a few percent. One clamp of each kind goes on every upright seam, as the concept repeats
its own round the cone (the owner: "the artwork clearly has the same ones around the circumference").
Hidden cutters cut the pockets out of the cone and the undercut's wall, and the panels back round each frame.

At the foot, a U clamp holds the cone to the foot ring, standing on the ring's ledge in front of the undercut under the
panels (the owner: "that gives a horizontal face for these lower brackets to attach to"), after the owner's markup
(docs/design/anubis-turret/refs/cone-clamp-markup-2026-12-14.png): two legs sloping in to a bar, with crisp
chamfered edges, the frame's face leaning with the cone's, round a pocket cut into the cone to an upright recessed
face with a boss on it (the owner: "the blue should be the U-shaped bracket outline (with sloped sides), and green is
the inside of that bracket, and it should have a vertical recessed face", then of the frame leaning with the cone:
"2 but also you need to recess that inner bracket face much further in", then deeper still and prouder). Upright
behind the leaning frame, the pocket is deepest at its foot. The frame is the ring's worn metal, part of the stripe
plate, held by the large bolt in its pocket (the owner: "it should be a similar warn metal material, and I don't like
the little thin feet on the sides of the foot clamp. I think it should just look like part of the stripe plate and is
bolted using the large bolt inside"). At the top, a box clamp of the same metal holds the turning plate to the cone:
a block leaning with the cone over the plate's edge, its top ramped back, its underside sloping out of a tab as wide
bolted into the cone, its ends square to its faces.
One of each kind also stands each side of the breech pit at the rear (the owner: "we should put the same clamps on the
back side next to the gun pit too"), the top clamp's side NOTCH off the line framing the pit where it is nearest.
The clamps stand on plain paint, the cone's panels between them: one between each two clamp columns, its sides NOTCH
off the foot clamps' sloping legs and, past them, straight up the cone (the owner: "redraw the seam lines on the cone
pedestal to be more like square panels between the clamps rather than closely following the edges of the clamps",
then of a rough preview, "make the bottom of the panel follow the slope of the bottom clamp until it is passed the
clamp, then it goes up the cone", 2026-12-15; until h70 the panel lines stepped round each clamp on its outline).
The clamps turn with the cone; the decals they cover are cut away.
"""
import math
from dataclasses import dataclass, field
import bmesh
import bpy
from mathutils import Matrix, Vector
from build_azimuth import (BELT_IN, BOLT_IN, CONE_SEAMS, CONE_SEGS, CONE_TOP, PULL_LENGTH, ROTOR_R, RING_H, RING_MAT,
                           cone_face, cone_radius, foot_belt, panel_bolts, pit_frame_deg)
from common import AXIS_Y, CONE_BOTTOM, ROTOR_TOP, SUBTYPE_ID, apply_box_uv, finalize, unique
from decals import KEYED_BORE, LINE_RECESS, LONG_RECESS, STEEL_DETAILS, Decals
from panels import CORNER
from revolved import ConePatch, Waypoint

Outline = list[tuple[float, float]]     # (across the seam, height), counter-clockwise seen from outside
Plane = tuple[Vector, Vector]           # a point on it and its normal, in world space

CONE = cone_face()
SLOPE = (cone_radius(CONE_TOP) - cone_radius(CONE_BOTTOM)) / (CONE_TOP - CONE_BOTTOM)   # radius per metre up
OUT = Vector((1.0, -SLOPE)).normalized()        # the cone's outward normal in (radius, height)
RISE = OUT.x                # height per metre up the cone's face. The clamps' sizes up the face are measured along
                            # it, so the clamps keep their look however far the cone leans: as heights, the wider
                            # cone (common.FOOTPRINT) stretched them 14% up its face and their round corners into
                            # ovals (the owner: "the lower clamps might need to be re-scaled so they are a consistent
                            # thickness too on the sides and top", h89)
RING_TOP = CONE_BOTTOM + RING_H
SEAT = 0.005                # a flat back this far inside the round face it stands on, where it is furthest out
LIFT = 0.004                # a piece's foot this far off the face below it, so no two faces lie on one another
SINK = 0.002                # a piece standing on a ledge, its foot this far into it, for the same reason
CORNER_SEGS = 8             # a rounded corner's facets: 11 degrees apart, under CLAMP_FOLD, so they shade as one
CLAMP_MAT = RING_MAT        # the foot band's worn metal (the owner: "it should be a similar warn metal material", then
                            # "make those top clamps worn metal too")
RECESS_MAT = "PaintedMetal_Darker"      # mid grey, as the concept's recesses (the critic: VeryDark read as a hole)
CLAMP_FOLD = 15.0           # bevel and harden every fold past this
CLAMP_BEVEL = 0.008         # the clamps' chamfers (the owner, of 12 mm rolled ones: "too soft and marshmallow", and on
                            # the top clamps "too curved on the outer front face")
NOTCH = 0.05                # a panel's side this far off a clamp (off a U clamp's gap) along the face, as
                            # every line keeps from the edge beside it (the owner: "the same distance from edges and
                            # features", 5 cm, 2026-12-14)
REACH = 0.05                # a decal face this close to a clamp is cut along its sides,
CUT_OFF = 0.001             # this far off them: a cut end stands over the face it lies on, not against the wall
MIN_CUT = 0.02              # an outline's edges shorter than this (a rounded corner's facets) cut nothing
FOOT_SINK = 0.01            # the U clamps' feet this far into the ring, their chamfers buried (the owner: "chamfers
                            # under the bottom that need to be removed so it looks like it is part of the stripe plate")
GAP = 0.02                  # the panels cut back this far round the U clamps (the owner: "I want the paintable cone
                            # outer panel to have a gap around the foot clamps", then 2 cm of 1)
FRAME_BACK = 0.02           # the frame's back this far behind its pocket's recessed face
RECESS_BACK = 0.02          # the recessed face's plate, this thick
POCKET_GROW = 0.006         # the undercut's wall cut this far into the frame round its opening, hidden in it
POCKET_BACK = 0.003         # the cuts this far behind the recessed face
POCKET_OUT = 0.02           # their cutters' faces off the cone's


@dataclass(frozen=True)
class Boss:
    radius: float
    proud: float            # off its seat
    height: float           # its middle up the face from the ring's top
    bore: float             # the bore (Atlas3 #10) on its face, across: inside its bevel
    seat: float             # the seat ring's radius under it
    seat_proud: float


@dataclass(frozen=True)
class UClamp:
    """A frame standing on the foot ring's ledge, two legs sloping in to a bar, its face leaning with the cone's,
    round a pocket cut into the cone to an upright recessed face with a boss on it."""
    width: float            # across its foot
    top_width: float        # across its top
    leg: float              # each leg, across
    top: float              # up the face from the ring's top: the 90 degree seams' #36 pulls start well above its step
    proud: float            # its face off the cone's: its foot's outer corners stay inside the ring's upright edge
    recess: float           # the recessed face this far behind the frame's under the bar, further at its foot
    boss: Boss              # the large bolt holding it

    @property
    def face_lean(self) -> float:
        """How far in each side comes per metre up the face."""
        return (self.width - self.top_width) / 2 / self.top

    @property
    def lean(self) -> float:
        """How far in each side comes per metre up."""
        return self.face_lean / RISE

    @property
    def bar(self) -> float:
        """The bar across the legs' tops, up the face: as thick as a leg, square to its slope."""
        return self.leg / math.hypot(1.0, self.face_lean)

    def side(self, z: float) -> float:
        """The outer side's distance across at height z."""
        return self.width / 2 - self.lean * (z - RING_TOP)


@dataclass(frozen=True)
class BoxClamp:
    """A block over the cone's top edge onto the turning plate, its face leaning with the cone's, stepping out of a
    bolted tab as wide (the owner: "make the whole clamp the same width top to bottom")."""
    width: float
    below: float            # the block's foot down the face from the cone's top edge
    ledge: float            # its underside, sloping out from the tab's face over this much of the face
    proud: float            # its face off the cone's, and the cone's carried up past its edge
    corner: float           # its top corners' radius
    ramp: float             # its top's front edge cut back this far each way
    tab_down: float         # the tab's foot down the face from the cone's top edge
    tab_thick: float
    tab_corner: float       # its foot's corners' radius
    bolt_across: float      # the tab's two bolts, each side of the seam


U_CLAMP = UClamp(0.38, 0.27, 0.055, 0.26, 0.025, 0.06, Boss(0.04, 0.025, 0.11, 0.045, 0.052, 0.008))
BOX_CLAMP = BoxClamp(0.17, 0.08, 0.033, 0.06, 0.025, 0.035, 0.21, 0.03, 0.025, 0.045)
# Up the face, the sizes the clamps had as heights on the cone as drawn (FOOTPRINT 1.0); the U clamp's bar, 45 mm
# high, then 49 mm up that face, is now as thick as its legs, 54 mm
# 9 cm proud was "a tad too thick", then 26 cm wide and 7.5 cm proud: "I want the top clamps to be less wide and chunky
# at the top", then 21 cm on a 17 cm tab: "the top section is way wider than the lower part with the bolts"; a 2 cm
# square step out of a 4 cm tab: "make the step down a little deeper and more slope on the step"
BOX_UNDER = 0.02            # the clamps' tops under the plate's


def sag(half: float, radius: float) -> float:
    """How far a faceted round face of this radius falls behind a flat one half across touching it."""
    return half * half / (2 * radius) + radius * (1 - math.cos(math.pi / CONE_SEGS))


def face_s(z: float, out: float) -> float:
    """The radius at height z of the plane out metres proud of the cone, square to it."""
    return cone_radius(z) + out / OUT.x


def t_of(z: float) -> float:
    return (z - CONE.z0) / (CONE.z1 - CONE.z0)


def z_of(t: float) -> float:
    return CONE.z0 + (CONE.z1 - CONE.z0) * t


def inside(poly: list[tuple[float, float]], x: float, y: float) -> bool:
    hit = False
    for (x0, y0), (x1, y1) in zip(poly, poly[1:] + poly[:1]):
        if (y0 > y) != (y1 > y) and x < x0 + (y - y0) * (x1 - x0) / (y1 - y0):
            hit = not hit
    return hit


def arc(cu: float, cz: float, radius: float, a0: float, a1: float, segs: int = CORNER_SEGS) -> Outline:
    return [(cu + radius * math.cos(math.radians(a)), cz + radius * math.sin(math.radians(a)))
            for a in (a0 + (a1 - a0) * i / segs for i in range(segs + 1))]


@dataclass(frozen=True)
class Profile:
    """A face's distance off the cone's by height: (height, out) points going up, level past either end."""
    points: tuple[tuple[float, float], ...]

    def at(self, z: float) -> float:
        pts = self.points
        if z <= pts[0][0]:
            return pts[0][1]
        for (z0, out0), (z1, out1) in zip(pts, pts[1:]):
            if z <= z1:
                return out0 + (out1 - out0) * (z - z0) / (z1 - z0)
        return pts[-1][1]

    def ds_dz(self, z: float) -> float:
        """How fast the face's radius grows per metre up at height z."""
        h = 1e-4
        return SLOPE + (self.at(z + h) - self.at(z - h)) / (2 * h) / OUT.x


def flat(out: float) -> Profile:
    return Profile(((0.0, out), (1.0, out)))


def upright(radius: float) -> Profile:
    """An upright face radius from the turning axis, the cone's height through (its radius being straight)."""
    return Profile(tuple((z, (radius - cone_radius(z)) * OUT.x) for z in (CONE_BOTTOM, CONE_TOP)))


@dataclass(frozen=True)
class SeamFrame:
    """Plan directions at an upright seam: out from the turning axis and along the cone toward larger angles."""
    deg: float

    @property
    def radial(self) -> Vector:
        a = math.radians(self.deg)
        return Vector((math.sin(a), -math.cos(a), 0.0))

    @property
    def tangent(self) -> Vector:
        a = math.radians(self.deg)
        return Vector((math.cos(a), math.sin(a), 0.0))

    def at(self, s: float, z: float, u: float = 0.0) -> Vector:
        """The point s from the turning axis at height z, u across."""
        return Vector((0.0, AXIS_Y, z)) + self.radial * s + self.tangent * u

    def local(self, p: Vector) -> tuple[float, float, float]:
        """(s, z, u) of a point."""
        flat_p = Vector((p.x, p.y - AXIS_Y, 0.0))
        return flat_p.dot(self.radial), p.z, flat_p.dot(self.tangent)

    def normal(self, ds_dz: float = SLOPE) -> Vector:
        """Square to a face whose radius grows ds_dz per metre up (the cone's by default)."""
        n = Vector((1.0, -ds_dz)).normalized()
        return (self.radial * n.x + Vector((0.0, 0.0, n.y))).normalized()

    def waypoint(self, u: float, z: float) -> tuple[float, float]:
        """(angle, height fraction) on the cone of the point u across at height z."""
        t = t_of(z)
        return self.deg + math.degrees(math.asin(u / CONE.radius(t))), t

    def nudges(self) -> list[Vector]:
        """CUT_OFF steps across and up, both ways, and none."""
        up = Vector((0.0, 0.0, CUT_OFF))
        return [Vector(), self.tangent * CUT_OFF, -self.tangent * CUT_OFF, up, -up]


@dataclass(frozen=True)
class Prism:
    """An outline on the cone run out from a back face to a front face, each by its distance off the cone's: straight
    out from the turning axis (its ends level), or along the cone's normal when square (its ends square to its face)."""
    frame: SeamFrame
    outline: Outline
    back: Profile
    front: Profile
    square: bool = False
    floor: float = -math.inf    # no decal under this height lies under it

    def point(self, u: float, z: float, out: float) -> Vector:
        """The point out off the cone from the outline's point (u, z)."""
        if self.square:
            return self.frame.at(cone_radius(z) + out * OUT.x, z + out * OUT.y, u)
        return self.frame.at(face_s(z, out), z, u)

    def coords(self, p: Vector) -> tuple[float, float, float]:
        """(across, outline height, out off the cone) of a point."""
        s, z, u = self.frame.local(p)
        out = (s - cone_radius(z)) * OUT.x
        return u, (z - out * OUT.y if self.square else z), out

    def contains(self, p: Vector) -> bool:
        u, z, out = self.coords(p)
        return inside(self.outline, u, z) and self.back.at(z) < out < self.front.at(z)

    def planes(self) -> list[Plane]:
        """Cut planes CUT_OFF outside the outline's edges at least MIN_CUT long, each holding its edge and the way the
        prism runs out: the outline runs with the solid on its left, so outside is on an edge's right."""
        planes = []
        for (u0, z0), (u1, z1) in zip(self.outline, self.outline[1:] + self.outline[:1]):
            length = math.hypot(u1 - u0, z1 - z0)
            if length < MIN_CUT:
                continue
            p0 = self.point(u0, z0, 0.0)
            normal = (self.point(u1, z1, 0.0) - p0).cross(self.point(u0, z0, 1.0) - p0).normalized()
            step = 0.01 / length
            if normal.dot(self.point(u0 + (z1 - z0) * step, z0 + (u0 - u1) * step, 0.0) - p0) < 0:
                normal = -normal
            planes.append((p0 + normal * CUT_OFF, normal))
        return planes

    def near(self, p: Vector) -> bool:
        u, z, out = self.coords(p)
        uu, zz = [q[0] for q in self.outline], [q[1] for q in self.outline]
        return (min(uu) - REACH < u < max(uu) + REACH and min(zz) - REACH < z < max(zz) + REACH
                and self.back.at(z) - REACH < out < self.front.at(z) + REACH)


@dataclass
class Clamps:
    """The clamps' meshes, the cutters of the gaps and pockets round them, their decals and the solids decals are
    cut away under."""
    foot: bmesh.types.BMesh = field(default_factory=bmesh.new)
    top: bmesh.types.BMesh = field(default_factory=bmesh.new)
    recess: bmesh.types.BMesh = field(default_factory=bmesh.new)
    fittings: bmesh.types.BMesh = field(default_factory=bmesh.new)
    gaps: bmesh.types.BMesh = field(default_factory=bmesh.new)
    pockets: bmesh.types.BMesh = field(default_factory=bmesh.new)
    dec: Decals = field(default_factory=Decals)
    solids: list = field(default_factory=list)

    def prism(self, bm: bmesh.types.BMesh, prism: Prism, faces: list[list[int]] | None = None) -> None:
        """faces: the front's flat pieces, by outline index, where it folds; one face by default."""
        outline, front, back = prism.outline, prism.front, prism.back
        front_verts = [bm.verts.new(prism.point(u, z, front.at(z))) for u, z in outline]
        back_verts = [bm.verts.new(prism.point(u, z, back.at(z))) for u, z in outline]
        for face in faces or [list(range(len(outline)))]:
            bm.faces.new([front_verts[i] for i in face])
        bm.faces.new(back_verts[::-1])
        for i in range(len(outline)):
            j = (i + 1) % len(outline)
            bm.faces.new([front_verts[i], back_verts[i], back_verts[j], front_verts[j]])
        self.solids.append(prism)

    def round_part(self, floor: Vector, nrm: Vector, radius: float, proud: float, segs: int, taper: float) -> None:
        """A round (or hex) part standing proud of a face at floor, seated SEAT into it."""
        turn = nrm.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        bmesh.ops.create_cone(self.fittings, cap_ends=True, cap_tris=False, segments=segs, radius1=radius,
                              radius2=radius * taper, depth=proud + SEAT,
                              matrix=Matrix.Translation(floor + nrm * (proud - SEAT) / 2) @ turn)

    def boss(self, frame: SeamFrame, face: Profile, boss: Boss) -> None:
        z = RING_TOP + boss.height * RISE
        nrm = frame.normal(face.ds_dz(z))
        floor = frame.at(face_s(z, face.at(z)), z)
        self.round_part(floor, nrm, boss.seat, boss.seat_proud, 32, 1.0)
        floor = floor + nrm * boss.seat_proud
        self.round_part(floor, nrm, boss.radius, boss.proud, 32, 0.92)
        self.dec.quad(STEEL_DETAILS, floor + nrm * boss.proud, nrm, frame.tangent, boss.bore, boss.bore, KEYED_BORE)


def u_shape(spec: UClamp, z0: float, z1: float) -> tuple[Outline, list[list[int]]]:
    """The legs from z0 sloping in to the bar across their tops to z1, and the front's flat pieces: each leg and the
    bar, so none is concave."""
    under = z1 - spec.bar * RISE
    foot, waist, head = spec.side(z0), spec.side(under), spec.side(z1)
    outline = [(-foot, z0), (-foot + spec.leg, z0), (-waist + spec.leg, under), (waist - spec.leg, under),
               (foot - spec.leg, z0), (foot, z0), (waist, under), (head, z1), (-head, z1), (-waist, under)]
    return outline, [[0, 1, 2, 9], [4, 5, 6, 3], [9, 2, 3, 6, 7, 8]]


def recessed_face(spec: UClamp, z1: float) -> float:
    """The pocket's upright face, from the turning axis: spec.recess behind the frame's face under the bar."""
    return face_s(z1 - spec.bar * RISE, spec.proud) - spec.recess


def opening(spec: UClamp, z0: float, z1: float, grow: float) -> Outline:
    """The frame's opening from z0 up under the bar, grown this much into the frame each way."""
    under = z1 - spec.bar * RISE + grow
    return [(-spec.side(z0) + spec.leg - grow, z0), (spec.side(z0) - spec.leg + grow, z0),
            (spec.side(under) - spec.leg + grow, under), (-spec.side(under) + spec.leg - grow, under)]


def gap_outline(spec: UClamp, z0: float, z1: float) -> Outline:
    """The frame's outline from z0 up, grown GAP round its sloping sides and its top: the panels' cut round it."""
    off, top = GAP * math.hypot(1.0, spec.face_lean), z1 + GAP * RISE
    return [(-spec.side(z0) - off, z0), (spec.side(z0) + off, z0), (spec.side(top) + off, top),
            (-spec.side(top) - off, top)]


def beside_pit(across: float, z: float) -> float:
    """The seam, on the gun's left, putting a point across from it on the line framing the breech pit at height z."""
    t = t_of(z)
    return pit_frame_deg(CONE, t) - math.degrees(math.asin(across / CONE.radius(t)))


def u_clamp(clamps: Clamps, frame: SeamFrame, spec: UClamp) -> None:
    z0, z1 = RING_TOP - FOOT_SINK, RING_TOP + spec.top * RISE
    back = recessed_face(spec, z1)
    outline, faces = u_shape(spec, z0, z1)
    # Each piece reaches under the ring's top, sunk into the ring or cutting the panels through, but covers nothing on
    # the ring's face: on the cone made wider at its foot (h90) the feet's sharp corners came within CUT_OFF of the
    # hazard stripe and trimmed its top edge, though the bevelled feet lie 3.5 mm inside the ring.
    floor = RING_TOP
    clamps.prism(clamps.foot, Prism(frame, outline, upright(back - FRAME_BACK), flat(spec.proud), floor=floor), faces)
    recess = upright(back)
    clamps.prism(clamps.recess, Prism(frame, opening(spec, z0 - SINK, z1, LIFT), upright(back - RECESS_BACK), recess,
                                      floor=floor))
    clamps.boss(frame, recess, spec.boss)
    cut_back, cut_front = upright(back - POCKET_BACK), flat(POCKET_OUT)
    clamps.prism(clamps.gaps, Prism(frame, gap_outline(spec, z0 - 2 * SINK, z1), cut_back, cut_front, floor=floor))
    clamps.prism(clamps.pockets, Prism(frame, opening(spec, z0 - 2 * SINK, z1, POCKET_GROW), cut_back, cut_front,
                                       floor=floor))


def box_clamp(clamps: Clamps, frame: SeamFrame, spec: BoxClamp) -> None:
    """One solid run out square to the cone, so its foot and its sides stand square to its faces (the owner, of a
    level foot: "it looks like it slopes level with the ground (bad)")."""
    def z(v: float) -> float:
        return CONE_TOP + v * RISE

    # v: up the face from the cone's top edge, so its round corners stay round
    t0, v0, v1 = -spec.tab_down, -spec.below, (ROTOR_TOP - BOX_UNDER - CONE_TOP) / RISE
    half, vc, ledge, f, r = spec.width / 2, v1 - spec.ramp, v0 - spec.ledge, spec.tab_corner, spec.corner
    foot = arc(-half + f, t0 + f, f, 180.0, 270.0) + arc(half - f, t0 + f, f, 270.0, 360.0)
    head = arc(half - r, v1 - r, r, 0.0, 90.0) + arc(-half + r, v1 - r, r, 90.0, 180.0)
    face = foot + [(half, ledge), (half, v0), (half, vc)] + head + [(-half, vc), (-half, v0), (-half, ledge)]
    outline = [(u, z(v)) for u, v in face]
    n, k = len(outline), len(foot)
    faces = [list(range(k + 1)) + [n - 1], [k, k + 1, n - 2, n - 1], [k + 1, k + 2, n - 3, n - 2],
             list(range(k + 2, n - 2))]
    front = Profile(((z(ledge), spec.tab_thick), (z(v0), spec.proud), (z(vc), spec.proud),
                     (z(v1), spec.proud - spec.ramp)))
    clamp = Prism(frame, outline, flat(-SEAT - sag(half, ROTOR_R)), front, square=True)
    clamps.prism(clamps.top, clamp, faces)
    zb = z((t0 + ledge) / 2)
    for hand in (1, -1):
        clamps.dec.bolt(clamp.point(hand * spec.bolt_across, zb, spec.tab_thick), frame.normal(),
                        material=STEEL_DETAILS)


def bisect(bm: bmesh.types.BMesh, faces: list, co: Vector, no: Vector) -> None:
    edges = unique(e for f in faces for e in f.edges)
    verts = unique(v for f in faces for v in f.verts)
    bmesh.ops.bisect_plane(bm, geom=list(faces) + edges + verts, dist=1e-7, plane_co=co, plane_no=no)


def turning_decals(parent, material: str = "") -> list:
    return [ob for ob in bpy.data.objects if ob.type == 'MESH' and ob.parent == parent
            and ob.name.startswith("Decals_") and ob.name.endswith(material)]


def under(solids: list, p: Vector) -> bool:
    """Whether a point is under a clamp, or within CUT_OFF of one's edge: the sliver an edge's cut leaves goes too."""
    return any((p + d).z > solid.floor and solid.contains(p + d) for solid in solids for d in solid.frame.nudges())


def trim_covered_decals(solids: list, parent) -> None:
    """The decals already built cut along each clamp's sides and the pieces under it deleted, so a line or stripe
    running under one ends on its side."""
    for ob in turning_decals(parent):
        world, rot = ob.matrix_world, ob.matrix_world.to_3x3()
        local = world.inverted()
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        for solid in solids:
            for co, no in solid.planes():
                near = [f for f in bm.faces if any(solid.near(world @ v.co) for v in f.verts)]
                if near:
                    bisect(bm, near, local @ co, (rot.transposed() @ no).normalized())
        gone = [f for f in bm.faces if under(solids, world @ f.calc_center_median())]
        if gone:
            bmesh.ops.delete(bm, geom=gone, context='FACES')
            bm.to_mesh(ob.data)
        bm.free()


def cut(bm: bmesh.types.BMesh, name: str, part_name: str, parent) -> None:
    """Cut a part by a hidden cutter turning with it, as the breech pit is."""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    apply_box_uv(bm)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(bpy.data.materials.get(RECESS_MAT))
    helper = bpy.data.objects.new(name, me)
    bpy.data.scenes[SUBTYPE_ID].collection.objects.link(helper)
    helper.hide_render = True
    helper.display_type = 'WIRE'
    helper.parent = parent
    helper.matrix_parent_inverse = parent.matrix_world.inverted()
    part = bpy.data.objects[part_name]
    mod = part.modifiers.new(name.removeprefix("Helper_"), 'BOOLEAN')
    mod.operation, mod.solver, mod.object = 'DIFFERENCE', 'EXACT', helper
    mod.material_mode = 'TRANSFER'
    # after the bevel, before the weighted normals
    part.modifiers.move(len(part.modifiers) - 1, min(1, len(part.modifiers) - 1))


@dataclass(frozen=True)
class PanelSide:
    """A cone panel's side by a clamp column: from the foot belt up beside the foot clamp's sloping leg, NOTCH off the
    panels' gap round it, to NOTCH over the gap's top (the knee), then straight up the cone to the top belt."""
    foot: Waypoint
    knee: Waypoint
    head: Waypoint
    bolt: float             # its angle at the foot row of panel bolts


def panel_side(deg: float, hand: int, spec: UClamp) -> PanelSide:
    """The side of the panel on the hand side (1: toward larger angles) of the clamp column at deg."""
    frame = SeamFrame(deg)
    foot_t, top_t = foot_belt(CONE), 1 - BELT_IN / CONE.slant
    off = (GAP + NOTCH) * math.hypot(1.0, spec.face_lean)
    low, row = z_of(foot_t), z_of(foot_t + BOLT_IN[1] / CONE.slant)
    knee = z_of(t_of(RING_TOP + (spec.top + GAP) * RISE) + NOTCH / CONE.slant)
    turn = frame.waypoint(hand * (spec.side(knee) + off), knee)
    return PanelSide(frame.waypoint(hand * (spec.side(low) + off), low), turn, (turn[0], top_t),
                     frame.waypoint(hand * (spec.side(row) + off), row)[0])


def cone_panels(dec: Decals, columns: list[float]) -> None:
    """One panel between each two clamp columns, in angle order (the breech pit lies between the last and the first),
    from the foot belt to the top belt, its corners cut as every panel's, with a bolt BOLT_IN in from each corner."""
    foot_t, top_t = foot_belt(CONE), 1 - BELT_IN / CONE.slant
    rows = (foot_t + BOLT_IN[1] / CONE.slant, top_t - BOLT_IN[1] / CONE.slant)
    for a, b in zip(columns, columns[1:]):
        left, right = panel_side(a, 1, U_CLAMP), panel_side(b, -1, U_CLAMP)
        outline = [left.foot, right.foot, right.knee, right.head, left.head, left.knee]
        lo, hi = left.foot[0], right.foot[0]
        ConePatch(CONE, lo, hi).loop(dec, [((d - lo) / (hi - lo), t) for d, t in outline], cut=CORNER)
        panel_bolts(CONE, dec, left.bolt, right.bolt, rows[0])
        panel_bolts(CONE, dec, left.knee[0], right.knee[0], rows[1])


def rear_pulls(dec: Decals) -> None:
    """A #36 pull on each rear panel's front side, midway up, reaching into the panel, painted as the seam under it
    (the owner found the dark ones on Keen's seam "misplaced", 2026-12-15)."""
    mid = (foot_belt(CONE) + 1 - BELT_IN / CONE.slant) / 2
    half = PULL_LENGTH / 2 / CONE.slant
    for hand in (1, -1):
        edge = panel_side(hand * CONE_SEAMS[-1], hand, U_CLAMP).knee[0]
        CONE.recess(dec, edge, mid - half, mid + half, edge + hand * 10.0, LONG_RECESS, LINE_RECESS)


def build_cone_clamps(col, parent) -> None:
    clamps = Clamps()
    rear = beside_pit(BOX_CLAMP.width / 2 + NOTCH, CONE_TOP)
    columns = sorted(hand * deg for hand in (1, -1) for deg in CONE_SEAMS + (rear,))
    for deg in columns:
        u_clamp(clamps, SeamFrame(deg), U_CLAMP)
        box_clamp(clamps, SeamFrame(deg), BOX_CLAMP)
    trim_covered_decals(clamps.solids, parent)
    cone_panels(clamps.dec, columns)
    rear_pulls(clamps.dec)
    for bm, name in ((clamps.foot, "Az_ConeFootClamps"), (clamps.top, "Az_ConeTopClamps")):
        finalize(bm, name, col, CLAMP_MAT, parent, bevel=CLAMP_BEVEL, smooth_deg=CLAMP_FOLD, bevel_angle=CLAMP_FOLD)
    finalize(clamps.recess, "Az_ConeClampRecesses", col, RECESS_MAT, parent, bevel=0.006, smooth_deg=CLAMP_FOLD,
             bevel_angle=CLAMP_FOLD)
    finalize(clamps.fittings, "Az_ConeClampBolts", col, RING_MAT, parent, bevel=0.003, smooth_deg=CLAMP_FOLD,
             bevel_angle=CLAMP_FOLD)
    cut(clamps.gaps, "Helper_ConeClampGaps", "Az_Cone", parent)                 # the panels, round the frames
    cut(clamps.pockets, "Helper_ConeClampPockets", "Az_ConeUndercut", parent)   # the wall, inside them
    clamps.dec.finish("ConeClamps_", col, parent)
