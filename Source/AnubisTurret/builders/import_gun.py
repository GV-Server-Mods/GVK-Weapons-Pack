"""Bring the Artemis gun into the Anubis scene and split it between the turret's parts.

The Artemis pre-freeze objects (live Bevel/WeightedNormal modifiers, vanilla materials) are appended, lifted by
Z_BORE and parented:
  - elevation: barrel, emissive rails and the whole coaxial breech (it pitches on the Artemis trunnion axles);
  - azimuth: the split drum (gunhouse), rear capacitor/fan booms, trunnion bearing housings, top sensor;
  - base: the slimmed vanilla bottom conveyor port and its detector (moved down to the new mount face), and a copy
    of both under the block's centre cell (h93).
Decal objects are split per face: faces in the central channel above the channel floor ride the elevation part.
The Artemis pedestal, the breech saddle post (the breech now hangs on its trunnions), and the subpart-borne
keypad and detectors are dropped; stage 2 puts the interaction points on the base.
"""
import math
from collections import defaultdict
from dataclasses import dataclass

import bpy
import bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
from common import (ARTEMIS_BLEND, KEEN_SMOOTH, PORT_YS, PORTS, Z_BORE, Z_BOTTOM, add_smooth_by_angle,
                    link_vanilla_materials, unique)
from decals import BOLT, BOLT_CLEAR, SEAM_W, SEAMS, SHARP_TURN, SUNKEN_BOLT, corner_cut, line_piece

ELEV = ["Barrel_EmissiveRails", "Barrel_ThreeBlades", "Breech_Coupler", "Breech_DorsalCore",
        "Breech_GroovedDrum", "Breech_LaunchRingEmissive", "Breech_RearCap", "Breech_SabotBore",
        "Breech_YokeShaft", "Breech_TrunnionAxles"]
AZ = ["Receiver_ArmorTrim", "Receiver_Core", "Receiver_Cowls", "Receiver_SensorAperture", "Receiver_SensorHoods",
      "Receiver_SensorHousing", "Receiver_SensorScanner", "Receiver_SensorYoke", "Receiver_ShadowRecesses",
      "Receiver_ShinyHardware", "Prongs_DrumsAndFins", "Prongs_Hull", "Prongs_ShadowCavities",
      "Breech_TrunnionHousings", "AmmoHatch_L_section_1"]
BASE = ["ConveyorPort_Bottom_section_1", "detector_conveyor_1"]
DECALS = ["Decals_BoxPanelLines", "Decals_DarkPortsBoltsVents", "Decals_DrumPanelsAndBolts", "Decals_DrumSeams",
          "Decals_StencilsAndSigns", "Decals_WarningsAndLugBolts"]
ROOT = "GVK_ArtemisRailgun"
CHANNEL_X = 0.535       # drum channel half-width is 0.54; blades reach 0.53
CHANNEL_HALF = 0.545    # the channel's walls
CHANNEL_FLOOR_Z = -0.70  # Artemis coords: breech bottom -0.51, channel floor discs from -0.905 down
PEDESTAL_Z = -1.07       # Artemis coords: below the drum bottom (-1.06) is the dropped Artemis pedestal
# The Artemis's bolt heads are 26 mm, the Anubis's BOLT. In the Anubis's copy those on the paintable drum grow to
# BOLT, each about its centre, and slide straight away from the nearest other decal until they keep BOLT_CLEAR from
# it. The dark ones keep their size: most stand on the booms' narrow strips, which a 45 mm head overhangs by 6 mm.
BOLT_DECALS = ["Decals_DrumPanelsAndBolts"]
# The Artemis lays dark bolts and handle pockets on the breech's paint, and dark lines over the barrel blades' bare
# steel. In the Anubis's copy each decal face takes the variant of the metal under it (se-dev-blender, keen-style/
# materials.md, "Decal variant follows the host"; the owner picked it of the h85 look test, 2026-12-17).
HOST_VARIANTS = {("Atlas3_Darker", "PaintedMetal_Colorable"): "Atlas3_Colorable",
                 ("Atlas4_Darker", "Chrome"): "Atlas4_Chrome"}
HOST_REACH = 0.006           # a decal's host: the first face within this of it, back along its normal (matched
                             # after the buried-face cull: under the blades' dark faces lie steel ones it takes)
# The Artemis's panel lines are one quad per straight run, mitred where two meet. In the Anubis's copy each corner
# that turns SHARP_TURN or more gets the small chamfer the Anubis's own lines have (the owner: "Can you add the small
# chamfers on those seams on the gun body too? those 90 degree corners", 2026-12-13).
SEAM_DECALS = ["Decals_BoxPanelLines", "Decals_DrumSeams"]
# A chamfer reaches at most this share of either run it joins, so a short run between two cut corners keeps a
# straight middle twice as long as their chamfers. At 0.45 the Artemis's small 45 degree cuts on the drum frame's lower
# corners (64 mm) became four like steps and read as round beside its large cuts above (the owner: "you have an
# inconsistent mix of faceted seam corners and non-faceted. Make it consistent", 2026-12-15).
CHAMFER_SHARE = 0.175
SEAM_V = (0.4834, 0.5166)   # the Atlas4 line piece's v, across a line
# The Artemis's painted lines are that piece 17 mm across on Atlas4_Colorable. In the Anubis's copy they are the Anubis's
# own: its paint line (decals.PAINT_LINE) on SEAMS, SEAM_W across about the same centre line (the owner: "Keen seam,
# 37 mm", 2026-12-14). The dark ones stay.
ARTEMIS_SEAMS = "Atlas4_Colorable"
ARTEMIS_SEAM_W = 0.017
KEEN_V = (line_piece(SEAMS)[1], line_piece(SEAMS)[3])
NODE = 0.002                 # line ends closer than this meet
# The Artemis frames each drum half's round side with lines 8.5 cm in from its edges. In the Anubis's copy they stand
# 5 cm in, as the cone's lines do from theirs (the owner: "I want those seam lines on the cone and on the gun to have
# the same distance from edges and features", then "5 cm, as the cone", 2026-12-14), the uprights over the cone's
# front seams; the bolts just inside a line move with it. In Artemis coordinates, degrees from the front each way.
DRUM_AXIS_Y = 2.5
DRUM_SIDE_R = 1.2475         # the drum's 1.246 and the decals' 1.5 mm lift
DRUM_ON = 0.004              # a decal corner this close to that radius lies on the round side
# The Artemis's booms (Prongs_Hull) run into the drum's rear with their flat sides tangent to its round side, at its
# 1.246 m radius, from the tangent line back: over the drum's first 7 cm facet the boom's side lay under 1.5 mm off
# it and flickered (z-fight scan, h76). In the Anubis's copy, that facet is sunk DRUM_SINK into the boom wherever the
# boom's flat side covers it, over a DRUM_SINK_RIM slope, so the buried-face cull takes it; the drum and the boom look
# as they did (se-dev-blender "A cover is not a nudge": end the covered part under the cover).
DRUM_R = 1.246
DRUM_FACET = 0.0699          # the drum's facet from the tangent line back
DRUM_SINK = 0.003
DRUM_SINK_RIM = 0.004
DRUM_ROWS = ((0.345, 0.38), (-0.945, -0.98))        # the top and bottom lines: from, to
DRUM_UPRIGHTS = ((29.70, 28.0), (150.30, 152.0))    # the front and rear lines, 5.04 cm from the canyon's corners
DRUM_LINE = 0.0105           # a corner this close to a line's middle is on it (half its 17 mm and 2 mm)
DRUM_BOLT_IN = 0.10          # a bolt this close inside a line moves with it
# The Artemis's armour trim folds 6 degrees between wide flat faces and shades the fold smooth, a soft gradient across
# them (the skill's shading_check: "flat-face tilt/soft fold", on the Artemis's own file too). The Anubis's copy marks
# each such fold beside a wide face sharp. Wide as shading_check counts it: over WIDE_AREA and WIDE_ACROSS across.
# The blades fault the same way, but their smoothing runs on round each corner through near-flat faces, so there
# every fold of SOFT_FOLD is made sharp (the owner, on leaving them as the Artemis has them: "why would you assume a
# block that isn't even done yet is correct?", then "do the fixes", 2026-12-13).
SOFT_FOLD_PARTS = {"Receiver_ArmorTrim": True, "Barrel_ThreeBlades": False}    # part: only folds beside a wide face
SOFT_FOLD = (3.5, 30.0)      # degrees
PORT_YELLOW_UPM = 0.70       # the conveyor port frame's yellow, UV per metre: the Artemis's remapped vanilla port had
                             # 0.83, Keen's frames 0.52 to 0.72 (keen_check; the owner's pick, 2026-12-13)
WIDE_AREA, WIDE_ACROSS = 0.01, 0.04
# Artemis decals mapped off their piece's own proportions (the skill's keen_check: "decal stretch"), squared in the
# Anubis's copy. Each entry: object, the piece's uv box, and how: "shrink" the face along its long-texel side about its
# centre, "grow" it across (v) about its centre line, so a code laid over several faces stays one line, or "narrow" a
# piece laid round a curve in strips across (u) toward its middle, along its own curved sheet.
SQUARE_TEXELS = [
    ("Decals_DrumPanelsAndBolts", (0.0049, 0.6929, 0.0586, 0.8071), "shrink"),   # Atlas3 #15 pill slots, 1.11
    ("Decals_DarkPortsBoltsVents", (0.6245, 0.2544, 0.7505, 0.4331), "shrink"),  # Atlas3 #33 access panels, 0.88
    ("Decals_StencilsAndSigns", (0.0126, 0.3857, 0.1285, 0.4034), "grow"),       # Atlas2 #41 MXS-2859-B, 0.88
    ("Decals_StencilsAndSigns", (0.061, 0.3643, 0.1284, 0.3818), "grow"),        # Atlas2 #43 OB40-E, 0.80
    ("Decals_DrumPanelsAndBolts", (0.0049, 0.4429, 0.0586, 0.6826), "narrow"),   # Atlas3 #20 tall slots, 0.60
]
SQUARE_WITHIN = 0.05         # texels this close to square are left as they are
# The cowls' vents: the Artemis lays the slatted vent (Atlas3 #24, 236 x 492 px) along runs of quads round the cowl
# tops' curved edge, stretched 3 times on its 314 mm runs and 1.3 times on its 136 mm ones. They are laid again as the
# vent grille (Decals #30) the Artemis lays round the cowls' inner curve, whole slots in rows along each run at about
# that grille's scale (the owner: "Can you make these cowl vents just use the grated catwalk texture thats already
# right there?").
SLATTED_VENT = (0.6924, 0.4424, 0.8076, 0.6826)
GRILLE_HOST = "Decals_WarningsAndLugBolts"     # the Artemis decals that carry the grille, and its material
GRILLE_MATERIAL = "Decals"
ATLAS_PX = 2048
GRILLE_CORNER = (1472, 384)     # #30's top left corner on its atlas, px from the atlas's top left
GRILLE_PITCH = (57.5, 23.0)     # its slots' spacing along them and across, px
GRILLE_FIRST = (28.5, 11.0)     # its first slot's centre from its corner, px; a slot is 46 x 11 px
GRILLE_SLOT_W = 11.0
GRILLE_COLS = 9                 # whole slots along it after the first, which has 6 px before it
GRILLE_SCALE = 0.000814         # metres per px on the cowls' inner curve


@dataclass
class _Line:
    """One straight run of a panel line: its face and, at each end (lower u first), its two corners as (point, uv),
    lower v first, in Artemis coordinates."""
    face: bmesh.types.BMFace
    ends: list[list[tuple[Vector, Vector]]]
    nrm: Vector
    changed: bool = False

    def centre(self, end: int) -> Vector:
        return (self.ends[end][0][0] + self.ends[end][1][0]) / 2

    def width(self, end: int, along: Vector) -> float:
        return abs((self.ends[end][1][0] - self.ends[end][0][0]).dot(self.nrm.cross(along)))

    def move_end(self, end: int, to: Vector, side: Vector, back: float) -> None:
        """Put the end's centre at to with its corners at side either way, its u moved back this share of the
        way to the other end."""
        far, centre = self.ends[1 - end][0][1].x, self.centre(end)
        self.ends[end] = [(to + side * (1.0 if (p - centre).dot(side) > 0 else -1.0),
                           Vector((st.x + (far - st.x) * back, st.y))) for p, st in self.ends[end]]
        self.changed = True


def _in_saddle(c):
    """Breech saddle post, its struts and centre trim (Artemis coords): replaced by the trunnion hanging."""
    return abs(c.x) < 0.30 and -0.93 < c.z < -0.35 and 2.15 < c.y < 2.85


def _in_channel_floor(c):
    """The drum's floor between its halves and the flange the saddle post stood on (Artemis coords): an open shell
    that showed its inside where the breech pit cuts it. The Anubis builds it closed (Az_ChannelFloor)."""
    return abs(c.x) < CHANNEL_HALF and -1.07 < c.z < -0.88 and 1.5 < c.y < 3.0


def _keep_faces(ob, pred_world):
    """Delete the faces of ob whose world-space centre fails pred."""
    me = ob.data
    bm = bmesh.new()
    bm.from_mesh(me)
    mw = ob.matrix_world
    dead = [f for f in bm.faces if not pred_world(mw @ f.calc_center_median())]
    bmesh.ops.delete(bm, geom=dead, context='FACES')
    bm.to_mesh(me)
    bm.free()
    return len(me.polygons)


def _is_bolt(face, uv) -> bool:
    us = [loop[uv].uv for loop in face.loops]
    return abs(min(u.x for u in us) - SUNKEN_BOLT[0]) < 0.002 and abs(max(u.y for u in us) - SUNKEN_BOLT[3]) < 0.002


def _other_decals(objs, world) -> BVHTree:
    """Every Artemis decal face but the bolt heads, in Artemis coordinates."""
    verts, polys = [], []
    for n in DECALS:
        bm = bmesh.new()
        bm.from_mesh(objs[n].data)
        uv = bm.loops.layers.uv.active
        for f in bm.faces:
            if not _is_bolt(f, uv):
                polys.append(tuple(range(len(verts), len(verts) + len(f.verts))))
                verts += [world[n] @ v.co for v in f.verts]
        bm.free()
    return BVHTree.FromPolygons(verts, polys)


def _harden_soft_folds(ob, wide_only: bool) -> int:
    """Mark sharp each smooth fold of SOFT_FOLD degrees (beside a wide face, if wide_only); returns how many."""
    me = ob.data
    wide = set()
    for p in me.polygons:
        longest = max((me.vertices[a].co - me.vertices[b].co).length for a, b in p.edge_keys)
        if not wide_only or (p.area > WIDE_AREA and p.area / longest > WIDE_ACROSS):
            wide.add(p.index)
    faces_of = defaultdict(list)
    for p in me.polygons:
        for key in p.edge_keys:
            faces_of[key].append(p)
    low, high = (math.radians(a) for a in SOFT_FOLD)
    marked = 0
    for e in me.edges:
        pair = faces_of[e.key]
        if e.use_edge_sharp or len(pair) != 2 or not any(p.index in wide for p in pair):
            continue
        if low < pair[0].normal.angle(pair[1].normal, 0.0) < high:
            e.use_edge_sharp = True
            marked += 1
    return marked


def _bevelled(edge, bevel, weight) -> bool:
    if bevel is None:
        return False
    if bevel.limit_method == 'WEIGHT':
        return weight is not None and edge[weight] > 0
    return edge.calc_face_angle(0.0) > bevel.angle_limit


def _keen_shading(ob) -> None:
    """Shade a part as finalize does: unmark the Artemis's hard edges that its bevel replaces or that fold under
    KEEN_SMOOTH, and let Smooth by Angle, ahead of the weighted normals, mark the finished mesh by angle."""
    bevel = next((m for m in ob.modifiers if m.type == 'BEVEL'), None)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    weight = bm.edges.layers.float.get("bevel_weight_edge")
    for e in bm.edges:
        if not e.smooth and e.is_manifold and (_bevelled(e, bevel, weight)
                                               or e.calc_face_angle(0.0) < math.radians(KEEN_SMOOTH)):
            e.smooth = True
    bm.to_mesh(ob.data)
    bm.free()
    add_smooth_by_angle(ob)
    normals = next((i for i, m in enumerate(ob.modifiers) if m.type == 'WEIGHTED_NORMAL'), None)
    if normals is not None:
        ob.modifiers.move(len(ob.modifiers) - 1, normals)


def _rescale_port_yellow(ob) -> None:
    """Scale the conveyor port frame's yellow UVs so its area-weighted median density is PORT_YELLOW_UPM."""
    yellow = {i for i, m in enumerate(ob.data.materials) if m is not None and m.name == "PaintedMetal_Yellow"}
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    uv = bm.loops.layers.uv.active
    faces = [f for f in bm.faces if f.material_index in yellow and f.calc_area() > 1e-9]
    density = []
    for f in faces:
        corners = [loop[uv].uv for loop in f.loops]
        uv_area = abs(sum((corners[0] - corners[i]).cross(corners[0] - corners[i + 1])
                          for i in range(1, len(corners) - 1))) / 2
        density.append((math.sqrt(uv_area / f.calc_area()), f.calc_area()))
    density.sort()
    half, run, median = sum(a for _, a in density) / 2, 0.0, density[-1][0]
    for d, a in density:
        run += a
        if run >= half:
            median = d
            break
    loops = [loop for f in faces for loop in f.loops]
    centre = sum((loop[uv].uv for loop in loops), Vector((0.0, 0.0))) / len(loops)
    for loop in loops:
        loop[uv].uv = centre + (loop[uv].uv - centre) * (PORT_YELLOW_UPM / median)
    bm.to_mesh(ob.data)
    bm.free()


def _texel_axes(f, uv) -> tuple[Vector, Vector] | None:
    """How far a decal face runs per unit of u and of v (dP/du, dP/dv), from its first three corners."""
    (p0, s0), (p1, s1), (p2, s2) = ((loop.vert.co, loop[uv].uv) for loop in list(f.loops)[:3])
    du1, dv1, du2, dv2 = s1.x - s0.x, s1.y - s0.y, s2.x - s0.x, s2.y - s0.y
    det = du1 * dv2 - du2 * dv1
    if abs(det) < 1e-12:
        return None
    e1, e2 = p1 - p0, p2 - p0
    return (e1 * dv2 - e2 * dv1) / det, (e2 * du1 - e1 * du2) / det


def _in_box(f, uv, box) -> bool:
    return all(box[0] - 1e-3 <= loop[uv].uv.x <= box[2] + 1e-3 and box[1] - 1e-3 <= loop[uv].uv.y <= box[3] + 1e-3
               for loop in f.loops)


def _weights(p: Vector, a: Vector, b: Vector, c: Vector) -> tuple[float, float, float] | None:
    """p's barycentric weights in the 2D triangle a, b, c."""
    d = (b.x - a.x) * (c.y - a.y) - (c.x - a.x) * (b.y - a.y)
    if abs(d) < 1e-14:
        return None
    wb = ((p.x - a.x) * (c.y - a.y) - (c.x - a.x) * (p.y - a.y)) / d
    wc = ((b.x - a.x) * (p.y - a.y) - (p.x - a.x) * (b.y - a.y)) / d
    return 1 - wb - wc, wb, wc


def _sheet_point(faces, uv, st: Vector) -> Vector | None:
    """The point of a decal's faces at uv st, each face mapped linearly over its triangles (on a shared edge, either
    face's)."""
    best, best_w = None, -0.01
    for f in faces:
        loops = list(f.loops)
        for a, b, c in ((loops[0], loops[i], loops[i + 1]) for i in range(1, len(loops) - 1)):
            w = _weights(st, a[uv].uv, b[uv].uv, c[uv].uv)
            if w is not None and min(w) > best_w:
                best, best_w = a.vert.co * w[0] + b.vert.co * w[1] + c.vert.co * w[2], min(w)
    return best


def _pieces(faces) -> list[list]:
    """The faces in groups that touch (share a corner's place)."""
    groups: list[list] = []
    places: list[set] = []
    for f in faces:
        mine = {tuple(round(c, 4) for c in v.co) for v in f.verts}
        hit = [i for i, s in enumerate(places) if s & mine]
        merged, spots = [f], set(mine)
        for i in reversed(hit):
            merged += groups.pop(i)
            spots |= places.pop(i)
        groups.append(merged)
        places.append(spots)
    return groups


def _narrowed(faces, uv) -> dict:
    """Where the corners of a piece laid in strips go when it is narrowed across (u) to its own proportion: each
    corner to the place on the old strips that held the uv it now shows, toward the piece's middle."""
    axes = _texel_axes(faces[0], uv)
    if axes is None:
        return {}
    stretch = axes[1].length / axes[0].length
    if abs(stretch - 1) <= SQUARE_WITHIN:
        return {}
    us = [loop[uv].uv.x for f in faces for loop in f.loops]
    middle = (min(us) + max(us)) / 2
    moved = {}
    for f in faces:
        for loop in f.loops:
            st = loop[uv].uv
            spot = _sheet_point(faces, uv, Vector((middle + (st.x - middle) * stretch, st.y)))
            if spot is not None:
                moved[loop.vert] = spot
    return moved


def _squared(f, uv, box, how: str) -> dict:
    """Where a SQUARE_TEXELS face's corners go."""
    axes = _texel_axes(f, uv)
    if axes is None:
        return {}
    du, dv = axes
    stretch = dv.length / du.length
    if abs(stretch - 1) <= SQUARE_WITHIN:
        return {}
    axis, scale = (dv, 1 / stretch) if how == "grow" or stretch > 1 else (du, stretch)
    centre, axis = f.calc_center_median(), axis.normalized()
    return {v: v.co + axis * ((v.co - centre).dot(axis) * (scale - 1)) for v in f.verts}


Edge = tuple[float, Vector, Vector]     # a cross edge of a vent run: how far along the run, its two corners


def _run_edges(run, uv) -> list[Edge]:
    """A vent run's cross edges in order along it (the piece's v runs along the run), with the distance along it."""
    sides: dict[float, list] = {}
    for f in run:
        for loop in f.loops:
            st = loop[uv].uv
            sides.setdefault(round(st.y, 4), [None, None])[0 if abs(st.x - SLATTED_VENT[0]) < 1e-3 else 1] = \
                loop.vert.co.copy()
    edges, along, last = [], 0.0, None
    for _, (a, b) in sorted(sides.items()):
        mid = (a + b) / 2
        along += (mid - last).length if last is not None else 0.0
        edges.append((along, a, b))
        last = mid
    return edges


def _grille_box(length: float, width: float) -> tuple[float, float, float, float]:
    """The grille's uv box for a vent this long and wide: whole slots along it from mid gap to mid gap, and as many
    whole rows across as fit, centred, at about GRILLE_SCALE."""
    (pitch_u, pitch_v), (first_u, first_v) = GRILLE_PITCH, GRILLE_FIRST
    cols = min(GRILLE_COLS, max(1, round(length / (pitch_u * GRILLE_SCALE))))
    px_per_m = cols * pitch_u / length
    half = width * px_per_m / 2
    rows = max(1, int((2 * half - GRILLE_SLOT_W) / pitch_v) + 1)
    x0 = first_u + pitch_u / 2
    y_mid = first_v + pitch_v * (1 + (rows - 1) / 2)    # rows from the second on
    cx, cy = GRILLE_CORNER
    return ((cx + x0) / ATLAS_PX, 1 - (cy + y_mid + half) / ATLAS_PX,
            (cx + x0 + cols * pitch_u) / ATLAS_PX, 1 - (cy + y_mid - half) / ATLAS_PX)


def _relay_vent_run(bm, uv, run, material: int) -> None:
    """One vent run replaced by the grille along the same curve: u along it, v across."""
    edges = _run_edges(run, uv)
    length = edges[-1][0]
    width = sum(((a - b).length for _, a, b in edges), 0.0) / len(edges)
    u0, v0, u1, v1 = _grille_box(length, width)
    up = run[0].normal.copy()
    verts = [(bm.verts.new(a), bm.verts.new(b), u0 + (u1 - u0) * s / length) for s, a, b in edges]
    for (pa, qa, ua), (pb, qb, ub) in zip(verts, verts[1:]):
        corners = [(pa, (ua, v0)), (qa, (ua, v1)), (qb, (ub, v1)), (pb, (ub, v0))]
        if (qa.co - pa.co).cross(pb.co - pa.co).dot(up) < 0:
            corners.reverse()
        f = bm.faces.new([v for v, _ in corners])
        f.material_index, f.smooth = material, run[0].smooth
        for loop, (_, st) in zip(f.loops, corners):
            loop[uv].uv = st
    bmesh.ops.delete(bm, geom=run, context='FACES')


def _relay_vents(objs) -> None:
    """The cowls' vents laid again as the grille, in the grille's own material."""
    me = objs["Decals_DarkPortsBoltsVents"].data
    grille = next(m for m in objs[GRILLE_HOST].data.materials if m and m.name == GRILLE_MATERIAL)
    if grille not in list(me.materials):
        me.materials.append(grille)
    material = list(me.materials).index(grille)
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.normal_update()
    uv = bm.loops.layers.uv.active
    for run in _pieces([f for f in bm.faces if _in_box(f, uv, SLATTED_VENT)]):
        _relay_vent_run(bm, uv, run, material)
    bm.to_mesh(me)
    bm.free()


def _square_texels(objs) -> None:
    """The SQUARE_TEXELS pieces brought to their own proportions. Corners two faces share move once."""
    for name, box, how in SQUARE_TEXELS:
        bm = bmesh.new()
        bm.from_mesh(objs[name].data)
        uv = bm.loops.layers.uv.active
        faces = [f for f in bm.faces if _in_box(f, uv, box)]
        moved = {}
        if how == "narrow":
            for piece in _pieces(faces):
                moved.update(_narrowed(piece, uv))
        else:
            for f in faces:
                moved.update(_squared(f, uv, box, how))
        for v, co in moved.items():
            v.co = co
        bm.to_mesh(objs[name].data)
        bm.free()


def _match_bolts(objs, world) -> None:
    """The Artemis's bolt heads grown to BOLT and slid clear of the lines beside them (BOLT_CLEAR)."""
    others = _other_decals(objs, world)
    need = BOLT / 2 + BOLT_CLEAR
    for n in BOLT_DECALS:
        mw, inv = world[n], world[n].inverted()
        bm = bmesh.new()
        bm.from_mesh(objs[n].data)
        uv = bm.loops.layers.uv.active
        for f in (f for f in bm.faces if _is_bolt(f, uv)):
            pts = [mw @ v.co for v in f.verts]
            centre = sum(pts, Vector()) / len(pts)
            nrm = (pts[1] - pts[0]).cross(pts[2] - pts[0]).normalized()
            grow = BOLT / (pts[1] - pts[0]).length
            near, _, _, gap = others.find_nearest(centre, need)
            shift = Vector()
            if near is not None:
                away = centre - near
                away -= nrm * away.dot(nrm)
                shift = away.normalized() * (need - gap)
            for v, p in zip(f.verts, pts):
                v.co = inv @ (centre + (p - centre) * grow + shift)
        bm.to_mesh(objs[n].data)
        bm.free()


def _hosts(solids) -> tuple[BVHTree, list[str]]:
    """The solid meshes as rendered, in world space, and each face's material."""
    verts, polys, mats = [], [], []
    dg = bpy.context.evaluated_depsgraph_get()
    for o in solids:
        me = o.evaluated_get(dg).to_mesh()
        names = [m.name if m else "" for m in me.materials]
        base = len(verts)
        verts += [o.matrix_world @ v.co for v in me.vertices]
        for poly in me.polygons:
            polys.append(tuple(base + i for i in poly.vertices))
            mats.append(names[poly.material_index] if poly.material_index < len(names) else "")
        o.evaluated_get(dg).to_mesh_clear()
    return BVHTree.FromPolygons(verts, polys), mats


def match_hosts(decals, solids) -> dict[str, int]:
    """Each face of the gun's decals on the variant its host's metal takes (HOST_VARIANTS); the faces switched, per
    object. Run after the buried-face cull."""
    link_vanilla_materials(sorted(set(HOST_VARIANTS.values())))
    hosts, host_mats = _hosts(solids)
    switched = {}
    for ob in (o for o in decals if o.name.rsplit("_", 1)[0] in DECALS):
        me, mw = ob.data, ob.matrix_world
        names = [m.name if m else "" for m in me.materials]
        count = 0
        for poly in me.polygons:
            nrm = (mw.to_3x3() @ poly.normal).normalized()
            _, _, k, _ = hosts.ray_cast(mw @ poly.center + nrm * HOST_REACH, -nrm, 2 * HOST_REACH)
            own = names[poly.material_index] if poly.material_index < len(names) else ""
            variant = HOST_VARIANTS.get((own, host_mats[k])) if k is not None else None
            if variant is None:
                continue
            if variant not in names:
                me.materials.append(bpy.data.materials[variant])
                names.append(variant)
            poly.material_index = names.index(variant)
            count += 1
        switched[ob.name] = count
    return switched


Corner = tuple[Vector, Vector]      # a line face's corner: its point and its uv


def _lines(bm, uv, mw: Matrix) -> list[_Line]:
    """The straight runs of the Atlas4 line piece in bm."""
    out = []
    for f in bm.faces:
        corners = [(mw @ loop.vert.co, loop[uv].uv.copy()) for loop in f.loops]
        if len(corners) != 4 or any(min(abs(st.y - v) for v in SEAM_V + KEEN_V) > 0.004 for _, st in corners):
            continue
        us = sorted({round(st.x, 5) for _, st in corners})
        ends = [sorted((c for c in corners if round(c[1].x, 5) == u), key=lambda c: c[1].y) for u in us]
        if len(ends) != 2 or any(len(end) != 2 for end in ends):
            continue
        pts = [p for p, _ in corners]
        newell = sum((p.cross(q) for p, q in zip(pts, pts[1:] + pts[:1])), Vector())
        out.append(_Line(f, ends, newell.normalized()))
    return out


def _meeting_ends(lines: list[_Line]) -> list[tuple[_Line, int, _Line, int]]:
    """Each place where the ends of exactly two lines meet."""
    nodes: dict[tuple[int, ...], list[tuple[_Line, int]]] = defaultdict(list)
    for line in lines:
        for end in (0, 1):
            nodes[tuple(round(v / NODE) for v in line.centre(end))].append((line, end))
    return [(a, ea, b, eb) for (a, ea), (b, eb) in (ends for ends in nodes.values() if len(ends) == 2)]


def _mitre(nrm: Vector, d_in: Vector, d_out: Vector, width: float) -> Vector:
    """From a line's centre to its left edge where it turns from d_in to d_out."""
    left = nrm.cross(d_in)
    bisector = (left + nrm.cross(d_out)).normalized()
    return bisector * (width / 2 / bisector.dot(left))


def _cut_corner(a: _Line, ea: int, b: _Line, eb: int) -> list[Corner] | None:
    """Cut off the corner where a's end ea meets b's end eb, if it turns SHARP_TURN or more and the two lie in one
    plane; returns the chamfer's corners."""
    p = (a.centre(ea) + b.centre(eb)) / 2
    back, on = a.centre(1 - ea) - p, b.centre(1 - eb) - p
    if math.degrees(math.pi - back.angle(on)) < SHARP_TURN or a.nrm.dot(b.nrm) < 0.99:
        return None
    reach = min(corner_cut(a.width(ea, back.normalized())), CHAMFER_SHARE * back.length,
                CHAMFER_SHARE * on.length)
    pa, pb = p + back.normalized() * reach, p + on.normalized() * reach
    d_in, d_cut, d_out = -back.normalized(), (pb - pa).normalized(), on.normalized()
    side_a = _mitre(a.nrm, d_in, d_cut, a.width(ea, d_in))
    side_b = _mitre(a.nrm, d_cut, d_out, b.width(eb, d_out))
    u_far = a.ends[1 - ea][0][1].x
    a.move_end(ea, pa, side_a, reach / back.length)
    b.move_end(eb, pb, side_b, reach / on.length)
    u_a = a.ends[ea][0][1].x
    u_b = u_a + (u_a - u_far) * (pb - pa).length / (back.length - reach)
    out = []
    for p_a, st in a.ends[ea]:
        p_b = pb + side_b * (1.0 if (p_a - pa).dot(side_a) > 0 else -1.0)
        out.append((p_a, st))
        out.append((p_b, Vector((u_b, st.y))))
    return [out[0], out[1], out[3], out[2]]


def _add_face(bm, uv, inv: Matrix, corners: list[Corner], nrm: Vector, like) -> None:
    """A new face like an old one on corners (Artemis coordinates), wound to face nrm."""
    pts = [p for p, _ in corners]
    if sum((p.cross(q) for p, q in zip(pts, pts[1:] + pts[:1])), Vector()).dot(nrm) < 0:
        corners = corners[::-1]
    f = bm.faces.new([bm.verts.new(inv @ p) for p, _ in corners])
    f.material_index, f.smooth = like.material_index, like.smooth
    for loop, (_, st) in zip(f.loops, corners):
        loop[uv].uv = st


def _drum_angle(p: Vector) -> float:
    """Degrees round the drum's axis from the front, on either half."""
    return math.degrees(math.atan2(abs(p.x), DRUM_AXIS_Y - p.y))


def _on_drum_side(pts: list[Vector]) -> bool:
    return all(abs(math.hypot(p.x, p.y - DRUM_AXIS_Y) - DRUM_SIDE_R) < DRUM_ON for p in pts)


def _frame_moved(p: Vector, within) -> Vector:
    """p moved with each frame line it is within of: up or down with a row, round the axis with an upright. within
    takes how far inside the frame p is from a line (negative outside it)."""
    z, deg = p.z, _drum_angle(p)
    for (old, new), inward in zip(DRUM_ROWS, (-1.0, 1.0)):
        if within((p.z - old) * inward):
            z += new - old
    for (old, new), inward in zip(DRUM_UPRIGHTS, (1.0, -1.0)):
        if within(math.radians(deg - old) * DRUM_SIDE_R * inward):
            deg += new - old
    r, a = math.hypot(p.x, p.y - DRUM_AXIS_Y), math.radians(deg)
    return Vector((math.copysign(r * math.sin(a), p.x), DRUM_AXIS_Y - r * math.cos(a), z))


def _inside_frame(p: Vector) -> bool:
    (top, _), (bottom, _) = DRUM_ROWS
    (front, _), (rear, _) = DRUM_UPRIGHTS
    return bottom < p.z < top and front < _drum_angle(p) < rear


def _tangent_facet(f: bmesh.types.BMFace, side: int, z_lo: float, z_hi: float) -> bool:
    """f is the drum's facet just behind the boom's tangent line on this side, spanning the boom's flat side."""
    ps = [v.co for v in f.verts]
    return (all(side * p.x > DRUM_R - 0.0025 and DRUM_AXIS_Y - 1e-4 < p.y < DRUM_AXIS_Y + DRUM_FACET + 1e-4
                for p in ps) and min(p.z for p in ps) < z_lo and max(p.z for p in ps) > z_hi)


def _split(bm: bmesh.types.BMesh, f: bmesh.types.BMFace, co: Vector, no: Vector) -> list[bmesh.types.BMFace]:
    """f cut by a plane, the cut smooth; its two pieces (its neighbours take the cut's ends as corners)."""
    out = bmesh.ops.bisect_plane(bm, geom=[f, *f.edges, *f.verts], plane_co=co, plane_no=no)
    cut = [e for e in out["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
    for e in cut:
        e.smooth = True
    return unique(g for e in cut for g in e.link_faces)


def _sink_drum_under_booms(objs, world) -> None:
    """On each side the drum's facet under the boom's flat side (between its bevels) sunk DRUM_SINK in."""
    hw, cw = world["Prongs_Hull"], world["Receiver_Cowls"]
    bevel = objs["Prongs_Hull"].modifiers["Bevel"].width
    zs = [p.z for p in (hw @ v.co for v in objs["Prongs_Hull"].data.vertices)
          if abs(abs(p.x) - DRUM_R) < 1e-4 and abs(p.y - DRUM_AXIS_Y) < 1e-4]
    y1, z_lo, z_hi = DRUM_AXIS_Y + bevel, min(zs) + bevel, max(zs) - bevel
    me = objs["Receiver_Cowls"].data
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.transform(cw)
    weight = bm.edges.layers.float.get("bevel_weight_edge")
    for side in (1, -1):
        f = next(f for f in bm.faces if _tangent_facet(f, side, z_lo, z_hi))
        f = next(g for g in _split(bm, f, Vector((0, y1, 0)), Vector((0, 1, 0))) if g.calc_center_median().y > y1)
        f = next(g for g in _split(bm, f, Vector((0, 0, z_lo)), Vector((0, 0, 1))) if g.calc_center_median().z > z_lo)
        f = next(g for g in _split(bm, f, Vector((0, 0, z_hi)), Vector((0, 0, 1))) if g.calc_center_median().z < z_hi)
        rim = bmesh.ops.inset_individual(bm, faces=[f], thickness=DRUM_SINK_RIM, depth=-DRUM_SINK,
                                         use_even_offset=True)["faces"]
        inner = {f, *rim}
        for e in unique(e for g in rim for e in g.edges):
            e.smooth = all(g in inner for g in e.link_faces)
            if weight:
                e[weight] = 0.0
        print("drum facet sunk under the boom's side %+d: %.1f mm in, x %.4f" % (side, DRUM_SINK * 1000,
                                                                               f.calc_center_median().x))
    bm.transform(cw.inverted())
    bm.to_mesh(me)
    bm.free()


def _widen_drum_frame(objs, world) -> None:
    """The drum's frame lines moved out to DRUM_ROWS and DRUM_UPRIGHTS, each corner on a line with it, and the bolt
    heads within DRUM_BOLT_IN inside a line moved whole with it."""
    for n, is_line in (("Decals_DrumSeams", True), ("Decals_DrumPanelsAndBolts", False)):
        mw, inv = world[n], world[n].inverted()
        bm = bmesh.new()
        bm.from_mesh(objs[n].data)
        for f in bm.faces:
            pts = [mw @ v.co for v in f.verts]
            if not _on_drum_side(pts):
                continue
            if is_line:
                for v, p in zip(f.verts, pts):
                    v.co = inv @ _frame_moved(p, lambda d: abs(d) <= DRUM_LINE)
                continue
            centre = sum(pts, Vector()) / len(pts)
            if _inside_frame(centre):
                shift = _frame_moved(centre, lambda d: 0.0 < d <= DRUM_BOLT_IN) - centre
                turn = Matrix.Rotation(math.radians(_drum_angle(centre + shift) - _drum_angle(centre)) *
                                       math.copysign(1.0, centre.x), 3, 'Z')    # the left half turns anticlockwise
                for v, p in zip(f.verts, pts):                                  # seen from above as its angle grows
                    v.co = inv @ (centre + shift + turn @ (p - centre))
        bm.to_mesh(objs[n].data)
        bm.free()


def _on_band(f, uv, band: tuple[float, float]) -> bool:
    return all(band[0] - 0.004 < loop[uv].uv.y < band[1] + 0.004 for loop in f.loops)


def _widen(f, uv, factor: float) -> bool:
    """A line face scaled factor times across: a run about the middle of each end (its two corners at one u, which
    keeps a mitred end on its mitre), any other piece (a tip's halves) about the line's middle in its texture."""
    ends: dict[float, list] = defaultdict(list)
    for loop in f.loops:
        ends[round(loop[uv].uv.x, 5)].append(loop.vert)
    if len(ends) == 2 and all(len(vs) == 2 for vs in ends.values()):
        for a, b in ends.values():
            mid = (a.co + b.co) / 2
            a.co, b.co = mid + (a.co - mid) * factor, mid + (b.co - mid) * factor
        return True
    axes = _texel_axes(f, uv)
    if axes is None:
        return False
    moves = [axes[1] * (loop[uv].uv.y - sum(SEAM_V) / 2) * (factor - 1) for loop in f.loops]
    for loop, move in zip(f.loops, moves):
        loop.vert.co += move
    return True


def _keen_lines(objs) -> None:
    """The Artemis's painted lines redrawn as the Anubis's paint line, SEAM_W across."""
    seams = bpy.data.materials[SEAMS]
    for n in SEAM_DECALS:
        me = objs[n].data
        names = [m.name.split(".")[0] if m else "" for m in me.materials]
        if ARTEMIS_SEAMS not in names:
            continue
        source = names.index(ARTEMIS_SEAMS)
        if SEAMS == ARTEMIS_SEAMS:
            target = source
        else:
            me.materials.append(seams)
            target = len(me.materials) - 1
        bm = bmesh.new()
        bm.from_mesh(me)
        uv = bm.loops.layers.uv.active
        faces = [f for f in bm.faces if f.material_index == source and _on_band(f, uv, SEAM_V)]
        bmesh.ops.split_edges(bm, edges=unique(e for f in faces for e in f.edges))
        widened = sum(_widen(f, uv, SEAM_W / ARTEMIS_SEAM_W) for f in faces)
        for f in faces:
            for loop in f.loops:
                share = (loop[uv].uv.y - SEAM_V[0]) / (SEAM_V[1] - SEAM_V[0])
                loop[uv].uv.y = KEEN_V[0] + share * (KEEN_V[1] - KEEN_V[0])
            f.material_index = target
        bm.to_mesh(me)
        bm.free()
        print("keen lines on %s: %d faces, %d widened" % (n, len(faces), widened))


def _chamfer_seams(objs, world) -> None:
    """The Artemis panel lines' sharp corners cut off as on the Anubis's own lines."""
    for n in SEAM_DECALS:
        bm = bmesh.new()
        bm.from_mesh(objs[n].data)
        uv = bm.loops.layers.uv.active
        inv = world[n].inverted()
        lines = _lines(bm, uv, world[n])
        cuts = [(_cut_corner(a, ea, b, eb), a) for a, ea, b, eb in _meeting_ends(lines)]
        for corners, line in cuts:
            if corners is not None:
                _add_face(bm, uv, inv, corners, line.nrm, line.face)
        changed = [line for line in lines if line.changed]
        for line in changed:
            _add_face(bm, uv, inv, [line.ends[0][0], line.ends[1][0], line.ends[1][1], line.ends[0][1]], line.nrm,
                      line.face)
        bmesh.ops.delete(bm, geom=[line.face for line in changed], context='FACES')
        bm.to_mesh(objs[n].data)
        bm.free()


def _second_port(objs: dict, col, move: Matrix, world: dict) -> None:
    """The bottom port and its detector copied under the block's centre cell (PORT_YS), as detector_conveyor_2
    outlining its own frame: one bad name in a detector's highlight list takes its whole outline off (se-dev-blender,
    interaction-highlights build steps)."""
    port, detector = objs[BASE[0]], objs[BASE[1]]
    copies = []
    for src, name in ((port, PORTS[1]), (detector, "detector_conveyor_2")):
        o = src.copy()
        if src.data is not None:
            o.data = src.data.copy()
        col.objects.link(o)
        o.name = name
        o.parent = src.parent
        o.matrix_parent_inverse = src.matrix_parent_inverse.copy()
        o.matrix_world = move @ world[src.name]
        copies.append(o)
    port2, detector2 = copies
    detector2["highlight"] = port2.name
    if hasattr(detector2, "seut"):
        detector2.seut.highlight_objects.clear()
        detector2.seut.highlight_objects.add().obj = port2


def import_gun(col, base_root, az_root, el_root):
    names = ELEV + AZ + BASE + DECALS + [ROOT]
    with bpy.data.libraries.load(ARTEMIS_BLEND, link=False) as (src, dst):
        dst.objects = [n for n in names if n in src.objects]
    objs = {o.name: o for o in dst.objects if o is not None}
    for o in objs.values():
        col.objects.link(o)
    bpy.context.view_layer.update()
    world = {n: o.matrix_world.copy() for n, o in objs.items()}

    # Saddle post, channel floor and pedestal decals go first, in Artemis coordinates.
    _keep_faces(objs["Receiver_Core"], lambda c: not _in_saddle(c) and not _in_channel_floor(c))
    _keep_faces(objs["Receiver_ArmorTrim"], lambda c: not _in_saddle(c))
    for n in DECALS:
        _keep_faces(objs[n], lambda c: c.z > PEDESTAL_Z and not _in_saddle(c))
    _widen_drum_frame(objs, world)
    _sink_drum_under_booms(objs, world)
    _keen_lines(objs)
    _chamfer_seams(objs, world)
    _square_texels(objs)
    _relay_vents(objs)
    _match_bolts(objs, world)
    for n, wide_only in SOFT_FOLD_PARTS.items():
        print("soft folds made sharp on %s: %d" % (n, _harden_soft_folds(objs[n], wide_only)))
    for n in ELEV + AZ + BASE:
        o = objs.get(n)
        if o is not None and o.type == 'MESH' and n not in SOFT_FOLD_PARTS and "_section_" not in n:
            _keen_shading(o)
    _rescale_port_yellow(objs["ConveyorPort_Bottom_section_1"])

    lift_gun = Matrix.Translation((0, 0, Z_BORE))
    lift_port = Matrix.Translation((0, 0, Z_BOTTOM - (-1.25)))

    def place(o, parent, lift, mw=None):
        o.parent = parent
        o.matrix_parent_inverse = parent.matrix_world.inverted()
        o.matrix_world = lift @ (mw if mw is not None else world[o.name])

    for n in ELEV:
        place(objs[n], el_root, lift_gun)
    for n in AZ:
        place(objs[n], az_root, lift_gun)
    for n in BASE:
        place(objs[n], base_root, lift_port)
    _second_port(objs, col, Matrix.Translation((0.0, PORT_YS[1] - PORT_YS[0], 0.0)) @ lift_port, world)

    # Split each decal object between the azimuth (outside the channel) and elevation (inside it) parts.
    def in_gun(c):
        return abs(c.x) < CHANNEL_X and c.z > CHANNEL_FLOOR_Z
    for n in DECALS:
        o = objs[n]
        el = o.copy()
        el.data = o.data.copy()
        col.objects.link(el)
        el.name = n + "_El"
        o.name = n + "_Az"
        if _keep_faces(el, in_gun):
            place(el, el_root, lift_gun, world[n])
        else:
            bpy.data.objects.remove(el)
        _keep_faces(o, lambda c: not in_gun(c))
        place(o, az_root, lift_gun, world[n])

    bpy.data.objects.remove(objs[ROOT])
    return objs
