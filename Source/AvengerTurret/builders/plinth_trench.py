"""Ring trench round the azimuth coin in the kitbashed plinth's top deck, in the Hurricane plinth's profile
(Source/HurricanePlatform/tools/ring_trench.py) at the Avenger's 2.82 m.

- The heavy mount's top port, its moat and everything else on the deck inside the ring go.
- The deck is cut along a 64-sided outline (vertex radius 2.82 m); cut lines that ran on across a kept face are
  dissolved again. From the deck edge, the moat's 8 mm 45 degree bevel, a dark wall, and a dark floor 35 mm down
  (the coin's base) that closes the whole ring.
- Keen's Atlas4 trim line (piece 3) runs round the ring as far from the edge as beside the heavy mount's
  perimeter moat; the deck lines that crossed the ring end on it in pointed T-joins.
- The other deck decals inside the trim line (seat ring, tie-downs, bars, arrows) go.
Run from build_hybrid_plinth: trench(body_ob, decal_objs, d["trench_r_out"], d["z_plinth_top"]).
"""
import math

import bmesh
from mathutils import Vector
from mathutils.geometry import intersect_line_line_2d, intersect_point_line

from plinth_surround import DEC, UV, close_bm, open_bm, uv_map

SIDES = 64
STEP = 2 * math.pi / SIDES
COS = math.cos(STEP / 2)
BEV = 0.008                       # the moat's bevel, 45 degrees
DEPTH = 0.035                     # floor below the deck: the coin's base (z_az_base)
TRIM_EDGE = (0.0428, 0.0633)      # trim line sides from the deck edge, as beside the perimeter moat
TRIM_V = (0.4834, 0.5166)         # Atlas4 piece 3, the side nearer the trench first
TRIM_U = 1.656                    # U per metre along the line, as the perimeter moat's trim
E = 1e-4
UP = Vector((0, 0, 1))


def corner(R, k, z=0.0):
    a = STEP * k
    return Vector((R * math.cos(a), R * math.sin(a), z))


def ang(p):
    return math.atan2(p.y, p.x) % (2 * math.pi)


def seg(p):
    return int(ang(p) // STEP) % SIDES


def apo(k, p):
    a = STEP * (k + 0.5)
    return p.x * math.cos(a) + p.y * math.sin(a)


def in_poly(R, p, eps=0.0):
    return apo(seg(p), p) < R * COS + eps


def on_poly(R, p):
    s = seg(p)
    return min(abs(apo(k % SIDES, p) - R * COS) for k in (s - 1, s, s + 1)) < E


def hit(R, p, d):
    """Where the 2D ray p + t d first meets the polygon of vertex radius R."""
    p, d = Vector(p[:2]), Vector(d[:2]).normalized()
    best = None
    for k in range(SIDES):
        q = intersect_line_line_2d(p, p + 20 * d, corner(R, k).xy, corner(R, k + 1).xy)
        if q is not None and (best is None or (q - p).length < (best - p).length):
            best = q
    return best


def crosses(f, a, b):
    pts = [v.co.xy for v in f.verts]
    if any(intersect_line_line_2d(a, b, pts[i - 1], pts[i]) for i in range(len(pts))):
        return True
    x, y, ins = a.x, a.y, False             # the chord lies wholly inside the face
    for i in range(len(pts)):
        p, q = pts[i - 1], pts[i]
        if (p.y > y) != (q.y > y) and x < p.x + (y - p.y) * (q.x - p.x) / (q.y - p.y):
            ins = not ins
    return ins


def vplane(R, k):
    a = STEP * (k + 0.5)
    return corner(R, k), Vector((math.cos(a), math.sin(a), 0))


class Pool:
    def __init__(self, bm, verts):
        self.bm, self.vs = bm, list(verts)

    def get(self, p):
        for v in self.vs:
            if (v.co - p).length < E:
                return v
        v = self.bm.verts.new(p)
        self.vs.append(v)
        return v


def make(bm, vs, want, uvf, mat, cnl, uvl, nf=None):
    """uvf: vertex -> uv, or uvs in the order of vs; nf: vertex -> corner normal (default: the face's own)."""
    uvs = dict(zip(vs, uvf)) if isinstance(uvf, list) else None
    f = bm.faces.new(vs)
    f.material_index = mat
    f.normal_update()
    if f.normal.dot(want) < 0:
        f.normal_flip()
    for l in f.loops:
        l[uvl].uv = uvs[l.vert] if uvs else uvf(l.vert)
        l[cnl] = nf(l.vert) if nf else f.normal
    return f


class Ring:
    def __init__(self, r_top, deck):
        self.R_TOP, self.DECK = r_top, deck
        self.R_WALL = r_top - BEV
        self.BEV_LOW, self.FLOOR = deck - BEV, deck - DEPTH
        self.TRIM_IN = r_top + TRIM_EDGE[0] / COS
        self.TRIM_OUT = r_top + TRIM_EDGE[1] / COS
        self.TRIM_MID = (self.TRIM_IN + self.TRIM_OUT) / 2
        self.TRIM_Z = deck + 0.001

    def cut(self, bm, mats):
        """Cut the deck along the outline, remove everything on the deck inside it, dissolve cut lines that ran on."""
        R, DECK = self.R_TOP, self.DECK
        col = mats.index("PaintedMetal_Colorable")
        bm.normal_update()

        def deck(f):
            return f.material_index == col and f.normal.z > 0.999 and all(abs(v.co.z - DECK) < E for v in f.verts)
        live = {f for f in bm.faces if deck(f) and min(v.co.xy.length for v in f.verts) < R + 0.3
                and max(v.co.xy.length for v in f.verts) > R * COS - 0.01}
        orig_e, orig_v = set(bm.edges), set(bm.verts)
        segs = [(e.verts[0].co.copy(), e.verts[1].co.copy()) for f in live for e in f.edges]
        for k in range(SIDES):
            fs = [f for f in live if f.is_valid and crosses(f, corner(R, k).xy, corner(R, k + 1).xy)]
            if fs:
                co, no = vplane(R, k)
                res = bmesh.ops.bisect_plane(bm, geom=list({e for f in fs for e in f.edges}) + fs, dist=1e-6,
                                             plane_co=co, plane_no=no)
                live |= {g for g in res["geom"] if isinstance(g, bmesh.types.BMFace)}
        live = {f for f in live if f.is_valid}
        dead = [f for f in bm.faces if all(DECK - 0.15 <= v.co.z <= DECK + 1e-3 and in_poly(R, v.co, 1e-4)
                                           for v in f.verts)]
        bmesh.ops.delete(bm, geom=dead, context="FACES")
        bm.normal_update()

        def on_orig(e):
            m = (e.verts[0].co + e.verts[1].co) / 2
            for a, b in segs:
                p, t = intersect_point_line(m, a, b)
                if -1e-6 <= t <= 1 + 1e-6 and (p - m).length < 1e-5:
                    return True
            return False
        live = {f for f in live if f.is_valid}
        extra = [e for e in {e for f in live for e in f.edges} if e not in orig_e and len(e.link_faces) == 2
                 and e.link_faces[0].material_index == e.link_faces[1].material_index
                 and e.link_faces[0].normal.dot(e.link_faces[1].normal) > 1 - 1e-6 and not on_orig(e)]
        bmesh.ops.dissolve_edges(bm, edges=extra, use_verts=False)

        def straight(v):
            a, b = (e.other_vert(v).co - v.co for e in v.link_edges)
            return a.length > 0 and b.length > 0 and a.normalized().dot(b.normalized()) < -1 + 1e-9
        spare = [v for v in bm.verts if v not in orig_v and len(v.link_edges) == 2 and straight(v)]
        bmesh.ops.dissolve_verts(bm, verts=spare)
        return {"deck_cut": len(live), "removed": len(dead), "dissolved": len(extra), "spare_verts": len(spare)}

    def build(self, bm, mats, cnl, uvl):
        """The ring's bevel and wall from the deck edge the cut left, and one floor face across the ring."""
        R, DECK = self.R_TOP, self.DECK
        col, dark = mats.index("PaintedMetal_Colorable"), mats.index("PaintedMetal_Darker")
        pool = Pool(bm, [v for v in bm.verts if self.FLOOR - 1e-3 < v.co.z < DECK + 1e-3
                         and v.co.xy.length < R + 0.05])
        rim = [e for e in bm.edges if len(e.link_faces) == 1 and e.link_faces[0].material_index == col
               and all(abs(v.co.z - DECK) < E and on_poly(R, v.co) for v in e.verts)]
        k_w = self.R_WALL / R
        radial = lambda v: Vector((-v.co.x, -v.co.y, 0)).normalized()
        bev_n = lambda v: (radial(v) + UP).normalized()
        n, length = 0, 0.0
        for e in rim:
            a, b = e.verts
            length += e.calc_length()
            la = pool.get(Vector((a.co.x * k_w, a.co.y * k_w, self.BEV_LOW)))
            lb = pool.get(Vector((b.co.x * k_w, b.co.y * k_w, self.BEV_LOW)))
            m = (a.co + b.co) / 2
            mid = math.atan2(m.y, m.x)
            th = lambda v: mid + ((math.atan2(v.co.y, v.co.x) - mid + math.pi) % (2 * math.pi) - math.pi)
            want = Vector((-m.x, -m.y, 0)).normalized()
            make(bm, [a, b, lb, la], want + UP, lambda v: Vector((UV * R * th(v), UV * math.sqrt(2) * v.co.z)),
                 col, cnl, uvl, bev_n)
            da = pool.get(Vector((la.co.x, la.co.y, self.FLOOR)))
            db = pool.get(Vector((lb.co.x, lb.co.y, self.FLOOR)))
            make(bm, [la, lb, db, da], want, lambda v: Vector((UV * self.R_WALL * th(v), UV * v.co.z)),
                 dark, cnl, uvl, radial)
            n += 2
        ring = sorted((v for v in pool.vs if v.is_valid and abs(v.co.z - self.FLOOR) < E
                       and on_poly(self.R_WALL, v.co)), key=lambda v: ang(v.co))
        make(bm, ring, UP, lambda v: Vector((UV * v.co.x + 0.37, UV * v.co.y + 0.37)), dark, cnl, uvl)
        perim = 2 * SIDES * R * math.sin(STEP / 2)
        return {"new_faces": n + 1, "rim_edges": len(rim), "rim_cover": round(length / perim, 5),
                "floor_verts": len(ring)}

    def decals(self, ob):
        """Decals inside the trim line go; the trim line runs round; the deck lines crossing it end on it, pointed."""
        me = ob.data
        mats = [m.name if m else "" for m in me.materials]
        bm, cnl, uvl = open_bm(me)
        top = lambda f: all(abs(v.co.z - self.DECK) < 0.01 for v in f.verts)
        rad = lambda f: [v.co.xy.length for v in f.verts]
        dec = [f for f in bm.faces if mats[f.material_index].startswith(DEC) and top(f)]
        a4 = mats.index("Atlas4_Colorable") if "Atlas4_Colorable" in mats else None
        stems = [f for f in dec if f.material_index == a4 and min(rad(f)) < self.R_TOP
                 and max(rad(f)) > self.TRIM_OUT]
        gone = [f for f in dec if f not in stems and all(in_poly(self.TRIM_OUT, v.co, 0.005) for v in f.verts)]
        stray = [f for f in dec if f not in stems and f not in gone and any(in_poly(self.TRIM_OUT, v.co, -0.002)
                                                                              for v in f.verts)]
        rep = {"removed": len(gone), "stems": len(stems), "stray": len(stray)}
        bmesh.ops.delete(bm, geom=gone, context="FACES")
        if a4 is not None and stems:
            up = lambda v: UP
            ins = [bm.verts.new(corner(self.TRIM_IN, k, self.TRIM_Z)) for k in range(SIDES)]
            outs = [bm.verts.new(corner(self.TRIM_OUT, k, self.TRIM_Z)) for k in range(SIDES)]
            du = 2 * self.TRIM_MID * math.sin(STEP / 2) * TRIM_U
            for k in range(SIDES):
                j = (k + 1) % SIDES
                u0, u1 = k * du, (k + 1) * du
                make(bm, [ins[k], ins[j], outs[j], outs[k]], UP,
                     [Vector((u0, TRIM_V[0])), Vector((u1, TRIM_V[0])), Vector((u1, TRIM_V[1])),
                      Vector((u0, TRIM_V[1]))], a4, cnl, uvl, up)
            for f in stems:                  # re-made after the ring, so they draw over it
                m = uv_map(f, uvl)
                vs = sorted((v.co.copy() for v in f.verts), key=lambda c: c.xy.length)
                inner, outer = vs[:2], vs[2:]
                d = ((outer[0] + outer[1]) - (inner[0] + inner[1])).xy.normalized()
                perp = Vector((-d.y, d.x))
                outer.sort(key=lambda c: c.xy.dot(perp))
                ends = []
                for c in outer:                                  # each side stops at the trim line's far edge
                    q = hit(self.TRIM_OUT, c.xy, -d)
                    ends.append(Vector((q.x, q.y, self.TRIM_Z)))
                q = hit(self.TRIM_MID, (outer[0].xy + outer[1].xy) / 2, -d)
                tip = Vector((q.x, q.y, self.TRIM_Z))            # on the trim line's centre line
                bmesh.ops.delete(bm, geom=[f], context="FACES")
                quad = [bm.verts.new(c) for c in (ends[0], ends[1], outer[1], outer[0])]
                make(bm, quad, UP, lambda v: m(v.co), a4, cnl, uvl, up)
                make(bm, [quad[0], quad[1], bm.verts.new(tip)], UP, lambda v: m(v.co), a4, cnl, uvl, up)
            rep["trim_faces"] = SIDES
        close_bm(bm, me)
        return rep


def trench(body_ob, decal_objs, r_top, deck):
    """Cut the ring trench into body_ob and fit the decals round it."""
    me = body_ob.data
    mats = [m.name if m else "" for m in me.materials]
    rg = Ring(r_top, deck)
    bm, cnl, uvl = open_bm(me)
    rep = rg.cut(bm, mats)
    rep.update(rg.build(bm, mats, cnl, uvl))
    close_bm(bm, me)
    rep["decals"] = {ob.name: rg.decals(ob) for ob in decal_objs}
    rep["polys"] = len(me.polygons)
    return rep
