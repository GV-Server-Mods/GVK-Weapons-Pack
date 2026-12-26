"""Keen Atlas Decal Pass for Avenger PD Turret (v3 Clean Unified Design).

Every UV box is copied verbatim from se-dev-blender/references/atlas-regions.md (never guessed):
- Point 7 (Widened 2.66 m Sentinel-style Octagonal Plate):
  - Atlas4_Darker #1 (0.0068, 0.6953, 0.9932, 0.7725): Alternating trapezoid pockets on all 4 main plate edges!
  - Atlas3_Darker #13 (0.7554, 0.6909, 0.9326, 0.8091): 6-dimple pads on all 4 chamfered plate corners!
  - Atlas4_Darker #2 (0.0, 0.5693, 1.0, 0.6689): Recessed bolt-hole collar ring around widened radome base!
- Point 8 (FIX cut-off X decals on Azimuth Coin rim!):
  - Atlas1 #10 only spans u = 0.0..0.7085 (beyond 0.7085 is the octagonal X!). Map EVERY tile strictly inside
    u in [0.01, 0.69] per tile — ZERO bleed into Atlas1 #7!
- Point 9 (Rich, purposeful Azimuth Coin top deck):
  - Atlas3_Darker #14: 24 clamp-ring bolts + 45-deg knee anchor bolts + subframe foot bolts.
  - Atlas3_Darker #30 (square hatches, also one on each gun pod), #24 (slatted vents), #37 (5x5 perforated floor grilles) on crescent aprons.
  - PanelingDarker #58: Crisp deck panel seams framing the square platform & radial crescent bays.
- Point 2 & 3 (Ammo Drum, Power Unit & Equipment Boxes):
  - Atlas4_Darker #5 (0.0, 0.1240, 1.0, 0.3027): Perforated steel bands wrapping the closed horizontal ammo drum!
  - Atlas3_Darker #24 (slatted rear vent), #37 (5x5 side perforated grilles), Decals #37 (DANGER HIGH VOLTAGE) on Power Unit!
  - Decals #39 (pressure gauge dial) & Atlas3_Darker #33 (access panels) on front/rear auxiliary equipment boxes!
- Point 10 (Clean Sentinel Radome; the pod-top sensor housing and its red LED went 2026-11-29):
  - PanelingColorable #58 + Atlas3_Colorable #1/#24/#31/#33 + Atlas2 #15 on widened Sentinel radome.
"""
import math
import random
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import common as C

# Exact verified UV boxes from se-dev-blender/references/atlas-regions.md
UV_A1_HAZARD_10   = (0.0100, 0.5190, 0.6900, 0.5996)   # Atlas1 #10 STRICTLY INSIDE [0.01, 0.69] (NEVER bleeds into #7 X!)
UV_A2_HAZARD_66   = (0.0005, 0.0005, 0.2495, 0.0493)   # Atlas2 #66 yellow / black, tileable along U; 1 px in from its edges
UV_A2_MAGNET_15   = (0.0,    0.6870, 0.2251, 0.8130)   # Atlas2 #15 DANGER STRONG MAGNETIC FIELD
UV_A2_AMMO_52     = (0.1646, 0.2881, 0.4058, 0.4028)   # Atlas2 #52 AMMUNITION
UV_A2_CMP_17      = (0.4131, 0.6899, 0.5869, 0.8130)   # Atlas2 #17 CAUTION MOVING PARTS (Keen: 112 x 79 mm)
UV_A2_RESTRICTED_23 = (0.3872, 0.6099, 0.5928, 0.6855)  # Atlas2 #23 RESTRICTED AREA
UV_A3_PLATE_34    = (0.7637, 0.2554, 0.8613, 0.4321)   # Atlas3 #34 two-pad plate, a corner screw pair on each pad
UV_DEC_HV_38      = (0.0034, 0.3125, 0.1846, 0.4648)   # Decals #38 high-voltage triangle
UV_DEC_WELD_55    = (0.0,    0.1392, 1.0,    0.1753)   # Decals #55 weld bead (also on Paneling*)
UV_A3_WINDOW_1    = (0.3823, 0.8154, 0.4941, 0.9966)   # Atlas3 #1 black window slot
UV_A3_PILL_20     = (0.0049, 0.4429, 0.0586, 0.6826)   # Atlas3 #20 tall black pill slot
UV_A3_HUBCAP_4    = (0.0088, 0.8218, 0.1772, 0.9902)   # Atlas3 #4 hub cap
UV_A3_DIMPLES_13  = (0.7554, 0.6909, 0.9326, 0.8091)   # Atlas3 #13 6-dimple plate (Sentinel plate corners!)
UV_A3_RIVET_14    = (0.9399, 0.7520, 0.9990, 0.8105)   # Atlas3 #14 round sunken bolt head
UV_A3_HEXTAB_16   = (0.0864, 0.6924, 0.1631, 0.8076)   # Atlas3 #16 tab with a hex socket bolt (head at v1)
UV_A3_VENT_24     = (0.6924, 0.4424, 0.8076, 0.6826)   # Atlas3 #24 slatted vent
UV_A3_HATCH_30    = (0.1919, 0.2544, 0.3706, 0.4336)   # Atlas3 #30 square hatch
UV_A3_LID_31      = (0.3799, 0.2559, 0.4951, 0.4312)   # Atlas3 #31 hinged lid
UV_A3_ACCESS_33   = (0.6245, 0.2544, 0.7505, 0.4331)   # Atlas3 #33 access panel
UV_A3_DIMPLES_46  = (0.2617, 0.0063, 0.3633, 0.1807)   # Atlas3 #46 6x10 dimple field
A3_46_COLS        = (546.5, 583.5, 621.0, 658.0, 695.0, 732.5)   # #46 hole column centres, px of 2048
UV_A4_TRAPS_1     = (0.0068, 0.6953, 0.9932, 0.7725)   # Atlas4 #1 alternating trapezoid pockets (Sentinel plate!)
UV_A4_BOLTROW_2   = (0.0,    0.5693, 1.0,    0.6689)   # Atlas4 #2 bolt-hole band (Sentinel radome base!)
UV_A4_PERF_5      = (0.0,    0.1240, 1.0,    0.3027)   # Atlas4 #5 perforated steel band (Sentinel ammo drum!)
UV_DEC_BOLT_4     = (0.0957, 0.9722, 0.1230, 0.9966)   # Decals #4 hex acorn nut
UV_DEC_HV_37      = (0.0,    0.4687, 0.3067, 0.6875)   # Decals #37 DANGER HIGH VOLTAGE
UV_DEC_GAUGE_39   = (0.1875, 0.3125, 0.3442, 0.4688)   # Decals #39 pressure gauge 0-6 bar
UV_DEC_SEAM_54    = (0.0,    0.1929, 1.0,    0.2065)   # Paneling* #54 groove seam (Sentinel's radome seams, 28.5 mm)
UV_DEC_SEAM_58    = (0.0,    0.0073, 1.0,    0.0239)   # Paneling* #58 classic panel seam
UV_DEC_DOUBLE_61  = (0.0,    0.0073, 1.0,    0.0552)   # Paneling* #61 bevel strip + seam (57+58)


def _new_decal_obj(bm, name, col, mat_name, part_tag):
    C.sort_bm_faces(bm)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    ob["part"] = part_tag
    ob.visible_shadow = False
    mat = bpy.data.materials.get(mat_name)
    if mat:
        me.materials.append(mat)
    return ob


def _add_flat_quad(bm, uvl, center, right, up, w, h, uv_box, rot_deg=0.0):
    u0, v0, u1, v1 = uv_box
    r = Vector(right).normalized()
    u = Vector(up).normalized()
    if rot_deg:
        a = math.radians(rot_deg)
        ca, sa = math.cos(a), math.sin(a)
        r, u = r * ca + u * sa, -r * sa + u * ca
    c = Vector(center)
    hw, hh = 0.5 * w, 0.5 * h
    pts = [c - r * hw - u * hh, c + r * hw - u * hh, c + r * hw + u * hh, c - r * hw + u * hh]
    uvs = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    vs = [bm.verts.new(p) for p in pts]
    f = bm.faces.new(vs)
    for l, uv in zip(f.loops, uvs):
        l[uvl].uv = uv
    return f


def _add_cut_quad(bm, uvl, center, right, up, w, h, uv_box, windows, tri=False):
    """Flat decal quad with windows cut out of it, for a decal that has to sit inside another: decals write no
    depth, so stacked ones draw in no set order. Lay the inner decal in the window at the same offset. windows are
    (fu0, fv0, fu1, fv1), fractions of the quad from its bottom left corner along right and up; with tri, each
    window is the triangle on its bottom edge with its apex at the top middle (a warning triangle), and the quad
    keeps the two corners beside it. Returns at(fu, fv), the point on the quad there."""
    r, u = Vector(right).normalized(), Vector(up).normalized()
    o = Vector(center) - r * (0.5 * w) - u * (0.5 * h)
    U0, V0, U1, V1 = uv_box
    at = lambda fu, fv: o + r * (fu * w) + u * (fv * h)

    def face(pts):
        f = bm.faces.new([bm.verts.new(at(fu, fv)) for fu, fv in pts])
        for lp, (fu, fv) in zip(f.loops, pts):
            lp[uvl].uv = (U0 + (U1 - U0) * fu, V0 + (V1 - V0) * fv)

    us = sorted({0.0, 1.0} | {c for wd in windows for c in (wd[0], wd[2])})
    vs = sorted({0.0, 1.0} | {c for wd in windows for c in (wd[1], wd[3])})
    for a, b in zip(us, us[1:]):
        for c, e in zip(vs, vs[1:]):
            hit = [wd for wd in windows if wd[0] < 0.5 * (a + b) < wd[2] and wd[1] < 0.5 * (c + e) < wd[3]]
            if not hit:
                face([(a, c), (b, c), (b, e), (a, e)])
            elif tri:
                m = 0.5 * (a + b)
                face([(a, c), (m, e), (a, e)])
                face([(b, c), (b, e), (m, e)])
    return at


def _add_arc_slot_decal(bm, uvl, x, sx, zc, r, w, arc_deg, uv_box, step_deg=3.0):
    """Pill-shaped atlas slot bent along an arc round the x axis, in the plane x, facing the turret
    centre. The pill's round ends keep their shape (width / 2 of arc each); only its middle stretches."""
    u0, v0, u1, v1 = uv_box
    cap_v = 0.5 * (u1 - u0)                # square atlas: each round end is half the pill's width tall
    a0, a1 = (math.radians(a) for a in arc_deg)
    L, cap = (a1 - a0) * r, 0.5 * w
    n = max(2, int(math.degrees(a1 - a0) / step_deg))
    angs = sorted({a0 + (a1 - a0) * k / n for k in range(n + 1)} | {a0 + cap / r, a1 - cap / r})

    def v_at(a):
        s = (a - a0) * r
        if s <= cap:
            return v0 + cap_v * s / cap
        if s >= L - cap:
            return v1 - cap_v * (L - s) / cap
        return v0 + cap_v + (v1 - v0 - 2.0 * cap_v) * (s - cap) / (L - 2.0 * cap)

    def pt(rr, a):
        return Vector((x, rr * math.cos(a), zc + rr * math.sin(a)))

    ri, ro = r - 0.5 * w, r + 0.5 * w
    for a, b in zip(angs[:-1], angs[1:]):
        corners = [(ri, a, u0), (ro, a, u1), (ro, b, u1), (ri, b, u0)]
        if sx > 0:
            corners.reverse()              # wind so the face looks back at the turret centre
        f = bm.faces.new([bm.verts.new(pt(rr, aa)) for rr, aa, _ in corners])
        for l, (rr, aa, uu) in zip(f.loops, corners):
            l[uvl].uv = (uu, v_at(aa))


def _cyl_pt(r, ang_from_front, z):
    return Vector((r * math.sin(ang_from_front), -r * math.cos(ang_from_front), z))


def _add_cyl_grid_quad(bm, uvl, r, ang_c, z_c, w_arc, h, uv_box, n_u=6):
    u0, v0, u1, v1 = uv_box
    da = w_arc / r
    a0 = ang_c - 0.5 * da
    z0, z1 = z_c - 0.5 * h, z_c + 0.5 * h
    bot_v, top_v = [], []
    for i in range(n_u + 1):
        t = i / n_u
        a = a0 + t * da
        bot_v.append(bm.verts.new(_cyl_pt(r, a, z0)))
        top_v.append(bm.verts.new(_cyl_pt(r, a, z1)))
    for i in range(n_u):
        t0, t1 = i / n_u, (i + 1) / n_u
        ua, ub = u0 + t0 * (u1 - u0), u0 + t1 * (u1 - u0)
        f = bm.faces.new((bot_v[i], bot_v[i + 1], top_v[i + 1], top_v[i]))
        for l, uv in zip(f.loops, [(ua, v0), (ub, v0), (ub, v1), (ua, v1)]):
            l[uvl].uv = uv


def _radome_wall_panel(bm, uvl, r, n_seg, ang_c, z_c, w, h, uv_box, lift):
    """A decal on the n_seg-sided radome wall (vertex radius r, a vertex every 360 / n_seg deg from the front), split
    at the facet corners so each piece lies flat in its facet, lift off it."""
    step = 2.0 * math.pi / n_seg
    u0, v0, u1, v1 = uv_box
    t0, t1 = ang_c - 0.5 * w / r, ang_c + 0.5 * w / r
    cuts = sorted({t0, t1} | {k * step for k in range(math.floor(t0 / step) + 1, math.ceil(t1 / step))})
    for a, b in zip(cuts, cuts[1:]):
        k = math.floor(0.5 * (a + b) / step)
        ca, cb = _cyl_pt(r, k * step, 0.0), _cyl_pt(r, (k + 1) * step, 0.0)
        n = Vector((math.sin((k + 0.5) * step), -math.cos((k + 0.5) * step), 0.0))
        pt = lambda t, z: ca.lerp(cb, (t - k * step) / step) + Vector((0.0, 0.0, z)) + n * lift
        ua, ub = (u0 + (u1 - u0) * (t - t0) / (t1 - t0) for t in (a, b))
        z0, z1 = z_c - 0.5 * h, z_c + 0.5 * h
        f = bm.faces.new([bm.verts.new(p) for p in (pt(a, z0), pt(b, z0), pt(b, z1), pt(a, z1))])
        for lp, uv in zip(f.loops, ((ua, v0), (ub, v0), (ub, v1), (ua, v1))):
            lp[uvl].uv = uv


def _radome_seams(col, d):
    """Sentinel's radome seams (owner, 2026-11-30: "do some simple radome seams like the sentinel turret has") in
    Sentinel's strip, Paneling #54 at 28.5 mm: a crown seam where the shell's mesh groove was, a ring round the dome
    top at 43 % of the radius, side seams at +-90 deg and the rear one at 180 (owner: keep it) from the wall's foot to
    the crown seam, and dome seams at +-40 deg from the crown seam to the top ring. Every face lies in one facet of
    the shell. V1 points to +angle on the meridians and up on the rings. A stem ends in a point on the centre line of
    the ring it meets and lies 1 mm over it (se-dev-blender atlas-regions, "Joins and ends")."""
    import build_upper_turret as U
    n_seg = U.RADOME_SEGS
    step = 2.0 * math.pi / n_seg
    R, z_pt, z_seam = d["radome_r"], d["z_plate_top"], d["z_radome_seam"]
    rings = U.radome_dome_rings(d)
    off, off2, hw = 0.0022, 0.0032, 0.01425
    _, v0, _, v1 = UV_DEC_SEAM_54
    vm = 0.5 * (v0 + v1)
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.verify()
    wall = lambda z, k: _cyl_pt(R, k * step, z)
    vtx = lambda i, k: _cyl_pt(rings[i][0], k * step, rings[i][1])
    chord = lambda k: (wall(0.0, k + 1) - wall(0.0, k)).normalized()

    def face(pts, uvs, ang, lift):
        n = (pts[1] - pts[0]).cross(pts[2] - pts[0]).normalized()
        if n.dot(Vector((math.sin(ang), -math.cos(ang), 0.0))) + n.z < 0.0:
            n, pts, uvs = -n, pts[::-1], uvs[::-1]
        f = bm.faces.new([bm.verts.new(p + n * lift) for p in pts])
        for lp, uv in zip(f.loops, uvs):
            lp[uvl].uv = uv

    def ring(at, ta, tb):
        s = 0.0
        for k in range(n_seg):
            a0, b0, b1, a1 = at(k, ta), at(k + 1, ta), at(k + 1, tb), at(k, tb)
            L = (b0 - a0).length
            face([a0, b0, b1, a1], [(s * 0.5, v0), ((s + L) * 0.5, v0), ((s + L) * 0.5, v1), (s * 0.5, v1)],
                 (k + 0.5) * step, off)
            s += L

    def stem(path, halves, tip0=None, tip1=None):
        us = [0.0]
        for p, q in zip(path, path[1:]):
            us.append(us[-1] + 0.5 * (q - p).length)
        for sd, vo, ang in halves:
            for i in range(len(path) - 1):
                p, q = path[i], path[i + 1]
                face([p, p + sd * hw, q + sd * hw, q], [(us[i], vm), (us[i], vo), (us[i + 1], vo), (us[i + 1], vm)], ang, off2)
            for e, tip, ue, sg in ((path[0], tip0, us[0], -1.0), (path[-1], tip1, us[-1], 1.0)):
                if tip is not None:
                    face([e, e + sd * hw, tip], [(ue, vm), (ue, vo), (ue + sg * 0.5 * (tip - e).length, vm)], ang, off2)

    ring(lambda k, z: wall(z, k), z_seam - hw, z_seam + hw)
    L56 = math.hypot(rings[5][0] - rings[6][0], rings[5][1] - rings[6][1])
    tc = (rings[5][0] - 0.43 * R) / (rings[5][0] - rings[6][0])      # Sentinel: ring at 0.43 m on a 1.0 m radome
    ring(lambda k, t: vtx(5, k).lerp(vtx(6, k), t), tc - hw / L56, tc + hw / L56)
    for deg in (90.0, -90.0, 180.0):                                   # on corner lines: one half in each facet
        k = round(math.radians(deg) / step)
        stem([wall(z_pt + 0.197, k), wall(z_seam - hw, k)],
             [(-chord(k - 1), v0, (k - 0.5) * step), (chord(k), v1, (k + 0.5) * step)], tip1=wall(z_seam, k))
    for deg in (40.0, -40.0):                                          # inside one facet column
        th = math.radians(deg)
        k = math.floor(th / step)
        f = th / step - k
        on = lambda i: vtx(i, k).lerp(vtx(i, k + 1), f)
        on_wall = lambda z: wall(z, k).lerp(wall(z, k + 1), f)
        on_top = lambda t: on(5).lerp(on(6), t)
        stem([on_wall(z_seam + hw)] + [on(i) for i in range(6)] + [on_top(tc - hw / L56)],
             [(-chord(k), v0, (k + 0.5) * step), (chord(k), v1, (k + 0.5) * step)],
             tip0=on_wall(z_seam), tip1=on_top(tc))
    _new_decal_obj(bm, "Az_DecalRadomeSeams", col, "PanelingColorable", "AvengerAzimuth")


def _add_cyl_seamless_band(bm, uvl, r, z0, z1, uv_box, n_sides=64):
    """A tileable strip round an n_sides-gon (corner radius r) from z0 to z1: a whole number of repeats, as near
    the strip's own aspect as that allows, and a vertex wherever a repeat ends, so the pattern runs on unbroken
    all the way round (owner, 2026-11-29: "patterned seamlessly all the way around"). Returns the repeat count."""
    u0, v0, u1, v1 = uv_box
    cs = [Vector((r * math.cos(2.0 * math.pi * i / n_sides), r * math.sin(2.0 * math.pi * i / n_sides)))
          for i in range(n_sides + 1)]
    side = (cs[1] - cs[0]).length
    n = max(1, round(side * n_sides / ((z1 - z0) * (u1 - u0) / (v1 - v0))))
    T = side * n_sides / n
    ss = sorted({round(s, 9) for s in [i * side for i in range(n_sides + 1)] + [k * T for k in range(n + 1)]})
    vs = []
    for s in ss:
        i = min(int(s / side), n_sides - 1)
        p = cs[i].lerp(cs[i + 1], (s - i * side) / side)
        vs.append((bm.verts.new((p.x, p.y, z0)), bm.verts.new((p.x, p.y, z1))))
    for (sa, (ba, ta)), (sb, (bb, tb)) in zip(zip(ss, vs), zip(ss[1:], vs[1:])):
        k = math.floor(0.5 * (sa + sb) / T)
        ua, ub = (u0 + (s - k * T) / T * (u1 - u0) for s in (sa, sb))
        f = bm.faces.new((ba, bb, tb, ta))
        for l, uv in zip(f.loops, [(ua, v0), (ub, v0), (ub, v1), (ua, v1)]):
            l[uvl].uv = uv
    return n


def _add_flat_annulus_band(bm, uvl, r_in, r_out, z, uv_box, segs=48, u_repeats=6.0):
    """Lay a flat horizontal annular strip (e.g. Atlas4 #2 bolt-hole collar ring around radome base!)."""
    u0, v0, u1, v1 = uv_box
    vi, vo = [], []
    for i in range(segs + 1):
        a = 2.0 * math.pi * i / segs
        ca, sa = math.cos(a), math.sin(a)
        vi.append(bm.verts.new((r_in * ca, r_in * sa, z)))
        vo.append(bm.verts.new((r_out * ca, r_out * sa, z)))
    for i in range(segs):
        ua = u0 + (i / segs) * u_repeats * (u1 - u0)
        ub = u0 + ((i + 1) / segs) * u_repeats * (u1 - u0)
        f = bm.faces.new((vi[i], vo[i], vo[i + 1], vi[i + 1]))
        for l, uv in zip(f.loops, [(ua, v0), (ua, v1), (ub, v1), (ub, v0)]):
            l[uvl].uv = uv


def _add_drum_band(bm, uvl, x_c, width, r, z_c, uv_box, segs=36, u_repeats=3.0):
    """Wrap a perforated steel band (Atlas4 #5) cleanly around a horizontal X-axis drum!"""
    u0, v0, u1, v1 = uv_box
    x0, x1 = x_c - 0.5 * width, x_c + 0.5 * width
    vl, vr = [], []
    for i in range(segs + 1):
        a = 2.0 * math.pi * i / segs
        y = r * math.cos(a)
        z = z_c + r * math.sin(a)
        vl.append(bm.verts.new((x0, y, z)))
        vr.append(bm.verts.new((x1, y, z)))
    for i in range(segs):
        ua = u0 + (i / segs) * u_repeats * (u1 - u0)
        ub = u0 + ((i + 1) / segs) * u_repeats * (u1 - u0)
        f = bm.faces.new((vl[i], vr[i], vr[i + 1], vl[i + 1]))
        for l, uv in zip(f.loops, [(ua, v0), (ua, v1), (ub, v1), (ub, v0)]):
            l[uvl].uv = uv


def _add_bolt_ring_decal(bm, uvl, center, radius, count, size, axis='X+', uv_box=UV_DEC_BOLT_4, rng=None):
    cx, cy, cz = center
    for i in range(count):
        a = 2.0 * math.pi * i / count
        rot = rng.uniform(0, 360) if rng else 0.0
        if axis == 'X+':
            _add_flat_quad(bm, uvl, (cx, cy + radius * math.cos(a), cz + radius * math.sin(a)),
                           (0, 1, 0), (0, 0, 1), size, size, uv_box, rot_deg=rot)
        elif axis == 'X-':
            _add_flat_quad(bm, uvl, (cx, cy + radius * math.cos(a), cz + radius * math.sin(a)),
                           (0, -1, 0), (0, 0, 1), size, size, uv_box, rot_deg=rot)
        elif axis == 'Y+':
            _add_flat_quad(bm, uvl, (cx + radius * math.cos(a), cy, cz + radius * math.sin(a)),
                           (-1, 0, 0), (0, 0, 1), size, size, uv_box, rot_deg=rot)
        elif axis == 'Y-':
            _add_flat_quad(bm, uvl, (cx + radius * math.cos(a), cy, cz + radius * math.sin(a)),
                           (1, 0, 0), (0, 0, 1), size, size, uv_box, rot_deg=rot)
        elif axis == 'Z+':
            _add_flat_quad(bm, uvl, (cx + radius * math.cos(a), cy + radius * math.sin(a), cz),
                           (1, 0, 0), (0, 1, 0), size, size, uv_box, rot_deg=rot)


DECK_SEAM_RI = 1.50                 # inner plate course round the azimuth body (owner, 2026-12-01)
DECK_SEAM_R0 = 1.95                 # inner disc / outer plates; the outer ring is the clamp band edge (turntable_r_inner)
DECK_SEAM_W = 0.016
DECK_PART_CLEAR = 0.034             # seam centre line to a part on the deck: half the seam, a weld's leg, 4 mm
DECAL_MATS = ("Atlas", "Paneling", "Decals", "ButtonsAtlas", "TextAtlas")   # decal material prefixes (build_welds.DEC)
DECK_TAB_W, DECK_TAB_L = 0.042, 0.061   # corner hex-bolt tabs (Keen's large-grid median, 61 x 42 mm)
DECK_TAB_INSET = 0.045              # tab centre line to the radial seam's centre line
DECK_VENT_DEG = (75, 105, 195, 225, 315, 345)     # plate centres (seams at 0 + 30k)
DECK_VENT_GAP = 0.079               # plate seam edge to vent frame edge, the same on all four sides
DECK_VENT_FRAME_W = 0.040           # Paneling #61 double strip
DECK_VENT_INSET = 0.017             # frame inside edge to the dimple field
AZ_DRIVE_DEG = (45.0, 135.0)        # azimuth drives: centred in these outer deck plates
AZ_DRIVE_HALF = 0.28                # half width of a drive's square base flange


def az_drive_centres(d):
    """(x, y, angle) of each azimuth drive: mid-plate between the deck's two seam rings."""
    rc = 0.5 * (DECK_SEAM_R0 + d["turntable_r_inner"])
    return [(rc * math.cos(math.radians(a)), rc * math.sin(math.radians(a)), math.radians(a)) for a in AZ_DRIVE_DEG]


def _under_drive(d, x, y, margin=0.03):
    for cx, cy, a in az_drive_centres(d):
        u = (x - cx) * math.cos(a) + (y - cy) * math.sin(a)
        v = -(x - cx) * math.sin(a) + (y - cy) * math.cos(a)
        if abs(u) < AZ_DRIVE_HALF + margin and abs(v) < AZ_DRIVE_HALF + margin:
            return True
    return False


def _deck_clear_fn(col, z_deck):
    """clear(x, y, margin): True where nothing stands on the deck at (x, y) within margin of it. Looks at the
    solid faces of every part in col except the coin and deck themselves and the plinth; welds and the decals
    on a part's feet lie within a weld's leg of the part, so DECK_PART_CLEAR keeps a seam off them too."""
    dg = bpy.context.evaluated_depsgraph_get()
    P, T = [], []
    for o in list(col.all_objects):
        if o.type != 'MESH' or o.name.startswith(("Az_Coin", "Base_")):
            continue
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        mats = [m.name if m else "" for m in me.materials]
        b0 = len(P)
        P += [ev.matrix_world @ v.co for v in me.vertices]
        T += [tuple(b0 + i for i in p.vertices) for p in me.polygons
              if not (mats[p.material_index] if p.material_index < len(mats) else "").startswith(DECAL_MATS)]
        ev.to_mesh_clear()
    bvh = BVHTree.FromPolygons(P, T)
    up = Vector((0.0, 0.0, 1.0))

    def clear(x, y, margin=DECK_PART_CLEAR):
        p = Vector((x, y, z_deck + 0.003))
        return bvh.ray_cast(p, up, 0.03)[0] is None and bvh.find_nearest(p, margin)[0] is None
    return clear


def _deck_radial(bm, uvl, a, ra, rb, z, clear):
    """Radial deck seam (#58) at angle a from ring ra to ring rb, V1 counter-clockwise seen from above. Cut into
    2.5 cm steps; runs of steps clear() passes are laid, and where a run reaches a ring it ends in a point on that
    ring's centre line (se-dev-blender atlas-regions, "Joins and ends"). z: 1 mm over the rings."""
    _, sv0, _, sv1 = UV_DEC_SEAM_58
    hw = 0.5 * DECK_SEAM_W
    e = Vector((math.cos(a), math.sin(a), 0.0))
    t, Z = Vector((-e.y, e.x, 0.0)), Vector((0.0, 0.0, z))
    r_s, r_e = ra + hw, rb - hw
    n = max(1, math.ceil((r_e - r_s) / 0.025))
    rs = [r_s + (r_e - r_s) * k / n for k in range(n + 1)]
    ok = [clear(*(e * (0.5 * (rs[k] + rs[k + 1]))).xy) for k in range(n)]

    def face(pts, uvs):
        if (pts[1] - pts[0]).cross(pts[2] - pts[0]).z < 0.0:
            pts, uvs = pts[::-1], uvs[::-1]
        f = bm.faces.new([bm.verts.new(p) for p in pts])
        for lp, uv in zip(f.loops, uvs):
            lp[uvl].uv = uv

    k = 0
    while k < n:
        if not ok[k]:
            k += 1
            continue
        j = k
        while j + 1 < n and ok[j + 1]:
            j += 1
        p0, p1 = e * rs[k] + Z, e * rs[j + 1] + Z
        face([p0 - t * hw, p1 - t * hw, p1 + t * hw, p0 + t * hw],
             [(rs[k] * 0.5, sv0), (rs[j + 1] * 0.5, sv0), (rs[j + 1] * 0.5, sv1), (rs[k] * 0.5, sv1)])
        k = j + 1
    for idx, r_b, r_t in ((0, r_s, ra), (-1, r_e, rb)):
        if ok[idx]:
            p = e * r_b + Z
            face([p - t * hw, p + t * hw, e * r_t + Z], [(r_b * 0.5, sv0), (r_b * 0.5, sv1), (r_t * 0.5, 0.5 * (sv0 + sv1))])


def _add_deck_plating(bm_s, uv_s, bm_a, uv_a, z, d, col):
    """Turntable deck plates in two courses: three seam rings, 12 radial seams across each course, a hex-bolt
    tab in each plate corner, and framed dimple vents in six outer plates. The inner course (owner, 2026-12-01)
    runs round the azimuth body, so its seams and tabs stop short of anything standing on the deck. Seam rule:
    V1 points outward on rings, counter-clockwise (seen from above) on radials, which line up across the courses."""
    s0, sv0, s1, sv1 = UV_DEC_SEAM_58
    hw = 0.5 * DECK_SEAM_W
    clear = _deck_clear_fn(col, z - 0.0015)

    def quad(bm, uvl, pts, uvs):
        f = bm.faces.new([bm.verts.new(p) for p in pts])
        for l, uv in zip(f.loops, uvs):
            l[uvl].uv = uv

    rings = (DECK_SEAM_RI, DECK_SEAM_R0, d["turntable_r_inner"])
    for r in rings:
        n = 192 if r == DECK_SEAM_RI else 96
        for i in range(n):
            a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
            if r == DECK_SEAM_RI and not all(clear(r * math.cos(a), r * math.sin(a)) for a in (a0, 0.5 * (a0 + a1), a1)):
                continue
            ua, ub = 8.0 - r * a0 * 0.5, 8.0 - r * a1 * 0.5     # U runs clockwise so V1 can point out
            c0, s_0, c1, s_1 = math.cos(a0), math.sin(a0), math.cos(a1), math.sin(a1)
            quad(bm_s, uv_s, [((r - hw) * c0, (r - hw) * s_0, z), ((r + hw) * c0, (r + hw) * s_0, z),
                              ((r + hw) * c1, (r + hw) * s_1, z), ((r - hw) * c1, (r - hw) * s_1, z)],
                 [(ua, sv0), (ua, sv1), (ub, sv1), (ub, sv0)])
    for k in range(12):
        for ra, rb in zip(rings, rings[1:]):
            _deck_radial(bm_s, uv_s, math.radians(30 * k), ra, rb, z + 0.001, clear)

    # A hex-bolt tab (Atlas3 #16) in each plate corner (outer course: owner, 2026-11-29; inner: 2026-12-01), by
    # Keen's rule: long axis square to the ring seam, flat end 5 mm off it, head pointing into the plate.
    zb = z + 0.0005
    tw, tl, te, ti = DECK_TAB_W, DECK_TAB_L, 0.005, DECK_TAB_INSET
    for r_in, r_out in zip(rings, rings[1:]):
        for k in range(12):
            for th, sg in ((math.radians(30 * k), 1), (math.radians(30 * k + 30), -1)):   # the plate's two radial seams
                for r_edge, out in ((r_in + hw + te, 1), (r_out - hw - te, -1)):
                    rc = r_edge + out * 0.5 * tl
                    a = th + sg * math.asin(ti / rc)
                    e = Vector((math.cos(a), math.sin(a), 0.0))
                    sd = Vector((-e.y, e.x, 0.0))
                    if _under_drive(d, e.x * rc, e.y * rc):
                        continue
                    if r_in == DECK_SEAM_RI and not all(clear(*(e * rc + q).xy, 0.026) for q in
                                                        (Vector(), e * 0.03, -e * 0.03, sd * 0.021, -sd * 0.021)):
                        continue
                    up = e * out
                    _add_flat_quad(bm_a, uv_a, (e.x * rc, e.y * rc, zb), up.cross(Vector((0, 0, 1))), up, tw, tl,
                                   UV_A3_HEXTAB_16)
    _add_deck_vents(bm_s, uv_s, bm_a, uv_a, z, d, quad)


def _add_deck_vents(bm_s, uv_s, bm_a, uv_a, z, d, quad):
    """Dimple-field vents (Atlas3 #46) in six outer plates, each framed by the Paneling #61 double strip with
    mitred corners. The frame keeps the same gap to the plate's seams on all four sides, so its sides run
    parallel to the radial seams. Frame V1 points to the outside of the outline all round."""
    hw, fw, half = 0.5 * DECK_SEAM_W, DECK_VENT_FRAME_W, math.radians(15.0)
    ro_o = d["turntable_r_inner"] - hw - DECK_VENT_GAP; ro_i = ro_o - fw    # outer arc: outside, inside edge
    ri_o = DECK_SEAM_R0 + hw + DECK_VENT_GAP; ri_i = ri_o + fw              # inner arc
    do, di = hw + DECK_VENT_GAP, hw + DECK_VENT_GAP + fw                    # sides: distance off the seam line
    r0, r1, dh = ri_i + DECK_VENT_INSET, ro_i - DECK_VENT_INSET, di + DECK_VENT_INSET
    phi = lambda r, dd: half - math.asin(dd / r)    # half angle at radius r inside lines dd off both seams
    P = lambda r, a: Vector((r * math.cos(a), r * math.sin(a), z))

    # Dimple columns repeat from the first column's centre to the last's, so the half holes join seamlessly.
    u0, v0, u1, v1 = UV_A3_DIMPLES_46
    cu = A3_46_COLS
    mpp = (r1 - r0) / ((v1 - v0) * 2048)
    rm = 0.5 * (r0 + r1)
    marg = (cu[0] - u0 * 2048) + (u1 * 2048 - cu[-1])
    reps = max(1, round((2 * phi(rm, dh) * rm / mpp - marg) / (cu[-1] - cu[0])))
    pcs = [(u0 * 2048, cu[0])] + [(cu[i], cu[i + 1]) for _ in range(reps) for i in range(5)] + [(cu[-1], u1 * 2048)]
    tot = sum(b - a for a, b in pcs)
    _, fv0, _, fv1 = UV_DEC_DOUBLE_61

    for adeg in DECK_VENT_DEG:
        ac = math.radians(adeg)
        acc, p0, p1 = 0.0, phi(r0, dh), phi(r1, dh)
        for pa, pb in pcs:                       # field: U clockwise, V radially out
            s0 = acc / tot; acc += pb - pa; s1 = acc / tot
            quad(bm_a, uv_a, [P(r0, ac + p0 * (1 - 2 * s0)), P(r0, ac + p0 * (1 - 2 * s1)),
                              P(r1, ac + p1 * (1 - 2 * s1)), P(r1, ac + p1 * (1 - 2 * s0))],
                 [(pa / 2048, v0), (pb / 2048, v0), (pb / 2048, v1), (pa / 2048, v1)])
        for r_in, r_out, sg in ((ro_i, ro_o, 1), (ri_i, ri_o, -1)):   # arcs: outer U clockwise, inner U ccw
            a_in, a_out, rc, n = phi(r_in, di), phi(r_out, do), 0.5 * (r_in + r_out), 32
            for i in range(n):
                t0, t1 = 1 - 2 * i / n, 1 - 2 * (i + 1) / n
                ai0, ai1, ao0, ao1 = (ac + sg * a_in * t0, ac + sg * a_in * t1,
                                      ac + sg * a_out * t0, ac + sg * a_out * t1)
                uu = [sg * (ac + sg * a_out - a) * rc * 0.5 for a in (ai0, ai1, ao1, ao0)]
                quad(bm_s, uv_s, [P(r_in, ai0), P(r_in, ai1), P(r_out, ao1), P(r_out, ao0)],
                     [(uu[0], fv0), (uu[1], fv0), (uu[2], fv1), (uu[3], fv1)])
        for side in (1, -1):                     # sides: straight, parallel to the plate's radial seam
            th = ac + side * half
            es = Vector((math.cos(th), math.sin(th), 0.0)); ts = Vector((-es.y, es.x, 0.0)) * side  # ts: outward
            pt = lambda l, dd: es * l - ts * dd + Vector((0.0, 0.0, z))
            ln = lambda r, dd: math.sqrt(r * r - dd * dd)
            ends = [(ln(ri_i, di), ln(ri_o, do)), (ln(ro_i, di), ln(ro_o, do))]   # (inside, outside) per end
            (li0, lo0), (li1, lo1) = ends if side > 0 else ends[::-1]    # U radially out on +, in on -
            quad(bm_s, uv_s, [pt(li0, di), pt(li1, di), pt(lo1, do), pt(lo0, do)],
                 [(side * li0 * 0.5, fv0), (side * li1 * 0.5, fv0), (side * lo1 * 0.5, fv1), (side * lo0 * 0.5, fv1)])


def _lay_strip(bm, uvl, rows, uv_v, u_of, n_ref):
    """Decal strip through rows of (v0 point, v1 point), turned end to end if its first face does not face
    n_ref (so U runs to the right of V). u_of(s, total) gives U at distance s along the strip's centre line."""
    (a0, a1), (b0, _) = rows[0], rows[1]
    if (b0 - a0).cross(a1 - a0).dot(n_ref) < 0.0:
        rows = rows[::-1]
    mids = [0.5 * (p + q) for p, q in rows]
    acc = [0.0]
    for m0, m1 in zip(mids[:-1], mids[1:]):
        acc.append(acc[-1] + (m1 - m0).length)
    v0, v1 = uv_v
    vs = [(bm.verts.new(p), bm.verts.new(q)) for p, q in rows]
    for k in range(len(rows) - 1):
        ua, ub = u_of(acc[k], acc[-1]), u_of(acc[k + 1], acc[-1])
        f = bm.faces.new((vs[k][0], vs[k + 1][0], vs[k + 1][1], vs[k][1]))
        for lp, uv in zip(f.loops, ((ua, v0), (ub, v0), (ub, v1), (ua, v1))):
            lp[uvl].uv = uv


def ring_seam(bm, uvl, center, axis, r, t, toward, segs, gap=None):
    """Panel seam (#58) round a C.add_lathe solid at t along its axis, on the same facets, 1.5 mm proud, V1 towards
    toward (+1 or -1 along the axis: the model's rule is V1 towards the cap the seam marks). gap: an arc of angles
    (a0, a1) to leave out, where a part sits on the solid; the seam then runs from a1 round to a0, its ends cut on
    the facets' chords."""
    hw = 0.5 * DECK_SEAM_W
    _, sv0, _, sv1 = UV_DEC_SEAM_58
    if gap is None:
        rows = [tuple(Vector(C.lathe_pt(center, axis, r + 0.0015, t + q * hw * toward, 2.0 * math.pi * i / segs)) for q in (-1, 1))
                for i in range(segs + 1)]
        n = Vector(C.lathe_pt((0, 0, 0), axis, 1.0, 0.0, 0.0))
    else:
        st = 2.0 * math.pi / segs
        a0, a1 = gap[1], gap[0] + 2.0 * math.pi

        def pt(a, q):
            i = math.floor(a / st)
            p0, p1 = (Vector(C.lathe_pt(center, axis, r + 0.0015, t + q * hw * toward, st * j)) for j in (i, i + 1))
            return p0.lerp(p1, a / st - i)
        angs = [a0] + [st * i for i in range(math.floor(a0 / st) + 1, math.ceil(a1 / st))
                       if a0 + 0.02 * st < st * i < a1 - 0.02 * st] + [a1]
        rows = [tuple(pt(a, q) for q in (-1, 1)) for a in angs]
        n = Vector(C.lathe_pt((0, 0, 0), axis, 1.0, 0.0, a0))
    _lay_strip(bm, uvl, rows, (sv0, sv1), lambda s, tot: 0.5 * s, n)


def _fine_steps(L):
    """Distances along a segment of length L: 5 mm steps within 2 cm of each end, 1 cm steps out to 4 cm,
    so a strip laid over a bevel follows it."""
    s = {0.0, L}
    for lim, st in ((0.02, 0.005), (0.04, 0.01)):
        for k in range(1, int(lim / st + 1e-6) + 1):
            s.update(v for v in (k * st, L - k * st) if 0.0 < v < L)
    return sorted(s)


def _framed_vent(bm_s, uv_s, bm_a, uv_a, c, ua, va, lu, lv, fw=0.03, inset=0.012):
    """Atlas3 #46 dimple field in a Paneling #61 frame with mitred corners: a rectangle centred on c, lu along ua
    by lv along va (ua x va is the outward normal). Frame V1 points out of the rectangle all round; the field's
    ten hole rows run across va and its columns repeat along ua, from the first column's centre to the last's."""
    n = ua.cross(va)
    _, fv0, _, fv1 = UV_DEC_DOUBLE_61
    for out, ho, ha in ((va, 0.5 * lv, 0.5 * lu), (ua, 0.5 * lu, 0.5 * lv), (-va, 0.5 * lv, 0.5 * lu), (-ua, 0.5 * lu, 0.5 * lv)):
        r, hi, ai = out.cross(n), ho - fw, ha - fw
        pts = [c + out * hi - r * ai, c + out * hi + r * ai, c + out * ho + r * ha, c + out * ho - r * ha]
        f = bm_s.faces.new([bm_s.verts.new(p) for p in pts])
        for lp, uv in zip(f.loops, ((-0.5 * ai, fv0), (0.5 * ai, fv0), (0.5 * ha, fv1), (-0.5 * ha, fv1))):
            lp[uv_s].uv = uv
    u0, v0, u1, v1 = UV_A3_DIMPLES_46
    cu, lu_f, hv = A3_46_COLS, lu - 2.0 * (fw + inset), 0.5 * lv - fw - inset
    mpp = 2.0 * hv / ((v1 - v0) * 2048)
    marg = (cu[0] - u0 * 2048) + (u1 * 2048 - cu[-1])
    reps = max(1, round((lu_f / mpp - marg) / (cu[-1] - cu[0])))
    pcs = [(u0 * 2048, cu[0])] + [(cu[i], cu[i + 1]) for _ in range(reps) for i in range(5)] + [(cu[-1], u1 * 2048)]
    tot, acc = sum(b - a for a, b in pcs), 0.0
    for pa, pb in pcs:
        sa = -0.5 * lu_f + lu_f * acc / tot
        acc += pb - pa
        sb = -0.5 * lu_f + lu_f * acc / tot
        f = bm_a.faces.new([bm_a.verts.new(p) for p in (c + ua * sa - va * hv, c + ua * sb - va * hv,
                                                         c + ua * sb + va * hv, c + ua * sa + va * hv)])
        for lp, uv in zip(f.loops, ((pa / 2048, v0), (pb / 2048, v0), (pb / 2048, v1), (pa / 2048, v1))):
            lp[uv_a].uv = uv


def build_upper_decals(col, d):
    """Keen decals on the radome, radome plate, coin and gun pods (the azimuth body lays its own)."""
    for pfx in ("Az_Decal", "ElL_Decal", "ElR_Decal"):
        C.clear_collection_objects(col, prefix=pfx)

    rng = random.Random(2026)
    z_ct = d["z_coin_top"]          # -1.070
    zp = d["z_pivot"]               # +0.300
    z_pb = d["z_plate_bot"]         # +0.920
    z_pt = d["z_plate_top"]         # +1.160
    r_rad = d["radome_r"] + 0.0022  # +2.2 mm off the 1.16 m radome wall
    r_sk = d["radome_skirt_r"]      # 1.185
    r_out = d["turntable_r_out"]    # 2.74
    phx, phy, pch = d["plate_half_x"], d["plate_half_y"], d["plate_chamfer"]

    # ------------------------------------------------------------------
    # 1. WIDENED SENTINEL-STYLE RADOME DECALS (Point 7 & 10)
    # ------------------------------------------------------------------
    _radome_seams(col, d)
    bm_ra3c  = bmesh.new(); uv_r3 = bm_ra3c.loops.layers.uv.verify()

    # Flush Sentinel-style Atlas3_Colorable panels. The owner cut the radome to three (2026-12-01: "too many decals
    # on the radome"): both vents, the MAGNET sign and the sweep's square hatch came off; `_radome_wall_panel` lays
    # a panel by the sweep's rule if one comes back.
    _add_cyl_grid_quad(bm_ra3c, uv_r3, r_rad + 0.0006, math.radians(-42.0),  z_pt + 1.04, 0.17, 0.28, UV_A3_WINDOW_1,  n_u=3)
    _add_cyl_grid_quad(bm_ra3c, uv_r3, r_rad + 0.0006, math.radians(-160.0), z_pt + 0.80, 0.26, 0.38, UV_A3_LID_31,    n_u=4)
    _add_cyl_grid_quad(bm_ra3c, uv_r3, r_rad + 0.0006, math.radians(108.0),  z_pt + 0.88, 0.26, 0.36, UV_A3_ACCESS_33, n_u=4)

    _new_decal_obj(bm_ra3c,  "Az_DecalRadomePanels", col, "Atlas3_Colorable",  "AvengerAzimuth")

    # ------------------------------------------------------------------
    # 2. WIDENED OCTAGONAL PLATE TRAPEZOID POCKETS, CORNER DIMPLES & DRUM BANDS (Points 3 & 7!)
    # ------------------------------------------------------------------
    bm_a4d  = bmesh.new(); uv_4d = bm_a4d.loops.layers.uv.verify()
    bm_ca3  = bmesh.new(); uv_c3 = bm_ca3.loops.layers.uv.verify()
    bm_haz  = bmesh.new(); uv_hz = bm_haz.loops.layers.uv.verify()

    z_pm = 0.5 * (z_pb + z_pt)       # +1.04
    # 4 main flats: Atlas4_Darker #1 trapezoid pockets laid as on Sentinel's plate (Prev_El_DecalPlateTrim),
    # scaled by flat length: the whole 4-pocket strip, a 6 mm gap, then its first pocket once more (owner,
    # 2026-11-29: 4+1). Sentinel: flat 1.678 m, strip 1.214 x 0.095 m, single 0.292 m.
    sc = 2.0 * (phx - pch) / 1.678
    l4, l1, gap, h_tr = 1.214 * sc, 0.292 * sc, 0.006 * sc, 0.095 * sc
    u0, v0, u1, v1 = UV_A4_TRAPS_1
    uv_one = (u0, v0, 0.2441, v1)
    span = l4 + gap + l1
    for ctr, r_v in [
        ((0.0, -(phy + 0.0022), z_pm), ( 1,  0, 0)),
        ((0.0,  (phy + 0.0022), z_pm), (-1,  0, 0)),
        (( (phx + 0.0022), 0.0, z_pm), ( 0,  1, 0)),
        ((-(phx + 0.0022), 0.0, z_pm), ( 0, -1, 0)),
    ]:
        c, r = Vector(ctr), Vector(r_v)
        _add_flat_quad(bm_a4d, uv_4d, c + r * (-0.5 * span + 0.5 * l4), r_v, (0, 0, 1), l4, h_tr, UV_A4_TRAPS_1)
        _add_flat_quad(bm_a4d, uv_4d, c + r * (0.5 * span - 0.5 * l1), r_v, (0, 0, 1), l1, h_tr, uv_one)

    # 4 chamfered corner faces of the octagonal plate: Atlas3_Darker #13 6-dimple pads (exact Sentinel style!)
    d_ch = (phx + phy - pch) * 0.5 + 0.0022
    s2 = 1.0 / math.sqrt(2.0)
    for sx, sy in ((1, -1), (1, 1), (-1, 1), (-1, -1)):
        cx_c, cy_c = sx * d_ch, sy * d_ch
        # Tangent along chamfer face (right vector when viewed from outside)
        nx, ny = sx * s2, sy * s2
        rx, ry = -ny, nx
        _add_flat_quad(bm_ca3, uv_c3, (cx_c, cy_c, z_pm), (rx, ry, 0), (0, 0, 1), 0.24, 0.14, UV_A3_DIMPLES_13)

    # Bolt-hole collar ring around widened radome base on top of Az_Plate (Atlas4_Darker #2!)
    _add_flat_annulus_band(bm_a4d, uv_4d, r_sk + 0.005, r_sk + 0.085, z_pt + 0.0022, UV_A4_BOLTROW_2, segs=48, u_repeats=8.0)

    # ------------------------------------------------------------------
    # 4. FIXED AZIMUTH COIN RIM HAZARD BAND & RICH INTEGRATED DECK DECALS (Points 8 & 9!)
    # ------------------------------------------------------------------
    # (a) Coin rim hazard band, yellow and black (owner, 2026-11-29), on the coin's 64 flat sides so no chord dips
    # inside the rim.
    print("COIN hazard repeats", _add_cyl_seamless_band(bm_haz, uv_hz, r_out + 0.0025, z_ct - 0.145, z_ct - 0.068,
                                                        UV_A2_HAZARD_66))

    # (b) 24 crisp Atlas3_Darker #14 sunken bolt decals around outer Coin clamp ring
    # centred on the clamp band, between the deck's outer seam and the clamp ring's top edge (r_out - 0.055)
    r_rv = 0.5 * (d["turntable_r_inner"] + r_out - 0.055)
    _add_bolt_ring_decal(bm_ca3, uv_c3, (0.0, 0.0, z_ct + 0.022), r_rv, 24, size=0.062, axis='Z+', uv_box=UV_A3_RIVET_14, rng=rng)

    # (c) Deck plates: seam rings, radial seams, splice bolts and six perforated grilles (top of Az_CoinClampRing)
    bm_ds = bmesh.new(); uv_ds = bm_ds.loops.layers.uv.verify()
    _add_deck_plating(bm_ds, uv_ds, bm_ca3, uv_c3, z_ct + 0.0215, d, col)
    _new_decal_obj(bm_ds,   "Az_DecalDeckSeams",    col, "PanelingDarker", "AvengerAzimuth")

    _new_decal_obj(bm_a4d,  "Az_DecalPlateAndDrum", col, "Atlas4_Darker", "AvengerAzimuth")
    _new_decal_obj(bm_haz,  "Az_DecalCoinHazard",   col, "Atlas2",        "AvengerAzimuth")
    _new_decal_obj(bm_ca3,  "Az_DecalCoinAndEquip", col, "Atlas3_Darker", "AvengerAzimuth")

    # ------------------------------------------------------------------
    # 5. GUN POD DECALS (on AvengerElevCenter; parts from build_pod_details)
    # ------------------------------------------------------------------
    import build_equipment as EQ
    import build_pod_details as PD
    from mathutils.bvhtree import BVHTree
    gx = d["gun_x"]
    yf = d["pod_y_front"]
    yb = d["pod_y_back"]
    hz = d["pod_half_z"]
    z_top = zp + hz
    x0, x1, _, _, _, _, _ = PD.pod_frame(d)
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    hw, Y = 0.5 * DECK_SEAM_W, Vector((0.0, 1.0, 0.0))
    _, sv0, _, sv1 = UV_DEC_SEAM_58
    # Hex-bolt tabs at the seams, by Keen's rule as on the deck, on the panel sides only (toward the front -1 or the
    # rear +1), none on the end bands or the outer face (split X).
    TAB_DIRS, TAB_FACES = ((1,), (-1, 1), (-1,)), ("top", "uoc", "uic", "loc", "bot")
    seam_miss = []

    for side, sx in (("L", 1), ("R", -1)):
        cx = sx * gx
        bm_pa3  = bmesh.new(); uv_p3 = bm_pa3.loops.layers.uv.verify()
        bm_pdec = bmesh.new(); uv_pd = bm_pdec.loops.layers.uv.verify()
        bm_ps   = bmesh.new(); uv_ps = bm_ps.loops.layers.uv.verify()
        W = lambda u, y, z, sx=sx: Vector((sx * u, y, z))
        F = {}
        for name, p0, p1 in PD.pod_faces(d):
            L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
            F[name] = (p0, p1, L, Vector((sx * (p1[1] - p0[1]) / L, 0.0, -(p1[0] - p0[0]) / L)))

        def fpt(name, s, y, lift=0.0015):
            p0, p1, L, n = F[name]
            t = s / L
            return W(p0[0] + (p1[0] - p0[0]) * t, y, p0[1] + (p1[1] - p0[1]) * t) + n * lift

        def fdir(name):
            p0, p1, L, _ = F[name]
            return Vector((sx * (p1[0] - p0[0]) / L, 0.0, (p1[1] - p0[1]) / L))

        # A: three ring seams (PanelingDarker #58), from the inner face's top edge round the outside to the bottom's
        # inner edge, V1 towards the rear. Every vertex is laid on the bevelled pod, 1.5 mm off it, so the strips
        # follow the bevels between the faces.
        bvh = BVHTree.FromObject(bpy.data.objects[f"El{side}_GunPod"], dg)
        sec = PD.pod_section(d)
        corners = sec[7 * (len(sec) // 8) - 1::-1]      # from the inner face's top round to the bottom's inner end
        for i_s, ys in enumerate(PD.POD_SEAMS):
            rows = []
            for (ua, za), (ub, zb) in zip(corners[:-1], corners[1:]):
                L = math.hypot(ub - ua, zb - za)
                steps = _fine_steps(L)
                for s in (steps if not rows else steps[1:]):
                    c = W(ua + (ub - ua) * s / L, ys, za + (zb - za) * s / L)
                    row = []
                    for p in (c - Y * hw, c + Y * hw):
                        hit, nor, _, dist = bvh.find_nearest(p)
                        if hit is None or dist > 0.03:
                            seam_miss.append((side, ys, tuple(round(q, 3) for q in p)))
                            hit, nor = p, Vector((0.0, 0.0, 1.0))
                        row.append(hit + nor * 0.0015)
                    rows.append(tuple(row))
            n_ref = bvh.find_nearest(rows[0][0])[1]
            _lay_strip(bm_ps, uv_ps, rows, (sv0, sv1), lambda s, tot: 0.5 * s, n_ref)
            for dirn in TAB_DIRS[i_s]:
                up = Vector((0.0, dirn, 0.0))
                yc = ys + dirn * (hw + 0.005 + 0.5 * DECK_TAB_L)
                for name in TAB_FACES:
                    for s in (0.045, F[name][2] - 0.045):
                        _add_flat_quad(bm_pa3, uv_p3, fpt(name, s, yc), up.cross(F[name][3]), up, DECK_TAB_W, DECK_TAB_L,
                                       UV_A3_HEXTAB_16)

        # B and D, on both panels (owner, 2026-11-29: the old middle panel doubled): framed dimple vents on both upper
        # chamfers, and a split X (Atlas3 #42) straight on the outer face, X_GAP inside the seams and the face's bevels.
        r_p, u_p, w_p = Vector((0.0, sx, 0.0)), Vector((0.0, 0.0, 1.0)), Vector((sx, 0.0, 0.0))
        (_, z_o0), (_, z_o1), _, _ = F["out"]
        for y0, y1 in zip(PD.POD_SEAMS[:-1], PD.POD_SEAMS[1:]):
            yp = 0.5 * (y0 + y1)
            for name, sgn in (("uoc", 1.0), ("uic", -1.0)):
                va = fdir(name) * sgn                   # across the chamfer, up towards the top
                n = F[name][3]
                _framed_vent(bm_ps, uv_ps, bm_pa3, uv_p3, fpt(name, 0.5 * F[name][2], yp), va.cross(n), va, 0.32, 0.24)
            EQ._x_panel(bm_pa3, uv_p3, W(x1, yp, zp), r_p, u_p, w_p, 0.0, 0.5 * (y1 - y0) - hw, z_o0 + 0.009 - zp,
                        z_o1 - 0.009 - zp)
        # (Gone, owner 2026-11-29, for the second panel: the hatch decal and its AMMUNITION label, CAUTION MOVING
        # PARTS and the two status lamps.)

        # I: two bolts on each lifting eye's base.
        zb_top = z_top + PD.EYE_BASE[2] + 0.0015
        for du in (-PD.EYE_U - 0.032, -PD.EYE_U + 0.032, PD.EYE_U - 0.032, PD.EYE_U + 0.032):
            _add_flat_quad(bm_pdec, uv_pd, W(gx + du, PD.EYE_Y, zb_top), (1, 0, 0), (0, 1, 0), 0.024, 0.024, UV_DEC_BOLT_4,
                           rot_deg=rng.uniform(0, 360))

        # Two slatted vents (#24) under the front panel, along the pod (owner, 2026-12-01).
        yv = 0.5 * (PD.POD_SEAMS[0] + PD.POD_SEAMS[1])
        for du in (-0.075, 0.075):
            _add_flat_quad(bm_pa3, uv_p3, Vector((cx + du, yv, zp - hz - 0.0015)), (1, 0, 0), (0, -1, 0), 0.11, 0.23,
                           UV_A3_VENT_24)

        # Mantlet: a ring seam round the cone 15 cm behind its front, V1 forward (owner, 2026-12-01). The cone is flat
        # between its 48 vertex lines, so each row sits on one, lifted 1.5 mm off both facets beside it.
        rb, rf, y_mf = d["mantlet_cone"]
        y_mb = yf + d["mantlet_well"][1] + 0.005
        ym, segs = y_mf + 0.15, 48
        lift = 0.0015 / math.cos(math.pi / segs)
        bm_ms = bmesh.new(); uv_ms = bm_ms.loops.layers.uv.verify()
        rows = []
        for k in range(segs + 1):
            a = 2.0 * math.pi * k / segs
            rad = Vector((math.cos(a), 0.0, math.sin(a)))
            rows.append(tuple(Vector((cx, y, d["gun_z"])) + rad * (rb + (rf - rb) * (y - y_mb) / (y_mf - y_mb) + lift)
                              for y in (ym + hw, ym - hw)))
        _lay_strip(bm_ms, uv_ms, rows, (sv0, sv1), lambda s, tot: 0.5 * s, Vector((1.0, 0.0, 0.0)))
        _new_decal_obj(bm_ms, f"El{side}_DecalMantletSeam", col, "PanelingDarker", f"AvengerMantlet{side}")

        # Black feed slot along the arc plate on the pod's inner face; the ammo chute runs into it.
        _add_arc_slot_decal(bm_pa3, uv_p3, sx * (d["pod_inner_x"] - d["feed_plate_proud"] - 0.0015), sx, zp,
                            d["feed_slot_r"], d["feed_slot_w"], d["feed_slot_arc"], UV_A3_PILL_20)

        # Bolts on the barrel drive (flange, motor flange, inspection cover).
        for a, b, yy, size in PD.drive_parts(d)[1]:
            _add_flat_quad(bm_pdec, uv_pd, W(gx + a, yy + 0.0015, zp + b), (-1, 0, 0), (0, 0, 1), size, size, UV_DEC_BOLT_4,
                           rot_deg=rng.uniform(0, 360))
        # The seam where the drive motor's can meets its end bell (one solid), 1.2 cm onto the can.
        r_m, y_m = PD.motor_profile(d)[1]
        ring_seam(bm_ps, uv_ps, (cx, 0.0, zp + PD.MOTOR_B), 'Y', r_m, y_m - 0.012, 1, PD.MOTOR_SEGS)
        for a, b, yy, size in PD.front_parts(d)[1]:             # the front fitting's, facing forward
            _add_flat_quad(bm_pdec, uv_pd, W(gx + a, yy - 0.0015, zp + b), (1, 0, 0), (0, 0, 1), size, size, UV_DEC_BOLT_4,
                           rot_deg=rng.uniform(0, 360))

        _new_decal_obj(bm_pa3,  f"El{side}_DecalPodA3",     col, "Atlas3_Darker",       "AvengerElevCenter")
        _new_decal_obj(bm_pdec, f"El{side}_DecalPodBolts",  col, "Decals",              "AvengerElevCenter")
        _new_decal_obj(bm_ps,   f"El{side}_DecalPodSeams",  col, "PanelingDarker",      "AvengerElevCenter")
    print("POD SEAMS off the surface:", seam_miss[:6] if seam_miss else "none")
