"""Shared dimensions and bmesh helpers for the Anubis railgun turret (GVK_AnubisTurret).

Block: large grid 3 x 2 x 5 cells (7.50 W x 5.00 H x 12.50 L m), origin at the block centre.
Blender axes as in the Osiris: -Y = front (muzzle), +X = the gun's left, -X = the gun's right, Z up.
The Osiris gun keeps its own X/Y coordinates (drum centre Y = +2.50 becomes the azimuth axis) and is
lifted by Z_BORE so the turret's base plate sits on the block's bottom face (z = -2.50).
"""
import math
import os
import bpy
import bmesh
from mathutils import Matrix, Vector

MATERIALS_BLEND = r"C:\SE_Assets\Materials\Materials.blend"
REF_DIR = os.path.join(os.path.expanduser("~"), "source", "reference", "GVK_Weapons")
SOURCE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OSIRIS_BLEND = os.path.join(SOURCE_DIR, "OsirisRailgun", "OsirisRailgun_before_freeze.blend")
BLEND_PATH = os.environ.get("ANUBIS_BLEND", os.path.join(REF_DIR, "anubis-turret", "AnubisTurret.blend"))
SUBTYPE_ID = "GVK_AnubisTurret"

# ---- Block and turret stack (metres) -------------------------------------------------------------
Z_BOTTOM = -2.50            # block bottom face = base plate underside (mount face)
AXIS_Y = 2.50               # azimuth axis and trunnion axis Y (the Osiris drum centre)
PORT_YS = (AXIS_Y, 0.0)     # the bottom conveyor ports: under the axis, and under the block's centre cell, where the
                            # Aryx turret's lay (h93, the owner: "This will allow the gun to be backwards compatible
                            # with old Apollo install swaps")
PORTS = ("ConveyorPort_Bottom_section_1", "ConveyorPort_Bottom_section_2")
# The footplate and the cone's foot are this much wider, in plan about the turning axis, than as drawn (env
# ANUBIS_FOOTPRINT; 1.0 builds h88's): the owner, of look test E, "I like this larger base version, all of the seams
# and decals and stuff need to be re-adjusted accordingly" (h89). Heights and the cone's top stay; so do every
# line's, bolt's and decal's size, and every inset measured from an edge.
FOOTPRINT = float(os.environ.get("ANUBIS_FOOTPRINT", "1.2"))
BASE_TOP = -2.02            # base plate top: a 0.48 m plate, 20% thicker than the base-only sheet's 0.40 m, and the
                            # cone on it that much shorter, so the turret keeps its height (the owner, 2026-12-12)
PED_TOP = -1.02             # pedestal top (1.08 m octagonal frustum; base-only sheet 0.99 to 1.05)
GEAR_BOTTOM = -0.98         # pedestal top lip, 0.04 m
GEAR_TOP = -0.79            # fixed toothed bull gear on the pedestal (0.19 m)
# The one setting that picks the design (env ANUBIS_VERSION):
#   A  fixed eight-sided pedestal with the toothed ring on top; the gun stands RISER higher on a turning collar
#      (dropped by the owner on 2026-12-12; kept only as a setting)
#   B  round cone pedestal that turns with the gun, the toothed ring under it on the footplate; gun at its low height
#   C  fixed eight-sided pedestal stretched front to back, gun at its low height; above 27 degrees up the gun's rear
#      end goes into the fixed ring and pedestal, which the owner accepts
VERSION = os.environ.get("ANUBIS_VERSION", "B")
# How far the gun is raised (env ANUBIS_RISER). At 45 degrees up the breech's rear cap needs 0.656 to stay out of
# the pedestal (any variant) and the race under the collar, and 0.728 to stay off the ring's rim as well. 0.66 leaves
# the cap dipping up to 0.07 into the ring's top band under itself above 43 degrees; 0.75 clears everything.
RISER = float(os.environ.get("ANUBIS_RISER", "0.66" if VERSION == "A" else "0.0"))
# The pedestal foot variant (env ANUBIS_PEDESTAL), a key of build_base.PEDESTALS
PEDESTAL = os.environ.get("ANUBIS_PEDESTAL", "long410" if VERSION == "C" else "sheet")
# The gun for the Osiris (env ANUBIS_OSIRIS_GUN=1, hub GVK-Settings#883; tools/osiris_from_anubis.py): no radome,
# so no lines are cut under its mount, and no buried-face cull or cap drop, as the Osiris culls its own assembly.
OSIRIS_GUN = os.environ.get("ANUBIS_OSIRIS_GUN") == "1"
ROTOR_BOTTOM = -0.76        # bearing race gap, 0.03 m
ROTOR_TOP = -0.63 + RISER   # rotating plate under the drum = the Osiris drum bottom (1.87 m above the mount face)
TURNING_PLATE_H = 0.13      # the dark plate under the drum; in A the collar and in B the cone carry it
# The cone's foot 6 cm further out, its top unchanged (the owner: "I want the outer radius of the bottom of the cone
# pedestal to reach out a littler further (maintain proportions still)", then of 6, 12 and 18 cm: "+6 cm", h90)
CONE_FOOT_OUT = float(os.environ.get("ANUBIS_CONE_FOOT", "0.06"))
CONE_BOTTOM_R = 1.74 * FOOTPRINT + CONE_FOOT_OUT    # the cone's foot
FOOT_CHANNEL_R = CONE_BOTTOM_R      # version B: how far the cone reaches over the deck (build_base.footprint). A round
                            # channel was sunk into the footplate here, a 4 cm dark rim round the cone's foot, until
                            # the owner drew the dark ring as an eight-sided panel on the deck
                            # (build_plate.RING_INSET) and had it sunk (build_plate.SUNK), which took its place
CONE_BOTTOM = BASE_TOP + 0.09
FOOT_RING_R = CONE_BOTTOM_R - 0.08      # the toothed ring: a thin band tucked under the cone's overhanging foot
FOOT_RING_SINK = 0.01       # the ring's top this far up inside the cone's foot band, past its 8 mm bevel: a 1 cm gap
                            # between them showed (the owner: "the azimuth gear underneath has a visible air gap
                            # above it and the underside of the cone pedestal", h90)
FOOT_TEETH_CLEAR = 0.018    # the teeth band's top under the cone's foot, as with the gap
MAX_ELEVATION = 45.0        # degrees up; the breech pit is cut for this
ART_DRUM_BOTTOM = -1.06     # Osiris drum bottom relative to its bore
Z_BORE = ROTOR_TOP - ART_DRUM_BOTTOM   # = 0.43: gun bore and trunnion height
PIVOT = (0.0, AXIS_Y, Z_BORE)


def wide(x: float, y: float) -> tuple[float, float]:
    """A point drawn at the old footprint, where FOOTPRINT puts it."""
    return x * FOOTPRINT, AXIS_Y + (y - AXIS_Y) * FOOTPRINT


def link_vanilla_materials(names):
    missing = [n for n in names if bpy.data.materials.get(n) is None]
    if missing:
        with bpy.data.libraries.load(MATERIALS_BLEND, link=True) as (src, dst):
            dst.materials = [n for n in missing if n in set(src.materials)]


KEEN_SMOOTH = 35.0      # edges under this shade smooth: Keen's models shade about 93% of them so (keen_check; the
                        # owner's pick for every part but the barrel blades and armour trim, 2026-12-13)


def apply_box_uv(bm, scale=0.40, origin=0.13):
    uv = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for lp in f.loops:
            c = lp.vert.co
            if az >= ax and az >= ay:
                lp[uv].uv = (c.x * scale + origin, c.y * scale + origin)
            elif ax >= ay:
                lp[uv].uv = (c.y * scale + origin, c.z * scale + origin)
            else:
                lp[uv].uv = (c.x * scale + origin, c.z * scale + origin)


def mark_unbevelled_sharp(me, smooth_deg: float, bevel_angle: float) -> None:
    """Mark sharp only the folds past smooth_deg that the bevel leaves alone (under bevel_angle). A bevel copies its
    edge's sharp mark onto the edges it makes, which shaded the rounds faceted and the chamfers' shallow edges hard;
    add_smooth_by_angle marks those by their own angle instead."""
    bm = bmesh.new()
    bm.from_mesh(me)
    low, high = math.radians(smooth_deg), math.radians(bevel_angle)
    for edge in bm.edges:
        edge.smooth = not (edge.is_manifold and low < edge.calc_face_angle(0.0) < high)
    bm.to_mesh(me)
    bm.free()


def add_smooth_by_angle(ob) -> None:
    """Blender's Smooth by Angle modifier at KEEN_SMOOTH, last in the stack so far: it marks every fold past the
    angle hard on the finished mesh, bevels and booleans included, and keeps the edges already marked."""
    with bpy.context.temp_override(object=ob, active_object=ob, selected_objects=[ob], selected_editable_objects=[ob]):
        bpy.ops.object.shade_auto_smooth(use_auto_smooth=True, angle=math.radians(KEEN_SMOOTH))
    [m for m in ob.modifiers if m.type == 'NODES'][-1].use_pin_to_last = False


def finalize(bm, name, col, mats, parent=None, bevel=0.0, smooth_deg=KEEN_SMOOTH, mat_index_fn=None, recalc=False,
             bevel_segments=1, bevel_angle=32.0):
    """bmesh -> object with vanilla materials, box UVs, optional angle bevel, smooth-by-angle + weighted normals.
    mats: one material name or a list; mat_index_fn(face) picks the slot per face. The builders set the winding
    (loft_loops, add_prism, add_box, add_cyl); recalc_face_normals is off by default because it turned a wide
    15 mm slab and parts moved with bm.transform inside out. tools/check_winding.py checks the result."""
    if recalc:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.normal_update()
    if mat_index_fn:
        for f in bm.faces:
            f.material_index = mat_index_fn(f)
    apply_box_uv(bm)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    for m in ([mats] if isinstance(mats, str) else mats):
        me.materials.append(bpy.data.materials.get(m))
    if parent is not None:
        ob.parent = parent
        ob.matrix_parent_inverse = parent.matrix_world.inverted()
    for p in me.polygons:
        p.use_smooth = True
    if bevel > 0:
        b = ob.modifiers.new("Bevel", 'BEVEL')
        b.width, b.segments, b.limit_method = bevel, bevel_segments, 'ANGLE'
        b.angle_limit = math.radians(bevel_angle)
        mark_unbevelled_sharp(me, smooth_deg, bevel_angle)
        add_smooth_by_angle(ob)
    else:
        me.set_sharp_from_angle(angle=math.radians(smooth_deg))
    wn = ob.modifiers.new("WeightedNormal", 'WEIGHTED_NORMAL')
    wn.keep_sharp = True
    return ob


def add_box(bm, sx, sy, sz, center=(0, 0, 0), rot=(0, 0, 0)):
    m = (Matrix.Translation(center) @ Matrix.Rotation(rot[2], 4, 'Z') @ Matrix.Rotation(rot[1], 4, 'Y')
         @ Matrix.Rotation(rot[0], 4, 'X') @ Matrix.Diagonal((sx, sy, sz, 1.0)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=m)


def add_cyl(bm, r1, r2, depth, center=(0, 0, 0), axis='Z', segs=24, rot_z=0.0):
    """Cone/cylinder; r1 at the -axis end, r2 at the +axis end."""
    rot = {'Z': Matrix.Identity(4), 'Y': Matrix.Rotation(math.radians(-90), 4, 'X'),
           'X': Matrix.Rotation(math.radians(90), 4, 'Y')}[axis]
    m = Matrix.Translation(center) @ rot @ Matrix.Rotation(rot_z, 4, 'Z')
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2,
                          depth=depth, matrix=m)


def loft_loops(bm, loops, cap_bottom=True, cap_top=True):
    """Join vertex rings (lists of 3D points, same count, same winding) with quads; cap the ends."""
    rings = [[bm.verts.new(p) for p in lp] for lp in loops]
    n = len(loops[0])
    faces = []
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            faces.append(bm.faces.new((a[i], a[j], b[j], b[i])))
    if cap_bottom:
        faces.append(bm.faces.new(list(reversed(rings[0]))))
    if cap_top:
        faces.append(bm.faces.new(rings[-1]))
    if cap_bottom and cap_top and _signed_volume(faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=faces)
    return rings


def _signed_volume(faces):
    total = 0.0
    for f in faces:
        v = [lp.vert.co for lp in f.loops]
        for i in range(1, len(v) - 1):
            total += v[0].dot(v[i].cross(v[i + 1]))
    return total


def unique(items) -> list:
    """Each item once, in first-seen order. A set of BMesh elements iterates in memory order, which changes from run
    to run, and bmesh ops given one (dissolve_limit, remove_doubles) then build a different mesh each run."""
    return list(dict.fromkeys(items))


def offset_poly(pts, d):
    """Miter-offset a counter-clockwise 2D polygon inward by d (negative d = outward)."""
    n = len(pts)
    out = []
    for i in range(n):
        p0, p1, p2 = Vector(pts[i - 1]), Vector(pts[i]), Vector(pts[(i + 1) % n])
        e0 = (p1 - p0).normalized()
        e1 = (p2 - p1).normalized()
        n0 = Vector((-e0.y, e0.x))
        n1 = Vector((-e1.y, e1.x))
        bis = (n0 + n1).normalized()
        out.append(tuple(p1 + bis * (d / max(bis.dot(n0), 0.2))))
    return out


def octagon(apothem, half_flat, z, half_flat_y=None):
    """Octagon with flats facing +-X (half-width half_flat) and +-Y (half_flat_y, default the same), centred on
    the azimuth axis, counter-clockwise."""
    a, h = apothem, half_flat
    w = half_flat if half_flat_y is None else half_flat_y
    pts = [(a, -h), (a, h), (w, a), (-w, a), (-a, h), (-a, -h), (-w, -a), (w, -a)]
    return [(x, y + AXIS_Y, z) for x, y in pts]


def strip(bm, p, q, nrm, w=0.025, h=0.003, lift=0.0005):
    """Closed thin bar from p to q lying on a surface with normal nrm (a raised panel seam or trim line)."""
    p, q, nrm = Vector(p), Vector(q), Vector(nrm).normalized()
    d = (q - p)
    side = d.cross(nrm).normalized() * (w / 2)
    ext = d.normalized() * (w / 2)
    p, q = p - ext, q + ext
    add_prism(bm, [p - side, q - side, q + side, p + side], nrm, h, lift)


def face_point(c00, c10, c01, c11, s, t):
    """Bilinear point on a quad face given by its corners (s along the bottom edge, t up the face)."""
    a = Vector(c00).lerp(Vector(c10), s)
    b = Vector(c01).lerp(Vector(c11), s)
    return a.lerp(b, t)


def panel_outline(bm, c00, c10, c01, c11, ms, mt, ch, w=0.025, h=0.003, mt_top=None):
    """Chamfered panel seam outline inside a quad face (margins in face fractions)."""
    mt2 = mt if mt_top is None else mt_top
    st = [(ms + ch, mt), (1 - ms - ch, mt), (1 - ms, mt + ch), (1 - ms, 1 - mt2 - ch), (1 - ms - ch, 1 - mt2),
          (ms + ch, 1 - mt2), (ms, 1 - mt2 - ch), (ms, mt + ch)]
    pts = [face_point(c00, c10, c01, c11, s, t) for s, t in st]
    nrm = (Vector(c10) - Vector(c00)).cross(Vector(c01) - Vector(c00)).normalized()
    for i in range(len(pts)):
        strip(bm, pts[i], pts[(i + 1) % len(pts)], nrm, w, h)


def add_prism(bm, pts, nrm, h, lift=0.0):
    """Closed slab: the polygon pts (3D, on a surface with normal nrm) raised from lift to lift + h."""
    nrm = Vector(nrm).normalized()
    lo = [Vector(p) + nrm * lift for p in ccw_about(pts, nrm)]
    hi = [p + nrm * h for p in lo]
    loft_loops(bm, [lo, hi])


def ccw_about(pts, nrm):
    """pts ordered counter-clockwise seen from nrm (by the polygon's Newell normal)."""
    pts = [Vector(p) for p in pts]
    newell = Vector((0, 0, 0))
    for a, b in zip(pts, pts[1:] + pts[:1]):
        newell += a.cross(b)
    return pts if newell.dot(nrm) >= 0 else list(reversed(pts))


def add_bolt(bm, p, nrm, r=0.02, h=0.012, segs=6):
    """Bolt head standing on a surface point p along nrm."""
    nrm = Vector(nrm).normalized()
    m = Matrix.Translation(Vector(p) + nrm * (h / 2)) @ nrm.to_track_quat('Z', 'Y').to_matrix().to_4x4()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r, radius2=r, depth=h,
                          matrix=m)


def offset_in_plane(pts, nrm, d):
    """offset_poly for a planar 3D polygon that is counter-clockwise seen from nrm."""
    pts = [Vector(p) for p in pts]
    u = (pts[1] - pts[0]).normalized()
    v = Vector(nrm).normalized().cross(u)
    flat = [((p - pts[0]).dot(u), (p - pts[0]).dot(v)) for p in pts]
    return [pts[0] + u * x + v * y for x, y in offset_poly(flat, d)]


class Face:
    """A planar quad (bottom edge c00-c10, top edge c01-c11) addressed by (s, t) fractions."""

    def __init__(self, c00, c10, c01, c11):
        self.corners = [Vector(c) for c in (c00, c10, c01, c11)]
        self.nrm = (self.corners[1] - self.corners[0]).cross(self.corners[2] - self.corners[0]).normalized()

    def at(self, s, t):
        return face_point(*self.corners, s, t)

    def poly(self, st):
        return [self.at(s, t) for s, t in st]


def add_ring(bm, centre, r_in, r_out, y0, y1, segs=32):
    """Closed annulus about a Y axis through centre (x, z), from y0 (front) to y1."""
    cx, cz = centre

    def ring(y, r):
        return [(cx + r * math.cos(2 * math.pi * i / segs), y, cz + r * math.sin(2 * math.pi * i / segs))
                for i in range(segs)]
    loops = [bm.verts.new(p) for p in ring(y0, r_out)], [bm.verts.new(p) for p in ring(y0, r_in)], \
        [bm.verts.new(p) for p in ring(y1, r_in)], [bm.verts.new(p) for p in ring(y1, r_out)]
    for a, b in zip(loops, loops[1:] + loops[:1]):
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new((a[i], a[j], b[j], b[i]))


def octagon_xy(half_width, half_length, half_flat_side, half_flat_end, z):
    """Octagon about the turning axis: side flats (+-X) half_flat_side long each way, end flats (+-Y)
    half_flat_end wide each way. Counter-clockwise; face i runs from point i to i + 1 (0 = gun's left flat,
    2 = rear flat, 4 = gun's right flat, 6 = front flat)."""
    a, b, s, e = half_width, half_length, half_flat_side, half_flat_end
    pts = [(a, -s), (a, s), (e, b), (-e, b), (-a, s), (-a, -s), (-e, -b), (e, -b)]
    return [(x, y + AXIS_Y, z) for x, y in pts]


def offset_poly_var(pts, insets):
    """Miter-offset a counter-clockwise 2D polygon inward; insets[i] belongs to the edge from pts[i] to pts[i+1]."""
    n = len(pts)
    out = []
    for i in range(n):
        p0, p1, p2 = Vector(pts[i - 1]), Vector(pts[i]), Vector(pts[(i + 1) % n])
        e0, e1 = (p1 - p0).normalized(), (p2 - p1).normalized()
        n0, n1 = Vector((-e0.y, e0.x)), Vector((-e1.y, e1.x))
        d0, d1 = insets[i - 1], insets[i]
        det = n0.x * n1.y - n0.y * n1.x
        if abs(det) < 1e-6:
            out.append(tuple(p1 + n0 * d0))
            continue
        # the point v with v.n0 = d0 and v.n1 = d1
        v = Vector(((d0 * n1.y - d1 * n0.y) / det, (d1 * n0.x - d0 * n1.x) / det))
        out.append(tuple(p1 + v))
    return out


def loft_closed(bm, loops):
    """Join vertex rings with quads, the last ring back to the first (a closed ring-shaped solid)."""
    rings = [[bm.verts.new(p) for p in lp] for lp in loops]
    n = len(loops[0])
    faces = []
    for a, b in zip(rings, rings[1:] + rings[:1]):
        for i in range(n):
            j = (i + 1) % n
            faces.append(bm.faces.new((a[i], a[j], b[j], b[i])))
    if _signed_volume(faces) < 0:
        bmesh.ops.reverse_faces(bm, faces=faces)
    return rings


def circle(r, z, segs, centre=(0.0, AXIS_Y)):
    return [(centre[0] + r * math.cos(2 * math.pi * i / segs), centre[1] + r * math.sin(2 * math.pi * i / segs), z)
            for i in range(segs)]


def add_tube(bm, r_in, r_out, z0, z1, segs=64, centre=(0.0, AXIS_Y)):
    """Closed ring about a vertical axis: inner radius r_in, outer r_out, from z0 up to z1."""
    loft_closed(bm, [circle(r_in, z0, segs, centre), circle(r_out, z0, segs, centre),
                     circle(r_out, z1, segs, centre), circle(r_in, z1, segs, centre)])
