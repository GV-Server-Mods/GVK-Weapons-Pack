"""Shared dimensions, material helpers, and bmesh utilities for Artemis Fixed Railgun (GVK_ArtemisRailgun)."""
import math
import os
import bpy
import bmesh
from mathutils import Matrix, Vector

MATERIALS_BLEND = r"C:\SE_Assets\Materials\Materials.blend"
PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # Source/ArtemisRailgun
REPO_DIR = os.path.dirname(os.path.dirname(PROJECT_DIR))
BLEND_PATH = os.path.join(PROJECT_DIR, "ArtemisRailgun.blend")
SUBTYPE_ID = "GVK_ArtemisRailgun"

# Block bounding box: 1x1x5 large grid (2.50 x 12.50 x 2.50 m)
# X in [-1.25, +1.25], Y in [-6.25, +6.25] (-Y = Front/muzzle, +Y = Back/prongs), Z in [-1.25, +1.25]
# True un-stretched concept proportions (L/W = 4.29): 2.46 m W x 10.55 m L x 2.12 m H (Y = +6.08 .. -4.47)
# Naturally aligns the circular receiver & bottom port dead-center on Cell 3 (Y = +2.50) while reaching Cell 0 (-4.47)!
Z_BOTTOM = -1.25


def z_from_h(h):
    return Z_BOTTOM + h


def get_dims():
    """Master dimension table (metres; h = height above bottom mount face Z=-1.25)."""
    return {
        "z_bottom": Z_BOTTOM,
        "y_back": 6.246,
        "y_front": -6.20,       # Barrel blades extend all the way to front of Cell 0 (-6.25 bbox); rear boxes reach back wall!
        "y_mount": 2.50,        # Cell 3 center (spans Y=+1.25..+3.75) — sits dead-center under circular receiver!
        "h_bore": 1.250,        # Exact vertical center of 1x1x5 block cell (Z=0.000) & rear capacitor boxes (h=0.825..1.675)!
        "z_bore": z_from_h(1.250),
        # Pedestal / Mount base (Cell 3)
        "base_r": 1.246,        # Circular base flange radius reaching both cell sides (D=2.492 inside 2.50 cell!)
        "base_h": 0.08,
        "pedestal_top_h": 0.44,
        # Central armored receiver: FULL ROUND BARREL-SHAPED WHITE DRUM (R=1.246 m centered dead-on Cell 3 Y=2.50!)
        # Reaches all the way to both cell sides (|X|=1.25), tangent & flush with the rear capacitor boxes at Y=2.50!
        "cowl_x_in": 0.54,      # Wider central opening (1.08 m) so 3 blades clear cleanly!
        "cowl_x_max": 1.246,    # Full drum outer radius R=1.246 m (W = 2.492 m inside 2.50 cell, leaves 4 mm for decals!)
        "cowl_y_center": 2.50,  # Exact Cell 3 center!
        "cowl_y_front": 1.377,  # 2.50 - sqrt(1.246^2 - 0.54^2) = 1.377 m
        "cowl_y_back": 3.623,   # 2.50 + sqrt(1.246^2 - 0.54^2) = 3.623 m
        "cowl_h_top": 1.80,
        "cowl_h_chamfer": 1.68, # Bold 12 cm 45-deg top rim chamfer (+50% larger: h=1.68..1.80, R=1.22->1.10!)
        "cowl_h_bot": 0.19,
        "cowl_h_bch": 0.22,     # Crisp 3 cm 45-deg bottom skirt chamfer (h=0.19..0.22, R=1.19->1.22) revealing pedestal bolts!
        # Top shoulder sensor pods
        "sensor_h_top": 2.04,
        # Twin rear capacitor boxes (continue straight forward to body midpoint Y=2.50; cheek vents mount onto their flanks!)
        "prong_x_in": 0.54,
        "prong_x_out": 1.246,   # Enlarged to reach cell side walls (|X|=1.25); mounted vent pods stick cleanly past!
        "prong_y_front": 2.50,  # Continues forward to exact body midpoint (cowl_y_center = 2.50)!
        "prong_y_back": 6.246,  # Enlarged to reach exact back wall of Cell 4 (Y=6.25)!
        "prong_h_bot": 0.825,
        "prong_h_top": 1.675,   # Raised 4.5 cm with bore to center on Z=0.000 (5 mm cleanly below h=1.68 drum top chamfer)!
        # Central dorsal breech
        "breech_z": z_from_h(1.250),
        "breech_r": 0.39,
        "coupler_r": 0.275,     # 1.5x larger painted sabot muzzle (D=0.55 m!) stepping up from R=0.220 neck-down!
        # 3-blade rail barrel (exact symmetric 120-deg inverted-Y: 0, 120, 240 deg; hard 90-deg back at Y=1.48,
        # larger gradual-slope profile & notched muzzle end at Y=-6.04 -> projecting Chrome inner nose to -6.20!)
        "blade_angles": (0.0, 120.0, 240.0),
        "blade_y_root": 1.48,
        "blade_y_taper_end": -6.04,
        "blade_y_tip": -6.20,
        "blade_r_in_root": 0.205,   # Straight full-depth blade attached solidly through R=0.320 barrel, R=0.225 neck & R=0.275 muzzle!
        "blade_r_in_mid": 0.135,
        "blade_r_in_tip": 0.105,
        "blade_r_out_root": 0.595,  # Larger bold height (h=1.80 flush with drum top; 120/240-deg clear inside |X|=0.54 canyon!)
        "blade_r_out_tip": 0.420,   # Balanced slope (between 0.36 & 0.48: 17.5 cm drop over 7.5 m) ending in vertical notched muzzle!
        "blade_wi_root": 0.068,
        "blade_wi_tip": 0.056,
        "blade_wo_root": 0.040,
        "blade_wo_tip": 0.032,
        "blade_lower_scale": 1.00,  # Exact 3-way 120-deg symmetry across all 3 blades!
        # Emissive rail strips (WeaponCore animated Emissive3)
        "rail_y_back": -0.35,
        "rail_y_front": -5.76,
    }


def ensure_seut_scene(subtype_id=SUBTYPE_ID):
    """Create or retrieve a clean 1x1x5 large-grid SEUT main scene."""
    sc = bpy.data.scenes.get(subtype_id)
    if sc is None:
        sc = bpy.data.scenes.new("tmp_artemis")
        win = bpy.context.window
        if win:
            win.scene = sc
        s = sc.seut
        s.sceneType = 'mainScene'
        s.subtypeId = subtype_id
        s.gridScale = 'large'
        s.bBox_X = 1
        s.bBox_Y = 5
        s.bBox_Z = 1
        sc = bpy.data.scenes[subtype_id]
        if win:
            win.scene = sc
        with bpy.context.temp_override(scene=sc, view_layer=sc.view_layers[0]):
            bpy.ops.scene.recreate_collections()
        for other in list(bpy.data.scenes):
            if other is not sc and other.name == "Scene":
                bpy.data.scenes.remove(other)
    return sc


def seut_col(sc, col_type, index=0, ref=None):
    for c in bpy.data.collections:
        if (
            c.seut.scene is sc
            and c.seut.col_type == col_type
            and c.seut.type_index == index
            and (ref is None or c.seut.ref_col == ref)
        ):
            return c
    return None


def link_vanilla_materials(mat_names):
    missing = [n for n in mat_names if bpy.data.materials.get(n) is None]
    if not missing:
        return
    with bpy.data.libraries.load(MATERIALS_BLEND, link=True) as (src, dst):
        avail = set(src.materials)
        dst.materials = [n for n in missing if n in avail]


def clear_collection_objects(col, prefix=None):
    for o in list(col.objects):
        if prefix and not o.name.startswith(prefix):
            continue
        me = o.data if o.type == 'MESH' else None
        bpy.data.objects.remove(o, do_unlink=True)
        if me and me.users == 0:
            bpy.data.meshes.remove(me)


def sort_bm_faces(bm):
    def fkey(f):
        c = f.calc_center_median()
        return (round(c.x, 4), round(c.y, 4), round(c.z, 4))
    rank = {f: i for i, f in enumerate(sorted(bm.faces, key=fkey))}
    bm.faces.sort(key=lambda f: rank[f])


def apply_box_uv(bm, scale=0.40, origin=0.13):
    uv_layer = bm.loops.layers.uv.verify()
    for f in bm.faces:
        n = f.normal
        ax, ay, az = abs(n.x), abs(n.y), abs(n.z)
        for loop in f.loops:
            co = loop.vert.co
            if az >= ax and az >= ay:
                u, v = co.x * scale + origin, co.y * scale + origin
            elif ax >= ay and ax >= az:
                u, v = co.y * scale + origin, co.z * scale + origin
            else:
                u, v = co.x * scale + origin, co.z * scale + origin
            loop[uv_layer].uv = (u, v)


def apply_emissive_strip_uv(bm, v_lo=0.51, v_hi=0.99, u_scale=0.35):
    """Map Emissive / Emissive3 faces onto the high-contrast horizontal scan-line top half of EmissiveAtlas
    (v strictly inside [v_lo, v_hi] subset of [0.5, 1.0], NEVER wrapping into the v < 0.5 bottom patch!).
    Each quad/face maps its local dominant length cleanly along V (scan lines run across the bar/strip/ring)."""
    uv_layer = bm.loops.layers.uv.verify()
    v_span = v_hi - v_lo
    for f in bm.faces:
        n = f.normal
        # Pick face-local tangent axes: v_axis runs along the longest face extent (so scan lines cross it cleanly!)
        verts_co = [l.vert.co for l in f.loops]
        xs = [c.x for c in verts_co]
        ys = [c.y for c in verts_co]
        zs = [c.z for c in verts_co]
        dx = max(xs) - min(xs)
        dy = max(ys) - min(ys)
        dz = max(zs) - min(zs)
        if dy >= dx and dy >= dz and dy > 1e-4:
            # Long along Y (barrel rails, lengthwise bars): map Y into [v_lo, v_hi] so scan lines cross the rail!
            y0, y1 = min(ys), max(ys)
            inv_y = 1.0 / max(y1 - y0, 1e-4)
            # Short axis: use X or Z depending on normal
            use_x = abs(n.z) >= abs(n.x)
            for l in f.loops:
                co = l.vert.co
                u = (co.x if use_x else co.z) * u_scale + 0.50
                t = (co.y - y0) * inv_y
                v = v_lo + v_span * t
                l[uv_layer].uv = (u, v)
        elif dx >= dz and dx > 1e-4:
            # Horizontal bar along X (sensor scanner slit, ring top/bottom): map X into [v_lo, v_hi]
            x0, x1 = min(xs), max(xs)
            inv_x = 1.0 / max(x1 - x0, 1e-4)
            use_z = abs(n.y) >= abs(n.z)
            for l in f.loops:
                co = l.vert.co
                u = (co.z if use_z else co.y) * u_scale + 0.50
                t = (co.x - x0) * inv_x
                v = v_lo + v_span * t
                l[uv_layer].uv = (u, v)
        else:
            z0, z1 = min(zs), max(zs)
            inv_z = 1.0 / max(z1 - z0, 1e-4)
            use_x = abs(n.y) >= abs(n.x)
            for l in f.loops:
                co = l.vert.co
                u = (co.x if use_x else co.y) * u_scale + 0.50
                t = (co.z - z0) * inv_z
                v = v_lo + v_span * t
                l[uv_layer].uv = (u, v)


def finalize_obj(
    bm, name, col, mat_name, part_tag, parent=None,
    bevel_width=0.0, uv_scale=0.40, smooth_angle_deg=30.0,
    custom_uv_fn=None, flat_chamfers=False, bevel_limit_method='ANGLE'
):
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    sort_bm_faces(bm)
    if custom_uv_fn:
        custom_uv_fn(bm)
    else:
        apply_box_uv(bm, scale=uv_scale)

    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()

    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    ob["part"] = part_tag
    if parent is not None:
        ob.parent = parent

    mat = bpy.data.materials.get(mat_name)
    if mat:
        me.materials.append(mat)

    if bevel_width > 0.0:
        bev = ob.modifiers.new("Bevel", 'BEVEL')
        bev.width = bevel_width
        bev.segments = 1
        bev.limit_method = bevel_limit_method
        if bevel_limit_method == 'ANGLE':
            bev.angle_limit = math.radians(50.0 if flat_chamfers else 32.0)
        bev.harden_normals = False

    sc = col.seut.scene if getattr(col, 'seut', None) and col.seut.scene else bpy.context.scene
    vl = sc.view_layers[0]
    vl.objects.active = ob
    for o in list(vl.objects):
        o.select_set(False)
    ob.select_set(True)
    win = bpy.context.window or (bpy.context.window_manager.windows[0] if bpy.context.window_manager.windows else None)
    ov = {"scene": sc, "view_layer": vl, "active_object": ob, "selected_objects": [ob]}
    if win:
        ov["window"] = win
    with bpy.context.temp_override(**ov):
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(smooth_angle_deg))
    wn = ob.modifiers.new("WeightedNormal", 'WEIGHTED_NORMAL')
    wn.keep_sharp = True
    ob.select_set(False)
    return ob


def add_box(bm, sx, sy, sz, center=(0, 0, 0), rot=(0, 0, 0)):
    m = (
        Matrix.Translation(center)
        @ Matrix.Rotation(rot[2], 4, 'Z')
        @ Matrix.Rotation(rot[1], 4, 'Y')
        @ Matrix.Rotation(rot[0], 4, 'X')
        @ Matrix.Diagonal((sx, sy, sz, 1.0))
    )
    bmesh.ops.create_cube(bm, size=1.0, matrix=m)


def add_cyl_y(bm, radius1, radius2, length, center=(0, 0, 0), segs=24):
    m = Matrix.Translation(center) @ Matrix.Rotation(math.radians(90.0), 4, 'X')
    bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=segs,
        radius1=radius1, radius2=radius2, depth=length, matrix=m
    )


def add_cyl_z(bm, radius1, radius2, height, center=(0, 0, 0), segs=24):
    m = Matrix.Translation(center)
    bmesh.ops.create_cone(
        bm, cap_ends=True, cap_tris=False, segments=segs,
        radius1=radius1, radius2=radius2, depth=height, matrix=m
    )


def add_extruded_poly_z(bm, pts_xy, z0, z1):
    bot = [bm.verts.new((x, y, z0)) for (x, y) in pts_xy]
    top = [bm.verts.new((x, y, z1)) for (x, y) in pts_xy]
    n = len(pts_xy)
    bm.faces.new(list(reversed(bot)))
    bm.faces.new(top)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((bot[i], bot[j], top[j], top[i]))


def add_extruded_poly_x(bm, pts_yz, x0, x1):
    v0 = [bm.verts.new((x0, y, z)) for (y, z) in pts_yz]
    v1 = [bm.verts.new((x1, y, z)) for (y, z) in pts_yz]
    n = len(pts_yz)
    bm.faces.new(list(reversed(v0)))
    bm.faces.new(v1)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((v0[i], v0[j], v1[j], v1[i]))
