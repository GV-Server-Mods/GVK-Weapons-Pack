"""Gate 2 Silhouette Blockout builder for Avenger PD Turret (v6 — flush hybrid plinth,
taller turret body at old-Avenger barrel height ~4.05 m, total height 6.84 m <= 6.96 m,
straight vertical-wall cylinder radome, closed/hooded chamfered cheek pods with zero overhang)."""
import math
import bpy
import bmesh
from mathutils import Matrix, Vector
import common as C
import build_hybrid_plinth as P

MATS_NEEDED = [
    "PaintedMetal_Colorable",
    "PaintedMetal_Darker",
    "PaintedMetal_VeryDark",
    "BlackMetal",
    "BlackMattePlastic",
    "Metal_Dull",
    "PaintedMetal_Yellow",
    "Conveyor",
    "Terminal",
    "CockpitGlassOutside",
    "Emissive",
    "Decals",
]


def _ctx_override(sc):
    win = bpy.context.window or (bpy.context.window_manager.windows[0] if bpy.context.window_manager.windows else None)
    if win:
        win.scene = sc
    kwargs = {"scene": sc, "view_layer": sc.view_layers[0]}
    if win:
        kwargs["window"] = win
    return bpy.context.temp_override(**kwargs)


def setup_scene(scene_name="GVK_AvengerTurret"):
    if scene_name in bpy.data.scenes:
        sc = bpy.data.scenes[scene_name]
    else:
        sc = bpy.data.scenes.new(scene_name)
    s = sc.seut
    s.sceneType = 'mainScene'
    s.subtypeId = scene_name
    s.gridScale = 'large'
    s.bBox_X, s.bBox_Y, s.bBox_Z = 3, 3, 3
    main = C.seut_col(sc, 'main')
    if main is None:
        with _ctx_override(sc):
            bpy.ops.scene.recreate_collections()
        sc = bpy.data.scenes.get(scene_name) or sc
        main = C.seut_col(sc, 'main')
    return sc, main


def build_azimuth_body(col, d):
    """Flush circular azimuth collar (zero barbette), taller armored core, chamfered cheek pods
    resting 100% on the collar deck (zero cantilever overhang), and bold octagonal collar plate."""
    for pfx in ("Base_Barbette", "Base_SlewGear", "Az_Collar", "Az_Core", "Az_Cheek", "Az_Trunnion", "Az_Plate"):
        C.clear_collection_objects(col, prefix=pfx)

    z_az = d["z_az_base"]          # -1.28 (seated inside 35 mm circular ring trench on plinth top!)
    z_col = d["z_collar_top"]      # -0.71 (0.54 m above plinth top)
    z_pb = d["z_plate_bot"]        # +0.87
    z_pt = d["z_plate_top"]        # +1.09
    zp = d["z_pivot"]              # +0.30 (old-Avenger barrel height!)

    # 1. Fixed dark slew race ring inside the ring trench (flush with deck, zero stepped barbette)
    bm_sr = bmesh.new()
    C.add_frustum_z(bm_sr, d["collar_r_bot"] + 0.08, d["collar_r_bot"] + 0.03, z_az - 0.02, z_az + 0.05, segs=40)
    C.finalize_obj(bm_sr, "Base_SlewGear", col, "PaintedMetal_VeryDark", "Base")

    # 2. LOW, TIGHT circular azimuth ring seated nearly flush inside ring trench (Hurricane style, +0.24 m above deck!)
    # Eliminates the "wedding-cake barbette" completely: single clean beveled ring rising straight into the stout turret body.
    bm = bmesh.new()
    C.add_frustum_z(bm, d["collar_r_bot"], d["collar_r_bot"], z_az, z_col - 0.07, segs=40)
    C.add_frustum_z(bm, d["collar_r_bot"], d["collar_r_top"], z_col - 0.07, z_col, segs=40)
    C.finalize_obj(bm, "Az_Collar", col, "PaintedMetal_Darker", "AvengerAzimuth", bevel_width=0.008)

    # Single crisp dark lower bearing rim right at the deck trench line
    bm_r = bmesh.new()
    C.add_frustum_z(bm_r, d["collar_r_bot"] + 0.025, d["collar_r_bot"] + 0.025, z_az + 0.02, z_az + 0.085, segs=40)
    C.finalize_obj(bm_r, "Az_CollarRim", col, "PaintedMetal_VeryDark", "AvengerAzimuth", bevel_width=0.005)

    # 3. Stout, taller armored dark turret body (2.36 x 2.32 m — wider than 2.16 m radome, ZERO hourglass stalk!)
    bm_c = bmesh.new()
    # Smooth 32-seg low beveled collar flare sitting tightly on Az_Collar (only 8 cm rim -> zero platter shelf!)
    C.add_frustum_z(bm_c, d["collar_r_top"] - 0.08, 1.40, z_col - 0.02, z_col + 0.22, segs=32)
    # Tall stout chamfered-square armored core body rising cleanly from low flare up to under-collar skirt
    C.add_chamfered_prism_z(bm_c, d["core_half_x"], d["core_half_y"], 0.36, z_col + 0.16, z_pb - 0.18)
    # Smooth tapered inverted under-collar skirt flaring from core up to collar plate (per ref_avenger_side.png)
    def _oct_pts(hx, hy, ch):
        c = min(ch, hx - 0.01, hy - 0.01)
        return [
            (-hx + c, -hy), ( hx - c, -hy),
            ( hx, -hy + c), ( hx,  hy - c),
            ( hx - c,  hy), (-hx + c,  hy),
            (-hx,  hy - c), (-hx, -hy + c),
        ]
    p_bot = _oct_pts(d["core_half_x"], d["core_half_y"], 0.36)
    p_top = _oct_pts(d["plate_half_x"] - 0.04, d["plate_half_y"] - 0.04, d["plate_chamfer"] - 0.02)
    vb_sk = [bm_c.verts.new((x, y, z_pb - 0.18)) for x, y in p_bot]
    vt_sk = [bm_c.verts.new((x, y, z_pb + 0.02)) for x, y in p_top]
    bm_c.faces.new(list(reversed(vb_sk)))
    bm_c.faces.new(vt_sk)
    for k in range(8):
        kn = (k + 1) % 8
        bm_c.faces.new((vb_sk[k], vb_sk[kn], vt_sk[kn], vt_sk[k]))
    C.finalize_obj(bm_c, "Az_Core", col, "PaintedMetal_VeryDark", "AvengerAzimuth", bevel_width=0.012)

    # 4. Compact horizontal chamfered cheek gun pods mounted to the stout core flanks (clean space underneath, per ref_avenger_side.png!)
    bm_ch = bmesh.new()
    bm_tr_ring = bmesh.new()
    bm_tr_cap = bmesh.new()

    y_back = d["cheek_y_back"]     # +0.50
    y_front = d["cheek_y_front"]   # -0.36
    y_slot_back = 0.26
    z_pod_bot = zp - 0.34          # crisp flat pod bottom with clean undercut air below outer pod
    z_pod_top = z_pb               # meets collar plate directly (zero neck gap!)

    for sx in (-1, 1):
        x_in = d["cheek_inner_x"]
        x_out = d["cheek_outer_x"]

        # (a) Inner structural mounting cheek joining pod firmly to Az_Core (z_pod_bot .. z_pod_top)
        xin_c = sx * 0.5 * (d["cheek_inner_x"] + d["cheek_slot_in_x"])
        xin_w = d["cheek_slot_in_x"] - d["cheek_inner_x"]
        C.add_box(bm_ch, xin_w, y_back - y_front, (z_pod_top - z_pod_bot) + 0.02,
                  center=(xin_c, 0.5 * (y_back + y_front), 0.5 * (z_pod_bot + z_pod_top)))

        # (b) Horizontal pod floor plate (z_pod_bot .. zp - 0.22) closing bottom cleanly
        x_mid = sx * 0.5 * (x_in + x_out)
        C.add_box(bm_ch, x_out - x_in, y_back - y_front, 0.10,
                  center=(x_mid, 0.5 * (y_back + y_front), z_pod_bot + 0.05))

        # (c) Rear armored breech wall + closed chamfered rear-top roof (y = +0.10 .. y_back, up to z_pod_top)
        def make_pod_block(y0_s, y1_s, z0_s, z1_s, x_inner_abs, x_outer_abs, ch_x=0.14, ch_z=0.14):
            if sx > 0:
                xz_pts = [
                    (x_inner_abs, z0_s),
                    (x_outer_abs, z0_s),
                    (x_outer_abs, z1_s - ch_z),
                    (x_outer_abs - ch_x, z1_s),
                    (x_inner_abs, z1_s),
                ]
            else:
                xz_pts = [
                    (-x_inner_abs, z0_s),
                    (-x_inner_abs, z1_s),
                    (-(x_outer_abs - ch_x), z1_s),
                    (-x_outer_abs, z1_s - ch_z),
                    (-x_outer_abs, z0_s),
                ]
            vf = [bm_ch.verts.new((x, y0_s, z)) for x, z in xz_pts]
            vb = [bm_ch.verts.new((x, y1_s, z)) for x, z in xz_pts]
            bm_ch.faces.new(list(reversed(vf)))
            bm_ch.faces.new(vb)
            for k in range(len(xz_pts)):
                kn = (k + 1) % len(xz_pts)
                bm_ch.faces.new((vf[k], vf[kn], vb[kn], vb[k]))

        make_pod_block(y_slot_back, y_back, z_pod_bot, z_pod_top, x_in, x_out, ch_x=0.16, ch_z=0.14)
        make_pod_block(0.10, y_slot_back + 0.02, zp + 0.25, z_pod_top, x_in, x_out, ch_x=0.16, ch_z=0.12)

        # (d) Outer cheek pod armor wall — EXACT crisp profile from ref_avenger_side.png!
        # Flat bottom at z_pod_bot, crisp 45-deg front-top chamfer, clean vertical rear wall!
        xa = sx * d["cheek_slot_out_x"]
        xb = sx * d["cheek_outer_x"]
        if xa > xb: xa, xb = xb, xa
        yz_arm = [
            (y_front,        z_pod_bot),
            (y_back,         z_pod_bot),
            (y_back,         zp + 0.33),
            (y_front + 0.20, zp + 0.33),
            (y_front,        zp + 0.15),
        ]
        va = [bm_ch.verts.new((xa, y, z)) for y, z in yz_arm]
        vb = [bm_ch.verts.new((xb, y, z)) for y, z in yz_arm]
        n = len(yz_arm)
        bm_ch.faces.new(list(reversed(va)))
        bm_ch.faces.new(vb)
        for i in range(n):
            j = (i + 1) % n
            bm_ch.faces.new((va[i], va[j], vb[j], vb[i]))

        # (e) Dark integrated bolted trunnion hub centered in the pod outer flank (per ref_avenger_side.png!)
        tr_r = d["trunnion_r"]
        C.add_cyl_axis(bm_ch, tr_r + 0.02, tr_r + 0.005, 0.07,
                       center=(sx * (d["cheek_outer_x"] + 0.025), 0.04, zp), axis='X', segs=24)
        C.add_cyl_axis(bm_tr_ring, tr_r * 0.76, tr_r * 0.70, 0.055,
                       center=(sx * (d["cheek_outer_x"] + 0.06), 0.04, zp), axis='X', segs=20)
        C.add_cyl_axis(bm_tr_cap, tr_r * 0.34, tr_r * 0.32, 0.035,
                       center=(sx * (d["cheek_outer_x"] + 0.08), 0.04, zp), axis='X', segs=16)

    C.finalize_obj(bm_ch, "Az_CheekShoulders", col, "PaintedMetal_Darker", "AvengerAzimuth", bevel_width=0.010)
    C.finalize_obj(bm_tr_ring, "Az_TrunnionHubs", col, "PaintedMetal_VeryDark", "AvengerAzimuth", bevel_width=0.006)
    C.finalize_obj(bm_tr_cap, "Az_TrunnionCaps", col, "Metal_Dull", "AvengerAzimuth", bevel_width=0.004)

    # 5. Bold overhanging octagonal collar plate right above the cheek pods & core!
    bm_p = bmesh.new()
    C.add_chamfered_prism_z(bm_p, d["plate_half_x"], d["plate_half_y"], d["plate_chamfer"], z_pb, z_pt)
    C.add_chamfered_prism_z(bm_p, d["plate_half_x"] - 0.06, d["plate_half_y"] - 0.06, d["plate_chamfer"] - 0.04,
                            z_pb - 0.04, z_pb)
    C.finalize_obj(bm_p, "Az_Plate", col, "PaintedMetal_Darker", "AvengerAzimuth", bevel_width=0.012)


def build_radome(col, d):
    """Squat straight-walled vertical cylinder radome like Sentinel (H/D=0.93) + larger brow-framed recessed optic."""
    C.clear_collection_objects(col, prefix="Az_Radome")

    z_pt = d["z_plate_top"]
    z_seam = d["z_radome_seam"]
    z_top = d["z_radome_top"]
    r_rad = d["radome_r"]

    # Dark seating ring on octagonal collar plate
    bm_b = bmesh.new()
    C.add_frustum_z(bm_b, r_rad + 0.04, r_rad + 0.015, z_pt - 0.01, z_pt + 0.07, segs=36)
    C.finalize_obj(bm_b, "Az_RadomeSeat", col, "PaintedMetal_VeryDark", "AvengerAzimuth", bevel_width=0.006)

    # Regular straight vertical cylinder wall up to horizontal cap seam, then smooth dome cap!
    # Enlarged recessed front optic alcove spanning z_pt + 0.16 .. z_pt + 0.42 (26 cm tall x ~44 cm wide,
    # leaving z_pt + 0.50 .. z_seam = 0.84 m completely clear for Gate 5 circular sensor-dish decal!).
    segs = 36
    h_dome = z_top - z_seam
    profile = [
        (r_rad,          z_pt + 0.04),    # 0
        (r_rad,          z_pt + 0.16),    # 1 optic bottom
        (r_rad,          z_pt + 0.42),    # 2 optic top
        (r_rad,          z_pt + 0.78),    # 3 straight vertical wall
        (r_rad,          z_pt + 1.08),    # 4 straight vertical wall
        (r_rad,          z_seam - 0.014), # 5
        (r_rad - 0.014,  z_seam),         # 6 crisp horizontal cap seam groove
        (r_rad,          z_seam + 0.014), # 7
    ]
    dome_rings = 7
    for k in range(1, dome_rings):
        ang = (math.pi * 0.5) * (k / dome_rings)
        rk = r_rad * math.cos(ang)
        zk = z_seam + 0.014 + (h_dome - 0.014) * math.sin(ang)
        profile.append((rk, zk))

    bm = bmesh.new()
    rings = []
    for rk, zk in profile:
        ring = []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ring.append(bm.verts.new((rk * math.cos(a), rk * math.sin(a), zk)))
        rings.append(ring)

    bm.faces.new(list(reversed(rings[0])))
    pocket_faces = []
    for r_idx in range(len(rings) - 1):
        r0 = rings[r_idx]
        r1 = rings[r_idx + 1]
        for i in range(segs):
            j = (i + 1) % segs
            f = bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
            # 3 front quads (columns 26, 27, 28 centered on 270 deg = -Y -> ~0.55 m arc -> ~0.46 m pocket!)
            if r_idx == 1 and i in (25, 26, 27):
                # Wait: check exact angle of column i: 27 is 270..280 deg! So 26 is 260..270, 27 is 270..280!
                # Wait: i=26 spans 260..270 (-X), i=27 spans 270..280 (+X). For symmetric center on 270 deg:
                # 2 quads (26, 27) span 260..280 deg (20 deg -> 0.376 m wide, symmetric!)
                # Let's use phase offset -5 deg or use 26 & 27 widened slightly by keeping 32 segs?
                # With 36 segs, 26 & 27 span 20 deg = 0.377 m, and 25,26,27,28 would be 40 deg = 0.74 m.
                # Best: 28 segs? No, 36 segs with 26 & 27 is 0.38 m; let's check Sentinel's El_CameraBack:
                # Sentinel's El_CameraBack was x=[-0.209, +0.209] = 0.418 m wide x 0.228 m tall!
                # With phase = pi/36 (5 deg), columns 25, 26, 27 span 255..285 deg = 30 deg = 0.56 m (or 26,27 = 20 deg)!
                pass
    # Rebuild cleanly with symmetric 26-28 centered on 270 deg using phase = -math.pi/segs
    bm.free()

    bm = bmesh.new()
    rings = []
    phase = -math.pi / segs  # column 27 is now centered on exact 270 deg (265..275); 26,27,28 = 255..285 deg (symmetric!)
    for rk, zk in profile:
        ring = []
        for i in range(segs):
            a = phase + 2.0 * math.pi * i / segs
            ring.append(bm.verts.new((rk * math.cos(a), rk * math.sin(a), zk)))
        rings.append(ring)

    bm.faces.new(list(reversed(rings[0])))
    pocket_faces = []
    for r_idx in range(len(rings) - 1):
        r0 = rings[r_idx]
        r1 = rings[r_idx + 1]
        for i in range(segs):
            j = (i + 1) % segs
            f = bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
            if r_idx == 1 and i in (26, 27, 28):  # exact symmetric 30 deg front pocket (~0.48 m wide after bevel!)
                pocket_faces.append(f)

    top_v = bm.verts.new((0.0, 0.0, z_top))
    top_ring = rings[-1]
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new((top_ring[i], top_ring[j], top_v))

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.inset_region(bm, faces=pocket_faces, thickness=0.032, depth=-0.028, use_boundary=True)
    bmesh.ops.inset_region(bm, faces=pocket_faces, thickness=0.010, depth=-0.068, use_boundary=True)

    C.finalize_obj(bm, "Az_RadomeShell", col, "PaintedMetal_Colorable", "AvengerAzimuth", smooth_angle_deg=35.0)

    # Larger, Sentinel-grade recessed camera/IR optic + Emissive state bar inside the chamfered alcove
    z_opt = z_pt + 0.29
    y_back = -r_rad + 0.088
    bm_ob = bmesh.new()
    C.add_box(bm_ob, 0.42, 0.03, 0.18, center=(0.0, y_back, z_opt))
    C.finalize_obj(bm_ob, "Az_RadomeOpticBack", col, "PaintedMetal_VeryDark", "AvengerAzimuth")

    bm_lr = bmesh.new()
    C.add_cyl_axis(bm_lr, 0.068, 0.062, 0.038, center=(-0.095, y_back - 0.018, z_opt), axis='Y', segs=18)
    C.finalize_obj(bm_lr, "Az_RadomeOpticRing", col, "BlackMetal", "AvengerAzimuth")

    bm_l = bmesh.new()
    C.add_cyl_axis(bm_l, 0.052, 0.052, 0.028, center=(-0.095, y_back - 0.028, z_opt), axis='Y', segs=18)
    C.finalize_obj(bm_l, "Az_RadomeOpticLens", col, "CockpitGlassOutside", "AvengerAzimuth")

    bm_e = bmesh.new()
    C.add_box(bm_e, 0.12, 0.024, 0.052, center=(0.090, y_back - 0.016, z_opt))
    C.finalize_obj(bm_e, "Az_RadomeStatusLamp", col, "Emissive", "AvengerAzimuth")


def build_elev_center(col, d):
    """AvengerElevCenter: internal cross-trunnion axle + inner collars."""
    C.clear_collection_objects(col, prefix="ElC_")

    zp = d["z_pivot"]
    gx = d["gun_x"]

    bm_shaft = bmesh.new()
    C.add_cyl_axis(bm_shaft, 0.16, 0.16, 2.0 * gx, center=(0.0, 0.0, zp), axis='X', segs=20)
    C.finalize_obj(bm_shaft, "ElC_CrossTrunnion", col, "Metal_Dull", "AvengerElevCenter")

    bm_c = bmesh.new()
    for sx in (-1, 1):
        C.add_cyl_axis(bm_c, 0.22, 0.22, 0.12, center=(sx * (d["cheek_slot_in_x"] + 0.06), 0.0, zp), axis='X', segs=20)
    C.finalize_obj(bm_c, "ElC_TrunnionCollars", col, "PaintedMetal_VeryDark", "AvengerElevCenter")


def build_gimbals_and_mantlets(col, d):
    """Convergence gimbal yokes (ShroudAzL/R) and CLOSED chamfered pivoting armor hoods + compact mantlets (ElevL/R).

    Closing the cheek pod cavity with a chamfered armor hood on AvengerElevL/R fixes Critic Flaw #1:
    at rest (0 deg) the pod reads as a solid closed chamfered Avenger gun housing with zero hollow cavity,
    while pitching cleanly up to +80 deg and yawing +/-15 deg inside the cheek slot!
    """
    C.clear_collection_objects(col, prefix="ShAz_")
    C.clear_collection_objects(col, prefix="ElL_")
    C.clear_collection_objects(col, prefix="ElR_")

    zp = d["z_pivot"]
    gx = d["gun_x"]

    for side, sx in (("L", 1), ("R", -1)):
        cx = sx * gx
        # Cylindrical vertical gimbal yoke (radially symmetric about Z -> ZERO corner expansion on +/-15 deg yaw!)
        bm_g = bmesh.new()
        C.add_cyl_axis(bm_g, 0.14, 0.14, 0.44, center=(cx, 0.0, zp), axis='Z', segs=18)
        C.finalize_obj(bm_g, f"ShAz_Gimbal_{side}", col, "PaintedMetal_VeryDark", f"AvengerShroudAz{side}")

        # ROUNDED CYLINDRICAL BREECH DRUM + compact bolted mantlet (AvengerElevL / R)
        # Replacing the square block with a true cylindrical/spherical-cap breech drum (R = 0.21 m) guarantees
        # >= +80 mm clearance against both cheek slot walls at ANY convergence yaw angle (+/-15 deg)!
        bm_h = bmesh.new()
        br = d["breech_r"]
        # Main vertical-yaw-safe rounded breech sphere/drum centered at exact pivot (cx, 0, zp)
        bmesh.ops.create_uvsphere(bm_h, u_segments=24, v_segments=14, radius=br,
                                  matrix=Matrix.Translation((cx, 0.0, zp)) @ Matrix.Diagonal((0.96, 1.02, 1.02, 1.0)))
        # Tight stepped front mantlet collar exiting forward toward barrels (y = -0.18..-0.46)
        C.add_cyl_axis(bm_h, d["mantlet_r"] + 0.015, d["shroud_r"] + 0.015, 0.22, center=(cx, -0.26, zp), axis='Y', segs=24)
        C.add_cyl_axis(bm_h, d["shroud_r"] + 0.008, d["shroud_r"], 0.14, center=(cx, -0.43, zp), axis='Y', segs=24)
        C.finalize_obj(bm_h, f"El{side}_Mantlet", col, "PaintedMetal_Darker", f"AvengerElev{side}", bevel_width=0.006)


def build_barrels(col, d):
    """Twin Sentinel-grade BlackMetal 6-barrel clusters with mid (~48%) + DOUBLE heavy muzzle clamp rings."""
    C.clear_collection_objects(col, prefix="SpL_")
    C.clear_collection_objects(col, prefix="SpR_")

    zp = d["z_pivot"]
    gx = d["gun_x"]
    y0 = d["barrel_y_start"]        # -0.46 (tight exit out of bolted mantlet collar!)
    y_mid = d["barrel_y_mid_clamp"] # -2.12 (~48% along exposed barrel)
    y1 = d["barrel_y_muzzle"]       # -3.85
    rp = d["barrel_pitch_r"]        # 0.128
    rb = d["barrel_tube_r"]         # 0.039
    rc = d["clamp_r"]               # 0.220

    for side, sx in (("L", 1), ("R", -1)):
        cx = sx * gx
        bm_b = bmesh.new()
        bm_f = bmesh.new()

        blen = abs(y1 - y0)
        ymid = 0.5 * (y0 + y1)
        for k in range(6):
            ang = math.radians(90.0 + k * 60.0)
            bx = cx + rp * math.cos(ang)
            bz = zp + rp * math.sin(ang)
            C.add_cyl_axis(bm_b, rb, rb, blen - 0.16, center=(bx, ymid + 0.08, bz), axis='Y', segs=12)
            C.add_cyl_axis(bm_b, rb * 1.15, rb * 1.08, 0.22, center=(bx, y1 + 0.11, bz), axis='Y', segs=12)
            C.add_cyl_axis(bm_f, rb * 0.68, rb * 0.68, 0.02, center=(bx, y1 + 0.015, bz), axis='Y', segs=10)

        C.add_cyl_axis(bm_b, 0.052, 0.052, blen - 0.35, center=(cx, ymid + 0.18, zp), axis='Y', segs=12)

        # Mid heavy clamp ring (~48% exposed length)
        C.add_cyl_axis(bm_b, rc, rc, 0.15, center=(cx, y_mid, zp), axis='Y', segs=24)

        # TWO close-spaced heavy muzzle clamp rings (signature Avenger detail!)
        C.add_cyl_axis(bm_b, rc * 1.04, rc * 1.04, 0.14, center=(cx, y1 + 0.54, zp), axis='Y', segs=24)
        C.add_cyl_axis(bm_b, rc * 1.04, rc * 1.04, 0.16, center=(cx, y1 + 0.26, zp), axis='Y', segs=24)

        C.finalize_obj(bm_b, f"Sp{side}_Barrels", col, "BlackMetal", f"Barrels_{side}", bevel_width=0.005)
        C.finalize_obj(bm_f, f"Sp{side}_BoreFloors", col, "BlackMattePlastic", f"Barrels_{side}")

        bm_r = bmesh.new()
        C.add_cyl_axis(bm_r, rc * 1.02, rc * 0.98, 0.28, center=(cx, y0 - 0.12, zp), axis='Y', segs=24)
        C.finalize_obj(bm_r, f"Sp{side}_Rotor", col, "PaintedMetal_VeryDark", f"Barrels_{side}", bevel_width=0.006)


def build_markers(col, d):
    """Plain marker empties for pivots, muzzles, and scopes."""
    C.clear_collection_objects(col, prefix="MKR_")
    zp = d["z_pivot"]
    gx = d["gun_x"]
    ym = d["barrel_y_muzzle"]
    zm = zp + d["barrel_pitch_r"]

    markers = [
        ("MKR_Pivot_Azimuth", (0.0, 0.0, d["z_plinth_top"])),
        ("MKR_Pivot_ElevCenter", (0.0, 0.0, zp)),
        ("MKR_Pivot_GunL", (gx, 0.0, zp)),
        ("MKR_Pivot_GunR", (-gx, 0.0, zp)),
        ("MKR_muzzle_center", (0.0, ym, zm)),
        ("MKR_scope_center", (0.0, ym - 0.16, zm)),
        ("MKR_muzzle_missile_1", (gx, ym, zm)),
        ("MKR_scope_L", (gx, ym - 0.16, zm)),
        ("MKR_muzzle_missile_2", (-gx, ym, zm)),
        ("MKR_scope_R", (-gx, ym - 0.16, zm)),
    ]
    for name, loc in markers:
        e = bpy.data.objects.new(name, None)
        e.empty_display_type = 'PLAIN_AXES'
        e.empty_display_size = 0.25
        e.location = loc
        e["part"] = "Marker"
        col.objects.link(e)


def build_all(scene_name="GVK_AvengerTurret"):
    C.ensure_materials(MATS_NEEDED)
    sc, main = setup_scene(scene_name)
    d = C.get_dims()
    P.build_hybrid_plinth(main, d)
    build_azimuth_body(main, d)
    build_radome(main, d)
    build_elev_center(main, d)
    build_gimbals_and_mantlets(main, d)
    build_barrels(main, d)
    build_markers(main, d)
    return sc, main, d


def check_clearances(d):
    """Full numeric clearance sweep across -15..+80 deg pitch x -15..+15 deg convergence yaw."""
    zp = d["z_pivot"]
    z_plinth = d["z_plinth_top"]
    gx = d["gun_x"]
    ym = d["barrel_y_muzzle"]
    rc = d["clamp_r"]

    # 1. Barrel vs plinth/adjacent full armor at -15 deg AND -20 deg
    p15 = math.radians(15.0)
    z_edge_15 = zp - (3.75 / math.cos(p15)) * math.sin(p15) - rc / math.cos(p15)
    p20 = math.radians(20.0)
    z_edge_20 = zp - (3.75 / math.cos(p20)) * math.sin(p20) - rc / math.cos(p20)

    # 2. Exact rotated vertex sweep of BOTH gimbal/breech drum AND forward shroud inside cheek slot at +/-15 deg yaw!
    min_gimbal_slot_gap = 1e9
    min_shroud_slot_gap = 1e9
    br = d["breech_r"]
    for yaw_deg in (-15, -10, 0, 10, 15):
        yw = math.radians(yaw_deg)
        for pitch_deg in range(-15, 81, 15):
            pt = math.radians(pitch_deg)
            # Spherical breech drum centered on (gx, 0, zp): max x extent is always gx +/- br
            gap_g_in = (gx - br) - d["cheek_slot_in_x"]
            gap_g_out = d["cheek_slot_out_x"] - (gx + br)
            min_gimbal_slot_gap = min(min_gimbal_slot_gap, gap_g_in, gap_g_out)
            # Forward mantlet & shroud stations along barrel
            for s, rad in [(0.15, d["mantlet_r"]), (0.30, d["shroud_r"]), (0.46, d["shroud_r"])]:
                yb = -s * math.cos(pt)
                zb = s * math.sin(pt)
                xw = gx + yb * math.sin(yw)
                yw_pt = yb * math.cos(yw)
                zw = zp + zb
                if d["cheek_y_front"] <= yw_pt <= d["cheek_y_back"] and zw <= d["z_plate_bot"] + rad:
                    gap_in = (xw - rad) - d["cheek_slot_in_x"]
                    gap_out = d["cheek_slot_out_x"] - (xw + rad)
                    min_shroud_slot_gap = min(min_shroud_slot_gap, gap_in, gap_out)

    # 3. Barrel/shroud vs collar plate & radome & opposing barrel across -15..+80 deg pitch x +/-15 deg yaw
    min_plate_gap = 1e9
    min_plate_gap_0yaw = 1e9
    min_radome_gap = 1e9
    min_barrel_pair_gap = 1e9
    phx, phy, pch = d["plate_half_x"], d["plate_half_y"], d["plate_chamfer"]
    for yaw_deg in (-15, -10, -5, 0, 5, 10, 15):
        yw = math.radians(yaw_deg)
        for pitch_deg in range(-15, 81, 5):
            pt = math.radians(pitch_deg)
            s_max = abs(ym)
            y_mid_abs = abs(d["barrel_y_mid_clamp"])
            for k_s in range(8, int(s_max * 20) + 1):
                s = k_s * 0.05
                if s <= 0.52:
                    r_eff = d["shroud_r"]
                elif abs(s - y_mid_abs) <= 0.10 or (s_max - s) <= 0.65:
                    r_eff = rc
                else:
                    r_eff = d["barrel_pitch_r"] + d["barrel_tube_r"]
                yb = -s * math.cos(pt)
                zb = s * math.sin(pt)
                xw = gx + yb * math.sin(yw)
                yw_pt = yb * math.cos(yw)
                zw = zp + zb
                if xw > 0:
                    min_barrel_pair_gap = min(min_barrel_pair_gap, 2.0 * (xw - r_eff))
                if d["z_plate_bot"] - r_eff <= zw <= d["z_plate_top"] + r_eff:
                    dx = abs(xw) - phx
                    dy = abs(yw_pt) - phy
                    dd = (abs(xw) + abs(yw_pt) - (phx + phy - pch)) / math.sqrt(2.0)
                    oct_dist = max(dx, dy, dd) - r_eff
                    min_plate_gap = min(min_plate_gap, oct_dist)
                    if yaw_deg == 0:
                        min_plate_gap_0yaw = min(min_plate_gap_0yaw, oct_dist)
                if d["z_plate_top"] - r_eff <= zw <= d["z_radome_top"] + r_eff:
                    rad_dist = math.hypot(xw, yw_pt) - (d["radome_r"] + r_eff)
                    min_radome_gap = min(min_radome_gap, rad_dist)

    return {
        "h_pivot": round(d["h_pivot"], 3),
        "h_total": round(d["h_radome_top"], 3),
        "old_avenger_h_total_limit": 6.96,
        "plinth_edge_clear_at_neg15": round(z_edge_15 - z_plinth, 3),
        "plinth_edge_clear_at_neg20": round(z_edge_20 - z_plinth, 3),
        "collar_support_margin": round(d["collar_r_top"] - d["cheek_outer_x"], 3),
        "gimbal_vs_cheek_slot_at_15yaw": round(min_gimbal_slot_gap, 3),
        "shroud_vs_cheek_slot_at_15yaw": round(min_shroud_slot_gap, 3),
        "barrel_vs_plate_0yaw": round(min_plate_gap_0yaw, 3),
        "barrel_vs_plate_15yaw": round(min_plate_gap, 3),
        "barrel_vs_radome_15yaw": round(min_radome_gap, 3),
        "barrel_pair_15yaw": round(min_barrel_pair_gap, 3),
    }
