"""Build the GVK 480 mm heavy cannon round (r3): two SEUT scenes from one design, save the .blend, render reviews.
blender -b --python build_shell.py -- <out.blend> <render_dir> <render_prefix> [<vanilla LargeCalibreShell.blend>]

- GVK_480mmShell (id kept): the cartridge, the magazine's item model. A grey paintable Keen-style case (rim, extractor
  groove, yellow stripe, dark grip band, vents, clips, seams, primer) with the projectile seated in its mouth. Built at
  the in-flight projectile's scale, then scaled by CART_S. The item's SBC DefaultColor paints the case olive drab, so
  its nose is the unpaintable PaintedMetal_Darker; paint_preview.py shows the paint in renders.
- GVK_480mmProjectile: the projectile alone, WeaponCore's in-flight model (AmmoGraphics.ModelName). Concept 2,
  "Finned slug", without its tail disc: stubby finned tail, dark body, bright rings, one yellow band, grey cone nose.
  Widest point 0.283 m across the fins (driving ring 0.275 m), inside the Thor's 0.30 m bore.
Axis = Blender +Y (game forward), nose at +Y; each model centred on its own length."""
import math
import os
import sys

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

args = sys.argv[sys.argv.index("--") + 1:]
out_blend, render_dir, prefix = args[:3]
VANILLA = args[3] if len(args) > 3 else None
MOD = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "Content"))
THOR_BARREL = os.path.join(MOD, "Models", "GVK_ThorTurret", "GVK_ThorTurret_Barrel_1.mwm")
RK = 0.145 / 0.205              # concept radius to metres: rings 0.29 m across
SP = 1.10 / 1.43                # concept length to metres: projectile 1.10 m long
DS = 1.3                        # decal size vs the vanilla Artillery shell
UVPM = 2.5                      # UV per metre on the tiling metals
DL = 0.0015                     # decal offset
CART_S = 1.3                    # the item model's size against the in-flight projectile (owner, 2026-12-23)
FIN_ANGLES = [math.radians(a) for a in (45, 135, 225, 315)]
FIN_SECT = [(0.115, 0.020), (0.200, 0.020), (0.200, 0.240), (0.170, 0.300), (0.115, 0.300)]   # (r, z) concept units
FIN_T = 0.018

# ---------- profiles: (r, y from the base, material of the next segment, fillet), metres ----------
CONCEPT = [
    (0.000, 0.000, "body", 0), (0.140, 0.000, "body", 0.008),                                  # flat base
    (0.140, 0.100, "body", 0.012), (0.190, 0.260, "body", 0.012),                              # stubby tail, shoulder
    (0.190, 0.550, "ring", 0.001), (0.1942, 0.552, "ring", 0.001), (0.1942, 0.574, "ring", 0.001),  # driving ring:
    (0.190, 0.576, "body", 0.001),                                                                  # 20 mm, 3 mm proud
    (0.190, 0.700, "ring", 0), (0.190, 0.713, "body", 0),                                           # rib: 10 mm, flush
    (0.190, 0.875, "band", 0), (0.190, 0.904, "body", 0),                                           # yellow band: 22 mm, flush
    (0.190, 1.000, "nose", 0.004), (0.120, 1.220, "nose", 0.010), (0.0386, 1.400, "tip", 0.002),
    (0.025, 1.430, "tip", 0.008), (0.000, 1.430, "tip", 0),
]
PROJ = [(r * RK, z * SP, m, f * RK) for r, z, m, f in CONCEPT]
L_PROJ = 1.43 * SP
Y_RING = 0.550 * SP              # the driving ring's aft edge: where the case mouth sits
R_BODY = 0.190 * RK

L_CASE = 0.970                   # base to mouth (neck 0.17 m)
R_CASE = 0.168                   # bottleneck body: 0.336 m across
R_GRIP = R_CASE + 0.006          # grip band 6 mm proud
R_NECK = 0.140                   # neck sleeve: 5.6 mm of wall over the projectile body
Y_SHOULDER = (0.660, 0.800)      # shoulder: body edge, neck edge (14 cm); body 0.66 m
Y_GRIP = (0.323, 0.423)
# machined base face (y into the case), after the vanilla Artillery base: grooves, a shiny inlay ring, a recessed primer
BASE = [
    (0.000, 0.004, "ring", 0), (0.022, 0.004, "grip", 0),                                # firing contact, 4 mm deep
    (0.022, 0.012, "grip", 0), (0.027, 0.012, "grip", 0), (0.027, 0.000, "grip", 0),     # groove round it
    (0.048, 0.000, "grip", 0), (0.048, 0.007, "case", 0),                                # dark primer collar
    (0.062, 0.007, "case", 0), (0.065, 0.000, "case", 0),                                # recessed ring, chamfer out
    (0.072, 0.000, "case", 0), (0.072, 0.003, "case", 0),                                # bolt track, 3 mm deep
    (0.098, 0.003, "case", 0), (0.098, 0.000, "case", 0),
    (0.102, 0.000, "case", 0), (0.102, 0.006, "case", 0), (0.106, 0.006, "ring", 0),     # groove
    (0.106, 0.000, "ring", 0), (0.120, 0.000, "case", 0),                                # shiny inlay ring
    (0.120, 0.006, "case", 0), (0.124, 0.006, "case", 0), (0.124, 0.000, "case", 0),     # groove
]
BASE_LO = [(0.000, 0.000, "case", 0)]                                                     # LOD2/3: flat
Y_BOLTS, R_BOLTS = 0.003, 0.085
CASE = [
    (R_CASE, 0.000, "case", 0.004), (R_CASE, 0.032, "case", 0.004),                                 # rim
    (0.145, 0.040, "case", 0.003), (0.145, 0.060, "case", 0.003), (R_CASE, 0.070, "case", 0.003),  # extractor groove
    (R_CASE, 0.125, "stripe", 0), (R_CASE, 0.150, "case", 0),                                        # yellow stripe
    (R_CASE, Y_GRIP[0], "grip", 0.002), (R_GRIP, Y_GRIP[0] + 0.006, "grip", 0.003),                 # dark grip band
    (R_GRIP, Y_GRIP[1] - 0.006, "grip", 0.003), (R_CASE, Y_GRIP[1], "case", 0.002),
    (R_CASE, Y_SHOULDER[0], "case", 0.080), (R_NECK, Y_SHOULDER[1], "case", 0.080),                 # shoulder
    (R_NECK, L_CASE, "case", 0.002),                                                                 # thin neck
]
CART_SHIFT = L_CASE - Y_RING
CART_TOP = CASE + [(R_BODY, L_CASE, "ring", 0)] + \
    [(r, y + CART_SHIFT, m, f) for r, y, m, f in PROJ if y >= Y_RING - 1e-9][1:]
CART, CART_LO = BASE + CART_TOP, BASE_LO + CART_TOP
L_CART = L_PROJ + CART_SHIFT

KEYS = {"case": "PaintedMetal_Colorable", "stripe": "PaintedMetal_Yellow", "grip": "PaintedMetal_VeryDark",
        "crimp": "PaintedMetal_Colorable", "ring": "Metal_Shiny", "body": "PaintedMetal_VeryDark", "band": "PaintedMetal_Yellow",
        "nose": "PaintedMetal_Colorable", "tip": "Metal_Shiny"}
NAMES = sorted(set(KEYS.values()) | {"Atlas3_Colorable", "Atlas3_Darker", "Atlas4_Colorable", "Atlas4_Darker",
                                    "PaintedMetal_Darker"})
# band edges (y from the projectile base, metres) framed by seam decals just outside them
BAND_EDGES = [(0.576 * 1.10 / 1.43, +1), (0.700 * 1.10 / 1.43, -1), (0.713 * 1.10 / 1.43, +1),
              (0.875 * 1.10 / 1.43, -1), (0.904 * 1.10 / 1.43, +1)]
DRIVE_AFT = (0.550 * 1.10 / 1.43, -1)             # the driving ring's aft edge (inside the case on the cartridge)
CASE_EDGES = [(0.125, -1), (0.150, +1)]           # the case's yellow stripe
SHOULDER_BODY = [(Y_SHOULDER[0] - 0.010, -1)]     # seam on the body just below the shoulder
SHOULDER_NECK = [(Y_SHOULDER[1] + 0.010, +1)]     # seam on the neck just above it

# ---------- scenes ----------
bpy.ops.wm.read_homefile(use_empty=False)
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
win = bpy.context.window_manager.windows[0]
first = win.scene
asset = bpy.context.preferences.addons["space-engineers-utilities"].preferences.asset_path
with bpy.data.libraries.load(os.path.join(asset, "Materials", "Materials.blend"), link=True) as (src, dst):
    dst.materials = [n for n in src.materials if n in NAMES]
MAT = {m.name: m for m in bpy.data.materials if m.name in NAMES}


def seut_scene(subtype, lod_scale=1.0):
    sc = bpy.data.scenes.new("tmp_" + subtype)
    win.scene = sc
    s = sc.seut
    s.sceneType = "mainScene"
    s.subtypeId = subtype
    s.gridScale = "large"
    s.bBox_X = s.bBox_Y = s.bBox_Z = 1
    with bpy.context.temp_override(window=win, scene=sc):
        bpy.ops.scene.recreate_collections()
    sc = bpy.data.scenes[subtype]
    s = sc.seut
    s.mod_path = MOD
    s.export_exportPath = os.path.join(MOD, "Models", "GVK_Ammo")
    s.export_sbc_type = "none"
    s.export_largeGrid, s.export_smallGrid = True, False

    def col(t, i=0, ref=None):
        for c in bpy.data.collections:
            if c.seut.scene is sc and c.seut.col_type == t and c.seut.type_index == i and (ref is None or c.seut.ref_col == ref):
                return c
    main = col("main")
    lods = [main] + [col("lod", i, main) for i in (1, 2, 3)]
    for c, d in zip(lods[1:], (12, 35, 70)):
        c.seut.lod_distance = round(d * lod_scale)
    return sc, lods, col("hkt", 1, main)


def filleted(P, segs, y0):
    out = []
    for i, (r, y, m, rad) in enumerate(P):
        if segs == 0 or rad == 0 or i == 0 or i == len(P) - 1:
            out.append((r, y - y0, m))
            continue
        a, b, c = Vector((P[i - 1][0], P[i - 1][1])), Vector((r, y)), Vector((P[i + 1][0], P[i + 1][1]))
        d1, d2 = a - b, c - b
        if d1.length < 1e-9 or d2.length < 1e-9 or abs(d1.normalized().dot(d2.normalized())) > 0.9999:
            out.append((r, y - y0, m))
            continue
        d1, d2 = d1.normalized(), d2.normalized()
        t = min(rad / math.tan(d1.angle(d2) / 2), (a - b).length * 0.45, (c - b).length * 0.45)
        if t < 0.0005:                         # a sub-millimetre fillet only makes z-fighting slivers
            out.append((r, y - y0, m))
            continue
        p1, p2 = b + d1 * t, b + d2 * t
        n = max(1, min(segs, int(t / 0.0008)))  # arc faces at least ~1.6 mm long
        for k in range(n + 1):
            f = k / n
            q = (1 - f) ** 2 * p1 + 2 * (1 - f) * f * b + f ** 2 * p2
            out.append((q.x, q.y - y0, P[i - 1][2] if f < 0.5 else m))
    return out


def lathe(name, prof, segs, col):
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    names = list(KEYS)
    rings, arc = [], [0.0]
    for i in range(1, len(prof)):
        arc.append(arc[-1] + math.hypot(prof[i][0] - prof[i - 1][0], prof[i][1] - prof[i - 1][1]))
    for r, y, m in prof:
        if r < 1e-6:
            rings.append([bm.verts.new((0, y, 0))])
        else:
            rings.append([bm.verts.new((r * math.cos(2 * math.pi * j / segs), y, r * math.sin(2 * math.pi * j / segs))) for j in range(segs)])
    for i in range(len(prof) - 1):
        A, B = rings[i], rings[i + 1]
        if len(A) == 1 and len(B) == 1:
            continue
        mi = names.index(prof[i][2])
        for j in range(segs):
            j2 = (j + 1) % segs
            if len(A) == 1:
                vs, idx = [A[0], B[j2], B[j]], [(i, j + 0.5), (i + 1, j + 1), (i + 1, j)]
            elif len(B) == 1:
                vs, idx = [A[j], A[j2], B[0]], [(i, j), (i, j + 1), (i + 1, j + 0.5)]
            else:
                vs, idx = [A[j], A[j2], B[j2], B[j]], [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
            f = bm.faces.new(vs)
            f.material_index, f.smooth = mi, True
            for l, (pi, jj) in zip(f.loops, idx):
                rr = max(prof[pi][0], 0.02)
                l[uv].uv = (jj / segs * 2 * math.pi * rr * UVPM + 0.11, arc[pi] * UVPM + 0.11)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for k in names:
        me.materials.append(MAT[KEYS[k]])
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    me.set_sharp_from_angle(angle=math.radians(40 if segs > 12 else 35))
    for p in me.polygons:
        p.use_smooth = True
    wn = ob.modifiers.new("WeightedNormal", "WEIGHTED_NORMAL")
    wn.mode, wn.weight, wn.keep_sharp = "FACE_AREA", 50, True
    return ob


def fins(name, col, parent, bevel, y0):
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    for ang in FIN_ANGLES:
        radial = Vector((math.cos(ang), 0, math.sin(ang)))
        side = Vector((-math.sin(ang), 0, math.cos(ang)))
        top, bot = ([bm.verts.new(radial * r * RK + Vector((0, z * SP - y0, 0)) + side * sgn * FIN_T / 2) for r, z in FIN_SECT]
                    for sgn in (1, -1))
        bm.faces.new(top)
        bm.faces.new(list(reversed(bot)))
        n = len(FIN_SECT)
        for i in range(n - 2):                 # no root or fore-root face: both lie inside the body (buried-face cull)
            bm.faces.new([top[(i + 1) % n], top[i], bot[i], bot[(i + 1) % n]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        nrm = f.normal
        a, b = (0, 1) if abs(nrm.z) > 0.7 else ((2, 1) if abs(nrm.x) > 0.7 else (0, 2))
        for l in f.loops:
            l[uv].uv = (l.vert.co[a] * UVPM + 0.61, l.vert.co[b] * UVPM + 0.61)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(MAT["PaintedMetal_VeryDark"])
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    ob.parent = parent
    if bevel:
        bv = ob.modifiers.new("Bevel", "BEVEL")
        bv.width, bv.segments, bv.limit_method, bv.angle_limit = bevel, 2, "ANGLE", math.radians(30)
        bv.use_clamp_overlap = False
    me.set_sharp_from_angle(angle=math.radians(35))
    for p in me.polygons:
        p.use_smooth = True
    ob.modifiers.new("WeightedNormal", "WEIGHTED_NORMAL").keep_sharp = True
    return ob


# ---------- decals: the vanilla Artillery shell's own Atlas pieces ----------
P_CLIP = (0.9364, 0.6875, 1.0, 0.7504)          # Atlas3: dark clip, 19 x 15 mm on vanilla
P_SCREW = (0.9364, 0.7504, 1.0, 0.8151)         # Atlas3: screw head, 8 mm
P_HOLE = (0.5153, 0.2162, 0.5339, 0.2372)       # Atlas3: vent hole, 9 mm
P_PRIMER = (0.3769, 0.6875, 0.5001, 0.8151)     # Atlas3: base primer, 64 mm square
P_SLOT = (0.9364, 0.8151, 1.0, 1.0)             # Atlas3_Darker: fuze slot, 10 x 21 mm
P_SEAM = (-0.6045, 0.4675, 0.9975, 0.5310)      # Atlas4: lengthwise panel line, 10 mm wide


class Strip:
    def __init__(self):
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVMap")

    def quad(self, pts, uvs, n_out):
        f = self.bm.faces.new([self.bm.verts.new(p) for p in pts])
        for l, t in zip(f.loops, uvs):
            l[self.uv].uv = t
        f.normal_update()
        if f.normal.dot(n_out) < 0:
            f.normal_flip()
        f.smooth = True

    def to_object(self, name, mat, col, parent):
        me = bpy.data.meshes.new(name)
        self.bm.to_mesh(me)
        self.bm.free()
        me.materials.append(MAT[mat])
        ob = bpy.data.objects.new(name, me)
        col.objects.link(ob)
        ob.parent = parent
        ob.visible_shadow = False
        return ob


def cyl_piece(st, piece, r, theta, y, w_arc, h_y):
    u0, v0, u1, v1 = piece
    rr = r + DL
    P = lambda t, yy: Vector((rr * math.cos(t), yy, rr * math.sin(t)))
    ta, tb = theta - w_arc / 2 / rr, theta + w_arc / 2 / rr
    st.quad([P(ta, y - h_y / 2), P(ta, y + h_y / 2), P(tb, y + h_y / 2), P(tb, y - h_y / 2)],
            [(u0, v0), (u0, v1), (u1, v1), (u1, v0)], Vector((math.cos(theta), 0, math.sin(theta))))


def seam(st, r, theta, y0, y1, w, n=8):
    u0, v0, u1, v1 = P_SEAM
    n_out = Vector((math.cos(theta), 0, math.sin(theta)))
    tang = Vector((-math.sin(theta), 0, math.cos(theta)))
    c = n_out * (r + DL)
    for k in range(n):
        ya, yb = y0 + (y1 - y0) * k / n, y0 + (y1 - y0) * (k + 1) / n
        ua, ub = u0 + (u1 - u0) * k / n, u0 + (u1 - u0) * (k + 1) / n
        st.quad([c + Vector((0, ya, 0)) - tang * w / 2, c + Vector((0, yb, 0)) - tang * w / 2,
                 c + Vector((0, yb, 0)) + tang * w / 2, c + Vector((0, ya, 0)) + tang * w / 2],
                [(ua, v0), (ub, v0), (ub, v1), (ua, v1)], n_out)


def base_piece(st, piece, y, cx, cz, size):
    u0, v0, u1, v1 = piece
    y -= DL
    h = size / 2
    st.quad([Vector((cx - h, y, cz - h)), Vector((cx + h, y, cz - h)), Vector((cx + h, y, cz + h)), Vector((cx - h, y, cz + h))],
            [(u0, v0), (u1, v0), (u1, v1), (u0, v1)], Vector((0, -1, 0)))


def nose_slots(st, y_off):
    """Atlas3_Darker fuze slots on the upper nose cone, laid along the slope; y_off = the model's y of the projectile base."""
    u0, v0, u1, v1 = P_SLOT
    pa, pb = Vector((0.120 * RK, 1.220 * SP)), Vector((0.0386 * RK, 1.400 * SP))
    d = (pb - pa).normalized()
    nrm = Vector((-d.y, d.x)) if -d.y > 0 else Vector((d.y, -d.x))
    c = pa + (pb - pa) * 0.6 + nrm * DL
    w, h = 0.010 * DS, 0.021 * DS
    for k in range(4):
        th = math.radians(90 * k)
        radial = Vector((math.cos(th), 0, math.sin(th)))
        tang = Vector((-math.sin(th), 0, math.cos(th)))
        P = lambda q, side: radial * q.x + Vector((0, q.y + y_off, 0)) + tang * side * w / 2
        a, b = c - d * h / 2, c + d * h / 2
        st.quad([P(a, -1), P(b, -1), P(b, 1), P(a, 1)], [(u0, v0), (u0, v1), (u1, v1), (u1, v0)],
                radial * nrm.x + Vector((0, nrm.y, 0)))


P_RING = (-2.0184, 0.4518, 3.0847, 0.5507)      # Atlas4: the vanilla case's ring panel line, 11 mm wide
SEAM_W = 0.009


def ring_seam(st, r, y, segs):
    """Atlas4 ring panel line round the facets at height y; U runs round once like the vanilla case's."""
    u0, v0, u1, v1 = P_RING
    lift = r / math.cos(math.pi / segs) + DL
    for j in range(segs):
        a0, a1 = 2 * math.pi * j / segs, 2 * math.pi * (j + 1) / segs
        P = lambda a, yy: Vector((lift * math.cos(a), yy, lift * math.sin(a)))
        ua, ub = u0 + (u1 - u0) * j / segs, u0 + (u1 - u0) * (j + 1) / segs
        mid = (a0 + a1) / 2
        st.quad([P(a0, y - SEAM_W / 2), P(a1, y - SEAM_W / 2), P(a1, y + SEAM_W / 2), P(a0, y + SEAM_W / 2)],
                [(ua, v0), (ub, v0), (ub, v1), (ua, v1)], Vector((math.cos(mid), 0, math.sin(mid))))


def face_ring_seam(st, r, y, segs, w=0.006):
    """Atlas4 ring panel line laid flat on the base face (facing -Y) at radius r."""
    u0, v0, u1, v1 = P_RING
    y -= DL
    for j in range(segs):
        a0, a1 = 2 * math.pi * j / segs, 2 * math.pi * (j + 1) / segs
        P = lambda a, rr: Vector((rr * math.cos(a), y, rr * math.sin(a)))
        ua, ub = u0 + (u1 - u0) * j / segs, u0 + (u1 - u0) * (j + 1) / segs
        st.quad([P(a0, r - w / 2), P(a1, r - w / 2), P(a1, r + w / 2), P(a0, r + w / 2)],
                [(ua, v0), (ub, v0), (ub, v1), (ua, v1)], Vector((0, -1, 0)))


def band_seams(name, col, parent, edges, y_off, r, segs, mat):
    st = Strip()
    for y, side in edges:
        ring_seam(st, r, y + side * (SEAM_W / 2 + 0.0005) + y_off, segs)
    return st.to_object(name, mat, col, parent)


def case_decals(li, col, body, y0):
    full = li == 0
    sfx = "" if full else "_LOD%d" % li
    st = Strip()
    for k in range(8):                                  # clips: round the grip band, below the shoulder, on the neck
        th = math.radians(22.5 + 45 * k)
        for r, yy in ((R_CASE, 0.280), (R_CASE, 0.470), (R_CASE, 0.625), (R_NECK, 0.900)):
            cyl_piece(st, P_CLIP, r, th, yy - y0, 0.019 * DS, 0.015 * DS)
    base_piece(st, P_PRIMER, 0.004 - y0, 0, 0, 0.036)                # on the firing contact, corners inside the collar
    for k in range(6):                                                  # bolts in the machined track
        a = math.radians(30 + 60 * k)
        base_piece(st, P_SCREW, Y_BOLTS - y0, R_BOLTS * math.cos(a), R_BOLTS * math.sin(a), 0.014)
    if full:                                            # two rows of vents between the groove and the stripe
        pitch = 0.009 * DS * 1.35
        n = int(2 * math.pi * R_CASE / pitch)
        for row, yy in enumerate((0.086, 0.086 + pitch)):
            for k in range(n):
                cyl_piece(st, P_HOLE, R_CASE, 2 * math.pi * (k + 0.5 * row) / n, yy - y0, 0.009 * DS, 0.009 * DS)
    st.to_object("Case_Decals" + sfx, "Atlas3_Colorable", col, body)
    st = Strip()
    for th in (0.0, math.pi):
        seam(st, R_CASE, th, 0.497 - y0, 0.595 - y0, 0.010 * DS)
        seam(st, R_CASE, th + math.pi / 2, 0.172 - y0, 0.252 - y0, 0.010 * DS, 4)
    for r in (0.036, 0.138, 0.150):                                     # fine machined lines on the base face
        face_ring_seam(st, r, -y0, 64 if full else 32)
    st.to_object("Case_Seams" + sfx, "Atlas4_Colorable", col, body)


def hull(name, col, sc, prof_pts, y0):
    bm = bmesh.new()
    for r, y in prof_pts:
        for j in range(16):
            a = 2 * math.pi * j / 16
            bm.verts.new((r * math.cos(a), y - y0, r * math.sin(a)))
    bmesh.ops.convex_hull(bm, input=bm.verts)
    uvl = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        for l in f.loops:
            l[uvl].uv = (l.vert.co.x + l.vert.co.z * 0.3 + 0.5, l.vert.co.y + 0.5)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    col.objects.link(ob)
    win.scene = sc
    with bpy.context.temp_override(window=win, scene=sc, view_layer=sc.view_layers[0], active_object=ob, selected_objects=[ob], object=ob):
        bpy.ops.rigidbody.object_add()
    ob.rigid_body.collision_shape = "CONVEX_HULL"


LEVELS = [dict(segs=64, fil=3, fin_bevel=0.003), dict(segs=32, fil=2, fin_bevel=0.002),
          dict(segs=16, fil=1, fin_bevel=0.0), dict(segs=12, fil=0, fin_bevel=0.0)]

# cartridge: the item model
sc_c, lods_c, hkt_c = seut_scene("GVK_480mmShell", CART_S)
DL, UVPM = DL / CART_S, UVPM * CART_S      # scaled up with the model below: the real offset and texture grain stay
yc = L_CART / 2
for li, (col, L) in enumerate(zip(lods_c, LEVELS)):
    sfx = "" if li == 0 else "_LOD%d" % li
    body = lathe("Cartridge" + sfx, filleted(CART if li < 2 else CART_LO, L["fil"], yc), L["segs"], col)
    body.data.materials[list(KEYS).index("nose")] = MAT["PaintedMetal_Darker"]
    if li < 2:
        case_decals(li, col, body, yc)
        band_seams("Cartridge_BandSeams" + sfx, col, body, BAND_EDGES, CART_SHIFT - yc, R_BODY, L["segs"], "Atlas4_Darker")
        band_seams("Case_StripeSeams" + sfx, col, body, CASE_EDGES, -yc, R_CASE, L["segs"], "Atlas4_Colorable")
        band_seams("Case_ShoulderSeamBody" + sfx, col, body, SHOULDER_BODY, -yc, R_CASE, L["segs"], "Atlas4_Colorable")
        band_seams("Case_ShoulderSeamNeck" + sfx, col, body, SHOULDER_NECK, -yc, R_NECK, L["segs"], "Atlas4_Colorable")
    if li == 0:
        st = Strip()
        nose_slots(st, CART_SHIFT - yc)
        st.to_object("Cartridge_FuzeSlots", "Atlas3_Darker", col, body)
hull("Collision_Cartridge", hkt_c, sc_c, [(R_CASE, 0), (R_GRIP, Y_GRIP[0]), (R_GRIP, Y_GRIP[1]), (R_CASE, Y_SHOULDER[0]),
                                          (R_NECK, Y_SHOULDER[1]), (R_NECK, L_CASE), (0.1374, L_CASE + 0.02), (0.1344, CART_SHIFT + 0.92 * SP),
                                          (0.134, CART_SHIFT + 1.0 * SP), (0.085, CART_SHIFT + 1.22 * SP),
                                          (0.018, L_CART)], yc)

# projectile: WeaponCore's in-flight model
DL, UVPM = DL * CART_S, UVPM / CART_S
sc_p, lods_p, hkt_p = seut_scene("GVK_480mmProjectile")
yp = L_PROJ / 2
for li, (col, L) in enumerate(zip(lods_p, LEVELS)):
    sfx = "" if li == 0 else "_LOD%d" % li
    body = lathe("Projectile" + sfx, filleted(PROJ, L["fil"], yp), L["segs"], col)
    fins("Projectile_Fins" + sfx, col, body, L["fin_bevel"], yp)
    if li < 2:
        band_seams("Projectile_BandSeams" + sfx, col, body, BAND_EDGES + [DRIVE_AFT], -yp, R_BODY, L["segs"], "Atlas4_Darker")
    if li == 0:
        st = Strip()
        nose_slots(st, -yp)
        st.to_object("Projectile_FuzeSlots", "Atlas3_Darker", col, body)
hull("Collision_Projectile", hkt_p, sc_p, [(0.099, 0), (0.141, 0.015), (0.141, 0.23), (0.1374, Y_RING),
                                           (0.1344, 0.92 * SP), (0.134, 1.0 * SP), (0.085, 1.22 * SP),
                                           (0.018, L_PROJ)], yp)

# nose to Blender -Y, which SEUT exports as game -Z: WeaponCore flies a model along its -Z (Forward), like
# vanilla Projectile_Missile.mwm; the cartridge follows the vanilla shells' nose-forward convention too
FLIP = Matrix.Rotation(math.pi, 4, "Z")
for sc in (sc_c, sc_p):
    for o in sc.objects:
        if o.type == "MESH":
            o.data.transform(Matrix.Scale(CART_S, 4) @ FLIP if sc is sc_c else FLIP)
bpy.data.scenes.remove(first)
win.scene = sc_c
os.makedirs(os.path.dirname(out_blend), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=out_blend)
print("SAVED", out_blend, "cartridge %.3f m, projectile %.3f m" % (L_CART * CART_S, L_PROJ))
if not VANILLA:
    sys.exit(0)

# ---------- review renders (not saved) ----------
# The cartridge is posed at 1 / CART_S, so every shot below keeps its framing; the true-scale compare puts CART_S back.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paint_preview  # noqa: E402

paint_preview.apply([o for c in lods_c for o in c.objects])
rv = bpy.data.scenes.new("Review")
win.scene = rv


def show(lods_col, name, scale=1.0):
    e = bpy.data.objects.new(name, None)
    rv.collection.objects.link(e)
    turn = bpy.data.objects.new(name + "Turn", None)       # undoes FLIP: the renders pose the nose on +Y
    rv.collection.objects.link(turn)
    turn.parent, turn.rotation_euler, turn.scale = e, (0, 0, math.pi), (scale,) * 3
    for o in lods_col.objects:
        rv.collection.objects.link(o)
        if o.parent is None:
            o.parent = turn
    return e


cart = show(lods_c[0], "CartPose", 1 / CART_S)
proj = show(lods_p[0], "ProjPose")


def plain(name, rgb, metal=0.5, rough=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    return m


INK, RED = plain("ink", (0.02, 0.02, 0.025), 0, 0.8), plain("red", (0.8, 0.05, 0.02), 0, 0.6)
with bpy.data.libraries.load(VANILLA, link=False) as (src, dst):
    dst.objects = list(src.objects)
van = bpy.data.objects.new("VanPose", None)
rv.collection.objects.link(van)
turn = bpy.data.objects.new("VanTurn", None)
rv.collection.objects.link(turn)
turn.parent, turn.rotation_euler = van, (0, 0, math.pi)
for o in dst.objects:
    if o is not None and o.type == "MESH":
        rv.collection.objects.link(o)
        if o.parent is None:
            o.parent = turn
rv.view_layers[0].update()
VM = [o for o in dst.objects if o is not None and o.type == "MESH"]
vlo = min((o.matrix_world @ Vector(v)).y for o in VM for v in o.bound_box)
vhi = max((o.matrix_world @ Vector(v)).y for o in VM for v in o.bound_box)

w = bpy.data.worlds.new("w")
w.use_nodes = True
w.node_tree.nodes["Background"].inputs["Color"].default_value = (0.5, 0.52, 0.55, 1)
w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.9
rv.world = w
for rot, en in (((50, 10, 35), 3.5), ((70, 0, -140), 1.2)):
    ld = bpy.data.lights.new("sun", "SUN")
    ld.energy = en
    lo_ = bpy.data.objects.new("sun", ld)
    lo_.rotation_euler = tuple(math.radians(a) for a in rot)
    rv.collection.objects.link(lo_)
cd = bpy.data.cameras.new("cam")
cd.type = "ORTHO"
co = bpy.data.objects.new("cam", cd)
rv.collection.objects.link(co)
rv.camera = co
rv.render.engine = "BLENDER_EEVEE"
rv.render.use_compositing = False
rv.render.image_settings.file_format = "PNG"
rv.view_settings.view_transform = "Standard"
LABELS = []
FRONT = (math.radians(90), 0, 0)


def label(text, loc, size=0.045, align="CENTER", rot=FRONT):
    t = bpy.data.curves.new("L", "FONT")
    t.body, t.size, t.align_x, t.align_y = text, size, align, "CENTER"
    t.materials.append(INK)
    to = bpy.data.objects.new("Label", t)
    to.location, to.rotation_euler = loc, rot
    rv.collection.objects.link(to)
    LABELS.append(to)


def clear():
    for o in LABELS:
        bpy.data.objects.remove(o)
    LABELS.clear()


def shoot(fname, ortho, res, loc, rot=FRONT):
    co.location, co.rotation_euler = loc, rot
    cd.ortho_scale = ortho
    rv.render.resolution_x, rv.render.resolution_y = res
    rv.render.filepath = os.path.join(render_dir, fname)
    bpy.ops.render.render(write_still=True, scene=rv.name)


TILT = Euler((math.radians(22), math.radians(55), 0)).to_matrix().to_4x4()
AXIS = Matrix.Rotation(math.radians(90), 4, "X")
AWAY = Matrix.Translation((0, 0, -60))
SIDE = Matrix.Rotation(math.radians(-90), 4, "Z")      # +Y (nose) to +X

CLOSEUPS = {   # env var: (file suffix, nose direction toward the camera's view, centre y on the cartridge, ortho, res)
    "SHELL_FUZE": [("_fuze.png", (0.55, -0.70, 0.35), (CART_SHIFT + 0.95 * SP + L_CART) / 2 - L_CART / 2, 0.48, (1600, 1100)),
                   ("_fuze_front.png", (0, -1, 0), L_CART / 2, 0.34, (1300, 1300))],
    "SHELL_HERO": [("_hero_34.png", (0.80, -0.42, 0.30), 0.0, 1.85, (1800, 1000)),
                   ("_hero_base34.png", (-0.55, 0.65, 0.45), -L_CART / 2 + 0.09, 0.52, (1600, 1100))],
    "SHELL_BASE": [("_base.png", (0, 1, 0), -L_CART / 2, 0.40, (1300, 1300)),
                   ("_base34.png", (-0.55, 0.65, 0.45), -L_CART / 2 + 0.09, 0.52, (1600, 1100))],
}
for env, shots in CLOSEUPS.items():
    if not os.environ.get(env):
        continue
    van.matrix_world = proj.matrix_world = AWAY
    for fname, d, y_c, ortho, res in shots:
        q = Vector(d).normalized().to_track_quat("Y", "Z")
        cart.matrix_world = q.to_matrix().to_4x4() @ Matrix.Translation((0, -y_c, 0))
        shoot(prefix + fname, ortho, res, (0, -8, 0))
    print("RENDERED")
    sys.exit(0)

if os.environ.get("SHELL_BASECMP"):                     # base ends, three-quarter rear, each alone at one screen size
    def holder(blend):
        with bpy.data.libraries.load(blend, link=False) as (src, dst):
            dst.objects = list(src.objects)
        h = bpy.data.objects.new("Hold", None)
        rv.collection.objects.link(h)
        ms = [o for o in dst.objects if o is not None and o.type == "MESH"]
        for o in ms:
            rv.collection.objects.link(o)
            if o.parent is None:
                o.parent = h
        rv.view_layers[0].update()
        pts = [o.matrix_world @ Vector(v) for o in ms for v in o.bound_box]
        return h, max(p.y for p in pts), max(max(abs(p.x), abs(p.z)) for p in pts)

    d = Vector((-0.55, 0.65, 0.45)).normalized()        # nose direction on screen
    q_ours = d.to_track_quat("Y", "Z").to_matrix().to_4x4()
    q_van = (-d).to_track_quat("Y", "Z").to_matrix().to_4x4()   # vanilla rounds: base +Y, nose -Y
    van.matrix_world = proj.matrix_world = cart.matrix_world = AWAY
    vdir = os.path.dirname(VANILLA)
    items = [("ours", cart, -L_CART / 2, R_CASE, q_ours)]
    for n in ("LargeCalibreShell", "MediumCalibreShell", "RailgunAmmoLarge", "AutocanonShell"):
        h, ytop, rad = holder(os.path.join(vdir, n + ".blend"))
        h.matrix_world = AWAY
        items.append((n, h, ytop, rad, q_van))
    for n, ob, ybase, rad, q in items:
        s = R_CASE / rad
        ob.matrix_world = Matrix.Scale(s, 4) @ q @ Matrix.Translation((0, -ybase, 0))
        shoot("%s_basecmp_%s.png" % (prefix, n), 0.70, (800, 800), (0.03, -8, 0.10))
        ob.matrix_world = AWAY
        print("RAD", n, round(rad * 2, 3))
    print("RENDERED")
    sys.exit(0)

# 1. cartridge next to the vanilla Artillery shell, three-quarter, true scale
proj.matrix_world = AWAY
van.matrix_world = Matrix.Translation((-0.8, 0, 0)) @ TILT @ AXIS @ Matrix.Translation((0, -(vlo + vhi) / 2, 0))
cart.matrix_world = Matrix.Translation((0.8, 0, 0)) @ TILT @ AXIS @ Matrix.Scale(CART_S, 4)
label("Artillery shell (vanilla)\n%.2f m long, 0.22 m across" % (vhi - vlo), (-0.8, 0.6, -1.0))
label("GVK 480 mm cartridge (%s)\n%.2f m long, %.2f m across the body" % (prefix.split("_")[-1], L_CART * CART_S, 2 * R_CASE * CART_S), (0.8, 0.6, -1.0))
shoot(prefix + "_compare.png", 3.2, (1800, 1150), (0, -8, -0.05))
clear()

# 2. parts, side on: the cartridge above, the projectile alone below, projectile lined up with its seat
van.matrix_world = AWAY
cart.matrix_world = Matrix.Translation((-0.80 + L_CART / 2, 0, 0.26)) @ SIDE
proj.matrix_world = Matrix.Translation((-0.80 + CART_SHIFT + L_PROJ / 2, 0, -0.30)) @ SIDE
label("Cartridge: the item model, %.2f m long, drawn at 1/%.1f to line up" % (L_CART * CART_S, CART_S), (-0.80, 0.6, 0.50), 0.04, "LEFT")
label("Projectile alone: the in-flight model, %.2f m long, 0.28 m at its widest (fins), 0.275 m at the driving ring" % L_PROJ, (-0.80, 0.6, -0.08), 0.04, "LEFT")
shoot(prefix + "_parts.png", 2.0, (1800, 1000), (0.10, -8, 0.10))
clear()

# 3. close three-quarter on the bands of the cartridge
proj.matrix_world = AWAY
y_mid = (Y_SHOULDER[0] - 0.12 + L_CASE + 0.08) / 2 - L_CART / 2     # the shoulder and the neck
cart.matrix_world = TILT @ AXIS @ Matrix.Translation((0, -y_mid, 0))
shoot(prefix + "_close.png", 0.75, (1600, 1100), (0, -8, 0))
if not os.environ.get("SHELL_BORE"):
    print("RENDERED")
    sys.exit(0)

# 4. the projectile in the Thor's barrel, cut along its axis
sys.path.insert(0, os.path.join(os.path.expanduser("~"), ".agents", "skills", "se-dev-blender", "scripts"))
from mwm_mesh import read  # noqa: E402

pos, parts = read(THOR_BARREL)
bm = bmesh.new()
vs = [bm.verts.new((x, -z, y)) for x, y, z in pos]
for _, _, tris in parts:
    for i, j, k in tris:
        try:
            bm.faces.new((vs[i], vs[k], vs[j]))
        except ValueError:
            pass
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(0, 0, 1),
                       clear_outer=True, clear_inner=False)
me = bpy.data.meshes.new("barrel")
bm.to_mesh(me)
bm.free()
me.materials.append(plain("barrel", (0.35, 0.36, 0.38), 0.6, 0.45))
barrel = bpy.data.objects.new("Barrel", me)
rv.collection.objects.link(barrel)
x_m = max(-p[2] for p in pos)
barrel.matrix_world = SIDE
cart.matrix_world = AWAY
proj.matrix_world = SIDE @ Matrix.Translation((0, x_m - 0.35, 0))
RED_MARKS = []
for yy in (-0.150, 0.150):
    me2 = bpy.data.meshes.new("mark")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Translation((x_m - 0.3, yy, 0.45)) @ Matrix.Diagonal((1.0, 0.004, 0.004, 1)))
    bm.to_mesh(me2)
    bm.free()
    me2.materials.append(RED)
    m = bpy.data.objects.new("mark", me2)
    rv.collection.objects.link(m)
TOP = (0, 0, 0)
label("Thor barrel, cut along its axis: bore 300 mm (red lines), barrel 620 mm", (x_m - 0.80, 0.42, 0.5), 0.04, rot=TOP)
label("Projectile: 290 mm across the rings, 269 mm body, fins inside the rings", (x_m - 0.80, -0.42, 0.5), 0.04, rot=TOP)
label("muzzle", (x_m + 0.06, 0.36, 0.5), 0.035, rot=TOP)
shoot(prefix + "_bore.png", 2.0, (1800, 1000), (x_m - 0.6, 0, 8), TOP)
print("RENDERED")
