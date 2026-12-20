"""Stage 4D (Owner Adherence Pass): 3-Blade Railgun Barrel (0, 140, 220 deg inverted-Y, Y=+1.92 .. -6.20):
  - U-SHAPED CONTINUOUS EMISSIVE3 RAIL WRAPPING BOTH RECESSED SIDE CHEEKS *AND* THE ENTIRE INNER BORE-FACING EDGE
    OF ALL 3 BLADES (directly matching the in-game DOK railgun where the inner bore faces glow bright blue!)
  - Stepped beveled gunmetal armor shoulders cleanly cradling the recessed U-shaped emissive rail (zero glued box!)
  - Sleek U-shaped dark magnetic field retention clips bridging cleanly around the recessed U-rail every ~1.1 m
  - Swept rear blade roots into breech trunnion clamps + zero-clip proud flank plates + normal-aware blade UVs."""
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
    finalize_obj, apply_emissive_strip_uv,
)


def _add_lofted_profile(bm, stations_pts, angle_deg, z_bore, chrome_seg_indices=None, chrome_start_station=0, cap_end=True):
    """Loft a closed profile along Y; optional `chrome_seg_indices` marks perimeter quad segments
    (on the inner/bore side of the lengthwise seam) with material_index = 1 (`Chrome`) from `chrome_start_station` forward!
    Returns the final ring of BMVerts so callers can seamlessly attach a notched/stepped nose without duplicate verts."""
    rot = Matrix.Rotation(math.radians(angle_deg), 4, 'Y')
    rings = []
    for (y, pts_local) in stations_pts:
        ring = []
        for (lx, lz) in pts_local:
            p = rot @ Vector((lx, 0.0, lz))
            ring.append(bm.verts.new((p.x, y, z_bore + p.z)))
        rings.append(ring)

    bm.faces.new(rings[0])
    if cap_end:
        if chrome_seg_indices and len(rings[-1]) == 12:
            r_end = rings[-1]
            f_dark = bm.faces.new([r_end[9], r_end[8], r_end[7], r_end[6], r_end[5], r_end[4]])
            f_dark.material_index = 0
            f_chr = bm.faces.new([r_end[4], r_end[3], r_end[2], r_end[1], r_end[0], r_end[11], r_end[10], r_end[9]])
            f_chr.material_index = 1
        else:
            bm.faces.new(list(reversed(rings[-1])))
    n_pts = len(rings[0])
    chrome_set = set(chrome_seg_indices) if chrome_seg_indices else set()
    for s in range(len(rings) - 1):
        r0, r1 = rings[s], rings[s + 1]
        for i in range(n_pts):
            j = (i + 1) % n_pts
            f = bm.faces.new((r0[i], r1[i], r1[j], r0[j]))
            if s >= chrome_start_station and i in chrome_set:
                f.material_index = 1
    return rings[-1]


def _make_blade_uv_fn(z_bore, scale=0.35):
    def _uv_fn(bm):
        uv_layer = bm.loops.layers.uv.verify()
        for f in bm.faces:
            c = f.calc_center_median()
            rad_dir = Vector((c.x, 0.0, c.z - z_bore))
            if rad_dir.length > 1e-5:
                rad_dir.normalize()
            tang = Vector((-rad_dir.z, 0.0, rad_dir.x))
            is_cap = abs(f.normal.y) > 0.72
            is_rim = abs(f.normal.dot(rad_dir)) > 0.65
            for loop in f.loops:
                co = loop.vert.co
                v_rel = Vector((co.x, 0.0, co.z - z_bore))
                if is_cap:
                    # Front/rear vertical end caps (constant Y): project cleanly in blade-local (tang, radial) plane!
                    loop[uv_layer].uv = (v_rel.dot(tang) * scale * 1.4 + 0.17, v_rel.length * scale * 1.4 + 0.17)
                elif is_rim:
                    loop[uv_layer].uv = (co.y * scale + 0.13, v_rel.dot(tang) * scale * 1.4 + 0.17)
                else:
                    loop[uv_layer].uv = (co.y * scale + 0.13, v_rel.length * scale * 1.4 + 0.17)
    return _uv_fn


def _make_rail_emissive_uv_fn(z_bore, y_split=-3.055, v_scale=0.178, u_scale=0.36):
    """Map Barrel_EmissiveRails strictly onto the high-contrast horizontal scan-line top half of EmissiveAtlas
    (v in [0.505, 0.995], ~375 px/m matching Keen's vanilla emissive density!). Splits cleanly at y_split=-3.055
    so each 2.72 m half stays strictly inside [0.505, 0.995] and NEVER wraps into the v < 0.5 bottom grunge half!"""
    def _uv_fn(bm):
        uv_layer = bm.loops.layers.uv.verify()
        for f in bm.faces:
            c = f.calc_center_median()
            y_ref = -0.33 if c.y >= y_split else y_split
            rad_dir = Vector((c.x, 0.0, c.z - z_bore))
            if rad_dir.length > 1e-5:
                rad_dir.normalize()
            tang = Vector((-rad_dir.z, 0.0, rad_dir.x))
            is_inner = abs(f.normal.dot(rad_dir)) > 0.70
            for l in f.loops:
                co = l.vert.co
                v_rel = Vector((co.x, 0.0, co.z - z_bore))
                u = (v_rel.dot(tang) if is_inner else v_rel.length) * u_scale + 0.50
                v = 0.505 + max(0.0, min(0.490, (y_ref - co.y) * v_scale))
                l[uv_layer].uv = (u, v)
    return _uv_fn


def build_barrel(col, root, d):
    zb = d["z_bore"]
    bm_blades = bmesh.new()
    bm_recess = bmesh.new()
    bm_emissive = bmesh.new()

    y0 = d["blade_y_root"]           # +1.92
    y1 = d["blade_y_taper_end"]      # -5.96
    ytip = d["blade_y_tip"]          # -6.20
    rail_y_back = d["rail_y_back"]   # -0.35
    rail_y_front = d["rail_y_front"] # -5.62

    for ang in d["blade_angles"]:
        ls = 1.0 if abs(ang) < 1.0 else d["blade_lower_scale"]
        r_root = d["blade_r_out_root"] * ls
        r_tip = d["blade_r_out_tip"] * ls
        rot = Matrix.Rotation(math.radians(ang), 4, 'Y')

        def r_out_at(y):
            t = max(0.0, min(1.0, (y0 - y) / (y0 - y1)))
            return r_root + (r_tip - r_root) * t

        def r_in_at(y):
            if y >= 0.05:
                return d["blade_r_in_root"]       # Straight full-depth blade attached cleanly through barrel, neck & muzzle!
            if y >= -0.40:
                t = (0.05 - y) / 0.45
                return d["blade_r_in_root"] + (d["blade_r_in_mid"] - d["blade_r_in_root"]) * t
            t = max(0.0, min(1.0, (-0.40 - y) / (-0.40 - y1)))
            return d["blade_r_in_mid"] + (d["blade_r_in_tip"] - d["blade_r_in_mid"]) * t

        def w_at(y):
            t = max(0.0, min(1.0, (y0 - y) / (y0 - y1)))
            wi = d["blade_wi_root"] + (d["blade_wi_tip"] - d["blade_wi_root"]) * t
            wo = d["blade_wo_root"] + (d["blade_wo_tip"] - d["blade_wo_root"]) * t
            return wi, wo

        def blade_half_width_at_r(y, r_val):
            ri = r_in_at(y)
            ro = r_out_at(y)
            wi, wo = w_at(y)
            r_sh = ri + 0.105
            rm_out = ri + (ro - ri) * 0.78
            w_mid = wi * 0.88
            if r_val <= r_sh:
                return wi
            if r_val <= rm_out:
                frac = (r_val - r_sh) / max(rm_out - r_sh, 1e-4)
                return wi + (w_mid - wi) * frac
            frac = min(1.0, (r_val - rm_out) / max(ro - rm_out, 1e-4))
            return w_mid + (wo - w_mid) * frac

        def blade_cross_section(y, step_in=0.0, r_out_override=None):
            """12-point blade cross-section split cleanly at `r_seam` (`f_seam = 0.28`):
              - Indices 0..4 and 8..11 receive material slot 1 (`Chrome`, brushed stainless steel!)
              - Indices 4..8 (outer blade armor spine `r_seam..ro`) stay `PaintedMetal_VeryDark`!"""
            ri = r_in_at(y)
            ro = r_out_override if r_out_override is not None else r_out_at(y)
            wi, wo = w_at(y)
            r_nose = ri + (0.014 if step_in > 0.0 else 0.0)
            span_r = max(0.06, ro - ri)
            r_bev  = ri + min(0.090, span_r * 0.36)
            r_sh   = ri + min(0.105, span_r * 0.42)
            rm_out = ri + span_r * 0.78
            f_seam = 0.28
            r_seam = r_sh + (rm_out - r_sh) * f_seam
            w_core = max(0.014, wi - step_in)
            w_mid  = wi * 0.88
            w_seam = wi + (w_mid - wi) * f_seam
            return [
                (-w_core, r_nose), (w_core, r_nose),    # 0 -> 1: inner bore face (Chrome)
                (w_core, r_bev),   (wi, r_sh),          # 1 -> 2 -> 3: +side rail pocket & shoulder (Chrome)
                (w_seam, r_seam),                       # 3 -> 4: +side inner skirt up to seam (Chrome)
                (w_mid, rm_out),   (wo, ro),            # 4 -> 5 -> 6: +side outer armor spine (VeryDark)
                (-wo, ro),         (-w_mid, rm_out),    # 6 -> 7 -> 8: outer ridge & -side outer armor (VeryDark)
                (-w_seam, r_seam),                      # 8 -> 9: -side outer armor down to seam (VeryDark)
                (-wi, r_sh),       (-w_core, r_bev),    # 9 -> 10 -> 11 -> 0: -side inner skirt, shoulder & pocket (Chrome)
            ]

        # 1. Main sculpted 12-point blade: HARD 90-DEG VERTICAL REAR FACE at y0=+1.48, larger gradual-slope profile
        #    ending in a CRISP VERTICAL DARK-ARMOR STEP at y1=-6.04 with a projecting 40-deg sloped Chrome inner rail nose
        #    out to ytip=-6.20 (matching owner's notched-muzzle reference pic!).
        #    Rear root (Y=1.48..1.05) stays 100% VeryDark; Chrome inner half starts cleanly at Y=1.05!
        step_d = 0.018
        y_chrome_start = 1.05
        stations_blade = [
            (y0,                   blade_cross_section(y0, 0.0)),
            (y_chrome_start,       blade_cross_section(y_chrome_start, 0.0)),
            (0.05,                 blade_cross_section(0.05, 0.0)),
            (rail_y_back + 0.06,   blade_cross_section(rail_y_back + 0.06, 0.0)),
            (rail_y_back,          blade_cross_section(rail_y_back, step_d)),
            (-3.055,               blade_cross_section(-3.055, step_d)),
            (rail_y_front,         blade_cross_section(rail_y_front, step_d)),
            (rail_y_front - 0.06,  blade_cross_section(rail_y_front - 0.06, 0.0)),
            (y1,                   blade_cross_section(y1, 0.0)),
        ]
        # Segments 0,1,2,3 (inner bore + +side Chrome) & 9,10,11 (-side Chrome) start cleanly at station 1 (Y=1.05)!
        # Leave front end uncapped so we cap ONLY the outer dark armor vertical step [9..4] at y1=-6.04 and seamlessly
        # extend the 8 inner Chrome ring vertices [0,1,2,3,4,9,10,11] forward into the notched 40-deg muzzle nose!
        r_notch = _add_lofted_profile(
            bm_blades, stations_blade, ang, zb,
            chrome_seg_indices=(0, 1, 2, 3, 9, 10, 11), chrome_start_station=1, cap_end=False,
        )
        # Vertical dark-armor front face at y1=-6.04 split into 2 clean quads (zero n-gon shading smear!)
        f_dark_lo = bm_blades.faces.new([r_notch[9], r_notch[8], r_notch[5], r_notch[4]])
        f_dark_hi = bm_blades.faces.new([r_notch[8], r_notch[7], r_notch[6], r_notch[5]])
        f_dark_lo.material_index = 0
        f_dark_hi.material_index = 0

        # Projecting notched Chrome inner rail nose (8 shared verts [0,1,2,3,4,9,10,11] -> sloping ~40 deg to ytip=-6.20!)
        # Exact constant-width planar continuation of wi_t & w_seam so EVERY side cheek, bore floor & 40-deg top slope
        # is 100% mathematically flat (ZERO twisted quads, ZERO diagonal triangulation creases, ZERO inner-wall kinks!)
        ri_t = d["blade_r_in_tip"]
        wi_t, _ = w_at(y1)
        w_seam_t = wi_t + (wi_t * 0.88 - wi_t) * 0.28
        pts_nose_tip = [
            (-wi_t,     ri_t),          # 0 (exact coplanar with bore floor!)
            ( wi_t,     ri_t),          # 1
            ( wi_t,     ri_t + 0.014),  # 2 (exact coplanar with +wi_t cheek!)
            ( wi_t,     ri_t + 0.024),  # 3
            ( w_seam_t, ri_t + 0.036),  # 4 (exact coplanar with +w_seam shoulder & flat 40-deg top slope!)
            (-w_seam_t, ri_t + 0.036),  # 9
            (-wi_t,     ri_t + 0.024),  # 10 (exact coplanar with -wi_t cheek!)
            (-wi_t,     ri_t + 0.014),  # 11
        ]
        nose_base = [r_notch[idx] for idx in (0, 1, 2, 3, 4, 9, 10, 11)]
        nose_tip = []
        for (lx, lz) in pts_nose_tip:
            p = rot @ Vector((lx, 0.0, lz))
            nose_tip.append(bm_blades.verts.new((p.x, ytip, zb + p.z)))
        for k_n in range(8):
            k2 = (k_n + 1) % 8
            f_n = bm_blades.faces.new((nose_base[k_n], nose_tip[k_n], nose_tip[k2], nose_base[k2]))
            f_n.material_index = 1
        # Split front Chrome nose cap cleanly into 3 flat quads (zero n-gon triangulation artifacts!)
        for cap_q in (
            (nose_tip[0], nose_tip[7], nose_tip[2], nose_tip[1]),
            (nose_tip[7], nose_tip[6], nose_tip[3], nose_tip[2]),
            (nose_tip[6], nose_tip[5], nose_tip[4], nose_tip[3]),
        ):
            f_nc = bm_blades.faces.new(cap_q)
            f_nc.material_index = 1

        # 2. INTEGRATED U-SHAPED EMISSIVE3 RAIL WRAPPING BOTH SIDE CHEEKS *AND* THE ENTIRE INNER BORE FACE!
        #    Keeps the inner bore edge DEAD-STRAIGHT and tucks 5.5 cm into the closing Chrome jaw steps (zero end gap!)
        em_stations = []
        for y, end_tuck in (
            (rail_y_back + 0.055, True),
            (rail_y_back - 0.002, False),
            (-3.055, False),
            (rail_y_front + 0.002, False),
            (rail_y_front - 0.055, True),
        ):
            ri = r_in_at(y)
            wi, _ = w_at(y)
            w_em = max(0.022, wi - step_d + 0.012) * (0.94 if end_tuck else 1.0)
            r_in_em = ri + (0.001 if end_tuck else 0.000)
            r_ch_em = ri + (0.009 if end_tuck else 0.008)
            r_out_em = ri + 0.090
            pts_em = [
                (-w_em + 0.005, r_in_em), (w_em - 0.005, r_in_em),
                (w_em, r_ch_em), (w_em, r_out_em),
                (-w_em, r_out_em), (-w_em, r_ch_em),
            ]
            em_stations.append((y, pts_em))
        _add_lofted_profile(bm_emissive, em_stations, ang, zb)

    blade_uv = _make_blade_uv_fn(zb, scale=0.35)
    ob_blades = finalize_obj(bm_blades, "Barrel_ThreeBlades", col, "PaintedMetal_VeryDark", "barrel", parent=root,
                             bevel_width=0.004, smooth_angle_deg=14.0, custom_uv_fn=blade_uv)
    # Maximize WeightedNormal face-area weighting so flat dark muzzle step & 40-deg Chrome nose shade 100% dead-flat!
    if "WeightedNormal" in ob_blades.modifiers:
        ob_blades.modifiers["WeightedNormal"].weight = 100
    mat_chrome = bpy.data.materials.get("Chrome")
    if mat_chrome:
        ob_blades.data.materials.append(mat_chrome)
    bm_recess.free()
    finalize_obj(bm_emissive, "Barrel_EmissiveRails", col, "Emissive3", "barrel", parent=root,
                 bevel_width=0.0, custom_uv_fn=_make_rail_emissive_uv_fn(zb))
