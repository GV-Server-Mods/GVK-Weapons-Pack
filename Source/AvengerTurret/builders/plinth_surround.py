"""Side port surrounds on the kitbashed Heavy Turret Mount plinth, built the way the Hurricane plinth's are
(owner, 2026-11-29: "integrate it cleanly like I did on the Hurricane plinth").

Ported from Source/HurricanePlatform/tools/port_surround.py and cargo_ports.py. Both sides are vanilla's
Structural_5_platform band, so its heights and depths carry over; only the face moves from 6.25 m to 3.75 m.
On each side wall, per half (s = distance from the port's centre line):
- The wall is cut along the old shroud's outline (|s|, |b| <= 1, chamfered) and everything in it goes: band,
  strip, doubler, wall plate, the bottom bracket and the inner struts' ends.
- The band runs straight across over the port and under it, its lower edge and 45 degree bevel at the heavy
  mount's own (b 0.9154), as on the heavy mount (owner, 2026-11-30: "remove that tight curve and just go straight
  across similar to the heavy turret mount"). The Hurricane's lintel, sill and corner curves are gone.
- Jambs fill from the port up to the bevel's foot, at its depth (1.5 cm over the strip), with the Hurricane's
  rounded outer edge and a 4 cm 45 degree bevel down to the yellow port. Beside them the heavy mount's strip runs
  on and ends square on the jamb's outer wall.
- The inner struts stop on the jambs' outer walls with an end cap, as the Hurricane's braces do.
- Four screw heads per jamb near its outer edge, the heavy mount's bracket screw decal (owner, 2026-11-30).
Run from build_hybrid_plinth: surround(body_ob, decal_objs).
"""
import math

import bmesh
from mathutils import Matrix, Vector

Z0 = -2.5                     # plinth centre height in the freeze file
SIDES = {"F": 0, "L": 90, "B": 180, "R": 270}
NB = 3.75                     # band face
DEEP = 3.35                   # the cut takes everything in the outline in front of this
HALF, CHAMF = 1.0, 1.79       # old shroud outline: |a| <= 1, |b| <= 1, |a| + |b| <= 1.79
UV = 0.40
DEC = ("Atlas", "Paneling", "Decals", "ButtonsAtlas", "TextAtlas")
E = 2e-4

BOUND = 1.0639                # dark band / light strip boundary over the centre (the band is not stepped here)
OUT = 1.0                     # the jambs' outer wall
BL = 0.9154                   # band's lower edge
BAND_BEV = ((0.0, 0.0), (0.0057, 0.0057), (0.0097, 0.0096))   # the jambs' rounded edge: (offset, drop)
# the heavy mount's band bevel is one 45 degree face from the band face to its foot: (offset, drop)
BEV = BAND_BEV[-1]
JN = NB - BEV[1]              # jamb face, at the band bevel's foot (3.7404, 1.54 cm over the strip at 3.725)
JT = BL - BEV[0]              # jamb's top edge, the bevel's foot (0.9057)
JE = OUT - BAND_BEV[-1][0]
JAMB_LOW = NB - 0.11          # the jamb's outer wall runs down behind the plate (3.64)
PORT_Q = ((0.0, 0.6804), (0.5343, 0.6804), (0.5514, 0.6734), (0.6734, 0.5514), (0.6804, 0.5343), (0.6804, 0.0))
PB, PB_IN = 0.04, 0.001
# screw heads on the jambs (owner, 2026-11-30, option F), the heavy mount's bracket screw: Atlas3_Darker, 4.39 cm,
# 3.8 mm off the face; uv per corner (a, b) in -1/+1, the heavy mount's own orientation on every side
SCREWS = ((0.95, 0.86), (0.95, 0.50))           # (|a|, |b|) centres; each mirrors to all four quarters
SCREW_HALF, SCREW_GAP = 0.02195, 0.0038
SCREW_UV = {(1, -1): (0.93946, 0.81104), (1, 1): (0.93946, 0.75152), (-1, 1): (0.99962, 0.75152),
            (-1, -1): (0.99962, 0.81104)}


def side_frames():
    """World matrix per side whose local axes are (a, -n, b): a along the wall (keypad side +), n outward."""
    return {s: Matrix.Translation((0, 0, Z0)) @ Matrix.Rotation(math.radians(deg), 4, "Z") for s, deg in SIDES.items()}


def open_bm(me):
    """bmesh with the mesh's custom normals in the `_cn` corner layer, so cuts keep the shading."""
    if "_cn" in me.attributes:
        me.attributes.remove(me.attributes["_cn"])
    cn = [c for l in me.corner_normals for c in l.vector]
    me.attributes.new("_cn", "FLOAT_VECTOR", "CORNER").data.foreach_set("vector", cn)
    bm = bmesh.new()
    bm.from_mesh(me)
    return bm, bm.loops.layers.float_vector.get("_cn"), bm.loops.layers.uv.active


def close_bm(bm, me):
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    at = me.attributes["_cn"]
    vec = [0.0] * (len(me.loops) * 3)
    at.data.foreach_get("vector", vec)
    me.normals_split_custom_set([Vector(vec[i:i + 3]).normalized() for i in range(0, len(vec), 3)])
    me.attributes.remove(me.attributes["_cn"])


def lc(Mi, co):
    l = Mi @ co
    return l.x, -l.y, l.z          # a (along the wall), n (outward), b (height)


def hc(Mi, co, su):
    a, n, b = lc(Mi, co)
    return su * a, n, b


def loc(su, s, n, b):
    return Vector((su * s, -n, b))


def opaque(mats, f):
    return not mats[f.material_index].startswith(DEC)


def bisect(bm, faces, M, co, no):
    if faces:
        geom = list({e for f in faces for e in f.edges}) + faces
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=M @ Vector(co),
                               plane_no=(M.to_3x3() @ Vector(no)).normalized())


def uv_map(face, uvl):
    """Affine position -> uv of a flat face, from three of its corners."""
    ls = face.loops
    p0, q0 = ls[0].vert.co.copy(), ls[0][uvl].uv.copy()
    for j in range(1, len(ls) - 1):
        e1, e2 = ls[j].vert.co - p0, ls[j + 1].vert.co - p0
        if e1.cross(e2).length > 1e-6:
            break
    d1, d2 = ls[j][uvl].uv - q0, ls[j + 1][uvl].uv - q0
    g11, g12, g22 = e1.dot(e1), e1.dot(e2), e2.dot(e2)
    det = g11 * g22 - g12 * g12
    grads = []
    for c in (0, 1):
        x = (g22 * d1[c] - g12 * d2[c]) / det
        y = (g11 * d2[c] - g12 * d1[c]) / det
        grads.append(x * e1 + y * e2)
    return lambda co: Vector((q0.x + grads[0].dot(co - p0), q0.y + grads[1].dot(co - p0)))


class Pool:
    """Vertex lookup by side-local position, so new faces share the vertices already there."""

    def __init__(self, bm, M, verts):
        self.bm, self.M, self.Mi = bm, M, M.inverted()
        self.vs = list(verts)

    def get(self, su, s, n, b):
        w = loc(su, s, n, b)
        for v in self.vs:
            if (self.Mi @ v.co - w).length < E:
                return v
        v = self.bm.verts.new(self.M @ w)
        self.vs.append(v)
        return v


class Maker:
    def __init__(self, bm, M, cnl, uvl):
        self.bm, self.M, self.Mi, self.cnl, self.uvl = bm, M, M.inverted(), cnl, uvl
        self.count = 0

    def face(self, vs, want, uvf, mat):
        """want: outward direction in side-local axes (a, -n, b); uvf: position -> uv, or uvs in the order of vs."""
        uvs = dict(zip(vs, uvf)) if isinstance(uvf, list) else None
        f = self.bm.faces.new(vs)
        f.material_index = mat
        f.normal_update()
        if (self.Mi.to_3x3() @ f.normal).dot(Vector(want)) < 0:
            f.normal_flip()
        for l in f.loops:
            l[self.uvl].uv = uvs[l.vert] if uvs else uvf(l.vert.co)
            l[self.cnl] = f.normal
        self.count += 1
        return f


# ---- the outline cut (cargo_ports.py) ----

def inside(a, b, eps=1e-4):
    return abs(a) <= HALF + eps and abs(b) <= HALF + eps and abs(a) + abs(b) <= CHAMF + eps


def on_outline(a, b, eps=2e-4):
    return inside(a, b, eps) and not inside(a, b, -eps)


def planes():
    out = [((s * HALF, 0, 0), (1, 0, 0)) for s in (1, -1)] + [((0, 0, s * HALF), (0, 0, 1)) for s in (1, -1)]
    for sa in (1, -1):
        for sb in (1, -1):
            out.append(((sa * CHAMF, 0, 0), (sa, 0, sb)))
    return out


def centre_split(bm, mats, M):
    """The band and strip split on the side's centre line, so the lintel's and sill's halves meet a vertex there."""
    Mi = M.inverted()
    fs = [f for f in bm.faces if opaque(mats, f)
          and all(lc(Mi, v.co)[1] > NB - 0.03 and 0.70 < abs(lc(Mi, v.co)[2]) < 1.3 for v in f.verts)
          and min(lc(Mi, v.co)[0] for v in f.verts) < -1e-4 < 1e-4 < max(lc(Mi, v.co)[0] for v in f.verts)]
    bisect(bm, fs, M, (0, 0, 0), (1, 0, 0))
    return len(fs)


def cut(bm, mats, M, deep=DEEP):
    """Cut the opaque faces in front of `deep` along the outline and remove what lies inside it."""
    Mi = M.inverted()
    L = lambda v: Mi @ v.co
    cand = lambda: [f for f in bm.faces if opaque(mats, f) and all(-L(v).y > deep for v in f.verts)
                    and min(L(v).x for v in f.verts) < HALF and max(L(v).x for v in f.verts) > -HALF
                    and min(L(v).z for v in f.verts) < HALF and max(L(v).z for v in f.verts) > -HALF]
    for co, no in planes():
        bisect(bm, cand(), M, co, no)
    gone = [f for f in cand() if all(inside(L(v).x, L(v).z) for v in f.verts)]
    bmesh.ops.delete(bm, geom=gone, context="FACES")
    return len(gone)


def trim_decals(bm, mats, M, deep=3.6):
    """Decals in the outline: cut along it, drop the part inside (down to DEEP, so the heavy mount's bay lines
    go with the bay). Also those under the jamb outside the outline's chamfers (in front of `deep`)."""
    Mi = M.inverted()
    L = lambda v: Mi @ v.co
    # a face that spans the outline with no corner in it (the bay's seam strips run 5.5 m across) counts too
    over = lambda f: (min(L(v).x for v in f.verts) < HALF and max(L(v).x for v in f.verts) > -HALF
                      and min(L(v).z for v in f.verts) < HALF and max(L(v).z for v in f.verts) > -HALF)
    hit = lambda: [f for f in bm.faces if not opaque(mats, f) and all(-L(v).y > DEEP for v in f.verts)
                   and (any(inside(L(v).x, L(v).z, -1e-3) for v in f.verts) or over(f))]
    for co, no in planes():
        bisect(bm, [f for f in hit() if not all(inside(L(v).x, L(v).z) for v in f.verts)], M, co, no)
    gone = [f for f in hit() if all(inside(L(v).x, L(v).z) for v in f.verts)]
    gone += [f for f in bm.faces if not opaque(mats, f) and f not in gone
             and all(abs(L(v).x) <= OUT + 1e-3 and abs(L(v).z) <= JT + 1e-3 and deep < -L(v).y < JN
                     for v in f.verts)]
    bmesh.ops.delete(bm, geom=gone, context="FACES")
    return len(gone)


# ---- new pieces (port_surround.py) ----

def band_map(bm, mats, Mi, uvl, sb):
    """UV map of the dark band's flat face on this side (top sb=1, bottom sb=-1)."""
    dark = mats.index("PaintedMetal_Darker")
    best = max((f for f in bm.faces if f.material_index == dark
                and all(lc(Mi, v.co)[1] > NB - 1e-4 and 0.914 < sb * lc(Mi, v.co)[2] < BOUND + 1e-3
                        for v in f.verts)), key=lambda f: f.calc_area())
    return uv_map(best, uvl)


def fold(to_uv, M, su, sb, out2, top=NB):
    """UVs for a face that turns down from a flat top, laid back on the top's plane along out2 by its drop."""
    Mi = M.inverted()

    def f(co):
        s, n, b = hc(Mi, co, su)
        d = top - n
        return to_uv(M @ loc(su, s + out2[0] * d, top, b + sb * out2[1] * d))
    return f


def line_x(p1, d1, p2, d2):
    den = d1.x * d2.y - d1.y * d2.x
    return p1 + d1 * (((p2 - p1).x * d2.y - (p2 - p1).y * d2.x) / den)


def lintel(bm, mats, M, mk, su, sb, to_uv):
    """Lintel (sb 1) or sill (sb -1), one quarter: the band carried straight across the outline at its own lower
    edge, and its 45 degree bevel down onto the jamb. At the outline's chamfer both meet the heavy mount's band and
    bevel, cut there, on their own vertices."""
    Mi = M.inverted()
    dark = mats.index("PaintedMetal_Darker")
    cs = CHAMF - BL

    def hb(v):
        s, n, b = hc(Mi, v.co, su)
        return s, n, sb * b

    pool = Pool(bm, M, [v for v in bm.verts if (lambda s, n, b: -1e-3 < s < 1.02 and JT - 1e-3 < b < 1.01
                                                and n > NB - 0.02)(*hb(v))])

    def g(s, b, n):
        return pool.get(su, s, n, sb * b)

    L0, L1, m0, m1 = g(0.0, BL, NB), g(0.0, JT, JN), g(cs, BL, NB), g(cs + BEV[0], JT, JN)
    w1 = g(port_offset(PB)[0][1].x, JT, JN)          # the jamb's vertex under it
    rim = {v for v in pool.vs if abs(hb(v)[1] - NB) < 1e-4 and hb(v)[2] > BL + 1e-4 and hb(v)[0] > -1e-4
           and on_outline(*lc(Mi, v.co)[::2])} | {g(0.0, HALF, NB), m0}
    rim = sorted(rim, key=lambda v: math.atan2(hb(v)[2] - 0.88, hb(v)[0] - 0.5))
    mk.face(rim + [L0], (0, -1, 0), to_uv, dark)
    mk.face([L0, m0, m1, w1, L1], (0, -1, -sb), fold(to_uv, M, su, sb, (0, -1)), dark)
    return len(rim)


def port_offset(d):
    """The port's quarter outline moved out by d (in, if d < 0), mitred, its ends on the axes; segment normals."""
    P = [Vector(p) for p in PORT_Q]
    segs = []
    for i in range(len(P) - 1):
        e = (P[i + 1] - P[i]).normalized()
        segs.append((P[i] + Vector((-e.y, e.x)) * d, e))
    out = [Vector((0.0, P[0].y + d))]
    out += [line_x(segs[i - 1][0], segs[i - 1][1], segs[i][0], segs[i][1]) for i in range(1, len(segs))]
    out.append(Vector((P[-1].x + d, 0.0)))
    return out, [Vector((-e.y, e.x)) for _, e in segs]


def jamb(bm, mats, M, mk, su, sb, to_uv):
    """Jamb, one quarter: flat at the band bevel's foot, from the port's bevel out to s 1.0 and up to the bevel,
    with a rounded outer edge and a wall down behind the plate; and the 45 degree bevel down to the yellow port.
    The rounded edge's top end stops on the heavy mount's wall under the band bevel, which closes it."""
    Mi = M.inverted()
    dark = mats.index("PaintedMetal_Darker")
    nf = len(BAND_BEV) - 1
    pool = Pool(bm, M, [v for v in bm.verts if (lambda s, n, b: -1e-3 < s < 1.01 and -1e-3 < sb * b < JT + 1e-3
                                                and NB - 0.12 < n < JN + 1e-3)(*hc(Mi, v.co, su))])

    def g(s, b, n):
        return pool.get(su, s, n, sb * b)

    Tp, nrm = port_offset(PB)
    Yp = port_offset(-PB_IN)[0]
    pn = JN - (PB + PB_IN)
    T = [g(p.x, p.y, JN) for p in Tp]
    Y = [g(p.x, p.y, pn) for p in Yp]
    k = len(T) - 1
    e0, ec, ew = g(JE, 0.0, JN), g(JE, Tp[k - 1].y, JN), g(JE, JT, JN)
    w0, wc = g(0.0, JT, JN), g(Tp[1].x, JT, JN)
    up = (0, -1, 0)
    mk.face([T[0], T[1], wc, w0], up, to_uv, dark)
    mk.face([T[1], T[2], ew, wc], up, to_uv, dark)
    for i in range(2, k - 2):
        mk.face([T[i], T[i + 1], ew], up, to_uv, dark)
    mk.face([T[k - 2], T[k - 1], ec, ew], up, to_uv, dark)
    mk.face([T[k - 1], T[k], e0, ec], up, to_uv, dark)
    rows = [[e0, ec, ew]] + [[g(JE + o, 0.0, JN - dn), g(JE + o, JT, JN - dn)] for o, dn in BAND_BEV[1:]]
    out = fold(to_uv, M, su, sb, (1, 0), JN)
    for k2 in range(nf):
        mk.face(rows[k2] + rows[k2 + 1][::-1], (su, -1, 0), out, dark)
    f0, fw = rows[-1]
    mk.face([f0, fw, g(OUT, JT, JAMB_LOW), g(OUT, 0.0, JAMB_LOW)], (su, 0, 0), out, dark)
    for i, o in enumerate(nrm):
        mk.face([T[i], T[i + 1], Y[i + 1], Y[i]], (-su * o.x, -1, -sb * o.y),
                fold(to_uv, M, su, sb, (-o.x, -o.y), JN), dark)


def strut_cap(bm, mats, M, mk, su):
    """The inner strut, cut at the jamb's outer wall, closed there (the jamb's wall covers it)."""
    Mi = M.inverted()
    dark = mats.index("PaintedMetal_Darker")
    es = [e for e in bm.edges if len(e.link_faces) == 1 and e.link_faces[0].material_index == dark
          and all(abs(hc(Mi, v.co, su)[0] - OUT) < 1e-5 and -0.30 < hc(Mi, v.co, su)[2] < 0.60
                  and hc(Mi, v.co, su)[1] > NB - 0.115 for v in e.verts)]
    vs = list({v for e in es for v in e.verts})
    if len(vs) < 3:
        return 0
    c = sum((Mi @ v.co for v in vs), Vector()) / len(vs)
    vs.sort(key=lambda v: math.atan2((Mi @ v.co).y - c.y, (Mi @ v.co).z - c.z))
    mk.face(vs, (-su, 0, 0), lambda co: Vector(((Mi @ co).z * UV, -(Mi @ co).y * UV)), dark)
    return len(vs)


def jamb_screws(bm, mats, M, cnl, uvl):
    """The heavy mount's bracket screw decal on each jamb, at SCREWS, one quad each."""
    mk = Maker(bm, M, cnl, uvl)
    mat = mats.index("Atlas3_Darker")
    n = JN + SCREW_GAP
    for sa in (1, -1):
        for sb in (1, -1):
            for a, b in SCREWS:
                c = Vector((sa * a, sb * b))
                ks = list(SCREW_UV)
                vs = [bm.verts.new(M @ loc(1, c.x + i * SCREW_HALF, n, c.y + j * SCREW_HALF)) for i, j in ks]
                mk.face(vs, (0, -1, 0), [SCREW_UV[k] for k in ks], mat)
    return mk.count


def surround(body_ob, decal_objs):
    """Build the four side surrounds into body_ob and trim the decal objects round them."""
    me = body_ob.data
    mats = [m.name if m else "" for m in me.materials]
    frames = side_frames()
    bm, cnl, uvl = open_bm(me)
    rep = {}
    for side, M in frames.items():
        rep[side] = dict(split=centre_split(bm, mats, M), cut=cut(bm, mats, M))
    for side, M in frames.items():
        Mi = M.inverted()
        maps = {sb: band_map(bm, mats, Mi, uvl, sb) for sb in (1, -1)}
        mk = Maker(bm, M, cnl, uvl)
        for su in (1, -1):
            rep[side]["cap%+d" % su] = strut_cap(bm, mats, M, mk, su)
            for sb in (1, -1):
                rep[side]["lintel%+d%+d" % (su, sb)] = lintel(bm, mats, M, mk, su, sb, maps[sb])
                jamb(bm, mats, M, mk, su, sb, maps[1])
        rep[side]["new_faces"] = mk.count
    close_bm(bm, me)
    dec = {}
    for ob in decal_objs:
        dm = ob.data
        dmats = [m.name if m else "" for m in dm.materials]
        dbm, _cnl, _uvl = open_bm(dm)
        dec[ob.name] = sum(trim_decals(dbm, dmats, M) for M in frames.values())
        if ob.name.endswith("Decals_Atlas3_Darker"):
            rep["screws"] = sum(jamb_screws(dbm, dmats, M, _cnl, _uvl) for M in frames.values())
        close_bm(dbm, dm)
    rep["decals_trimmed"] = dec
    rep["polys"] = len(me.polygons)
    return rep
