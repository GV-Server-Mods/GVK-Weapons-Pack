"""Build LOD1-3 on all 8 scenes, BS1-3 on Main, and Havok Convex Collision on Main for GVK_AvengerTurret."""
import math
import os
import re
import sys
import bpy
import bmesh
from mathutils import Matrix, Vector

BUILDERS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "builders")
if BUILDERS_DIR not in sys.path:
    sys.path.insert(0, BUILDERS_DIR)
import common as C

DEC_TECHS = {"DECAL", "DECAL_NOPREMULT", "DECAL_CUTOUT"}


def _ov(sc, active=None, selected=None):
    win = bpy.context.window or (bpy.context.window_manager.windows[0] if bpy.context.window_manager.windows else None)
    if win:
        win.scene = sc
    vl = sc.view_layers[0]
    kw = {"scene": sc, "view_layer": vl}
    if win:
        kw["window"] = win
    if active is not None:
        vl.objects.active = active
        kw["active_object"] = active
    if selected is not None:
        vl.update()
        for o in list(vl.objects):
            o.select_set(False, view_layer=vl)
        for o in selected:
            o.select_set(True, view_layer=vl)
        kw["selected_objects"] = list(selected)
    return bpy.context.temp_override(**kw)


def _find_col(sc, prefix):
    for c in bpy.data.collections:
        if c.seut.scene is sc and c.name.startswith(prefix):
            return c
    return None


def _clear_col(col):
    for ob in list(col.objects):
        me = ob.data if ob.type == 'MESH' else None
        bpy.data.objects.remove(ob, do_unlink=True)
        if me and me.users == 0:
            bpy.data.meshes.remove(me)


def _is_decal_obj(ob):
    if ob.type != 'MESH' or not ob.data.materials:
        return False
    return all(
        getattr(getattr(m, "seut", None), "technique", "") in DEC_TECHS
        for m in ob.data.materials if m
    )


def _strip_section_suffix(name):
    return re.sub(r"_section_\d+$", "", name)


def _decimate_copy(sc, src_ob, new_name, col, ratio, weld_dist=0.0):
    me = src_ob.data.copy()
    me.name = new_name
    ob = bpy.data.objects.new(new_name, me)
    ob.matrix_world = src_ob.matrix_world.copy()
    ob.visible_shadow = src_ob.visible_shadow
    col.objects.link(ob)

    if weld_dist > 0.0 and len(me.polygons) > 24:
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=weld_dist)
        bm.to_mesh(me)
        bm.free()

    if ratio < 0.99 and len(me.polygons) > 36:
        dec = ob.modifiers.new("Decimate", 'DECIMATE')
        dec.decimate_type = 'COLLAPSE'
        dec.ratio = ratio
        dec.use_collapse_triangulate = False
        with _ov(sc, active=ob, selected=[ob]):
            bpy.ops.object.modifier_apply(modifier=dec.name)
    return ob


def build_all_lods():
    """Generate clean LOD1 (30m), LOD2 (90m), LOD3 (220m) across all 8 scenes."""
    totals = {"Main": 0, "LOD1": 0, "LOD2": 0, "LOD3": 0}
    for sc in bpy.data.scenes:
        sid = sc.seut.subtypeId
        main_col = _find_col(sc, f"Main ({sid})")
        if not main_col:
            continue
        sc.seut.export_lod1Distance = 30
        sc.seut.export_lod2Distance = 90
        sc.seut.export_lod3Distance = 220

        main_meshes = [o for o in main_col.objects if o.type == 'MESH']
        main_root = next((o for o in main_meshes if o.parent is None), main_meshes[0])
        main_tris = sum(len(o.data.polygons) for o in main_meshes)
        totals["Main"] += main_tris

        # LOD configs: (level, ratio_heavy, weld, drop_small_decals, drop_all_decals, drop_tiny_bolts)
        lod_specs = [
            (1, 0.72, 0.000, False, False, False),
            (2, 0.42, 0.004, True,  False, True),
            (3, 0.22, 0.010, True,  True,  True),
        ]
        for lvl, ratio, weld, drop_small_dec, drop_all_dec, drop_bolts in lod_specs:
            lcol = _find_col(sc, f"LOD{lvl} ({sid})")
            if not lcol:
                continue
            lcol.hide_viewport = False
            _unhide_layer_col(sc.view_layers[0].layer_collection, lcol)
            sc.view_layers[0].update()
            _clear_col(lcol)

            # Determine which meshes to include in this LOD
            kept = []
            for o in main_meshes:
                if o is main_root:
                    kept.append(o)
                    continue
                is_dec = _is_decal_obj(o)
                if drop_all_dec and is_dec:
                    continue
                if drop_small_dec and is_dec and any(k in o.name for k in ("Atlas3", "Atlas2", "Durability", "KeypadFrame")):
                    continue
                if drop_bolts and any(k in o.name for k in ("Bolts", "Fittings", "SlewGear")):
                    continue
                kept.append(o)

            created = []
            root_lod = None
            for o in kept:
                base_n = _strip_section_suffix(o.name)
                new_n = f"{base_n}_LOD{lvl}"
                # Decals never decimated (keeps UV boxes intact!), small meshes (< 120 polys) kept light
                r_use = 1.0 if _is_decal_obj(o) else (ratio if len(o.data.polygons) > 120 else min(1.0, ratio + 0.25))
                w_use = 0.0 if _is_decal_obj(o) else weld
                ob_new = _decimate_copy(sc, o, new_n, lcol, r_use, weld_dist=w_use)
                if o is main_root:
                    root_lod = ob_new
                created.append(ob_new)

            for ob_new in created:
                if ob_new is not root_lod:
                    ob_new.parent = root_lod

            ltris = sum(len(o.data.polygons) for o in created)
            totals[f"LOD{lvl}"] += ltris
        print(f"LODs built for {sid}")
    print("LOD_POLY_TOTALS:", totals)


def _add_frame_box(bm, sx, sy, sz, center=(0, 0, 0), inset=0.08, thick=0.03):
    """Create a hollow framed construction box (block-scenes.md scaffold strips)."""
    bm_tmp = bmesh.new()
    C.add_box(bm_tmp, sx, sy, sz, center=center)
    bmesh.ops.recalc_face_normals(bm_tmp, faces=bm_tmp.faces)
    faces_orig = list(bm_tmp.faces)
    res = bmesh.ops.inset_individual(bm_tmp, faces=faces_orig, thickness=inset, depth=0.0, use_even_offset=True)
    bmesh.ops.delete(bm_tmp, geom=faces_orig, context='FACES')
    # Solidify cleanly by extruding along face normals
    ret = bmesh.ops.extrude_face_region(bm_tmp, geom=list(bm_tmp.faces))
    ext_verts = [g for g in ret["geom"] if isinstance(g, bmesh.types.BMVert)]
    for v in ext_verts:
        n = v.normal
        if n.length > 1e-4:
            v.co -= n.normalized() * thick
    bmesh.ops.recalc_face_normals(bm_tmp, faces=bm_tmp.faces)
    me_t = bpy.data.meshes.new("_tmp_fr")
    bm_tmp.to_mesh(me_t)
    bm_tmp.free()
    bm.from_mesh(me_t)
    bpy.data.meshes.remove(me_t)


def _finalize_bs(bm, name, col, mat_cons):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    C.sort_bm_faces(bm)
    C.apply_box_uv(bm, scale=0.40)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat_cons)
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    return ob


def build_build_stages(d):
    """Build custom whole-outline BS1 (33%), BS2 (67%), BS3 (100%) on Main scene in Construction material.
    Every stage covers the full 3x3x3 outline with turret/barrels at rest and continuous solid load path!
    """
    C.ensure_materials(["Construction"])
    mat_cons = bpy.data.materials["Construction"]
    sc_main = bpy.data.scenes["GVK_AvengerTurret"]

    z0 = C.Z_BOTTOM                # -3.75
    z1 = d["z_plinth_top"]         # -1.25
    zc = 0.5 * (z0 + z1)           # -2.50
    zt = d["z_turntable_top"]      # -1.09
    zp = d["z_pivot"]              # +0.30
    zg = d["gun_z"]                # +0.36: barrel axis
    z_pb = d["z_plate_bot"]        # +0.91
    z_pt = d["z_plate_top"]        # +1.07
    z_seam = d["z_radome_seam"]    # +2.39
    z_top = d["z_radome_top"]      # +3.03
    gx = d["gun_x"]                # 1.68
    y0 = d["barrel_y_start"]       # -0.96
    y1 = d["barrel_y_muzzle"]      # -4.18

    # ---------- BS1 (33% — Whole-outline structural scaffold + solid load path) ----------
    col_bs1 = _find_col(sc_main, "BS1 (GVK_AvengerTurret)")
    _clear_col(col_bs1)
    bm1 = bmesh.new()
    # Plinth: 3x3 grid scaffold bays + 4 solid corner columns + solid center conveyor core
    _add_frame_box(bm1, 7.44, 7.44, 2.46, center=(0, 0, zc), inset=0.22, thick=0.06)
    for sx in (-1, 1):
        for sy in (-1, 1):
            C.add_box(bm1, 0.34, 0.34, 2.46, center=(sx * 3.55, sy * 3.55, zc))
    # Solid center conveyor core + cross beams supporting turntable (zero floating!)
    C.add_box(bm1, 1.50, 1.50, 2.50, center=(0, 0, zc))
    C.add_box(bm1, 7.20, 0.28, 0.24, center=(0, 0, z1 - 0.14))
    C.add_box(bm1, 0.28, 7.20, 0.24, center=(0, 0, z1 - 0.14))
    # Turntable load ring + radial spokes
    C.add_frustum_z(bm1, 2.84, 2.84, z1 - 0.02, zt, segs=16)
    # Tower skeleton: 4 sloped corner pillars + horizontal tie beams + solid trunnion axle
    for sx in (-1, 1):
        for sy in (-1, 1):
            C.add_box(bm1, 0.20, 0.20, 2.04, center=(sx * 1.15, sy * 1.15, 0.5 * (zt + z_pb)),
                      rot=(sy * math.radians(12), -sx * math.radians(12), 0))
    C.add_cyl_axis(bm1, 0.20, 0.20, 2.0 * (gx + 0.35), center=(0, 0, zp), axis='X', segs=12)
    # Collar plate frame + radome vertical frame ribs + cap ring
    _add_frame_box(bm1, 2.36, 2.44, 0.16, center=(0, 0, 0.5 * (z_pb + z_pt)), inset=0.14, thick=0.04)
    for i in range(6):
        a = 2.0 * math.pi * i / 6.0
        C.add_box(bm1, 0.10, 0.10, (z_seam - z_pt), center=(1.02 * math.cos(a), 1.02 * math.sin(a), 0.5 * (z_pt + z_seam)))
    C.add_frustum_z(bm1, 1.06, 0.72, z_seam - 0.06, z_top, segs=12)
    # Gun pod frames & barrel spine rods
    for sx in (-1, 1):
        _add_frame_box(bm1, 0.70, 1.04, 0.84, center=(sx * gx, 0.02, zp), inset=0.10, thick=0.035)
        C.add_cyl_axis(bm1, 0.11, 0.09, abs(y1 - (-0.30)), center=(sx * gx, 0.5 * (y1 - 0.30), zg), axis='Y', segs=8)
        C.add_cyl_axis(bm1, 0.21, 0.21, 0.12, center=(sx * gx, y1 + 0.30, zg), axis='Y', segs=12)
    _finalize_bs(bm1, "BS1_Avenger", col_bs1, mat_cons)

    # ---------- BS2 (67% — Solid plinth/turntable, mechanisms & 6 barrels, framed radome) ----------
    col_bs2 = _find_col(sc_main, "BS2 (GVK_AvengerTurret)")
    _clear_col(col_bs2)
    bm2 = bmesh.new()
    # Plinth lower half solid + upper truss frame
    C.add_box(bm2, 7.46, 7.46, 1.40, center=(0, 0, z0 + 0.70))
    _add_frame_box(bm2, 7.46, 7.46, 1.10, center=(0, 0, z1 - 0.55), inset=0.18, thick=0.06)
    # Solid turntable + half-plated faceted lower tower
    C.add_frustum_z(bm2, d["turntable_r_out"], d["turntable_r_out"] - 0.46, z1 - 0.02, zt, segs=24)
    C.add_lofted_oct_z(bm2, [
        (1.66, 1.64, 0.56, zt),
        (1.56, 1.54, 0.52, zt + 0.42),
        (1.18, 1.28, 0.36, zp),
    ])
    # Framed upper tower + solid cross-trunnion + solid collar plate
    _add_frame_box(bm2, 2.00, 2.16, z_pb - zp, center=(0, 0, 0.5 * (zp + z_pb)), inset=0.14, thick=0.05)
    C.add_cyl_axis(bm2, 0.24, 0.24, 2.0 * (gx + 0.30), center=(0, 0, zp), axis='X', segs=16)
    C.add_chamfered_prism_z(bm2, 1.20, 1.24, 0.56, z_pb, z_pt)
    # Radome vertical scaffold + internal radar mast
    C.add_cyl_axis(bm2, 0.40, 0.32, (z_top - z_pt) - 0.15, center=(0, 0, 0.5 * (z_pt + z_top)), axis='Z', segs=12)
    for i in range(8):
        a = 2.0 * math.pi * i / 8.0
        C.add_box(bm2, 0.10, 0.10, (z_seam - z_pt), center=(1.03 * math.cos(a), 1.03 * math.sin(a), 0.5 * (z_pt + z_seam)))
    C.add_frustum_z(bm2, 1.08, 0.65, z_seam, z_top, segs=16)
    # Solid gun pod cores + all 6 individual barrels + clamps (v2 Sentinel dims)
    rp_b = d["barrel_pitch_r"]
    rb_b = d["barrel_tube_r"]
    rc_b = d["clamp_r"]
    for sx in (-1, 1):
        cx = sx * gx
        C.add_box(bm2, 0.82, 1.16, 0.92, center=(cx, 0.02, zp))
        C.add_cyl_axis(bm2, 0.36, 0.30, 0.56, center=(cx, -0.84, zg), axis='Y', segs=16)
        for k in range(6):
            ang = math.radians(90.0 + k * 60.0)
            C.add_cyl_axis(bm2, rb_b, rb_b, abs(y1 - y0),
                           center=(cx + rp_b * math.cos(ang), 0.5 * (y0 + y1), zg + rp_b * math.sin(ang)),
                           axis='Y', segs=8)
        for yc in (d["barrel_y_mid_clamp"], y1 + 0.25):
            C.add_cyl_axis(bm2, rc_b, rc_b, 0.16, center=(cx, yc, zg), axis='Y', segs=16)
    _finalize_bs(bm2, "BS2_Avenger", col_bs2, mat_cons)

    # ---------- BS3 (100% — Full unpainted construction silhouette with barrels at rest) ----------
    col_bs3 = _find_col(sc_main, "BS3 (GVK_AvengerTurret)")
    _clear_col(col_bs3)
    bm3 = bmesh.new()
    # Full solid plinth + squared coin + open-frame core + Sentinel 24 cm plate + Sentinel radome
    C.add_box(bm3, 7.48, 7.48, 2.48, center=(0, 0, zc))
    C.add_frustum_z(bm3, d["turntable_r_out"], d["turntable_r_out"] - 0.02, z1 - 0.02, d["z_coin_top"], segs=24)
    C.add_chamfered_prism_z(bm3, 1.56, 1.56, 0.74, d["z_coin_top"], zt)
    C.add_lofted_oct_z(bm3, [
        (1.24, 1.24, 0.36, zt),
        (1.14, 1.04, 0.30, zp + 0.20),
        (1.06, 0.96, 0.26, z_pb - 0.04),
    ])
    C.add_chamfered_prism_z(bm3, d["plate_half_x"], d["plate_half_y"], d["plate_chamfer"], z_pb, z_pt)
    C.add_frustum_z(bm3, 1.02, 1.00, z_pt, z_seam, segs=24)
    C.add_frustum_z(bm3, 1.00, 0.68, z_seam, z_top - 0.18, segs=24)
    C.add_frustum_z(bm3, 0.68, 0.16, z_top - 0.18, z_top, segs=16)
    C.add_cyl_axis(bm3, 0.34, 0.30, 2.0 * (gx - 0.25), center=(0, 0, zp), axis='X', segs=20)
    for sx in (-1, 1):
        cx = sx * gx
        C.add_box(bm3, 0.86, 1.20, 0.96, center=(cx, 0.02, zp))
        C.add_cyl_axis(bm3, 0.40, 0.305, 0.58, center=(cx, -0.86, zg), axis='Y', segs=20)
        for k in range(6):
            ang = math.radians(90.0 + k * 60.0)
            C.add_cyl_axis(bm3, rb_b, rb_b, abs(y1 - y0),
                           center=(cx + rp_b * math.cos(ang), 0.5 * (y0 + y1), zg + rp_b * math.sin(ang)),
                           axis='Y', segs=8)
        for yc in (d["barrel_y_mid_clamp"], y1 + 0.25):
            C.add_cyl_axis(bm3, rc_b, rc_b, 0.18, center=(cx, yc, zg), axis='Y', segs=18)
    _finalize_bs(bm3, "BS3_Avenger", col_bs3, mat_cons)
    print("BS1-3 BUILT:", len(bpy.data.objects["BS1_Avenger"].data.polygons),
          len(bpy.data.objects["BS2_Avenger"].data.polygons),
          len(bpy.data.objects["BS3_Avenger"].data.polygons))


def _unhide_layer_col(lc, target_col):
    if lc.collection is target_col:
        lc.exclude = False
        lc.hide_viewport = False
        return True
    for ch in lc.children:
        if _unhide_layer_col(ch, target_col):
            lc.exclude = False
            lc.hide_viewport = False
            return True
    return False


def build_collision(d):
    """Build 4 tight Havok convex collision shapes on Main scene (inside 3x3x3 bbox, with real UVs)."""
    sc_main = bpy.data.scenes["GVK_AvengerTurret"]
    col_hkt = _find_col(sc_main, "Collision - Main (GVK_AvengerTurret)")
    _clear_col(col_hkt)
    _unhide_layer_col(sc_main.view_layers[0].layer_collection, col_hkt)

    shapes = []

    # 1. Plinth box (7.48 x 7.48 x 2.48 m, z in [-3.74, -1.26])
    bm1 = bmesh.new()
    C.add_box(bm1, 7.48, 7.48, 2.48, center=(0.0, 0.0, -2.50))
    shapes.append(("Collision_Plinth", bm1, 'BOX'))

    # 2. Squared-up Sentinel azimuth coin prism (16-sided convex hull, R=2.85, z in [-1.26, -1.06])
    bm2 = bmesh.new()
    C.add_frustum_z(bm2, 2.85, 2.83, -1.26, d["z_coin_top"] + 0.01, segs=16)
    shapes.append(("Collision_Turntable", bm2, 'CONVEX_HULL'))

    # 3. Exo-frame + Sentinel octagonal plate convex hull (8-sided frustum, z in [-1.06, +1.16])
    bm3 = bmesh.new()
    C.add_lofted_oct_z(bm3, [
        (1.58, 1.58, 0.72, d["z_coin_top"] + 0.01),
        (1.16, 1.16, 0.48, d["z_plate_top"]),
    ])
    shapes.append(("Collision_Tower", bm3, 'CONVEX_HULL'))

    # 4. Tight Sentinel-style vertical cylinder + dome radome convex hull (16-sided, R=1.02, z in [+1.16, +3.15])
    bm4 = bmesh.new()
    z_pt = d["z_plate_top"]
    z_sm = d["z_radome_seam"]
    z_tp = d["z_radome_top"] - 0.01
    C.add_frustum_z(bm4, 1.02, 1.00, z_pt, z_sm, segs=16)
    C.add_frustum_z(bm4, 1.00, 0.65, z_sm, z_tp - 0.16, segs=16)
    C.add_frustum_z(bm4, 0.65, 0.15, z_tp - 0.16, z_tp, segs=16)
    bmesh.ops.convex_hull(bm4, input=bm4.verts)
    shapes.append(("Collision_Radome", bm4, 'CONVEX_HULL'))

    for name, bm, rb_shape in shapes:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        C.apply_box_uv(bm, scale=0.40)  # MANDATORY real UVs so MwmBuilder never throws E044!
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(name, me)
        col_hkt.objects.link(ob)
        ob.hide_viewport = False
        with _ov(sc_main, active=ob, selected=[ob]):
            bpy.ops.rigidbody.object_add(type='PASSIVE')
        ob.rigid_body.collision_shape = rb_shape
        # Check strictly inside 3x3x3 bounding box [-3.75, +3.75]
        vs = [v.co for v in me.vertices]
        mx = max(max(abs(v.x), abs(v.y), abs(v.z)) for v in vs)
        assert mx <= 3.751, f"{name} exceeds 3x3x3 bbox: {mx}"
    print("COLLISION_BUILT:", len(shapes), "convex shapes (all with UVs, inside 3x3x3 bbox)")


def run_all():
    d = C.get_dims()
    build_all_lods()
    build_build_stages(d)
    build_collision(d)
    sc_main = bpy.data.scenes["GVK_AvengerTurret"]
    win = bpy.context.window or (bpy.context.window_manager.windows[0] if bpy.context.window_manager.windows else None)
    if win:
        win.scene = sc_main
    bpy.ops.wm.save_as_mainfile(filepath=C.BLEND_PATH)
    print("LODS_BS_COLLISION_SAVED:", C.BLEND_PATH)


if __name__ == "__main__":
    run_all()
