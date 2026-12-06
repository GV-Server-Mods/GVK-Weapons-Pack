"""Stage 7 (True In-Game DoK Reference Pass):
  - Rear capacitor box outer flanks: ZERO side warning stripes — clean closed Atlas4_Darker #3 recessed panel
    frame + aligned corner fasteners + authentic DoK vertical 2-port & narrow slatted vent strip on the collar
    flank (directly matching ref_dok_ingame_right.png & ref_dok_ingame_left.png!)
  - Symmetric corner fasteners on BOTH TOP *AND* BOTTOM 3-capacitor bay frames
  - Unbroken symmetric radial drum seams (fi=12 & fi=27) running edge-to-edge across bottom chamfer, wall,
    12 cm top chamfer, and flat top deck right to the inner channel edge (clearing DoK optic pods & vents!)
  - Paint-matched flush recessed round front cheek ports (Atlas3_Colorable #10) + subtle lower-aft drum vent (#24)
  - 1:1 round paired vent ports on hollow white sabot launch tube + shoulder-mounted (±48 deg) white breech ports."""
import math
import os
import sys
import bpy
import bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
if THIS_DIR not in sys.path:
    sys.path.insert(0, THIS_DIR)

from common import z_from_h, link_vanilla_materials
from build_receiver import (
    DRUM_ARC_N, TOP_VENT_N, TOP_VENT_I0, TOP_VENT_I1,
    TOP_VENT_RANGES, TOP_VENT_RIN, TOP_VENT_ROUT, TOP_VENT_DEPTH,
    dvent_outer_xy,
)
from build_kitbash import wire_highlight_empty

DL = 0.0015  # 1.5 mm standard SE decal stand-off

UV_PANEL_LINE   = (0.0, 0.4834, 1.0, 0.5166)      # Atlas4 #3 (1024x34)
UV_PERF_BAND    = (0.0, 0.1240, 1.0, 0.3027)      # Atlas4 #5 (1024x183 perforated bare-metal band — breech valleys!)
UV_WELD_BEAD    = (0.0303, 0.1392, 0.9429, 0.1753)# PanelingDarker #55
UV_COMB_VENT    = (0.3030, 0.6200, 0.3840, 0.8315)# Atlas1 #5 (V2: 6-slot comb vent, trimmed tight for top recesses!)
UV_WIDE_SLOT    = (0.6274, 0.1274, 0.8726, 0.2476)# Atlas3_Colorable #38 (502x246 wide dark recessed slot)
UV_HINGED_LID   = (0.3799, 0.2559, 0.4951, 0.4312)# Atlas3_Colorable #31 (236x359 sleek hinged ammo hatch decal!)
UV_SLATTED_VENT = (0.6924, 0.4424, 0.8076, 0.6826)# Atlas3_Darker #24 (V5: dual-bank slatted vent — flared collar cheeks!)
UV_PILL_SLOT    = (0.0049, 0.6929, 0.0586, 0.8071)# Atlas3_Colorable #15 (110x234 diagonal vent pill slot & sabot ovals)
UV_LONG_SLOT    = (0.0049, 0.4429, 0.0586, 0.6826)# Atlas3 #20 (110x491 elongated pill slot — right drum upper slot!)
UV_SERVICE_BAY  = (0.6245, 0.2544, 0.7505, 0.4331)# Atlas3_Darker #33 (258x366 stacked dual-bay service panel — rear back slabs!)
UV_SUNKEN_BOLT  = (0.9399, 0.7520, 0.9990, 0.8105)# Atlas3 #14 (121x120 sunken round head in counterbore)
UV_KEYED_BORE   = (0.3774, 0.6899, 0.4976, 0.8105)# Atlas3 #10 (R3: ONLY on capacitor tops/bottoms, rotated 45 deg outward!)
UV_HUB_CAP      = (0.0088, 0.8218, 0.1772, 0.9902)# Atlas3 #4 (345x345 domed hub cap — lower-front drum port!)
UV_LATCH_HANDLE = (0.9443, 0.5679, 0.9951, 0.6826)# Atlas3 #27 (104x235 military pill latch handle — breech shoulder!)
UV_TURBINE_CAP  = (0.7529, 0.8164, 0.9331, 0.9966)# Atlas3 #2 (369x369 circular radial slot grille — rear breech cap!)
UV_DENSE_GRILLE = (0.7280, 0.5360, 0.9920, 0.8040)# Decals #30 (576x584 dense slot grille — concentric canyon D-vents!)
UV_TERMINAL_SCR = (0.0150, 0.0520, 0.5300, 0.9900)# Terminal material front keypad screen (balanced top/bottom margins!)
UV_HEX_BOLT     = (0.0957, 0.9722, 0.1230, 0.9966)# Decals #4 (hex bolt head)
UV_HV_TRIANGLE  = (0.0034, 0.3125, 0.1846, 0.4648)# Decals #38 (371x312)
UV_ENERGY_SIGN  = (0.8555, 0.5215, 1.0000, 0.6021)# Atlas2 #29 (296x165)
UV_MAG_DANGER   = (0.0000, 0.6870, 0.2251, 0.8130)# Atlas2 #15 (461x258 "DANGER STRONG MAGNETIC FIELD" — railgun sabot magazine!)
UV_STENCIL_MXS  = (0.0126, 0.3857, 0.1285, 0.4034)# Atlas2 #41 (237x36 "MXS-2859-B")
UV_STENCIL_OB40 = (0.0610, 0.3643, 0.1284, 0.3818)# Atlas2 #43 (138x36 "OB40-E")

DECAL_MATS = [
    "Atlas1",
    "Atlas4_Colorable",
    "Atlas4_Darker",
    "Atlas3_Colorable",
    "Atlas3_Darker",
    "Terminal",
    "Atlas2",
    "Decals",
    "PanelingDarker",
]


def _drum_arc_pts(d, sx, radius, arc_n=DRUM_ARC_N):
    ym = d["cowl_y_center"]
    x_in_c = d["cowl_x_in"]
    ang_lim = math.acos(x_in_c / radius)
    pts = []
    for i in range(arc_n + 1):
        ang = ang_lim - 2.0 * ang_lim * i / arc_n
        pts.append(Vector((sx * radius * math.cos(ang), ym - radius * math.sin(ang), 0.0)))
    return pts


def _facet_normal_xy(p0, p1, sx):
    t = (p1 - p0)
    t.z = 0.0
    t.normalize()
    n = Vector((t.y, -t.x, 0.0)) if sx > 0 else Vector((-t.y, t.x, 0.0))
    return n.normalized()


def _drum_lifted_ring(d, sx, radius, arc_n=DRUM_ARC_N, dl=DL):
    pts = _drum_arc_pts(d, sx, radius, arc_n)
    fnorms = [_facet_normal_xy(pts[i], pts[i + 1], sx) for i in range(arc_n)]
    lifted = []
    for i in range(arc_n + 1):
        if i == 0:
            offset = fnorms[0] * dl
        elif i == arc_n:
            offset = fnorms[-1] * dl
        else:
            n1, n2 = fnorms[i - 1], fnorms[i]
            offset = dl * (n1 + n2) / (1.0 + n1.dot(n2))
        lifted.append(pts[i] + offset)
    return pts, fnorms, lifted


def _add_uv_face(bm, uv_layer, verts_co, uvs, normal_hint=None):
    vs = [bm.verts.new(co) for co in verts_co]
    f = bm.faces.new(vs)
    f.normal_update()
    if normal_hint is not None and f.normal.dot(normal_hint) < 0.0:
        bm.faces.remove(f)
        vs = list(reversed(vs))
        uvs = list(reversed(uvs))
        f = bm.faces.new(vs)
        f.normal_update()
    for loop, uv in zip(f.loops, uvs):
        loop[uv_layer].uv = uv
    return f


def _add_flat_quad(bm, uv_layer, center, u_dir, v_dir, width, height, uv_box, normal_out, rot90=False, rot_deg=0.0):
    u0, v0, u1, v1 = uv_box
    if abs(rot_deg) > 1e-3:
        ca, sa = math.cos(math.radians(rot_deg)), math.sin(math.radians(rot_deg))
        u_d = u_dir * ca + v_dir * sa
        v_d = -u_dir * sa + v_dir * ca
    else:
        u_d, v_d = u_dir, v_dir
    hw, hh = 0.5 * width, 0.5 * height
    p00 = center - u_d * hw - v_d * hh
    p10 = center + u_d * hw - v_d * hh
    p11 = center + u_d * hw + v_d * hh
    p01 = center - u_d * hw + v_d * hh
    if rot90:
        uvs = [(u0, v1), (u0, v0), (u1, v0), (u1, v1)]
    else:
        uvs = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
    return _add_uv_face(bm, uv_layer, (p00, p10, p11, p01), uvs, normal_hint=normal_out)


def _add_closed_poly_seam_x(bm, uv_layer, x_pos, pts_yz, normal_out, width=0.017):
    """Build a cleanly mitred closed polygon Atlas4 #3 panel seam centered on `pts_yz` on an ±X flat plane!"""
    u0, v0, u1, v1 = UV_PANEL_LINE
    hw = 0.5 * width
    n = len(pts_yz)
    pts = [Vector((x_pos, y, z)) for (y, z) in pts_yz]
    # Compute exact mitre offset at each corner from adjacent edge outward normals in the YZ plane
    # Ensure consistent winding in YZ (signed area > 0 -> CCW in (y, z))
    area2 = sum(pts_yz[i][0] * pts_yz[(i + 1) % n][1] - pts_yz[(i + 1) % n][0] * pts_yz[i][1] for i in range(n))
    if area2 < 0:
        pts = list(reversed(pts))
    out_c, in_c = [], []
    for i in range(n):
        p_prev = pts[(i - 1) % n]
        p_cur  = pts[i]
        p_next = pts[(i + 1) % n]
        t0 = (p_cur - p_prev).normalized()
        t1 = (p_next - p_cur).normalized()
        # Outward normal in YZ plane for CCW loop: (0, tz, -ty)
        n0 = Vector((0.0, t0.z, -t0.y)).normalized()
        n1 = Vector((0.0, t1.z, -t1.y)).normalized()
        bis = (n0 + n1).normalized()
        denom = max(0.35, bis.dot(n0))
        off = bis * (hw / denom)
        out_c.append(p_cur + off)
        in_c.append(p_cur - off)
    u_scale = 0.5
    acc = 0.0
    for i in range(n):
        j = (i + 1) % n
        seg_l = (pts[j] - pts[i]).length
        ua, ub = acc * u_scale, (acc + seg_l) * u_scale
        acc += seg_l
        _add_uv_face(bm, uv_layer, (out_c[i], out_c[j], in_c[j], in_c[i]),
                     [(ua, v0), (ub, v0), (ub, v1), (ua, v1)], normal_hint=normal_out)


def _add_closed_rect_seam_x(bm, uv_layer, x_pos, y0, y1, z0, z1, normal_out, width=0.016):
    """Build a cleanly 45-deg mitred closed rectangular Atlas4 #3 panel seam on an ±X flat flank!"""
    u0, v0, u1, v1 = UV_PANEL_LINE
    hw = 0.5 * width
    # Outer and inner rectangle corners (exact 45-deg mitre at all 4 corners -> zero overlap, zero gap!)
    out_c = [
        Vector((x_pos, y0 - hw, z0 - hw)),
        Vector((x_pos, y1 + hw, z0 - hw)),
        Vector((x_pos, y1 + hw, z1 + hw)),
        Vector((x_pos, y0 - hw, z1 + hw)),
    ]
    in_c = [
        Vector((x_pos, y0 + hw, z0 + hw)),
        Vector((x_pos, y1 - hw, z0 + hw)),
        Vector((x_pos, y1 - hw, z1 - hw)),
        Vector((x_pos, y0 + hw, z1 - hw)),
    ]
    u_scale = 0.5
    acc = 0.0
    for i in range(4):
        j = (i + 1) % 4
        seg_l = (out_c[j] - out_c[i]).length
        ua, ub = acc * u_scale, (acc + seg_l) * u_scale
        acc += seg_l
        _add_uv_face(bm, uv_layer, (out_c[i], out_c[j], in_c[j], in_c[i]),
                     [(ua, v0), (ub, v0), (ub, v1), (ua, v1)], normal_hint=normal_out)


def _add_closed_rect_seam_y(bm, uv_layer, y_pos, x0, x1, z0, z1, normal_out, width=0.016):
    """Build a cleanly 45-deg mitred closed rectangular Atlas4 #3 panel seam on a ±Y flat bulkhead face!"""
    u0, v0, u1, v1 = UV_PANEL_LINE
    hw = 0.5 * width
    out_c = [
        Vector((x0 - hw, y_pos, z0 - hw)),
        Vector((x1 + hw, y_pos, z0 - hw)),
        Vector((x1 + hw, y_pos, z1 + hw)),
        Vector((x0 - hw, y_pos, z1 + hw)),
    ]
    in_c = [
        Vector((x0 + hw, y_pos, z0 + hw)),
        Vector((x1 - hw, y_pos, z0 + hw)),
        Vector((x1 - hw, y_pos, z1 - hw)),
        Vector((x0 + hw, y_pos, z1 - hw)),
    ]
    u_scale = 0.5
    acc = 0.0
    for i in range(4):
        j = (i + 1) % 4
        seg_l = (out_c[j] - out_c[i]).length
        ua, ub = acc * u_scale, (acc + seg_l) * u_scale
        acc += seg_l
        _add_uv_face(bm, uv_layer, (out_c[i], out_c[j], in_c[j], in_c[i]),
                     [(ua, v0), (ub, v0), (ub, v1), (ua, v1)], normal_hint=normal_out)


def _add_cyl_y_oval_slot(bm, uv_layer, y_center, cz, radius, deg_center, len_y, arc_w, uv_box, segs_arc=6):
    """Wrap a lengthwise pill/oval decal (V along Y = long axis, U around circumference = narrow axis)
    onto a Y-axis cylinder at radius + DL standoff!"""
    u0, v0, u1, v1 = uv_box
    half_ang_rad = 0.5 * arc_w / radius
    half_ang_deg = math.degrees(half_ang_rad)
    r_lift = radius + DL / math.cos(half_ang_rad / max(segs_arc, 1))
    hy = 0.5 * len_y
    for k in range(segs_arc):
        t0, t1 = k / segs_arc, (k + 1) / segs_arc
        a0 = math.radians(deg_center - half_ang_deg + 2.0 * half_ang_deg * t0)
        a1 = math.radians(deg_center - half_ang_deg + 2.0 * half_ang_deg * t1)
        am = 0.5 * (a0 + a1)
        p0 = Vector((r_lift * math.sin(a0), y_center, cz + r_lift * math.cos(a0)))
        p1 = Vector((r_lift * math.sin(a1), y_center, cz + r_lift * math.cos(a1)))
        fn = Vector((math.sin(am), 0.0, math.cos(am))).normalized()
        ua = u0 + (u1 - u0) * t0
        ub = u0 + (u1 - u0) * t1
        _add_uv_face(
            bm, uv_layer,
            (Vector((p0.x, y_center - hy, p0.z)), Vector((p1.x, y_center - hy, p1.z)),
             Vector((p1.x, y_center + hy, p1.z)), Vector((p0.x, y_center + hy, p0.z))),
            [(ua, v0), (ub, v0), (ub, v1), (ua, v1)],
            normal_hint=fn,
        )


def _blade_flank_frame(d, ang, side_sgn, y, frac_r):
    """Exact 3D surface point (+DL lift), outward normal, tangent along Y (in flank plane),
    and radial tangent (in flank plane) on a blade flank of Barrel_ThreeBlades."""
    zb = d["z_bore"]
    y0 = d["blade_y_root"]
    y1 = d["blade_y_taper_end"]
    ls = 1.0 if abs(ang) < 1.0 else d["blade_lower_scale"]
    r_root = d["blade_r_out_root"] * ls
    r_tip = d["blade_r_out_tip"] * ls
    rot = Matrix.Rotation(math.radians(ang), 4, 'Y')

    def r_out_at(yy):
        t = max(0.0, min(1.0, (y0 - yy) / (y0 - y1)))
        return r_root + (r_tip - r_root) * t

    def r_in_at(yy):
        if yy >= 0.05:
            return d["blade_r_in_root"]
        if yy >= -0.40:
            t = (0.05 - yy) / 0.45
            return d["blade_r_in_root"] + (d["blade_r_in_mid"] - d["blade_r_in_root"]) * t
        t = max(0.0, min(1.0, (-0.40 - yy) / (-0.40 - y1)))
        return d["blade_r_in_mid"] + (d["blade_r_in_tip"] - d["blade_r_in_mid"]) * t

    def _raw(yy, fr):
        ti = max(0.0, min(1.0, (y0 - yy) / (y0 - y1)))
        wii = d["blade_wi_root"] + (d["blade_wi_tip"] - d["blade_wi_root"]) * ti
        rii = r_in_at(yy)
        roo = r_out_at(yy)
        span_r = max(0.06, roo - rii)
        rsh = rii + min(0.105, span_r * 0.42)
        rmo = rii + span_r * 0.78
        rr = rsh + (rmo - rsh) * fr
        w_cur = wii + (wii * 0.88 - wii) * fr
        p = rot @ Vector((side_sgn * w_cur, 0.0, rr))
        return Vector((p.x, yy, zb + p.z))

    p0 = _raw(y, frac_r)
    py = _raw(y - 0.04, frac_r)
    pr = _raw(y, min(0.98, frac_r + 0.08))
    ty = (py - p0).normalized()
    tr = (pr - p0).normalized()
    n = ty.cross(tr).normalized()
    side_ref = (rot @ Vector((side_sgn, 0.0, 0.0))).normalized()
    if n.dot(side_ref) < 0.0:
        n = -n
    # Make (ty, tr_orth, n) exact right-handed in-plane orthonormal tangent basis!
    tr_orth = n.cross(ty).normalized()
    if tr_orth.dot(tr) < 0.0:
        tr_orth = -tr_orth
    return p0 + n * DL, n, ty, tr_orth


def _add_blade_flank_seams(bm, uv_layer, d, blade_bvh=None, width=0.014):
    """Add crisp lengthwise material-border seam (between Chrome inner skirt & VeryDark outer spine) plus
    continuous U-wrap cross-cutting seams starting AT the lengthwise seam, wrapping over the dark outer
    blade armor & outer ridge via the evaluated blade BVHTree, and ending AT the opposite lengthwise seam
    (leaving the entire Chrome inner rail housing completely clean and unbroken!)."""
    y_cross = (1.05, -0.35, -2.15, -3.95, -5.82)
    y_notch = d["blade_y_taper_end"]  # -6.04 (vertical dark-armor step; Chrome inner nose projects to -6.20!)
    y_long_knots = (1.05, 0.05, -0.35, -2.15, -3.95, -5.82, y_notch - 0.000)
    f_seam = 0.28  # Exact Chrome / VeryDark material border on Barrel_ThreeBlades!
    zb = d["z_bore"]
    y0 = d["blade_y_root"]
    y1 = d["blade_y_taper_end"]
    u0_s, v0_s, u1_s, v1_s = UV_PANEL_LINE
    vm_s = 0.5 * (v0_s + v1_s)
    hw = 0.5 * width
    u_scale = 0.5

    for ang in d["blade_angles"]:
        ls = 1.0 if abs(ang) < 1.0 else d["blade_lower_scale"]
        r_root = d["blade_r_out_root"] * ls
        r_tip = d["blade_r_out_tip"] * ls
        rot = Matrix.Rotation(math.radians(ang), 4, 'Y')

        def r_out_at(yy):
            t = max(0.0, min(1.0, (y0 - yy) / (y0 - y1)))
            return r_root + (r_tip - r_root) * t

        def r_in_at(yy):
            if yy >= 0.05:
                return d["blade_r_in_root"]
            if yy >= -0.40:
                t = (0.05 - yy) / 0.45
                return d["blade_r_in_root"] + (d["blade_r_in_mid"] - d["blade_r_in_root"]) * t
            t = max(0.0, min(1.0, (-0.40 - yy) / (-0.40 - y1)))
            return d["blade_r_in_mid"] + (d["blade_r_in_tip"] - d["blade_r_in_mid"]) * t

        # 1. Lengthwise material-border seams on BOTH flanks (+1 and -1), running straight from Chrome start (Y=1.05)
        #    all the way to the vertical dark-armor muzzle step (Y=-6.04, ending cleanly 4 mm short of the front bevel!)
        for side_sgn in (-1.0, 1.0):
            u_acc = 0.0
            for idx in range(len(y_long_knots) - 1):
                ya = y_long_knots[idx]
                yb = y_long_knots[idx + 1] + (0.004 if idx == len(y_long_knots) - 2 else 0.0)
                pa, na, _, tr_a = _blade_flank_frame(d, ang, side_sgn, ya, f_seam)
                pb, nb, _, _ = _blade_flank_frame(d, ang, side_sgn, yb, f_seam)
                n_avg = (na + nb).normalized()
                u_acc = _add_strip_segment(
                    bm, uv_layer, pa, pb, n_avg, width,
                    side_override=tr_a,
                    cap_start=(idx == 0), cap_end=False,
                    cross_w=width, u_offset=u_acc, max_seg_len=2.5,
                )

        # 2. Wrap-around U-shaped cross-cutting seams over ONLY the dark outer half (+seam -> outer ridge -> -seam)!
        for yc in y_cross:
            ti = max(0.0, min(1.0, (y0 - yc) / (y0 - y1)))
            wi = d["blade_wi_root"] + (d["blade_wi_tip"] - d["blade_wi_root"]) * ti
            wo = d["blade_wo_root"] + (d["blade_wo_tip"] - d["blade_wo_root"]) * ti
            w_mid = wi * 0.88
            ri = r_in_at(yc)
            ro = r_out_at(yc)
            span_r = max(0.06, ro - ri)
            r_sh = ri + min(0.105, span_r * 0.42)
            rm_out = ri + span_r * 0.78
            r_seam = r_sh + (rm_out - r_sh) * f_seam
            w_seam = wi + (w_mid - wi) * f_seam

            # Raw outer profile polyline; at yc==1.05 (vertical Chrome/VeryDark boundary!), continue straight down the inner
            # flank right into the R=0.225 neck crease (r=0.223) with zero gap and zero tip-shortening!
            is_chrome_border = abs(yc - 1.05) < 1e-3
            if is_chrome_border:
                raw_local = [
                    ( wi,     0.223),
                    ( wi,     0.258),
                    ( wi,     r_sh),
                    ( w_seam, r_seam),
                    ( w_mid,  rm_out),
                    ( wo,     ro),
                    (-wo,     ro),
                    (-w_mid,  rm_out),
                    (-w_seam, r_seam),
                    (-wi,     r_sh),
                    (-wi,     0.258),
                    (-wi,     0.223),
                ]
            else:
                raw_local = [
                    ( w_seam, r_seam),
                    ( w_mid,  rm_out),
                    ( wo,     ro),
                    (-wo,     ro),
                    (-w_mid,  rm_out),
                    (-w_seam, r_seam),
                ]
            # Sample finely around the 4 bevelled corners (1 cm steps near corners) & snap onto evaluated blade BVHTree!
            def _to_world(lx, lz):
                p = rot @ Vector((lx, 0.0, lz))
                return Vector((p.x, yc, zb + p.z))

            pts_w = []
            norms_w = []
            # Build dense samples along each polyline edge (denser within 2.5 cm of corners so bevel wraps tightly!)
            for seg_i in range(len(raw_local) - 1):
                a_w = _to_world(*raw_local[seg_i])
                b_w = _to_world(*raw_local[seg_i + 1])
                seg_len = (b_w - a_w).length
                # Place samples at 0, near start corner, middle, near end corner
                ts = [0.0]
                if seg_i > 0 and seg_len > 0.015:
                    for d_mm in (0.004, 0.010, 0.018):
                        if d_mm < 0.45 * seg_len:
                            ts.append(d_mm / seg_len)
                if seg_len > 0.05:
                    ts.append(0.5)
                if seg_i < len(raw_local) - 2 and seg_len > 0.015:
                    for d_mm in (0.018, 0.010, 0.004):
                        if d_mm < 0.45 * seg_len:
                            ts.append(1.0 - d_mm / seg_len)
                ts = sorted(set(ts))
                for t_val in ts:
                    p_raw = a_w.lerp(b_w, t_val)
                    if blade_bvh is not None:
                        loc, n_hit, _, _ = blade_bvh.find_nearest(p_raw)
                        if loc is not None and n_hit.length > 1e-5:
                            n_u = n_hit.normalized()
                            # Keep exact Y = yc for clean perpendicular ring around the blade!
                            p_snapped = Vector((loc.x, yc, loc.z)) + n_u * (DL + 0.0003)
                            if not pts_w or (p_snapped - pts_w[-1]).length > 0.0025:
                                pts_w.append(p_snapped)
                                norms_w.append(n_u)
            # Add exact endpoints (+side/-side lengthwise seam for standard cross-seams; neck root for yc==1.05)
            if not is_chrome_border:
                p_end, n_end, _, _ = _blade_flank_frame(d, ang, -1.0, yc, f_seam)
                p_start, n_start, _, _ = _blade_flank_frame(d, ang, +1.0, yc, f_seam)
            else:
                p_start, n_start = pts_w[0], norms_w[0]
                p_end, n_end = pts_w[-1], norms_w[-1]
            if len(pts_w) >= 2:
                pts_w[0] = p_start
                norms_w[0] = n_start
                if (p_end - pts_w[-1]).length > 0.002:
                    pts_w.append(p_end)
                    norms_w.append(n_end)
                else:
                    pts_w[-1] = p_end
                    norms_w[-1] = n_end

                y_side = Vector((0.0, 1.0, 0.0))
                if is_chrome_border:
                    # Run straight square-ended all the way into the R=0.225 neck crease on BOTH sides (no T-join tip shortening!)
                    u_cur = 0.0
                    for k in range(len(pts_w) - 1):
                        pa, pb = pts_w[k], pts_w[k + 1]
                        seg_l = (pb - pa).length
                        if seg_l < 1e-4:
                            continue
                        n_m = (norms_w[k] + norms_w[k + 1]).normalized()
                        ua, ub = u_cur, u_cur + seg_l * u_scale
                        u_cur = ub
                        _add_uv_face(
                            bm, uv_layer,
                            (pa - y_side * hw, pb - y_side * hw, pb + y_side * hw, pa + y_side * hw),
                            [(ua, v0_s), (ub, v0_s), (ub, v1_s), (ua, v1_s)],
                            normal_hint=n_m,
                        )
                else:
                    # Pull start & end inward by half-seam-width to form clean pointed T-join tips at both lengthwise seams!
                    t_start = (pts_w[1] - pts_w[0]).normalized()
                    t_end   = (pts_w[-2] - pts_w[-1]).normalized()
                    p_s_tip = pts_w[0]
                    p_s_base = pts_w[0] + t_start * hw
                    p_e_tip = pts_w[-1]
                    p_e_base = pts_w[-1] + t_end * hw

                    mid_pts = [p_s_base]
                    mid_ns  = [norms_w[0]]
                    for k in range(1, len(pts_w) - 1):
                        if (pts_w[k] - p_s_tip).length > hw + 0.001 and (pts_w[k] - p_e_tip).length > hw + 0.001:
                            mid_pts.append(pts_w[k])
                            mid_ns.append(norms_w[k])
                    mid_pts.append(p_e_base)
                    mid_ns.append(norms_w[-1])

                    # Start pointed tip triangles into +side lengthwise seam
                    u_cur = 0.0
                    u_b = hw * u_scale
                    _add_uv_face(bm, uv_layer, (p_s_tip, p_s_base - y_side * hw, p_s_base),
                                 [(u_cur, vm_s), (u_b, v0_s), (u_b, vm_s)], normal_hint=norms_w[0])
                    _add_uv_face(bm, uv_layer, (p_s_tip, p_s_base, p_s_base + y_side * hw),
                                 [(u_cur, vm_s), (u_b, vm_s), (u_b, v1_s)], normal_hint=norms_w[0])
                    u_cur = u_b
                    # Continuous bevel-hugging quads over the dark outer blade armor & outer ridge!
                    for k in range(len(mid_pts) - 1):
                        pa, pb = mid_pts[k], mid_pts[k + 1]
                        seg_l = (pb - pa).length
                        if seg_l < 1e-4:
                            continue
                        n_m = (mid_ns[k] + mid_ns[k + 1]).normalized()
                        ua, ub = u_cur, u_cur + seg_l * u_scale
                        u_cur = ub
                        _add_uv_face(
                            bm, uv_layer,
                            (pa - y_side * hw, pb - y_side * hw, pb + y_side * hw, pa + y_side * hw),
                            [(ua, v0_s), (ub, v0_s), (ub, v1_s), (ua, v1_s)],
                            normal_hint=n_m,
                        )
                    # End pointed tip triangles into -side lengthwise seam
                    u_end = u_cur + hw * u_scale
                    _add_uv_face(bm, uv_layer, (p_e_base - y_side * hw, p_e_tip, p_e_base),
                                 [(u_cur, v0_s), (u_end, vm_s), (u_cur, vm_s)], normal_hint=norms_w[-1])
                    _add_uv_face(bm, uv_layer, (p_e_base, p_e_tip, p_e_base + y_side * hw),
                                 [(u_cur, vm_s), (u_end, vm_s), (u_cur, v1_s)], normal_hint=norms_w[-1])


def _add_blade_flank_details(bm_a3d, uv_a3d, bm_a2, uv_a2, d):
    """Clean blades: bolts removed per owner request; keep subtle asymmetric OB40-E stencil on top blade."""
    p_st, n_st, ty_st, tr_st = _blade_flank_frame(d, 0.0, -1.0, -0.68, 0.62)
    _add_flat_quad(bm_a2, uv_a2, p_st, ty_st, tr_st, width=0.115, height=0.030,
                   uv_box=UV_STENCIL_OB40, normal_out=n_st)


def _add_curved_drum_panel(bm, uv_layer, d, sx, i_start, i_end, z_bot, z_top, uv_box, mirror_u=False, arc_n=DRUM_ARC_N, r_override=None, rot90=False):
    r = r_override if r_override is not None else d["cowl_x_max"]
    pts, fnorms, lifted = _drum_lifted_ring(d, sx, r, arc_n, DL)
    u0, v0, u1, v1 = uv_box
    if mirror_u:
        u0, u1 = u1, u0
    i0 = int(math.floor(i_start))
    i1 = int(math.ceil(i_end))

    def sample_at(fi):
        idx = max(0, min(arc_n - 1, int(math.floor(fi))))
        t = fi - idx
        return lifted[idx].lerp(lifted[idx + 1], t)

    knot_fis = [i_start]
    for k in range(i0 + 1, i1):
        if i_start < k < i_end:
            knot_fis.append(float(k))
    knot_fis.append(i_end)

    samples = [sample_at(fi) for fi in knot_fis]
    dists = [0.0]
    for k in range(1, len(samples)):
        dists.append(dists[-1] + (samples[k] - samples[k - 1]).length)
    total_s = max(dists[-1], 1e-6)

    for k in range(len(samples) - 1):
        t0, t1 = dists[k] / total_s, dists[k + 1] / total_s
        p0, p1 = samples[k], samples[k + 1]
        fi_mid = 0.5 * (knot_fis[k] + knot_fis[k + 1])
        fn = fnorms[max(0, min(arc_n - 1, int(math.floor(fi_mid))))]
        c00 = Vector((p0.x, p0.y, z_bot))
        c10 = Vector((p1.x, p1.y, z_bot))
        c11 = Vector((p1.x, p1.y, z_top))
        c01 = Vector((p0.x, p0.y, z_top))
        if rot90:
            # Map V along the curved drum arc (long axis horizontal) and U vertically (narrow axis)
            va = v0 + (v1 - v0) * t0
            vb = v0 + (v1 - v0) * t1
            uvs = [(u0, va), (u0, vb), (u1, vb), (u1, va)]
        else:
            if sx > 0:
                ua, ub = u0 + (u1 - u0) * t0, u0 + (u1 - u0) * t1
            else:
                ua, ub = u1 - (u1 - u0) * t0, u1 - (u1 - u0) * t1
            uvs = [(ua, v0), (ub, v0), (ub, v1), (ua, v1)]
        _add_uv_face(bm, uv_layer, (c00, c10, c11, c01), uvs, normal_hint=fn)


def _add_cyl_y_round_port(bm, uv_layer, y_center, cz, radius, deg_center, diam_m, uv_box, segs_arc=6):
    u0, v0, u1, v1 = uv_box
    half_ang_rad = 0.5 * diam_m / radius
    half_ang_deg = math.degrees(half_ang_rad)
    r_lift = radius + DL / math.cos(half_ang_rad / max(segs_arc, 1))
    hy = 0.5 * diam_m
    for k in range(segs_arc):
        t0, t1 = k / segs_arc, (k + 1) / segs_arc
        a0 = math.radians(deg_center - half_ang_deg + 2.0 * half_ang_deg * t0)
        a1 = math.radians(deg_center - half_ang_deg + 2.0 * half_ang_deg * t1)
        am = 0.5 * (a0 + a1)
        p0 = Vector((r_lift * math.sin(a0), y_center, cz + r_lift * math.cos(a0)))
        p1 = Vector((r_lift * math.sin(a1), y_center, cz + r_lift * math.cos(a1)))
        fn = Vector((math.sin(am), 0.0, math.cos(am))).normalized()
        ua = u0 + (u1 - u0) * t0
        ub = u0 + (u1 - u0) * t1
        _add_uv_face(
            bm, uv_layer,
            (Vector((p0.x, y_center - hy, p0.z)), Vector((p1.x, y_center - hy, p1.z)),
             Vector((p1.x, y_center + hy, p1.z)), Vector((p0.x, y_center + hy, p0.z))),
            [(ua, v0), (ub, v0), (ub, v1), (ua, v1)],
            normal_hint=fn,
        )


def _add_strip_segment(bm, uv_layer, p_start, p_end, normal_out, width, side_override=None,
                       cap_start=False, cap_end=False, cross_w=0.017, u_offset=0.0, max_seg_len=0.22):
    u0, v0, u1, v1 = UV_PANEL_LINE
    vm = 0.5 * (v0 + v1)
    hw = 0.5 * width
    hc = 0.5 * cross_w
    dv = p_end - p_start
    L = dv.length
    if L < 0.004:
        return u_offset
    t = dv / L
    if side_override is not None:
        side = side_override.normalized()
    else:
        side = t.cross(normal_out).normalized()
        if side.y < 0.0:
            side = -side

    u_scale = 0.5
    s0 = hc if cap_start else 0.0
    s1 = L - (hc if cap_end else 0.0)
    if s1 <= s0 + 0.001:
        return u_offset + L * u_scale

    n_seg = max(1, int(math.ceil((s1 - s0) / max_seg_len)))
    for i in range(n_seg):
        sa = s0 + (s1 - s0) * i / n_seg
        sb = s0 + (s1 - s0) * (i + 1) / n_seg
        pa = p_start + t * sa
        pb = p_start + t * sb
        ua = u_offset + sa * u_scale
        ub = u_offset + sb * u_scale
        _add_uv_face(
            bm, uv_layer,
            (pa - side * hw, pb - side * hw, pb + side * hw, pa + side * hw),
            [(ua, v0), (ub, v0), (ub, v1), (ua, v1)],
            normal_hint=normal_out,
        )

    if cap_start:
        pb0 = p_start + t * s0
        ua = u_offset
        ub = u_offset + s0 * u_scale
        _add_uv_face(bm, uv_layer, (p_start, pb0 - side * hw, pb0), [(ua, vm), (ub, v0), (ub, vm)], normal_hint=normal_out)
        _add_uv_face(bm, uv_layer, (p_start, pb0, pb0 + side * hw), [(ua, vm), (ub, vm), (ub, v1)], normal_hint=normal_out)
    if cap_end:
        pt0 = p_start + t * s1
        ua = u_offset + s1 * u_scale
        ub = u_offset + L * u_scale
        _add_uv_face(bm, uv_layer, (pt0 - side * hw, p_end, pt0), [(ua, v0), (ub, vm), (ua, vm)], normal_hint=normal_out)
        _add_uv_face(bm, uv_layer, (pt0, p_end, pt0 + side * hw), [(ua, vm), (ub, vm), (ua, v1)], normal_hint=normal_out)
    return u_offset + L * u_scale


def _add_cyl_y_ring_seam(bm, uv_layer, y_pos, cz, radius, width=0.013, deg_start=10.0, deg_end=132.0, segs_per_side=18):
    """Run a continuous ring seam on BOTH painted breech clamshell halves ALL THE WAY to the exact dorsal edge
    (`deg_start = 10.0` deg from +Z, right up to the 9.5 deg shell bevel!) down to `deg_end` on the lower flank."""
    u0, v0, u1, v1 = UV_PANEL_LINE
    hw = 0.5 * width
    step_rad = math.radians(deg_end - deg_start) / segs_per_side
    r_lift = radius + DL / math.cos(0.5 * step_rad)
    u_scale = 0.5
    for sx in (-1.0, 1.0):
        acc = 0.0
        for i in range(segs_per_side):
            d0 = math.radians(deg_start + (deg_end - deg_start) * i / segs_per_side)
            d1 = math.radians(deg_start + (deg_end - deg_start) * (i + 1) / segs_per_side)
            dm = 0.5 * (d0 + d1)
            # deg=0 is straight UP (+Z), sin(d) is X, cos(d) is Z
            p0 = Vector((sx * r_lift * math.sin(d0), y_pos, cz + r_lift * math.cos(d0)))
            p1 = Vector((sx * r_lift * math.sin(d1), y_pos, cz + r_lift * math.cos(d1)))
            fn = Vector((sx * math.sin(dm), 0.0, math.cos(dm))).normalized()
            seg_l = (p1 - p0).length
            ua, ub = acc * u_scale, (acc + seg_l) * u_scale
            acc += seg_l
            _add_uv_face(
                bm, uv_layer,
                (Vector((p0.x, y_pos - hw, p0.z)), Vector((p1.x, y_pos - hw, p1.z)),
                 Vector((p1.x, y_pos + hw, p1.z)), Vector((p0.x, y_pos + hw, p0.z))),
                [(ua, v0), (ub, v0), (ub, v1), (ua, v1)],
                normal_hint=fn,
            )


def _add_cyl_y_long_seam(bm, uv_layer, y0, y1, cz, radius, deg_from_top, width=0.013, cap_start=True, cap_end=True):
    """Run a longitudinal seam along Y on a Y-axis cylinder at `deg_from_top` (+X/-X signed degrees from +Z)."""
    ang = math.radians(deg_from_top)
    n_out = Vector((math.sin(ang), 0.0, math.cos(ang))).normalized()
    tang = Vector((math.cos(ang), 0.0, -math.sin(ang))).normalized()
    r_lift = radius + DL + 0.0002
    p0 = Vector((r_lift * math.sin(ang), y0, cz + r_lift * math.cos(ang)))
    p1 = Vector((r_lift * math.sin(ang), y1, cz + r_lift * math.cos(ang)))
    _add_strip_segment(
        bm, uv_layer, p0, p1, n_out, width,
        side_override=tang, cap_start=cap_start, cap_end=cap_end, cross_w=width,
    )


def _add_fillet_weld(bm, uv_layer, p0, p1, n_face_a, n_face_b, width=0.036):
    u0, v0, u1, v1 = UV_WELD_BEAD
    u_win = u1 - u0
    repeat_m = width * (2048.0 * u_win / 74.0)
    na = n_face_a.normalized()
    nb = n_face_b.normalized()
    n_out = (na + nb).normalized()

    dv = p1 - p0
    L = dv.length
    if L < 0.02:
        return
    t = dv / L
    leg = width * 0.7071
    lift = 0.0035
    off_a = nb * leg + na * lift
    off_b = na * leg + nb * lift

    n_seg = max(2, int(math.ceil(L / 0.22)))
    for i in range(n_seg):
        s0 = L * i / n_seg
        s1 = L * (i + 1) / n_seg
        rep_idx = int(math.floor(s0 / repeat_m))
        u_a = u0 + ((s0 - rep_idx * repeat_m) / repeat_m) * u_win
        u_b = u0 + ((s1 - rep_idx * repeat_m) / repeat_m) * u_win
        if u_b > u1:
            s_mid = (rep_idx + 1) * repeat_m
            for sa, sb, ua, ub in ((s0, s_mid, u_a, u1), (s_mid, s1, u0, u0 + ((s1 - s_mid) / repeat_m) * u_win)):
                if sb - sa < 1e-4:
                    continue
                ca, cb = p0 + t * sa, p0 + t * sb
                _add_uv_face(bm, uv_layer, (ca + off_a, cb + off_a, cb + off_b, ca + off_b),
                             [(ua, v0), (ub, v0), (ub, v1), (ua, v1)], normal_hint=n_out)
        else:
            ca, cb = p0 + t * s0, p0 + t * s1
            _add_uv_face(bm, uv_layer, (ca + off_a, cb + off_a, cb + off_b, ca + off_b),
                         [(u_a, v0), (u_b, v0), (u_b, v1), (u_a, v1)], normal_hint=n_out)


def _add_top_arc_decal(bm, uv_layer, sx, ym, z_top_d, r_in, r_out, deg_start, deg_end, uv_box, segs=8):
    """Lay a curved concentric decal arc on the flat top deck (+Z normal) between radii r_in..r_out and angles deg_start..deg_end.
    Angles measured from ±X side axis (deg > 0 = forward -Y, deg < 0 = rearward +Y).
    Maps UV v along the arc and UV u radially across r_in..r_out so #24 slats run radially around the drum curve!"""
    u0, v0, u1, v1 = uv_box
    n_up = Vector((0.0, 0.0, 1.0))
    for k in range(segs):
        t0, t1 = k / segs, (k + 1) / segs
        a0 = math.radians(deg_start + (deg_end - deg_start) * t0)
        a1 = math.radians(deg_start + (deg_end - deg_start) * t1)
        p0_in  = Vector((sx * r_in  * math.cos(a0), ym - r_in  * math.sin(a0), z_top_d))
        p0_out = Vector((sx * r_out * math.cos(a0), ym - r_out * math.sin(a0), z_top_d))
        p1_out = Vector((sx * r_out * math.cos(a1), ym - r_out * math.sin(a1), z_top_d))
        p1_in  = Vector((sx * r_in  * math.cos(a1), ym - r_in  * math.sin(a1), z_top_d))
        va = v0 + (v1 - v0) * t0
        vb = v0 + (v1 - v0) * t1
        _add_uv_face(bm, uv_layer, (p0_in, p0_out, p1_out, p1_in),
                     [(u0, va), (u1, va), (u1, vb), (u0, vb)], normal_hint=n_up)


def _add_top_arc_seam(bm, uv_layer, sx, ym, z_top_d, radius, deg_start, deg_end, width=0.015, segs=18, u_scale=0.5):
    """Lay a smooth concentric Atlas4 #3 panel seam arc on the flat top deck (+Z normal)."""
    u0, v0, u1, v1 = UV_PANEL_LINE
    n_up = Vector((0.0, 0.0, 1.0))
    r_in, r_out = radius - 0.5 * width, radius + 0.5 * width
    acc = 0.0
    for k in range(segs):
        t0, t1 = k / segs, (k + 1) / segs
        a0 = math.radians(deg_start + (deg_end - deg_start) * t0)
        a1 = math.radians(deg_start + (deg_end - deg_start) * t1)
        p0_in  = Vector((sx * r_in  * math.cos(a0), ym - r_in  * math.sin(a0), z_top_d))
        p0_out = Vector((sx * r_out * math.cos(a0), ym - r_out * math.sin(a0), z_top_d))
        p1_out = Vector((sx * r_out * math.cos(a1), ym - r_out * math.sin(a1), z_top_d))
        p1_in  = Vector((sx * r_in  * math.cos(a1), ym - r_in  * math.sin(a1), z_top_d))
        seg_l = abs(a1 - a0) * radius
        ua, ub = acc * u_scale, (acc + seg_l) * u_scale
        acc += seg_l
        _add_uv_face(bm, uv_layer, (p0_in, p1_in, p1_out, p0_out),
                     [(ua, v0), (ub, v0), (ub, v1), (ua, v1)], normal_hint=n_up)


def _finalize_decal_obj(bm, name, col, mat_name, root, smooth=False):
    if len(bm.faces) == 0:
        bm.free()
        return None
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    ob["part"] = "decals"
    ob["is_decal"] = True
    ob.visible_shadow = False
    ob.parent = root
    col.objects.link(ob)
    mat = bpy.data.materials.get(mat_name)
    if mat:
        me.materials.append(mat)
    return ob


def build_decals(sc, col, root, d):
    link_vanilla_materials(DECAL_MATS)
    arc_n = DRUM_ARC_N                # 40 segments
    ym = d["cowl_y_center"]           # 2.50
    r_drum = d["cowl_x_max"]          # 1.22
    h_top = d["cowl_h_top"]           # 1.80
    h_ch = d["cowl_h_chamfer"]        # 1.68 (12 cm top chamfer)
    r_top = r_drum - (h_top - h_ch)   # 1.10
    h_bot = d["cowl_h_bot"]           # 0.14
    h_bch = d["cowl_h_bch"]           # 0.21 (7 cm bottom chamfer)
    r_bot = r_drum - (h_bch - h_bot)  # 1.15
    x_in_c = d["cowl_x_in"]           # 0.54

    # =========================================================================
    # 1. Atlas4_Colorable: UNIFORM 8.5 cm MARGIN CLOSED DRUM SIDE+REAR SEAM LOOP
    #    + TOP-DECK CONCENTRIC BORDER SEAMS + PORT VERTICAL STEM!
    #    - Equal 8.5 cm margin from ALL drum edges (front, top chamfer, bottom chamfer, rear)!
    #    - Top horizontal seam lowered to h=1.595 so it terminates cleanly INTO the dark flared collar!
    #    - Bottom seam wraps all the way around to the back (fi=38.75) and turns straight UP the back
    #      into the underside of the capacitor box (h=0.775) — ZERO seams ending in mid-air!
    #    - Top-deck concentric border seam terminates cleanly into optic bases & canyon edge!
    # =========================================================================
    bm_a4c = bmesh.new()
    uv_a4c = bm_a4c.loops.layers.uv.verify()
    seam_w = 0.017
    hw = 0.5 * seam_w
    u0_s, v0_s, u1_s, v1_s = UV_PANEL_LINE
    u_scale = 0.5

    margin = 0.085                    # Exact equal 8.5 cm margin from ALL drum wall edges!
    z_top_line = z_from_h(h_ch  - margin)  # 1.68 - 0.085 = 1.595 (clears chamfer & terminates straight into dark collar!)
    z_bot_line = z_from_h(h_bch + margin)  # 0.21 + 0.085 = 0.295 (exact equal 8.5 cm from bottom chamfer!)
    fi_front_v = 1.25                      # Exact 8.5 cm back from front canyon corner (i=0)
    fi_rear_v  = arc_n - 1.25              # Exact 8.5 cm forward from rear canyon corner (i=40 -> 38.75)
    # Exact drum arc index dead-above the circular chin cutout center (i=2..10 -> x_ch_c ~ 0.8475 m)!
    _ang_lim_p = math.acos(x_in_c / r_drum)
    _x_ch_c0 = 0.5 * (r_drum * math.cos(_ang_lim_p - 2.0 * _ang_lim_p * (2.0 / arc_n)) +
                      r_drum * math.cos(_ang_lim_p - 2.0 * _ang_lim_p * (10.0 / arc_n)))
    fi_port_c  = (_ang_lim_p - math.acos(_x_ch_c0 / r_drum)) / (2.0 * _ang_lim_p) * arc_n

    def _drum_pt_norm_at(lifted, fnorms, fi):
        idx = max(0, min(arc_n - 1, int(math.floor(fi))))
        t = fi - idx
        return lifted[idx].lerp(lifted[idx + 1], t), fnorms[idx]

    def _add_drum_horiz_ring(lifted, fnorms, z_ring, i_start_f, i_end_f, miter_start=0, miter_end=0):
        """Lay an unbroken horizontal drum seam strip from i_start_f to i_end_f.
        `miter_start` / `miter_end`: +1 = 45-deg L-miter turning UP (+Z), -1 = turning DOWN (-Z), 0 = square end."""
        acc_s = 0.0
        i_s = int(math.floor(i_start_f))
        frac_s = i_start_f - i_s
        i_full = int(math.floor(i_end_f))
        frac_e = i_end_f - i_full
        segs = []
        if frac_s > 1e-4:
            segs.append((lifted[i_s].lerp(lifted[i_s + 1], frac_s), lifted[i_s + 1], fnorms[i_s]))
            i_loop_start = i_s + 1
        else:
            i_loop_start = i_s
        for i in range(i_loop_start, i_full):
            segs.append((lifted[i], lifted[i + 1], fnorms[i]))
        if frac_e > 1e-4:
            segs.append((lifted[i_full], lifted[i_full].lerp(lifted[i_full + 1], frac_e), fnorms[i_full]))
        n_segs = len(segs)
        for idx_sg, (p0, p1, fn) in enumerate(segs):
            seg_v = p1 - p0
            seg_l = seg_v.length
            t_dir = seg_v / max(seg_l, 1e-6)
            ua, ub = acc_s * u_scale, (acc_s + seg_l) * u_scale
            acc_s += seg_l
            # Apply exact 45-deg L-miter shifts at start/end corners (outer edge extends hw, inner pulls back hw!)
            p0_lo = Vector((p0.x, p0.y, z_ring - hw))
            p0_hi = Vector((p0.x, p0.y, z_ring + hw))
            p1_lo = Vector((p1.x, p1.y, z_ring - hw))
            p1_hi = Vector((p1.x, p1.y, z_ring + hw))
            if idx_sg == 0 and miter_start != 0:
                if miter_start > 0:    # turns UP (+Z): bottom edge outer (-t*hw), top edge inner (+t*hw)
                    p0_lo = p0_lo - t_dir * hw
                    p0_hi = p0_hi + t_dir * hw
                else:                  # turns DOWN (-Z): top edge outer (-t*hw), bottom edge inner (+t*hw)
                    p0_hi = p0_hi - t_dir * hw
                    p0_lo = p0_lo + t_dir * hw
            if idx_sg == n_segs - 1 and miter_end != 0:
                if miter_end > 0:      # turns UP (+Z): bottom edge outer (+t*hw), top edge inner (-t*hw)
                    p1_lo = p1_lo + t_dir * hw
                    p1_hi = p1_hi - t_dir * hw
                else:                  # turns DOWN (-Z): top edge outer (+t*hw), bottom edge inner (-t*hw)
                    p1_hi = p1_hi + t_dir * hw
                    p1_lo = p1_lo - t_dir * hw
            _add_uv_face(
                bm_a4c, uv_a4c,
                (p0_lo, p1_lo, p1_hi, p0_hi),
                [(ua, v0_s), (ub, v0_s), (ub, v1_s), (ua, v1_s)], normal_hint=fn,
            )

    def _add_drum_vert_mitered(p_xy, fn, z0, z1, miter_bot=0, miter_top=0):
        """Vertical drum seam with exact 45-deg L-miters matching `_add_drum_horiz_ring`:
        `miter_bot`/`miter_top`: +1 = horizontal joins on +side_v (+Y rear), -1 = joins on -side_v (-Y front), 0 = square."""
        side_v = Vector((0.0, 0.0, 1.0)).cross(fn).normalized()
        if side_v.y < 0.0:
            side_v = -side_v
        # Split cleanly into <=0.25 m segments so shading & vertex packing stay razor-crisp
        L_v = z1 - z0
        n_v = max(2, int(math.ceil(L_v / 0.25)))
        for k_v in range(n_v):
            za = z0 + L_v * (k_v / n_v)
            zb = z0 + L_v * ((k_v + 1) / n_v)
            ua, ub = (za - z0) * u_scale, (zb - z0) * u_scale
            p_a_neg = Vector((p_xy.x, p_xy.y, za)) - side_v * hw
            p_a_pos = Vector((p_xy.x, p_xy.y, za)) + side_v * hw
            p_b_neg = Vector((p_xy.x, p_xy.y, zb)) - side_v * hw
            p_b_pos = Vector((p_xy.x, p_xy.y, zb)) + side_v * hw
            if k_v == 0 and miter_bot != 0:
                if miter_bot > 0:      # horiz joins on +side_v: -side_v outer (-Z hw), +side_v inner (+Z hw)
                    p_a_neg.z -= hw
                    p_a_pos.z += hw
                else:                  # horiz joins on -side_v: +side_v outer (-Z hw), -side_v inner (+Z hw)
                    p_a_pos.z -= hw
                    p_a_neg.z += hw
            if k_v == n_v - 1 and miter_top != 0:
                if miter_top > 0:      # horiz joins on +side_v: -side_v outer (+Z hw), +side_v inner (-Z hw)
                    p_b_neg.z += hw
                    p_b_pos.z -= hw
                else:                  # horiz joins on -side_v: +side_v outer (+Z hw), -side_v inner (-Z hw)
                    p_b_pos.z += hw
                    p_b_neg.z -= hw
            _add_uv_face(
                bm_a4c, uv_a4c,
                (p_a_neg, p_b_neg, p_b_pos, p_a_pos),
                [(ua, v0_s), (ub, v0_s), (ub, v1_s), (ua, v1_s)], normal_hint=fn,
            )

    z_top_deck = z_from_h(h_top) + DL
    n_up = Vector((0.0, 0.0, 1.0))

    for sx in (-1.0, 1.0):
        pts, fnorms, lifted = _drum_lifted_ring(d, sx, r_drum, arc_n, DL)

        # (a) Top horizontal seam (h=1.595): 45-deg L-miter at front corner (fi=1.25 turning DOWN) -> flush into box (19.94)!
        _add_drum_horiz_ring(lifted, fnorms, z_top_line, fi_front_v, 19.94, miter_start=-1, miter_end=0)
        # (b) Bottom horizontal seam (h=0.295): 45-deg L-miters at BOTH front (fi=1.25) AND rear (fi=38.75) turning UP!
        _add_drum_horiz_ring(lifted, fnorms, z_bot_line, fi_front_v, fi_rear_v, miter_start=+1, miter_end=+1)

        # (c) Front vertical border seam (fi=1.25): exact 45-deg L-miters at BOTH top and bottom corners (+side_v rear)!
        p_fv, fn_fv = _drum_pt_norm_at(lifted, fnorms, fi_front_v)
        _add_drum_vert_mitered(p_fv, fn_fv, z_bot_line, z_top_line, miter_bot=+1, miter_top=+1)

        # (d) Rear vertical border seam (fi=38.75): exact 45-deg L-miter at bottom corner (-side_v front) -> into box underside!
        p_rv, fn_rv = _drum_pt_norm_at(lifted, fnorms, fi_rear_v)
        _add_drum_vert_mitered(p_rv, fn_rv, z_bot_line, z_from_h(d["prong_h_bot"] - 0.010), miter_bot=-1, miter_top=0)

        # (e) Signature DoK vertical stem groove rising straight UP from the chamfered outer chin socket lip (h=0.699)!
        p_ps, fn_ps = _drum_pt_norm_at(lifted, fnorms, fi_port_c)
        side_ps = Vector((0.0, 0.0, 1.0)).cross(fn_ps).normalized()
        if side_ps.y < 0.0:
            side_ps = -side_ps
        _add_strip_segment(
            bm_a4c, uv_a4c,
            Vector((p_ps.x, p_ps.y, z_from_h(0.699))), Vector((p_ps.x, p_ps.y, z_from_h(1.080))),
            fn_ps, 0.015, side_override=side_ps, cap_start=False, cap_end=True, cross_w=0.015,
        )
        # (Top deck stays 100% seam-free — carries bold 3D beveled dark gunmetal curved inlay arcs in build_receiver.py!)

        # (f) Closed mitred 8-corner chamfered border seam centered EXACTLY on the ExhaustPipe / PaintedMetal_Colorable
        #     material border on the inner canyon wall (clears restored concentric D-vent floor h_deck=1.745 cleanly!)
        canyon_ex_yz = [
            (1.466, z_from_h(0.395)), (1.511, z_from_h(0.350)), (3.489, z_from_h(0.350)), (3.534, z_from_h(0.395)),
            (3.534, z_from_h(1.645)), (3.464, z_from_h(1.715)), (1.536, z_from_h(1.715)), (1.466, z_from_h(1.645)),
        ]
        _add_closed_poly_seam_x(
            bm_a4c, uv_a4c, sx * (x_in_c - DL),
            canyon_ex_yz, Vector((-sx, 0.0, 0.0)), width=0.017,
        )

    zb_drum = d["z_bore"]  # Exact center of enlarged R=0.505 breech clamshell (h=1.250!)
    r_clam = 0.505
    # COMPLETE, CONTINUOUS EDGE-TO-EDGE CLAMSHELL PANEL SEAMS WRAPPING AROUND TOP & BOTTOM EDGES:
    # Build evaluated BVHTree of Breech_DorsalCore (with its 4 mm bevel!) so both ring seams wrap smoothly down the
    # 6.3 cm dorsal (±9.5 deg) & ventral (±168 deg) thickness edges right into the dark inner core!
    clam_bvh = None
    clam_obj = bpy.data.objects.get("Breech_DorsalCore")
    if clam_obj is not None:
        dg_c = sc.view_layers[0].depsgraph
        dg_c.update()
        ev_c = clam_obj.evaluated_get(dg_c)
        me_c = ev_c.to_mesh()
        me_c.transform(clam_obj.matrix_world)
        bm_ctmp = bmesh.new()
        bm_ctmp.from_mesh(me_c)
        ev_c.to_mesh_clear()
        clam_bvh = BVHTree.FromBMesh(bm_ctmp)
        bm_ctmp.free()

    def _add_clamshell_wrap_ring_seam(y_pos, width=0.014):
        hw_c = 0.5 * width
        y_side = Vector((0.0, 1.0, 0.0))
        u0_c, v0_c, u1_c, v1_c = UV_PANEL_LINE
        for sx in (-1.0, 1.0):
            a_top = math.radians(sx * 9.5)
            a_bot = math.radians(sx * 168.0)
            r_dir_top = Vector((math.sin(a_top), 0.0, math.cos(a_top)))
            r_dir_bot = Vector((math.sin(a_bot), 0.0, math.cos(a_bot)))
            # Inward-facing edge wall normals (pointing toward X=0 dorsal/ventral center slot)
            n_ed_top = Vector((-sx * math.cos(math.radians(9.5)), 0.0, math.sin(math.radians(9.5)))).normalized()
            n_ed_bot = Vector((-sx * math.cos(math.radians(12.0)), 0.0, -math.sin(math.radians(12.0)))).normalized()
            ctr_c = Vector((0.0, y_pos, zb_drum))

            probe_pts = []
            # 1. Top edge thickness wall (r=0.448 -> 0.501, hugging dorsal edge inside slot!)
            for rr in (0.448, 0.466, 0.484, 0.497, 0.5005):
                probe_pts.append((ctr_c + r_dir_top * rr + n_ed_top * 0.003, DL))
            # 2. Top 4 mm corner bevel (3 dense samples wrapping tightly around chamfer -> zero chord dip!)
            for t_b in (0.20, 0.50, 0.80):
                b_dir = (n_ed_top * (1.0 - t_b) + r_dir_top * t_b).normalized()
                probe_pts.append((ctr_c + r_dir_top * 0.503 + b_dir * 0.004, DL + 0.0003))
            # 3. Outer curved clamshell arc (10.0 deg -> 167.5 deg, 64 dense steps -> chord sag < 0.08 mm!)
            n_arc = 64
            for k in range(n_arc + 1):
                deg = sx * (10.0 + (167.5 - 10.0) * (k / n_arc))
                ar = math.radians(deg)
                probe_pts.append((ctr_c + Vector((math.sin(ar), 0.0, math.cos(ar))) * 0.507, DL + 0.0004))
            # 4. Bottom 4 mm corner bevel (3 dense samples!)
            for t_b in (0.20, 0.50, 0.80):
                b_dir = (r_dir_bot * (1.0 - t_b) + n_ed_bot * t_b).normalized()
                probe_pts.append((ctr_c + r_dir_bot * 0.503 + b_dir * 0.004, DL + 0.0003))
            # 5. Bottom edge thickness wall (r=0.5005 -> 0.448, hugging ventral edge into slot!)
            for rr in (0.5005, 0.497, 0.484, 0.466, 0.448):
                probe_pts.append((ctr_c + r_dir_bot * rr + n_ed_bot * 0.003, DL))

            pts_s, norms_s = [], []
            for pr, lift_c in probe_pts:
                if clam_bvh is not None:
                    loc, nrm, _, _ = clam_bvh.find_nearest(pr)
                    if loc is not None and nrm.length > 1e-4:
                        n_u = nrm.normalized()
                        p_l = Vector((loc.x, y_pos, loc.z)) + n_u * lift_c
                        if not pts_s or (p_l - pts_s[-1]).length > 0.0012:
                            pts_s.append(p_l)
                            norms_s.append(n_u)
            u_acc = 0.0
            for k in range(len(pts_s) - 1):
                pa, pb = pts_s[k], pts_s[k + 1]
                seg_l = (pb - pa).length
                if seg_l < 1e-4:
                    continue
                n_m = (norms_s[k] + norms_s[k + 1]).normalized()
                ua, ub = u_acc * u_scale, (u_acc + seg_l) * u_scale
                u_acc += seg_l
                _add_uv_face(
                    bm_a4c, uv_a4c,
                    (pa - y_side * hw_c, pb - y_side * hw_c, pb + y_side * hw_c, pa + y_side * hw_c),
                    [(ua, v0_c), (ub, v0_c), (ub, v1_c), (ua, v1_c)],
                    normal_hint=n_m,
                )

    _add_clamshell_wrap_ring_seam(3.32, width=0.014)
    _add_clamshell_wrap_ring_seam(3.90, width=0.014)
    for sx in (-1.0, 1.0):
        # Continuous 3-span longitudinal seam at ±62 deg (zero orphan dead-ends; clean pointed T-joins at both ring seams!)
        _add_cyl_y_long_seam(bm_a4c, uv_a4c, 2.93, 3.32, zb_drum, r_clam, sx * 62.0, width=0.014, cap_start=False, cap_end=True)
        _add_cyl_y_long_seam(bm_a4c, uv_a4c, 3.32, 3.90, zb_drum, r_clam, sx * 62.0, width=0.014, cap_start=True,  cap_end=True)
        _add_cyl_y_long_seam(bm_a4c, uv_a4c, 3.90, 4.33, zb_drum, r_clam, sx * 62.0, width=0.014, cap_start=True,  cap_end=False)

    _finalize_decal_obj(bm_a4c, "Decals_DrumSeams", col, "Atlas4_Colorable", root, smooth=True)

    # =========================================================================
    # 2. Atlas4_Darker: ENLARGED, PROPORTIONAL PANEL SEAMS ON BOTH OUTER *AND* INNER CAPACITOR BOX WALLS
    #    (5.5 cm balanced margins top/bottom, 6 cm fore/aft between cheek vent & aft radiator, bolder 20 mm seam width!)
    # =========================================================================
    bm_a4d = bmesh.new()
    uv_a4d = bm_a4d.loops.layers.uv.verify()
    x_prong_out = d["prong_x_out"]
    x_prong_in  = d["prong_x_in"]
    h_pbot_a4, h_ptop_a4 = d["prong_h_bot"], d["prong_h_top"]
    px_c_a4 = 0.5 * (x_prong_in + x_prong_out)
    for sx in (-1.0, 1.0):
        n_out = Vector((sx, 0.0, 0.0))
        x_d = sx * (x_prong_out + DL)
        z_p_lo = z_from_h(h_pbot_a4 + 0.055)  # h = 0.880
        z_p_hi = z_from_h(h_ptop_a4 - 0.055)  # h = 1.620

        # OUTER FLANK — TRUE DoK SOURCE LAYOUT (owner green markup!):
        # Zone 1: Narrow vertical 2-port + bottom sub-box strip (Y=3.59..3.85) with horizontal sub-divider at h=1.030!
        _add_closed_rect_seam_x(bm_a4d, uv_a4d, x_d, 3.59, 3.85, z_p_lo, z_p_hi, n_out, width=0.018)
        _add_strip_segment(
            bm_a4d, uv_a4d,
            Vector((x_d, 3.59, z_from_h(1.030))), Vector((x_d, 3.85, z_from_h(1.030))),
            n_out, width=0.018, side_override=Vector((0.0, 0.0, 1.0)),
            cap_start=True, cap_end=True, cross_w=0.018,
        )
        # Zone 2 + Zone 3: ONE long unbroken rectangular side panel (Y=3.92..5.20, 4 corner bolts only!)
        #                  connected directly at Y=5.20 to the rear 6-slot horizontal vent bay (Y=5.20..5.97)!
        _add_closed_rect_seam_x(bm_a4d, uv_a4d, x_d, 3.92, 5.97, z_p_lo, z_p_hi, n_out, width=0.020)
        _add_strip_segment(
            bm_a4d, uv_a4d,
            Vector((x_d, 5.20, z_p_lo)), Vector((x_d, 5.20, z_p_hi)),
            n_out, width=0.020, side_override=Vector((0.0, 1.0, 0.0)),
            cap_start=True, cap_end=True, cross_w=0.020,
        )

        # INNER WALL (|X|=0.54, facing breech canyon): matching single big rectangular panel (Y=3.67..5.20)
        # connected directly at Y=5.20 to the matching 6-slot horizontal vent bay (Y=5.20..5.97)!
        n_in = Vector((-sx, 0.0, 0.0))
        x_di = sx * (x_prong_in - DL)
        _add_closed_rect_seam_x(bm_a4d, uv_a4d, x_di, 3.67, 5.97, z_p_lo, z_p_hi, n_in, width=0.020)
        _add_strip_segment(
            bm_a4d, uv_a4d,
            Vector((x_di, 5.20, z_p_lo)), Vector((x_di, 5.20, z_p_hi)),
            n_in, width=0.020, side_override=Vector((0.0, 1.0, 0.0)),
            cap_start=True, cap_end=True, cross_w=0.020,
        )

        # Rear vent bay (Y=5.20..5.97): 5 evenly spaced horizontal seams creating 6 EQUAL horizontal vent strips
        # copied cleanly on BOTH outer flank and inner canyon wall, T-joining into Y=5.20 & Y=5.97!
        for x_side_v, n_side_v in ((x_d, n_out), (x_di, n_in)):
            for k_row in range(1, 6):
                h_row = (h_pbot_a4 + 0.055) + (h_ptop_a4 - h_pbot_a4 - 0.110) * (k_row / 6.0)
                _add_strip_segment(
                    bm_a4d, uv_a4d,
                    Vector((x_side_v, 5.20, z_from_h(h_row))), Vector((x_side_v, 5.97, z_from_h(h_row))),
                    n_side_v, width=0.018, side_override=Vector((0.0, 0.0, 1.0)),
                    cap_start=True, cap_end=True, cross_w=0.020,
                )

        # SOLID ANGLED CHEEK ARMOR PLATE (10.05 deg flare, Y=2.84..3.54, h=0.870..1.630):
        # Flush 45-deg mitred Atlas4_Darker panel seam inset 5.5 cm fore/aft and 4.5 cm top/bottom!
        slope_ck = (1.376 - 1.252) / (3.54 - 2.84)
        n_ck = Vector((sx * 1.0, -slope_ck, 0.0)).normalized()
        u_ck = Vector((sx * slope_ck, 1.0, 0.0)).normalized()
        v_ck = Vector((0.0, 0.0, 1.0))
        y_ck0, y_ck1 = 2.895, 3.485
        z_ck0, z_ck1 = z_from_h(h_pbot_a4 + 0.090), z_from_h(h_ptop_a4 - 0.090)
        x_ck0 = 1.252 + slope_ck * (y_ck0 - 2.84)
        x_ck1 = 1.252 + slope_ck * (y_ck1 - 2.84)
        hw_ck = 0.010
        c_ck = [
            Vector((sx * x_ck0, y_ck0, z_ck0)) + n_ck * DL,
            Vector((sx * x_ck1, y_ck1, z_ck0)) + n_ck * DL,
            Vector((sx * x_ck1, y_ck1, z_ck1)) + n_ck * DL,
            Vector((sx * x_ck0, y_ck0, z_ck1)) + n_ck * DL,
        ]
        # Outward/inward 45-deg mitre offsets in the angled cheek plane (u_ck, v_ck)
        s_signs = [(-1.0, -1.0), (1.0, -1.0), (1.0, 1.0), (-1.0, 1.0)]
        u0_ck, v0_ck, u1_ck, v1_ck = UV_PANEL_LINE
        for k_e in range(4):
            k_n = (k_e + 1) % 4
            pa_c, pb_c = c_ck[k_e], c_ck[k_n]
            sa_u, sa_v = s_signs[k_e]
            sb_u, sb_v = s_signs[k_n]
            oa = (u_ck * sa_u + v_ck * sa_v) * hw_ck
            ob = (u_ck * sb_u + v_ck * sb_v) * hw_ck
            seg_len = (pb_c - pa_c).length
            _add_uv_face(
                bm_a4d, uv_a4d,
                (pa_c + oa, pb_c + ob, pb_c - ob, pa_c - oa),
                [(0.0, v0_ck), (seg_len * 0.5, v0_ck), (seg_len * 0.5, v1_ck), (0.0, v1_ck)],
                normal_hint=n_ck,
            )
    # Build evaluated BVHTree of Barrel_ThreeBlades so wrap-around cross-seams hug the bevelled outer blade ridge at exact DL!
    blade_bvh = None
    blade_obj = bpy.data.objects.get("Barrel_ThreeBlades")
    if blade_obj is not None:
        dg_b = sc.view_layers[0].depsgraph
        dg_b.update()
        ev_b = blade_obj.evaluated_get(dg_b)
        me_b = ev_b.to_mesh()
        me_b.transform(blade_obj.matrix_world)
        bm_tmp = bmesh.new()
        bm_tmp.from_mesh(me_b)
        ev_b.to_mesh_clear()
        blade_bvh = BVHTree.FromBMesh(bm_tmp)
        bm_tmp.free()

    # Inlay `Atlas4_Darker #5` (Perforated bare-metal band) 360 deg at EQUAL FULL 48 mm WIDTH across all 6 equal
    # 52 mm breech valleys (4 forward Y=1.896..2.154 r=0.441 + 2 rear Y=4.631 r=0.438 & Y=4.951 r=0.432)!
    u0_pb, v0_pb, u1_pb, v1_pb = UV_PERF_BAND
    n_pb_segs = 60
    breech_valleys = [
        (1.896, 0.441, 0.048), (1.982, 0.441, 0.048), (2.068, 0.441, 0.048), (2.154, 0.441, 0.048),
        (4.631, 0.438, 0.048), (4.951, 0.432, 0.048),
    ]
    for y_v, r_v, w_v in breech_valleys:
        hw_v = 0.5 * w_v
        r_vl = r_v + DL / math.cos(math.pi / n_pb_segs)
        circ_v = 2.0 * math.pi * r_v
        # Preserve exact 1024x183 (5.60:1) aspect ratio with integer seamless wrap around 360 deg!
        n_rep = max(8, int(round(circ_v / (w_v * 5.60))))
        for k_v in range(n_pb_segs):
            a0 = 2.0 * math.pi * k_v / n_pb_segs
            a1 = 2.0 * math.pi * (k_v + 1) / n_pb_segs
            am = 0.5 * (a0 + a1)
            p0 = Vector((r_vl * math.cos(a0), y_v, zb_drum + r_vl * math.sin(a0)))
            p1 = Vector((r_vl * math.cos(a1), y_v, zb_drum + r_vl * math.sin(a1)))
            fn_v = Vector((math.cos(am), 0.0, math.sin(am))).normalized()
            ua = n_rep * (k_v / n_pb_segs)
            ub = n_rep * ((k_v + 1) / n_pb_segs)
            _add_uv_face(
                bm_a4d, uv_a4d,
                (Vector((p0.x, y_v - hw_v, p0.z)), Vector((p1.x, y_v - hw_v, p1.z)),
                 Vector((p1.x, y_v + hw_v, p1.z)), Vector((p0.x, y_v + hw_v, p0.z))),
                [(ua, v0_pb), (ub, v0_pb), (ub, v1_pb), (ua, v1_pb)],
                normal_hint=fn_v,
            )

    # Barrel blade lengthwise Chrome/VeryDark border seams + U-wrap cross-cutting seams over dark outer spine!
    _add_blade_flank_seams(bm_a4d, uv_a4d, d, blade_bvh=blade_bvh, width=0.014)
    _finalize_decal_obj(bm_a4d, "Decals_BoxPanelLines", col, "Atlas4_Darker", root, smooth=False)

    # =========================================================================
    # 3. Atlas3_Colorable: PURE DoK DRUM BODY FEATURES (100% matched to ref_dok_drum_markup.png!)
    #    - Lower-front flush circular port (#10) aligned dead-under the vertical stem groove (fi=6.2)!
    #    - Upper-mid horizontal dark recessed slot (#38) tucked flush directly beneath the top border line (h=1.46..1.635)!
    #    - Lower-rear 4-slit angled diagonal intake vent (4 x #15 pill slots tilted 24 deg, right above bottom skirt line!)
    #    - ZERO mailbox hatch #31, ZERO polka-dot drum corner bolts!
    # =========================================================================
    bm_a3c = bmesh.new()
    uv_a3c = bm_a3c.loops.layers.uv.verify()

    for sx in (-1.0, 1.0):
        # (a) Lower-front circular port moved to forward-facing recessed darker-metal chin cutout (Atlas3_Darker #4 below!)

        # (b) Upper-mid lengthwise long pill slot (#20, rotated horizontal) on right (-X) drum upper edge (owner request!)
        if sx < 0:
            _add_curved_drum_panel(bm_a3c, uv_a3c, d, sx, 12.0, 18.4, z_from_h(1.425), z_from_h(1.515), UV_LONG_SLOT, arc_n=arc_n, rot90=True)

        # (c) Lower-rear 4-slit angled diagonal vent (4 crisp parallel tilted dark pill slots #15 matching green markup \\\\!)
        pts, fnorms, lifted = _drum_lifted_ring(d, sx, r_drum, arc_n, DL)
        for fi_slit in (24.0, 25.4, 26.8, 28.2):
            idx = int(math.floor(fi_slit))
            t = fi_slit - idx
            p_c = lifted[idx].lerp(lifted[idx + 1], t)
            p_c.z = z_from_h(0.460)
            fn = fnorms[idx]
            # Slight extra 0.6 mm lift so angled 16 cm slot stays strictly > 1.2 mm over cylinder chord across its width
            p_c = p_c + fn * 0.0006
            u_dir = Vector((0.0, 0.0, 1.0)).cross(fn).normalized()
            if u_dir.y < 0.0:
                u_dir = -u_dir
            # Tilt top toward front (-Y) / bottom toward rear (+Y): matches \\\\ in ref_dok_drum_markup.png!
            _add_flat_quad(
                bm_a3c, uv_a3c, p_c, u_dir, Vector((0.0, 0.0, 1.0)),
                width=0.068, height=0.160, uv_box=UV_PILL_SLOT, normal_out=fn, rot_deg=24.0,
            )

        # (c2) Logical painted armor-plate perimeter rivets (`Atlas3_Colorable #14`) seated cleanly inside the drum's
        #      Atlas4_Colorable top & bottom border seams (pure top rail h=1.553 + bottom rail h=0.337, zero orphan mid-rivets!)
        drum_rivets = (
            [(fi_r, 1.553) for fi_r in (2.4, 7.6, 12.8, 18.0)]
            + [(fi_r, 0.337) for fi_r in (2.4, 8.8, 15.2, 21.6, 31.2, 37.4)]
        )
        for fi_r, h_r in drum_rivets:
            p_rv_d, fn_rv_d = _drum_pt_norm_at(lifted, fnorms, fi_r)
            p_rv_d = Vector((p_rv_d.x, p_rv_d.y, z_from_h(h_r))) + fn_rv_d * 0.0002
            u_rv_d = Vector((0.0, 0.0, 1.0)).cross(fn_rv_d).normalized()
            if u_rv_d.y < 0.0:
                u_rv_d = -u_rv_d
            _add_flat_quad(
                bm_a3c, uv_a3c, p_rv_d, u_rv_d, Vector((0.0, 0.0, 1.0)),
                width=0.026, height=0.026, uv_box=UV_SUNKEN_BOLT, normal_out=fn_rv_d,
            )

        # (d) 1.5x sabot muzzle coupler (R=0.275): 3-point forward-pointing triangle of lengthwise oval vents per side
        #     placed cleanly between the 120-deg blades (±44 deg, ±62 deg & ±80 deg -> completely clear of 0/120/240 deg blades!)
        z_bore_c = d["z_bore"]
        r_coup_c = d["coupler_r"]
        for (yy_ov, deg_ov) in ((0.75, sx * 44.0), (0.75, sx * 80.0), (0.50, sx * 62.0)):
            _add_cyl_y_oval_slot(
                bm_a3c, uv_a3c, yy_ov, z_bore_c, r_coup_c, deg_ov,
                len_y=0.160, arc_w=0.078, uv_box=UV_PILL_SLOT, segs_arc=8,
            )

        # (e) Rear top painted breech clamshell extra detail (on enlarged R=0.505 shells between complete ring seams!)
        for yy_sh in (3.50, 3.72):
            _add_cyl_y_oval_slot(
                bm_a3c, uv_a3c, yy_sh, zb_drum, r_clam, sx * 30.0,
                len_y=0.155, arc_w=0.072, uv_box=UV_PILL_SLOT, segs_arc=6,
            )
        _add_cyl_y_oval_slot(
            bm_a3c, uv_a3c, 3.61, zb_drum, r_clam, sx * 84.0,
            len_y=0.240, arc_w=0.090, uv_box=UV_LONG_SLOT, segs_arc=6,
        )

    _finalize_decal_obj(bm_a3c, "Decals_DrumPanelsAndBolts", col, "Atlas3_Colorable", root, smooth=True)

    # (d) Interactive Flush Curved Left-Side Ammo Access Hatch (`AmmoHatch_L_section_1`, Atlas3_Colorable #31)
    #     Sits directly 1.5 mm off the unbroken R=1.22 drum (ZERO faint outer 3D box!) and wired directly to `detector_inventory_1`!
    bm_ah = bmesh.new()
    uv_ah = bm_ah.loops.layers.uv.verify()
    _add_curved_drum_panel(bm_ah, uv_ah, d, +1.0, 13.65, 19.35, z_from_h(0.660), z_from_h(1.260), UV_HINGED_LID, arc_n=arc_n)
    ah_obj = _finalize_decal_obj(bm_ah, "AmmoHatch_L_section_1", col, "Atlas3_Colorable", root, smooth=True)
    if ah_obj is not None:
        bb_h = [ah_obj.matrix_world @ Vector(c) for c in ah_obj.bound_box]
        lo_h = Vector([min(p[i] for p in bb_h) for i in range(3)])
        hi_h = Vector([max(p[i] for p in bb_h) for i in range(3)])
        ctr_h = 0.5 * (lo_h + hi_h)
        x_lo_e = lo_h.x - 0.025
        x_hi_e = min(1.248, hi_h.x + 0.022)
        wire_highlight_empty(
            sc, col, root, ah_obj, "detector_inventory_1",
            loc=(0.5 * (x_lo_e + x_hi_e), ctr_h.y, ctr_h.z),
            size_xyz=(x_hi_e - x_lo_e, (hi_h.y - lo_h.y) + 0.03, (hi_h.z - lo_h.z) + 0.03),
        )

    # =========================================================================
    # 4. Atlas3_Darker: Authentic DoK Box-Collar Vertical 2-Port + Vent Strip (ref_dok_ingame_right/left!),
    #    Clean Box Flank Plate Bolts, Symmetric TOP *AND* BOTTOM Capacitor Frame Bolts, Breech & Coupler Ports!
    # =========================================================================
    bm_a3d = bmesh.new()
    uv_a3d = bm_a3d.loops.layers.uv.verify()

    # (a) Breech clamshell shoulder military latches (`Atlas3_Darker #27`) + logical symmetric 3-plate corner fasteners
    #     (all 3 plates have matched front+rear pairs along ±20 deg & ±74 deg flanking the Y=3.32 & Y=3.90 wrap seams!)
    for sx in (-1.0, 1.0):
        _add_cyl_y_oval_slot(bm_a3d, uv_a3d, 4.12, zb_drum, r_clam, sx * 40.0, len_y=0.145, arc_w=0.064, uv_box=UV_LATCH_HANDLE, segs_arc=6)
        for yy_b in (3.08, 3.24, 3.40, 3.82, 3.98, 4.24):
            for deg_abs in (20.0, 74.0):
                _add_cyl_y_round_port(bm_a3d, uv_a3d, yy_b, zb_drum, r_clam, sx * deg_abs, 0.028, UV_SUNKEN_BOLT, segs_arc=4)

    # (a2) Forward-facing (-Y) darker-metal circular domed hub cap (`Atlas3_Darker #4`) seated as a 24-seg circular disc
    #      on the front face (Y=1.600) of the half-recessed, half-protruding circular chin boss (r_face=0.122 -> r_hc=0.116!)
    ang_lim_ch = math.acos(x_in_c / r_drum)
    x_ch_in  = r_drum * math.cos(ang_lim_ch - 2.0 * ang_lim_ch * (2.0 / arc_n))
    x_ch_out = r_drum * math.cos(ang_lim_ch - 2.0 * ang_lim_ch * (10.0 / arc_n))
    x_ch_ctr = 0.5 * (x_ch_in + x_ch_out)
    u0_hc, v0_hc, u1_hc, v1_hc = UV_HUB_CAP
    um_hc, vm_hc = 0.5 * (u0_hc + u1_hc), 0.5 * (v0_hc + v1_hc)
    du_hc, dv_hc = 0.5 * (u1_hc - u0_hc), 0.5 * (v1_hc - v0_hc)
    r_hc = 0.116
    n_seg_hc = 24
    for sx in (-1.0, 1.0):
        ctr_hc = Vector((sx * x_ch_ctr, 1.600 - DL, z_from_h(0.555)))
        u_hc = Vector((1.0, 0.0, 0.0))
        v_hc = Vector((0.0, 0.0, 1.0))
        n_hc = Vector((0.0, -1.0, 0.0))
        for k_hc in range(n_seg_hc):
            a0 = 2.0 * math.pi * k_hc / n_seg_hc
            a1 = 2.0 * math.pi * (k_hc + 1) / n_seg_hc
            p0 = ctr_hc + u_hc * (r_hc * math.cos(a0)) + v_hc * (r_hc * math.sin(a0))
            p1 = ctr_hc + u_hc * (r_hc * math.cos(a1)) + v_hc * (r_hc * math.sin(a1))
            uv0 = (um_hc + du_hc * math.cos(a0), vm_hc + dv_hc * math.sin(a0))
            uv1 = (um_hc + du_hc * math.cos(a1), vm_hc + dv_hc * math.sin(a1))
            _add_uv_face(bm_a3d, uv_a3d, (ctr_hc, p0, p1), [(um_hc, vm_hc), uv0, uv1], normal_hint=n_hc)

    # Full-size circular turbine grille decal on the R=0.345 rear breech end-cap (D=0.65 m, 16-seg disc -> zero overhang!)
    u0_tc, v0_tc, u1_tc, v1_tc = UV_TURBINE_CAP
    um_tc, vm_tc = 0.5 * (u0_tc + u1_tc), 0.5 * (v0_tc + v1_tc)
    du_tc, dv_tc = 0.5 * (u1_tc - u0_tc), 0.5 * (v1_tc - v0_tc)
    ctr_tc = Vector((0.0, 5.14 + DL, zb_drum))
    u_tc = Vector((-1.0, 0.0, 0.0))
    v_tc = Vector((0.0, 0.0, 1.0))
    n_tc = Vector((0.0, 1.0, 0.0))
    r_tc = 0.330
    n_seg_tc = 32
    for k_tc in range(n_seg_tc):
        a0 = 2.0 * math.pi * k_tc / n_seg_tc
        a1 = 2.0 * math.pi * (k_tc + 1) / n_seg_tc
        p0 = ctr_tc + u_tc * (r_tc * math.cos(a0)) + v_tc * (r_tc * math.sin(a0))
        p1 = ctr_tc + u_tc * (r_tc * math.cos(a1)) + v_tc * (r_tc * math.sin(a1))
        uv0 = (um_tc + du_tc * math.cos(a0), vm_tc + dv_tc * math.sin(a0))
        uv1 = (um_tc + du_tc * math.cos(a1), vm_tc + dv_tc * math.sin(a1))
        _add_uv_face(bm_a3d, uv_a3d, (ctr_tc, p0, p1), [(um_tc, vm_tc), uv0, uv1], normal_hint=n_tc)

    px_c = 0.5 * (d["prong_x_in"] + d["prong_x_out"])
    h_ptop = d["prong_h_top"]
    h_pbot = d["prong_h_bot"]

    for sx in (-1.0, 1.0):
        n_out = Vector((sx, 0.0, 0.0))
        u_dir = Vector((0.0, sx, 0.0))
        v_dir = Vector((0.0, 0.0, 1.0))

        # (b) Solid angled cheek armor plate: 4 crisp corner bolts (`Atlas3_Darker #14`, 26 mm) seated 4.5 cm inside the
        #     flush cheek panel seam (Y=2.940 & 3.440, h=0.960 & 1.540) — clean armored fairing, zero side slats!
        slope_ck = (1.376 - 1.252) / (3.54 - 2.84)
        n_ck = Vector((sx * 1.0, -slope_ck, 0.0)).normalized()
        u_ck = Vector((sx * slope_ck, 1.0, 0.0)).normalized()
        if sx < 0:
            u_ck = -u_ck
        for by_ck in (2.940, 3.440):
            bx_ck = 1.252 + slope_ck * (by_ck - 2.84)
            for bh_ck in (h_pbot + 0.135, h_ptop - 0.135):
                _add_flat_quad(
                    bm_a3d, uv_a3d,
                    center=Vector((sx * bx_ck, by_ck, z_from_h(bh_ck))) + n_ck * DL,
                    u_dir=u_ck, v_dir=v_dir, width=0.026, height=0.026,
                    uv_box=UV_SUNKEN_BOLT, normal_out=n_ck,
                )

        # (c) Zone 1: Two vertically stacked circular ports (`Atlas3_Darker #4`, 24-seg circular discs, D=152 mm)
        #     inside the narrow vertical column (Y=3.59..3.85, upper bay h=1.030..1.620 -> centers h=1.225 & h=1.425)!
        r_vp = 0.076
        n_seg_vp = 24
        for h_vp in (1.225, 1.425):
            ctr_vp = Vector((sx * (x_prong_out + DL), 3.720, z_from_h(h_vp)))
            for k_vp in range(n_seg_vp):
                a0 = 2.0 * math.pi * k_vp / n_seg_vp
                a1 = 2.0 * math.pi * (k_vp + 1) / n_seg_vp
                p0 = ctr_vp + u_dir * (r_vp * math.cos(a0)) + v_dir * (r_vp * math.sin(a0))
                p1 = ctr_vp + u_dir * (r_vp * math.cos(a1)) + v_dir * (r_vp * math.sin(a1))
                uv0 = (um_hc + du_hc * math.cos(a0), vm_hc + dv_hc * math.sin(a0))
                uv1 = (um_hc + du_hc * math.cos(a1), vm_hc + dv_hc * math.sin(a1))
                _add_uv_face(bm_a3d, uv_a3d, (ctr_vp, p0, p1), [(um_hc, vm_hc), uv0, uv1], normal_hint=n_out)

        # (c2) Zone 2: 4 CORNER BOLTS ONLY on the big unbroken rectangular outer panel (Y=3.92..5.20 -> Y=3.975 & 5.145)
        #      + 2 aligned forward nose-rib bolts (Y=2.63); ZERO bolts in rear 6-slot horizontal vent bay!
        h_ob_hi, h_ob_lo = h_ptop - 0.100, h_pbot + 0.100
        for by_b in (2.63, 3.975, 5.145):
            for bh_b in (h_ob_hi, h_ob_lo):
                _add_flat_quad(
                    bm_a3d, uv_a3d,
                    center=Vector((sx * (x_prong_out + DL), by_b, z_from_h(bh_b))),
                    u_dir=u_dir, v_dir=v_dir, width=0.026, height=0.026,
                    uv_box=UV_SUNKEN_BOLT, normal_out=n_out,
                )
        # Inner box wall big panel (Y=3.67..5.20): matching 4 corner bolts only (ZERO bolts in rear vent bay!)
        n_in_w = Vector((-sx, 0.0, 0.0))
        u_in_w = Vector((0.0, -sx, 0.0))
        h_ib_hi, h_ib_lo = h_ptop - 0.100, h_pbot + 0.100
        for by_i in (3.725, 5.145):
            for bh_i in (h_ib_hi, h_ib_lo):
                _add_flat_quad(
                    bm_a3d, uv_a3d,
                    center=Vector((sx * (x_prong_in - DL), by_i, z_from_h(bh_i))),
                    u_dir=u_in_w, v_dir=v_dir, width=0.026, height=0.026,
                    uv_box=UV_SUNKEN_BOLT, normal_out=n_in_w,
                )

        # (d) UNIFORM STRUCTURAL FRAME BOLTS ON TOP & BOTTOM CAPACITOR BAY RAILS + R3 (`Atlas3_Darker #10`) ROUND CAPS!
        for is_top in (True, False):
            z_face = z_from_h(h_ptop) + DL if is_top else z_from_h(h_pbot) - DL
            n_face = Vector((0.0, 0.0, 1.0)) if is_top else Vector((0.0, 0.0, -1.0))
            # Flat outer circular face of enlarged capacitor drum lives at h_top - 0.018 (top) / h_bot + 0.018 (bottom)
            z_cap_face = z_from_h(h_ptop - 0.018) + DL if is_top else z_from_h(h_pbot + 0.018) - DL
            for iy in range(3):
                yy = 4.015 + iy * 0.790
                # Enlarged R3 (`Atlas3_Darker #10` Keyed Bore) 24-seg circular cap disc (D=0.540 m on D=0.564 m drum,
                # zero square-corner overhang!), rotated 45 deg symmetrically outward on left (+X) & right (-X) boxes!
                u0_kb, v0_kb, u1_kb, v1_kb = UV_KEYED_BORE
                um_kb, vm_kb = 0.5 * (u0_kb + u1_kb), 0.5 * (v0_kb + v1_kb)
                du_kb, dv_kb = 0.5 * (u1_kb - u0_kb), 0.5 * (v1_kb - v0_kb)
                ctr_kb = Vector((sx * px_c, yy, z_cap_face))
                rot_kb = math.radians(sx * 45.0)
                ca_kb, sa_kb = math.cos(rot_kb), math.sin(rot_kb)
                u_kb = Vector((ca_kb, sa_kb, 0.0))
                v_kb = Vector((-sa_kb, ca_kb, 0.0))
                r_kb = 0.270
                n_seg_kb = 24
                for k_kb in range(n_seg_kb):
                    a0 = 2.0 * math.pi * k_kb / n_seg_kb
                    a1 = 2.0 * math.pi * (k_kb + 1) / n_seg_kb
                    p0 = ctr_kb + u_kb * (r_kb * math.cos(a0)) + v_kb * (r_kb * math.sin(a0))
                    p1 = ctr_kb + u_kb * (r_kb * math.cos(a1)) + v_kb * (r_kb * math.sin(a1))
                    uv0 = (um_kb + du_kb * math.cos(a0), vm_kb + dv_kb * math.sin(a0))
                    uv1 = (um_kb + du_kb * math.cos(a1), vm_kb + dv_kb * math.sin(a1))
                    _add_uv_face(bm_a3d, uv_a3d, (ctr_kb, p0, p1), [(um_kb, vm_kb), uv0, uv1], normal_hint=n_face)
            # Evenly pitched structural frame fasteners (~39.5 cm pitch, uniform 26 mm scale, front row Y=3.640 clears Y=3.625 inner step!):
            for y_fb in (3.640, 4.015, 4.410, 4.805, 5.200, 5.595, 5.990):
                for dx_f in (-0.329, 0.329):
                    _add_flat_quad(
                        bm_a3d, uv_a3d,
                        center=Vector((sx * px_c + dx_f, y_fb, z_face)),
                        u_dir=Vector((1.0, 0.0, 0.0)), v_dir=Vector((0.0, 1.0, 0.0)),
                        width=0.026, height=0.026, uv_box=UV_SUNKEN_BOLT, normal_out=n_face,
                    )

        # (e) Rear bulkhead dual-bay service access panel (Atlas3_Darker #33, 66x82 cm) bilaterally mirrored across X=0!
        _add_flat_quad(
            bm_a3d, uv_a3d,
            center=Vector((sx * px_c, d["prong_y_back"] + DL, d["z_bore"])),
            u_dir=Vector((-sx, 0.0, 0.0)), v_dir=Vector((0.0, 0.0, 1.0)),
            width=0.66, height=0.82, uv_box=UV_SERVICE_BAY, normal_out=Vector((0.0, 1.0, 0.0)),
        )

    # =========================================================================
    # 4A. Atlas3_Darker: DARK METAL SLATTED VENTS (`Atlas3_Darker #24`) INSIDE ALL 6 EQUAL-LENGTH BEVELED OUTER POCKETS!
    #     Identical symmetric 6-pocket layout on BOTH +X and -X sides (4 equal middles + 4 shorter ends; sensor sits inboard!)
    # =========================================================================
    ang_lim_top_deg = math.degrees(math.acos(x_in_c / r_top))
    ang_v0_deg = ang_lim_top_deg - 2.0 * ang_lim_top_deg * (TOP_VENT_I0 / arc_n)
    ang_v1_deg = ang_lim_top_deg - 2.0 * ang_lim_top_deg * (TOP_VENT_I1 / arc_n)
    z_pkt_decal = z_from_h(h_top - TOP_VENT_DEPTH) + DL
    end_inset_dec = 0.25  # Sits cleanly inside the 0.22-step 45-deg end bevels on the flat dark recessed floor!
    for sx in (-1.0, 1.0):
        for pa, pb in TOP_VENT_RANGES:
            a0_deg = ang_v0_deg + (ang_v1_deg - ang_v0_deg) * ((pa + end_inset_dec) / TOP_VENT_N)
            a1_deg = ang_v0_deg + (ang_v1_deg - ang_v0_deg) * ((pb - end_inset_dec) / TOP_VENT_N)
            segs_s = max(3, int(pb - pa))
            _add_top_arc_decal(
                bm_a3d, uv_a3d, sx, ym, z_pkt_decal,
                r_in=TOP_VENT_RIN + 0.013, r_out=TOP_VENT_ROUT - 0.013,
                deg_start=a0_deg, deg_end=a1_deg,
                uv_box=UV_SLATTED_VENT, segs=segs_s,
            )

    # =========================================================================
    # 5. Atlas2: Asymmetric Keen-Sized Stencils & Subtle Rear/Box Warning Sign
    # =========================================================================
    bm_a2 = bmesh.new()
    uv_a2 = bm_a2.loops.layers.uv.verify()

    # Barrel blade industrial details (HV coil feed port #39, cooling slots #20, muzzle trapezoid #6, bolts #14, stencil!)
    _add_blade_flank_details(bm_a3d, uv_a3d, bm_a2, uv_a2, d)
    _finalize_decal_obj(bm_a3d, "Decals_DarkPortsBoltsVents", col, "Atlas3_Darker", root, smooth=True)

    # =========================================================================
    # 4B. Terminal: NORMAL VANILLA COMPUTER KEYPAD SCREEN (`TerminalPanel_R_section_1`)
    #     Seated cleanly inside the simple 18 mm recessed deboss carved into the right (-X) capacitor box flank
    #     (no bulky detailed 3D keypad outline!) and wired directly to `detector_terminal_1`!
    # =========================================================================
    bm_btn = bmesh.new()
    uv_btn = bm_btn.loops.layers.uv.verify()
    ty_btn, tz_btn = 4.22, z_from_h(d["h_bore"] - 0.045)
    tw_btn, th_btn = 0.146, 0.250
    x_term_scr = -(x_prong_out - 0.018 + DL)
    _add_flat_quad(
        bm_btn, uv_btn,
        center=Vector((x_term_scr, ty_btn, tz_btn)),
        u_dir=Vector((0.0, -1.0, 0.0)), v_dir=Vector((0.0, 0.0, 1.0)),
        width=tw_btn, height=th_btn, uv_box=UV_TERMINAL_SCR, normal_out=Vector((-1.0, 0.0, 0.0)),
    )
    term_obj = _finalize_decal_obj(bm_btn, "TerminalPanel_R_section_1", col, "Terminal", root, smooth=False)
    if term_obj is not None:
        wire_highlight_empty(
            sc, col, root, term_obj, "detector_terminal_1",
            loc=(-1.210, ty_btn, tz_btn),
            size_xyz=(0.076, tw_btn + 0.04, th_btn + 0.04),
        )

    _add_curved_drum_panel(bm_a2, uv_a2, d, +1.0, 14.8, 18.2, z_from_h(1.335), z_from_h(1.367), UV_STENCIL_MXS, arc_n=arc_n)
    _add_curved_drum_panel(bm_a2, uv_a2, d, -1.0, 4.4, 6.6, z_from_h(1.44), z_from_h(1.472), UV_STENCIL_OB40, arc_n=arc_n)

    # Balanced subtle technical markings on BOTH box flanks (right: Energy Source + HV aligned cleanly above keypad!)
    _add_flat_quad(
        bm_a2, uv_a2,
        center=Vector((-(x_prong_out + DL), 4.25, z_from_h(d["h_bore"] + 0.185))),
        u_dir=Vector((0.0, -1.0, 0.0)), v_dir=Vector((0.0, 0.0, 1.0)),
        width=0.140, height=0.078, uv_box=UV_ENERGY_SIGN, normal_out=Vector((-1.0, 0.0, 0.0)),
    )
    _add_flat_quad(
        bm_a2, uv_a2,
        center=Vector((+(x_prong_out + DL), 4.56, z_from_h(d["h_bore"] + 0.155))),
        u_dir=Vector((0.0, +1.0, 0.0)), v_dir=Vector((0.0, 0.0, 1.0)),
        width=0.145, height=0.038, uv_box=UV_STENCIL_OB40, normal_out=Vector((+1.0, 0.0, 0.0)),
    )
    _finalize_decal_obj(bm_a2, "Decals_StencilsAndSigns", col, "Atlas2", root, smooth=False)

    # =========================================================================
    # 6. Decals: Asymmetric HV Warning Triangle (#38) + Pedestal Clamp Lug Hex Bolts (#4)
    # =========================================================================
    bm_dec = bmesh.new()
    uv_dec = bm_dec.loops.layers.uv.verify()

    _add_flat_quad(
        bm_dec, uv_dec,
        center=Vector((-(x_prong_out + DL), 4.11, z_from_h(d["h_bore"] + 0.185))),
        u_dir=Vector((0.0, -1.0, 0.0)), v_dir=Vector((0.0, 0.0, 1.0)),
        width=0.072, height=0.060, uv_box=UV_HV_TRIANGLE, normal_out=Vector((-1.0, 0.0, 0.0)),
    )
    # UNIFIED HEX BOLT DECALS (`Decals #4`) ON ALL 20 LOW 16 mm Metal_Dull 3D HEX BOSSES:
    # Verified directly from Decals_Atlas_A_01_cm.TIF pixels: Decals #4 is a FLAT-TOP hexagon (corners at 0/60/120/180/240/300 deg
    # with top/bottom flats at v1/v0 and left/right corners at u0/u1!). Mapping the 6 polygon vertices directly to those exact 6 UV
    # corners preserves 100% of the hex artwork unclipped and aligns 1:1 corner-to-corner with Blender's 6-seg cone!
    u0_hb, v0_hb, u1_hb, v1_hb = UV_HEX_BOLT
    um_hb, vm_hb = 0.5 * (u0_hb + u1_hb), 0.5 * (v0_hb + v1_hb)
    du_hb = 0.5 * (u1_hb - u0_hb)
    uvs_hex_exact = [
        (u1_hb,             vm_hb),  # k=0 (0 deg, right corner)
        (um_hb + 0.5*du_hb, v1_hb),  # k=1 (60 deg, top-right corner)
        (um_hb - 0.5*du_hb, v1_hb),  # k=2 (120 deg, top-left corner)
        (u0_hb,             vm_hb),  # k=3 (180 deg, left corner)
        (um_hb - 0.5*du_hb, v0_hb),  # k=4 (240 deg, bottom-left corner)
        (um_hb + 0.5*du_hb, v0_hb),  # k=5 (300 deg, bottom-right corner)
    ]

    def _add_hex_bolt_decal(center, u_ax, v_ax, n_out, r_dec, rot_deg):
        # Blender 5.3 create_cone(segments=6) places its 6 corners at 30/90/150/210/270/330 deg (+rot_deg)!
        verts_co = []
        for k in range(6):
            aw = math.radians(k * 60.0 + 30.0 + rot_deg)
            verts_co.append(center + u_ax * (r_dec * math.cos(aw)) + v_ax * (r_dec * math.sin(aw)))
        _add_uv_face(bm_dec, uv_dec, verts_co, list(uvs_hex_exact), normal_hint=n_out)

    # (a) 12 Base plate perimeter hex bolts (Pedestal_BaseBolts, h=0.111, R=0.056 -> r_dec=0.049 = ~92% flat top!)
    for i in range(12):
        ang = math.radians(i * 30.0 + 15.0)
        lx, ly = 1.135 * math.cos(ang), ym + 1.135 * math.sin(ang)
        _add_hex_bolt_decal(
            Vector((lx, ly, z_from_h(0.111) + DL)),
            Vector((1.0, 0.0, 0.0)), Vector((0.0, 1.0, 0.0)), Vector((0.0, 0.0, 1.0)),
            r_dec=0.049, rot_deg=(i * 47) % 360,
        )

    # (b) 8 Center fixed pedestal hex bolts (Receiver_LockdownBolts: 4 vertical base-foot + 4 fore/aft upper stanchion!)
    for idx_b, (sx_b, sy_b) in enumerate(((-1.0, -1.0), (1.0, -1.0), (-1.0, 1.0), (1.0, 1.0))):
        bx, by = sx_b * 0.295, ym + sy_b * 0.245
        _add_hex_bolt_decal(
            Vector((bx, by, z_from_h(0.361) + DL)),
            Vector((1.0, 0.0, 0.0)), Vector((0.0, 1.0, 0.0)), Vector((0.0, 0.0, 1.0)),
            r_dec=0.0385, rot_deg=(idx_b * 43 + 17) % 360,
        )
        _add_hex_bolt_decal(
            Vector((sx_b * 0.175, ym + sy_b * (0.216 + DL), z_from_h(0.700))),
            Vector((1.0, 0.0, 0.0)), Vector((0.0, 0.0, 1.0)), Vector((0.0, sy_b, 0.0)),
            r_dec=0.0385, rot_deg=(idx_b * 53 + 29) % 360,
        )

    # Restored Concentric Canyon-Edge D-Vents matching exact `dvent_outer_xy` contour (`ref_top_vents_markup.png`):
    # Seated cleanly 1.5 mm above Receiver_Cowls's own BlackMetal D-vent floor (8 mm clear of |X|=0.540 canyon edge!)
    x_in_dv = x_in_c + 0.008
    z_dvent = z_from_h(h_top - 0.055) + DL
    u0_dg, v0_dg, u1_dg, v1_dg = UV_DENSE_GRILLE
    du_dg, dv_dg = (u1_dg - u0_dg), (v1_dg - v0_dg)
    tile_m = 0.44
    for sx in (-1.0, 1.0):
        dv_pts = dvent_outer_xy(sx, ym, x_in_c=x_in_dv, r_dv=0.691, n_steps=26)
        # Split cleanly at midpoint (index 10, Y=ym) so both front & rear halves stay strictly in [v0_dg, v1_dg]!
        for k in range(len(dv_pts) - 1):
            x0_out, y0_pos = abs(dv_pts[k][0]),     dv_pts[k][1]
            x1_out, y1_pos = abs(dv_pts[k + 1][0]), dv_pts[k + 1][1]
            if max(x0_out, x1_out) - x_in_dv < 0.004:
                continue
            u_in = u0_dg
            u_o0 = u0_dg + min(1.0, max(0.0, (x0_out - x_in_dv) / tile_m)) * du_dg
            u_o1 = u0_dg + min(1.0, max(0.0, (x1_out - x_in_dv) / tile_m)) * du_dg
            v_0  = v0_dg + min(1.0, max(0.0, abs(y0_pos - ym) / tile_m)) * dv_dg
            v_1  = v0_dg + min(1.0, max(0.0, abs(y1_pos - ym) / tile_m)) * dv_dg
            _add_uv_face(
                bm_dec, uv_dec,
                (Vector((sx * x_in_dv, y0_pos, z_dvent)), Vector((sx * x0_out, y0_pos, z_dvent)),
                 Vector((sx * x1_out, y1_pos, z_dvent)), Vector((sx * x_in_dv, y1_pos, z_dvent))),
                [(u_in, v_0), (u_o0, v_0), (u_o1, v_1), (u_in, v_1)],
                normal_hint=Vector((0.0, 0.0, 1.0)),
            )

    _finalize_decal_obj(bm_dec, "Decals_WarningsAndLugBolts", col, "Decals", root, smooth=False)

    # (Structural fillet welds removed — one-piece beveled collars & pedestal gussets mate cleanly without floating corner strips!)

    # =========================================================================
    # 8. Built-in BVHTree Ray-Cast Gap & Obstruction Verification!
    # =========================================================================
    _verify_decals_raycast(sc, col)


def _verify_decals_raycast(sc, col):
    dg = sc.view_layers[0].depsgraph
    dg.update()

    bm_solid = bmesh.new()
    for o in col.objects:
        if o.type != 'MESH' or o.get("is_decal"):
            continue
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        me.transform(o.matrix_world)
        bm_solid.from_mesh(me)
        ev.to_mesh_clear()
    bvh = BVHTree.FromBMesh(bm_solid)
    bm_solid.free()

    print("=== Stage 7 In-Game DoK Decal Ray-Cast Gap & Obstruction Check ===")
    total_faces = 0
    bad_gaps = 0
    obstructed = 0
    for o in sorted(col.objects, key=lambda x: x.name):
        if o.type != 'MESH' or not o.get("is_decal"):
            continue
        me = o.data
        mw = o.matrix_world
        gaps = []
        obs_cnt = 0
        miss_cnt = 0
        for p in me.polygons:
            total_faces += 1
            c = mw @ p.center
            n = (mw.to_3x3() @ p.normal).normalized()
            loc, _, _, dist = bvh.ray_cast(c + n * 0.0005, -n, 0.06)
            if loc is None:
                miss_cnt += 1
                print(f"    [MISS] {o.name} face@{tuple(round(v,3) for v in c)} n={tuple(round(v,2) for v in n)}")
            else:
                g = dist - 0.0005
                gaps.append(g)
                if g < 0.0007 or g > 0.025:
                    bad_gaps += 1
                    print(f"    [GAP]  {o.name} face@{tuple(round(v,3) for v in c)} gap={g*1000:.2f}mm")
            oloc, _, _, odist = bvh.ray_cast(c + n * 0.0005, n, 0.025)
            if oloc is not None:
                obs_cnt += 1
                obstructed += 1
                print(f"    [OBS]  {o.name} face@{tuple(round(v,3) for v in c)} n={tuple(round(v,2) for v in n)} hit={odist*1000:.1f}mm")
        gmin = min(gaps) * 1000.0 if gaps else -1.0
        gmax = max(gaps) * 1000.0 if gaps else -1.0
        gmed = sorted(gaps)[len(gaps) // 2] * 1000.0 if gaps else -1.0
        print(
            f"  {o.name:30s} | faces={len(me.polygons):3d} | "
            f"gap min/med/max = {gmin:5.2f} / {gmed:5.2f} / {gmax:5.2f} mm | "
            f"miss={miss_cnt} | obstructed={obs_cnt}"
        )
    print(f"Total decal faces: {total_faces} | out-of-range gaps: {bad_gaps} | obstructed: {obstructed}")
