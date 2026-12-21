"""Stages 10 & 11 Production Finalizer for GVK_ArtemisRailgun:
  - Starts from `ArtemisRailgun_v2_before_freeze.blend`: the Artemis with the Anubis's gun (hub GVK-Settings#883),
    assembled by `Source/AnubisTurret/tools/artemis_from_anubis.py`. Its gun parts come shaded and culled from the
    Anubis's builders, so no shading pass runs on them here.
  - Stage 10A: Applies any Main modifiers (NEVER touching vanilla `ConveyorPort_Bottom_section_1`),
    removes unparented empty warning (W005) by parenting all Main objects under `Pedestal_Base`, and cleans degenerate faces.
  - Stage 10B: LOD1 to LOD3 at 40, 120 and 300 m by the Anubis's `turret_lods.py` (the same gun, so the same LODs).
  - Stage 10C: build stages BS1 to BS3 by `stages.py`, on the Anubis's stage builder, each with LOD1 to LOD3 at the
    gun's distances (`turret_lods.build_stage_lods`).
  - Stage 11: Builds 4 Havok collision shapes strictly inside 1x1x5 cell bounds (the scope
    clear of them), sets mirroring & final SEUT export paths. Every stage uses Main's collision.
  - Dummies: `muzzle_projectile_1` moves to the launch ring's centre inside the barrel (the owner, 2026-12-19: "make
    the projectile muzzle inside the barrel right at the round emissive part"); `scope`, WeaponCore's line-of-sight
    start, sits 3 cm past the barrel's tip, clear of the barrel's collision box. Both go on BS1 to BS3 too.
  - Saves `ArtemisRailgun_v2_final.blend`. Export: `blender -b ArtemisRailgun_v2_final.blend --python
    Source/AnubisTurret/tools/export_turret.py -- --sbc none`."""
import math
import os
import sys
import bpy
import bmesh
from mathutils import Matrix, Vector

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
PROJ_DIR = os.path.dirname(THIS_DIR)
BUILDERS_DIR = os.path.join(PROJ_DIR, "builders")
if BUILDERS_DIR not in sys.path:
    sys.path.insert(0, BUILDERS_DIR)
if THIS_DIR not in sys.path:
    sys.path.insert(0, THIS_DIR)

from common import get_dims, z_from_h, link_vanilla_materials

SEUT_SCRIPTS = os.path.expandvars(r"%USERPROFILE%\.agents\skills\se-dev-blender\scripts")
if SEUT_SCRIPTS not in sys.path:
    sys.path.insert(0, SEUT_SCRIPTS)
import drop_degenerate  # noqa: E402
import stages  # noqa: E402  (puts the Anubis's tools on the path)
import turret_lods  # noqa: E402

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
    proxies = stages.capture(main_col)

    # Stage 10B: LOD1 to LOD3 (40, 120, 300 m)
    turret_lods.build(sc, win)

    # Stage 10C: build stages BS1 to BS3, each with LOD1 to LOD3
    link_vanilla_materials(["Construction"])
    stages.build(sc, proxies, bpy.data.materials["Construction"])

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
