"""Stage 2 Silhouette Blockout (v7 — Un-stretched true art proportions L=10.55m, circular front, Cell 3 mount).

True un-stretched concept ratio L/W = 4.29 (2.46 m W x 10.55 m L x 2.10 m H, Y = +6.08 .. -4.47) inside 1x1x5 cell bbox.
Circular white receiver & bottom conveyor port naturally center on Cell 3 (Y = +2.50 m)!
"""
import math
import os
import sys
import bpy
import bmesh
from mathutils import Matrix, Vector

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
if THIS_DIR not in sys.path:
    sys.path.insert(0, THIS_DIR)

from common import (
    BLEND_PATH, SUBTYPE_ID, get_dims, z_from_h,
    ensure_seut_scene, seut_col, link_vanilla_materials,
    clear_collection_objects, finalize_obj, apply_emissive_strip_uv,
    add_box, add_cyl_y, add_cyl_z, add_extruded_poly_z, add_extruded_poly_x,
)

NEEDED_MATS = [
    "PaintedMetal_Colorable",
    "PaintedMetal_Darker",
    "PaintedMetal_VeryDark",
    "BlackMetal",
    "Metal_Dull",
    "PaintedMetal_Yellow",
    "Conveyor",
    "Terminal",
    "Emissive",
    "Emissive3",
]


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


def _add_tube_x(bm, x0, x1, cy, cz, r_in, r_out, segs=20):
    ib0, ob0, ib1, ob1 = [], [], [], []
    for i in range(segs):
        a = 2.0 * math.pi * i / segs
        dy, dz = math.cos(a), math.sin(a)
        ib0.append(bm.verts.new((x0, cy + r_in * dy, cz + r_in * dz)))
        ob0.append(bm.verts.new((x0, cy + r_out * dy, cz + r_out * dz)))
        ib1.append(bm.verts.new((x1, cy + r_in * dy, cz + r_in * dz)))
        ob1.append(bm.verts.new((x1, cy + r_out * dy, cz + r_out * dz)))
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new((ob0[i], ob0[j], ob1[j], ob1[i]))
        bm.faces.new((ib0[j], ib0[i], ib1[i], ib1[j]))
        bm.faces.new((ob0[j], ob0[i], ib0[i], ib0[j]))
        bm.faces.new((ob1[i], ob1[j], ib1[j], ib1[i]))


def build_pedestal(col, root, d):
    """Cell 3 smooth 32-seg circular mount flange (open 1.36 m port cutout), pedestal neck, rear gusset."""
    ym = d["y_mount"]
    bm = bmesh.new()
    s, c = 0.69, 0.20
    oct8 = [
        (s - c, -s), (s, -s + c),
        (s, s - c), (s - c, s),
        (-s + c, s), (-s, s - c),
        (-s, -s + c), (-s + c, -s),
    ]
    inner_xy, outer_xy = [], []
    sub = 4
    for i in range(8):
        p0, p1 = Vector(oct8[i]), Vector(oct8[(i + 1) % 8])
        for k in range(sub):
            p = p0.lerp(p1, k / sub)
            inner_xy.append((p.x, ym + p.y))
            ang = math.atan2(p.y, p.x)
            outer_xy.append((d["base_r"] * math.cos(ang), ym + d["base_r"] * math.sin(ang)))
    _add_ring_extrude_z(bm, outer_xy, inner_xy, z_from_h(0.0), z_from_h(d["base_h"]))

    add_cyl_z(bm, 1.00, 0.92, 0.34, center=(0.0, ym, z_from_h(0.08 + 0.17)), segs=32)
    add_box(bm, 1.32, 1.85, 0.44, center=(0.0, ym - 0.06, z_from_h(0.32)))
    # Rear gusset brace sloping up from pedestal rear toward underside manifold (Y=+3.40..+4.18)
    pts_yz = [
        (3.38, z_from_h(0.08)),
        (3.70, z_from_h(0.08)),
        (4.15, z_from_h(0.42)),
        (4.15, z_from_h(0.84)),
        (3.38, z_from_h(0.84)),
    ]
    add_extruded_poly_x(bm, pts_yz, -0.54, 0.54)
    finalize_obj(bm, "Pedestal_Base", col, "PaintedMetal_Darker", "pedestal", parent=root, bevel_width=0.010)

    # Bottom conveyor port placeholder inside cutout (replaced with kitbashed slimmed vanilla port in Stage 3)
    bm_p = bmesh.new()
    s2, c2 = 0.675, 0.195
    oct_p = [
        (-s2 + c2, ym - s2), (s2 - c2, ym - s2),
        (s2, ym - s2 + c2), (s2, ym + s2 - c2),
        (s2 - c2, ym + s2), (-s2 + c2, ym + s2),
        (-s2, ym + s2 - c2), (-s2, ym - s2 + c2),
    ]
    add_extruded_poly_z(bm_p, oct_p, z_from_h(0.004), z_from_h(0.075))
    finalize_obj(bm_p, "ConveyorPort_Blockout", col, "PaintedMetal_Yellow", "pedestal", parent=root)


def build_receiver(col, root, d):
    """Full round cylindrical barrel-shaped white main body (R=1.22 m centered dead-on Cell 3 Y=2.50),
    split cleanly by the 1.08 m central breech channel so both front AND rear sweep around one true circle
    with the twin rear prong boxes extruding cleanly out its curved rear!"""
    ym = d["cowl_y_center"]     # 2.50
    x_in_c = d["cowl_x_in"]     # 0.54
    r_drum = d["cowl_x_max"]    # 1.22
    h_top = d["cowl_h_top"]     # 1.80
    h_ch = d["cowl_h_chamfer"]  # 1.72 (8 cm 45-deg top outer chamfer!)
    r_top = r_drum - (h_top - h_ch)  # 1.14
    h_deck = h_top - 0.05       # 1.75 (recessed pocket floor)
    h_bot = d["cowl_h_bot"]     # 0.14

    # 1. Lower dark receiver core strictly BELOW the cylindrical breech (h = 0.24 .. 1.22, circular to match drum!)
    bm_core = bmesh.new()
    add_cyl_z(bm_core, 1.04, 1.04, 0.98, center=(0.0, ym, z_from_h(0.73)), segs=32)
    finalize_obj(bm_core, "Receiver_Core", col, "PaintedMetal_Darker", "receiver", parent=root, bevel_width=0.012)

    # 2. Symmetric Left (+X) and Right (-X) FULL ROUND BARREL-DRUM halves WITH BOLD 8 CM TOP RIM CHAMFER!
    bm_cowl = bmesh.new()
    bm_pocket = bmesh.new()
    bm_boss = bmesh.new()

    ang_lim = math.acos(x_in_c / r_drum)       # ~63.7 deg at R=1.22
    ang_lim_top = math.acos(x_in_c / r_top)    # ~61.7 deg at R=1.14
    arc_n = 28

    for sx in (-1.0, 1.0):
        # Tier 1: Vertical cylindrical drum wall (h = 0.14 .. 1.72, R = 1.22)
        pts_bot = []
        for i in range(arc_n + 1):
            ang = ang_lim - (2.0 * ang_lim) * (i / arc_n)
            pts_bot.append((sx * (r_drum * math.cos(ang)), ym - r_drum * math.sin(ang)))
        # Lofted vertical wall + 8 cm 45-deg top chamfer ring (R=1.22 at h=1.72 -> R=1.14 at h=1.80)!
        pts_top = []
        for i in range(arc_n + 1):
            ang = ang_lim_top - (2.0 * ang_lim_top) * (i / arc_n)
            pts_top.append((sx * (r_top * math.cos(ang)), ym - r_top * math.sin(ang)))

        # Build lower vertical drum body (h_bot .. h_ch)
        p_lower = list(pts_bot)
        if sx < 0:
            p_lower = list(reversed(p_lower))
        add_extruded_poly_z(bm_cowl, p_lower, z_from_h(h_bot), z_from_h(h_ch))

        # Build crisp 8 cm chamfered upper crown (h_ch .. h_top) lofted cleanly from pts_bot (R=1.22) -> pts_top (R=1.14),
        # with the recessed semicircular dark top pocket carved out along the inner wall!
        v_lo = [bm_cowl.verts.new((x, y, z_from_h(h_ch))) for (x, y) in pts_bot]
        v_hi = [bm_cowl.verts.new((x, y, z_from_h(h_top))) for (x, y) in pts_top]
        # Outer 45-deg chamfer faces around the entire curved rim
        for i in range(arc_n):
            if sx > 0:
                bm_cowl.faces.new((v_lo[i], v_lo[i + 1], v_hi[i + 1], v_hi[i]))
            else:
                bm_cowl.faces.new((v_lo[i + 1], v_lo[i], v_hi[i], v_hi[i + 1]))
        # Front & rear chamfered end caps at |X|=x_in_c
        # Inner flat wall vertices along |X|=x_in_c at h_ch and h_top (stepping cleanly around the pocket at Y=ym±0.28)
        if sx > 0:
            bm_cowl.faces.new((v_lo[-1], v_lo[0], v_hi[0], v_hi[-1]))
        else:
            bm_cowl.faces.new((v_lo[0], v_lo[-1], v_hi[-1], v_hi[0]))

        # Top deck face at h_top with semicircular pocket cutout (inset inside R=1.14)
        top_poly = list(pts_top)
        inner_ret = [(sx * x_in_c, ym + 0.28)]
        for i in range(1, 10):
            a = math.pi * 0.5 - math.pi * (i / 10)
            px = x_in_c + 0.26 * math.cos(a)
            py = ym + 0.25 * math.sin(a)
            inner_ret.append((sx * px, py))
        inner_ret.append((sx * x_in_c, ym - 0.28))
        top_with_cut = top_poly + inner_ret
        if sx < 0:
            top_with_cut = list(reversed(top_with_cut))
        # Extrude thin 5 cm recessed deck lip (h_deck .. h_top) so the dark pocket sits cleanly 4 cm sunken inside!
        # Wait: to avoid duplicating outer faces at h_ch..h_top, simply cap the top crown at h_top with pocket walls!
        # Even cleaner: build crown floor at h_ch..h_top using v_hi -> inner_ret!
        v_top_inner = [bm_cowl.verts.new((x, y, z_from_h(h_top))) for (x, y) in inner_ret]
        v_deck_inner = [bm_cowl.verts.new((x, y, z_from_h(h_deck))) for (x, y) in inner_ret]
        # Top flat face (n-gon capped cleanly around the pocket; triangulated automatically at export)
        top_ring = list(v_hi) + v_top_inner
        if sx < 0:
            top_ring = list(reversed(top_ring))
        bm_cowl.faces.new(top_ring)
        # Vertical inner rim walls of the recessed pocket (from h_top down to h_deck)
        for i in range(len(v_top_inner) - 1):
            if sx > 0:
                bm_cowl.faces.new((v_top_inner[i], v_top_inner[i + 1], v_deck_inner[i + 1], v_deck_inner[i]))
            else:
                bm_cowl.faces.new((v_top_inner[i + 1], v_top_inner[i], v_deck_inner[i], v_deck_inner[i + 1]))

        # True RECESSED dark semicircular pocket floor inside the cutout (sunken 4 cm below h_top!)
        p_pts = [(sx * x_in_c, ym - 0.255)]
        for i in range(11):
            a = -math.pi * 0.5 + math.pi * (i / 10)
            px = x_in_c + 0.255 * math.cos(a)
            py = ym + 0.245 * math.sin(a)
            p_pts.append((sx * px, py))
        if sx < 0:
            p_pts = list(reversed(p_pts))
        add_extruded_poly_z(bm_pocket, p_pts, z_from_h(h_deck - 0.03), z_from_h(h_deck + 0.01))

        # RECESSED lower-front circular trunnion boss tangent to the round drum wall (18 deg forward of Y=2.50!)
        boss_ang = math.radians(18.0)
        bx = sx * (r_drum * math.cos(boss_ang))
        by = ym - r_drum * math.sin(boss_ang)
        bz = z_from_h(0.46)
        rot_z = -sx * boss_ang
        m_b = (
            Matrix.Translation((bx, by, bz))
            @ Matrix.Rotation(rot_z, 4, 'Z')
            @ Matrix.Rotation(math.radians(90.0), 4, 'Y')
        )
        bmesh.ops.create_cone(bm_boss, cap_ends=True, cap_tris=False, segments=20, radius1=0.165, radius2=0.150, depth=0.055, matrix=m_b)

    bmesh.ops.remove_doubles(bm_cowl, verts=bm_cowl.verts, dist=0.001)
    finalize_obj(bm_cowl, "Receiver_Cowls", col, "PaintedMetal_Colorable", "receiver", parent=root, bevel_width=0.008, flat_chamfers=True)
    finalize_obj(bm_pocket, "Receiver_TopPockets", col, "PaintedMetal_VeryDark", "receiver", parent=root, bevel_width=0.004)
    finalize_obj(bm_boss, "Receiver_CheekBosses", col, "PaintedMetal_VeryDark", "receiver", parent=root, bevel_width=0.004)

    # 3. Sleek cylindrical shoulder optic pods cradled cleanly INSIDE the chamfered drum roof (|X|=0.78 < r_top=1.14!)
    bm_sens = bmesh.new()
    bm_lens = bmesh.new()
    for sx in (-1.0, 1.0):
        add_cyl_y(bm_sens, 0.125, 0.125, 0.62, center=(sx * 0.78, 2.24, z_from_h(h_top + 0.08)), segs=22)
        add_box(bm_sens, 0.24, 0.58, 0.16, center=(sx * 0.78, 2.25, z_from_h(h_top + 0.02)))
        add_cyl_y(bm_lens, 0.105, 0.105, 0.06, center=(sx * 0.78, 1.92, z_from_h(h_top + 0.08)), segs=22)
    finalize_obj(bm_sens, "Receiver_ShoulderSensors", col, "PaintedMetal_Colorable", "receiver", parent=root, bevel_width=0.008)
    finalize_obj(bm_lens, "Receiver_SensorBezels", col, "PaintedMetal_VeryDark", "receiver", parent=root, bevel_width=0.004)

    # 4. Side Terminal Keypad Placeholder seated inside a dark tangent bezel on the right drum flank (-X, Y=2.50)
    bm_kpb = bmesh.new()
    add_box(bm_kpb, 0.08, 0.34, 0.24, center=(-(r_drum - 0.01), ym, z_from_h(1.18)))
    finalize_obj(bm_kpb, "TerminalKeypad_Bezel", col, "PaintedMetal_VeryDark", "receiver", parent=root, bevel_width=0.006)
    bm_kp = bmesh.new()
    add_box(bm_kp, 0.03, 0.254, 0.15, center=(-(r_drum + 0.028), ym, z_from_h(1.18)))
    finalize_obj(bm_kp, "TerminalKeypad_Blockout", col, "Terminal", "receiver", parent=root)


def build_breech(col, root, d):
    """100% coaxial cylindrical breech assembly matching the green-circled isometric close-up:
    1. Corrugated dark rear cooling-fin cap (6 tight circular ribs)
    2. Smooth paintable cylindrical breech drum (R=0.43 m, twin circular upper-rear port recesses)
    3. Smooth dark inner breech cylinder -> 5-ribbed stepped collar -> smooth dark barrel throat (NO top box ridge!)
    4. Perforated paintable cylindrical/octagonal breech coupler with circular side vent holes + central injector rod.
    """
    zb = d["z_bore"] + 0.05  # Breech cylinder axis (h = 1.23 m)

    # 1. Rear corrugated dark cooling cap (Y = +4.00 .. +4.62, 6 crisp circumferential fins)
    bm_rear = bmesh.new()
    add_cyl_y(bm_rear, 0.34, 0.34, 0.46, center=(0.0, 4.24, zb), segs=28)
    add_cyl_y(bm_rear, 0.34, 0.28, 0.16, center=(0.0, 4.54, zb), segs=28)
    for i in range(6):
        yy = 4.04 + i * 0.088
        r_rib = 0.372 if i < 5 else 0.350
        add_cyl_y(bm_rear, r_rib, r_rib, 0.044, center=(0.0, yy, zb), segs=28)
    finalize_obj(bm_rear, "Breech_RearCap", col, "PaintedMetal_Darker", "breech", parent=root, bevel_width=0.004)

    # 2. Smooth paintable cylindrical breech drum (Y = +2.54 .. +4.02, R = 0.43 m)
    bm_mid = bmesh.new()
    add_cyl_y(bm_mid, 0.43, 0.39, 0.05, center=(0.0, 3.995, zb), segs=32)
    add_cyl_y(bm_mid, 0.43, 0.43, 1.38, center=(0.0, 3.28, zb), segs=32)
    add_cyl_y(bm_mid, 0.40, 0.43, 0.05, center=(0.0, 2.565, zb), segs=32)
    finalize_obj(bm_mid, "Breech_DorsalCore", col, "PaintedMetal_Colorable", "breech", parent=root, bevel_width=0.0)

    # Twin circular dark port/bolt recesses on upper rear of the cylindrical drum (±32 deg off 12 o'clock)
    bm_latch = bmesh.new()
    for sx in (-1.0, 1.0):
        ang = math.radians(sx * 32.0)
        r_surf = 0.422
        px = r_surf * math.sin(ang)
        pz = zb + r_surf * math.cos(ang)
        m = Matrix.Translation((px, 3.74, pz)) @ Matrix.Rotation(-ang, 4, 'Y')
        bmesh.ops.create_cone(bm_latch, cap_ends=True, cap_tris=False, segments=16, radius1=0.068, radius2=0.062, depth=0.028, matrix=m)
    finalize_obj(bm_latch, "Breech_DorsalLatches", col, "PaintedMetal_VeryDark", "breech", parent=root, bevel_width=0.004)

    # 3. Dark stepped cylindrical mid-breech -> 5-ribbed collar -> smooth cylindrical barrel throat (100% round!)
    bm_yoke = bmesh.new()
    # Smooth dark inner drum emerging from white breech (Y = +2.06 .. +2.56, R = 0.395 m)
    add_cyl_y(bm_yoke, 0.395, 0.395, 0.50, center=(0.0, 2.31, zb), segs=28)
    # 5-ribbed dark collar stepping smoothly forward (Y = +1.58 .. +2.06)
    add_cyl_y(bm_yoke, 0.32, 0.395, 0.48, center=(0.0, 1.82, zb - 0.015), segs=28)
    for i in range(5):
        yy = 1.62 + i * 0.098
        r_rib = 0.365 + i * 0.014
        add_cyl_y(bm_yoke, r_rib, r_rib, 0.048, center=(0.0, yy, zb - 0.015 + i * 0.003), segs=28)
    # Smooth dark cylindrical barrel throat transitioning onto bore axis (Y = +1.14 .. +1.60, R = 0.27 m)
    add_cyl_y(bm_yoke, 0.26, 0.30, 0.46, center=(0.0, 1.37, d["z_bore"] + 0.01), segs=28)
    # Dark stepped collar ring right behind the white perforated coupler (Y = +1.00 .. +1.16)
    add_cyl_y(bm_yoke, 0.215, 0.245, 0.16, center=(0.0, 1.08, d["z_bore"]), segs=24)
    finalize_obj(bm_yoke, "Breech_RibbedYoke", col, "PaintedMetal_VeryDark", "breech", parent=root, bevel_width=0.004)

    # 4. Perforated paintable cylindrical/octagonal breech coupler (Y = +0.18 .. +1.02) + dark vent holes + injector rod
    bm_coup = bmesh.new()
    # 12-sided faceted cylindrical white sleeve matching green-circle close-up
    add_cyl_y(bm_coup, d["coupler_r"], d["coupler_r"], 0.78, center=(0.0, 0.62, d["z_bore"]), segs=12)
    # Stepped white front nose cap (Y = +0.16 .. +0.24)
    add_cyl_y(bm_coup, 0.135, d["coupler_r"], 0.08, center=(0.0, 0.20, d["z_bore"]), segs=12)
    finalize_obj(bm_coup, "Breech_Coupler", col, "PaintedMetal_Colorable", "breech", parent=root, bevel_width=0.005)

    # Recessed dark circular vent/bolt holes around the white coupler + central dark injector rod into rail gap!
    bm_cr = bmesh.new()
    for yy, deg_list in ((0.78, (55, 115, 245, 305)), (0.46, (75, 135, 225, 285))):
        for deg in deg_list:
            ang = math.radians(deg)
            r_h = d["coupler_r"] - 0.005
            px = r_h * math.sin(ang)
            pz = d["z_bore"] + r_h * math.cos(ang)
            m = Matrix.Translation((px, yy, pz)) @ Matrix.Rotation(-ang, 4, 'Y')
            bmesh.ops.create_cone(bm_cr, cap_ends=True, cap_tris=False, segments=14, radius1=0.044, radius2=0.040, depth=0.024, matrix=m)
    # Central dark cylindrical injector rod bridging from coupler nose cleanly into the 3-blade accelerator channel
    add_cyl_y(bm_cr, 0.055, 0.055, 0.62, center=(0.0, -0.14, d["z_bore"]), segs=16)
    finalize_obj(bm_cr, "Breech_CouplerCollar", col, "PaintedMetal_VeryDark", "breech", parent=root, bevel_width=0.003)


def build_rear_prongs(col, root, d):
    """Chunky twin rear capacitor prongs (Cell 4) with bold collared rear flange, RECESSED flush top drums,
    rear cooling fins, and compact underside manifold."""
    bm_body = bmesh.new()
    bm_fins = bmesh.new()
    bm_drums = bmesh.new()

    pw = d["prong_x_out"] - d["prong_x_in"]
    px_c = 0.5 * (d["prong_x_in"] + d["prong_x_out"])
    pl = d["prong_y_back"] - d["prong_y_front"]
    py_c = 0.5 * (d["prong_y_back"] + d["prong_y_front"])
    h_bot, h_top = d["prong_h_bot"], d["prong_h_top"]
    ph = h_top - h_bot
    pz_c = z_from_h(0.5 * (h_top + h_bot))
    h_well = h_top - 0.08

    for sx in (-1.0, 1.0):
        # Main rectangular prong hull up to well floor
        add_box(bm_body, pw, pl - 0.20, h_well - h_bot, center=(sx * px_c, py_c - 0.10, z_from_h(0.5 * (h_bot + h_well))))
        # Raised left/right longitudinal side rails on top deck
        rail_w = 0.08
        for side in (-1.0, 1.0):
            rx_pos = sx * px_c + side * (pw * 0.5 - rail_w * 0.5)
            add_box(bm_body, rail_w, pl - 0.20, 0.08, center=(rx_pos, py_c - 0.10, z_from_h(h_well + 0.04)))
        # Cross divider ribs between the 3 drum bays (Y = 3.58, 4.32, 5.06, 5.80 — all cleanly behind curved drum!)
        for iy in range(4):
            yy = 3.58 + iy * 0.74
            add_box(bm_body, pw, 0.075, 0.08, center=(sx * px_c, yy, z_from_h(h_well + 0.04)))

        # 3 RECESSED circular capacitor drums seated flush inside framed top wells (fit cleanly inside 0.56 m prong width!)
        for iy in range(3):
            yy = 3.95 + iy * 0.74
            add_cyl_z(bm_drums, 0.205, 0.195, 0.065, center=(sx * px_c, yy, z_from_h(h_well + 0.0325)), segs=22)

        # Bold collared rear end-cap flange (Y = 5.86 .. 6.08, top flush with chamfer start h=1.72!)
        add_box(bm_body, pw + 0.10, 0.22, ph + 0.10, center=(sx * px_c, d["prong_y_back"] - 0.11, pz_c))

        # Rear outer heat-sink cooling fins (Y = 5.14 .. 5.86)
        for iz in range(6):
            zz = z_from_h(h_bot + 0.09 + iz * 0.15)
            add_box(bm_fins, 0.04, 0.70, 0.05, center=(sx * (d["prong_x_out"] + 0.01), 5.50, zz))

    # Underside mechanical manifold under rear prongs/breech (Y = 3.45 .. 4.62, h = 0.40 .. 0.86)
    add_box(bm_body, 1.44, 1.12, 0.44, center=(0.0, 4.04, z_from_h(0.64)))
    m_acc = Matrix.Translation((0.0, 4.46, z_from_h(0.62))) @ Matrix.Rotation(math.radians(90.0), 4, 'Y')
    bmesh.ops.create_cone(bm_fins, cap_ends=True, cap_tris=False, segments=20, radius1=0.20, radius2=0.20, depth=1.28, matrix=m_acc)

    finalize_obj(bm_body, "Prongs_Hull", col, "PaintedMetal_Darker", "prongs", parent=root, bevel_width=0.010)
    finalize_obj(bm_drums, "Prongs_CapacitorDrums", col, "PaintedMetal_VeryDark", "prongs", parent=root, bevel_width=0.006)
    finalize_obj(bm_fins, "Prongs_FinsAndManifold", col, "PaintedMetal_VeryDark", "prongs", parent=root, bevel_width=0.005)


def _add_lofted_blade(bm, stations, angle_deg, z_bore):
    rot = Matrix.Rotation(math.radians(angle_deg), 4, 'Y')
    rings = []
    for (y, r_in, r_out, wi, wo) in stations:
        r_mid = r_in + (r_out - r_in) * 0.44
        pts_local = [
            (-wi, r_in),
            (wi, r_in),
            (wi, r_mid),
            (wo, r_out),
            (-wo, r_out),
            (-wi, r_mid),
        ]
        ring = []
        for (lx, lz) in pts_local:
            p = rot @ Vector((lx, 0.0, lz))
            ring.append(bm.verts.new((p.x, y, z_bore + p.z)))
        rings.append(ring)

    bm.faces.new(rings[0])
    bm.faces.new(list(reversed(rings[-1])))
    n_pts = len(rings[0])
    for s in range(len(rings) - 1):
        r0, r1 = rings[s], rings[s + 1]
        for i in range(n_pts):
            j = (i + 1) % n_pts
            bm.faces.new((r0[i], r1[i], r1[j], r0[j]))


def build_barrel(col, root, d):
    """3 separate radial blades (inverted-Y: 0, 140, 220 deg), sleek continuous straight taper (NO rear shoulder step!),
    full length to front of 5-cell block (Y = -6.20), clear of widened |X|=0.54 cowl opening + Emissive3 rails."""
    zb = d["z_bore"]
    bm_blades = bmesh.new()
    bm_emissive = bmesh.new()

    for ang in d["blade_angles"]:
        ls = 1.0 if abs(ang) < 1.0 else d["blade_lower_scale"]
        r_root = d["blade_r_out_root"] * ls
        r_tip = d["blade_r_out_tip"] * ls
        y0 = d["blade_y_root"]       # +1.48
        y1 = d["blade_y_taper_end"]  # -5.96
        # Linear interpolation helper for continuous straight outer taper (zero shoulder step!)
        def r_at(y):
            t = (y0 - y) / (y0 - y1)
            return r_root + (r_tip - r_root) * t

        stations = [
            (y0,           d["blade_r_in_root"], r_at(y0),   0.056, 0.036),
            (0.05,         d["blade_r_in_root"], r_at(0.05), 0.054, 0.035),
            (-0.40,        d["blade_r_in_mid"],  r_at(-0.40), 0.052, 0.033),
            (-3.20,        0.115,                r_at(-3.20), 0.046, 0.029),
            (y1,           d["blade_r_in_tip"],  r_at(y1),   0.040, 0.024),
            (d["blade_y_tip"], d["blade_r_in_tip"], 0.165 * ls, 0.028, 0.018),
        ]
        _add_lofted_blade(bm_blades, stations, ang, zb)

        # Crisp Emissive3 accelerator rail strips on BOTH inner sides of each blade
        rot = Matrix.Rotation(math.radians(ang), 4, 'Y')
        rail_len = d["rail_y_back"] - d["rail_y_front"]
        rail_yc = 0.5 * (d["rail_y_back"] + d["rail_y_front"])
        for side in (-1.0, 1.0):
            p_loc = rot @ Vector((side * 0.046, 0.0, 0.172))
            m = (
                Matrix.Translation((p_loc.x, rail_yc, zb + p_loc.z))
                @ rot
                @ Matrix.Diagonal((0.022, rail_len, 0.105, 1.0))
            )
            bmesh.ops.create_cube(bm_emissive, size=1.0, matrix=m)

    finalize_obj(bm_blades, "Barrel_ThreeBlades", col, "BlackMetal", "barrel", parent=root, bevel_width=0.008)
    finalize_obj(
        bm_emissive, "Barrel_EmissiveRails", col, "Emissive3", "barrel", parent=root,
        bevel_width=0.0, custom_uv_fn=apply_emissive_strip_uv
    )


def build_all():
    sc = ensure_seut_scene(SUBTYPE_ID)
    main_col = seut_col(sc, 'main')
    link_vanilla_materials(NEEDED_MATS)
    clear_collection_objects(main_col)

    d = get_dims()
    root = bpy.data.objects.new(SUBTYPE_ID, None)
    root.empty_display_type = 'PLAIN_AXES'
    root.empty_display_size = 0.5
    main_col.objects.link(root)

    build_pedestal(main_col, root, d)
    build_receiver(main_col, root, d)
    build_breech(main_col, root, d)
    build_rear_prongs(main_col, root, d)
    build_barrel(main_col, root, d)

    # Muzzle dummy placeholder (local +Y pointing world -Y forward!)
    muzzle = bpy.data.objects.new("muzzle_projectile_1", None)
    muzzle.empty_display_type = 'ARROWS'
    muzzle.empty_display_size = 0.4
    muzzle.location = (0.0, -5.95, d["z_bore"])
    muzzle.rotation_euler = (0.0, 0.0, math.pi)
    muzzle.parent = root
    main_col.objects.link(muzzle)

    bpy.ops.wm.save_as_mainfile(filepath=BLEND_PATH)
    print(f"Saved blockout v12 to {BLEND_PATH} ({len(main_col.objects)} objects in {main_col.name})")


if __name__ == "__main__":
    build_all()
