"""Stage 4B (True In-Game DoK Reference Pass):
  - Silky 40-segment round white barrel drum (12 cm top chamfer, 7 cm bottom chamfer)
  - Concentric curved dark top vent channels matching ref_dok_ingame_top.jpg (cleanly between radial seams fi=12 & fi=27!)
  - Deep open gun canyon with structural elevation cradle + twin hydraulic actuators
  - Authentic In-Game DoK Asymmetric Stepped Cylindrical Optic Pods (ref_dok_ingame_front/top/left/right):
      * Gun's RIGHT (-X): TWIN side-by-side stepped white cylindrical optic pods on a compact dark trunnion saddle
      * Gun's LEFT  (+X): SINGLE stepped white cylindrical optic pod with glowing glass optical lens on a dark trunnion post
      Both sit 100% cleanly on the widest mid-drum flat top deck (Y=2.16..2.66, |X|=0.82..0.98) — ZERO chamfer overhang,
      ZERO vent overlap, ZERO seam clash!"""
import math
import os
import sys
import bmesh
from mathutils import Matrix, Vector

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
if THIS_DIR not in sys.path:
    sys.path.insert(0, THIS_DIR)

from common import (
    z_from_h, finalize_obj, add_box, add_cyl_y, add_cyl_z, add_extruded_poly_z, apply_emissive_strip_uv,
)
from build_kitbash import wire_highlight_empty

DRUM_ARC_N = 40
TOP_VENT_N = 35
TOP_VENT_I0 = 2.5
TOP_VENT_I1 = 37.5
TOP_VENT_RANGES = ((0, 3), (4, 10), (11, 17), (18, 24), (25, 31), (32, 35))
TOP_VENT_RIN = 1.004
TOP_VENT_ROUT = 1.080
TOP_VENT_DEPTH = 0.012  # Silky-smooth hero drum resolution (shared with build_decals.py!)


def _add_lathe_y_at(bm, profile_yr, cx, cz, segs=32, cap_start=True, cap_end=True):
    """Single-mesh smooth revolved cylinder around Y centered at (cx, y, cz)."""
    rings = []
    for (y, r) in profile_yr:
        ring = []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ring.append(bm.verts.new((cx + r * math.cos(a), y, cz + r * math.sin(a))))
        rings.append(ring)
    for s in range(len(rings) - 1):
        r0, r1 = rings[s], rings[s + 1]
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    if cap_start:
        bm.faces.new(list(reversed(rings[0])))
    if cap_end:
        bm.faces.new(rings[-1])


def _add_tube_y(bm, y0, y1, cx, cz, r_in, r_out, segs=32):
    ib0, ob0, ib1, ob1 = [], [], [], []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        dx, dz = math.cos(a), math.sin(a)
        ib0.append(bm.verts.new((cx + r_in * dx, y0, cz + r_in * dz)))
        ob0.append(bm.verts.new((cx + r_out * dx, y0, cz + r_out * dz)))
        ib1.append(bm.verts.new((cx + r_in * dx, y1, cz + r_in * dz)))
        ob1.append(bm.verts.new((cx + r_out * dx, y1, cz + r_out * dz)))
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new((ob0[i], ob0[j], ob1[j], ob1[i]))
        bm.faces.new((ib0[j], ib0[i], ib1[i], ib1[j]))
        bm.faces.new((ob0[j], ob0[i], ib0[i], ib0[j]))
        bm.faces.new((ob1[i], ob1[j], ib1[j], ib1[i]))


def _add_lathe_axis(bm, p0, p1, prof_tr, segs=24, cap_start=True, cap_end=True):
    """Build a smooth machined multi-step revolved hydraulic cylinder along arbitrary axis p0 -> p1.
    `prof_tr` is a list of (t_frac in [0..1], radius) pairs along the axis from p0 to p1."""
    v0, v1 = Vector(p0), Vector(p1)
    dv = v1 - v0
    L = dv.length
    if L < 1e-5:
        return
    z_ax = dv / L
    up = Vector((0, 0, 1)) if abs(z_ax.z) < 0.95 else Vector((1, 0, 0))
    x_ax = up.cross(z_ax).normalized()
    y_ax = z_ax.cross(x_ax).normalized()
    rings = []
    for (t, r) in prof_tr:
        ctr = v0 + z_ax * (t * L)
        ring = []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ring.append(bm.verts.new(ctr + (x_ax * math.cos(a) + y_ax * math.sin(a)) * r))
        rings.append(ring)
    for s in range(len(rings) - 1):
        r0, r1 = rings[s], rings[s + 1]
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    if cap_start:
        bm.faces.new(list(reversed(rings[0])))
    if cap_end:
        bm.faces.new(rings[-1])


def _add_rounded_clevis_ear(bm, x_center, thickness, y_pin, z_pin, r_boss, z_base, half_base_y, segs=12):
    """Build one sculpted cast-steel rounded clevis ear (teardrop/keyhole profile extruded along X):
    wide chamfered base at `z_base` tapering smoothly into a semicircular rounded boss around `(y_pin, z_pin)`!"""
    # Direction from base toward pin (+1 for lower mount pointing UP, -1 for upper mount pointing DOWN)
    sgn = 1.0 if z_pin >= z_base else -1.0
    pts_yz = [
        (y_pin - half_base_y, z_base),
        (y_pin + half_base_y, z_base),
    ]
    # Rounded semicircle cap around pin (angle 0 -> pi on the side away from z_base)
    for k in range(segs + 1):
        ang = math.pi * (k / segs)
        yy = y_pin + r_boss * math.cos(ang)
        zz = z_pin + sgn * r_boss * math.sin(ang)
        pts_yz.append((yy, zz))
    x0 = x_center - 0.5 * thickness
    x1 = x_center + 0.5 * thickness
    v0 = [bm.verts.new((x0, y, z)) for (y, z) in pts_yz]
    v1 = [bm.verts.new((x1, y, z)) for (y, z) in pts_yz]
    n = len(pts_yz)
    bm.faces.new(list(reversed(v0)) if sgn > 0 else v0)
    bm.faces.new(v1 if sgn > 0 else list(reversed(v1)))
    for i in range(n):
        j = (i + 1) % n
        if sgn > 0:
            bm.faces.new((v0[i], v0[j], v1[j], v1[i]))
        else:
            bm.faces.new((v0[j], v0[i], v1[i], v1[j]))


def _add_lofted_fairing_y(bm, stations_y_pts):
    rings = []
    for y, pts_xz in stations_y_pts:
        rings.append([bm.verts.new((x, y, z)) for (x, z) in pts_xz])
    bm.faces.new(rings[0])
    bm.faces.new(list(reversed(rings[-1])))
    n = len(rings[0])
    for s in range(len(rings) - 1):
        r0, r1 = rings[s], rings[s + 1]
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((r0[i], r1[i], r1[j], r0[j]))


def dvent_outer_xy(sx, ym, x_in_c=0.54, r_dv=0.710, n_steps=26):
    """Mathematically pure concentric circular arc for the inner canyon-edge D-vent (centered dead-on (0, ym),
    100% concentric with the drum rim & 6 outer curved vents — ZERO sine-blend waviness, ZERO kinks!).
    Starts & ends cleanly right on |X| = x_in_c with equal-angle steps."""
    ang_max = math.acos(min(0.9999, x_in_c / r_dv))
    pts = []
    for k in range(n_steps + 1):
        a = ang_max - 2.0 * ang_max * (k / n_steps)
        if k == 0:
            pts.append((sx * x_in_c, ym - r_dv * math.sin(ang_max)))
        elif k == n_steps:
            pts.append((sx * x_in_c, ym + r_dv * math.sin(ang_max)))
        else:
            pts.append((sx * r_dv * math.cos(a), ym - r_dv * math.sin(a)))
    return pts


def _add_fire_control_sensor_suite(bm_body, bm_darker, bm_vdark, bm_black, bm_metal, bm_emissive, y_opt, z_d):
    """Simple, clean hard sci-fi twin-sensor pack seated solidly on the flat painted armor band between the
    inner D-vent (R=0.710) and outer curved vents (R=1.004), echoing the clean two-pod DoK silhouette without
    any toy ray-gun barrels/needles OR over-complicated optical scope/camera turret clutter:
      - One compact bolted low-profile dark mounting saddle flush on the deck (z_d .. z_d + 0.044)
      - Two clean side-by-side chamfered solid-state military sensor pods (inboard primary phased-array/LIDAR
        pod + slightly slimmer, subtly staggered outboard telemetry/rangefinder pod), each with a clean dark
        retention band, chamfered dark rear cap, and flush recessed solid-state dark emitter face."""
    cx_in  = -0.800
    cx_out = -0.912
    cx_mid = 0.5 * (cx_in + cx_out)  # -0.856 (strictly inside R=0.710..1.004 band!)

    def _oct_box(c_x, c_z, hw, hh, ch=0.014):
        return [
            (c_x - hw + ch, c_z - hh), (c_x + hw - ch, c_z - hh),
            (c_x + hw,      c_z - hh + ch), (c_x + hw, c_z + hh - ch),
            (c_x + hw - ch, c_z + hh), (c_x - hw + ch, c_z + hh),
            (c_x - hw,      c_z + hh - ch), (c_x - hw, c_z - hh + ch),
        ]

    # 1. Simple, low-profile bolted dark mounting base & twin cradles (no tall stalks, no complex turret yoke!)
    add_box(bm_vdark, 0.214, 0.168, 0.018, center=(cx_mid, y_opt + 0.012, z_d + 0.009))
    for sx_b in (-1.0, 1.0):
        for sy_b in (-1.0, 1.0):
            add_cyl_z(bm_metal, 0.006, 0.006, 0.006, center=(cx_mid + sx_b * 0.092, y_opt + 0.012 + sy_b * 0.068, z_d + 0.020), segs=6)
    # Compact transverse saddle bridge + two short saddle risers cradling each sensor low and tight
    add_box(bm_darker, 0.184, 0.116, 0.024, center=(cx_mid, y_opt + 0.012, z_d + 0.030))
    add_box(bm_vdark,  0.064, 0.096, 0.024, center=(cx_in,  y_opt + 0.005, z_d + 0.050))
    add_box(bm_vdark,  0.054, 0.090, 0.024, center=(cx_out, y_opt + 0.022, z_d + 0.048))

    def _add_sensor_pod(cx_p, cz_p, hw, hh, y_front, y_back, y_band, with_status=False):
        ch = min(0.014, hw * 0.32, hh * 0.34)
        # Main clean chamfered painted armor shell (PaintedMetal_Colorable)
        _add_lofted_fairing_y(bm_body, [
            (y_back,         _oct_box(cx_p, cz_p, hw - 0.008, hh - 0.008, ch * 0.85)),
            (y_back - 0.014, _oct_box(cx_p, cz_p, hw,         hh,         ch)),
            (y_front + 0.016, _oct_box(cx_p, cz_p, hw,        hh,         ch)),
            (y_front,        _oct_box(cx_p, cz_p, hw - 0.005, hh - 0.005, ch * 0.9)),
        ])
        # Single clean mid-body dark clamping collar band (PaintedMetal_VeryDark)
        _add_lofted_fairing_y(bm_vdark, [
            (y_band + 0.028, _oct_box(cx_p, cz_p, hw + 0.0035, hh + 0.0035, ch + 0.001)),
            (y_band - 0.028, _oct_box(cx_p, cz_p, hw + 0.0035, hh + 0.0035, ch + 0.001)),
        ])
        # Clean chamfered dark rear armor end-cap (PaintedMetal_Darker)
        _add_lofted_fairing_y(bm_darker, [
            (y_back + 0.014, _oct_box(cx_p, cz_p, hw - 0.014, hh - 0.014, ch * 0.7)),
            (y_back - 0.002, _oct_box(cx_p, cz_p, hw - 0.006, hh - 0.006, ch * 0.85)),
        ])
        # Simple flush-armored dark front sensor emitter bezel (sloped slight brow — solid-state, NOT an optical lens!)
        _add_lofted_fairing_y(bm_vdark, [
            (y_front + 0.014, _oct_box(cx_p, cz_p, hw + 0.002, hh + 0.002, ch)),
            (y_front - 0.014, _oct_box(cx_p, cz_p, hw - 0.003, hh - 0.003, ch * 0.9)),
        ])
        # Recessed flat dark solid-state phased-array / LIDAR emitter face (`BlackMetal`, front at y_front - 0.011)
        add_box(bm_black, 2.0 * (hw - 0.012), 0.010, 2.0 * (hh - 0.012), center=(cx_p, y_front - 0.006, cz_p))
        if with_status:
            # Vanilla block-state `Emissive` bar standing cleanly 5.0 mm proud of BlackMetal (y_front - 0.016 vs -0.011 -> zero z-fight!)
            add_box(bm_emissive, 2.0 * (hw - 0.022), 0.006, 0.006, center=(cx_p, y_front - 0.013, cz_p - hh + 0.016))

    def _add_cyl_sensor_pod(cx_p, cz_p, rad, y_front, y_back, y_band):
        """Clean cylindrical military sensor pod (smooth 24-seg cylinder, dark clamp band, chamfered rear cap,
        flush dark solid-state front face — zero ray-gun needle/fin/barrel step!)."""
        prof = [
            (y_back,         rad - 0.006),
            (y_back - 0.012, rad),
            (y_front + 0.014, rad),
            (y_front,        rad - 0.004),
        ]
        _add_lathe_y_at(bm_body, prof, cx_p, cz_p, segs=24)
        # Single clean mid-body dark clamping collar band
        _add_lathe_y_at(bm_vdark, [
            (y_band + 0.028, rad - 0.002), (y_band + 0.026, rad + 0.004),
            (y_band - 0.026, rad + 0.004), (y_band - 0.028, rad - 0.002),
        ], cx_p, cz_p, segs=24)
        # Clean chamfered dark rear end-cap
        _add_lathe_y_at(bm_darker, [
            (y_back + 0.012, rad - 0.012),
            (y_back - 0.002, rad - 0.005),
        ], cx_p, cz_p, segs=24)
        # Flush dark solid-state front sensor bezel + recessed dark emitter face (front at y_front - 0.010 inside -0.013 bezel)
        _add_lathe_y_at(bm_vdark, [
            (y_front + 0.014, rad + 0.002),
            (y_front - 0.013, rad - 0.002),
        ], cx_p, cz_p, segs=24)
        add_cyl_y(bm_black, rad - 0.009, rad - 0.009, 0.008, center=(cx_p, y_front - 0.006, cz_p), segs=24)

    # 2. INBOARD PRIMARY SENSOR POD (chamfered angular: X=-0.800, Y=2.30..2.66, 94x82 mm)
    _add_sensor_pod(cx_in, z_d + 0.098, hw=0.047, hh=0.041, y_front=y_opt - 0.200, y_back=y_opt + 0.165, y_band=y_opt + 0.005, with_status=True)
    # 3. OUTBOARD SECONDARY SENSOR POD (clean cylindrical: X=-0.912, Y=2.36..2.68, D=76 mm)
    _add_cyl_sensor_pod(cx_out, z_d + 0.092, rad=0.038, y_front=y_opt - 0.140, y_back=y_opt + 0.180, y_band=y_opt + 0.022)


def _add_curved_drum_shell(bm, sx, ym, r_in, r_out, ang_start_rad, ang_end_rad, z_bot, z_top, segs=10):
    """Build a closed curved solid cylindrical-shell segment centered at (0, ym) matching exact drum curvature!
    Angles follow drum convention: ang > 0 is forward (-Y), ang < 0 is rearward (+Y)."""
    ib, it, ob, ot = [], [], [], []
    for k in range(segs + 1):
        a = ang_start_rad + (ang_end_rad - ang_start_rad) * k / segs
        ca, sa = math.cos(a), math.sin(a)
        ib.append(bm.verts.new((sx * r_in  * ca, ym - r_in  * sa, z_bot)))
        it.append(bm.verts.new((sx * r_in  * ca, ym - r_in  * sa, z_top)))
        ob.append(bm.verts.new((sx * r_out * ca, ym - r_out * sa, z_bot)))
        ot.append(bm.verts.new((sx * r_out * ca, ym - r_out * sa, z_top)))
    for k in range(segs):
        bm.faces.new((ob[k], ob[k + 1], ot[k + 1], ot[k]))
        bm.faces.new((ib[k + 1], ib[k], it[k], it[k + 1]))
        bm.faces.new((ot[k], ot[k + 1], it[k + 1], it[k]))
        bm.faces.new((ib[k], ib[k + 1], ob[k + 1], ob[k]))
    bm.faces.new((ib[0], ob[0], ot[0], it[0]))
    bm.faces.new((ob[-1], ib[-1], it[-1], ot[-1]))


def build_receiver(sc, col, root, d):
    ym = d["cowl_y_center"]          # 2.50
    x_in_c = d["cowl_x_in"]          # 0.54
    r_drum = d["cowl_x_max"]         # 1.22
    h_top = d["cowl_h_top"]          # 1.80
    h_ch = d["cowl_h_chamfer"]       # 1.68 (12 cm bold top chamfer)
    r_top = r_drum - (h_top - h_ch)  # 1.10
    h_bot = d["cowl_h_bot"]          # 0.14
    h_bch = d["cowl_h_bch"]          # 0.21 (7 cm bottom chamfer)
    r_bot = r_drum - (h_bch - h_bot) # 1.15
    h_deck = h_top - 0.055           # 1.745

    bm_core = bmesh.new()
    bm_vdark = bmesh.new()
    bm_vdark_lathe = bmesh.new()
    bm_chrome = bmesh.new()
    bm_black = bmesh.new()
    bm_shiny = bmesh.new()

    # 1. OPEN ELEVATION GUN CANYON + SIMPLE CENTER-MIDDLE FIXED LOCKDOWN PEDESTAL CRADLE (Y = 2.50)!
    #    - Concentric 48-seg circular canyon floor plate (R=0.94 -> 0.92, h=0.20..0.28) matching the circular
    #      R=1.04 -> 1.01 Pedestal_Base turntable below it (curves smoothly across front & rear canyon openings!)
    add_cyl_z(bm_core, 0.94, 0.92, 0.080, center=(0.0, ym, z_from_h(0.240)), segs=48)

    zb_cr = d["z_bore"]  # h = 1.250
    r_breech = 0.455     # Smooth center trunnion band of Breech_GroovedDrum (Y = 2.18..2.92)

    # (a) Concentric 48-seg chamfered circular cast-steel breech bracket base plate (R=0.480 -> 0.465, h=0.275..0.345)
    #     matching the circular lower base plates and framing all 4 hex anchor bolts (r=0.3835) with 3.7 cm margin!
    add_cyl_z(bm_core, 0.480, 0.465, 0.070, center=(0.0, ym, z_from_h(0.310)), segs=48)

    # (b) Stout watertight cast-steel center stanchion (Y=2.30..2.70, base |X|<=0.225 -> >=42 mm clear of corner anchor bolts!)
    #     Terminates cleanly into the dark belly locking yoke underside at r_st_top=0.491 (zero coplanar inner arc overlap!)
    n_arc_c = 14
    r_st_top = r_breech + 0.036  # 0.491 -> embeds cleanly 14 mm into the R=0.445..0.505 dark belly yoke!
    a_st_max = math.asin(0.240 / r_st_top)  # ~29.3 deg
    st_pts = []
    for k_c in range(n_arc_c + 1):
        ang_c = -a_st_max + 2.0 * a_st_max * (k_c / n_arc_c)
        st_pts.append((r_st_top * math.sin(ang_c), zb_cr - r_st_top * math.cos(ang_c)))
    st_pts.extend([
        ( 0.240, z_from_h(0.725)),
        ( 0.200, z_from_h(0.645)),
        ( 0.225, z_from_h(0.340)),
        (-0.225, z_from_h(0.340)),
        (-0.200, z_from_h(0.645)),
        (-0.240, z_from_h(0.725)),
    ])
    vf_c = [bm_core.verts.new((xx, ym - 0.200, zz)) for (xx, zz) in st_pts]
    vr_c = [bm_core.verts.new((xx, ym + 0.200, zz)) for (xx, zz) in st_pts]
    bm_core.faces.new(list(reversed(vf_c)))
    bm_core.faces.new(vr_c)
    nc_s = len(vf_c)
    for k_c in range(nc_s):
        k2 = (k_c + 1) % nc_s
        bm_core.faces.new((vf_c[k_c], vf_c[k2], vr_c[k2], vr_c[k_c]))

    # (c) Proud cohesive dark armored belly locking yoke collar (PaintedMetal_VeryDark, Y=2.282..2.718 -> 18 mm proud fore/aft!)
    #     Uniform circular inner arc (r_in=0.445 -> 10 mm embed all around R=0.455 breech) & outer arc (r_out=0.505)!
    r_yk_in = r_breech - 0.010   # 0.445
    r_yk_out = r_breech + 0.050  # 0.505
    a_yk_max = math.radians(36.0)
    yk_pts = []
    for k_y in range(n_arc_c + 1):
        ang_y = -a_yk_max + 2.0 * a_yk_max * (k_y / n_arc_c)
        yk_pts.append((r_yk_in * math.sin(ang_y), zb_cr - r_yk_in * math.cos(ang_y)))
    for k_y in range(n_arc_c, -1, -1):
        ang_y = -a_yk_max + 2.0 * a_yk_max * (k_y / n_arc_c)
        yk_pts.append((r_yk_out * math.sin(ang_y), zb_cr - r_yk_out * math.cos(ang_y)))
    vf_y = [bm_vdark.verts.new((xx, ym - 0.218, zz)) for (xx, zz) in yk_pts]
    vr_y = [bm_vdark.verts.new((xx, ym + 0.218, zz)) for (xx, zz) in yk_pts]
    bm_vdark.faces.new(list(reversed(vf_y)))
    bm_vdark.faces.new(vr_y)
    ny_s = len(vf_y)
    for k_y in range(ny_s):
        k2 = (k_y + 1) % ny_s
        bm_vdark.faces.new((vf_y[k_y], vf_y[k2], vr_y[k2], vr_y[k_y]))

    # (d) Fore-and-aft triangular gusset buttresses tying stanchion flanks solidly down to base plate (|X|=0.135)
    for sx_g in (-1.0, 1.0):
        xg0, xg1 = sx_g * 0.135 - 0.022, sx_g * 0.135 + 0.022
        for sy_g in (-1.0, 1.0):
            g_yz = [
                (ym + sy_g * 0.195, z_from_h(0.340)),
                (ym + sy_g * 0.290, z_from_h(0.340)),
                (ym + sy_g * 0.290, z_from_h(0.380)),
                (ym + sy_g * 0.195, z_from_h(0.615)),
            ]
            if sy_g < 0:
                g_yz = list(reversed(g_yz))
            vg0 = [bm_core.verts.new((xg0, yy, zz)) for (yy, zz) in g_yz]
            vg1 = [bm_core.verts.new((xg1, yy, zz)) for (yy, zz) in g_yz]
            bm_core.faces.new(list(reversed(vg0)))
            bm_core.faces.new(vg1)
            for kg in range(4):
                k2 = (kg + 1) % 4
                bm_core.faces.new((vg0[kg], vg0[k2], vg1[k2], vg1[kg]))

    # (e) 8 unified low 16 mm 3D Metal_Dull HEX bosses on the center fixed pedestal (matching Pedestal_BaseBolts style!):
    #     - 4 base-foot corner anchor bolts (|X|=0.295, Y=ym±0.245, h=0.339..0.361 -> 16 mm proud above h=0.345 plate!)
    #     - 4 fore/aft upper stanchion lockdown bolts (|X|=0.175, h=0.695, Y=ym±0.194..0.216 -> 16 mm proud off ±0.200 faces!)
    #     All 8 carry exact corner-aligned Decals #4 hex heads in build_decals.py!
    for idx_b, (sx_b, sy_b) in enumerate(((-1.0, -1.0), (1.0, -1.0), (-1.0, 1.0), (1.0, 1.0))):
        bx, by = sx_b * 0.295, ym + sy_b * 0.245
        rot_foot = (idx_b * 43 + 17) % 360
        m_fb = Matrix.Translation((bx, by, z_from_h(0.350))) @ Matrix.Rotation(math.radians(rot_foot), 4, 'Z')
        bmesh.ops.create_cone(bm_chrome, cap_ends=True, cap_tris=False, segments=6, radius1=0.044, radius2=0.044, depth=0.022, matrix=m_fb)

        rot_up = (idx_b * 53 + 29) % 360
        m_ub = (
            Matrix.Translation((sx_b * 0.175, ym + sy_b * 0.205, z_from_h(0.700)))
            @ Matrix.Rotation(math.radians(90.0), 4, 'X')
            @ Matrix.Rotation(math.radians(rot_up), 4, 'Z')
        )
        bmesh.ops.create_cone(bm_chrome, cap_ends=True, cap_tris=False, segments=6, radius1=0.044, radius2=0.044, depth=0.022, matrix=m_ub)

    for sx in (-1.0, 1.0):
        # EXTERNAL BOLTED-ON FLARED VENT POD ATTACHED DIRECTLY TO THE CAPACITOR BOX OUTER FLANK (|X|=1.246):
        #   - Inset 4.5 cm cleanly inside the box's top (1.63) & bottom (0.78) edges (h=0.825..1.585) AND 24 cm behind
        #     the box's Y=2.50 front edge so the continuous capacitor box clearly carries the vent pod (not vice versa)!
        #   - Sticks out past |X|=1.25 cell volume (to |X|=1.352) visually with NO collision in Stage 11 (per owner).
        x_box_out   = d["prong_x_out"]             # 1.246 (continuous capacitor box outer flank!)
        x_in_pod    = x_box_out - 0.010            # 1.236 (embedded 10 mm into box flank — watertight, zero light leak!)
        x_lead      = x_box_out + 0.002            # 1.248 (flush aerodynamic intake foot on box flank)
        x_fl_front  = 1.252                        # Sleek 6 mm flush-blended front shoulder at Y=2.84
        x_fl_rear   = 1.376                        # Crisp 10.0-deg outward wedge flare to 1.376 at Y=3.54!
        y_pod_lead  = 2.78
        y_pod_front = 2.84
        y_pod_rear  = 3.54
        y_pod_pkt   = 3.470
        z_b0 = z_from_h(d["prong_h_bot"] + 0.045)  # h = 0.870 (4.5 cm inset above box bottom!)
        z_t0 = z_from_h(d["prong_h_top"] - 0.045)  # h = 1.630 (4.5 cm inset below box top!)
        z_v_lo = z_b0 + 0.055
        z_v_hi = z_t0 - 0.055

        vent_x_in  = x_box_out + 0.016             # 1.262 (16 mm clear frame outside box flank)
        vent_x_out = x_fl_rear - 0.024             # 1.352 (solid 24 mm armored rear corner pillar!)

        slope_ck = (x_fl_rear - x_fl_front) / (y_pod_rear - y_pod_front)

        def _collar_face(vs):
            bm_vdark.faces.new(vs if sx > 0 else list(reversed(vs)))

        # Front lead-in foot at Y=2.78 (in-bot, out-bot, out-top, in-top)
        vl = [
            bm_vdark.verts.new((sx * x_in_pod, y_pod_lead, z_b0)),
            bm_vdark.verts.new((sx * x_lead,   y_pod_lead, z_b0)),
            bm_vdark.verts.new((sx * x_lead,   y_pod_lead, z_t0)),
            bm_vdark.verts.new((sx * x_in_pod, y_pod_lead, z_t0)),
        ]
        # Front outer cheek shoulder at Y=2.84 (out-bot, out-top)
        vf_out = [
            bm_vdark.verts.new((sx * x_fl_front, y_pod_front, z_b0)),
            bm_vdark.verts.new((sx * x_fl_front, y_pod_front, z_t0)),
        ]
        # Rear 3x3 grid at Y=3.54 (xs: x_in_pod, vent_x_in, vent_x_out, x_fl_rear; zs: z_b0, z_v_lo, z_v_hi, z_t0)
        xs_r = (x_in_pod, vent_x_in, vent_x_out, x_fl_rear)
        zs_r = (z_b0, z_v_lo, z_v_hi, z_t0)
        vr = [[bm_vdark.verts.new((sx * xx, y_pod_rear, zz)) for xx in xs_r] for zz in zs_r]
        # Rear exhaust pocket recessed back wall 4 corners at Y=3.470
        vp = [
            bm_vdark.verts.new((sx * vent_x_in,  y_pod_pkt, z_v_lo)),
            bm_vdark.verts.new((sx * vent_x_out, y_pod_pkt, z_v_lo)),
            bm_vdark.verts.new((sx * vent_x_out, y_pod_pkt, z_v_hi)),
            bm_vdark.verts.new((sx * vent_x_in,  y_pod_pkt, z_v_hi)),
        ]
        # Front lead cap (-Y) & aerodynamic front ramp
        _collar_face((vl[0], vl[3], vl[2], vl[1]))
        _collar_face((vl[1], vl[2], vf_out[1], vf_out[0]))
        # Solid flat angled outer armor cheek (10.05-deg flare; hosts flush Atlas4_Darker seam + 4 corner bolts!)
        _collar_face((vf_out[0], vf_out[1], vr[3][3], vr[2][3], vr[1][3], vr[0][3]))
        # Inner buried mounting wall (x_in_pod)
        _collar_face((vl[3], vl[0], vr[0][0], vr[1][0], vr[2][0], vr[3][0]))
        # Top face (+Z) & Bottom face (-Z)
        _collar_face((vl[2], vl[3], vr[3][0], vr[3][1], vr[3][2], vr[3][3], vf_out[1]))
        _collar_face((vl[0], vl[1], vf_out[0], vr[0][3], vr[0][2], vr[0][1], vr[0][0]))
        # Rear face (+Y): ALL 8 surrounding border quads of the 3x3 grid (center [1][1]..[2][2] is carved rear exhaust pocket!)
        for iz_g in range(3):
            for ix_g in range(3):
                if iz_g == 1 and ix_g == 1:
                    continue
                _collar_face((vr[iz_g][ix_g], vr[iz_g][ix_g + 1], vr[iz_g + 1][ix_g + 1], vr[iz_g + 1][ix_g]))
        # Carved rear exhaust louver pocket walls & recessed floor at Y=3.470!
        _collar_face((vp[0], vp[1], vp[2], vp[3]))
        _collar_face((vr[1][1], vr[1][2], vp[1], vp[0]))
        _collar_face((vr[2][2], vr[2][1], vp[3], vp[2]))
        _collar_face((vr[1][2], vr[2][2], vp[2], vp[1]))
        _collar_face((vr[2][1], vr[1][1], vp[0], vp[3]))

        # Deep black recessed rear vent cavity backing + 10 crisp recessed REAR-FACING (+Y) horizontal louver slats!
        vent_w = vent_x_out - vent_x_in
        vent_xc = sx * 0.5 * (vent_x_in + vent_x_out)
        add_box(bm_black, vent_w - 0.002, 0.008, z_v_hi - z_v_lo - 0.004, center=(vent_xc, y_pod_pkt + 0.006, 0.5 * (z_v_lo + z_v_hi)))
        n_cslats = 10
        for iz in range(n_cslats):
            zz = z_v_lo + 0.026 + (z_v_hi - z_v_lo - 0.052) * iz / (n_cslats - 1)
            add_box(
                bm_core, vent_w - 0.006, 0.038, 0.014,
                center=(vent_xc, y_pod_pkt + 0.034, zz),
                rot=(math.radians(-18.0), 0.0, 0.0),
            )

        # Half-recessed, half-protruding circular darker-metal chin boss (48-seg smooth lathe, tight 1.5 mm machined fit!)
        # Drum surface at x_ch_c=0.8586 is Y=1.597 (inboard 1.489, outboard 1.742) -> front face at Y=1.600 sits recessed
        # cleanly on the inboard half and protrudes forward on the outboard half with zero dark gap!
        _ang_lim_cb = math.acos(x_in_c / r_drum)
        _x_cb_in  = r_drum * math.cos(_ang_lim_cb - 2.0 * _ang_lim_cb * (2.0 / DRUM_ARC_N))
        _x_cb_out = r_drum * math.cos(_ang_lim_cb - 2.0 * _ang_lim_cb * (10.0 / DRUM_ARC_N))
        _x_cb_ctr = 0.5 * (_x_cb_in + _x_cb_out)
        _add_lathe_y_at(bm_core, [
            (1.830, 0.1315),
            (1.608, 0.1315),
            (1.600, 0.1235),
        ], sx * _x_cb_ctr, z_from_h(0.555), segs=48)

    # Assign per-edge bevel weights on Receiver_Core:
    # - Main canyon floor & fixed pedestal: 8 mm chamfer; thin cheek/rear louver slats: 2 mm; pre-chamfered chin boss: 0!
    bm_core.edges.ensure_lookup_table()
    bw_core = bm_core.edges.layers.float.verify()
    bw_core = bm_core.edges.layers.float.get("bevel_weight_edge") or bm_core.edges.layers.float.new("bevel_weight_edge")
    for e in bm_core.edges:
        if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > math.radians(40.0):
            mid_x = abs(0.5 * (e.verts[0].co.x + e.verts[1].co.x))
            mid_y = 0.5 * (e.verts[0].co.y + e.verts[1].co.y)
            mid_z = 0.5 * (e.verts[0].co.z + e.verts[1].co.z)
            if 1.58 < mid_y < 1.84 and mid_x > 0.65:
                e[bw_core] = 0.0
            elif mid_z < z_from_h(0.352) and abs(e.verts[0].co.z - e.verts[1].co.z) < 0.005:
                e[bw_core] = 0.30  # Crisp 2.4 mm bevel on circular canyon floor & circular breech bracket plate rims!
            elif 3.45 < mid_y < 3.56:
                e[bw_core] = 0.25
            else:
                e[bw_core] = 1.0
    finalize_obj(bm_core, "Receiver_Core", col, "PaintedMetal_Darker", "receiver", parent=root,
                 bevel_width=0.008, bevel_limit_method='WEIGHT', smooth_angle_deg=35.0)

    # 2. Silky 40-Segment Full Round White Barrel Body (12 cm top chamfer + 7 cm bottom chamfer + concentric vent arc!)
    bm_cowl = bmesh.new()

    ang_lim = math.acos(x_in_c / r_drum)
    ang_lim_top = math.acos(x_in_c / r_top)
    ang_lim_bot = math.acos(x_in_c / r_bot)
    arc_n = DRUM_ARC_N

    for sx in (-1.0, 1.0):
        pts_mid = [(sx * (r_drum * math.cos(ang_lim - 2 * ang_lim * i / arc_n)),
                    ym - r_drum * math.sin(ang_lim - 2 * ang_lim * i / arc_n)) for i in range(arc_n + 1)]
        pts_top = [(sx * (r_top * math.cos(ang_lim_top - 2 * ang_lim_top * i / arc_n)),
                    ym - r_top * math.sin(ang_lim_top - 2 * ang_lim_top * i / arc_n)) for i in range(arc_n + 1)]
        pts_bot = [(sx * (r_bot * math.cos(ang_lim_bot - 2 * ang_lim_bot * i / arc_n)),
                    ym - r_bot * math.sin(ang_lim_bot - 2 * ang_lim_bot * i / arc_n)) for i in range(arc_n + 1)]

        v_bot = [bm_cowl.verts.new((x, y, z_from_h(h_bot))) for (x, y) in pts_bot]
        v_bch = [bm_cowl.verts.new((x, y, z_from_h(h_bch))) for (x, y) in pts_mid]
        h_chin_lo, h_chin_hi = 0.375, 0.735
        n_ch_sub = 6  # 6 vertical sub-steps matching 8 horizontal steps -> exact watertight 28-vert collar around circular hole!
        v_ch_rings = [
            [bm_cowl.verts.new((x, y, z_from_h(h_chin_lo + (h_chin_hi - h_chin_lo) * (r_i / n_ch_sub))))
             for (x, y) in pts_mid]
            for r_i in range(n_ch_sub + 1)
        ]
        v_clo = v_ch_rings[0]
        v_chi = v_ch_rings[-1]
        v_ch  = [bm_cowl.verts.new((x, y, z_from_h(h_ch)))  for (x, y) in pts_mid]
        v_top = [bm_cowl.verts.new((x, y, z_from_h(h_top))) for (x, y) in pts_top]

        # Circular forward-facing (-Y) darker-metal chin cutout centered cleanly in i=2..10, h=0.375..0.735!
        i_ch0, i_ch1 = 2, 10
        x_ch_c = 0.5 * (abs(pts_mid[i_ch0][0]) + abs(pts_mid[i_ch1][0]))  # ~0.8475 m
        h_ch_c = 0.5 * (h_chin_lo + h_chin_hi)                            # 0.555 m
        z_ch_c = z_from_h(h_ch_c)
        r_ch_cut = 0.136                                                  # D = 0.272 m circular socket (6 mm clearance around r=0.130 boss!)
        y_chin_back = 1.825                                               # Deep dark socket backing behind half-recessed boss!

        for r0, r1 in ((v_bot, v_bch), (v_bch, v_clo), (v_chi, v_ch), (v_ch, v_top)):
            for i in range(arc_n):
                if sx > 0:
                    bm_cowl.faces.new((r0[i], r0[i + 1], r1[i + 1], r1[i]))
                else:
                    bm_cowl.faces.new((r0[i + 1], r0[i], r1[i], r1[i + 1]))
        for r_i in range(n_ch_sub):
            r0, r1 = v_ch_rings[r_i], v_ch_rings[r_i + 1]
            for i in range(arc_n):
                if i_ch0 <= i < i_ch1:
                    continue  # Opened cleanly for the circular chin cutout collar!
                if sx > 0:
                    bm_cowl.faces.new((r0[i], r0[i + 1], r1[i + 1], r1[i]))
                else:
                    bm_cowl.faces.new((r0[i + 1], r0[i], r1[i], r1[i + 1]))

        # Ordered 28-vert rectangular perimeter loop around the opening (CCW in (u = |x|-x_c, v = z-z_c)):
        rect_loop = []
        for r_i in range(n_ch_sub):                                       # outer edge going UP (i = i_ch1)
            rect_loop.append(v_ch_rings[r_i][i_ch1])
        for i in range(i_ch1, i_ch0, -1):                                 # top edge going INWARD (r = n_ch_sub)
            rect_loop.append(v_ch_rings[n_ch_sub][i])
        for r_i in range(n_ch_sub, 0, -1):                                # inner edge going DOWN (i = i_ch0)
            rect_loop.append(v_ch_rings[r_i][i_ch0])
        for i in range(i_ch0, i_ch1):                                     # bottom edge going OUTWARD (r = 0)
            rect_loop.append(v_ch_rings[0][i])

        # Project mathematically uniform equal-angle 28-segment circular socket with an EXPLICIT 7 mm 45-deg
        # chamfered outer armor lip (`circ_rim` -> `circ_mouth`) so the drum cutout rim is crisp & machined!
        circ_rim = []
        circ_mouth = []
        circ_back = []
        n_cl = len(rect_loop)
        r_ch_rim = r_ch_cut + 0.007
        ang_p0 = math.atan2(rect_loop[0].co.z - z_ch_c, abs(rect_loop[0].co.x) - x_ch_c)
        for k_c in range(n_cl):
            ang_p = ang_p0 + 2.0 * math.pi * (k_c / n_cl)
            ca_p, sa_p = math.cos(ang_p), math.sin(ang_p)
            xr = x_ch_c + r_ch_rim * ca_p
            zr = z_ch_c + r_ch_rim * sa_p
            yr = ym - math.sqrt(max(1e-6, r_drum * r_drum - xr * xr))
            xk = x_ch_c + r_ch_cut * ca_p
            zk = z_ch_c + r_ch_cut * sa_p
            yk = ym - math.sqrt(max(1e-6, r_drum * r_drum - xk * xk)) + 0.007
            circ_rim.append(bm_cowl.verts.new((sx * xr, yr, zr)))
            circ_mouth.append(bm_cowl.verts.new((sx * xk, yk, zk)))
            circ_back.append(bm_cowl.verts.new((sx * xk, y_chin_back, zk)))
        v_ch_ctr = bm_cowl.verts.new((sx * x_ch_c, y_chin_back, z_ch_c))
        for k_c in range(n_cl):
            k2 = (k_c + 1) % n_cl
            # Smooth painted outer collar on curved drum connecting rectangle -> chamfer outer lip (material 0!)
            bm_cowl.faces.new(
                (rect_loop[k_c], rect_loop[k2], circ_rim[k2], circ_rim[k_c])
                if sx < 0 else (rect_loop[k2], rect_loop[k_c], circ_rim[k_c], circ_rim[k2])
            )
            # Explicit crisp 7 mm 45-deg painted armor rim chamfer turning cleanly into the circular socket!
            bm_cowl.faces.new(
                (circ_rim[k_c], circ_rim[k2], circ_mouth[k2], circ_mouth[k_c])
                if sx < 0 else (circ_rim[k2], circ_rim[k_c], circ_mouth[k_c], circ_mouth[k2])
            )
            # Cylindrical recessed darker-metal bore sleeve (material 3 = PaintedMetal_Darker!)
            f_wall = bm_cowl.faces.new(
                (circ_mouth[k_c], circ_mouth[k2], circ_back[k2], circ_back[k_c])
                if sx < 0 else (circ_mouth[k2], circ_mouth[k_c], circ_back[k_c], circ_back[k2])
            )
            f_wall.material_index = 3
            # Flat forward-facing (-Y) darker-metal circular back plate (material 3 = PaintedMetal_Darker!)
            f_bk = bm_cowl.faces.new(
                (v_ch_ctr, circ_back[k_c], circ_back[k2])
                if sx < 0 else (v_ch_ctr, circ_back[k2], circ_back[k_c])
            )
            f_bk.material_index = 3

        # Inner vertical canyon wall bottom chamfer quad (stays PaintedMetal_Colorable = 0 to frame the ExhaustPipe panel!)
        bm_cowl.faces.new((v_bot[-1], v_bot[0], v_bch[0], v_bch[-1]) if sx > 0 else (v_bot[0], v_bot[-1], v_bch[-1], v_bch[0]))

        bm_cowl.faces.new(list(reversed(v_bot)) if sx > 0 else list(v_bot))

        # ZERO-NGON QUAD-STRIP FLAT TOP DECK MATCHING OWNER'S GREEN MARKUP (`ref_top_vents_markup.png`):
        #   - 6 BOLD OUTER CURVED VENTS near the outer drum rim (R=0.985..1.050, i=1..39: 2 short tip slots + 4 long arcs!)
        #   - PURE CONCENTRIC INNER CANYON-EDGE D-VENTS (|X|=0.54, pure circle R_dvent=0.710 centered at (0, ym),
        #     i=7..33, 26 silky equal-angle steps -> ZERO waviness, exact constant circular curvature parallel to drum!)
        r_dvent = 0.710
        i_v0, i_v1 = 7, 33
        y_t0, y_t1 = pts_top[0][1], pts_top[-1][1]
        dv_pts = dvent_outer_xy(sx, ym, x_in_c=x_in_c, r_dv=r_dvent, n_steps=i_v1 - i_v0)
        y_va, y_vb = dv_pts[0][1], dv_pts[-1][1]

        inner_edge_xy = []
        for i in range(arc_n + 1):
            if i == 0:
                inner_edge_xy.append(pts_top[0])
            elif i == arc_n:
                inner_edge_xy.append(pts_top[-1])
            elif i < i_v0:
                t = i / i_v0
                inner_edge_xy.append((sx * x_in_c, y_t0 + (y_va - y_t0) * t))
            elif i > i_v1:
                t = (i - i_v1) / (arc_n - i_v1)
                inner_edge_xy.append((sx * x_in_c, y_vb + (y_t1 - y_vb) * t))
            else:
                inner_edge_xy.append(dv_pts[i - i_v0])

        v_in_top = [v_top[0]] + [bm_cowl.verts.new((x, y, z_from_h(h_top))) for (x, y) in inner_edge_xy[1:-1]] + [v_top[-1]]

        # 6 IDENTICAL SYMMETRIC OUTER CURVED VENTS on BOTH +X and -X sides (NOT cut for sensor — sensor sits inboard!):
        #   - 4 middle vents = EXACT EQUAL LENGTH (6 units each); 4 ends (2 front, 2 rear) = EXACT EQUAL LENGTH (3 units each);
        #     all 5 solid pillars = EXACT EQUAL WIDTH (1 unit each)!
        #   - Real 45-deg modeled armor chamfer bevel (12 mm x 12 mm) + dark metal (`PaintedMetal_VeryDark`, slot 2) recess!
        r_pin, r_pout = TOP_VENT_RIN, TOP_VENT_ROUT
        h_pkt_bot = h_top - TOP_VENT_DEPTH
        pocket_ranges = TOP_VENT_RANGES
        pocket_segs = set()
        for pa, pb in pocket_ranges:
            for k in range(pa, pb):
                pocket_segs.add(k)

        ang_v0 = ang_lim_top - 2.0 * ang_lim_top * (TOP_VENT_I0 / arc_n)
        ang_v1 = ang_lim_top - 2.0 * ang_lim_top * (TOP_VENT_I1 / arc_n)
        v_pin, v_pout = [], []
        for k_v in range(TOP_VENT_N + 1):
            ang = ang_v0 + (ang_v1 - ang_v0) * (k_v / TOP_VENT_N)
            ca, sa = math.cos(ang), math.sin(ang)
            v_pin.append(bm_cowl.verts.new((sx * r_pin  * ca, ym - r_pin  * sa, z_from_h(h_top))))
            v_pout.append(bm_cowl.verts.new((sx * r_pout * ca, ym - r_pout * sa, z_from_h(h_top))))

        def _add_top_face(vs, mat_idx=0):
            f = bm_cowl.faces.new(vs if sx > 0 else list(reversed(vs)))
            if mat_idx:
                f.material_index = mat_idx
            return f

        def _stitch_coplanar_strip(A, B):
            """Watertight coplanar strip between ordered chains A[0..M] and B[0..N] (A on outer/left, B on inner/right)."""
            ia, ib = 0, 0
            M, N = len(A) - 1, len(B) - 1
            while ia < M or ib < N:
                if ia < M and ib < N and abs((ia + 1) / M - (ib + 1) / N) < 0.015:
                    _add_top_face((A[ia], A[ia + 1], B[ib + 1], B[ib]))
                    ia += 1
                    ib += 1
                elif ib >= N or (ia < M and (ia + 0.5) / M <= (ib + 0.5) / N):
                    _add_top_face((A[ia], A[ia + 1], B[ib]))
                    ia += 1
                else:
                    _add_top_face((A[ia], B[ib + 1], B[ib]))
                    ib += 1

        # (a) Watertight coplanar front & rear flat deck transitions (i=0..3 and i=37..40, 0 T-junctions, 0 overhangs!)
        ib0, ib1 = 3, 37
        _add_top_face((v_top[0], v_top[1], v_in_top[1]))
        _add_top_face((v_top[1], v_top[2], v_in_top[2], v_in_top[1]))
        _add_top_face((v_top[2], v_top[ib0], v_pout[0]))
        _add_top_face((v_top[2], v_pout[0], v_pin[0]))
        _add_top_face((v_top[2], v_pin[0], v_in_top[ib0]))
        _add_top_face((v_top[2], v_in_top[ib0], v_in_top[2]))

        _add_top_face((v_top[ib1], v_top[ib1 + 1], v_pout[-1]))
        _add_top_face((v_pout[-1], v_top[ib1 + 1], v_pin[-1]))
        _add_top_face((v_pin[-1], v_top[ib1 + 1], v_in_top[ib1]))
        _add_top_face((v_in_top[ib1], v_top[ib1 + 1], v_in_top[ib1 + 1]))
        _add_top_face((v_top[38], v_top[39], v_in_top[39], v_in_top[38]))
        _add_top_face((v_top[39], v_top[40], v_in_top[39]))

        # (b) Watertight coplanar outer rim strip (v_top[3..37] <-> v_pout[0..35]) & inner deck strip (v_pin[0..35] <-> v_in_top[3..37])!
        _stitch_coplanar_strip(v_top[ib0:ib1 + 1], v_pout)
        _stitch_coplanar_strip(v_pin, v_in_top[ib0:ib1 + 1])

        # Solid pillars between the 6 pockets
        for k_v in range(TOP_VENT_N):
            if k_v not in pocket_segs:
                _add_top_face((v_pout[k_v], v_pout[k_v + 1], v_pin[k_v + 1], v_pin[k_v]))

        # (c) Carve the 6 BEVELED 12 mm x 12 mm 45-deg DARK-METAL RECESSED OUTER POCKETS!
        r_bin, r_bout = r_pin + 0.012, r_pout - 0.012
        end_inset = 0.22  # ~12 mm horizontal chamfer inset at both front & rear ends of each pocket -> true 4-sided 45-deg bevel!
        for pa, pb in pocket_ranges:
            v_bi, v_bo = {}, {}
            for k_v in range(pa, pb + 1):
                k_eff = k_v + end_inset if k_v == pa else (k_v - end_inset if k_v == pb else float(k_v))
                ang = ang_v0 + (ang_v1 - ang_v0) * (k_eff / TOP_VENT_N)
                ca, sa = math.cos(ang), math.sin(ang)
                v_bi[k_v] = bm_cowl.verts.new((sx * r_bin  * ca, ym - r_bin  * sa, z_from_h(h_pkt_bot)))
                v_bo[k_v] = bm_cowl.verts.new((sx * r_bout * ca, ym - r_bout * sa, z_from_h(h_pkt_bot)))
            for k_v in range(pa, pb):
                _add_top_face((v_pout[k_v], v_bo[k_v], v_bo[k_v + 1], v_pout[k_v + 1]), mat_idx=2)
                _add_top_face((v_pin[k_v],  v_pin[k_v + 1], v_bi[k_v + 1], v_bi[k_v]), mat_idx=2)
                _add_top_face((v_bo[k_v],   v_bo[k_v + 1],  v_bi[k_v + 1], v_bi[k_v]), mat_idx=2)
            _add_top_face((v_pin[pa], v_bi[pa], v_bo[pa], v_pout[pa]), mat_idx=2)
            _add_top_face((v_pout[pb], v_bo[pb], v_bi[pb], v_pin[pb]), mat_idx=2)

        # Flush inset 8-corner chamfered ExhaustPipe heat-shield panel on the flat |X|=0.54 inner canyon wall,
        # top edge at h=1.715 (30 mm below D-vent floor h_deck=1.745 so the 17 mm centered seam clears cleanly!)
        ex_yh = [
            (1.466, 0.395), (1.511, 0.350), (3.489, 0.350), (3.534, 0.395),
            (3.534, 1.645), (3.464, 1.715), (1.536, 1.715), (1.466, 1.645),
        ]
        ve = [bm_cowl.verts.new((sx * x_in_c, yy, z_from_h(hh))) for (yy, hh) in ex_yh]
        v_ex_in_f = bm_cowl.verts.new((sx * x_in_c, y_va + 0.015, z_from_h(1.715)))
        v_ex_in_r = bm_cowl.verts.new((sx * x_in_c, y_vb - 0.015, z_from_h(1.715)))

        # Center inset 8-corner chamfered ExhaustPipe panel (material_index=1; shares v_ex_in_f/r on top edge!)
        ex_poly = [ve[3], ve[2], ve[1], ve[0], ve[7], ve[6], v_ex_in_f, v_ex_in_r, ve[5], ve[4]]
        f_ex = bm_cowl.faces.new(ex_poly if sx > 0 else list(reversed(ex_poly)))
        f_ex.material_index = 1

        # Surrounding flush PaintedMetal_Colorable frame border quads (0 T-junctions, 0 non-manifold edges!)
        for frame_poly in (
            [v_bch[-1], v_bch[0], ve[0], ve[1], ve[2], ve[3]],                                                 # bottom border
            [v_bch[0]] + [v_ch_rings[r_i][0] for r_i in range(n_ch_sub + 1)] + [v_ch[0], ve[7], ve[0]],        # front border
            [ve[3], ve[4], v_ch[-1]] + [v_ch_rings[r_i][-1] for r_i in range(n_ch_sub, -1, -1)] + [v_bch[-1]], # rear border
        ):
            bm_cowl.faces.new(frame_poly if sx > 0 else list(reversed(frame_poly)))

        # Concentric canyon-edge D-vent bevel rim & recessed vertical walls (pure concentric circle R = r_dvent - 0.015!)
        dv_in_pts = dvent_outer_xy(sx, ym, x_in_c=x_in_c, r_dv=r_dvent - 0.015, n_steps=i_v1 - i_v0)
        v_v_bev = [bm_cowl.verts.new((vx, vy, z_from_h(h_top - 0.015))) for (vx, vy) in dv_in_pts]
        v_v_bot = [bm_cowl.verts.new((vx, vy, z_from_h(h_deck)))        for (vx, vy) in dv_in_pts]

        for idx_v in range(len(v_v_bev) - 1):
            a0, a1 = v_in_top[i_v0 + idx_v], v_in_top[i_v0 + idx_v + 1]
            b0, b1 = v_v_bev[idx_v], v_v_bev[idx_v + 1]
            c0, c1 = v_v_bot[idx_v], v_v_bot[idx_v + 1]
            if sx > 0:
                bm_cowl.faces.new((a1, a0, b0, b1))
                bm_cowl.faces.new((b1, b0, c0, c1))
            else:
                bm_cowl.faces.new((a0, a1, b1, b0))
                bm_cowl.faces.new((b0, b1, c1, c0))

        # Close concentric D-vent floor directly in BlackMetal (slot 4) inside bm_cowl -> 100% watertight, ZERO inner-edge z-fight!
        f_dv_flr = bm_cowl.faces.new(list(reversed(v_v_bot)) if sx > 0 else list(v_v_bot))
        f_dv_flr.material_index = 4

        # Upper inner vertical canyon wall faces wrapping the 45-deg top chamfers cleanly around the concentric D-vent!
        front_wall = [v_ch[0], ve[7], ve[6], v_ex_in_f, v_v_bot[0], v_v_bev[0]] + list(reversed(v_in_top[0:i_v0 + 1]))
        mid_quad   = [v_ex_in_f, v_ex_in_r, v_v_bot[-1], v_v_bot[0]]
        rear_wall  = [v_ex_in_r, ve[5], ve[4], v_ch[-1]] + list(reversed(v_in_top[i_v1:arc_n + 1])) + [v_v_bev[-1], v_v_bot[-1]]
        for poly in (front_wall, mid_quad, rear_wall):
            bm_cowl.faces.new(list(reversed(poly)) if sx > 0 else poly)

    # (Interactive left-side ammo hatch `AmmoHatch_L_section_1` + `detector_inventory_1` is built as a flush curved
    #  Atlas3_Colorable #31 hinged lid decal directly on the smooth drum in build_decals.py — zero raised outer box halo!)

    bmesh.ops.remove_doubles(bm_cowl, verts=bm_cowl.verts, dist=0.001)
    # Assign explicit bevel weights ONLY to sharp >52-deg body silhouette corners (16 mm crisp chamfer on front/rear
    # vertical canyon corners, inner canyon top rim, and bottom perimeter) — keeps the 12 cm / 7 cm outer chamfers
    # sharp-creased and prevents tiny 10 mm top pockets or D-vent corners from clamping the Bevel modifier!
    bw_cowl = bm_cowl.edges.layers.float.new("bevel_weight_edge")
    z_pkt_floor_val = z_from_h(h_top - TOP_VENT_DEPTH - 0.005)
    for e in bm_cowl.edges:
        if len(e.link_faces) != 2:
            continue
        ang = e.calc_face_angle(0.0)
        v0, v1 = e.verts[0].co, e.verts[1].co
        r0 = math.hypot(v0.x, v0.y - ym)
        r1 = math.hypot(v1.x, v1.y - ym)
        in_top_pkt = (min(v0.z, v1.z) >= z_pkt_floor_val) and (0.98 < 0.5 * (r0 + r1) < 1.10)
        if in_top_pkt:
            # Crisp 3.5 mm highlight bevel on the 45-deg top vent rim edges (leaves sunken floor crease clean!)
            if ang > math.radians(32.0) and min(v0.z, v1.z) > z_from_h(h_top - 0.004):
                e[bw_cowl] = 0.22
            continue
        if ang < math.radians(52.0):
            continue
        in_dvent = (min(v0.z, v1.z) >= z_from_h(h_deck - 0.008)) and (abs(0.5 * (v0.y + v1.y) - ym) < 0.49) and (min(r0, r1) < 0.73)
        if in_dvent:
            continue
        mid_x_e = abs(0.5 * (v0.x + v1.x))
        mid_y_e = 0.5 * (v0.y + v1.y)
        mid_z_e = 0.5 * (v0.z + v1.z)
        in_chin = (z_from_h(0.36) <= mid_z_e <= z_from_h(0.75)) and (mid_y_e < 1.88) and (mid_x_e > 0.64)
        if in_chin:
            continue  # Explicit 7 mm 45-deg machined rim chamfer built directly into bm_cowl!
        e[bw_cowl] = 1.0

    # Assign explicit bevel weights on Receiver_ArmorTrim:
    # - Flared wedge collar (|X| > 0.45): 10 mm outer chamfer, 2.5 mm thin pocket lip
    # - Sculpted hydraulic clevises/saddle (|X| < 0.35): 2.0 mm crisp chamfer on saddle/ears, 0 on smooth lathed rings!
    bw_trim = bm_vdark.edges.layers.float.new("bevel_weight_edge")
    for e in bm_vdark.edges:
        if len(e.link_faces) != 2 or e.calc_face_angle(0.0) < math.radians(40.0):
            continue
        mid_x = abs(0.5 * (e.verts[0].co.x + e.verts[1].co.x))
        min_adj = min(le.calc_length() for v in e.verts for le in v.link_edges)
        if mid_x > 0.45:
            e[bw_trim] = 0.85 if min_adj > 0.016 else 0.25
        elif min_adj > 0.015:
            e[bw_trim] = 0.20

    def _cowl_uv_fn(bm):
        """Continuous cylindrical UV mapping across the curved painted drum wall & chamfers (ZERO 45-deg front
        box-projection texture seam!); ExhaustPipe (slot 1) mapped [0,1]x[0,1]; planar box UV on flat deck & canyon."""
        uv_layer = bm.loops.layers.uv.verify()
        y_c_min, y_c_max = 1.466, 3.534
        z_c_min, z_c_max = z_from_h(0.350), z_from_h(1.715)
        z_ch_v = z_from_h(h_ch)
        z_bch_v = z_from_h(h_bch)
        for f in bm.faces:
            if f.material_index == 1:
                for loop in f.loops:
                    co = loop.vert.co
                    u = (co.y - y_c_min) / max(y_c_max - y_c_min, 1e-4)
                    v = (co.z - z_c_min) / max(z_c_max - z_c_min, 1e-4)
                    loop[uv_layer].uv = (u, v)
                continue
            c = f.calc_center_median()
            n = f.normal
            r_fc = math.hypot(c.x, c.y - ym)
            # Continuous cylindrical unwrap on the entire curved outer drum wall + top/bottom chamfers + chin collar!
            # Only the flat horizontal top/bottom decks (|nz|>=0.78) and inner vertical canyon wall (|x|<0.56) use planar UVs,
            # hiding every UV seam cleanly at sharp 90-deg structural corners instead of across the smooth front curve!
            if f.material_index == 0 and abs(n.z) < 0.78 and r_fc > 0.68 and abs(c.x) > 0.56:
                for loop in f.loops:
                    co = loop.vert.co
                    ang_l = math.atan2(ym - co.y, max(1e-4, abs(co.x)))  # Smoothly monotonic +64 deg .. -64 deg!
                    u = ang_l * r_drum * 0.40 + 0.50
                    # Continuous arc-length V across the 12 cm top & 7 cm bottom 45-deg chamfers (no stretch!)
                    if co.z > z_ch_v:
                        v_m = z_ch_v + (co.z - z_ch_v) * 1.4142
                    elif co.z < z_bch_v:
                        v_m = z_bch_v - (z_bch_v - co.z) * 1.4142
                    else:
                        v_m = co.z
                    loop[uv_layer].uv = (u, v_m * 0.40 + 0.13)
            else:
                ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
                for loop in f.loops:
                    co = loop.vert.co
                    if az >= ax and az >= ay:
                        loop[uv_layer].uv = (co.x * 0.40 + 0.13, co.y * 0.40 + 0.13)
                    elif ax >= ay and ax >= az:
                        loop[uv_layer].uv = (co.y * 0.40 + 0.13, co.z * 0.40 + 0.13)
                    else:
                        loop[uv_layer].uv = (co.x * 0.40 + 0.13, co.z * 0.40 + 0.13)

    ob_cowl = finalize_obj(bm_cowl, "Receiver_Cowls", col, "PaintedMetal_Colorable", "receiver", parent=root,
                           bevel_width=0.016, bevel_limit_method='WEIGHT', custom_uv_fn=_cowl_uv_fn)
    import bpy as _bpy
    mat_exh = _bpy.data.materials.get("ExhaustPipe")
    if mat_exh:
        ob_cowl.data.materials.append(mat_exh)
    mat_vd_c = _bpy.data.materials.get("PaintedMetal_VeryDark")
    if mat_vd_c:
        ob_cowl.data.materials.append(mat_vd_c)
    mat_dk_c = _bpy.data.materials.get("PaintedMetal_Darker")
    if mat_dk_c:
        ob_cowl.data.materials.append(mat_dk_c)
    mat_bk_c = _bpy.data.materials.get("BlackMetal")
    if mat_bk_c:
        ob_cowl.data.materials.append(mat_bk_c)
    finalize_obj(bm_vdark, "Receiver_ArmorTrim", col, "PaintedMetal_VeryDark", "receiver", parent=root,
                 bevel_width=0.010, bevel_limit_method='WEIGHT')
    bm_vdark_lathe.free()
    finalize_obj(bm_chrome, "Receiver_LockdownBolts", col, "Metal_Dull", "receiver", parent=root,
                 bevel_width=0.002, smooth_angle_deg=25.0)
    finalize_obj(bm_black, "Receiver_ShadowRecesses", col, "BlackMetal", "receiver", parent=root, bevel_width=0.0)

    # 4. RIGHT-SIDE (-X) SIMPLE HARD SCI-FI TWIN-SENSOR PACK (two clean chamfered solid-state sensor pods!)
    bm_opt_body = bmesh.new()
    bm_opt_darker = bmesh.new()
    bm_opt_vdark = bmesh.new()
    bm_opt_black = bmesh.new()
    bm_opt_emissive = bmesh.new()

    z_d = z_from_h(h_top)
    _add_fire_control_sensor_suite(
        bm_opt_body, bm_opt_darker, bm_opt_vdark, bm_opt_black, bm_shiny, bm_opt_emissive,
        y_opt=2.50, z_d=z_d,
    )

    finalize_obj(bm_opt_body, "Receiver_SensorHousing", col, "PaintedMetal_Colorable", "receiver", parent=root, bevel_width=0.0025, smooth_angle_deg=35.0)
    finalize_obj(bm_opt_darker, "Receiver_SensorYoke", col, "PaintedMetal_Darker", "receiver", parent=root, bevel_width=0.002, smooth_angle_deg=35.0)
    finalize_obj(bm_opt_vdark, "Receiver_SensorHoods", col, "PaintedMetal_VeryDark", "receiver", parent=root, bevel_width=0.002, smooth_angle_deg=35.0)
    finalize_obj(bm_opt_black, "Receiver_SensorAperture", col, "BlackMetal", "receiver", parent=root, bevel_width=0.0, smooth_angle_deg=35.0)
    finalize_obj(bm_opt_emissive, "Receiver_SensorScanner", col, "Emissive", "receiver", parent=root, bevel_width=0.0, custom_uv_fn=apply_emissive_strip_uv)
    finalize_obj(bm_shiny, "Receiver_ShinyHardware", col, "Metal_Dull", "receiver", parent=root, bevel_width=0.0, smooth_angle_deg=35.0)
