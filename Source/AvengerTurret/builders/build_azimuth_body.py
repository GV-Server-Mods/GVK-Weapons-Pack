"""Azimuth body: everything under the radome plate and between the gun mounts.

Sentinel's parts and build style at Avenger scale: vertical welded X side frames crossing at the
trunnion bearings, each carrying a bolted housing round its bearing boss, with vertical posts and a
top chord under the plate, knee ties, cross ties, gussets and angled outrigger braces to the deck;
a TEFC-style direct-drive motor on the trunnion shaft, hung from a box saddle under the radome plate; under
it, two of Sentinel's ammo drums (lathed full circle from Sentinel's profile), one inboard of each X
frame with its ends front and back, fed by a Y splitter from a slip-ring coupling on the deck centre;
an outlet hood on each drum's top and a link chute from it to the pod's feed slot. Each builder clears
only its own prefix.
"""
import math
import bpy
import bmesh
from mathutils import Matrix, Vector
import common as C
import build_decals as D
import frame_lattice as FL

V2 = lambda y, z: Vector((y, z))


# ----------------------------------------------------------------------------- X side frames
def _x_frame_profile(d):
    """Outline and windows of one X side frame in (y, z)."""
    zp, z0, zt = d["z_pivot"], d["z_deck"], d["z_plate_bot"]
    Yf, hw, rh, hs = d["x_foot_y"], 0.5 * d["x_member_w"], d["x_hub_r"], d["x_sill_h"]
    H = V2(0.0, zp)
    Yt = Yf * (zt - zp) / (zp - z0)                     # straight X: upper ends follow the legs
    d_lr = (V2(Yf, z0) - H).normalized()
    d_lf = (V2(-Yf, z0) - H).normalized()
    d_ur = (V2(Yt, zt) - H).normalized()
    d_uf = (V2(-Yt, zt) - H).normalized()
    rot = lambda v: V2(-v.y, v.x)
    tc = math.sqrt(rh * rh - hw * hw)

    def edge(dv, side):
        return H + rot(dv) * (side * hw), dv

    def at_z(e, z):
        p, dv = e
        return p + dv * ((z - p.y) / dv.y)

    def at_y(e, y):
        p, dv = e
        return p + dv * ((y - p.x) / dv.x)

    def at_hub(e):
        p, dv = e
        return p + dv * tc

    def ang(p):
        return math.atan2(p.y - H.y, p.x - H.x)

    def arc(p0, p1, ccw=True, step=math.radians(7.5)):
        a0, a1 = ang(p0), ang(p1)
        if ccw:
            while a1 <= a0:
                a1 += 2.0 * math.pi
        else:
            while a1 >= a0:
                a1 -= 2.0 * math.pi
        n = max(2, int(abs(a1 - a0) / step))
        return [H + V2(math.cos(a0 + (a1 - a0) * k / n), math.sin(a0 + (a1 - a0) * k / n)) * rh for k in range(1, n)]

    lf_o, lr_o, ur_o, uf_o = edge(d_lf, -1), edge(d_lr, 1), edge(d_ur, -1), edge(d_uf, 1)
    ur_i, uf_i = edge(d_ur, 1), edge(d_uf, -1)
    lf_i, lr_i = edge(d_lf, 1), edge(d_lr, -1)

    # Vertical posts from the radome plate down into the outer edge of each lower leg.
    yi, yo = d["x_post_y"]
    pts, sharp = [], []
    def add(p, ch=False):
        if ch:
            sharp.append(len(pts))
        pts.append(tuple(p))
    add(at_z(lf_o, z0), True)                   # front toe
    add(at_z(lr_o, z0), True)                   # rear toe
    add(at_y(lr_o, yo), True)                   # rear post foot
    zf = zt - d["x_top_t"]                      # under the top foot plate (owner, 2026-11-29)
    add(V2(yo, zf))                             # rear post top, square; the top chord runs straight across
    add(V2(-yo, zf))                            # front post top
    add(at_y(lf_o, -yo), True)                  # front post foot
    outer = FL.chamfer_at(pts, set(sharp), 0.045)

    # Crown window: between the upper arms, over the hub, closed by the top chord.
    zw = zf - d["x_post_rail"]
    p0, p1 = at_hub(uf_i), at_hub(ur_i)
    crown = [tuple(p0)] + [tuple(p) for p in arc(p0, p1, ccw=False)] + [tuple(p1), tuple(at_z(ur_i, zw)), tuple(at_z(uf_i, zw))]
    crown = FL.chamfer_at(crown, {len(crown) - 2, len(crown) - 1}, 0.035)

    # Post windows: between each post, the upper and lower arms and the hub, closed under the plate by the chord.
    posts = []
    for lo, uo, s in ((lr_o, ur_o, 1), (lf_o, uf_o, -1)):
        p0, p1 = at_hub(lo), at_hub(uo)
        top = at_z(uo, zw)
        if abs(top.x) < yi - 0.04:              # arm reaches the chord inside the post: window up to the chord
            w = [tuple(top), (s * yi, zw)]
        else:                                   # arm meets the post below the chord: window closes there
            w = [tuple(at_y(uo, s * yi))]
        w += [tuple(at_y(lo, s * yi)), tuple(p0)]
        sharp = set(range(len(w) - 1))
        w += [tuple(p) for p in arc(p0, p1, ccw=(s > 0))] + [tuple(p1)]
        posts.append(FL.chamfer_at(w, sharp, 0.05))

    # Knee tie splits the lower opening: upper window up to the hub boss, lower window down to the sill.
    zs, za, zb = z0 + hs, zp - d["knee_h"][0], zp - d["knee_h"][1]
    q0, q1 = at_hub(lr_i), at_hub(lf_i)
    up = [tuple(at_z(lf_i, za)), tuple(at_z(lr_i, za)), tuple(q0)]
    up += [tuple(p) for p in arc(q0, q1, ccw=False)] + [tuple(q1)]
    upper = FL.chamfer_at(up, {0, 1}, 0.07)
    lower = FL.chamfer([tuple(at_z(lf_i, zs)), tuple(at_z(lr_i, zs)), tuple(at_z(lr_i, zb)), tuple(at_z(lf_i, zb))], 0.07)
    return outer, [upper, lower, crown] + posts


def build_x_frames(col, d):
    for pfx in ("AzB_XFrame", "AzB_DecalFrame"):
        C.clear_collection_objects(col, prefix=pfx)
    outer, holes = _x_frame_profile(d)
    xi, xo, z0 = d["frame_x_in"], d["frame_x_out"], d["z_deck"]
    bm = bmesh.new()
    for sx in (-1, 1):
        x0 = xi if sx > 0 else -xo
        M = FL.plane_matrix((x0, 0.0, 0.0), (0, 1, 0), (0, 0, 1), (1, 0, 0))
        FL.lattice_plate(bm, outer, holes, xo - xi, M, flange_w=0.0)      # plain box members
    # Smoothing at 20 deg: the outline's 21-24 deg folds stay crisp flats (at 30 they shaded as soft rounds).
    C.finalize_obj(bm, "AzB_XFrame", col, "PaintedMetal_Darker", "AvengerAzimuth",
                   bevel_width=0.012, scratched_mat="PaintedMetalScratched_Darker", smooth_angle_deg=20.0)

    # Bolted base flange under each frame, with a bolt row either side.
    fw, ft = d["x_base_w"], d["x_base_t"]
    yb = max(abs(p[0]) for p in outer) + 0.05
    bm = bmesh.new()
    bm_d = bmesh.new()
    uvl = bm_d.loops.layers.uv.verify()
    n_bolt = 9
    for sx in (-1, 1):
        xa, xb = (xi - fw, xo + fw) if sx > 0 else (-xo - fw, -xi + fw)
        FL.lattice_plate(bm, FL.chamfer([(xa, -yb), (xb, -yb), (xb, yb), (xa, yb)], 0.04), [], ft,
                         Matrix.Translation((0.0, 0.0, z0)), flange_w=0.0)
        for xr in (xa + 0.5 * fw, xb - 0.5 * fw):
            for k in range(n_bolt):
                y = -yb + 0.09 + k * (2.0 * yb - 0.18) / (n_bolt - 1)
                D._add_flat_quad(bm_d, uvl, (xr, y, z0 + ft + 0.0015), (1, 0, 0), (0, 1, 0), 0.042, 0.042,
                                 D.UV_A3_RIVET_14, rot_deg=(37.0 * k + 90.0 * (xr > 0)) % 360.0)
    # Foot plate along the top of each frame, under the radome plate, bolted up into it (owner, 2026-11-29).
    tt, zt = d["x_top_t"], d["z_plate_bot"]
    yt = d["x_post_y"][1] + 0.06
    n_top = 7
    for sx in (-1, 1):
        xa, xb = (xi - fw, xo + fw) if sx > 0 else (-xo - fw, -xi + fw)
        FL.lattice_plate(bm, FL.chamfer([(xa, -yt), (xb, -yt), (xb, yt), (xa, yt)], 0.04), [], tt,
                         Matrix.Translation((0.0, 0.0, zt - tt)), flange_w=0.0)
        for xr in (xa + 0.5 * fw, xb - 0.5 * fw):
            for k in range(n_top):
                y = -yt + 0.08 + k * (2.0 * yt - 0.16) / (n_top - 1)
                D._add_flat_quad(bm_d, uvl, (xr, y, zt - tt - 0.0015), (1, 0, 0), (0, -1, 0), 0.042, 0.042,
                                 D.UV_A3_RIVET_14, rot_deg=(53.0 * k + 90.0 * (xr > 0)) % 360.0)
    C.finalize_obj(bm, "AzB_XFrameBase", col, "PaintedMetal_Darker", "AvengerAzimuth",
                   bevel_width=0.008, scratched_mat="PaintedMetalScratched_Darker")
    D._new_decal_obj(bm_d, "AzB_DecalFrameBolts", col, "Atlas3_Darker", "AvengerAzimuth")
    # No slots on the posts and legs: Atlas3 #3's groove was tried there and dropped (owner, 2026-11-29).


# ----------------------------------------------------------------------------- frame bracing
def build_frame_bracing(col, d):
    """Front and rear cross ties between the X frames' vertical posts, and a steep outrigger brace from each
    post at that height out and down to a bolted foot pad on the deck. (The gusset fins under the plate are
    gone: owner, 2026-11-29; the frames bolt up through their top foot plates.)"""
    C.clear_collection_objects(col, prefix="AzB_Brace")
    zp, z0, xo, xi = d["z_pivot"], d["z_deck"], d["frame_x_out"], d["frame_x_in"]
    bm = bmesh.new()
    # Ties and outriggers at one height and angle front and rear, over the ammo drums (owner, 2026-11-28 and
    # 11-29), on the vertical posts so they stand 1.42 m apart (owner markup, 2026-11-29: "further apart").
    h0, h1 = d["tie_h"]
    zc, yc = zp - 0.5 * (h0 + h1), 0.5 * sum(d["x_post_y"])
    xe = xi + 0.012                                     # 12 mm into the posts
    for sy in (-1, 1):
        _box(bm, Vector((0.0, sy * yc, zc)), Vector((1, 0, 0)), Vector((0, 0, 1)), Vector((0, 1, 0)), 2.0 * xe, h1 - h0, 0.12)

    # Outriggers: in line with the cross ties, from inside the post into a bolted foot pad.
    fx, pt = d["brace_foot_x"], 0.035
    bm_d = bmesh.new()
    uvl = bm_d.loops.layers.uv.verify()
    for sx in (-1, 1):
        for sy in (-1, 1):
            y = sy * yc
            C.add_strut(bm, (sx * (xo - 0.06), y, zc), (sx * fx, y, z0 + pt - 0.025), 0.12, 0.10)
            FL.lattice_plate(bm, FL.chamfer([(-0.15, -0.13), (0.15, -0.13), (0.15, 0.13), (-0.15, 0.13)], 0.03), [], pt,
                             Matrix.Translation((sx * fx, y, z0)), flange_w=0.0)
            for bx in (-0.115, 0.115):
                for by in (-0.095, 0.095):
                    D._add_flat_quad(bm_d, uvl, (sx * fx + bx, y + by, z0 + pt + 0.0015), (1, 0, 0), (0, 1, 0), 0.038, 0.038,
                                     D.UV_A3_RIVET_14, rot_deg=(53.0 * (bx > 0) + 31.0 * (by > 0) + 17.0 * (sx + sy)) % 360.0)
    # 5 mm: the legs' 12 mm bevel is clamped to about 5 mm by their short edges (owner, 2026-11-29: match them).
    C.finalize_obj(bm, "AzB_BraceFrame", col, "PaintedMetal_Darker", "AvengerAzimuth",
                   bevel_width=0.005, scratched_mat="PaintedMetalScratched_Darker")
    D._new_decal_obj(bm_d, "AzB_BraceDecalBolts", col, "Atlas3_Darker", "AvengerAzimuth")


# ----------------------------------------------------------------------------- bearing bosses and axle sleeves
def _lathe_ring_x(bm, prof, segs, sx, cz):
    """Closed (x, r) profile revolved round the x axis at height cz, on side sx."""
    rings = [[bm.verts.new((sx * x, r * math.cos(2 * math.pi * i / segs), cz + r * math.sin(2 * math.pi * i / segs)))
              for i in range(segs)] for x, r in prof]
    for a, b in zip(rings, rings[1:] + rings[:1]):
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new((a[i], a[j], b[j], b[i]))


def build_bearings(col, d):
    """Boss through each X frame, held in a bolted housing ring the frame plate runs into, with a
    bearing race at its outer end. The trunnion shaft turns inside."""
    for pfx in ("AzB_Brg", "AzB_Sleeve"):
        C.clear_collection_objects(col, prefix=pfx)
    zp, xb = d["z_pivot"], d["bearing_x_in"]
    bx0, bx1, br = d["hub_boss"]
    hx0, hx1, hr = d["brg_housing"]
    hc, rb = 0.02, 0.5 * (br + hr - 0.02)
    bm_b, bm_r, bm_s, bm_h = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
    bm_d = bmesh.new()
    uvl = bm_d.loops.layers.uv.verify()
    x_cap = {1: d["motor"][2] + 0.16, -1: d["motor"][2] + 0.28}   # the motor's bearing cap (+x), its fan cowl face (-x)
    sg = 40                       # 48 until the 2026-12-01 triangle trim (budget: 40 for 0.5-1 m rings)
    for sx in (-1, 1):
        _lathe_ring_x(bm_b, [(bx0, 0.205), (bx0, br), (bx1, br), (bx1, 0.205)], sg, sx, zp)
        _lathe_ring_x(bm_h, [(hx0, br - 0.002), (hx0, hr - hc), (hx0 + hc, hr), (hx1 - hc, hr), (hx1, hr - hc), (hx1, br - 0.002)],
                      sg, sx, zp)
        for xf, ax in ((hx1 + 0.0015, 'X+' if sx > 0 else 'X-'), (hx0 - 0.0015, 'X-' if sx > 0 else 'X+')):
            D._add_bolt_ring_decal(bm_d, uvl, (sx * xf, 0.0, zp), rb, 10, 0.036, axis=ax, uv_box=D.UV_DEC_BOLT_4)
        r0, r1 = d["race_r"]
        _lathe_ring_x(bm_r, [(bx1 - 0.005, r0), (bx1 - 0.005, r1), (bx1 + 0.03, r1), (bx1 + 0.03, r0)], sg, sx, zp)
        L = xb - x_cap[sx]
        C.add_cyl_axis(bm_s, 0.20, 0.20, L, center=(sx * (x_cap[sx] + 0.5 * L), 0.0, zp), axis='X', segs=32)
    C.finalize_obj(bm_b, "AzB_BrgBoss", col, "PaintedMetal_VeryDark", "AvengerAzimuth",
                   bevel_width=0.01, flat_chamfers=True)
    C.finalize_obj(bm_h, "AzB_BrgHousing", col, "PaintedMetal_Darker", "AvengerAzimuth",
                   bevel_width=0.012, flat_chamfers=True)
    D._new_decal_obj(bm_d, "AzB_BrgDecalBolts", col, "Decals", "AvengerAzimuth")
    C.finalize_obj(bm_r, "AzB_BrgRace", col, "Metal_Dull", "AvengerAzimuth", bevel_width=0.004)
    C.finalize_obj(bm_s, "AzB_Sleeve", col, "PaintedMetal_VeryDark", "AvengerAzimuth", bevel_width=0.004)


# ----------------------------------------------------------------------------- ammo drums
# Sentinel Prev_El_Drum profile (x, r), measured in GT_Preview; lathed full circle (Sentinel's is cut open on top).
# Sentinel's V groove where the end cone meets the barrel (0.468..0.487) is gone: the barrel runs into the cone, and
# a decal seam marks the join (owner, 2026-11-29).
SEN_DRUM_PROFILE = [(0.487, 0.45), (0.533, 0.37), (0.54, 0.348)]
SEN_DRUM_SEGS = 40
SEN_BAND_X, SEN_BAND_W = (-0.30, 0.0, 0.30), 0.06
UV_A4_DRUMBAND = (0.01, 0.124, 0.99, 0.3027)     # Atlas4_Darker, as on Sentinel's drum


def _lathe_x(bm, prof, segs, cx, cz):
    """prof: list of (x, r) from -x end to +x end; ngon caps at both ends."""
    rings = []
    for x, r in prof:
        rings.append([bm.verts.new((cx + x, r * math.cos(2 * math.pi * i / segs), cz + r * math.sin(2 * math.pi * i / segs)))
                      for i in range(segs)])
    for a, b in zip(rings[:-1], rings[1:]):
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new((a[i], a[j], b[j], b[i]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])


def _drum_uv(bm, s):
    uvl = bm.loops.layers.uv.verify()
    circ = 2.0 * math.pi * 0.45 * s
    for f in bm.faces:
        if abs(f.normal.x) > 0.9:
            for l in f.loops:
                l[uvl].uv = (l.vert.co.y * 0.45 + 0.5, l.vert.co.z * 0.45 + 0.5)
            continue
        angs = [math.atan2(l.vert.co.z, l.vert.co.y) for l in f.loops]
        if max(angs) - min(angs) > math.pi:
            angs = [a + 2 * math.pi if a < 0 else a for a in angs]
        for l, a in zip(f.loops, angs):
            l[uvl].uv = (a / (2 * math.pi) * circ * 0.45, l.vert.co.x * 0.45 + 0.5)


def _drum_matrix(d, sx):
    """Drum frame: Sentinel's drum axis (+x) turned to +y (rear), on side sx."""
    _, y0, y1, zd = d["ammo_drum"]
    return Matrix.Translation((sx * d["ammo_drum_x"], 0.5 * (y0 + y1), zd)) @ Matrix.Rotation(0.5 * math.pi, 4, 'Z')


def build_ammo_drums(col, d):
    """Two of Sentinel's drums under the motor, one inboard of each X frame, ends front and back (owner,
    2026-11-29), each on two saddle cradles with a hinged loading hatch on its rear end. The Y splitter
    feeds their inner sides."""
    for pfx in ("AzB_Drum", "AzB_DecalDrum"):
        C.clear_collection_objects(col, prefix=pfx)
    R, y0, y1, zd = d["ammo_drum"]
    xc, z0 = d["ammo_drum_x"], d["z_deck"]
    s_r = R / SEN_DRUM_PROFILE[0][1]
    s_a = 0.5 * (y1 - y0) / SEN_DRUM_PROFILE[-1][0]
    half = [(x * s_a, r * s_r) for x, r in SEN_DRUM_PROFILE]
    prof = [(-x, r) for x, r in reversed(half)] + half
    r_end = SEN_DRUM_PROFILE[-1][1] * s_r
    rl, tl = r_end - 0.05, 0.03                               # hatch lid radius and thickness
    zk = 0.45 * rl
    xk = math.sqrt(rl * rl - zk * zk)                         # lid edge at the hinge height
    bm_l, bm_k, bm_s, bm_dh = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
    uvh = bm_dh.loops.layers.uv.verify()
    for sx, tag in ((-1, "L"), (1, "R")):
        cx = sx * xc
        bm = bmesh.new()
        _lathe_x(bm, prof, SEN_DRUM_SEGS, 0.0, 0.0)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        _drum_uv(bm, s_r)
        bmesh.ops.transform(bm, matrix=_drum_matrix(d, sx), verts=bm.verts)
        C.finalize_obj(bm, "AzB_Drum" + tag, col, "MetalMilitary", "AvengerAzimuth", custom_uv_fn=lambda b: None)

        # Loading hatch on the rear end: lid, hinge on the outboard side, pull handle inboard.
        C.add_cyl_axis(bm_l, rl, rl, tl, center=(cx, y1 + 0.5 * tl - 0.002, zd), axis='Y', segs=32)   # 48 until the 2026-12-01 trim
        for sz in (-1, 1):
            C.add_cyl_axis(bm_k, 0.022, 0.022, 0.07, center=(cx + sx * (xk + 0.015), y1 + 0.022, zd + sz * zk), axis='Z', segs=16)
            C.add_box(bm_k, 0.05, 0.012, 0.07, center=(cx + sx * (xk - 0.010), y1 + tl - 0.001, zd + sz * zk))
        C.add_box(bm_k, 0.032, 0.036, 0.15, center=(cx - sx * (rl - 0.06), y1 + tl + 0.016, zd))
        D._add_flat_quad(bm_dh, uvh, (cx, y1 + tl - 0.002 + 0.0015, zd + 0.09), (-1, 0, 0), (0, 0, 1), 0.24, 0.114, D.UV_A2_AMMO_52)

        # Saddle cradles: a plate under the drum hugging its curve, on a base flange on the deck. Narrow enough
        # that the front one, beside the Y splitter since the drums moved back, keeps 1.3 cm off its junction
        # and 3 cm off its coupling.
        for ys in d["drum_saddle_y"]:
            hw = 0.24
            arc = [(x, zd - math.sqrt((R - 0.005) ** 2 - x * x)) for x in (hw - 2.0 * hw * k / 16 for k in range(17))]
            FL.lattice_plate(bm_s, [(-hw, z0), (hw, z0)] + arc, [], 0.08,
                             FL.plane_matrix((cx, ys - 0.04, 0.0), (1, 0, 0), (0, 0, 1), (0, 1, 0)), flange_w=0.0)
            C.add_box(bm_s, 2.0 * hw + 0.06, 0.18, 0.025, center=(cx, ys, z0 + 0.0125))

        # Band decals: Sentinel's three Atlas4_Darker bands, full circle, built round x and turned with the drum.
        bm = bmesh.new()
        uvl = bm.loops.layers.uv.verify()
        u0, v0, u1, v1 = UV_A4_DRUMBAND
        per = 7                                   # faces per atlas repeat at this radius (Sentinel: 6 at 1.0x)
        du = (u1 - u0) / per
        r = R + 0.0015                            # 1.5 mm proud; decal_snap trims it at split
        # Bands and seams stop 4 mm short of the Y splitter's port instead of running under it.
        gap, (gx0, gx1) = _port_gap(d, sx)
        for xb in SEN_BAND_X:
            xa, xe = (xb - 0.5 * SEN_BAND_W) * s_a, (xb + 0.5 * SEN_BAND_W) * s_a
            for i in range(SEN_DRUM_SEGS):
                a0, a1 = 2 * math.pi * i / SEN_DRUM_SEGS, 2 * math.pi * (i + 1) / SEN_DRUM_SEGS
                ca, cb = Vector((0.0, r * math.cos(a0), r * math.sin(a0))), Vector((0.0, r * math.cos(a1), r * math.sin(a1)))
                ua = u0 + (i % per) * du
                for s0, s1 in (_arc_keep(a0, a1, gap) if xa < gx1 and xe > gx0 else ((0.0, 1.0),)):
                    pa, pb = ca.lerp(cb, s0), ca.lerp(cb, s1)
                    q = [bm.verts.new((x, p.y, p.z)) for x, p in ((xa, pa), (xa, pb), (xe, pb), (xe, pa))]
                    f = bm.faces.new(q)
                    for l, uv in zip(f.loops, ((ua + s0 * du, v0), (ua + s1 * du, v0), (ua + s1 * du, v1), (ua + s0 * du, v1))):
                        l[uvl].uv = uv
        bmesh.ops.transform(bm, matrix=_drum_matrix(d, sx), verts=bm.verts)
        # Seams where the barrel meets each end cone, 1.2 cm onto the barrel.
        bm_sm = bmesh.new()
        uv_sm = bm_sm.loops.layers.uv.verify()
        xe = SEN_DRUM_PROFILE[0][0] * s_a - 0.012
        hw = 0.5 * D.DECK_SEAM_W
        for q in (-1, 1):
            cut = q * xe - hw < gx1 and q * xe + hw > gx0
            D.ring_seam(bm_sm, uv_sm, (0.0, 0.0, 0.0), 'X', R, q * xe, q, SEN_DRUM_SEGS, gap=gap if cut else None)
        bmesh.ops.transform(bm_sm, matrix=_drum_matrix(d, sx), verts=bm_sm.verts)
        D._new_decal_obj(bm_sm, "AzB_DecalDrumSeams" + tag, col, "PanelingDarker", "AvengerAzimuth")
        # Quads are wound to face outward; recalc_face_normals would flip some of these loose quads.
        me = bpy.data.meshes.new("AzB_DecalDrumBands" + tag)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new("AzB_DecalDrumBands" + tag, me)
        col.objects.link(ob)
        ob["part"] = "AvengerAzimuth"
        ob.visible_shadow = False
        me.materials.append(C.ensure_materials(["Atlas4_Darker"])["Atlas4_Darker"])
    C.finalize_obj(bm_l, "AzB_DrumHatch", col, "PaintedMetal_Darker", "AvengerAzimuth",
                   bevel_width=0.006, flat_chamfers=True)
    C.finalize_obj(bm_k, "AzB_DrumHatchHardware", col, "BlackMetal", "AvengerAzimuth", bevel_width=0.003)
    C.finalize_obj(bm_s, "AzB_DrumSaddles", col, "PaintedMetal_Darker", "AvengerAzimuth",
                   bevel_width=0.006, flat_chamfers=True)
    D._new_decal_obj(bm_dh, "AzB_DecalDrumHatch", col, "Atlas2", "AvengerAzimuth")


# ----------------------------------------------------------------------------- Y splitter
def _obox(bm, p0, p1, w, h, side=Vector((0.0, 1.0, 0.0))):
    """Box from p0 to p1, w across `side`, h across the third axis."""
    p0, p1 = Vector(p0), Vector(p1)
    a = (p1 - p0).normalized()
    s = (side - a * side.dot(a)).normalized()
    B = Matrix((a, s, a.cross(s))).transposed().to_4x4()
    B.translation = 0.5 * (p0 + p1)
    bmesh.ops.create_cube(bm, size=1.0, matrix=B @ Matrix.Diagonal(((p1 - p0).length, w, h, 1.0)))


def _ray_drum(d, sx, p, v):
    """Distance along the ray p + t v (in the x-z plane) to the drum on side sx."""
    R, _, _, zd = d["ammo_drum"]
    ox, oz = p.x - sx * d["ammo_drum_x"], p.z - zd
    a = v.x * v.x + v.z * v.z
    b = 2.0 * (ox * v.x + oz * v.z)
    c = ox * ox + oz * oz - R * R
    return (-b - math.sqrt(b * b - 4.0 * a * c)) / (2.0 * a)


YS_PORT_HY = 0.13                                             # drum port half length along the drum


def _ys_port(d, sx):
    """Side sx's ammo arm and drum port. The arm leaves the junction's shoulder at p along v and meets the drum t
    on. The port is a trapezoid in the (n, tt) plane through the drum's axis point A: its base on the drum's curve,
    its face square to the drum and centred where the arm crosses it (owner, 2026-11-29)."""
    R, _, _, zd = d["ammo_drum"]
    hx, sh, zj1, s2 = 0.15, 0.12, d["z_deck"] + 0.30, math.sqrt(0.5)   # build_ysplitter's junction
    v = Vector((sx * s2, 0.0, s2))
    p = Vector((sx * (hx - 0.5 * sh), 0.0, zj1 - 0.5 * sh))
    t = _ray_drum(d, sx, p, v)
    A = Vector((sx * d["ammo_drum_x"], 0.0, zd))
    n = (p + v * t - A).normalized()
    tt = Vector((-n.z, 0.0, n.x))
    ro, rb = R + 0.06, R - 0.012
    c = (p + v * ((A + n * ro - p).dot(n) / v.dot(n)) - A).dot(tt)
    fc, th = math.atan2(c, ro), math.asin(0.18 / rb)
    port = [(rb * math.cos(f), rb * math.sin(f)) for f in (fc - th + 2.0 * th * k / 8 for k in range(9))]
    port += [(ro, c + 0.12), (ro, c - 0.12)]
    return p, v, t, A, n, tt, port


def _port_gap(d, sx, clear=0.004):
    """Where side sx's port sits on its drum, clear wider all round, in the drum frame (_drum_matrix): angles
    (a0, a1) round its axis and a range (x0, x1) along it. The drum's band and seam decals stop there instead of
    running under the port, where its sloped sides cut through them (decal_snap counted those as faults)."""
    R, y0, y1, _ = d["ammo_drum"]
    _, _, _, _, n, tt, port = _ys_port(d, sx)

    def ang(a, b):                                            # where the port's side a-b meets the drum's curve
        a, b = Vector(a), Vector(b)
        e = b - a
        qa, qb, qc = e.dot(e), 2.0 * a.dot(e), a.dot(a) - R * R
        s = (-qb + math.sqrt(qb * qb - 4.0 * qa * qc)) / (2.0 * qa)
        q = a + e * s
        w = n * q.x + tt * q.y                                # world direction from the drum's axis
        return math.atan2(w.z, -w.x)                          # drum frame: local (x, y, z) is world (-y, x, z)
    ac = math.atan2(n.z, -n.x)
    ds = [(ang(*s) - ac + math.pi) % (2.0 * math.pi) - math.pi for s in ((port[8], port[9]), (port[10], port[0]))]
    yc, da = 0.5 * (y0 + y1), clear / R
    return (ac + min(ds) - da, ac + max(ds) + da), (-YS_PORT_HY - yc - clear, YS_PORT_HY - yc + clear)


def _arc_keep(a0, a1, gap):
    """Pieces (s0, s1) of the arc a0..a1, as fractions of it, that lie outside the angles gap, either way round."""
    out = [(a0, a1)]
    for k in (-1, 0, 1):
        g0, g1 = gap[0] + 2.0 * math.pi * k, gap[1] + 2.0 * math.pi * k
        out = [q for lo, hi in out for q in ((lo, min(hi, g0)), (max(lo, g1), hi)) if q[1] - q[0] > 0.02 * (a1 - a0)]
    return [((lo - a0) / (a1 - a0), (hi - a0) / (a1 - a0)) for lo, hi in out]


def build_ysplitter(col, d):
    """Y splitter (owner, 2026-11-29): ammo and power come up through the azimuth bearing into a slip-ring
    coupling on the deck centre. A Y-shaped junction block on it splits the ammo conveyor into two square
    arms, square out of its shoulders, each into a trapezoidal port on a drum's inner side. The power
    cables along the arms came off (owner, 2026-11-29: too cluttered)."""
    for pfx in ("AzB_YSplit", "AzB_DecalYSplit"):
        C.clear_collection_objects(col, prefix=pfx)
    z0 = d["z_deck"]
    zc1, zj1 = z0 + 0.125, z0 + 0.30                        # coupling top, junction top
    hx, hy, sh = 0.15, 0.12, 0.12                             # junction half width, half depth, shoulder drop
    bm_c, bm_j, bm_a, bm_k = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
    bm_d = bmesh.new()
    uvd = bm_d.loops.layers.uv.verify()
    # Slip-ring coupling: bolted base flange, body, seal band.
    C.add_cyl_axis(bm_c, 0.27, 0.27, 0.035, center=(0.0, 0.0, z0 + 0.0175), axis='Z', segs=40)   # 48 until the 2026-12-01 trim
    C.add_cyl_axis(bm_c, 0.20, 0.20, zc1 - z0 - 0.035, center=(0.0, 0.0, 0.5 * (z0 + 0.035 + zc1)), axis='Z', segs=32)
    C.add_cyl_axis(bm_k, 0.207, 0.207, 0.018, center=(0.0, 0.0, z0 + 0.075), axis='Z', segs=32)
    for i in range(8):
        a = math.radians(45.0 * i)
        D._add_flat_quad(bm_d, uvd, (0.235 * math.cos(a), 0.235 * math.sin(a), z0 + 0.035 + 0.0015), (1, 0, 0), (0, 1, 0),
                         0.03, 0.03, D.UV_DEC_BOLT_4, rot_deg=math.degrees(a))
    # Junction: a Y-shaped block, its top shoulders at 45 degrees.
    outline = [(-hx, zc1), (hx, zc1), (hx, zj1 - sh), (hx - sh, zj1), (-(hx - sh), zj1), (-hx, zj1 - sh)]
    FL.lattice_plate(bm_j, outline, [], 2.0 * hy, FL.plane_matrix((0.0, -hy, 0.0), (1, 0, 0), (0, 0, 1), (0, 1, 0)), flange_w=0.0)
    # No high-voltage sign here: only the power box carries them (owner, 2026-11-29: too many).

    for sx in (-1, 1):
        # Ammo arm: square duct out of the shoulder, flanged at its root (the flange fills the shoulder face).
        p, v, t, A, n, tt, port = _ys_port(d, sx)
        _obox(bm_a, p - v * 0.02, p + v * (t + 0.03), 0.18, 0.15)
        _obox(bm_a, p, p + v * 0.025, 0.24, sh * math.sqrt(2.0))
        FL.lattice_plate(bm_j, port, [], 2.0 * YS_PORT_HY, FL.plane_matrix(A + Vector((0.0, -YS_PORT_HY, 0.0)), n, tt, Vector((0, 1, 0))),
                         flange_w=0.0)

    C.finalize_obj(bm_c, "AzB_YSplitCoupling", col, "PaintedMetal_Darker", "AvengerAzimuth",
                   bevel_width=0.006, flat_chamfers=True)
    C.finalize_obj(bm_j, "AzB_YSplitJunction", col, "PaintedMetal_VeryDark", "AvengerAzimuth",
                   bevel_width=0.006, flat_chamfers=True)
    C.finalize_obj(bm_a, "AzB_YSplitArms", col, "PaintedMetal_Darker", "AvengerAzimuth",
                   bevel_width=0.005, flat_chamfers=True)
    C.finalize_obj(bm_k, "AzB_YSplitSeal", col, "BlackMetal", "AvengerAzimuth", bevel_width=0.002)
    D._new_decal_obj(bm_d, "AzB_DecalYSplit", col, "Decals", "AvengerAzimuth")


# ----------------------------------------------------------------------------- direct-drive motor
def saddle_layout(d):
    """Motor saddle: bottom and top z, half sizes, top flange overhang, rib positions on the front and rear faces
    (over each foot, the centre, the ends) and on the side faces. 50% larger in plan than the 0.80 x 0.92 m first
    one (owner, 2026-11-29)."""
    xr = d["motor_rail_x"]
    return (d["z_pivot"] + 0.445, d["z_plate_bot"] - 0.03, 0.60, 0.69, 0.06,
            (-0.52, -xr, 0.0, xr, 0.52), (-0.40, 0.0, 0.40))


def build_motor(col, d):
    """TEFC-style direct-drive motor on the trunnion shaft (owner, 2026-11-28, after an industrial motor
    photo): cast frame with horizontal fins on the sides and vertical fins top and bottom, a ribbed end
    shield on +x, a fan cowl on -x (the shaft runs through both ends, as on a double-shaft motor), feet up,
    bolted into a ribbed box saddle under the radome plate, terminal box with cable glands on the rear side.
    The frame is the fixed stator; the shaft (AvengerElevCenter) turns inside it."""
    for pfx in ("AzB_Motor", "AzB_DecalMotor"):
        C.clear_collection_objects(col, prefix=pfx)
    zp, zt = d["z_pivot"], d["z_plate_bot"]
    rc, hw, hl = d["motor"]
    xr = d["motor_rail_x"]
    ri, tf, xf = 0.19, 0.016, hl - 0.03                       # shaft bore, fin thickness, fin half length
    bm_f, bm_c, bm_k, bm_t, bm_r = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
    # Frame core and its end flanges.
    sg, sh = 40, 32               # 48 and 40 until the 2026-12-01 triangle trim (budget: 40 for 0.5-1 m rings)
    _lathe_ring_x(bm_f, [(-hl, ri), (-hl, rc), (hl, rc), (hl, ri)], sg, 1, zp)
    for sx in (-1, 1):
        _lathe_ring_x(bm_f, [(hl - 0.03, rc - 0.005), (hl - 0.03, rc + 0.04), (hl, rc + 0.04), (hl, rc - 0.005)], sg, sx, zp)
    # Fins: horizontal on the sides (out to the envelope), vertical under and over the frame.
    tb = (-0.15, 0.19)                                        # terminal box band on the rear side, z rel
    for sy in (-1, 1):
        for k in range(11):
            z = -0.30 + 0.06 * k
            y_in = math.sqrt(rc * rc - z * z) - 0.01
            segs = [(-xf, xf)]
            if sy > 0 and tb[0] <= z <= tb[1]:
                segs = [(-xf, -0.22), (0.22, xf)]
            for xa, xb in segs:
                C.add_box(bm_f, xb - xa, hw - y_in, tf, center=(0.5 * (xa + xb), sy * 0.5 * (y_in + hw), zp + z))
    for sz, xa, xb in ((-1, -xf, xf), (1, -(xr - 0.08), xr - 0.08)):
        for k in range(9):
            y = -0.24 + 0.06 * k
            z_in = math.sqrt(rc * rc - y * y) - 0.01
            C.add_box(bm_f, xb - xa, tf, hw - z_in, center=(0.5 * (xa + xb), y, zp + sz * 0.5 * (z_in + hw)))
    # Feet on top, bolted up into the saddle.
    for sx in (-1, 1):
        C.add_box(bm_f, 0.14, 0.70, 0.22, center=(sx * xr, 0.0, zp + 0.355))
    # End shield on +x with radial ribs and a bearing hub.
    _lathe_ring_x(bm_f, [(hl, ri), (hl, rc + 0.03), (hl + 0.03, rc + 0.03), (hl + 0.06, rc), (hl + 0.06, ri)], sg, 1, zp)
    _lathe_ring_x(bm_f, [(hl + 0.055, ri), (hl + 0.055, 0.23), (hl + 0.13, 0.23), (hl + 0.13, ri)], sh, 1, zp)
    for i in range(8):
        a = math.radians(22.5 + 45.0 * i)
        C.add_box(bm_f, 0.03, 0.115, 0.026, center=(hl + 0.07, 0.29 * math.cos(a), zp + 0.29 * math.sin(a)), rot=(a, 0.0, 0.0))
    _lathe_ring_x(bm_k, [(hl + 0.125, ri), (hl + 0.125, 0.25), (hl + 0.16, 0.25), (hl + 0.16, ri)], sh, 1, zp)
    # Fan cowl on -x, the shaft through its centre.
    rcw = rc + 0.06
    _lathe_ring_x(bm_c, [(-hl - 0.005, ri), (-hl - 0.005, rcw), (-hl - 0.25, rcw), (-hl - 0.28, rcw - 0.03), (-hl - 0.28, ri)], sg, 1, zp)
    # Terminal box with lid and cable glands on the rear side.
    y_tb = hw + 0.18
    C.add_box(bm_t, 0.40, hw + 0.01 - (rc - 0.06), tb[1] - tb[0] + 0.02, center=(0.0, 0.5 * (rc - 0.06 + hw + 0.01), zp + 0.5 * sum(tb)))
    C.add_box(bm_t, 0.36, y_tb - hw, tb[1] - tb[0] - 0.02, center=(0.0, 0.5 * (hw + y_tb), zp + 0.5 * sum(tb)))
    C.add_box(bm_t, 0.40, 0.025, tb[1] - tb[0] + 0.02, center=(0.0, y_tb + 0.0125, zp + 0.5 * sum(tb)))
    for gx in (-0.08, 0.08):
        C.add_cyl_axis(bm_k, 0.032, 0.032, 0.07, center=(gx, 0.5 * (hw + y_tb), zp + tb[0] + 0.01 - 0.035), axis='Z', segs=16)
        C.add_cyl_axis(bm_k, 0.045, 0.045, 0.022, center=(gx, 0.5 * (hw + y_tb), zp + tb[0] + 0.01 - 0.011), axis='Z', segs=6)
    # Saddle (owner, 2026-11-29: the I-beam rails looked jury-rigged): one welded box from the feet to the
    # plate, chamfered along its lower edges, a bolted top flange, and tapered stiffener ribs on every face.
    bm_d, bm_v = bmesh.new(), bmesh.new()
    uvd, uvv = bm_d.loops.layers.uv.verify(), bm_v.loops.layers.uv.verify()
    zs0, zs1, sxh, syh, fo, rib_x, rib_y = saddle_layout(d)
    sad = [(-syh, zs0 + 0.035), (-syh + 0.035, zs0), (syh - 0.035, zs0), (syh, zs0 + 0.035), (syh, zs1), (-syh, zs1)]
    FL.lattice_plate(bm_r, sad, [], 2.0 * sxh, FL.plane_matrix((-sxh, 0.0, 0.0), (0, 1, 0), (0, 0, 1), (1, 0, 0)), flange_w=0.0)
    fx, fy = sxh + fo, syh + fo
    FL.lattice_plate(bm_r, FL.chamfer([(-fx, -fy), (fx, -fy), (fx, fy), (-fx, fy)], 0.05), [], 0.03,
                     Matrix.Translation((0.0, 0.0, zs1)), flange_w=0.0)
    rib = lambda e, h: [(0.0, zs0 + 0.045), (e, zs0 + 0.045), (h, zs1), (0.0, zs1)]
    # Ribs on their own, with no bevel on their edges against the wall and the flange (owner, 2026-11-29).
    bm_sr = bmesh.new()
    for sy in (-1, 1):
        for x in rib_x:
            FL.lattice_plate(bm_sr, rib(0.02, 0.055), [], 0.024,
                             FL.plane_matrix((x - 0.012, sy * (syh - 0.005), 0.0), (0, sy, 0), (0, 0, 1), (1, 0, 0)), flange_w=0.0)
    for sx in (-1, 1):
        for y in rib_y:
            FL.lattice_plate(bm_sr, rib(0.02, 0.045), [], 0.024,
                             FL.plane_matrix((sx * (sxh - 0.005), y - 0.012, 0.0), (sx, 0, 0), (0, 0, 1), (0, 1, 0)), flange_w=0.0)

    def in_saddle(f):
        c = f.calc_center_median()
        return c.z >= zs1 - 1e-3 or (abs(c.x) <= sxh + 1e-3 and abs(c.y) <= syh + 1e-3)
    C.contact_weights(bm_sr, in_saddle)
    mids = lambda v: [0.5 * (a + b) for a, b in zip(v, v[1:])]
    for sy in (-1, 1):                                        # flange bolts, on the overhang's underside, between the ribs
        for k, x in enumerate(mids(rib_x)):
            D._add_flat_quad(bm_d, uvd, (x, sy * (syh + 0.5 * fo), zs1 - 0.0015), (1, 0, 0), (0, -1, 0), 0.03, 0.03, D.UV_DEC_BOLT_4,
                             rot_deg=(41.0 * k + 90.0 * (sy > 0)) % 360.0)
    for sx in (-1, 1):
        for k, y in enumerate(mids(rib_y)):
            D._add_flat_quad(bm_d, uvd, (sx * (sxh + 0.5 * fo), y, zs1 - 0.0015), (1, 0, 0), (0, -1, 0), 0.03, 0.03, D.UV_DEC_BOLT_4,
                             rot_deg=(67.0 * k + 45.0 * (sx > 0)) % 360.0)
    for sx in (-1, 1):                                        # foot bolt nuts beside each foot
        for y in (-0.27, -0.09, 0.09, 0.27):
            D._add_flat_quad(bm_d, uvd, (sx * 0.365, y, zs0 - 0.0015), (1, 0, 0), (0, -1, 0), 0.028, 0.028, D.UV_DEC_BOLT_4,
                             rot_deg=(53.0 * y + 30.0 * sx) % 360.0)

    # Decals: bolts round the end shield, vents on the cowl's end (the power box carries the high-voltage signs).
    D._add_bolt_ring_decal(bm_d, uvd, (hl + 0.0615, 0.0, zp), 0.335, 8, size=0.03, axis='X+', uv_box=D.UV_DEC_BOLT_4)
    for i in range(6):
        a = math.radians(30.0 + 60.0 * i)
        u = Vector((0.0, math.cos(a), math.sin(a)))
        r = Vector((0.0, -math.sin(a), math.cos(a)))
        D._add_flat_quad(bm_v, uvv, Vector((-hl - 0.28 - 0.0015, 0.0, zp)) + u * 0.30, r, u, 0.07, 0.145, D.UV_A3_VENT_24)

    C.finalize_obj(bm_f, "AzB_MotorFrame", col, "PaintedMetal_VeryDark", "AvengerAzimuth",
                   bevel_width=0.006, flat_chamfers=True)
    C.finalize_obj(bm_c, "AzB_MotorCowl", col, "PaintedMetal_Darker", "AvengerAzimuth",
                   bevel_width=0.01, flat_chamfers=True)
    C.finalize_obj(bm_t, "AzB_MotorTermBox", col, "PaintedMetal_Darker", "AvengerAzimuth",
                   bevel_width=0.006, flat_chamfers=True)
    C.finalize_obj(bm_k, "AzB_MotorCaps", col, "BlackMetal", "AvengerAzimuth", bevel_width=0.003)
    C.finalize_obj(bm_r, "AzB_MotorSaddle", col, "PaintedMetal_Darker", "AvengerAzimuth",
                   bevel_width=0.008, flat_chamfers=True)
    C.finalize_obj(bm_sr, "AzB_MotorSaddleRibs", col, "PaintedMetal_Darker", "AvengerAzimuth",
                   bevel_width=0.005, weighted=True)
    D._new_decal_obj(bm_d, "AzB_DecalMotor", col, "Decals", "AvengerAzimuth")
    D._new_decal_obj(bm_v, "AzB_DecalMotorVents", col, "Atlas3_Darker", "AvengerAzimuth")


# ----------------------------------------------------------------------------- outlet hoods and flexible ammo chutes
CHUTE = dict(width=0.22, thick=0.07, pitch=0.055)     # duct width and thickness, rib spacing
WY = Vector((0.0, 1.0, 0.0))


def _bezier(p0, p1, p2, p3, t):
    u = 1.0 - t
    return p0 * u ** 3 + p1 * 3 * u * u * t + p2 * 3 * u * t * t + p3 * t ** 3


def _chute_path(d, sx):
    """Outlet face on the drum top -> a level dip under the bearing housing, through the X frame's window
    under the hub -> up into the pod's feed slot: two cubic Beziers in the x-z plane at y = 0, level at
    both ends and at the bottom of the dip (owner sketch, 2026-11-29). Returns points and arc lengths."""
    uf = d["chute_outlet"][2]
    um, zm = d["chute_dip"]
    a, h1, h2, b = d["chute_handles"]
    X = Vector((sx, 0.0, 0.0))
    p0 = Vector((sx * uf, 0.0, d["chute_exit_z"]))
    pm = Vector((sx * um, 0.0, zm))
    p3 = Vector((sx * (d["pod_inner_x"] + d["chute_in"]), 0.0, d["z_pivot"] - d["feed_slot_r"]))
    pts = [_bezier(p0, p0 + X * a, pm - X * h1, pm, i / 100.0) for i in range(100)]
    pts += [_bezier(pm, pm + X * h2, p3 - X * b, p3, i / 100.0) for i in range(101)]
    acc = [0.0]
    for p, q in zip(pts[:-1], pts[1:]):
        acc.append(acc[-1] + (q - p).length)
    return pts, acc


def _sample(pts, acc, s):
    for i in range(1, len(acc)):
        if acc[i] >= s:
            t = (s - acc[i - 1]) / max(1e-9, acc[i] - acc[i - 1])
            p = pts[i - 1].lerp(pts[i], t)
            return p, (pts[i] - pts[i - 1]).normalized()
    return pts[-1], (pts[-1] - pts[-2]).normalized()


def _frame(T, w_ref=WY):
    """Link frame: W (link width, the hinge axis) is w_ref made square to T; N runs across the chute."""
    W = (w_ref - T * T.dot(w_ref)).normalized()
    N = T.cross(W).normalized()
    return T, N, W


def _box(bm, ctr, T, N, W, lt, ln, lw, inset_n=None):
    m = Matrix((
        (T.x * lt, N.x * ln, W.x * lw, ctr.x),
        (T.y * lt, N.y * ln, W.y * lw, ctr.y),
        (T.z * lt, N.z * ln, W.z * lw, ctr.z),
        (0, 0, 0, 1),
    ))
    ret = bmesh.ops.create_cube(bm, size=1.0, matrix=m)
    if inset_n:
        faces = list({f for v in ret["verts"] for f in v.link_faces})
        bm.normal_update()
        tgt = [f for f in faces if abs(f.normal.dot(N)) > 0.95]
        for f in tgt:
            bmesh.ops.inset_region(bm, faces=[f], thickness=inset_n[0], depth=-inset_n[1], use_even_offset=True)


def build_ammo_chutes(col, d):
    """Outlet hood on each drum's top, running outboard (owner sketch, 2026-11-29): its base on the drum's
    curve, a 45-degree slope on its inboard end, a flat top, an underside that leaves the drum, and a square
    face with a dark mouth. The chute leaves the mouth level and runs into the pod's feed slot, its far end
    hidden in the slot plate. It is a continuous dark duct with a raised rib at every link joint, hinge-pin
    rivets on its sides and a collar at each end (owner, 2026-11-29: the separate light links read as a
    fossil spine)."""
    C.clear_collection_objects(col, prefix="AzB_Chute")
    c = CHUTE
    R, _, _, zd = d["ammo_drum"]
    xc = d["ammo_drum_x"]
    u0, ut, uf, zt, hy = d["chute_outlet"]
    ze, rb = d["chute_exit_z"], R - 0.01                      # the hood's base sits 1 cm into the drum
    hw, ht = 0.5 * c["width"], 0.5 * c["thick"]
    zb = ze - ht - 0.02                                       # hood underside, 1 cm under the mouth
    ub = xc + math.sqrt(rb * rb - (zb - zd) ** 2)             # where the underside leaves the drum
    x_plate = d["pod_inner_x"] - d["feed_plate_proud"]
    bm_o, bm_m, bm_t, bm_r = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
    bm_d = bmesh.new()
    uvd = bm_d.loops.layers.uv.verify()
    report = {}
    for sx in (-1, 1):
        us = [u0 + (ub - u0) * k / 10 for k in range(11)]
        outline = [(u, zd + math.sqrt(rb * rb - (u - xc) ** 2)) for u in us] + [(uf, zb), (uf, zt), (ut, zt)]
        FL.lattice_plate(bm_o, outline, [], 2.0 * hy,
                         FL.plane_matrix(Vector((0.0, -hy, 0.0)), Vector((sx, 0.0, 0.0)), Vector((0.0, 0.0, 1.0)), WY), flange_w=0.0)
        C.add_box(bm_m, 0.004, c["width"] + 0.02, c["thick"] + 0.02, center=(sx * (uf + 0.001), 0.0, ze))

        pts, acc = _chute_path(d, sx)
        L = acc[-1]
        # Duct: one swept rectangular tube.
        rings = []
        m = max(2, int(L / 0.02))
        for i in range(m + 1):
            p, T = _sample(pts, acc, L * i / m)
            T, N, W = _frame(T)
            rings.append([bm_t.verts.new(p + N * a + W * b) for a, b in ((-ht, -hw), (ht, -hw), (ht, hw), (-ht, hw))])
        for a, b in zip(rings[:-1], rings[1:]):
            for i in range(4):
                j = (i + 1) % 4
                bm_t.faces.new((a[i], a[j], b[j], b[i]))
        bm_t.faces.new(rings[0][::-1])
        bm_t.faces.new(rings[-1])
        # Ribs at the link joints, collars at the mouth and at the slot plate; rivets mid-link on both sides.
        s_in = next(acc[i] for i, p in enumerate(pts) if abs(p.x) >= x_plate)
        n = int((s_in - 0.04) / c["pitch"])
        for k in range(1, n + 1):
            p, T = _sample(pts, acc, k * c["pitch"])
            _box(bm_r, p, *_frame(T), 0.012, c["thick"] + 0.010, c["width"] + 0.010)
        for s, ln in ((0.015, 0.03), (s_in - 0.012, 0.024)):
            p, T = _sample(pts, acc, s)
            _box(bm_r, p, *_frame(T), ln, c["thick"] + 0.022, c["width"] + 0.022)
        for k in range(n + 1):
            s = (k + 0.5) * c["pitch"]
            if s < 0.04 or s > s_in - 0.03:
                continue
            p, T = _sample(pts, acc, s)
            T, N, W = _frame(T)
            D._add_flat_quad(bm_d, uvd, p + W * (hw + 0.0015), N, T, 0.022, 0.022, D.UV_A3_RIVET_14, rot_deg=37.0 * k)
            D._add_flat_quad(bm_d, uvd, p - W * (hw + 0.0015), T, N, 0.022, 0.022, D.UV_A3_RIVET_14, rot_deg=23.0 * k)
        report[sx] = dict(length=round(L, 3), ribs=n, low_z=round(min(p.z for p in pts) - ht, 3))
    C.finalize_obj(bm_o, "AzB_ChuteOutlet", col, "PaintedMetal_VeryDark", "AvengerAzimuth",
                   bevel_width=0.006, flat_chamfers=True)
    C.finalize_obj(bm_m, "AzB_ChuteOutletMouth", col, "BlackMetal", "AvengerAzimuth")
    C.finalize_obj(bm_t, "AzB_ChuteDuct", col, "PaintedMetal_Darker", "AvengerAzimuth",
                   bevel_width=0.004, flat_chamfers=True)
    C.finalize_obj(bm_r, "AzB_ChuteRibs", col, "PaintedMetal_VeryDark", "AvengerAzimuth", bevel_width=0.002)
    D._new_decal_obj(bm_d, "AzB_ChuteDecalRivets", col, "Atlas3_Darker", "AvengerAzimuth")
    return report


def build_azimuth_body(col, d):
    C.ensure_materials(["PaintedMetal_Darker", "PaintedMetalScratched_Darker", "PaintedMetal_VeryDark",
                        "MetalMilitary", "Metal_Dull", "BlackMetal", "Atlas4_Darker", "Atlas2", "Atlas3_Darker", "Decals"])
    build_x_frames(col, d)
    build_frame_bracing(col, d)
    build_bearings(col, d)
    build_motor(col, d)
    build_ammo_drums(col, d)
    build_ysplitter(col, d)
    for pfx in ("AzB_Svc", "AzB_DecalSvc"):                # round 15's service box and duct
        C.clear_collection_objects(col, prefix=pfx)
    chutes = build_ammo_chutes(col, d)
    C.clear_collection_objects(col, prefix="ElC_Feed")     # the old arc feed channel and wheel
    return chutes
