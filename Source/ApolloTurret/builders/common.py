"""Shared dimensions and bmesh helpers for the Apollo railgun turret (GVK_ApolloTurret).

Block: large grid 3 x 2 x 5 cells (7.50 W x 5.00 H x 12.50 L m), origin at the block centre.
Blender axes as in the Artemis: -Y = front (muzzle), +X = the gun's left, -X = the gun's right, Z up.
The Artemis gun keeps its own X/Y coordinates (drum centre Y = +2.50 becomes the azimuth axis) and is
lifted by Z_BORE so the turret's base plate sits on the block's bottom face (z = -2.50).
"""
import math
import os
import bpy
import bmesh
from mathutils import Matrix, Vector

MATERIALS_BLEND = r"C:\SE_Assets\Materials\Materials.blend"
REF_DIR = r"C:\Users\blayl\source\reference\GVK_Weapons"
ARTEMIS_BLEND = os.path.join(REF_DIR, "artemis-railgun", "ArtemisRailgun_before_freeze.blend")
BLEND_PATH = os.path.join(REF_DIR, "apollo-turret", "ApolloTurret.blend")
SUBTYPE_ID = "GVK_ApolloTurret"

# ---- Block and turret stack (metres) -------------------------------------------------------------
Z_BOTTOM = -2.50            # block bottom face = base plate underside (mount face)
AXIS_Y = 2.50               # azimuth axis and trunnion axis Y (the Artemis drum centre)
BASE_TOP = -2.10            # base plate top (0.40 m plate)
PED_TOP = -1.20             # pedestal top (0.90 m octagonal frustum)
GEAR_TOP = -0.99            # fixed toothed bull gear on the pedestal (0.21 m)
RISER = float(os.environ.get("APOLLO_RISER", "0.0"))   # extra turning-collar height (elevation clearance study)
ROTOR_TOP = -0.86 + RISER   # rotating plate under the drum = the Artemis drum bottom
ART_DRUM_BOTTOM = -1.06     # Artemis drum bottom relative to its bore
Z_BORE = ROTOR_TOP - ART_DRUM_BOTTOM   # = 0.20: gun bore and trunnion height
PIVOT = (0.0, AXIS_Y, Z_BORE)


def link_vanilla_materials(names):
    missing = [n for n in names if bpy.data.materials.get(n) is None]
    if missing:
        with bpy.data.libraries.load(MATERIALS_BLEND, link=True) as (src, dst):
            dst.materials = [n for n in missing if n in set(src.materials)]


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


def finalize(bm, name, col, mats, parent=None, bevel=0.0, smooth_deg=30.0, mat_index_fn=None):
    """bmesh -> object with vanilla materials, box UVs, optional angle bevel, smooth-by-angle + weighted normals.
    mats: one material name or a list; mat_index_fn(face) picks the slot per face."""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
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
        b.width, b.segments, b.limit_method = bevel, 1, 'ANGLE'
        b.angle_limit = math.radians(32.0)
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
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[i], a[j], b[j], b[i]))
    if cap_bottom:
        bm.faces.new(list(reversed(rings[0])))
    if cap_top:
        bm.faces.new(rings[-1])
    return rings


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


def octagon(apothem, half_flat, z):
    """Octagon with flats facing +-X and +-Y (flat half-width half_flat), centred on the azimuth axis, CCW."""
    a, h = apothem, half_flat
    pts = [(a, -h), (a, h), (h, a), (-h, a), (-a, h), (-a, -h), (-h, -a), (h, -a)]
    return [(x, y + AXIS_Y, z) for x, y in pts]


def strip(bm, p, q, nrm, w=0.025, h=0.003, lift=0.0005):
    """Closed thin bar from p to q lying on a surface with normal nrm (a raised panel seam or trim line)."""
    p, q, nrm = Vector(p), Vector(q), Vector(nrm).normalized()
    d = (q - p)
    side = d.cross(nrm).normalized() * (w / 2)
    ext = d.normalized() * (w / 2)
    p, q = p - ext, q + ext
    lo = [p - side + nrm * lift, q - side + nrm * lift, q + side + nrm * lift, p + side + nrm * lift]
    hi = [v + nrm * h for v in lo]
    loft_loops(bm, [lo, hi])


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
