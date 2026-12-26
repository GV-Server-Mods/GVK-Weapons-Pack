"""Equipment on the azimuth body (owner, 2026-11-29, a Sentinel-inspired detail pass):

- Sentinel's finned power box and converter, x1.15, under the rear of the radome plate.
- The sight: a drum on its own tilting subpart (AvengerSight), recessed in an opening in the radome's
  front, with Sentinel's camera window. It is the non-firing aim weapon the guns are slaved to.
- Front armour: a rectangular equipment box between the frame legs, ribbed and flanged like the motor saddle,
  and a square armour plate rising from its top to under the radome plate.
- Two azimuth drives on the rear corners of the deck: gearbox, finned upright motor, fan cowl.
- Twin-pipe conduits: power box to each trunnion bearing, deck centre to the converter, and the motor
  feed from its terminal box to the converter.

Each builder clears only its own prefix.
"""
import math
import bpy
import bmesh
from mathutils import Matrix, Vector
import common as C
import build_decals as D
import frame_lattice as FL
import sentinel_kitbash as SK

SIGHT_AXIS = (-0.90, 1.69)          # y, z of the sight drum's tilt axis (along x), in the radome's front
TAU = 2.0 * math.pi


def _xform_keep_normals(me, M):
    """Transform a kitbashed mesh and carry its custom normals with it (mirror-safe)."""
    has = me.has_custom_normals
    R = M.to_3x3()
    keep = {}
    if has:
        for p in me.polygons:
            for li in p.loop_indices:
                keep[(p.index, me.loops[li].vertex_index)] = (R @ Vector(me.corner_normals[li].vector)).normalized()
    me.transform(M)
    if M.determinant() < 0:
        me.flip_normals()
    if has:
        ns = [None] * len(me.loops)
        for p in me.polygons:
            for li in p.loop_indices:
                ns[li] = keep[(p.index, me.loops[li].vertex_index)]
        me.normals_split_custom_set(ns)
    me.update()


def _trim(me, lo, hi):
    """Keep only the faces whose centre lies inside the box lo..hi."""
    bm = bmesh.new()
    bm.from_mesh(me)
    dead = [f for f in bm.faces if not all(lo[i] <= f.calc_center_median()[i] <= hi[i] for i in range(3))]
    bmesh.ops.delete(bm, geom=dead, context='FACES')
    bm.to_mesh(me)
    bm.free()
    me.update()


def _decal(bm, uvl, c, n, w, h, uv, rot=0.0):
    """Flat decal quad facing the axis direction n ('+x', '-x', '+y', '-y', '+z', '-z')."""
    ru = {"+x": ((0, 1, 0), (0, 0, 1)), "-x": ((0, -1, 0), (0, 0, 1)), "+y": ((-1, 0, 0), (0, 0, 1)),
          "-y": ((1, 0, 0), (0, 0, 1)), "+z": ((1, 0, 0), (0, 1, 0)), "-z": ((1, 0, 0), (0, -1, 0))}[n]
    D._add_flat_quad(bm, uvl, c, ru[0], ru[1], w, h, uv, rot_deg=rot)


# ----------------------------------------------------------------------------- power box
PWR_SET = ["Prev_El_ElecBox", "Prev_El_ElecFins", "Prev_El_PowerConverter", "Prev_El_StatusLamp",
           "Prev_El_DecalBoxVents", "Prev_El_DecalHV", "Prev_El_DecalPanels"]        # no window decal: _box_recess


def build_power_box(col, d):
    """Sentinel's power box x1.15, its front face at y 0.82 and its flat top against the radome plate's underside
    (owner, 2026-12-01: Sentinel's placement sank it 12 cm into the plate and hid its rounded top edges), the
    converter under it 8 cm behind the motor's terminal box."""
    C.clear_collection_objects(col, prefix="AzB_Pwr")
    M = Matrix.Translation((0.0, 0.82, d["z_plate_bot"])) @ Matrix.Scale(1.15, 4) @ Matrix.Translation((0.0, -0.50, 2.125))
    out = SK.append_sentinel_objects(PWR_SET, col, "AzB_Pwr", "AvengerAzimuth",
                                     transform_fn=lambda me, sname: _xform_keep_normals(me, M))
    box = out["Prev_El_ElecBox"]
    dz = d["z_plate_bot"] - max((box.matrix_world @ v.co).z for v in box.data.vertices)
    for o in out.values():                          # the whole set down together, the box's top onto the plate
        _xform_keep_normals(o.data, Matrix.Translation(o.matrix_world.inverted().to_3x3() @ Vector((0.0, 0.0, dz))))
    _trim(out["Prev_El_DecalPanels"].data, (-0.62, 0.70, 0.10), (0.62, 1.32, d["z_plate_bot"] - 0.004))
    # Sentinel's own box carries the recess since 2026-12-01 (5.2 cm there, 6 cm at x1.15); recess an older copy only.
    box = out["Prev_El_ElecBox"]
    if not any(m and m.name == "BlackMetal" for m in box.data.materials):
        _box_recess(box, out["Prev_El_ElecFins"])
    return {k.replace("Prev_El_", ""): len(o.data.polygons) for k, o in out.items()}


# The box front's window: a rounded rectangle (x half width, z bottom, z top, corner radius), in place of Sentinel's
# window decal, which the fins stood on (owner, 2026-12-01: a recess with a dark floor instead).
PWR_WIN = (0.4599, 0.4944, 0.9717, 0.0458)
PWR_RECESS = 0.06                   # owner, 2026-12-01: 6 cm, after a 4 cm trial
PWR_UV_PER_M = 0.348                # the box front's own UV scale


def _box_recess(box, fins, depth=PWR_RECESS, win=PWR_WIN):
    """Sink the power box's window `depth` into its front face, walls in the box's paint and a BlackMetal floor, and
    run the fins' backs down to the floor and their lower ends down past the window's bottom edge, as far as their
    tops stand over its top edge (owner, 2026-12-01: fins across the whole recess). The front face is one rounded
    20-gon (five vertices a corner); the window takes five a corner at the same angles, so a ring of quads joins
    them. Corner normals are kept on the old faces; the new ones shade flat."""
    me = box.data
    keep = {}                                   # (vertex, the face's vertices) -> corner normal, for the faces that stay
    for p in me.polygons:
        fk = tuple(sorted(p.vertices))
        for li in p.loop_indices:
            keep[(me.loops[li].vertex_index, fk)] = Vector(me.corner_normals[li].vector)
    pf = max((p for p in me.polygons if p.normal.y > 0.99), key=lambda p: p.area)
    old_n = {me.loops[li].vertex_index: Vector(me.corner_normals[li].vector) for li in pf.loop_indices}
    bm = bmesh.new()
    bm.from_mesh(me)
    uvl = bm.loops.layers.uv.verify()
    bm.faces.ensure_lookup_table()
    front = bm.faces[pf.index]
    yf, outer = front.verts[0].co.y, [v for v in front.verts]
    uv_of = {l.vert: l[uvl].uv.copy() for l in front.loops}
    xo, zo0, zo1 = max(v.co.x for v in outer), min(v.co.z for v in outer), max(v.co.z for v in outer)
    ro = xo - sorted({round(abs(v.co.x), 4) for v in outer})[0]
    hw, zw0, zw1, rw = win
    s = PWR_UV_PER_M
    v0 = outer[0]
    u_at = lambda x, z: uv_of[v0] + Vector(((x - v0.co.x) * s, (z - v0.co.z) * s))

    def inner_of(v):
        sx, top = (1 if v.co.x > 0 else -1), v.co.z > 0.5 * (zo0 + zo1)
        co = Vector((sx * (xo - ro), yf, (zo1 - ro) if top else (zo0 + ro)))
        ci = Vector((sx * (hw - rw), yf, (zw1 - rw) if top else (zw0 + rw)))
        return ci + (v.co - co) / ro * rw, (v.co - co) / ro
    bmesh.ops.delete(bm, geom=[front], context='FACES_ONLY')
    mat_floor = len(me.materials)
    ins, outs = [], []
    for v in outer:
        p, d = inner_of(v)
        ins.append((bm.verts.new(p), bm.verts.new(p - Vector((0.0, depth, 0.0)))))
        outs.append(d)
    n, new = len(outer), {"ring": [], "wall": [], "floor": []}
    cen = Vector((0.0, yf, 0.5 * (zw0 + zw1)))
    for i in range(n):
        j = (i + 1) % n
        f = bm.faces.new((outer[i], outer[j], ins[j][0], ins[i][0]))
        if f.normal.y < 0:
            f.normal_flip()
        new["ring"].append(f)
        f = bm.faces.new((ins[i][0], ins[j][0], ins[j][1], ins[i][1]))
        f.normal_update()
        if f.normal.dot(cen - f.calc_center_median()) < 0:
            f.normal_flip()
        new["wall"].append(f)
    f = bm.faces.new([b for _, b in ins])
    f.normal_update()
    if f.normal.y < 0:
        f.normal_flip()
    f.material_index = mat_floor
    new["floor"].append(f)
    deep = {b: (a, d) for (a, b), d in zip(ins, outs)}
    for kind, fs in new.items():
        for f in fs:
            for l in f.loops:
                if l.vert in deep and kind == "wall":
                    a, d = deep[l.vert]
                    l[uvl].uv = u_at(a.co.x, a.co.z) + Vector((d.x, d.z)) * depth * s
                else:
                    l[uvl].uv = uv_of[l.vert] if l.vert in uv_of else u_at(l.vert.co.x, l.vert.co.z)
    bm.verts.index_update()
    ring = {tuple(sorted(v.index for v in f.verts)) for f in new["ring"]}
    bm.to_mesh(me)                              # the old vertices keep their indices: none were removed
    bm.free()
    me.materials.append(C.ensure_materials(["BlackMetal"])["BlackMetal"])
    ns = []
    for p in me.polygons:
        fk = tuple(sorted(p.vertices))
        for li in p.loop_indices:
            vi = me.loops[li].vertex_index
            k = keep.get((vi, fk))
            if k is None and fk in ring:
                k = old_n.get(vi)
            ns.append(k if k is not None else p.normal.copy())
    me.normals_split_custom_set(ns)
    me.update()

    # Fins: each fin standing on the face runs its back half `depth` deeper and its lower half down, the UVs of the
    # faces that lengthen stretched to match.
    fm = fins.data
    fkeep = [Vector(c.vector) for c in fm.corner_normals]
    bm = bmesh.new()
    bm.from_mesh(fm)
    uvl = bm.loops.layers.uv.verify()
    back, low, drop = set(), set(), 0.0
    for comp in _components(bm):
        ys, zs = [v.co.y for v in comp], [v.co.z for v in comp]
        if min(ys) < yf + 0.001:
            back.update(v for v in comp if v.co.y < 0.5 * (min(ys) + max(ys)))
            low.update(v for v in comp if v.co.z < 0.5 * (min(zs) + max(zs)))
            drop = min(zs) - (zw0 - (max(zs) - zw1))
    _stretch(bm, uvl, back, 1, -depth)
    _stretch(bm, uvl, low, 2, -drop)
    bm.to_mesh(fm)
    bm.free()
    fm.normals_split_custom_set(fkeep)
    fm.update()
    return {"ring": n, "fin_verts_back": len(back), "fin_drop": round(drop, 4)}


def _stretch(bm, uvl, moved, axis, delta):
    """Move the vertices `moved` by delta along axis (0 x, 1 y, 2 z). A face with vertices on both sides of the
    move lengthens: its UVs at the moved ones run on along the same gradient, so the texture keeps its scale."""
    for f in bm.faces:
        for l in f.loops:
            if l.vert not in moved:
                continue
            for m in (l.link_loop_prev, l.link_loop_next):
                e = l.vert.co - m.vert.co
                if m.vert not in moved and abs(e[axis]) > 0.5 * e.length > 0.0:
                    l[uvl].uv = l[uvl].uv + (l[uvl].uv - m[uvl].uv) / e[axis] * delta
                    break
    for v in moved:
        v.co[axis] += delta


def _components(bm):
    """Vertex sets of bm's connected pieces."""
    seen, out = set(), []
    for v in bm.verts:
        if v in seen:
            continue
        st, cs = [v], []
        seen.add(v)
        while st:
            a = st.pop()
            cs.append(a)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b not in seen:
                    seen.add(b)
                    st.append(b)
        out.append(cs)
    return out


# ----------------------------------------------------------------------------- sight
CAM_SET = ["Prev_El_CameraBack", "Prev_El_CameraIR", "Prev_El_CameraLens", "Prev_El_CameraLensRing"]
# Owner, 2026-11-29: camera and opening a little smaller, camera nearly flush with the radome's front.
# The drum's ends stay 1.5 cm behind the curved shell, so the camera stands proud of the drum on a pad and
# swings up behind the opening's top lip into a round chamber (radius, half-length) cut round the axis.
SIGHT_OPEN = (0.38, 0.245, 0.09)    # radome opening: half-width, half-height, corner radius (front view)
SIGHT_R, SIGHT_FLAT, SIGHT_HX = 0.205, 0.19, 0.30   # drum radius, front flat's distance from the axis, half-length
SIGHT_CHAMBER = (0.278, 0.24)
CAM_S = 0.95                        # Sentinel camera scale


def _rrect(a, b, rc, n=6):
    """Rounded rectangle round (0, 0) in (x, z), as a loop of points."""
    pts = []
    for cx, cz, a0 in ((a - rc, -(b - rc), -90.0), (a - rc, b - rc, 0.0), (-(a - rc), b - rc, 90.0), (-(a - rc), -(b - rc), 180.0)):
        for k in range(n + 1):
            t = math.radians(a0 + 90.0 * k / n)
            pts.append((cx + rc * math.cos(t), cz + rc * math.sin(t)))
    return pts


def _rrect_sdf(x, z, a, b, rc):
    qx, qz = abs(x) - (a - rc), abs(z) - (b - rc)
    return math.hypot(max(qx, 0.0), max(qz, 0.0)) + min(max(qx, qz), 0.0) - rc


def _smooth(ob, col, angle_deg):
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
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(angle_deg))
    ob.select_set(False)


def _cut_radome_opening(col, d):
    """Rebuild the radome shell and cut the sight's opening into its front with an Exact boolean: a
    rounded-rectangle pocket back to just behind the drum, its walls dark, its lip bevelled."""
    import build_upper_turret as U
    U.build_sentinel_style_radome(col, d)
    sh = bpy.data.objects["Az_RadomeShell"]
    ya, za = SIGHT_AXIS
    a, b, rc = SIGHT_OPEN
    y_back = ya + SIGHT_R + 0.06
    bm = bmesh.new()
    loop = _rrect(a, b, rc)
    fr = [bm.verts.new((x, -1.45, za + z)) for x, z in loop]
    bk = [bm.verts.new((x, y_back, za + z)) for x, z in loop]
    n = len(loop)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((fr[i], fr[j], bk[j], bk[i]))
    bm.faces.new(fr)
    bm.faces.new(bk[::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm_ch = bmesh.new()
    C.add_cyl_axis(bm_ch, SIGHT_CHAMBER[0], SIGHT_CHAMBER[0], 2.0 * SIGHT_CHAMBER[1], center=(0.0, ya, za), axis='X', segs=40)   # 48 until the 2026-12-01 trim
    for m in list(sh.modifiers):
        sh.modifiers.remove(m)
    cuts = []
    for name, bmc in (("SightCutter", bm), ("SightChamber", bm_ch)):
        C.apply_box_uv(bmc, scale=0.45)
        me_c = bpy.data.meshes.new(name)
        bmc.to_mesh(me_c)
        bmc.free()
        me_c.materials.append(bpy.data.materials.get("PaintedMetal_VeryDark"))
        cut = bpy.data.objects.new(name, me_c)
        col.objects.link(cut)
        bo = sh.modifiers.new(name, 'BOOLEAN')
        bo.operation, bo.solver, bo.object = 'DIFFERENCE', 'EXACT', cut
        try:
            bo.material_mode = 'TRANSFER'
        except (AttributeError, TypeError):
            pass
        cuts.append(cut)
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    me = bpy.data.meshes.new_from_object(sh.evaluated_get(dg))
    old = sh.data
    for m in list(sh.modifiers):
        sh.modifiers.remove(m)
    sh.data = me
    if old.users == 0:
        bpy.data.meshes.remove(old)
    me.name = "Az_RadomeShell"
    for cut in cuts:
        me_c = cut.data
        bpy.data.objects.remove(cut, do_unlink=True)
        bpy.data.meshes.remove(me_c)
    R = d["radome_r"]
    bm = bmesh.new()
    bm.from_mesh(me)
    on_rim = lambda v: v.co.y < -0.9 and abs(math.hypot(v.co.x, v.co.y) - R) < 0.004 and abs(_rrect_sdf(v.co.x, v.co.z - za, a, b, rc)) < 0.003
    rim = [e for e in bm.edges if on_rim(e.verts[0]) and on_rim(e.verts[1])]
    nrim = len(rim)
    try:
        bmesh.ops.bevel(bm, geom=rim + list({v for e in rim for v in e.verts}), offset=0.018, offset_type='OFFSET', segments=2,
                        profile=0.5, affect='EDGES', clamp_overlap=True)
    except Exception as ex:
        nrim = "bevel failed: %s" % ex
    bm.to_mesh(me)
    bm.free()
    _smooth(sh, col, 35.0)
    wn = sh.modifiers.new("WeightedNormal", 'WEIGHTED_NORMAL')
    wn.keep_sharp = True
    return {"rim_edges": nrim, "materials": [m.name for m in me.materials]}


def build_sight(col, d):
    """The sight (owner, 2026-11-29): a drum on its own tilting subpart (AvengerSight), recessed in a
    Sentinel-style opening in the radome's front above the skirt. Two bearings in the opening's side
    walls; Sentinel's camera window x0.95 on a pad across the drum's face; capped, bolted ends."""
    for pfx in ("AzB_SightYoke", "AzB_DecalSightYoke", "AzB_SightBrg", "AzB_DecalSightBrg", "Sgt_"):
        C.clear_collection_objects(col, prefix=pfx)
    rep = _cut_radome_opening(col, d)
    ya, za = SIGHT_AXIS
    a = SIGHT_OPEN[0]
    hx, r, fl = SIGHT_HX, SIGHT_R, SIGHT_FLAT
    bm_b, bm_bk, bm_bd = bmesh.new(), bmesh.new(), bmesh.new()
    uvb = bm_bd.loops.layers.uv.verify()
    for sx in (-1, 1):   # bearings in the side walls
        C.add_cyl_axis(bm_b, 0.10, 0.10, 0.04, center=(sx * (a - 0.01), ya, za), axis='X', segs=32)
        C.add_cyl_axis(bm_bk, 0.058, 0.058, 0.006, center=(sx * (a - 0.033), ya, za), axis='X', segs=24)
        D._add_bolt_ring_decal(bm_bd, uvb, (sx * (a - 0.0315), ya, za), 0.08, 6, 0.016, axis='X-' if sx > 0 else 'X+')
    C.finalize_obj(bm_b, "AzB_SightBrg", col, "PaintedMetal_VeryDark", "AvengerAzimuth", bevel_width=0.004)
    C.finalize_obj(bm_bk, "AzB_SightBrgCaps", col, "BlackMetal", "AvengerAzimuth")
    D._new_decal_obj(bm_bd, "AzB_DecalSightBrg", col, "Decals", "AvengerAzimuth")

    bm_d, bm_k, bm_dd = bmesh.new(), bmesh.new(), bmesh.new()
    uvd = bm_dd.loops.layers.uv.verify()
    half = math.degrees(math.acos(fl / r))
    poly = [(r * math.cos(math.radians(t)), r * math.sin(math.radians(t)))
            for t in (180.0 + half + (360.0 - 2.0 * half) * k / 40 for k in range(41))]
    FL.lattice_plate(bm_d, poly, [], 2.0 * hx, FL.plane_matrix((-hx, ya, za), (0, 1, 0), (0, 0, 1), (1, 0, 0)), flange_w=0.0)
    for sx in (-1, 1):   # end caps, axle stubs into the bearings
        C.add_cyl_axis(bm_k, r - 0.055, r - 0.055, 0.016, center=(sx * (hx + 0.008), ya, za), axis='X', segs=32)
        C.add_cyl_axis(bm_k, 0.05, 0.05, 0.05, center=(sx * (hx + 0.041), ya, za), axis='X', segs=16)
        D._add_bolt_ring_decal(bm_dd, uvd, (sx * (hx + 0.0175), ya, za), r - 0.09, 8, 0.02, axis='X+' if sx > 0 else 'X-')
        for z in (-0.045, 0.045):   # on the flat beside the camera pad
            _decal(bm_dd, uvd, (sx * 0.258, ya - fl - 0.0015, za + z), "-y", 0.022, 0.022, D.UV_DEC_BOLT_4, rot=41.0 * z + 17.0 * sx)
    # Camera pad: proud of the flat by 2 mm, sunk into the drum behind, a little larger than the camera's back plate.
    C.add_box(bm_k, 0.43, 0.045, 0.244, center=(0.0, ya - fl - 0.002 + 0.0225, za))
    # Smoothing at 20 deg: the flat's 26 deg edges stay sharp, so the flat shades flat; the drum's 8 deg facets smooth.
    C.finalize_obj(bm_d, "Sgt_Drum", col, "PaintedMetal_Darker", "AvengerSight",
                   bevel_width=0.006, flat_chamfers=True, smooth_angle_deg=20.0)
    C.finalize_obj(bm_k, "Sgt_DrumCaps", col, "PaintedMetal_VeryDark", "AvengerSight", bevel_width=0.003)
    D._new_decal_obj(bm_dd, "Sgt_DecalDrum", col, "Decals", "AvengerSight")
    Mc = Matrix.Translation((0.0, ya - fl - 0.0025, za)) @ Matrix.Scale(CAM_S, 4) @ Matrix.Translation((0.0, 0.912, 1.197))
    SK.append_sentinel_objects(CAM_SET, col, "Sgt", "AvengerSight", transform_fn=lambda me, s: _xform_keep_normals(me, Mc))
    return rep


# ----------------------------------------------------------------------------- front armour
# Atlas3 X panel's top triangle (#42, recessed), outline UV points in order (se-dev-blender atlas-regions.md).
X_TRI_TOP = [(0.0858, 0.6706), (0.0873, 0.6654), (0.0909, 0.6603), (0.175, 0.5762), (0.1841, 0.5711), (0.1909, 0.5711),
             (0.2, 0.5762), (0.2841, 0.6603), (0.2877, 0.6655), (0.2887, 0.6701), (0.2887, 0.6749), (0.2855, 0.6792),
             (0.2803, 0.6817), (0.2743, 0.6828), (0.1007, 0.6828), (0.0947, 0.6817), (0.0895, 0.6792), (0.0864, 0.6749)]
# The triangle's straight edges meet at these ideal corners (base left, base right, apex); its outline's
# rounded corners lie inside them. Base edge v = 0.6828, slanted edges u + v = 0.7512 and v - u = 0.3762.
X_TRI_IDEAL = ((0.0684, 0.6828), (0.3066, 0.6828), (0.1875, 0.5637))
X_GAP = 0.04                        # m: between the triangles and from the plate's visible edges (owner, 2026-11-29)


def _x_panel(bm, uvl, o, u, v, w, t, hx, s0, s1, g=X_GAP):
    """Split X decal on a plate face: the X_TRI_TOP triangle turned to all four sides, each mapped (affine,
    by its ideal corners) onto one quarter of the face rectangle x in [-hx, hx], s in [s0, s1] cut by its
    diagonals, its straight edges inset g from the face's edges and g/2 from each diagonal."""
    A, B, sc = hx, 0.5 * (s1 - s0), 0.5 * (s0 + s1)
    (bu, bv), (ru, rv), (au, av) = X_TRI_IDEAL

    def meet(n1, c1, n2, c2):
        det = n1[0] * n2[1] - n1[1] * n2[0]
        return Vector(((c1 * n2[1] - c2 * n1[1]) / det, (n1[0] * c2 - n2[0] * c1) / det))

    def toward(p, q):   # unit normal of the line through the origin and p, on q's side
        n = Vector((-p[1], p[0])).normalized()
        return n if n.dot(q) > 0 else -n

    for P1, P2 in (((-A, B), (A, B)), ((A, B), (A, -B)), ((A, -B), (-A, -B)), ((-A, -B), (-A, B))):
        P1, P2 = Vector(P1), Vector(P2)
        no = -(P1 + P2).normalized()
        co = no.dot(P1) + g
        n1, n2 = toward(P1, P2), toward(P2, P1)
        c1, c2, ap = meet(no, co, n1, 0.5 * g), meet(no, co, n2, 0.5 * g), meet(n1, 0.5 * g, n2, 0.5 * g)
        vs = []
        for pu, pv in X_TRI_TOP:   # barycentric in the art's ideal triangle, then onto the target one
            e1, e2, q = (ru - bu, rv - bv), (au - bu, av - bv), (pu - bu, pv - bv)
            det = e1[0] * e2[1] - e1[1] * e2[0]
            al, be = (q[0] * e2[1] - q[1] * e2[0]) / det, (e1[0] * q[1] - e1[1] * q[0]) / det
            p = c1 + (c2 - c1) * al + (ap - c1) * be
            vs.append(bm.verts.new(o + u * p.x + v * (sc + p.y) + w * (t + 0.0015)))
        f = bm.faces.new(vs)
        for lp, uv in zip(f.loops, X_TRI_TOP):
            lp[uvl].uv = uv


def _plate_frame(origin, v_dir):
    u = Vector((1.0, 0.0, 0.0))
    v = Vector(v_dir).normalized()
    w = u.cross(v)
    return FL.plane_matrix(tuple(origin), tuple(u), tuple(v), tuple(w)), u, v, w


BOX_FRONT_Y = -1.30     # equipment box front face, on the old apron's foot line (owner, 2026-11-29: "not set back")
BOX_BACK_Y = -0.39      # box back face: cut 9 cm (owner, 2026-11-29) so its flange keeps 3 cm off the Y splitter's coupling
BOX_TOP_Z = -0.43       # box top: where the old front tie's underside was (the tie now sits higher)
# Side wings on the upper plate (owner, 2026-11-29, option C of three mockups): swept back from the plate's plane,
# out along the wing, the tip edge's span as fractions of the root's.
WING_SWEEP, WING_LEN, WING_TIP = 30.0, 0.24, (0.20, 0.80)


def wing_layout(lay):
    """The upper plate's side wings (owner, 2026-11-29: "short angled side wings ... trapezoidal shaped and angle back
    toward the legs, but not full reach the legs"): they stop 13 cm short of the frame legs. Each is the plate's
    thickness x cos(sweep) thick, so its front face folds off the plate's front face at the outer edge and its back
    face off the plate's back face at the back outer edge; its square-cut root end stands in the plate. The root runs
    up the plate's edge from 1 cm above the foot rail to the top corner's chamfer. Per side sx: U (out), dv (out and
    back along the wing), nf (its front face's normal), tw, P(lam, s) on its front face (lam along dv from the plate's
    edge, s up the plate as in armour_layout), the root's s span a, the tip's b, and lam_b, where the plate's back
    edge meets the wing's back face."""
    F, top, t, hw = lay["F"], lay["top"], lay["tu"], lay["hw"]
    _, _, v, w = _plate_frame(F, top - F)
    th = math.radians(WING_SWEEP)
    a = ((lay["rail_h"] - w.z * t) / v.z + 0.01, (top - F).length - 0.03)
    b = tuple(a[0] + f * (a[1] - a[0]) for f in WING_TIP)
    out = {}
    for sx in (-1, 1):
        U = Vector((sx, 0.0, 0.0))
        dv = U * math.cos(th) - w * math.sin(th)
        out[sx] = dict(U=U, dv=dv, nf=U * math.sin(th) + w * math.cos(th), tw=t * math.cos(th), a=a, b=b, v=v, w=w,
                       lam_b=t * math.sin(th), P=lambda lam, s, U=U, dv=dv: F + U * hw + w * t + v * s + dv * lam)
    return out


def _wings(bm, lay):
    """Builds both wings into bm. Returns the test for their root end faces, which stand in the plate."""
    dirs = {}
    for sx, g in wing_layout(lay).items():
        (a0, a1), (b0, b1), P = g["a"], g["b"], g["P"]
        front = [P(0.0, a0), P(0.0, a1), P(WING_LEN, b1), P(WING_LEN, b0)]
        vf = [bm.verts.new(p) for p in front]
        vb = [bm.verts.new(p - g["nf"] * g["tw"]) for p in front]
        bm.faces.new(vf)
        bm.faces.new(vb[::-1])
        for i in range(4):
            j = (i + 1) % 4
            bm.faces.new((vf[i], vb[i], vb[j], vf[j]))
        dirs[sx] = g["dv"]
    return lambda f: f.normal.dot(dirs[1 if f.calc_center_median().x > 0.0 else -1]) < -0.9


def armour_layout(d):
    """Sizes and positions shared by the armour builder and the weld and marking builders."""
    zt, zb = d["z_plate_bot"], BOX_TOP_Z
    # The upper plate runs from under the radome plate's front edge down to the middle of the box top (owner,
    # 2026-11-29: less slope; its foot was at y -0.674).
    top, F = Vector((0.0, -1.24, zt - 0.005)), Vector((0.0, 0.5 * (BOX_FRONT_Y + BOX_BACK_Y), zb))
    tu, rail_h = 0.05, 0.05
    # Width: the upper plate's visible face stays square (owner, 2026-11-29), from its foot rail's top to the top
    # flange's underside (1.7 cm below the plate's top end); the box is as wide (owner).
    _, _, v_, w_ = _plate_frame(F, top - F)
    hw = 0.5 * ((top - F).length - (rail_h - w_.z * tu) / v_.z - 0.017 / v_.z)
    # Ribs on the box, 8.25 cm deep at the flange and 2 cm at the top (owner, 2026-11-29): eight on the front and
    # back, evenly from 8.3 cm inside each corner; six on each side, 8 cm in from each end, 15 cm apart.
    yf, yb = BOX_FRONT_Y, BOX_BACK_Y
    ex = hw - 0.083
    return dict(zb=zb, top=top, F=F, tu=tu, rail_h=rail_h, hw=hw, yf=yf, yb=yb, fo=0.09, ft=0.03, cf=0.035,
                rib=[(0.0, d["z_deck"] + 0.03), (0.0825, d["z_deck"] + 0.03), (0.02, zb - 0.045), (0.0, zb - 0.045)],
                rib_x=tuple(-ex + 2.0 * ex * i / 7 for i in range(8)),
                rib_y=tuple(yf + 0.08 + (yb - yf - 0.16) * i / 5 for i in range(6)),
                gusset_x=(-(hw - 0.20), hw - 0.20))


BOX_SEAM_DZ = 0.125     # box plate seam below the box top: 9 cm under the top chamfer, 7 cm over the vents


def _box_seam(bm, uvl, lay, bev=0.005, lift=0.0015):
    """Paneling #58 seam round the equipment box, BOX_SEAM_DZ under its top, V1 up: one piece in each bay, 1 cm off
    the ribs' sides (their welds), and one round each vertical corner, over its bevel (bev, the box's bevel width)."""
    hb, yf, yb, rib_x, rib_y = lay["hw"], lay["yf"], lay["yb"], lay["rib_x"], lay["rib_y"]
    zs, hw, clr = lay["zb"] - BOX_SEAM_DZ, 0.5 * D.DECK_SEAM_W, 0.012 + 0.01
    _, sv0, _, sv1 = D.UV_DEC_SEAM_58
    Z = Vector((0.0, 0.0, 1.0))

    def strip(path):
        rows = [(p + n * lift - Z * hw, p + n * lift + Z * hw) for p, n in path]
        D._lay_strip(bm, uvl, rows, (sv0, sv1), lambda s, tot: 0.5 * s, path[0][1])

    k = 1.0 / math.cos(math.radians(22.5))      # on the bevel's edges, so the strip clears both faces by `lift`
    for sy, y0 in ((-1, yf), (1, yb)):
        nf = Vector((0.0, sy, 0.0))
        for xa, xb in zip(rib_x[:-1], rib_x[1:]):
            strip([(Vector((xa + clr, y0, zs)), nf), (Vector((xb - clr, y0, zs)), nf)])
        for sx in (-1, 1):
            ns = Vector((sx, 0.0, 0.0))
            nb = (nf + ns).normalized()
            x_end = (rib_x[-1] if sx > 0 else rib_x[0]) + sx * clr
            y_end = (rib_y[0] if sy < 0 else rib_y[-1]) + sy * clr
            path = [(Vector((x_end, y0, zs)), nf)]
            path += [(Vector((sx * (hb - bev - t), y0, zs)), nf) for t in (0.02, 0.01, 0.005)]
            path += [(Vector((sx * (hb - bev), y0, zs)), (nf + nb).normalized() * k),
                     (Vector((sx * hb, y0 - sy * bev, zs)), (ns + nb).normalized() * k)]
            path += [(Vector((sx * hb, y0 - sy * (bev + t), zs)), ns) for t in (0.005, 0.01, 0.02)]
            path.append((Vector((sx * hb, y_end, zs)), ns))
            strip(path)
    for sx in (-1, 1):
        ns = Vector((sx, 0.0, 0.0))
        for ya, yb_ in zip(rib_y[:-1], rib_y[1:]):
            strip([(Vector((sx * hb, ya + clr, zs)), ns), (Vector((sx * hb, yb_ - clr, zs)), ns)])


def build_armour(col, d):
    """Front armour and equipment box (owner, 2026-11-29). Where the apron was, a rectangular equipment box as
    wide as the armour stands on the deck from the apron's old foot (y -1.30) back towards the drums, built like
    the motor saddle (owner: no sloped armour face). The square upper plate rises from the box top, on a bolted
    foot rail, to under the radome plate's front edge: very dark metal, not paintable, bolted only where it
    fastens (foot rail, top flange), with a split X decal, and a swept side wing off each edge (wing_layout). The
    box is painted, with an access panel and a vent on each side, two vents on its front and a plate seam round it
    under its top (owner, 2026-12-01)."""
    for pfx in ("AzB_Arm", "AzB_DecalArm"):
        C.clear_collection_objects(col, prefix=pfx)
    zd, zt = d["z_deck"], d["z_plate_bot"]
    bm_p, bm_m, bm_d, bm_b = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
    uvd = bm_d.loops.layers.uv.verify()

    def plate(origin, top, hw, t, cb, ct):
        o = Vector(origin)
        L = (Vector(top) - o).length
        M, u, v, w = _plate_frame(o, Vector(top) - o)
        ring = [(-hw + cb, 0.0), (hw - cb, 0.0), (hw, cb), (hw, L - ct), (hw - ct, L), (-hw + ct, L), (-hw, L - ct), (-hw, cb)]
        ring = [p for i, p in enumerate(ring) if (Vector(p) - Vector(ring[i - 1])).length > 1e-6]
        FL.lattice_plate(bm_p, ring, [], t, M, flange_w=0.0)
        return o, u, v, w, L

    lay = armour_layout(d)
    zb, top, F, tu, rail_h, hw = (lay[k] for k in ("zb", "top", "F", "tu", "rail_h", "hw"))
    bev = 0.008
    bx = [f * hw for f in (-0.75, -0.25, 0.25, 0.75)]

    # Box, in the motor saddle's style turned the other way up: one welded box from the deck to the box top,
    # chamfered along its front and back top edges, on a bolted deck flange, with tapered stiffener ribs on every
    # face. Its back faces the drums, its flange 3 cm clear of the Y splitter's coupling.
    yf, yb, cf, fo, ft = (lay[k] for k in ("yf", "yb", "cf", "fo", "ft"))
    hb = hw
    FL.lattice_plate(bm_b, [(yf, zd), (yb, zd), (yb, zb - cf), (yb - cf, zb), (yf + cf, zb), (yf, zb - cf)], [], 2.0 * hb,
                     FL.plane_matrix((-hb, 0.0, 0.0), (0, 1, 0), (0, 0, 1), (1, 0, 0)), flange_w=0.0)
    fx = hb + fo
    FL.lattice_plate(bm_b, FL.chamfer([(-fx, yf - fo), (fx, yf - fo), (fx, yb + fo), (-fx, yb + fo)], 0.05), [], ft,
                     Matrix.Translation((0.0, 0.0, zd)), flange_w=0.0)
    # Ribs (owner, 2026-11-29: 50% deeper at the bottom, more of them, the sides as close as the front, the back
    # ribbed too).
    rib, rib_x, rib_y = lay["rib"], lay["rib_x"], lay["rib_y"]
    # The ribs are their own painted object: worn edges only on the box and its flange, and no bevel on the
    # ribs' edges against the wall and the flange (owner, 2026-11-29).
    bm_r = bmesh.new()
    for sy, y0 in ((-1, yf), (1, yb)):
        for x in rib_x:
            FL.lattice_plate(bm_r, rib, [], 0.024,
                             FL.plane_matrix((x - 0.012, y0 - sy * 0.005, 0.0), (0, sy, 0), (0, 0, 1), (1, 0, 0)), flange_w=0.0)
    for sx in (-1, 1):
        for y in rib_y:
            FL.lattice_plate(bm_r, rib, [], 0.024,
                             FL.plane_matrix((sx * (hb - 0.005), y - 0.012, 0.0), (sx, 0, 0), (0, 0, 1), (0, 1, 0)), flange_w=0.0)

    def in_box(f):
        c = f.calc_center_median()
        return c.z <= zd + ft + 1e-3 or (yf - 1e-3 <= c.y <= yb + 1e-3 and abs(c.x) <= hb + 1e-3)
    C.contact_weights(bm_r, in_box)
    mids = lambda v: [0.5 * (a + b) for a, b in zip(v, v[1:])]
    zf = zd + ft + 0.0015                                    # flange bolts, on the overhang between the ribs
    for k, x in enumerate(mids(rib_x)):
        _decal(bm_d, uvd, (x, yf - 0.5 * fo, zf), "+z", 0.03, 0.03, D.UV_DEC_BOLT_4, rot=(41.0 * k + 17.0) % 360.0)
        _decal(bm_d, uvd, (x, yb + 0.5 * fo, zf), "+z", 0.03, 0.03, D.UV_DEC_BOLT_4, rot=(29.0 * k + 73.0) % 360.0)
    for sx in (-1, 1):
        for k, y in enumerate(mids(rib_y)):
            _decal(bm_d, uvd, (sx * (hb + 0.5 * fo), y, zf), "+z", 0.03, 0.03, D.UV_DEC_BOLT_4,
                   rot=(67.0 * k + 45.0 * (sx > 0)) % 360.0)

    # Upper plate, its foot rail on the box top, a bolted top flange under the radome plate and two gussets behind it.
    o, u, v, w, L = plate(F, top, hw, tu, 0.0, 0.03)
    C.add_box(bm_m, 2.0 * hw + 0.04, 0.14, rail_h, center=(0.0, F.y - 0.07, zb + 0.5 * rail_h))
    for x in bx:
        _decal(bm_d, uvd, (x, F.y - 0.108, zb + rail_h + 0.0015), "+z", 0.026, 0.026, D.UV_DEC_BOLT_4, rot=47.0 * x + 11.0)
    C.add_box(bm_m, 2.0 * hw - 0.04, 0.16, 0.026, center=(0.0, -1.205, zt - 0.009))
    for x in bx:
        _decal(bm_d, uvd, (x, -1.165, zt - 0.0235), "-z", 0.026, 0.026, D.UV_DEC_BOLT_4, rot=37.0 * x + 90.0)
    g0 = set(bm_m.faces)
    # Each gusset's front edge runs 2 mm inside the upper plate's back face, from 0.40 m below its top to 4 mm into
    # the radome plate (its top vertex sat 7 mm behind the face, leaving a gap that widened upwards).
    lo = o + v * (L - 0.40) + w * 0.002
    hi = o + v * ((zt + 0.004 - 0.002 * w.z - o.z) / v.z) + w * 0.002
    for sx in (-1, 1):
        tri = [(lo.y, lo.z), (-0.84, zt + 0.004), (hi.y, hi.z)]
        FL.lattice_plate(bm_m, tri, [], 0.025, FL.plane_matrix((sx * (hw - 0.20) - 0.0125, 0.0, 0.0), (0, 1, 0), (0, 0, 1), (1, 0, 0)), flange_w=0.0)
    gus = set(bm_m.faces) - g0

    def mount_contact(f):
        # Rail on the box top, flange and gusset tops in the radome plate, gussets' front edges on the upper plate.
        c = f.calc_center_median()
        return c.z <= zb + 1e-3 or c.z >= zt - 1e-3 or (f in gus and abs(f.normal.dot(w)) > 0.95)
    print("ARMOUR contact faces", C.contact_weights(bm_m, mount_contact))
    # Split X on the upper plate (owner, 2026-11-29): the Atlas3 X panel's recessed top triangle (#42) turned to all
    # four sides, X_GAP between the triangles and to the face's visible edges: the plate's sides and top end inside
    # their 8 mm bevel, and the top of its foot rail.
    bm_x = bmesh.new()
    uvx = bm_x.loops.layers.uv.verify()
    rail_u = (rail_h - w.z * tu) / v.z                  # up the upper plate from its foot
    _x_panel(bm_x, uvx, o, u, v, w, tu, hw - bev, rail_u, L - bev)
    # Box sides: a slatted vent (#24) in the second bay from the front and an access panel (Atlas3 #33) in the
    # fourth, each cut to fit its bay with 1 cm either side and centred between the ribs. No labels on the panels
    # (owner, 2026-11-30, on the zone 1 markings: "I don't like any of them").
    bays, wd = mids(rib_y), rib_y[1] - rib_y[0] - 0.024 - 0.02
    hp = wd * 0.40 / 0.282
    for sx, n in ((1, "+x"), (-1, "-x")):
        xs = sx * (hb + 0.0015)
        r, up = Vector((0.0, sx, 0.0)), Vector((0.0, 0.0, 1.0))
        D._add_cut_quad(bm_x, uvx, (xs, bays[3], -0.74), r, up, wd, hp, D.UV_A3_ACCESS_33, [])
        _decal(bm_x, uvx, (xs, bays[1], -0.76), n, wd, wd * 0.36 / 0.173, D.UV_A3_VENT_24)
    # Front: the same vent in the second and sixth bays, at the side vents' height (owner, 2026-12-01).
    bays_f, wf = mids(rib_x), rib_x[1] - rib_x[0] - 0.024 - 0.02
    for x in (bays_f[1], bays_f[5]):
        _decal(bm_x, uvx, (x, yf - 0.0015, -0.76), "-y", wf, wf * 0.36 / 0.173, D.UV_A3_VENT_24)
    bm_sm = bmesh.new()
    _box_seam(bm_sm, bm_sm.loops.layers.uv.verify(), lay)
    D._new_decal_obj(bm_sm, "AzB_DecalArmSeam", col, "PanelingDarker", "AvengerAzimuth")
    print("ARMOUR width", round(2.0 * hw, 3), "upper face", round(L - rail_u - 0.017 / v.z, 3),
          "box y", (yf, yb), "box z", (round(zd, 3), zb), "upper foot y", round(F.y, 3))
    bmesh.ops.triangulate(bm_x, faces=list(bm_x.faces))
    D._new_decal_obj(bm_x, "AzB_DecalArmX", col, "Atlas3_Darker", "AvengerAzimuth")
    # Side wings, their own object: no bevel on their root ends, and none on the plate's sides, so each fold closes
    # with no groove; welds along both folds (build_welds).
    bm_w = bmesh.new()
    C.contact_weights(bm_w, _wings(bm_w, lay))
    C.finalize_obj(bm_w, "AzB_ArmWings", col, "PaintedMetal_VeryDark", "AvengerAzimuth",
                   bevel_width=0.008, flat_chamfers=True, weighted=True)
    C.contact_weights(bm_p, lambda f: abs(f.normal.x) > 0.9)
    C.finalize_obj(bm_p, "AzB_ArmPlates", col, "PaintedMetal_VeryDark", "AvengerAzimuth",
                   bevel_width=0.008, flat_chamfers=True, weighted=True)
    # Small worn edges on the box's chamfers and its deck flange (owner, 2026-11-29).
    C.finalize_obj(bm_b, "AzB_ArmBox", col, "PaintedMetal_Darker", "AvengerAzimuth",
                   bevel_width=0.005, scratched_mat="PaintedMetalScratched_Darker")
    C.finalize_obj(bm_r, "AzB_ArmRibs", col, "PaintedMetal_Darker", "AvengerAzimuth",
                   bevel_width=0.005, weighted=True)
    C.finalize_obj(bm_m, "AzB_ArmMounts", col, "PaintedMetal_VeryDark", "AvengerAzimuth",
                   bevel_width=0.004, weighted=True)
    D._new_decal_obj(bm_d, "AzB_DecalArm", col, "Decals", "AvengerAzimuth")


# ----------------------------------------------------------------------------- azimuth drives
def build_az_drives(col, d):
    """A slew drive on each rear corner of the deck: bolted base flange, chamfered gearbox and cover,
    upright finned motor with a fan cowl, terminal box and gland on its outboard side. Each sits square to
    the deck's radius, centred in its outer deck plate (owner, 2026-11-29). The gearbox's foot has no bevel and is
    welded to the flange (owner, 2026-11-29: "unnecessary chamfer ... between the body and their footing"). The
    gearbox is finished like the pod gearboxes (owner, 2026-11-29): flats on its upright edges and one flat 45 deg
    chamfer round its top, so the chamfer shades as one band; its cover follows the top face, 5 mm in. The fan cowl
    and its cap are one solid, the seam between them a decal."""
    for pfx in ("AzB_AzDrive", "AzB_DecalAzDrive"):
        C.clear_collection_objects(col, prefix=pfx)
    z0 = d["z_deck"]
    bm_g, bm_m, bm_c, bm_k = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
    bm_d, bm_e, bm_s, bm_w = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
    uvd, uve, uvs = bm_d.loops.layers.uv.verify(), bm_e.loops.layers.uv.verify(), bm_s.loops.layers.uv.verify()
    uvw = bm_w.loops.layers.uv.verify()
    bms = (bm_g, bm_m, bm_c, bm_k, bm_d, bm_e, bm_s, bm_w)
    for (cx, cy, ang), sx in zip(D.az_drive_centres(d), (1, -1)):
        n0 = [len(b.verts) for b in bms]
        FL.lattice_plate(bm_g, FL.chamfer([(cx - 0.28, cy - 0.28), (cx + 0.28, cy - 0.28), (cx + 0.28, cy + 0.28), (cx - 0.28, cy + 0.28)], 0.06),
                         [], 0.035, Matrix.Translation((0.0, 0.0, z0)), flange_w=0.0)
        sec = C.chamfered_oct(cx - 0.23, cx + 0.23, cy - 0.23, cy + 0.23, 0.07, d["pod_edge_chamfer"])
        top = C.inset_poly(sec, 0.02)
        C.add_poly_loft_z(bm_g, [(sec, z0 + 0.035), (sec, z0 + 0.21), (top, z0 + 0.23)])
        C.add_poly_loft_z(bm_g, [(C.inset_poly(top, 0.005), z0 + 0.23), (C.inset_poly(top, 0.005), z0 + 0.255)])
        C.add_cyl_axis(bm_m, 0.215, 0.215, 0.03, center=(cx, cy, z0 + 0.27), axis='Z', segs=32)
        C.add_cyl_axis(bm_m, 0.16, 0.16, 0.32, center=(cx, cy, z0 + 0.445), axis='Z', segs=32)
        for i in range(16):
            a = TAU * i / 16 + TAU / 32
            C.add_box(bm_m, 0.05, 0.014, 0.28, center=(cx + 0.18 * math.cos(a), cy + 0.18 * math.sin(a), z0 + 0.445), rot=(0.0, 0.0, a))
        C.add_lathe(bm_c, [(0.215, 0.605), (0.215, 0.705), (0.195, 0.725)], center=(cx, cy, z0), axis='Z', segs=32)
        D.ring_seam(bm_s, uvs, (cx, cy, z0), 'Z', 0.215, 0.693, 1, 32)
        tbx = cx + sx * 0.21
        C.add_box(bm_c, 0.10, 0.15, 0.13, center=(tbx, cy, z0 + 0.45))
        C.add_box(bm_c, 0.012, 0.16, 0.14, center=(tbx + sx * 0.056, cy, z0 + 0.45))
        # CAUTION MOVING PARTS on the terminal box's lid, at Keen's size (owner, 2026-12-01).
        _decal(bm_w, uvw, (tbx + sx * 0.0635, cy, z0 + 0.45), "+x" if sx > 0 else "-x", 0.112, 0.079, D.UV_A2_CMP_17)
        C.add_cyl_axis(bm_k, 0.022, 0.022, 0.05, center=(tbx, cy, z0 + 0.36), axis='Z', segs=16)
        C.add_cyl_axis(bm_k, 0.032, 0.032, 0.014, center=(tbx, cy, z0 + 0.378), axis='Z', segs=6)
        for bx, by in ((0.25, 0.12), (0.25, -0.12), (-0.25, 0.12), (-0.25, -0.12), (0.12, 0.25), (-0.12, 0.25), (0.12, -0.25), (-0.12, -0.25)):
            _decal(bm_d, uvd, (cx + bx, cy + by, z0 + 0.0365), "+z", 0.03, 0.03, D.UV_A3_RIVET_14, rot=97.0 * bx + 31.0 * by + 13.0 * sx)
        for i in range(6):
            a = TAU * i / 6
            _decal(bm_e, uve, (cx + 0.19 * math.cos(a), cy + 0.19 * math.sin(a), z0 + 0.2865), "+z", 0.022, 0.022, D.UV_DEC_BOLT_4, rot=23.0 * i)
            r = Vector((math.cos(a + TAU / 12), math.sin(a + TAU / 12), 0.0))
            t = Vector((math.sin(a + TAU / 12), -math.cos(a + TAU / 12), 0.0))
            D._add_flat_quad(bm_d, uvd, Vector((cx, cy, z0 + 0.7265)) + r * 0.115, t, r, 0.05, 0.09, D.UV_A3_VENT_24)
        rot = Matrix.Rotation(ang - (0.0 if sx > 0 else math.pi), 3, 'Z')     # local outboard (+sx) -> radially out
        for b, n in zip(bms, n0):
            b.verts.ensure_lookup_table()
            bmesh.ops.rotate(b, verts=list(b.verts[n:]), cent=(cx, cy, 0.0), matrix=rot)
    C.contact_weights(bm_g, lambda f: f.normal.z < -0.9 and abs(f.calc_center_median().z - (z0 + 0.035)) < 1e-4)
    # Smoothing at 20 deg keeps the 22.5 deg corner flats crisp (at 30 the corners shaded as rounds).
    C.finalize_obj(bm_g, "AzB_AzDriveGearbox", col, "PaintedMetal_Darker", "AvengerAzimuth",
                   bevel_width=0.008, flat_chamfers=True, weighted=True, smooth_angle_deg=20.0)
    C.finalize_obj(bm_m, "AzB_AzDriveMotor", col, "PaintedMetal_VeryDark", "AvengerAzimuth",
                   bevel_width=0.005, flat_chamfers=True)
    C.finalize_obj(bm_c, "AzB_AzDriveCowl", col, "PaintedMetal_Darker", "AvengerAzimuth",
                   bevel_width=0.008, flat_chamfers=True)
    C.finalize_obj(bm_k, "AzB_AzDriveCaps", col, "BlackMetal", "AvengerAzimuth", bevel_width=0.002)
    D._new_decal_obj(bm_d, "AzB_DecalAzDrive", col, "Atlas3_Darker", "AvengerAzimuth")
    D._new_decal_obj(bm_e, "AzB_DecalAzDriveSigns", col, "Decals", "AvengerAzimuth")
    D._new_decal_obj(bm_s, "AzB_DecalAzDriveSeams", col, "PanelingDarker", "AvengerAzimuth")
    D._new_decal_obj(bm_w, "AzB_DecalAzDriveWarn", col, "Atlas2", "AvengerAzimuth")


# ----------------------------------------------------------------------------- conduits
def _fillet(pts, r=0.06, n=6):
    """Polyline with each inner corner replaced by a quadratic arc."""
    P = [Vector(p) for p in pts]
    out = [P[0]]
    for i in range(1, len(P) - 1):
        a, b, c = P[i - 1], P[i], P[i + 1]
        p0 = b + (a - b).normalized() * min(r, 0.45 * (a - b).length)
        p2 = b + (c - b).normalized() * min(r, 0.45 * (c - b).length)
        out += [(1 - t) ** 2 * p0 + 2 * (1 - t) * t * b + t * t * p2 for t in (k / n for k in range(n + 1))]
    out.append(P[-1])
    return out


def _resample(pts, step):
    acc = [0.0]
    for a, b in zip(pts[:-1], pts[1:]):
        acc.append(acc[-1] + (b - a).length)
    L = acc[-1]
    m = max(2, int(math.ceil(L / step)))
    out, j = [], 0
    for i in range(m + 1):
        s = L * i / m
        while j < len(acc) - 2 and acc[j + 1] < s:
            j += 1
        t = (s - acc[j]) / max(acc[j + 1] - acc[j], 1e-9)
        out.append(pts[j].lerp(pts[j + 1], min(max(t, 0.0), 1.0)))
    return out, L


def _frames(pts, n0):
    """Parallel-transport frames (T, N, B) along pts, N starting from n0."""
    Ts = [(pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized() for i in range(len(pts))]
    N = Vector(n0)
    out = []
    for T in Ts:
        N = (N - T * N.dot(T)).normalized()
        out.append((T, N, T.cross(N)))
    return out


def _tube(bm, pts, frames, r, segs=16, off=None):
    # 16 sides, 22.5 degrees apart, so the 30 degree smoothing takes them (owner, 2026-11-29: 10 sides showed facets).
    rings = []
    for p, (T, N, B) in zip(pts, frames):
        c = p + (N * off if off else Vector())
        rings.append([bm.verts.new(c + (N * math.cos(TAU * k / segs) + B * math.sin(TAU * k / segs)) * r) for k in range(segs)])
    for a, b in zip(rings[:-1], rings[1:]):
        for k in range(segs):
            j = (k + 1) % segs
            bm.faces.new((a[k], a[j], b[j], b[k]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])


def _obox(bm, ctr, T, N, B, lt, ln, lb):
    M = Matrix(((T.x, N.x, B.x, ctr.x), (T.y, N.y, B.y, ctr.y), (T.z, N.z, B.z, ctr.z), (0.0, 0.0, 0.0, 1.0)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=M @ Matrix.Diagonal((lt, ln, lb, 1.0)))


def _conduit(bm_p, bm_c, path, n0, twin=True, r=0.022, clamp_every=0.22, glands=True):
    fp = _fillet(path)
    pts, L = _resample(fp, 0.02)
    fr = _frames(pts, n0)
    # The tubes take rings only at the bends' arc points and the ends (2026-12-01 trim: a ring every 2 cm on the
    # straights made 14,000 triangles); clamps still place on the dense samples.
    tf = _frames(fp, n0)
    if twin:
        for off in (-0.03, 0.03):
            _tube(bm_p, fp, tf, r, off=off)
    else:
        _tube(bm_p, fp, tf, r)
    ln, lb = (0.115, 0.06) if twin else (0.06, 0.05)
    k = int(L / clamp_every)
    for i in range(1, k + 1):
        j = int(round(len(pts) * i * clamp_every / L))
        if 3 <= j <= len(pts) - 4:
            _obox(bm_c, pts[j], *fr[j], 0.035, ln, lb)
    if glands:
        for j, s in ((0, 1.0), (-1, -1.0)):
            T, N, B = fr[j]
            _obox(bm_c, pts[j] + T * (0.02 * s), T, N, B, 0.04, ln + 0.015, lb + 0.015)
    return pts, fr


def build_conduits(col, d):
    """Twin pipes with clamp blocks and end glands (Sentinel's leg conduits): power box to each trunnion
    bearing under hangers from the plate; deck centre (Y splitter) between the drums, in a guard channel,
    up and back over the rear tie, clamped to its top, and into the converter; and a single motor feed from
    each terminal-box gland."""
    for pfx in ("AzB_Cond", "AzB_DecalCond"):
        C.clear_collection_objects(col, prefix=pfx)
    zt = d["z_plate_bot"]
    conv = bpy.data.objects["AzB_Pwr_El_PowerConverter"]          # the feeds end in it, wherever the box sits
    cv = [conv.matrix_world @ v.co for v in conv.data.vertices]
    zc, yc = min(v.z for v in cv), min(v.y for v in cv)
    box = bpy.data.objects["AzB_Pwr_El_ElecBox"]
    # Out of the box 10 cm up its side, under its HIGH VOLTAGE signs, past the box's front face, then up a 45 degree
    # offset to the run at 0.55, which reaches the bearing boss clear of the elevation shaft (owner, 2026-12-01: the
    # box came down 12 cm). The offset sits ahead of the box so it crosses no sign.
    bw = [box.matrix_world @ v.co for v in box.data.vertices]
    zs, zr, y1 = min(v.z for v in bw) + 0.1015, 0.55, min(v.y for v in bw) - 0.02
    bm_p, bm_c, bm_b, bm_f = bmesh.new(), bmesh.new(), bmesh.new(), bmesh.new()
    for sx in (-1, 1):
        path = [(sx * 0.53, 1.10, zs), (sx * 0.78, 1.10, zs), (sx * 0.78, y1, zs), (sx * 0.78, y1 - (zr - zs), zr),
                (sx * 0.78, 0.12, zr), (sx * 0.915, 0.12, zr)]
        _conduit(bm_p, bm_c, path, (0, 0, 1))
        for y in (0.94, 0.44):   # hangers from the plate, each ending in its own clamp
            z = zs if y > y1 else zr
            _obox(bm_c, Vector((sx * 0.78, y, z)), Vector((0, 1, 0)), Vector((0, 0, 1)), Vector((1, 0, 0)), 0.045, 0.13, 0.075)
            C.add_box(bm_b, 0.05, 0.012, zt - z - 0.064, center=(sx * 0.78, y, 0.5 * (zt + z + 0.064)))
            C.add_box(bm_b, 0.09, 0.07, 0.012, center=(sx * 0.78, y, zt - 0.006))
    path = [(0.0, 0.115, -0.85), (0.0, 0.50, -0.85), (0.0, 0.50, -0.01), (0.0, 0.88, -0.01), (0.0, 0.88, zc + 0.006)]
    _conduit(bm_p, bm_c, path, (1, 0, 0))
    _obox(bm_b, Vector((0.0, 0.29, -0.85)), Vector((0, 1, 0)), Vector((1, 0, 0)), Vector((0, 0, -1)), 0.30, 0.13, 0.075)
    zg = -0.8875                          # guard channel bottom; a pedestal carries it to the deck
    C.add_box(bm_b, 0.10, 0.16, zg - d["z_deck"] + 0.002, center=(0.0, 0.29, 0.5 * (zg + d["z_deck"])))
    C.add_box(bm_b, 0.18, 0.24, 0.012, center=(0.0, 0.29, d["z_deck"] + 0.006))
    C.add_box(bm_b, 0.14, 0.09, 0.04, center=(0.0, 0.5 * sum(d["x_post_y"]), -0.03))   # on the rear tie's top
    for gx in (-0.08, 0.08):     # down from the gland, back into the converter's front (under it before it came down)
        _conduit(bm_f, bm_c, [(gx, 0.53, 0.095), (gx, 0.53, 0.06), (gx, yc + 0.022, 0.06)], (1, 0, 0),
                 twin=False, r=0.016, clamp_every=10.0, glands=False)
    C.finalize_obj(bm_p, "AzB_CondPipes", col, "Metal_Dull", "AvengerAzimuth")
    C.finalize_obj(bm_c, "AzB_CondClamps", col, "PaintedMetal_VeryDark", "AvengerAzimuth", bevel_width=0.003)
    C.finalize_obj(bm_b, "AzB_CondBrackets", col, "PaintedMetal_Darker", "AvengerAzimuth",
                   bevel_width=0.003, flat_chamfers=True)
    C.finalize_obj(bm_f, "AzB_CondMotorFeed", col, "BlackMetal", "AvengerAzimuth")


def build_equipment(col, d):
    C.ensure_materials(["PaintedMetal_Darker", "PaintedMetalScratched_Darker", "PaintedMetal_VeryDark", "Metal_Dull",
                        "BlackMetal", "Emissive", "CockpitGlassOutside", "Atlas1", "Atlas3_Darker", "Decals"])
    pwr = build_power_box(col, d)
    sight = build_sight(col, d)
    build_armour(col, d)
    build_az_drives(col, d)
    build_conduits(col, d)
    C.clear_collection_objects(col, prefix="AzB_Side")   # side units removed (owner, 2026-11-29)
    return {"power_box": pwr, "radome_cut": sight}
