"""LODs for GVK_HeavyTurretMount_3x3x1 (rerunnable after the Main pipeline). Each LODn is one mesh in LODn (...):
- deck: Body's deck faces (install_sides.is_deck, clamps included) and the deck decals kept at that level
- sides: SideA_LODn, from build_sides_optionA.build() run on vanilla's own LODn (scenes KB_LOD1..3), plus the
  bay-wall decals kept at that level
- ports: Main's ports at LOD1; Gemini's reduced LOD2 ports (scene LOD_Parts, PortLOD2) further out
What each level keeps follows vanilla's platform LODs: LOD1 all decals, LOD2 lines and dark panels, LOD3 none.
LOD1's rim decals are Main's (owner, 2026-11-29), so the corner plates, the joint lines through the clamps and the
mirrored bottom deck stay at 10 m: vanilla's LOD1 rim decals (the bottom's at |u| 1.2 and 2.76) are dropped, and
Main's are moved onto LOD1's rim, which is vanilla's coarser LOD shape, 3 to 12 mm under Main's (_conform).
Distances as vanilla's platform (10 / 45 / 90 m). The decal snap runs on each LOD collection last, with lift, so
it also clears the triangles the build itself leaves too close.

    exec(open(r"<this file>").read()); keep_gemini_ports(); build_sides(); build_all()
"""
import os
import bpy, bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

REPO = os.path.abspath(globals().get("__file__") or bpy.data.filepath).rpartition(os.sep + "Source" + os.sep)[0]
TOOLS = os.path.join(REPO, "Source", "HeavyTurretMount", "tools") + "\\"
SNAP = os.path.join(os.path.expanduser("~"), ".agents", "skills", "se-dev-blender", "scripts", "decal_snap.py")
SUB = "GVK_HeavyTurretMount_3x3x1"
PORT_MATS = ("PaintedMetal_Yellow", "Metal_Dull", "Conveyor_Yellow")
PORTS_MAIN = ("PortTop_section_1", "PortBottom_section_2")
DECK_DECALS = {1: None, 2: ("Atlas4_Colorable", "Atlas3_Darker"), 3: ()}     # None: all of them
BAY = {1: ("panel_line", "tabs"), 2: ("panel_line",), 3: ()}
DIST = {1: 10, 2: 45, 3: 90}
MAIN_RIM = (1,)          # levels whose rim decals are Main's
RIM_Z = 1.0              # rim decal faces: every corner at |z| >= RIM_Z, not deck (no decal face crosses it)


def _load(name):
    ns = {"__name__": name, "__file__": TOOLS + name + ".py"}
    exec(open(TOOLS + name + ".py").read(), ns)
    return ns


def keep_gemini_ports():
    """Once: copy the port faces of Gemini's LOD2 mesh into scene LOD_Parts before it is rebuilt."""
    sc = bpy.data.scenes.get("LOD_Parts") or bpy.data.scenes.new("LOD_Parts")
    ins = _load("install_sides")
    made = {}
    for n in (2,):
        name = "PortLOD%d" % n
        if bpy.data.objects.get(name):
            made[name] = "kept"
            continue
        src = bpy.data.objects["%s_LOD%d" % (SUB, n)]
        bm = ins["bm_with_cn"](src)
        names = [m.name for m in src.data.materials]
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if names[f.material_index] not in PORT_MATS], context="FACES")
        ob = bpy.data.objects.new(name, bpy.data.meshes.new(name))
        sc.collection.objects.link(ob)
        ins["write_back"](ob, bm, list(src.data.materials))
        bm.free()
        made[name] = len(ob.data.polygons)
    return made


def build_sides():
    b = _load("build_sides_optionA")
    out = {}
    for n in (1, 2, 3):
        ob, _ = b["build"]("KB_LOD%d" % n, "SideA_LOD%d" % n, **(b["LOD3"] if n == 3 else {}))
        out[ob.name] = (len(ob.data.polygons), len(b["FOLDS"]), len(b["SHEARS"]))   # faces, folds, sheared lines
    return out


def _new_bm():
    bm = bmesh.new()
    bm.loops.layers.uv.new("UVMap")
    bm.loops.layers.float_vector.new("_cn")
    return bm


def _add(dst, mats, src, src_mats):
    """Append world-space bmesh src (with '_cn') into dst, remapping materials by name onto mats."""
    names = [m.name for m in mats]
    remap = []
    for m in src_mats:
        if m.name not in names:
            mats.append(m)
            names.append(m.name)
        remap.append(names.index(m.name))
    for f in src.faces:
        f.material_index = remap[f.material_index]
    tmp = bpy.data.meshes.new("_tmp_lod")
    src.to_mesh(tmp)
    if tmp.uv_layers:
        tmp.uv_layers[0].name = "UVMap"
    dst.from_mesh(tmp)
    bpy.data.meshes.remove(tmp)
    return len(src.faces)


def _part(ins, ob, keep):
    bm = ins["bm_with_cn"](ob)
    names = [m.name for m in ob.data.materials]
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(f, names[f.material_index])], context="FACES")
    return bm


def _bvh(bm, opaque):
    """BVH of the faces of world-space bmesh bm for which opaque(face) holds."""
    fs = [f for f in bm.faces if opaque(f)]
    vi = {}
    for f in fs:
        for v in f.verts:
            vi.setdefault(v, len(vi))
    return BVHTree.FromPolygons([v.co.copy() for v in vi], [[vi[v] for v in f.verts] for f in fs])


def _samples(f):
    c = f.calc_center_median()
    vs = [v.co for v in f.verts]
    return [c] + [c + (p - c) * 0.96 for p in vs] + [c + ((p + q) / 2 - c) * 0.96 for p, q in zip(vs, vs[1:] + vs[:1])]


def _conform(bm, src, dst, clear=0.001, diag=0.0035, passes=8):
    """Move every vertex of decal bmesh bm from surface src onto surface dst (BVHs), at the same distance off it,
    along the average normal of its faces (or to dst's nearest point where that ray finds nothing). Main's decals
    wrap its 9.6 mm edge bevels, and LOD1's edges are sharp, so a face moved across one cuts through the corner:
    then its corners stand further off until every part of it clears dst by `clear`. A diagonal face (a bevel
    piece, now over a sharp corner) gets `diag`: the decal snap can't guard it, since neither face of the corner
    is within 45 degrees of it, and out there the game moves vertices by up to 1.5 mm on each side. Returns
    (vertices left in place, faces still short of their clearance)."""
    bm.normal_update()
    vn = {v: sum((f.normal for f in v.link_faces), Vector()).normalized() for v in bm.verts}
    miss = 0
    for v, n in vn.items():
        a = src.ray_cast(v.co + n * 0.02, -n, 0.05)
        gap = a[3] - 0.02 if a[0] is not None else 0.0015
        b = dst.ray_cast(v.co + n * 0.03, -n, 0.06)
        if b[0] is None:
            b = dst.find_nearest(v.co, 0.03)
        if b[0] is None:
            miss += 1
            continue
        v.co = b[0] + n * gap
    low = []
    for _ in range(passes):
        bm.normal_update()
        push = {}
        low = []
        for f in bm.faces:
            nf = f.normal
            need = diag if max(abs(nf.x), abs(nf.y), abs(nf.z)) < 0.9 else clear
            g = min((h[3] - 0.02 for h in (dst.ray_cast(p + nf * 0.02, -nf, 0.05) for p in _samples(f))
                     if h[0] is not None), default=None)
            if g is not None and g < need:
                low.append(f)
                for v in f.verts:
                    push[v] = max(push.get(v, 0.0), need - g + 0.0002)
        if not push:
            break
        for v, d in push.items():
            v.co += vn[v] * d
    return miss, len(low)


def _rim_decals(ins):
    """Main's rim decals as one world-space bmesh, and its materials. They are cut at the deck edge, where LOD1's
    rim steps down from the deck, so no face bridges the step."""
    is_deck = ins["is_deck"]
    rim = lambda f: all(abs(v.co.z) >= RIM_Z for v in f.verts) and not is_deck([v.co for v in f.verts])
    out, mats = _new_bm(), []
    for o in list(bpy.data.collections["Main (%s)" % SUB].objects):
        if o.type == "MESH" and o.name.startswith("Decals_"):
            bm = _part(ins, o, lambda f, m: rim(f))
            if bm.faces:
                _add(out, mats, bm, list(o.data.materials))
            bm.free()
    for a in (0, 1):
        for s in (1, -1):
            co, no = Vector(), Vector()
            co[a], no[a] = s * ins["DECK_EDGE"], 1.0
            bmesh.ops.bisect_plane(out, geom=out.verts[:] + out.edges[:] + out.faces[:], dist=1e-5,
                                   plane_co=co, plane_no=no)
    return out, mats


def build_lod(n, ins, bay):
    is_deck = ins["is_deck"]
    deck = lambda f, m: is_deck([v.co for v in f.verts])
    decal = lambda m: m.startswith(ins["DECAL_PREFIXES"])
    main_rim = n in MAIN_RIM
    dst, mats, rep = _new_bm(), [], {}
    srcs = [("deck", bpy.data.objects["Body"], deck)]
    keep = DECK_DECALS[n]
    for o in bpy.data.collections["Main (%s)" % SUB].objects:
        if o.type == "MESH" and o.name.startswith("Decals_"):
            srcs.append((o.name, o, lambda f, m: deck(f, m) and (keep is None or m in keep)))
    # With Main's rim decals, vanilla's LOD rim decals go
    side_rim = lambda f, m: decal(m) and all(abs(v.co.z) >= RIM_Z for v in f.verts) and not deck(f, m)
    srcs.append(("sides", bpy.data.objects["SideA_LOD%d" % n], lambda f, m: not (main_rim and side_rim(f, m))))
    ports = PORTS_MAIN if n == 1 else ("PortLOD2",)      # Gemini's LOD3 port is 2 cm short of the deck opening
    srcs += [(p, bpy.data.objects[p], lambda f, m: True) for p in ports]
    for label, ob, test in srcs:
        bm = _part(ins, ob, test)
        if bm.faces:
            rep[label] = _add(dst, mats, bm, list(ob.data.materials))
        bm.free()
    for piece in BAY[n]:
        pbm, mat = bay["piece_bm"](piece, "UVMap")
        cnl = pbm.loops.layers.float_vector.new("_cn")
        pbm.normal_update()
        for f in pbm.faces:
            f.material_index = 0
            for l in f.loops:
                l[cnl] = f.normal
        rep["bay " + piece] = _add(dst, mats, pbm, [mat])
        pbm.free()
    if main_rim:
        names = [m.name for m in mats]
        here = _bvh(dst, lambda f: not decal(names[f.material_index]))
        mb, mm = _new_bm(), []
        for o in list(bpy.data.collections["Main (%s)" % SUB].all_objects):   # _add makes and removes meshes
            if o.type == "MESH":
                bm = _part(ins, o, lambda f, m: not decal(m))
                if bm.faces:
                    _add(mb, mm, bm, list(o.data.materials))
                bm.free()
        main = _bvh(mb, lambda f: True)
        mb.free()
        rb, rmats = _rim_decals(ins)
        rep["rim decals missed"] = _conform(rb, main, here)
        rep["rim decals"] = _add(dst, mats, rb, rmats)
        rb.free()
    ob = bpy.data.objects["%s_LOD%d" % (SUB, n)]
    ins["write_back"](ob, dst, mats)
    dst.free()
    bpy.data.collections["LOD%d (%s)" % (n, SUB)].seut.lod_distance = DIST[n]
    return len(ob.data.polygons), rep


def build_all(snap=True):
    ins = _load("install_sides")
    bay = _load("build_bay_decals")
    out = {n: build_lod(n, ins, bay) for n in (1, 2, 3)}
    if snap:
        ds = {"__name__": "decal_snap"}
        exec(open(SNAP).read(), ds)
        for n in (1, 2, 3):
            # LOD1's rim edges are sharp, where the 2.9 mm grid needs more room than the default 4 passes give
            out["snap LOD%d" % n] = ds["snap"](bpy.data.collections["LOD%d (%s)" % (n, SUB)],
                                               passes=8 if n in MAIN_RIM else 4, lift=True)
    return out
