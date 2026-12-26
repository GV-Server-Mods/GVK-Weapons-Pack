"""Stage 4A: Detailed Cell 3 Mount Base, Chamfered Port Surround, Bolted Flange Collar, Gussets & Conduits."""
import math
import os
import sys
import bmesh
from mathutils import Matrix, Vector

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
if THIS_DIR not in sys.path:
    sys.path.insert(0, THIS_DIR)

from common import (
    z_from_h, finalize_obj, add_box, add_cyl_z, add_cyl_y, add_extruded_poly_x,
)


def _add_ring_extrude_z(bm, outer_xy, inner_xy, z0, z1):
    n = len(outer_xy)
    ob = [bm.verts.new((x, y, z0)) for (x, y) in outer_xy]
    ot = [bm.verts.new((x, y, z1)) for (x, y) in outer_xy]
    ib = [bm.verts.new((x, y, z0)) for (x, y) in inner_xy]
    it = [bm.verts.new((x, y, z1)) for (x, y) in inner_xy]
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((ob[i], ob[j], ot[j], ot[i]))
        bm.faces.new((ib[j], ib[i], it[i], it[j]))
        bm.faces.new((ob[j], ob[i], ib[i], ib[j]))
        bm.faces.new((ot[i], ot[j], it[j], it[i]))


def _add_strut(bm, p0, p1, sx, sz):
    v0, v1 = Vector(p0), Vector(p1)
    dv = v1 - v0
    L = dv.length
    if L < 1e-5:
        return
    z_ax = dv / L
    up = Vector((0, 0, 1)) if abs(z_ax.z) < 0.95 else Vector((1, 0, 0))
    x_ax = up.cross(z_ax).normalized()
    y_ax = z_ax.cross(x_ax).normalized()
    rot = Matrix((
        (x_ax.x, y_ax.x, z_ax.x, 0.0),
        (x_ax.y, y_ax.y, z_ax.y, 0.0),
        (x_ax.z, y_ax.z, z_ax.z, 0.0),
        (0.0,    0.0,    0.0,    1.0),
    ))
    m = Matrix.Translation(0.5 * (v0 + v1)) @ rot @ Matrix.Diagonal((sx, sz, L, 1.0))
    bmesh.ops.create_cube(bm, size=1.0, matrix=m)


def _add_pipe(bm, p0, p1, radius, segs=12):
    v0, v1 = Vector(p0), Vector(p1)
    dv = v1 - v0
    L = dv.length
    if L < 1e-5:
        return
    z_ax = dv / L
    up = Vector((0, 0, 1)) if abs(z_ax.z) < 0.95 else Vector((1, 0, 0))
    x_ax = up.cross(z_ax).normalized()
    y_ax = z_ax.cross(x_ax).normalized()
    rot = Matrix((
        (x_ax.x, y_ax.x, z_ax.x, 0.0),
        (x_ax.y, y_ax.y, z_ax.y, 0.0),
        (x_ax.z, y_ax.z, z_ax.z, 0.0),
        (0.0,    0.0,    0.0,    1.0),
    ))
    m = Matrix.Translation(0.5 * (v0 + v1)) @ rot
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=radius, radius2=radius, depth=L, matrix=m)


def _add_revolved_boss_z(bm, cx, cy, rings_hr, segs=24):
    """Build a single watertight manifold revolved cylinder/boss along +Z from (h, radius) rings."""
    vert_rings = []
    for h_val, rad in rings_hr:
        z = z_from_h(h_val)
        ring = []
        for k in range(segs):
            a = 2.0 * math.pi * k / segs
            ring.append(bm.verts.new((cx + rad * math.cos(a), cy + rad * math.sin(a), z)))
        vert_rings.append(ring)
    # Bottom cap (normal -Z -> clockwise looking from +Z)
    bm.faces.new(list(reversed(vert_rings[0])))
    # Side quad strips
    for r_i in range(len(vert_rings) - 1):
        r0, r1 = vert_rings[r_i], vert_rings[r_i + 1]
        for k in range(segs):
            kn = (k + 1) % segs
            bm.faces.new((r0[k], r0[kn], r1[kn], r1[k]))
    # Top cap (normal +Z -> CCW looking from +Z)
    bm.faces.new(vert_rings[-1])


def build_pedestal(col, root, d):
    """Detailed Cell 3 circular base flange with fitted octagonal port surround, bolted clamp lugs,
    dark backing liner over the slimmed port, rear structural gussets, and hydraulic/power conduits."""
    ym = d["y_mount"]

    # 1. Main circular base flange with fitted octagonal cutout around the vanilla 1.361 m bottom port
    # Measured vanilla port bottom rim: half-width = 0.6804, exact chamfer c = 0.1361 -> crisp 12 mm clearance (s=0.694, c=0.139)!
    bm = bmesh.new()
    s, c = 0.694, 0.139
    oct8 = [
        (s - c, -s), (s, -s + c),
        (s, s - c), (s - c, s),
        (-s + c, s), (-s, s - c),
        (-s, -s + c), (-s + c, -s),
    ]
    inner_xy, outer_xy = [], []
    sub = 6
    for i in range(8):
        p0, p1 = Vector(oct8[i]), Vector(oct8[(i + 1) % 8])
        for k in range(sub):
            p = p0.lerp(p1, k / sub)
            inner_xy.append((p.x, ym + p.y))
            ang = math.atan2(p.y, p.x)
            outer_xy.append((d["base_r"] * math.cos(ang), ym + d["base_r"] * math.sin(ang)))
    _add_ring_extrude_z(bm, outer_xy, inner_xy, z_from_h(0.005), z_from_h(0.095))

    # Single clean stepped inner turntable drum above slimmed vanilla port (R=1.04 -> 100% clear inside R=1.079..1.191 hex bolts!)
    add_cyl_z(bm, 1.04, 1.01, 0.155, center=(0.0, ym, z_from_h(0.1725)), segs=40)
    finalize_obj(bm, "Pedestal_Base", col, "PaintedMetal_Darker", "pedestal", parent=root, bevel_width=0.008)

    # 2. Dark chamfered octagonal port surround collar
    bm_trim = bmesh.new()
    # Chamfered octagonal surround ring lining the port cutout wall (h = 0.006..0.24, exact 0.138 chamfer clears yellow port rim!)
    sur_in, sur_out = [], []
    s_in, c_in = 0.688, 0.138
    s_out, c_out = 0.755, 0.155
    o_in = [
        (s_in - c_in, -s_in), (s_in, -s_in + c_in), (s_in, s_in - c_in), (s_in - c_in, s_in),
        (-s_in + c_in, s_in), (-s_in, s_in - c_in), (-s_in, -s_in + c_in), (-s_in + c_in, -s_in),
    ]
    o_out = [
        (s_out - c_out, -s_out), (s_out, -s_out + c_out), (s_out, s_out - c_out), (s_out - c_out, s_out),
        (-s_out + c_out, s_out), (-s_out, s_out - c_out), (-s_out, -s_out + c_out), (-s_out + c_out, -s_out),
    ]
    for p, q in zip(o_in, o_out):
        sur_in.append((p[0], ym + p[1]))
        sur_out.append((q[0], ym + q[1]))
    _add_ring_extrude_z(bm_trim, sur_out, sur_in, z_from_h(0.006), z_from_h(0.24))
    finalize_obj(bm_trim, "Pedestal_TrimAndLugs", col, "PaintedMetal_VeryDark", "pedestal", parent=root, bevel_width=0.004)

    # 3. 12 low 3D HEX bosses in Metal_Dull following se-dev-blender `Bolt decals` spec (16 mm proud, h=0.089..0.111, R=0.056)!
    #    Decals #4 is a flat-top hex (corners on ±U = 0/60/120/180/240/300 deg), matching Blender's 6-seg cone natively at rot_dec_deg!
    bm_bolts = bmesh.new()
    for i in range(12):
        ang = math.radians(i * 30.0 + 15.0)
        lx = 1.135 * math.cos(ang)
        ly = ym + 1.135 * math.sin(ang)
        rot_dec_deg = (i * 47) % 360
        m_hex = (
            Matrix.Translation((lx, ly, z_from_h(0.100)))
            @ Matrix.Rotation(math.radians(rot_dec_deg), 4, 'Z')
        )
        bmesh.ops.create_cone(
            bm_bolts, cap_ends=True, cap_tris=False, segments=6,
            radius1=0.056, radius2=0.056, depth=0.022, matrix=m_hex,
        )
    finalize_obj(bm_bolts, "Pedestal_BaseBolts", col, "Metal_Dull", "pedestal", parent=root, bevel_width=0.0025, smooth_angle_deg=25.0)
