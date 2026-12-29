"""Build stages BS1 to BS3 for the frozen Avenger (stage 10; an editor; se-dev-blender block-scenes.md, "Designing the
stages"). One mesh per stage, GVK_AvengerTurret_BSn in BSn (GVK_AvengerTurret), in block space, guns at rest.

- Plinth: BS1 and BS2 are the Heavy Turret Mount's own stages (vanilla's platform stages cut to 3 x 3 cells,
  HeavyTurretMount/tools/build_stages.py), moved down to the plinth cell. BS3 is the plinth's finished model in
  Construction, its Atlas4 lines in Atlas4_Chrome, other decals dropped (as the mount's BS3).
- Head: low-poly proxies of the finished parts in Construction, read from the last builder output
  (AvengerTurret_before_freeze.blend), where every part sits in block space at rest. The X-frame legs, the azimuth
  drives, the gun pods and, from BS2, every mechanism are their own meshes (their bevels are modifiers there, so the
  base mesh is the crisp shape; owner, 2026-12-02: the legs' X should show, and hulls of the drives and pods read as
  blobs). Convex hulls stand in for the elevation motor's finned frame, the rotors, the muzzle blocks and the clamps,
  and frame the BS1 shells. A framed part is its hull with each face inset to a strip frame and
  solidified (ThorTurret/tools/build_stages.py's helpers).
  Load path in every stage: slew race -> turntable -> X-frame legs -> radome plate; legs -> bearing housing ->
  cross shaft -> collars and feed plates -> pods -> mantlets -> rotors -> barrels.
  - BS1: the two X-frame legs with their feet and top caps; frames over the turntable (spokes under its top),
    plate, radome, pods, mantlets and barrels; solid race, bearing housing, shaft, collars, feed plates, rotors and
    muzzle blocks.
  - BS2: turntable and plate solid; between the legs the mechanisms appear as solids: ammo drums on their saddles,
    the elevation motor on its saddle, the power box and converter, the azimuth drives (gearbox and motor can), the
    Y-split feed, the front arm box, the side braces; pods and mantlets solid; six barrels and their clamps.
  - BS3: radome solid but for its dome, which stays open frame; the drives' fins, cowls and caps, the pods' armour
    and fittings, chute, drum hatch, front arm plates, sight drum and bearing, flash hiders.

    blender -b AvengerTurret_before_freeze.blend --python tools/build_stages.py [-- <stage> ...]

It reads the parts there, then opens AvengerTurret.blend, writes the named stage meshes or all three, snaps BS3's
decals and saves. Running it again replaces the stage meshes. The mount's stages 1 and 2 have since dropped its side
ports (hub GVK-Settings#745), which the Avenger has: rebuild its BS1 and BS2 only with ports put back.
"""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "builders"))
import common as C   # noqa: E402

SRC = os.path.join(C.REPO_DIR, "Source")
H = {"__name__": "stages_hurricane"}
exec(open(os.path.join(SRC, "ThorTurret", "tools", "build_stages.py"), encoding="utf-8").read(), H)
H["pose"] = lambda o: o.matrix_world            # the freeze file holds every part in block space at rest
L = H["L"]
HTM = os.path.join(SRC, "HeavyTurretMount", "GVK_HeavyTurretMount_3x3x1.blend")
HTM_SUB = "GVK_HeavyTurretMount_3x3x1"
P = "GVK_AvengerTurret"
PLINTH = Matrix.Translation((0.0, 0.0, -2.5))   # the mount is one cell centred on 0; the plinth is the bottom cell
PANEL = (1.5, 1.5, 1.2)
SNAP = os.path.join(os.path.expanduser("~"), ".agents", "skills", "se-dev-blender", "scripts", "decal_snap.py")
BS3_MAP = {"Atlas4_Colorable": "Atlas4_Chrome", "Atlas4_Darker": "Atlas4_Chrome"}
DEC = {"DECAL", "DECAL_NOPREMULT", "DECAL_CUTOUT"}


# --- proxies from the finished parts ---
def pts_of(names, keep=lambda p: True):
    out = []
    for n in names:
        o = bpy.data.objects[n]
        out += [p for p in (o.matrix_world @ v.co for v in o.data.vertices) if keep(p)]
    return out


def hullp(pts, merge_dist=0.10):
    """Convex hull of the points, corners closer than merge_dist merged, coplanar faces joined (as H.hull)."""
    bm = H["_hull_of"](pts)
    for _ in range(2):
        groups = []
        for v in sorted((v.co.copy() for v in bm.verts), key=lambda c: (c.x, c.y, c.z)):
            g = next((g for g in groups if (g[0] / len(g[1]) - v).length < merge_dist), None)
            if g:
                g[0] += v
                g[1].append(v)
            else:
                groups.append([v.copy(), [v]])
        bm.free()
        bm = H["_hull_of"]([g[0] / len(g[1]) for g in groups])
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(1.0), verts=bm.verts[:], edges=bm.edges[:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm


def hull(names, keep=lambda p: True, merge_dist=0.10):
    return hullp(pts_of(names, keep), merge_dist)


def side(sx):
    return lambda p: p.x * sx > 0.0


def islands(name):
    """World-space vertex lists of the object's connected pieces."""
    o = bpy.data.objects[name]
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.transform(o.matrix_world)
    seen, out = set(), []
    for v0 in bm.verts:
        if v0 in seen:
            continue
        stack, grp = [v0], []
        seen.add(v0)
        while stack:
            v = stack.pop()
            grp.append(v.co.copy())
            for e in v.link_edges:
                w = e.other_vert(v)
                if w not in seen:
                    seen.add(w)
                    stack.append(w)
        out.append(grp)
    bm.free()
    return out


def real(name, keep=lambda g: True):
    """The part's own base mesh in block space, only the connected pieces keep(vertex list) picks."""
    o = bpy.data.objects[name]
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.transform(o.matrix_world)
    seen, drop = set(), []
    for v0 in bm.verts:
        if v0 in seen:
            continue
        stack, grp = [v0], []
        seen.add(v0)
        while stack:
            v = stack.pop()
            grp.append(v)
            for e in v.link_edges:
                w = e.other_vert(v)
                if w not in seen:
                    seen.add(w)
                    stack.append(w)
        if not keep([v.co for v in grp]):
            drop += grp
    bmesh.ops.delete(bm, geom=drop, context="VERTS")
    return bm


def lo_hi(pts):
    return (Vector([min(p[i] for p in pts) for i in range(3)]), Vector([max(p[i] for p in pts) for i in range(3)]))


def radome(sides=16):
    """The radome as a 16-sided loft through the outer profile of its shell (the shell's own hull has 400 faces, all
    too narrow to frame): rings at the skirt, the wall, the seam where the dome starts, two dome bands and a crown
    cap. Returns the solid and the seam height."""
    prof = {}
    for p in pts_of(("Az_RadomeShell",)):
        z = round(p.z, 3)
        prof[z] = max(prof.get(z, 0.0), math.hypot(p.x, p.y))
    zs = sorted(prof)
    env = [(z, prof[z]) for i, z in enumerate(zs) if prof[z] >= max(prof[w] for w in zs[i:]) - 1e-3]  # outer line
    r_skirt = env[0][1]
    wall = [(z, r) for z, r in env if r < r_skirt - 0.01]
    seam = max(z for z, r in wall if r >= wall[0][1] - 1e-3)
    top = env[-1][0]

    def r_at(z):
        for (za, ra), (zb, rb) in zip(env, env[1:]):
            if za <= z <= zb:
                return ra + (rb - ra) * (z - za) / (zb - za)
    levels = [env[0][0], max(z for z, r in env if r >= r_skirt - 1e-3), wall[0][0], seam,
              seam + 0.55 * (top - seam), seam + 0.92 * (top - seam)]
    return H["loft"]([(H["ring"](sides, r_at(z)), z) for z in levels]), seam


def head(n):
    merge, framed, box, cyl, loft, ring = H["merge"], H["framed"], H["box"], H["cyl"], H["loft"], H["ring"]
    bm = bmesh.new()
    merge(bm, H["annulus"](32, 2.45, 2.81, -1.30, -1.24))                      # slew race on the plinth top
    coin = loft([(ring(24, 2.74), -1.26), (ring(24, 2.74), -1.07)])
    if n == 1:
        merge(bm, framed(coin))
        for k in range(8):                  # spokes under the framed top: the body stands on them
            a = math.radians(22.5 + 45 * k)
            merge(bm, H["beam"]((0.3 * math.cos(a), 0.3 * math.sin(a)), (2.68 * math.cos(a), 2.68 * math.sin(a)),
                                0.12, -1.17, -1.07))
        merge(bm, loft([(ring(12, 0.45), -1.26), (ring(12, 0.45), -1.07)]))
    else:
        merge(bm, coin)

    # body: the two X-frame legs, their feet and top caps, whole in every stage
    merge(bm, real("AzB_XFrame"))
    merge(bm, real("AzB_XFrameBase"))
    merge(bm, cyl("X", 16, [(-1.21, 0.465), (1.21, 0.465)], (0.0, 0.0, 0.295)))          # bearing housing
    merge(bm, cyl("X", 12, [(-1.53, 0.18), (1.53, 0.18)], (0.0, 0.0, 0.30)))              # cross shaft
    plate = hull(("Az_Plate",))
    merge(bm, framed(plate, pitch=PANEL) if n == 1 else plate)
    dome, seam = radome()
    if n < 3:
        merge(bm, framed(dome, pitch=PANEL))
    else:
        merge(bm, framed(dome, lambda f: f.calc_center_median().z > seam))

    for sx, s in ((1, "L"), (-1, "R")):
        if n == 1:
            merge(bm, hull(("El%s_TrunnionCollar" % s, "El%s_FeedPlate" % s)))
        else:
            merge(bm, real("El%s_TrunnionCollar" % s))
            merge(bm, real("El%s_FeedPlate" % s))
        if n == 1:
            merge(bm, framed(hull(("El%s_GunPod" % s,), merge_dist=0.02), pitch=PANEL))
            merge(bm, framed(hull(("El%s_Mantlet" % s,))))
        else:
            merge(bm, real("El%s_GunPod" % s))
            merge(bm, real("El%s_Mantlet" % s))
        if n == 3:
            merge(bm, real("El%s_PodArmour" % s))
            merge(bm, real("El%s_PodFittings" % s))
        merge(bm, hull(("Sp%s_Sp_Rotor" % s, "Sp%s_Carrier" % s, "Sp%s_CarrierSteel" % s)))
        merge(bm, hull(("Sp%s_Sp_MuzzleBlock" % s,)))
        bl, bh = lo_hi(pts_of(("Sp%s_Sp_Barrels" % s,)))
        c = ((bl.x + bh.x) / 2, 0.0, (bl.z + bh.z) / 2)
        if n == 1:
            merge(bm, framed(cyl("Y", 6, [(-3.62, 0.24), (-0.88, 0.24)], c), pitch=(1.5, 1.0, 1.5)))
        else:
            for g in islands("Sp%s_Sp_Barrels" % s):
                gl, gh = lo_hi(g)
                merge(bm, cyl("Y", 8, [(gl.y, (gh.x - gl.x) / 2), (gh.y, (gh.x - gl.x) / 2)],
                              ((gl.x + gh.x) / 2, 0.0, (gl.z + gh.z) / 2)))
            for g in islands("Sp%s_Sp_Clamps" % s):
                if len(g) >= 8:
                    merge(bm, hullp(g, 0.03))
        if n == 3:
            for g in islands("Sp%s_Sp_FlashHiders" % s):
                if len(g) >= 8:
                    merge(bm, hullp(g, 0.03))

    if n >= 2:
        merge(bm, hull(("AzB_MotorFrame",), merge_dist=0.03))       # its own mesh is 2,288 triangles of fins
        for name in ("AzB_DrumL", "AzB_DrumR", "AzB_DrumSaddles", "AzB_MotorCowl", "AzB_MotorTermBox", "AzB_MotorSaddle",
                     "AzB_Pwr_El_ElecBox", "AzB_Pwr_El_PowerConverter", "AzB_YSplitCoupling", "AzB_YSplitJunction",
                     "AzB_YSplitArms", "AzB_ArmBox"):
            merge(bm, real(name))
        merge(bm, real("AzB_AzDriveGearbox"))
        merge(bm, real("AzB_AzDriveMotor", lambda g: len(g) >= 32))     # flange and can; the fins come in BS3
        merge(bm, real("AzB_BraceFrame", lambda g: max(abs(p.x) for p in g) > 1.1))
    if n == 3:
        for name in ("AzB_ChuteDuct", "AzB_DrumHatch", "AzB_ArmPlates", "AzB_ArmMounts", "AzB_ArmWings", "AzB_ArmRibs",
                     "AzB_Pwr_El_ElecFins", "Sgt_Drum", "Sgt_DrumCaps", "AzB_SightBrg"):
            merge(bm, real(name))
        merge(bm, real("AzB_AzDriveMotor", lambda g: len(g) < 32))
        merge(bm, real("AzB_AzDriveCowl"))
        merge(bm, real("AzB_AzDriveCaps"))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    return bm


def flat(bm):
    """(co, polys) as plain tuples, material left for the target file."""
    co, polys = H["to_part"](bm, None)
    return [tuple(c) for c in co], [(vs, uv, [tuple(x) for x in ns], None) for vs, uv, ns, _ in polys]


# --- in AvengerTurret.blend ---
def linked(name):
    m = next((m for m in bpy.data.materials if m.name == name and m.library), None)
    if m is None:
        with bpy.data.libraries.load(C.MATERIALS_BLEND, link=True) as (src, dst):
            dst.materials = [name]
        m = next(m for m in bpy.data.materials if m.name == name and m.library)
    return m


def plinth_vanilla(n):
    """The mount's stage n, moved to the plinth cell, its materials the library's."""
    name = "%s_BS%d" % (HTM_SUB, n)
    with bpy.data.libraries.load(HTM, link=False) as (src, dst):
        dst.objects = [name]
    o = dst.objects[0]
    me = o.data
    co, polys = L["extract"](me, range(len(me.polygons)), PLINTH @ o.matrix_world)
    polys = [(vs, uv, ns, linked(m.name.split(".")[0]) if m else linked("Construction")) for vs, uv, ns, m in polys]
    mats = list(me.materials)
    bpy.data.objects.remove(o)
    if me.users == 0:
        bpy.data.meshes.remove(me)
    for m in mats:
        if m and m.users == 0 and not m.library:
            bpy.data.materials.remove(m)
    return co, polys


def plinth_bs3():
    """The plinth's finished model: opaque faces in Construction, Atlas4 lines in Atlas4_Chrome, the rest dropped.
    The deck screen is left out and the trough floor closed over it."""
    col = next(c for c in bpy.data.collections if c.name == "Main (%s)" % P)
    parts, con, hole = [], linked("Construction"), L["rim"](P)
    for o in sorted((o for o in col.all_objects if o.type == "MESH"
                    and o.name not in (L["POCKET"], L["SCREEN"])), key=lambda o: o.name):
        me = o.data
        names = [m.name.split(".")[0] if m else "" for m in me.materials]
        tech = [getattr(m.seut, "technique", "") if m else "" for m in me.materials]
        keep = [p.index for p in me.polygons if p.material_index < len(names)
                and (tech[p.material_index] not in DEC or names[p.material_index] in BS3_MAP)]
        if not keep:
            continue
        co, polys = L["extract"](me, keep, H["world"](o) if "world" in H else o.matrix_world)
        if o.name == "Base_PlinthBody" and hole:
            L["close_hole"](co, polys, hole)
        out = []
        for vs, uv, ns, m in polys:
            nm = m.name.split(".")[0] if m else ""
            out.append((vs, uv, ns, linked(BS3_MAP[nm]) if nm in BS3_MAP else con))
        parts.append((co, out))
    return parts


def write(n, plinth, head_part):
    con = linked("Construction")
    hco, hpolys = head_part
    hpolys = [(vs, uv, [Vector(x) for x in ns], con) for vs, uv, ns, _ in hpolys]
    name = "%s_BS%d" % (P, n)
    me = L["make_mesh"](name + "_new", plinth + [([Vector(c) for c in hco], hpolys)])
    col = bpy.data.collections["BS%d (%s)" % (n, P)]
    ob = bpy.data.objects.get(name)
    if ob is None:
        ob = bpy.data.objects.new(name, me)
        col.objects.link(ob)
    else:
        old = ob.data
        ob.data = me
        if old.users == 0:
            bpy.data.meshes.remove(old)
    me.name = name
    xs, ys, zs = ([v.co[i] for v in me.vertices] for i in range(3))
    return dict(tris=sum(len(p.vertices) - 2 for p in me.polygons), head=L["tris"](hpolys),
                bounds=[round(min(xs), 2), round(max(xs), 2), round(min(ys), 2), round(max(ys), 2),
                        round(min(zs), 2), round(max(zs), 2)])


if __name__ == "__main__":
    stages = [int(a) for a in sys.argv[sys.argv.index("--") + 1:]] if "--" in sys.argv else [1, 2, 3]
    heads = {}
    for n in stages:
        bm = head(n)
        heads[n] = flat(bm)
        bm.free()
    bpy.ops.wm.open_mainfile(filepath=C.BLEND_PATH)
    rep = {}
    for n in stages:
        plinth = plinth_bs3() if n == 3 else [plinth_vanilla(n)]
        rep[n] = write(n, plinth, heads[n])
    ds = {"__name__": "decal_snap"}
    exec(open(SNAP, encoding="utf-8").read(), ds)
    rep["snap BS3"] = ds["snap"](bpy.data.collections["BS3 (%s)" % P], lift=True)
    for k, v in rep.items():
        print("BS", k, v)
    bpy.ops.wm.save_mainfile()
    print("SAVED", bpy.data.filepath)
