"""Stages 10 & 11 Production Finalizer for GVK_ArtemisRailgun:
  - Starts from `ArtemisRailgun_v2_before_freeze.blend`: the Artemis with the Anubis's gun (hub GVK-Settings#883),
    assembled by the Anubis branch's `Source/AnubisTurret/tools/artemis_from_anubis.py`. Its gun parts come shaded and
    culled from the Anubis's builders, so no shading pass runs on them here.
  - Stage 10A: Applies any Main modifiers (NEVER touching vanilla `ConveyorPort_Bottom_section_1`),
    removes unparented empty warning (W005) by parenting all Main objects under `Pedestal_Base`, and cleans degenerate faces.
  - Stage 10B: Generates LOD1 (25 m), LOD2 (50 m), LOD3 (100 m) protecting Emissive/Emissive3, `_section_1` highlight
    meshes, and shell vertices under kept decals.
  - Stage 10C: Generates Keen-style `Construction` build stages BS1, BS2, BS3 (flat shading, offset box UVs, zero floating parts).
  - Stage 11: Builds 4 Havok collision shapes strictly inside 1x1x5 cell bounds (the scope
    clear of them), sets mirroring & final SEUT export paths.
  - Dummies: `muzzle_projectile_1` moves to the launch ring's centre inside the barrel (the owner, 2026-12-19: "make
    the projectile muzzle inside the barrel right at the round emissive part"); `scope`, WeaponCore's line-of-sight
    start, sits 3 cm past the barrel's tip, clear of the barrel's collision box. Both go on BS1 to BS3 too.
  - Saves `ArtemisRailgun_v2_final.blend`."""
import math
import os
import sys
import bpy
import bmesh
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
PROJ_DIR = os.path.dirname(THIS_DIR)
BUILDERS_DIR = os.path.join(PROJ_DIR, "builders")
if BUILDERS_DIR not in sys.path:
    sys.path.insert(0, BUILDERS_DIR)

from common import get_dims, z_from_h, link_vanilla_materials, MATERIALS_BLEND

SEUT_SCRIPTS = os.path.expandvars(r"%USERPROFILE%\.agents\skills\se-dev-blender\scripts")
if SEUT_SCRIPTS not in sys.path:
    sys.path.insert(0, SEUT_SCRIPTS)
import drop_degenerate  # noqa: E402

REF_DIR = r"C:\Users\blayl\source\reference\GVK_Weapons\artemis-railgun"
SRC_BLEND = os.path.join(REF_DIR, "ArtemisRailgun_v2_before_freeze.blend")
DST_BLEND = os.path.join(REF_DIR, "ArtemisRailgun_v2_final.blend")
RING = "Breech_LaunchRingEmissive"   # the muzzle sits at its centre
SCOPE_PAST = 0.03                   # the scope ahead of the barrel's tip
POD_PARTS = ("Receiver_SensorHoods", "Receiver_SensorHousing", "Receiver_SensorYoke")  # the Anubis's sensor pod
MOD_CONTENT_DIR = os.path.abspath(os.path.join(PROJ_DIR, "..", "..", "Content"))
EXPORT_DIR = os.path.join(MOD_CONTENT_DIR, "Models", "GVK_ArtemisRailgun")
os.makedirs(EXPORT_DIR, exist_ok=True)


def seut_col(sc, col_type, index=0, ref=None):
    for c in bpy.data.collections:
        cs = getattr(c, "seut", None)
        if cs and cs.scene is sc and cs.col_type == col_type and cs.type_index == index:
            if ref is None or cs.ref_col == ref:
                return c
    return None


def clear_col(col):
    if col is None:
        return
    for o in list(col.objects):
        me = o.data if o.type == "MESH" else None
        bpy.data.objects.remove(o, do_unlink=True)
        if me and me.users == 0:
            bpy.data.meshes.remove(me)


def box_uv_offset(bm, scale=0.40, origin=0.37):
    uv = bm.loops.layers.uv.get("UVMap") or bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for l in f.loops:
            co = l.vert.co
            if az >= ax and az >= ay:
                l[uv].uv = (co.x * scale + origin, co.y * scale + origin)
            elif ax >= ay and ax >= az:
                l[uv].uv = (co.y * scale + origin, co.z * scale + origin)
            else:
                l[uv].uv = (co.x * scale + origin, co.z * scale + origin)


def find_layer_col(lc, target_col):
    if lc.collection is target_col:
        return lc
    for ch in lc.children:
        res = find_layer_col(ch, target_col)
        if res is not None:
            return res
    return None


def unhide_collection_and_objects(vl, col):
    lc = find_layer_col(vl.layer_collection, col)
    if lc:
        lc.exclude = False
        lc.hide_viewport = False
    col.hide_viewport = False
    for o in col.objects:
        o.hide_viewport = False
        o.hide_set(False)


def apply_all_modifiers_on_main(sc, vl, main_col):
    """Apply Bevel + WeightedNormal on all Main meshes except vanilla kitbashed ConveyorPort_Bottom_section_1."""
    for o in list(main_col.objects):
        if o.type != "MESH" or o.name == "ConveyorPort_Bottom_section_1" or not o.modifiers:
            continue
        for s in list(vl.objects):
            s.select_set(False)
        o.select_set(True)
        vl.objects.active = o
        for m in list(o.modifiers):
            try:
                bpy.ops.object.modifier_apply(modifier=m.name)
            except Exception as exc:
                print(f"WARN apply {o.name}.{m.name}: {exc}")

    # Reparent all Main children directly under Pedestal_Base (eliminates W005 unparented-empty warning!)
    old_root = bpy.data.objects.get("GVK_ArtemisRailgun")
    new_root = bpy.data.objects.get("Pedestal_Base")
    if old_root and new_root and old_root.type == "EMPTY":
        # Detach new_root cleanly at world identity
        mw_nr = new_root.matrix_world.copy()
        new_root.parent = None
        new_root.matrix_world = mw_nr
        for ch in list(old_root.children):
            mw = ch.matrix_world.copy()
            ch.parent = new_root
            ch.matrix_world = mw
        bpy.data.objects.remove(old_root, do_unlink=True)

    # Ensure every other top-level object in Main (including empties) is parented under Pedestal_Base (0 W005)
    if new_root:
        for o in list(main_col.objects):
            if o is not new_root and o.parent is None:
                mw = o.matrix_world.copy()
                o.parent = new_root
                o.matrix_world = mw

    # Clean any tiny bevel degenerate triangles right in Main
    found = drop_degenerate.scan()
    for mname, (_, tiny, short, _) in found.items():
        if mname != "ConveyorPort_Bottom_section_1":
            drop_degenerate.fix(bpy.data.meshes[mname], tiny, short)

    print(f"Stage 10A Main ready: {len(main_col.objects)} objects, degenerate cleaned: {len(found)} meshes")


def pod_bounds():
    """World bounds (lo, hi) of the Anubis's sensor pod on the left drum half."""
    pts = [o.matrix_world @ v.co for n in POD_PARTS for o in (bpy.data.objects[n],) for v in o.data.vertices]
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    return lo, hi


def place_muzzle_and_scope(vl):
    """muzzle_projectile_1 to the launch ring's centre, facing as before; scope 3 cm past the barrel's tip."""
    vl.update()
    muzzle = bpy.data.objects["muzzle_projectile_1"]
    ring = bpy.data.objects[RING]
    pts = [ring.matrix_world @ v.co for v in ring.data.vertices]
    centre = Vector([(min(p[i] for p in pts) + max(p[i] for p in pts)) / 2 for i in range(3)])
    barrel = bpy.data.objects["Barrel_ThreeBlades"]
    tip = min((barrel.matrix_world @ v.co).y for v in barrel.data.vertices)
    old = muzzle.matrix_world.copy()
    scope = bpy.data.objects.new("scope", None)
    scope.empty_display_type, scope.empty_display_size = muzzle.empty_display_type, muzzle.empty_display_size
    for col in muzzle.users_collection:
        col.objects.link(scope)
    scope.parent = muzzle.parent
    scope.matrix_world = Matrix.LocRotScale(Vector((old.translation.x, tip - SCOPE_PAST, old.translation.z)),
                                            old.to_quaternion(), None)
    muzzle.matrix_world = Matrix.LocRotScale(centre, old.to_quaternion(), None)
    vl.update()
    print("Dummies: muzzle %s, scope %s" % (tuple(round(c, 3) for c in muzzle.matrix_world.translation),
                                          tuple(round(c, 3) for c in scope.matrix_world.translation)))


def build_lod_collection(sc, vl, main_col, lod_col, lod_name, shell_ratio, keep_decal_names, keep_sections, skip_names=None, keep_emissives=None, cap_capboxes=False):
    """Build one LOD collection from Main:
      - Keeps Emissive/Emissive3 objects intact (subset via keep_emissives)
      - Keeps `_section_1` highlight meshes as separate named child objects (for base-name LOD export!)
      - Protects kept decals and locks shell vertices within 1.5 cm of kept decals during DECIMATE.
      - Optional skip_names drops small/internal detail parts on far LODs (e.g. LOD3 at 100 m)."""
    clear_col(lod_col)
    unhide_collection_and_objects(vl, lod_col)

    skip_names = set(skip_names or ())
    EMISSIVE_NAMES = set(keep_emissives) if keep_emissives is not None else {
        "Barrel_EmissiveRails", "Breech_LaunchRingEmissive", "Receiver_SensorScanner",
    }
    ALL_EMISSIVE = {"Barrel_EmissiveRails", "Breech_LaunchRingEmissive", "Receiver_SensorScanner"}

    # Collect kept decal vertex positions so we lock underlying shell vertices during decimation
    decal_pts = []
    for o in main_col.objects:
        if o.type == "MESH" and (o.name in keep_decal_names or (o.name in keep_sections and o.get("is_decal"))):
            mw = o.matrix_world
            for v in o.data.vertices:
                decal_pts.append(mw @ v.co)

    # 1. Merge all non-section, non-emissive, non-decal opaque shell meshes into ONE shell mesh for clean decimation
    shell_mats = []
    mat_idx_map = {}
    bm_shell = bmesh.new()
    uv_shell = bm_shell.loops.layers.uv.new("UVMap")

    for o in sorted(main_col.objects, key=lambda x: x.name):
        if o.type != "MESH":
            continue
        if o.name in skip_names or o.name in keep_sections or o.name in ALL_EMISSIVE or o.get("is_decal"):
            continue
        me = o.data
        local_map = {}
        for i_m, m in enumerate(me.materials):
            if m is None:
                continue
            if m.name not in mat_idx_map:
                mat_idx_map[m.name] = len(shell_mats)
                shell_mats.append(m)
            local_map[i_m] = mat_idx_map[m.name]

        bm_tmp = bmesh.new()
        bm_tmp.from_mesh(me)
        bmesh.ops.transform(bm_tmp, matrix=o.matrix_world, verts=bm_tmp.verts)
        uv_src = bm_tmp.loops.layers.uv.active
        v_map = {}
        for v in bm_tmp.verts:
            v_map[v.index] = bm_shell.verts.new(v.co)
        for f in bm_tmp.faces:
            try:
                nf = bm_shell.faces.new([v_map[v.index] for v in f.verts])
            except ValueError:
                continue
            nf.material_index = local_map.get(f.material_index, 0)
            nf.smooth = f.smooth
            if uv_src is not None:
                for l_src, l_dst in zip(f.loops, nf.loops):
                    l_dst[uv_shell].uv = l_src[uv_src].uv
        bm_tmp.free()

    # Optional flat dark top plates covering the capacitor bays when Prongs_DrumsAndFins is omitted on far LOD3
    if cap_capboxes:
        dark_idx = mat_idx_map.get("PaintedMetal_VeryDark", 0)
        z_cap = z_from_h(1.665)
        for sx in (-1.0, 1.0):
            x0, x1 = (0.55, 1.24) if sx > 0 else (-1.24, -0.55)
            v0 = bm_shell.verts.new((x0, 3.55, z_cap))
            v1 = bm_shell.verts.new((x1, 3.55, z_cap))
            v2 = bm_shell.verts.new((x1, 6.02, z_cap))
            v3 = bm_shell.verts.new((x0, 6.02, z_cap))
            f = bm_shell.faces.new((v0, v1, v2, v3))
            f.material_index = dark_idx
            f.smooth = False
            for l in f.loops:
                l[uv_shell].uv = (l.vert.co.x * 0.4 + 0.37, l.vert.co.y * 0.4 + 0.37)

    me_shell = bpy.data.meshes.new(f"{lod_name}_Shell")
    bm_shell.to_mesh(me_shell)
    bm_shell.free()
    for m in shell_mats:
        me_shell.materials.append(m)

    ob_root = bpy.data.objects.new(f"{lod_name}_Shell", me_shell)
    lod_col.objects.link(ob_root)

    # Lock shell vertices near kept decals so decals never float or sink on decimated geometry!
    if decal_pts:
        # Spatial grid hash (5 cm cells) for ultra-fast O(N) proximity lock
        cell = 0.05
        grid_d = {}
        for p in decal_pts:
            k = (int(math.floor(p.x / cell)), int(math.floor(p.y / cell)), int(math.floor(p.z / cell)))
            grid_d.setdefault(k, []).append(p)

        free_verts = []
        r2_lock = 0.018 * 0.018
        for v in me_shell.vertices:
            co = v.co
            kx, ky, kz = int(math.floor(co.x / cell)), int(math.floor(co.y / cell)), int(math.floor(co.z / cell))
            locked = False
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    for dz in (-1, 0, 1):
                        pts_c = grid_d.get((kx + dx, ky + dy, kz + dz))
                        if not pts_c:
                            continue
                        for dp in pts_c:
                            if (co - dp).length_squared <= r2_lock:
                                locked = True
                                break
                        if locked:
                            break
                    if locked:
                        break
                if locked:
                    break
            if not locked:
                free_verts.append(v.index)

        vg = ob_root.vertex_groups.new(name="FreeDecimate")
        if free_verts:
            vg.add(free_verts, 1.0, 'REPLACE')
        dec_mod = ob_root.modifiers.new("Decimate", 'DECIMATE')
        dec_mod.decimate_type = 'COLLAPSE'
        dec_mod.ratio = shell_ratio
        dec_mod.use_collapse_triangulate = True
        dec_mod.delimit = {'MATERIAL', 'SEAM'}
        dec_mod.vertex_group = vg.name
        dec_mod.vertex_group_factor = 1000.0
    else:
        dec_mod = ob_root.modifiers.new("Decimate", 'DECIMATE')
        dec_mod.decimate_type = 'COLLAPSE'
        dec_mod.ratio = shell_ratio
        dec_mod.use_collapse_triangulate = True
        dec_mod.delimit = {'MATERIAL'}

    # Apply Decimate cleanly on active scene
    for s in list(vl.objects):
        s.select_set(False)
    ob_root.select_set(True)
    vl.objects.active = ob_root
    bpy.ops.object.modifier_apply(modifier=dec_mod.name)

    # Proper se-dev-seut shading pass on decimated LOD shell: smooth by 30 deg + WeightedNormal(FACE_AREA, 100, keep_sharp)
    me_s = ob_root.data
    me_s.polygons.foreach_set("use_smooth", [True] * len(me_s.polygons))
    me_s.set_sharp_from_angle(angle=math.radians(30.0))
    wn_mod = ob_root.modifiers.new("WeightedNormal", 'WEIGHTED_NORMAL')
    wn_mod.mode = 'FACE_AREA'
    wn_mod.weight = 100
    wn_mod.keep_sharp = True
    bpy.ops.object.modifier_apply(modifier=wn_mod.name)

    # 2. Copy kept Emissive objects, `_section_1` highlight meshes, and kept Decal objects as children of ob_root
    for o in sorted(main_col.objects, key=lambda x: x.name):
        if o.type != "MESH":
            continue
        is_sec = o.name in keep_sections
        is_em = o.name in EMISSIVE_NAMES
        is_dec = o.name in keep_decal_names
        if not (is_sec or is_em or is_dec):
            continue
        me_cp = o.data.copy()
        if is_sec:
            # Keep `_section_1.001` naming pattern so Stage 12 export_lod_with_base_names swaps cleanly to base name!
            ob_cp = bpy.data.objects.new(o.name, me_cp)
        else:
            ob_cp = bpy.data.objects.new(f"{lod_name}_{o.name}", me_cp)
        ob_cp.matrix_world = o.matrix_world.copy()
        ob_cp.parent = ob_root
        ob_cp.matrix_parent_inverse = ob_root.matrix_world.inverted()
        if o.get("is_decal"):
            ob_cp["is_decal"] = True
        lod_col.objects.link(ob_cp)

    # Report triangle & material counts
    total_tris = 0
    mats_present = set()
    for o in lod_col.objects:
        if o.type == "MESH":
            o.data.calc_loop_triangles()
            total_tris += len(o.data.loop_triangles)
            for m in o.data.materials:
                if m:
                    mats_present.add(m.name)
    print(f"  {lod_name}: {len(lod_col.objects)} objs, {total_tris:,} tris, {len(mats_present)} materials")


def build_lod3_silhouette(sc, vl, main_col, lod_col, d):
    """Build an ultra-lean, watertight, hand-crafted LOD3 (100 m) silhouette (~700 tris, 5 materials, ZERO holes/decimation artifacts)."""
    clear_col(lod_col)
    unhide_collection_and_objects(vl, lod_col)
    ym = d["y_mount"]
    zb = d["z_bore"]

    mat_names = ["PaintedMetal_Colorable", "PaintedMetal_VeryDark", "BareMetal", "BlackMetal", "Emissive3"]
    link_vanilla_materials(mat_names)
    mats = [bpy.data.materials[n] for n in mat_names if bpy.data.materials.get(n)]
    mi = {m.name: idx for idx, m in enumerate(mats)}

    bm = bmesh.new()

    def _tag(faces, mname, smooth=False):
        idx = mi.get(mname, 0)
        for f in faces:
            f.material_index = idx
            f.smooth = smooth

    def _box(sx, sy, sz, center, mname, rot=(0.0, 0.0, 0.0)):
        prev = set(bm.faces)
        _add_bs_box(bm, sx, sy, sz, center, rot)
        _tag([f for f in bm.faces if f not in prev], mname, smooth=False)

    def _cyl_z(r1, r2, depth, center, segs, mname):
        prev = set(bm.faces)
        _add_bs_cyl_z(bm, r1, r2, depth, center, segs=segs)
        _tag([f for f in bm.faces if f not in prev], mname, smooth=True)

    def _cyl_y(r1, r2, depth, center, segs, mname):
        prev = set(bm.faces)
        _add_bs_cyl_y(bm, r1, r2, depth, center, segs=segs)
        _tag([f for f in bm.faces if f not in prev], mname, smooth=True)

    # 1. Circular pedestal base & turntable (PaintedMetal_VeryDark)
    _cyl_z(1.246, 1.246, 0.08, (0.0, ym, z_from_h(0.04)), 20, "PaintedMetal_VeryDark")
    _cyl_z(1.00, 0.96, 0.16, (0.0, ym, z_from_h(0.16)), 16, "PaintedMetal_VeryDark")
    _box(1.08, 1.80, 0.45, (0.0, ym, z_from_h(0.45)), "PaintedMetal_VeryDark")

    # 2. Twin curved circular white receiver drums with top chamfer (PaintedMetal_Colorable — ZERO holes!)
    for sx in (-1.0, 1.0):
        prev = set(bm.faces)
        _add_solid_arc_drum(bm, sx, ym, r_out=1.246, h_bot=0.19, h_top=1.68, segs=12, x_in=0.54)
        # Top chamfered crown (h=1.68..1.80, r=1.246 -> 1.12)
        ang_lim_b = math.acos(0.54 / 1.246)
        ang_lim_t = math.acos(0.54 / 1.12)
        z0, z1 = z_from_h(1.68), z_from_h(1.80)
        segs = 12
        bv, tv = [], []
        for i in range(segs + 1):
            t = i / segs
            ab = ang_lim_b - 2.0 * ang_lim_b * t
            at = ang_lim_t - 2.0 * ang_lim_t * t
            bv.append(bm.verts.new((sx * 1.246 * math.cos(ab), ym - 1.246 * math.sin(ab), z0)))
            tv.append(bm.verts.new((sx * 1.120 * math.cos(at), ym - 1.120 * math.sin(at), z1)))
        for i in range(segs):
            bm.faces.new((bv[i], bv[i + 1], tv[i + 1], tv[i]))
        bm.faces.new((bv[-1], bv[0], tv[0], tv[-1]))
        bm.faces.new(tv)
        _tag([f for f in bm.faces if f not in prev], "PaintedMetal_Colorable", smooth=True)

    # 3. The Anubis's sensor pod on the left drum half, as one box (PaintedMetal_Colorable)
    lo, hi = pod_bounds()
    _box(*(hi - lo), (lo + hi) / 2, "PaintedMetal_Colorable")

    # 4. Twin rear capacitor boxes + rear bumpers + angled cheek fairings (PaintedMetal_VeryDark, flat top — no round drums!)
    for sx in (-1.0, 1.0):
        _box(0.706, 3.746, 0.85, (sx * 0.893, 4.373, zb), "PaintedMetal_VeryDark")
        _box(0.74, 0.22, 0.90, (sx * 0.89, 6.13, zb), "PaintedMetal_VeryDark")
        _box(0.18, 0.98, 0.74, (sx * 1.26, 3.30, zb), "PaintedMetal_VeryDark", rot=(0.0, 0.0, sx * math.radians(-10.0)))

    # 5. Coaxial breech: rear dark cap, white dorsal core, dark yoke, white sabot muzzle + black bore plug
    _cyl_y(0.45, 0.45, 0.90, (0.0, 4.68, zb), 12, "PaintedMetal_VeryDark")
    _cyl_y(0.45, 0.45, 1.85, (0.0, 3.32, zb), 12, "PaintedMetal_Colorable")
    _cyl_y(0.35, 0.35, 1.20, (0.0, 1.80, zb), 12, "PaintedMetal_VeryDark")
    _cyl_y(0.275, 0.275, 1.05, (0.0, 0.68, zb), 12, "PaintedMetal_Colorable")
    _cyl_y(0.19, 0.19, 0.08, (0.0, 0.13, zb), 10, "BlackMetal")

    # 6. Three solid tapered rail blades (PaintedMetal_VeryDark) + thin Emissive3 inner strips
    for ang in d["blade_angles"]:
        prev = set(bm.faces)
        _add_blade_spar(bm, d, ang, solid=True)
        _tag([f for f in bm.faces if f not in prev], "PaintedMetal_VeryDark", smooth=False)

        # Emissive3 rail strip on inner bore edge (keeps glowing blue rails visible at 100+ m!)
        rot = Matrix.Rotation(math.radians(ang), 4, 'Y')
        y0, y1 = d["rail_y_back"], d["rail_y_front"]
        p_mid = rot @ Vector((0.0, 0.0, 0.145))
        prev_e = set(bm.faces)
        m_rail = Matrix.Translation((p_mid.x, 0.5 * (y0 + y1), zb + p_mid.z)) @ rot @ Matrix.Diagonal((0.055, abs(y1 - y0), 0.040, 1.0))
        bmesh.ops.create_cube(bm, size=1.0, matrix=m_rail)
        _tag([f for f in bm.faces if f not in prev_e], "Emissive3", smooth=False)

    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    box_uv_offset(bm, scale=0.40, origin=0.37)

    me = bpy.data.meshes.new("LOD3_Silhouette")
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)

    ob = bpy.data.objects.new("LOD3_Silhouette", me)
    lod_col.objects.link(ob)

    # Proper se-dev-seut shading pass on LOD3: smooth under 35 deg (keeps 12-seg drum & breech round) + WeightedNormal(FACE_AREA, 100, keep_sharp)
    for s in list(vl.objects):
        s.select_set(False)
    ob.select_set(True)
    vl.objects.active = ob
    me.set_sharp_from_angle(angle=math.radians(35.0))
    wn_mod = ob.modifiers.new("WeightedNormal", 'WEIGHTED_NORMAL')
    wn_mod.mode = 'FACE_AREA'
    wn_mod.weight = 100
    wn_mod.keep_sharp = True
    bpy.ops.object.modifier_apply(modifier=wn_mod.name)

    ob.data.calc_loop_triangles()
    print(f"  LOD3: 1 obj, {len(ob.data.loop_triangles):,} tris, {len(mats)} materials")


def _add_bs_box(bm, sx, sy, sz, center, rot=(0.0, 0.0, 0.0)):
    m = (
        Matrix.Translation(center)
        @ Matrix.Rotation(rot[2], 4, 'Z')
        @ Matrix.Rotation(rot[1], 4, 'Y')
        @ Matrix.Rotation(rot[0], 4, 'X')
        @ Matrix.Diagonal((sx, sy, sz, 1.0))
    )
    bmesh.ops.create_cube(bm, size=1.0, matrix=m)


def _add_bs_cyl_z(bm, r1, r2, depth, center, segs=16):
    m = Matrix.Translation(center)
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=depth, matrix=m)


def _add_bs_cyl_y(bm, r1, r2, depth, center, segs=16):
    m = Matrix.Translation(center) @ Matrix.Rotation(math.radians(90.0), 4, 'X')
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=depth, matrix=m)


def _add_framed_box(bm, sx, sy, sz, center, bar=0.065):
    """Build a crisp, watertight 12-bar welded open steel frame cage (ZERO inset spikes, ZERO floating corners!)."""
    cx, cy, cz = center
    hx, hy, hz = 0.5 * sx, 0.5 * sy, 0.5 * sz
    hb = 0.5 * bar
    # 4 vertical posts (full height)
    for ex in (-1.0, 1.0):
        for ey in (-1.0, 1.0):
            _add_bs_box(bm, bar, bar, sz, (cx + ex * (hx - hb), cy + ey * (hy - hb), cz))
    # 4 lengthwise Y rails (top/bottom, left/right)
    for ex in (-1.0, 1.0):
        for ez in (-1.0, 1.0):
            _add_bs_box(bm, bar, sy, bar, (cx + ex * (hx - hb), cy, cz + ez * (hz - hb)))
    # 4 crosswise X rails (top/bottom, front/rear)
    for ey in (-1.0, 1.0):
        for ez in (-1.0, 1.0):
            _add_bs_box(bm, sx, bar, bar, (cx, cy + ey * (hy - hb), cz + ez * (hz - hb)))


def _add_framed_arc_drum(bm, sx, ym, r_out, h_bot, h_top, segs=8, bar=0.070):
    """Build an open structural steel rib cage matching the circular receiver drum (connected top/bottom rings + posts)."""
    ang_lim = math.acos(0.54 / r_out)
    z0, z1 = z_from_h(h_bot), z_from_h(h_top)
    zm = 0.5 * (z0 + z1)
    h_span = z1 - z0
    pts = []
    for i in range(segs + 1):
        a = ang_lim - 2.0 * ang_lim * (i / segs)
        pts.append(Vector((sx * r_out * math.cos(a), ym - r_out * math.sin(a), 0.0)))
    # Vertical rib posts along arc + inner canyon corners
    for i in (0, 2, 4, 6, segs):
        p = pts[i]
        _add_bs_box(bm, bar, bar, h_span, (p.x, p.y, zm))
    # Top, mid, and bottom curved chord beams
    for z_ring in (z0 + 0.5 * bar, zm, z1 - 0.5 * bar):
        for i in range(segs):
            pa, pb = pts[i], pts[i + 1]
            dv = pb - pa
            L = dv.length
            ang_z = math.atan2(dv.y, dv.x)
            _add_bs_box(bm, L + 0.02, bar, bar, (0.5 * (pa.x + pb.x), 0.5 * (pa.y + pb.y), z_ring), rot=(0.0, 0.0, ang_z))
    # Radial structural cross-ties connecting drum frame back to inner canyon beam (|X|=0.54 -> zero floating!)
    for z_tie in (z0 + 0.5 * bar, z1 - 0.5 * bar):
        for i in (0, segs // 2, segs):
            p = pts[i]
            x0, x1 = sx * 0.54, p.x
            _add_bs_box(bm, abs(x1 - x0) + 0.02, bar, bar, (0.5 * (x0 + x1), p.y, z_tie))


def _add_solid_arc_drum(bm, sx, ym, r_out, h_bot, h_top, segs=10, x_in=0.54):
    """Build a watertight curved circular-drum half-shell matching the receiver drum silhouette (zero square corners!)."""
    ang_lim = math.acos(x_in / r_out)
    z0, z1 = z_from_h(h_bot), z_from_h(h_top)
    bot_v = []
    top_v = []
    for i in range(segs + 1):
        a = ang_lim - 2.0 * ang_lim * (i / segs)
        px = sx * r_out * math.cos(a)
        py = ym - r_out * math.sin(a)
        bot_v.append(bm.verts.new((px, py, z0)))
        top_v.append(bm.verts.new((px, py, z1)))
    # Close straight inner canyon wall at x = sx * x_in (reverse order so polygon is convex & outward)
    n = len(bot_v)
    for i in range(n - 1):
        bm.faces.new((bot_v[i], bot_v[i + 1], top_v[i + 1], top_v[i]))
    # Inner straight canyon face closing front corner to rear corner
    bm.faces.new((bot_v[-1], bot_v[0], top_v[0], top_v[-1]))
    # Top and bottom flat caps
    bm.faces.new(top_v)
    bm.faces.new(list(reversed(bot_v)))


def _add_blade_spar(bm, d, ang_deg, solid=False):
    """Build either a skeletal truss spar (BS1/BS2) or full solid tapered blade (BS3) along 0/120/240 deg."""
    zb = d["z_bore"]
    rot = Matrix.Rotation(math.radians(ang_deg), 4, 'Y')
    y0, y1 = d["blade_y_root"], d["blade_y_tip"]
    r_in0, r_in1 = 0.165, 0.115
    r_out0, r_out1 = d["blade_r_out_root"], d["blade_r_out_tip"]
    if solid:
        # Clean 6-point solid tapered blade prism
        w0, w1 = d["blade_wi_root"], d["blade_wi_tip"]
        wo0, wo1 = d["blade_wo_root"], d["blade_wo_tip"]
        rings = []
        for yy, ri, ro, wi, wo in ((y0, r_in0, r_out0, w0, wo0), (y1, r_in1, r_out1, w1, wo1)):
            pts = [(-wi, ri), (wi, ri), (wo, ro), (-wo, ro)]
            rings.append([bm.verts.new(Vector((p.x, yy, zb + p.z))) for (lx, lz) in pts for p in [rot @ Vector((lx, 0.0, lz))]])
        bm.faces.new(rings[0])
        bm.faces.new(list(reversed(rings[1])))
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new((rings[0][i], rings[1][i], rings[1][j], rings[0][j]))
    else:
        # Two longitudinal structural rails (inner & outer chord) bridged by 6 radial web struts!
        w_bar = 0.055
        for (ra, rb) in ((r_in0 + 0.03, r_in1 + 0.03), (r_out0 - 0.03, r_out1 - 0.03)):
            pa = rot @ Vector((0.0, 0.0, ra))
            pb = rot @ Vector((0.0, 0.0, rb))
            v0 = Vector((pa.x, y0, zb + pa.z))
            v1 = Vector((pb.x, y1, zb + pb.z))
            dv = v1 - v0
            L = dv.length
            z_ax = dv / L
            up = Vector((0, 0, 1)) if abs(z_ax.z) < 0.95 else Vector((1, 0, 0))
            x_ax = up.cross(z_ax).normalized()
            y_ax = z_ax.cross(x_ax).normalized()
            m_rot = Matrix((
                (x_ax.x, y_ax.x, z_ax.x, 0.0),
                (x_ax.y, y_ax.y, z_ax.y, 0.0),
                (x_ax.z, y_ax.z, z_ax.z, 0.0),
                (0.0,    0.0,    0.0,    1.0),
            ))
            bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation(0.5 * (v0 + v1)) @ m_rot @ Matrix.Diagonal((w_bar, w_bar, L, 1.0)))
        for k in range(6):
            t = k / 5.0
            yy = y0 + (y1 - y0) * t
            ra = r_in0 + (r_in1 - r_in0) * t
            rb = r_out0 + (r_out1 - r_out0) * t
            p_mid = rot @ Vector((0.0, 0.0, 0.5 * (ra + rb)))
            m_web = Matrix.Translation((p_mid.x, yy, zb + p_mid.z)) @ rot @ Matrix.Diagonal((0.050, 0.060, rb - ra, 1.0))
            bmesh.ops.create_cube(bm, size=1.0, matrix=m_web)


def build_construction_stages(sc, vl, d):
    """Build Keen-style Construction stages BS1, BS2, BS3 (and BS1_LOD1) — single Construction material, flat shading,
    offset box UVs (0.37, 0.37), continuous structural load path down to Cell 3 base plate (ZERO floating parts!)."""
    link_vanilla_materials(["Construction"])
    mat_con = bpy.data.materials.get("Construction")
    ym = d["y_mount"]
    zb = d["z_bore"]

    def _finish_bs(bm, col_bs, name, add_muzzle=False):
        clear_col(col_bs)
        unhide_collection_and_objects(vl, col_bs)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        box_uv_offset(bm, scale=0.40, origin=0.37)
        for f in bm.faces:
            f.smooth = False
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        if mat_con:
            me.materials.append(mat_con)
        ob = bpy.data.objects.new(name, me)
        col_bs.objects.link(ob)
        for dummy in ("muzzle_projectile_1", "scope") if add_muzzle else ():
            src_muz = bpy.data.objects.get(dummy)
            if src_muz is not None:
                muz = bpy.data.objects.new(dummy, None)
                muz.empty_display_type = src_muz.empty_display_type
                muz.empty_display_size = src_muz.empty_display_size
                col_bs.objects.link(muz)
                muz.parent = ob
                muz.matrix_world = src_muz.matrix_world.copy()
        me.calc_loop_triangles()
        print(f"  {name}: {len(me.loop_triangles):,} tris")

    # --- BS1: Full structural welded frame skeleton + central load column & barrel truss ---
    bm1 = bmesh.new()
    # Solid circular base ring + central pedestal load column & transverse trunnion cross-beam (anchors everything!)
    _add_bs_cyl_z(bm1, 1.24, 1.22, 0.095, (0.0, ym, z_from_h(0.052)), segs=16)
    _add_bs_cyl_z(bm1, 0.72, 0.68, 0.24, (0.0, ym, z_from_h(0.20)), segs=12)
    _add_bs_box(bm1, 0.44, 0.44, 0.90, (0.0, ym, z_from_h(0.76)))
    _add_bs_box(bm1, 1.20, 0.30, 0.28, (0.0, ym, zb))  # Transverse pivot beam linking left/right drum & box frames!
    _add_bs_cyl_y(bm1, 0.26, 0.26, 4.90, (0.0, 2.65, zb), segs=12)  # Central breech spine tube
    for sx in (-1.0, 1.0):
        _add_framed_arc_drum(bm1, sx, ym, r_out=1.22, h_bot=0.14, h_top=1.78, segs=8, bar=0.075)
        # Rear capacitor box frame (Y=2.50..6.24) + intermediate cross ribs every bay so nothing floats
        _add_framed_box(bm1, 0.70, 3.74, 0.85, (sx * 0.89, 4.37, zb), bar=0.070)
        for y_rib in (3.64, 4.41, 5.20):
            _add_bs_box(bm1, 0.70, 0.065, 0.065, (sx * 0.89, y_rib, z_from_h(d["prong_h_top"] - 0.035)))
            _add_bs_box(bm1, 0.70, 0.065, 0.065, (sx * 0.89, y_rib, z_from_h(d["prong_h_bot"] + 0.035)))
    for ang in d["blade_angles"]:
        _add_blade_spar(bm1, d, ang, solid=False)
    # 5 barrel alignment collar rings linking all 3 spars rigidly together
    for y_ring in (0.95, -0.50, -2.35, -4.20, -5.85):
        _add_bs_cyl_y(bm1, 0.24, 0.24, 0.07, (0.0, y_ring, zb), segs=12)
    _finish_bs(bm1, seut_col(sc, "bs", 1), "GVK_ArtemisRailgun_BS1", add_muzzle=True)

    # --- BS1_LOD1: ultra-light structural silhouette for BS1 ---
    col_bs1_lod = seut_col(sc, "lod", 1, seut_col(sc, "bs", 1))
    if col_bs1_lod is not None:
        bm1l = bmesh.new()
        _add_bs_cyl_z(bm1l, 1.24, 1.22, 0.12, (0.0, ym, z_from_h(0.06)), segs=12)
        _add_bs_box(bm1l, 2.40, 0.35, 0.45, (0.0, ym, zb))
        _add_bs_cyl_y(bm1l, 0.30, 0.30, 11.2, (0.0, -0.45, zb), segs=10)
        for sx in (-1.0, 1.0):
            _add_framed_box(bm1l, 0.70, 3.74, 0.85, (sx * 0.89, 4.37, zb), bar=0.09)
        _finish_bs(bm1l, col_bs1_lod, "GVK_ArtemisRailgun_BS1_LOD1")

    # --- BS2: Lower base, turntable, breech core, and capacitor box lower/inner hulls solid; upper drum & blades framed ---
    bm2 = bmesh.new()
    _add_bs_cyl_z(bm2, 1.24, 1.22, 0.12, (0.0, ym, z_from_h(0.065)), segs=20)
    _add_bs_cyl_z(bm2, 1.02, 0.98, 0.20, (0.0, ym, z_from_h(0.20)), segs=16)
    _add_bs_box(bm2, 0.56, 0.52, 0.88, (0.0, ym, z_from_h(0.74)))
    _add_bs_cyl_y(bm2, 0.44, 0.44, 3.30, (0.0, 3.48, zb), segs=16)  # Solid breech core + rear cap
    _add_bs_cyl_y(bm2, 0.28, 0.28, 1.70, (0.0, 1.00, zb), segs=14)  # Solid forward barrel + coupler
    _add_bs_box(bm2, 1.20, 0.38, 0.38, (0.0, ym, zb))
    for sx in (-1.0, 1.0):
        # Solid curved lower drum skirt + framed upper drum armor
        _add_solid_arc_drum(bm2, sx, ym, r_out=1.24, h_bot=0.14, h_top=0.90, segs=10)
        _add_framed_arc_drum(bm2, sx, ym, r_out=1.24, h_bot=0.88, h_top=1.78, segs=8, bar=0.075)
        # Solid capacitor box core + framed upper bay shell + 3 solid drum cores
        _add_bs_box(bm2, 0.68, 3.70, 0.66, (sx * 0.89, 4.37, z_from_h(1.16)))
        _add_framed_box(bm2, 0.70, 3.74, 0.85, (sx * 0.89, 4.37, zb), bar=0.065)
        for iy in range(3):
            _add_bs_cyl_z(bm2, 0.27, 0.26, 0.18, (sx * 0.89, 4.015 + iy * 0.79, z_from_h(1.56)), segs=14)
    for ang in d["blade_angles"]:
        _add_blade_spar(bm2, d, ang, solid=False)
    for y_ring in (0.95, -0.50, -2.35, -4.20, -5.85):
        _add_bs_cyl_y(bm2, 0.26, 0.26, 0.09, (0.0, y_ring, zb), segs=12)
    _finish_bs(bm2, seut_col(sc, "bs", 2), "GVK_ArtemisRailgun_BS2", add_muzzle=True)

    # --- BS3: Nearly complete solid silhouette with open framed top drum vent deck & open top capacitor bay rims ---
    bm3 = bmesh.new()
    _add_bs_cyl_z(bm3, 1.24, 1.22, 0.12, (0.0, ym, z_from_h(0.065)), segs=24)
    _add_bs_cyl_z(bm3, 1.02, 0.98, 0.22, (0.0, ym, z_from_h(0.21)), segs=20)
    _add_bs_box(bm3, 0.60, 0.54, 0.90, (0.0, ym, z_from_h(0.74)))
    _add_bs_cyl_y(bm3, 0.49, 0.49, 3.30, (0.0, 3.48, zb), segs=20)
    _add_bs_cyl_y(bm3, 0.28, 0.28, 1.75, (0.0, 0.98, zb), segs=16)
    for sx in (-1.0, 1.0):
        # Solid curved drum shell up to h=1.58 + open structural top crown frame (h=1.56..1.80)
        _add_solid_arc_drum(bm3, sx, ym, r_out=1.24, h_bot=0.14, h_top=1.58, segs=12)
        _add_framed_arc_drum(bm3, sx, ym, r_out=1.24, h_bot=1.56, h_top=1.80, segs=10, bar=0.065)
        # Solid capacitor box hull + rear bumper + 3 exposed top drums
        _add_bs_box(bm3, 0.70, 3.74, 0.82, (sx * 0.89, 4.37, zb))
        _add_bs_box(bm3, 0.74, 0.24, 0.90, (sx * 0.88, 6.12, zb))
        for iy in range(3):
            _add_bs_cyl_z(bm3, 0.28, 0.27, 0.10, (sx * 0.89, 4.015 + iy * 0.79, z_from_h(1.64)), segs=16)
    for ang in d["blade_angles"]:
        _add_blade_spar(bm3, d, ang, solid=True)
    _finish_bs(bm3, seut_col(sc, "bs", 3), "GVK_ArtemisRailgun_BS3", add_muzzle=True)


def build_havok_collision(sc, vl, main_col, d):
    """Build 4 simple Havok collision shapes (1 cylinder + 3 boxes) strictly inside 1x1x5 bounds:
      - Col_Drum: 12-seg vertical cylinder covering the round receiver drum & pedestal (R=1.24, h=0.005..1.80)
      - Col_RearBoxes: single BOX covering the twin rear capacitor boxes & breech tail (Y=2.50..6.24)
      - Col_Barrel: single BOX covering the 3-blade rail barrel & sabot muzzle (Y=-6.20..+1.48)
      - Col_Pod: single BOX over the Anubis's sensor pod, from the drum's top up"""
    hkt_col = seut_col(sc, "hkt", 1, main_col)
    clear_col(hkt_col)
    unhide_collection_and_objects(vl, hkt_col)
    ym = d["y_mount"]
    zb = d["z_bore"]

    def _add_col_obj(name, bm, shape='CONVEX_HULL'):
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        box_uv_offset(bm, scale=0.40, origin=0.37)
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new(name, me)
        hkt_col.objects.link(ob)
        for s in list(vl.objects):
            s.select_set(False)
        ob.select_set(True)
        vl.objects.active = ob
        bpy.ops.rigidbody.object_add()
        ob.rigid_body.collision_shape = shape
        # Strict 1x1x5 bounds assertion!
        xs = [v.co.x for v in me.vertices]
        ys = [v.co.y for v in me.vertices]
        zs = [v.co.z for v in me.vertices]
        assert min(xs) >= -1.25 and max(xs) <= 1.25, f"{name} X out of bounds: {min(xs)}..{max(xs)}"
        assert min(ys) >= -6.25 and max(ys) <= 6.25, f"{name} Y out of bounds: {min(ys)}..{max(ys)}"
        assert min(zs) >= -1.25 and max(zs) <= 1.25, f"{name} Z out of bounds: {min(zs)}..{max(zs)}"
        return ob

    # 1. Cylinder: circular pedestal + receiver drum (12-seg convex hull strictly inside R=1.240)
    bm = bmesh.new()
    _add_bs_cyl_z(bm, 1.240, 1.240, 1.795, (0.0, ym, z_from_h(0.9025)), segs=12)
    _add_col_obj("Col_Drum", bm, 'CONVEX_HULL')

    # 2. Box 1: twin rear capacitor boxes + rear breech
    bm = bmesh.new()
    _add_bs_box(bm, 2.48, 3.74, 0.85, (0.0, 4.37, zb))
    _add_col_obj("Col_RearBoxes", bm, 'BOX')

    # 3. Box 2: 3-blade rail barrel & sabot muzzle
    bm = bmesh.new()
    _add_bs_box(bm, 0.86, 7.68, 0.92, (0.0, -2.36, zb + 0.04))
    _add_col_obj("Col_Barrel", bm, 'BOX')

    # 4. Box 3: the Anubis's sensor pod, standing above the drum's cylinder
    lo, hi = pod_bounds()
    lo.z = z_from_h(1.795)
    bm = bmesh.new()
    _add_bs_box(bm, *(hi - lo), (lo + hi) / 2)
    _add_col_obj("Col_Pod", bm, 'BOX')

    print(f"Stage 11 Collision ready: {len(hkt_col.objects)} shapes (1 cylinder + 3 boxes, strictly inside 1x1x5!)")


def main():
    bpy.ops.wm.open_mainfile(filepath=SRC_BLEND)
    sc = bpy.data.scenes["GVK_ArtemisRailgun"]
    win = bpy.context.window or bpy.context.window_manager.windows[0]
    win.scene = sc
    vl = sc.view_layers[0]
    d = get_dims()

    main_col = seut_col(sc, "main")
    unhide_collection_and_objects(vl, main_col)

    # Stage 10A: Apply Main modifiers & clean root/degenerates
    apply_all_modifiers_on_main(sc, vl, main_col)
    place_muzzle_and_scope(vl)

    # Stage 10B: LOD1 (25m), LOD2 (50m), LOD3 (100m)
    print("Building LOD1..LOD3:")
    lod1_col = seut_col(sc, "lod", 1, main_col)
    lod2_col = seut_col(sc, "lod", 2, main_col)
    lod3_col = seut_col(sc, "lod", 3, main_col)
    lod1_col.seut.lod_distance = 25
    lod2_col.seut.lod_distance = 50
    lod3_col.seut.lod_distance = 100

    all_decal_names = {
        "Decals_DrumSeams", "Decals_BoxPanelLines", "Decals_DrumPanelsAndBolts",
        "Decals_DarkPortsBoltsVents", "Decals_StencilsAndSigns", "Decals_WarningsAndLugBolts",
    }
    lod2_decal_names = {"Decals_DrumSeams", "Decals_BoxPanelLines", "Decals_DarkPortsBoltsVents"}
    all_sections = {"ConveyorPort_Bottom_section_1", "AmmoHatch_L_section_1", "TerminalPanel_R_section_1"}

    build_lod_collection(sc, vl, main_col, lod1_col, "LOD1", shell_ratio=0.45, keep_decal_names=all_decal_names, keep_sections=all_sections)
    build_lod_collection(sc, vl, main_col, lod2_col, "LOD2", shell_ratio=0.25, keep_decal_names=lod2_decal_names, keep_sections=all_sections)
    build_lod3_silhouette(sc, vl, main_col, lod3_col, d)

    # Stage 10C: Construction Build Stages BS1..BS3 (+ BS1_LOD1)
    print("Building BS1..BS3:")
    build_construction_stages(sc, vl, d)

    # Stage 11: Havok Collision (4 shapes strictly inside 1x1x5)
    build_havok_collision(sc, vl, main_col, d)

    # Configure SEUT scene properties for final production export
    s = sc.seut
    s.sceneType = "mainScene"
    s.subtypeId = "GVK_ArtemisRailgun"
    s.gridScale = "large"
    s.bBox_X, s.bBox_Y, s.bBox_Z = 1, 5, 1
    s.mod_path = MOD_CONTENT_DIR
    s.export_exportPath = EXPORT_DIR
    s.export_largeGrid = True
    s.export_smallGrid = False
    s.export_sbc_type = "none"
    s.export_deleteLooseFiles = True
    # Mirroring (Blender Y = SE Z, Blender Z = SE Y): symmetric across X, non-symmetric fore/aft & top/bottom
    if hasattr(s, "mirroring_X"):
        s.mirroring_X = "None"
        s.mirroring_Y = "Z"
        s.mirroring_Z = "Y"
    # Full-colour Warfare III icon style (no blue filter) + crisp 3/4 barrel-forward framing
    s.renderColorOverlay = True
    s.renderResolution = 256
    s.renderEmptyRotation = (math.radians(-18.0), 0.0, math.radians(35.0))

    bpy.ops.wm.save_as_mainfile(filepath=DST_BLEND)
    print(f"Saved final production blend: {DST_BLEND}")


if __name__ == "__main__":
    main()
