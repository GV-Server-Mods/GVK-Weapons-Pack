"""Clean Sentinel kitbash helper: appends genuine Keen-grade Sentinel assemblies from SentinelTurret.blend,
computes exact GT_Preview world matrices (walking parent chains + matrix_basis BEFORE unparenting!),
deduplicates vanilla material slots (zero .001 duplicates!), bakes transforms into mesh data,
and preserves Sentinel's baked normals, UVs, and decal shadow flags."""
import bpy
import bmesh
from mathutils import Matrix, Vector
import common as C


def _dedup_materials(ob):
    """Replace any appended 'MatName.001' slots with the canonical linked vanilla material."""
    me = ob.data
    for idx, m in enumerate(me.materials):
        if m is None:
            continue
        base = m.name.split(".")[0]
        canon = bpy.data.materials.get(base)
        if canon is None:
            C.ensure_materials([base])
            canon = bpy.data.materials.get(base)
        if canon is not None and canon is not m:
            me.materials[idx] = canon
            if m.users == 0:
                bpy.data.materials.remove(m)


def _eval_true_world_matrix(ob):
    """Compute an unlinked library-loaded object's exact GT_Preview world matrix from its
    matrix_basis and parent chain (avoids stale Identity matrix_world on unlinked objects!)."""
    chain = []
    cur = ob
    while cur is not None:
        chain.append(cur)
        cur = cur.parent
    M = Matrix.Identity(4)
    for node in reversed(chain):
        if node.parent is not None:
            M = M @ node.matrix_parent_inverse @ node.matrix_basis
        else:
            M = M @ node.matrix_basis
    return M


def append_sentinel_objects(src_names, col, name_prefix, part_tag, transform_fn=None, is_decal_fn=None):
    """Append a list of objects from SentinelTurret.blend (GT_Preview world space), apply optional
    transform_fn(ob_mesh, src_name) in-place, deduplicate vanilla materials, and link into `col`.

    Returns dict {src_name: new_object}.
    """
    before = set(bpy.data.objects)
    with bpy.data.libraries.load(C.SENTINEL_BLEND, link=False) as (src, dst):
        avail = set(src.objects)
        dst.objects = [n for n in src_names if n in avail]

    loaded = [o for o in bpy.data.objects if o not in before]
    # Also track any parent empties pulled in implicitly so we can clean them up after baking!
    by_src = {}
    extra_loaded = []
    for o in loaded:
        base = o.name
        if base not in src_names:
            cand = base.rsplit(".", 1)[0]
            if cand in src_names:
                base = cand
        if base in src_names and base not in by_src:
            by_src[base] = o
        else:
            extra_loaded.append(o)

    # First evaluate true world matrices BEFORE modifying any parent links!
    true_mats = {sname: _eval_true_world_matrix(o) for sname, o in by_src.items() if o.type == 'MESH'}

    out = {}
    for sname in src_names:
        o = by_src.get(sname)
        if o is None or o.type != 'MESH':
            continue
        M_world = true_mats[sname]
        o.parent = None
        o.matrix_parent_inverse = Matrix.Identity(4)
        o.location = (0.0, 0.0, 0.0)
        o.rotation_euler = (0.0, 0.0, 0.0)
        o.scale = (1.0, 1.0, 1.0)
        if M_world != Matrix.Identity(4):
            o.data.transform(M_world)
            if M_world.determinant() < 0:
                o.data.flip_normals()
        o.matrix_world = Matrix.Identity(4)

        if transform_fn is not None:
            transform_fn(o.data, sname)

        _dedup_materials(o)
        o.name = f"{name_prefix}_{sname.replace('Prev_', '')}"
        o.data.name = o.name
        o["part"] = part_tag
        if is_decal_fn is not None and is_decal_fn(sname):
            o.visible_shadow = False
        elif "Decal" in sname:
            o.visible_shadow = False

        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)
        out[sname] = o

    # Remove any extra parent objects pulled in implicitly
    for ex in extra_loaded:
        me = ex.data if ex.type == 'MESH' else None
        bpy.data.objects.remove(ex, do_unlink=True)
        if me and me.users == 0:
            bpy.data.meshes.remove(me)

    for m in list(bpy.data.materials):
        if m.users == 0 and "." in m.name:
            bpy.data.materials.remove(m)
    return out


def mirror_rear_half_to_front(me):
    """Replace the front (y < 0) half of Sentinel's Prev_El_Plate / Prev_El_DecalPlateTrim
    with a clean mirror of its unbroken rear (y >= 0) half so there is NO single-gun barrel
    notch on the front of Avenger's octagonal radome plate!"""
    bm = bmesh.new()
    bm.from_mesh(me)
    # Bisect cleanly along y = 0 and discard y < 0
    geom = list(bm.verts) + list(bm.edges) + list(bm.faces)
    bmesh.ops.bisect_plane(
        bm, geom=geom,
        plane_co=(0.0, 0.0, 0.0), plane_no=(0.0, 1.0, 0.0),
        clear_inner=True, clear_outer=False, dist=1e-4,
    )
    # Duplicate the clean rear (y >= 0) half and mirror across Y = 0
    ret = bmesh.ops.duplicate(bm, geom=list(bm.verts) + list(bm.edges) + list(bm.faces))
    dup_verts = [g for g in ret["geom"] if isinstance(g, bmesh.types.BMVert)]
    dup_faces = [g for g in ret["geom"] if isinstance(g, bmesh.types.BMFace)]
    for v in dup_verts:
        v.co.y = -v.co.y
    bmesh.ops.reverse_faces(bm, faces=dup_faces)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4)
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    me.update()


def make_pivot_xform(src_pivot, dst_pivot, scale=(1.0, 1.0, 1.0), rot_z_rad=0.0):
    """Build a 4x4 matrix mapping src_pivot -> dst_pivot with optional non-uniform scale & Z rotation."""
    sx, sy, sz = scale
    return (
        Matrix.Translation(Vector(dst_pivot))
        @ Matrix.Rotation(rot_z_rad, 4, 'Z')
        @ Matrix.Diagonal((sx, sy, sz, 1.0))
        @ Matrix.Translation(-Vector(src_pivot))
    )


def extend_sentinel_barrels_mesh(me, sname, src_axis_z, dst_cx, dst_cz, dy_base, dy_extra):
    """Place Sentinel's 1:1-diameter barrel cluster at (dst_cx, *, dst_cz) and extend ONLY the
    straight barrel runs forward by `dy_extra` so barrel notches, muzzle block, hollow flash hiders,
    recessed bore floors, and flash-slot decals stay 100% undistorted 1:1 Sentinel geometry!"""
    dz = dst_cz - src_axis_z
    for v in me.vertices:
        y = v.co.y
        if sname == "Prev_Sp_Rotor":
            shift_y = dy_base
        elif sname in ("Prev_Sp_FlashHiders", "Prev_Sp_BoreFloors", "Prev_Sp_DecalFlashSlots", "Prev_Sp_MuzzleBlock"):
            shift_y = dy_base - dy_extra
        elif sname == "Prev_Sp_Clamps":
            if y < -2.60:
                shift_y = dy_base - dy_extra
            elif y < -1.50:
                shift_y = dy_base - 0.50 * dy_extra
            else:
                shift_y = dy_base
        elif sname == "Prev_Sp_Barrels":
            if y < -2.20:
                shift_y = dy_base - dy_extra
            elif y < -1.40:
                shift_y = dy_base - 0.35 * dy_extra
            else:
                shift_y = dy_base
        else:
            shift_y = dy_base
        v.co = Vector((v.co.x + dst_cx, y + shift_y, v.co.z + dz))
    me.update()
