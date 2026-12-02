"""Avenger PD turret upper builders: azimuth coin, radome plate, radome, elevation parts, barrels.

The azimuth body under the plate (X frames, bearings, drum, feed, chutes) is build_azimuth_body.py.
"""
import math
import bpy
import bmesh
from mathutils import Matrix, Vector
import common as C
import build_hybrid_plinth as P
import sentinel_kitbash as SK
import build_azimuth_body as AB
import build_decals as D

MATS_NEEDED = [
    "PaintedMetal_Colorable",
    "PaintedMetal_Darker",
    "PaintedMetalScratched_Darker",
    "PaintedMetal_VeryDark",
    "BlackMetal",
    "BlackMattePlastic",
    "Metal_Dull",
    "MetalMilitary",
    "Rubber",
    "PaintedMetal_Yellow",
    "Conveyor",
    "Terminal",
    "CockpitGlassOutside",
    "Emissive",
    "Decals",
    "Atlas1",
    "Atlas2",
    "Atlas3_Colorable",
    "Atlas3_Darker",
    "Atlas4_Colorable",
    "Atlas4_Darker",
    "PanelingColorable",
    "PanelingDarker",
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


def build_slew_race(col, d):
    """Fixed dark slew race and gear teeth in the plinth's ring trench, between the coin and the trench wall.
    64 sides on the trench's own vertex angles (plinth_trench.py), so the race runs parallel to the wall; at 48
    its facets crossed the wall's."""
    C.clear_collection_objects(col, prefix="Base_Slew")
    z_az = d["z_az_base"]            # -1.285
    r_out = d["turntable_r_out"]     # 2.74
    bm_sr = bmesh.new()
    C.add_frustum_z(bm_sr, r_out + 0.065, r_out + 0.035, z_az - 0.02, z_az + 0.045, segs=64)
    C.finalize_obj(bm_sr, "Base_SlewRace", col, "PaintedMetal_VeryDark", "Base")

    bm_gear = bmesh.new()
    for i in range(64):
        a = 2.0 * math.pi * i / 64.0
        rg = r_out + 0.015
        C.add_box(bm_gear, 0.032, 0.044, 0.028,
                  center=(rg * math.cos(a), rg * math.sin(a), z_az + 0.024), rot=(0.0, 0.0, a))
    C.finalize_obj(bm_gear, "Base_SlewGear", col, "Metal_Dull", "Base")


def build_coin_and_deck(col, d):
    """Fixed slew race and gear, Sentinel-style azimuth coin, clamp ring and recessed deck floor."""
    for pfx in ("Az_Turntable", "Az_Coin", "Az_Hub"):
        C.clear_collection_objects(col, prefix=pfx)

    z_az = d["z_az_base"]            # -1.285
    z_ct = d["z_coin_top"]           # -1.070
    r_out = d["turntable_r_out"]     # 2.74
    r_in = d["turntable_r_inner"]    # 2.56

    # 1. Fixed dark slew race + recessed gear teeth seated cleanly inside plinth ring trench
    build_slew_race(col, d)

    # 2. Squared-up Sentinel-style Azimuth Coin: straight wall, one small worn chamfer round the rims
    # (owner, 2026-11-29: the 2.6 cm top chamfer was too large).
    bm_coin = bmesh.new()
    C.add_frustum_z(bm_coin, r_out, r_out, z_az + 0.02, z_ct, segs=64)
    C.finalize_obj(
        bm_coin, "Az_Coin", col, "PaintedMetal_Darker", "AvengerAzimuth",
        bevel_width=0.01, scratched_mat="PaintedMetalScratched_Darker"
    )

    # Dark outer clamp ring seated flat on coin perimeter (bolts are crisp Keen decals!)
    bm_cr = bmesh.new()
    C.add_frustum_z(bm_cr, r_out - 0.04, r_out - 0.055, z_ct - 0.005, z_ct + 0.020, segs=64)
    C.finalize_obj(bm_cr, "Az_CoinClampRing", col, "PaintedMetal_VeryDark", "AvengerAzimuth", bevel_width=0.004)

    # Recessed dark service-deck floor inside the circular clamp ring (gives crisp depth contrast!)
    bm_dk = bmesh.new()
    C.add_frustum_z(bm_dk, r_in + 0.01, r_in + 0.01, z_ct - 0.005, z_ct + 0.014, segs=64)
    C.finalize_obj(bm_dk, "Az_CoinDeckFloor", col, "PaintedMetal_VeryDark", "AvengerAzimuth")


def build_radome_plate(col, d):
    """Octagonal radome plate (Sentinel 0.24 m thickness). Its prefix list also clears the retired v4 body."""
    for pfx in (
        "Az_Exo", "Az_Bearing", "Az_Optic", "Az_Ammo", "Az_Power", "Az_Equip",
        "Az_Plate", "Az_Sent", "Base_Sent", "Az_Tower", "Az_Radiator", "Az_Conduit", "Az_Trunnion", "Az_Truss"
    ):
        C.clear_collection_objects(col, prefix=pfx)

    z_pb = d["z_plate_bot"]
    z_pt = d["z_plate_top"]
    phx, phy, pch = d["plate_half_x"], d["plate_half_y"], d["plate_chamfer"]
    bm_pl = bmesh.new()
    C.add_lofted_oct_z(bm_pl, [
        (phx - 0.015, phy - 0.015, pch - 0.006, z_pb),
        (phx,         phy,         pch,         z_pb + 0.018),
        (phx,         phy,         pch,         z_pt - 0.016),
        (phx - 0.015, phy - 0.015, pch - 0.006, z_pt),
    ])
    C.finalize_obj(
        bm_pl, "Az_Plate", col, "PaintedMetal_Darker", "AvengerAzimuth",
        bevel_width=0.008, smooth_angle_deg=22.0, flat_chamfers=True
    )


RADOME_SEGS = 48


def radome_dome_rings(d):
    """(r, z) of the shell's rings from the wall top (the dome's foot) up; ring 0 sits on the wall, the apex is a fan
    above the last one. The radome seam decals (build_decals) are laid on these facets."""
    r_main, z_seam = d["radome_r"], d["z_radome_seam"]
    h_dome = d["z_radome_top"] - z_seam
    rings = [(r_main, z_seam + 0.018)]
    for k in range(1, 8):
        ang = (math.pi * 0.5) * (k / 8)
        rings.append((r_main * math.cos(ang), z_seam + 0.018 + (h_dome - 0.018) * math.sin(ang)))
    return rings


def build_sentinel_style_radome(col, d):
    """Points 7 & 10: Widened clean Sentinel-style straight vertical-wall radome
    (D = 2.32 m main cylinder, 2.37 m flared lower stepped skirt). The wall runs straight up to the dome: the crown
    seam is a decal, not a mesh groove (owner, 2026-11-30: "that big mesh seam around the crown can be converted")."""
    C.clear_collection_objects(col, prefix="Az_Radome")

    z_pt = d["z_plate_top"]         # +1.160
    z_top = d["z_radome_top"]       # +3.160
    r_main = d["radome_r"]          # 1.160
    r_sk = d["radome_skirt_r"]      # 1.185 (flared lower Sentinel skirt!)

    segs = RADOME_SEGS
    profile = [
        (r_sk,           z_pt),            # 0 base flush on widened Az_Plate top
        (r_sk,           z_pt + 0.165),    # 1 lower flared skirt band (Sentinel style)
        (r_main,         z_pt + 0.195),    # 2 crisp 30 mm bevel step inward to main cylinder
    ] + radome_dome_rings(d)               # 3 the wall's top, where the dome starts, then the dome rings

    bm = bmesh.new()
    rings = []
    for rk, zk in profile:
        ring = []
        for i in range(segs):
            a = 2.0 * math.pi * i / segs
            ring.append(bm.verts.new((rk * math.cos(a), rk * math.sin(a), zk)))
        rings.append(ring)

    bm.faces.new(list(reversed(rings[0])))
    for r_idx in range(len(rings) - 1):
        r0, r1 = rings[r_idx], rings[r_idx + 1]
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
    top_v = bm.verts.new((0.0, 0.0, z_top))
    for i in range(segs):
        j = (i + 1) % segs
        bm.faces.new((rings[-1][i], rings[-1][j], top_v))

    C.finalize_obj(
        bm, "Az_RadomeShell", col, "PaintedMetal_Colorable", "AvengerAzimuth",
        smooth_angle_deg=35.0,
        custom_uv_fn=lambda b: C.apply_cylindrical_uv(b, r_main, z_pt, scale=0.42),
    )


def _annulus(bm, outer, inner, cx, cz):
    """Triangulate the flat ring between two loops round (cx, cz) in the x-z plane (both star-shaped
    from the centre) by walking them together by angle."""
    ang = lambda v: math.atan2(v.co.z - cz, v.co.x - cx) % (2.0 * math.pi)
    a0 = ang(outer[0])
    rel = lambda v: (ang(v) - a0) % (2.0 * math.pi)
    outer = sorted(outer, key=rel)
    inner = sorted(inner, key=rel)
    ao = [rel(v) for v in outer] + [2.0 * math.pi]
    ai = [rel(v) for v in inner] + [2.0 * math.pi + rel(inner[0])]
    no, ni, i, j = len(outer), len(inner), 0, 0
    while i < no or j < ni:
        if j >= ni or (i < no and ao[i + 1] <= ai[j + 1]):
            bm.faces.new((outer[i % no], outer[(i + 1) % no], inner[j % ni]))
            i += 1
        else:
            bm.faces.new((outer[i % no], inner[(j + 1) % ni], inner[j % ni]))
            j += 1


def _flower(R, phase_deg, rho, hub, n=96):          # 144 until the 2026-12-01 triangle trim
    """Outline (x, z) of a hub circle joined with six lobes of radius rho round barrel axes at radius R."""
    out = []
    for i in range(n):
        t = 2.0 * math.pi * i / n
        r = hub
        for k in range(6):
            dl = t - math.radians(phase_deg + 60.0 * k)
            q = R * math.sin(dl)
            if abs(q) < rho and math.cos(dl) > 0.0:
                r = max(r, R * math.cos(dl) + math.sqrt(rho * rho - q * q))
        out.append((r * math.cos(t), r * math.sin(t)))
    return out


def _prism_y(bm, outline, cx, cz, y0, y1):
    """Star-shaped (x, z) outline round (cx, cz) extruded from y0 to y1, fan-capped from the centre."""
    rings = [[bm.verts.new((cx + x, y, cz + z)) for x, z in outline] for y in (y0, y1)]
    n = len(outline)
    for k in range(n):
        m = (k + 1) % n
        bm.faces.new((rings[0][k], rings[0][m], rings[1][m], rings[1][k]))
    for ring, y in zip(rings, (y0, y1)):
        c = bm.verts.new((cx, y, cz))
        for k in range(n):
            bm.faces.new((c, ring[k], ring[(k + 1) % n]))


def build_elev_center(col, d):
    """AvengerElevCenter: the cross-trunnion axle, through the bearing bosses into the gimbal collars.
    (ElC_Trunnion* is still cleared: the old inner collars sat where the tucked-in pods are now.)"""
    for pfx in ("ElC_Cross", "ElC_Trunnion"):
        C.clear_collection_objects(col, prefix=pfx)
    zp = d["z_pivot"]
    gx = d["gun_x"]

    bm_shaft = bmesh.new()
    C.add_cyl_axis(bm_shaft, 0.18, 0.18, 2.0 * (gx - 0.22), center=(0.0, 0.0, zp), axis='X', segs=24)
    C.finalize_obj(bm_shaft, "ElC_CrossTrunnion", col, "Metal_Dull", "AvengerElevCenter")


def build_gimbals_pods_and_sentinel_mantlets(col, d):
    """Octagonal gun pods and plain cone mantlets.
    The pods ride on the trunnion shaft (AvengerElevCenter) and only pitch; each mantlet cone and its
    barrels toe in and out on AvengerMantletL/R, about the pod's up axis through the well floor centre
    (owner, 2026-11-28). Outer pod armor keeps subtle high-traffic edge wear; interior details stay clean."""
    for pfx in ("ShAz_", "ElL_", "ElR_"):
        C.clear_collection_objects(col, prefix=pfx)

    zp, zg = d["z_pivot"], d["gun_z"]
    gx = d["gun_x"]
    x_in = d["pod_inner_x"]
    x_out = d["pod_outer_x"]
    yf = d["pod_y_front"]      # -0.58
    yb = d["pod_y_back"]       # +0.62
    hz = d["pod_half_z"]       # 0.49

    for side, sx in (("L", 1), ("R", -1)):
        cx = sx * gx

        # 1. Trunnion collar where the shaft enters the pod
        bm_g = bmesh.new()
        C.add_cyl_axis(bm_g, 0.25, 0.25, 0.11, center=(sx * (x_in + 0.015), 0.0, zp), axis='X', segs=24)
        C.finalize_obj(bm_g, f"El{side}_TrunnionCollar", col, "PaintedMetal_VeryDark", "AvengerElevCenter", bevel_width=0.005)

        # 2. Beefed-up Octagonal Gun Pod Housing (outer armor keeps subtle scratch wear!)
        bm_pod = bmesh.new()

        ch = 0.22
        pw_in = sx * x_in
        pw_out = sx * x_out
        x0, x1 = (pw_in, pw_out) if pw_in < pw_out else (pw_out, pw_in)
        # Small chamfers (owner, 2026-11-29: "some small chamfers around the gun pod bodies", then "SMALL chamfer,
        # not huge ugly ass multi-step chamfer"): one flat 45 deg face pod_rim_chamfer deep round each end, and the
        # long edges cut pod_edge_chamfer back along each face. The chamfers get no bevel of their own.
        er, el = d["pod_rim_chamfer"], d["pod_edge_chamfer"]
        sec = (C.chamfered_oct(x0, x1, zp - hz, zp + hz, ch, el) if el > 0.0
               else C.oct_xy_pts(0.5 * (x1 - x0), hz, ch, 0.5 * (x0 + x1), zp))
        rim, ns = C.inset_poly(sec, er), len(sec)
        vf = [bm_pod.verts.new((x, yf, z)) for x, z in rim]
        vb = [bm_pod.verts.new((x, yb, z)) for x, z in rim]
        sf = [bm_pod.verts.new((x, yf + er, z)) for x, z in sec]
        sb = [bm_pod.verts.new((x, yb - er, z)) for x, z in sec]
        bm_pod.faces.new(vb)
        # Mantlet well: a round recess in the front face the cone sits in, black metal at the back. The
        # front outline gets a vertex wherever a well vertex's ray from the axis meets it, so the faces
        # between them stay outside the rim (8 corners alone gave faces that cut across the hole).
        # The well is centred on the gun axis, zg, above the trunnion axis.
        rw, dw = d["mantlet_well"]
        nw = 48
        well = [[bm_pod.verts.new((cx + rw * math.cos(2.0 * math.pi * k / nw), y, zg + rw * math.sin(2.0 * math.pi * k / nw)))
                 for k in range(nw)] for y in (yf, yf + dw)]
        mids = [_octagon_ray_verts(bm_pod, rim[i], rim[(i + 1) % ns], cx, zg, yf, nw) for i in range(ns)]
        _annulus(bm_pod, vf + [v for run in mids for v in run], well[0], cx, zg)
        for k in range(nw):
            m = (k + 1) % nw
            bm_pod.faces.new((well[0][k], well[0][m], well[1][m], well[1][k]))
        bm_pod.faces.new(well[1])
        for i in range(ns):
            j = (i + 1) % ns
            bm_pod.faces.new([vf[i]] + mids[i] + [vf[j], sf[j], sf[i]])
            bm_pod.faces.new((sf[i], sf[j], sb[j], sb[i]))
            bm_pod.faces.new((sb[i], sb[j], vb[j], vb[i]))
        # The 9 mm bevel on the other hard edges only (bevel weight 1), none on the rim chamfers' edges.
        bmesh.ops.recalc_face_normals(bm_pod, faces=bm_pod.faces)
        bm_pod.normal_update()
        bwl = bm_pod.edges.layers.float.new("bevel_weight_edge")
        for ed in bm_pod.edges:
            if (len(ed.link_faces) == 2 and ed.calc_face_angle(0.0) > math.radians(32.0)
                    and not any(0.3 < abs(f.normal.y) < 0.9 for f in ed.link_faces)):
                ed[bwl] = 1.0

        # (Gone, owner 2026-11-29: the old Avenger's red-LED sensor housing on top, "out of place and boring
        # looking now", the rear scoop on the lower bezel, "it feels a bit cluttered", and the flat breech cover,
        # replaced by the barrel drive in build_pod_details.)

        ob_pod = C.finalize_obj(
            bm_pod, f"El{side}_GunPod", col, "PaintedMetal_Darker", "AvengerElevCenter",
            bevel_width=0.009, flat_chamfers=True
        )
        ob_pod.modifiers["Bevel"].limit_method = 'WEIGHT'
        ob_pod.data.materials.append(bpy.data.materials.get("BlackMetal"))
        for poly in ob_pod.data.polygons:
            if len(poly.vertices) == nw and abs(poly.center.y - (yf + dw)) < 1e-4:
                poly.material_index = 2

        # Feed slot plate: a raised arc on the pod's inner face, round the trunnion axis, filling the
        # lower inner chamfer behind it. The chute runs into its slot decal (build_decals).
        (r0, r1), (a0, a1) = d["feed_plate_r"], d["feed_slot_arc"]
        xf, xb = x_in - d["feed_plate_proud"], x_in + ch
        bm_f = bmesh.new()
        prof = [(xf, r0), (xb, r0), (xb, r1), (xf, r1)]
        n = int((a1 - a0 + 8.0) / 3.0)
        rings = []
        for k in range(n + 1):
            a = math.radians(a0 - 4.0 + (a1 - a0 + 8.0) * k / n)
            rings.append([bm_f.verts.new((sx * x, r * math.cos(a), zp + r * math.sin(a))) for x, r in prof])
        for ra, rb in zip(rings[:-1], rings[1:]):
            for i in range(4):
                j = (i + 1) % 4
                bm_f.faces.new((ra[i], ra[j], rb[j], rb[i]))
        bm_f.faces.new(rings[0])
        bm_f.faces.new(rings[-1][::-1])
        C.finalize_obj(bm_f, f"El{side}_FeedPlate", col, "PaintedMetal_VeryDark", "AvengerElevCenter",
                       bevel_width=0.006, flat_chamfers=True)

        # 3. Mantlet: a plain cone from the floor of the well to a bore in its face. The gatling rotor and the barrel mounts sit back in the bore (they spin with the
        #    barrels); its floor, just behind the rotor face, is black metal.
        rb, rf, y_mf = d["mantlet_cone"]
        y_mb = yf + dw + 0.005
        r_bore, y_floor = d["mantlet_bore"], d["barrel_rotor_face"] + 0.03
        bm_m = bmesh.new()
        _lathe_y(bm_m, [(rb, y_mb), (rf, y_mf), (r_bore, y_mf), (r_bore, y_floor)], cx, zg, cap_first=True, cap_last=True)
        ob_m = C.finalize_obj(bm_m, f"El{side}_Mantlet", col, "PaintedMetal_Darker", f"AvengerMantlet{side}",
                              bevel_width=0.012, flat_chamfers=True)
        ob_m.data.materials.append(bpy.data.materials.get("BlackMetal"))
        for poly in ob_m.data.polygons:
            if len(poly.vertices) > 8 and abs(poly.center.y - y_floor) < 1e-4:
                poly.material_index = len(ob_m.data.materials) - 1


def _octagon_ray_verts(bm, p0, p1, cx, cz, y, n):
    """Vertices on the outline edge p0 -> p1 (x, z; anticlockwise round (cx, cz)) where the rays from
    the centre at 360/n deg steps cross it, in order from p0."""
    a0 = math.atan2(p0[1] - cz, p0[0] - cx) % (2.0 * math.pi)
    span = (math.atan2(p1[1] - cz, p1[0] - cx) - a0) % (2.0 * math.pi)
    ex, ez = p1[0] - p0[0], p1[1] - p0[1]
    out = []
    for k in range(n):
        a = 2.0 * math.pi * k / n
        t = (a - a0) % (2.0 * math.pi)
        if 1e-6 < t < span - 1e-6:
            dx, dz = math.cos(a), math.sin(a)
            s = ((cx - p0[0]) * dz - (cz - p0[1]) * dx) / (ex * dz - ez * dx)
            out.append((t, bm.verts.new((p0[0] + s * ex, y, p0[1] + s * ez))))
    return [v for _, v in sorted(out, key=lambda e: e[0])]


def _lathe_y(bm, prof, cx, cz, segs=48, closed=False, cap_first=False, cap_last=False):
    """Revolve a profile of (radius, y) points round the y-parallel axis through (cx, *, cz)."""
    rings = [[bm.verts.new((cx + r * math.cos(2.0 * math.pi * k / segs), y, cz + r * math.sin(2.0 * math.pi * k / segs)))
              for k in range(segs)] for r, y in prof]
    pairs = list(zip(rings[:-1], rings[1:])) + ([(rings[-1], rings[0])] if closed else [])
    for ra, rb_ in pairs:
        for k in range(segs):
            m = (k + 1) % segs
            bm.faces.new((ra[k], ra[m], rb_[m], rb_[k]))
    if cap_first:
        bm.faces.new(rings[0])
    if cap_last:
        bm.faces.new(rings[-1])


def build_sentinel_barrels(col, d):
    """Exact 1:1-diameter kitbash of Sentinel's 6-barrel gatling cluster (notches, clamps, muzzle block,
    hollow flash hiders, recessed BlackMattePlastic bore floors, Atlas3_Darker flash-slot decals)."""
    C.clear_collection_objects(col, prefix="SpL_")
    C.clear_collection_objects(col, prefix="SpR_")

    zg = d["gun_z"]
    gx = d["gun_x"]
    dy_base = 0.20 + d["barrel_recess"]
    dy_extra = 0.75
    src_axis_z = -1.875

    barrel_src = [
        "Prev_Sp_Barrels",
        "Prev_Sp_FlashHiders",
        "Prev_Sp_BoreFloors",
        "Prev_Sp_DecalFlashSlots",
        "Prev_Sp_Clamps",
        "Prev_Sp_MuzzleBlock",
        "Prev_Sp_Rotor",
    ]
    for side, sx in (("L", 1), ("R", -1)):
        cx = sx * gx
        SK.append_sentinel_objects(
            barrel_src, col, f"Sp{side}", f"Barrels_{side}",
            transform_fn=lambda me, sn, c=cx: SK.extend_sentinel_barrels_mesh(
                me, sn, src_axis_z, c, zg, dy_base, dy_extra
            ),
        )
        _build_barrel_carrier(col, side, cx, zg, d["barrel_recess"])


# Sentinel barrel cluster as extended above (before the recess): six barrels r 0.052 on axes at r 0.155,
# 30 + 60k deg in the x-z plane, the rotor (r 0.272) ending at y -1.10, a thicker barrel band at y -1.56 .. -1.61.
# The whole cluster sits d["barrel_recess"] further back, in the mantlet's bore.
BARREL_R, BARREL_PHASE = 0.155, 30.0
CARRIER = dict(
    plate=(-1.098, -1.15, 0.085, 0.215),        # breech plate: y back, y front, lobe radius, hub radius
    collar=(-1.15, -1.24, 0.066, 0.02, 0.071),  # barrel collars: y back, y front, radius, lip length, lip radius
    bolt=(0.19, 0.026),                         # nuts on the breech plate between the barrels: radius, size
)


def _build_barrel_carrier(col, side, cx, zp, dy):
    """Breech plate on the rotor face and dark steel collars round the barrel roots, moved back by dy
    into the mantlet's bore. All on the spinning Barrels part."""
    k = CARRIER
    yb0, yb1 = k["plate"][0] + dy, k["plate"][1] + dy
    lobe, hub = k["plate"][2], k["plate"][3]
    yc0, yc1, rc, lip, rlip = k["collar"][0] + dy, k["collar"][1] + dy, k["collar"][2], k["collar"][3], k["collar"][4]
    bm_p, bm_s = bmesh.new(), bmesh.new()
    _prism_y(bm_p, _flower(BARREL_R, BARREL_PHASE, lobe, hub), cx, zp, yb0, yb1)
    for i in range(6):
        a = math.radians(BARREL_PHASE + 60.0 * i)
        bx, bz = cx + BARREL_R * math.cos(a), zp + BARREL_R * math.sin(a)
        C.add_cyl_axis(bm_s, rc, rc, yc0 - yc1 + 0.004, center=(bx, 0.5 * (yc0 + yc1) + 0.002, bz), axis='Y', segs=16)   # 20 until the 2026-12-01 trim
        C.add_cyl_axis(bm_s, rlip, rlip, lip, center=(bx, yc1 + 0.5 * lip, bz), axis='Y', segs=16)
    C.finalize_obj(bm_p, f"Sp{side}_Carrier", col, "PaintedMetal_VeryDark", f"Barrels_{side}",
                   bevel_width=0.006, flat_chamfers=True)
    C.finalize_obj(bm_s, f"Sp{side}_CarrierSteel", col, "BlackMetal", f"Barrels_{side}", bevel_width=0.004)
    bm_d = bmesh.new()
    uvl = bm_d.loops.layers.uv.verify()
    rbolt, sbolt = k["bolt"]
    for i in range(6):
        a = math.radians(BARREL_PHASE + 30.0 + 60.0 * i)
        D._add_flat_quad(bm_d, uvl, (cx + rbolt * math.cos(a), yb1 - 0.0015, zp + rbolt * math.sin(a)),
                         (1, 0, 0), (0, 0, 1), sbolt, sbolt, D.UV_DEC_BOLT_4, rot_deg=(41.0 * i) % 360.0)
    D._new_decal_obj(bm_d, f"Sp{side}_DecalCarrier", col, "Decals", f"Barrels_{side}")


def build_markers(col, d):
    C.clear_collection_objects(col, prefix="MKR_")
    zp, zg = d["z_pivot"], d["gun_z"]
    gx = d["gun_x"]
    ym = d["barrel_y_muzzle"]
    zm = zg - d["barrel_pitch_r"]            # the bottom barrel fires (owner, 2026-11-29)

    markers = [
        ("MKR_Pivot_Azimuth", (0.0, 0.0, d["z_plinth_top"])),
        ("MKR_Pivot_ElevCenter", (0.0, 0.0, zp)),
        ("MKR_Pivot_GunL", (gx, 0.0, zp)),
        ("MKR_Pivot_GunR", (-gx, 0.0, zp)),
        ("MKR_BarrelStart_L", (gx, d["barrel_y_start"], zg)),
        ("MKR_BarrelStart_R", (-gx, d["barrel_y_start"], zg)),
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
    build_coin_and_deck(main, d)
    build_radome_plate(main, d)
    AB.build_azimuth_body(main, d)
    build_sentinel_style_radome(main, d)
    build_elev_center(main, d)
    build_gimbals_pods_and_sentinel_mantlets(main, d)
    build_sentinel_barrels(main, d)
    build_markers(main, d)
    return sc, main, d


def check_clearances(d):
    zp = d["z_pivot"]
    z_plinth = d["z_plinth_top"]
    gx = d["gun_x"]
    ym = d["barrel_y_muzzle"]
    rc = d["clamp_r"]

    p15 = math.radians(15.0)
    z_edge_15 = zp - (3.75 / math.cos(p15)) * math.sin(p15) - rc / math.cos(p15)

    # Gimbal collar's inner face against the bearing race. The pods only pitch; the mantlets and
    # barrels toe in and out (owner, 2026-11-28).
    collar_vs_race = d["pod_inner_x"] - 0.04 - d["body_max_x"]

    # Barrel axis swept over pitch and toe-in: the cone and barrels yaw about the pod's up axis through
    # the well floor centre, then the pod pitches about the trunnion axis.
    min_plate_gap = 1e9
    min_plate_gap_0yaw = 1e9
    min_radome_gap = 1e9
    min_barrel_pair_gap = 1e9
    phx, phy, pch = d["plate_half_x"], d["plate_half_y"], d["plate_chamfer"]
    yp, toe = d["mantlet_pivot_y"], d["mantlet_toe_deg"]
    rb, rf, y_mf = d["mantlet_cone"]
    y_front = abs(d["pod_y_front"])
    y_mid_abs = abs(d["barrel_y_mid_clamp"])
    s_max = abs(ym) - abs(yp)
    for yaw_deg in (-toe, -0.5 * toe, 0.0, 0.5 * toe, toe):
        yw = math.radians(yaw_deg)
        for pitch_deg in range(-15, 81, 5):
            pt = math.radians(pitch_deg)
            for k_s in range(0, int(s_max * 20) + 1):
                s = k_s * 0.05
                sy = abs(yp) + s                     # distance along the barrel axis from the trunnion axis
                if sy < y_front:
                    continue                         # inside the pod's well
                if sy <= abs(y_mf):
                    r_eff = rb + (rf - rb) * (sy - y_front) / (abs(y_mf) - y_front)
                elif abs(sy - y_mid_abs) <= 0.09 or (abs(ym) - sy) <= 0.36:
                    r_eff = rc
                else:
                    r_eff = d["barrel_pitch_r"] + d["barrel_tube_r"]
                xl = gx - s * math.sin(yw)           # +yaw toes the +x gun in
                yl = yp - s * math.cos(yw)
                xw = xl
                dzg = d["gun_z"] - zp                 # the gun axis sits above the trunnion axis
                yw_pt = yl * math.cos(pt) + dzg * math.sin(pt)
                zw = zp - yl * math.sin(pt) + dzg * math.cos(pt)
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
        "collar_vs_race": round(collar_vs_race, 3),
        "barrel_vs_plate_0yaw": round(min_plate_gap_0yaw, 3),
        "barrel_vs_plate_toe": round(min_plate_gap, 3),
        "barrel_vs_radome_toe": round(min_radome_gap, 3),
        "barrel_pair_toe": round(min_barrel_pair_gap, 3),
    }
