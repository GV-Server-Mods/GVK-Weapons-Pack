"""Weld beads on every structural joint (owner, 2026-11-29), zone by zone.

A bead is Decals #55 on PanelingDarker, laid as a fillet strip across the inside corner where a member meets its
support: edge A on the support, edge B on the member, each lifted 0.8 mm off its own face. A quarter of each leg
lies flat on its face (the toe), so the bead's ragged, see-through edge sits on the plate and only its body crosses
the corner (owner, 2026-11-30: the welds looked like they floated at shallow angles). The joint comes from the
built meshes: the member's evaluated mesh (bevels applied) is cut just off the support (a plane, or the bearing
housing's cylinder), so each bead follows the member's real outline, bevels included, and mitres round every corner
(owner, 2026-11-29: welds round the gusset tips and the bearing mounts, every corner mitred).

- Legs are distances along each face from the joint, scaled by the joint's angle (_k) so a bead keeps about its
  width in an acute or obtuse corner.
- Where a bead runs into another solid it stops on the other beads' edges. Where three beads meet in the corner of
  three faces, each runs on into the corner and is cut on two mitres, one per face it shares with a neighbour: the
  plane square to that face through the corner and the point where the two beads' outer edges cross. The three
  close the corner like a picture frame (owner, 2026-12-01: the flat weld triangle that closed it left slivers and
  caught the light). Where the support turns a convex edge (a flange edge), the bead carries on round it.
- U runs along each run at the bead's texel scale (2048 x 74 px) through the clean window u 0.0303..0.9429
  (atlas-regions.md, "Weld lines"); a corner sharper than 20 degrees starts a new strip, so the ripples meet on the
  mitre.
Each builder clears only its own prefix.
"""
import math
import bpy
import bmesh
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
import common as C
import build_decals as D
import build_azimuth_body as AB
import build_equipment as EQ
import build_pod_details as PD

U0, U1 = 0.0303, 0.9429
WIN = U1 - U0
LIFT = 0.0008                   # owner, 2026-11-30: at 1.5 mm the welds floated at shallow angles; decal_snap keeps 0.6
LIFT_BEVEL = 0.0015             # the old lift, for a strip that dips under MIN_GAP at LIFT (laid over a bevel)
MIN_GAP = 0.0005
TOE = 0.25                      # each fillet's edge lies flat on its face this far (of its leg) toward the joint
DEC = ("Atlas", "Paneling", "Decals", "ButtonsAtlas", "TextAtlas")
_SOLIDS = None                  # BVH of the metal, set by each builder for the clearance check
H0 = 0.0005                     # members are cut this far off their support
EPS = 1e-4
STEP = 0.004                    # blockers are found along the joint at this spacing
MERGE = 0.0005                  # joint points closer than this are one (a bevel's corner fan gives specks)
CREASE = math.cos(math.radians(5.0))    # faces bent less than this are one face (a bevel's quads are not flat)
MITRE = 3.0                     # a mitre reaches at most this many legs from its corner
CORNER = math.radians(20.0)
X, Y, Z = Vector((1.0, 0.0, 0.0)), Vector((0.0, 1.0, 0.0)), Vector((0.0, 0.0, 1.0))


class Plane:
    curved = False

    def __init__(self, n, p):
        self.n = Vector(n).normalized()
        self.c = self.n.dot(Vector(p))
        self.e1 = self.n.cross(X if abs(self.n.x) < 0.9 else Y).normalized()
        self.e2 = self.n.cross(self.e1)

    def f(self, p):
        return self.n.dot(p) - self.c

    def grad(self, p):
        return self.n

    def cut(self, a, b, h):
        fa, fb = self.f(a) - h, self.f(b) - h
        return a.lerp(b, fa / (fa - fb))

    def to2d(self, p, prev=None):
        return Vector((self.e1.dot(p), self.e2.dot(p)))

    def from2d(self, q):
        return self.e1 * q.x + self.e2 * q.y + self.n * self.c

    def dir3d(self, q):
        return self.e1 * q.x + self.e2 * q.y


class Cylinder:
    """Outer face of a cylinder; its 2D is (arc length, distance along the axis)."""
    curved = True

    def __init__(self, c, axis, r):
        self.c, self.a, self.r = Vector(c), Vector(axis).normalized(), r
        self.e1 = self.a.cross(X if abs(self.a.x) < 0.9 else Y).normalized()
        self.e2 = self.a.cross(self.e1)

    def _q(self, p):
        q = p - self.c
        return q - self.a * self.a.dot(q)

    def f(self, p):
        return self._q(p).length - self.r

    def grad(self, p):
        return self._q(p).normalized()

    def cut(self, a, b, h):
        lo, hi = (a, b) if self.f(a) < h else (b, a)
        for _ in range(30):
            m = 0.5 * (lo + hi)
            lo, hi = (m, hi) if self.f(m) < h else (lo, m)
        return 0.5 * (lo + hi)

    def to2d(self, p, prev=None):
        q = self._q(p)
        s = math.atan2(q.dot(self.e2), q.dot(self.e1)) * self.r
        if prev is not None:
            per = 2.0 * math.pi * self.r
            s += per * round((prev.x - s) / per)
        return Vector((s, self.a.dot(p - self.c)))

    def from2d(self, q):
        t = q.x / self.r
        return self.c + self.a * q.y + (self.e1 * math.cos(t) + self.e2 * math.sin(t)) * self.r


def _k(nm, ns):
    """Leg scale for a member face (normal nm) on a support (ns): 1 at 90 degrees, longer in an acute corner."""
    phi = math.pi - math.acos(max(-1.0, min(1.0, nm.dot(ns))))
    return max(0.6, min(2.1, math.sin(0.25 * math.pi) / max(1e-3, math.sin(0.5 * phi))))


def _f_at(d, n_on, n_t):
    """Level, off plane n_t, of a point d along a face of normal n_on from where the face meets that plane."""
    return d * math.sqrt(max(0.0, 1.0 - n_on.dot(n_t) ** 2))


def _leg(v, *args):
    return v(*args) if callable(v) else v


def _parts(bm):
    """Connected parts of bm: (verts, lo, hi) each."""
    seen, out = set(), []
    for v in bm.verts:
        if v in seen:
            continue
        comp, stack = [], [v]
        seen.add(v)
        while stack:
            a = stack.pop()
            comp.append(a)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b not in seen:
                    seen.add(b)
                    stack.append(b)
        out.append((comp, Vector([min(q.co[i] for q in comp) for i in range(3)]),
                    Vector([max(q.co[i] for q in comp) for i in range(3)])))
    return out


def _member(name, pick=None):
    """World-space, triangulated copy of an object's evaluated mesh; pick(lo, hi) keeps the parts it accepts."""
    obj = bpy.data.objects[name]
    dg = obj.users_scene[0].view_layers[0].depsgraph
    dg.update()
    ev = obj.evaluated_get(dg)
    bm = bmesh.new()
    bm.from_mesh(ev.to_mesh())
    ev.to_mesh_clear()
    bm.transform(obj.matrix_world)
    if pick:
        drop = [v for comp, lo, hi in _parts(bm) if not pick(lo, hi) for v in comp]
        bmesh.ops.delete(bm, geom=drop, context='VERTS')
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    bm.normal_update()
    return bm


def _samples(lv, p0, p1, n, h, step=math.radians(2.0)):
    """Points on a curved level between p0 and p1, inside a flat face of normal n."""
    m = int(lv._q(p0).angle(lv._q(p1), 0.0) / step)
    out = []
    for i in range(1, m + 1):
        q = p0.lerp(p1, i / (m + 1))
        for _ in range(6):
            g = lv.grad(q)
            g = g - n * g.dot(n)
            q = q - g * ((lv.f(q) - h) / max(1e-9, g.length_squared))
        out.append(q)
    return out


def _sections(bm, lv, h):
    """Closed loops where bm crosses level h of lv: points with the mesh edge each lies on (None inside a face) and
    the face the loop crosses to the next point."""
    bm.verts.index_update()
    bm.edges.index_update()
    bm.faces.index_update()
    fv = [lv.f(v.co) - h for v in bm.verts]
    cut = {}
    for e in bm.edges:
        a, b = e.verts
        if (fv[a.index] < 0.0) != (fv[b.index] < 0.0):
            cut[e.index] = (e, lv.cut(a.co, b.co, h))
    links = {}
    for f in bm.faces:
        ce = [e.index for e in f.edges if e.index in cut]
        if len(ce) == 2:
            links.setdefault(ce[0], []).append((f, ce[1]))
            links.setdefault(ce[1], []).append((f, ce[0]))
    loops, used = [], set()
    for e0 in cut:
        if e0 in used:
            continue
        loop, e, came = [], e0, -1
        while True:
            used.add(e)
            nxt = [(f, e2) for f, e2 in links.get(e, ()) if f.index != came]
            if not nxt:
                loop = None
                break
            f, e2 = nxt[0]
            loop.append({"p": cut[e][1], "edge": cut[e][0], "face": f})
            if lv.curved:
                loop += [{"p": q, "edge": None, "face": f} for q in _samples(lv, cut[e][1], cut[e2][1], f.normal, h)]
            came, e = f.index, e2
            if e == e0:
                break
        if loop and len(loop) > 2:
            loops.append(loop)
    return loops


def _prep(el, lv, s):
    """Joint point on the support (p0), the way up the member (U), edge B and its normal, the member face's normal."""
    p = el["p"]
    g = lv.grad(p)
    e = el["edge"]
    faces = [f for f in (e.link_faces if e is not None else [el["face"]]) if f.normal.length > 0.5]
    ns = [f.normal.copy() for f in faces] or [el["face"].normal.copy()]
    if len(ns) == 2 and ns[0].dot(ns[1]) < CREASE:          # a crease: up its edge
        U = (e.verts[1].co - e.verts[0].co).normalized()
        U = U if U.dot(g) > 0.0 else -U
    else:
        ns = ns[:1]
        U = (g - ns[0] * g.dot(ns[0])).normalized()
    gi = [(g - n * g.dot(n)).normalized() for n in ns]
    p0 = p - U * (lv.f(p) / max(1e-6, U.dot(g)))
    # A crease takes the shorter of its two faces' reaches: an oblique member's faces reach very differently along it.
    lam = min(_leg(s, n, p) * _k(n, g) / max(0.4, U.dot(q)) for n, q in zip(ns, gi))
    el.update(p0=p0, B=p0 + U * lam, nB=sum(ns, Vector()).normalized(), nM=el["face"].normal.copy())


def _crease(el):
    e = el["edge"]
    return e is not None and len(e.link_faces) == 2 and e.link_faces[0].normal.dot(e.link_faces[1].normal) < CREASE


def _merge(els, closed):
    """Joint points with specks (closer than MERGE) dropped; a crease outlasts its speck, an open path's ends stay."""
    keep = [els[0]]
    for el in els[1:]:
        if (el["p"] - keep[-1]["p"]).length > MERGE:
            keep.append(el)
        elif (el is els[-1] and not closed) or (_crease(el) and not _crease(keep[-1]) and len(keep) > 1):
            keep[-1] = el
    if closed and len(keep) > 1 and (keep[-1]["p"] - keep[0]["p"]).length <= MERGE:
        keep = keep[1:] if _crease(keep[-1]) and not _crease(keep[0]) else keep[:-1]
    return keep


def _blocker(p, regions):
    for r in regions:
        if all(n.dot(p) - c < EPS for n, c in r["planes"]):
            return r
    return None


def _meet(p0, e0, p1, e1):
    """Where the line p0 + e0 t meets p1 + e1 u (2D); halfway between the points when they turn less than 15
    degrees, where lines offset by different legs would meet far off."""
    den = e0.x * e1.y - e0.y * e1.x
    if abs(den) < 0.26 and e0.dot(e1) > 0.0:
        return 0.5 * (p0 + p1)
    return p0 + e0 * (((p1.x - p0.x) * e1.y - (p1.y - p0.y) * e1.x) / den)


def _join(q, e0, d0, l0, e1, d1, l1):
    """Corner of the offset lines (direction e, offset d times leg l) either side of 2D point q, mitred, cut back
    along the bisector where the mitre would reach past MITRE legs."""
    x = _meet(q + d0 * l0, e0, q + d1 * l1, e1)
    lim = MITRE * max(l0, l1)
    if (x - q).length > lim:
        b = d0 * l0 + d1 * l1
        x = q + (b.normalized() * lim if b.length > 1e-9 else d0 * l0)
    return x


def _clip(bm, faces, clips):
    """A strip's faces cut at each three-way corner, on each mitre plane (a point, the normal toward the side that
    goes): the faces with a corner within D of end plane (nT, cT) and within R of corner O."""
    for O, nT, cT, D, R, planes in clips:
        sel = [f for f in faces if any(nT.dot(v.co) - cT < D and (v.co - O).length < R for v in f.verts)]
        if not sel:
            continue
        ss = set(sel)
        keep = [f for f in faces if f not in ss]
        for co, no in planes:
            geom = sel + list({e for f in sel for e in f.edges}) + list({v for f in sel for v in f.verts})
            res = bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-6, plane_co=co, plane_no=no, clear_outer=True)
            sel = [g for g in res["geom"] if isinstance(g, bmesh.types.BMFace) and g.is_valid]
        faces = keep + sel
    return faces


def _strip(bm, uvl, rows, w, stats, vr=None, clips=()):
    """Bead through rows of (A, nA, sA, B, nB, sB): a point on each face, that face's normal into the air, and the
    point's distance along the joint. Each repeat boundary gets a row, each side's vertex where its own distance
    reaches it. vr: the V span from A to B, when the strip is part of a bead (fold). clips: (corner, reach, mitre
    planes) for each end that closes a three-way corner (_path)."""
    k = 74.0 / (2048.0 * w)                     # U per metre
    L = WIN / k                                  # metres per repeat
    if rows[-1][2] + rows[-1][5] < rows[0][2] + rows[0][5]:
        rows = rows[::-1]
    out = [rows[0]]
    for r0, r1 in zip(rows[:-1], rows[1:]):
        m0, m1 = 0.5 * (r0[2] + r0[5]), 0.5 * (r1[2] + r1[5])
        for n in range(math.floor(m0 / L) + 1, math.ceil(m1 / L)):
            b, tm = n * L, (n * L - m0) / (m1 - m0)
            row = []
            for p, nn, s in ((0, 1, 2), (3, 4, 5)):
                t = (b - r0[s]) / (r1[s] - r0[s]) if abs(r1[s] - r0[s]) > 1e-9 else tm
                t = t if 0.0 < t < 1.0 else tm
                row += [r0[p].lerp(r1[p], t), r0[nn].lerp(r1[nn], t).normalized(), r0[s] + (r1[s] - r0[s]) * t]
            out.append(tuple(row))
        out.append(r1)
    for r in out:
        wd = (r[0] - r[3]).length
        if wd > stats["wmax"][0]:
            stats["wmax"] = (round(wd, 4), tuple(round(c, 3) for c in r[0]))
    A0, nA0, _, B0, nB0, _ = out[0]
    flip = (out[1][0] - A0).cross(B0 - A0).dot(nA0 + nB0) < 0.0
    v0, v1 = vr or (D.UV_DEC_WELD_55[1], D.UV_DEC_WELD_55[3])
    toes = [None if vr else _toes(A, nA, B, nB) for A, nA, _, B, nB, _ in out]
    toes = toes if all(t is not None for t in toes) else None

    def lay(toes, lift):
        cols = []                               # per row: (vertex, distance along the joint, V), A side first
        for j, (A, nA, sA, B, nB, sB) in enumerate(out):
            pts = [(A, nA, sA), (B, nB, sB)]
            if toes:
                pts[1:1] = [(toes[j][0], nA, sA), (toes[j][1], nB, sB)]
            ls = [0.0]
            for p, q in zip(pts[:-1], pts[1:]):
                ls.append(ls[-1] + (q[0] - p[0]).length)
            cols.append([(bm.verts.new(P + nn * lift), s, (v1 - (v1 - v0) * l / ls[-1]) if flip
                          else (v0 + (v1 - v0) * l / ls[-1])) for (P, nn, s), l in zip(pts, ls)])
        faces = []
        for i in range(len(out) - 1):
            r0, r1 = out[i], out[i + 1]
            n = math.floor(0.25 * (r0[2] + r0[5] + r1[2] + r1[5]) / L)
            u = lambda s: U0 + (s - n * L) * k
            R0, R1 = cols[i], cols[i + 1]
            for c in range(len(R0) - 1):
                q = (R0[c + 1], R1[c + 1], R1[c], R0[c]) if flip else (R0[c], R1[c], R1[c + 1], R0[c + 1])
                f = bm.faces.new([p[0] for p in q])
                f.smooth = True
                faces.append(f)
                for lp, (_, s, vv) in zip(f.loops, q):
                    uu = u(s)
                    lp[uvl].uv = (uu, vv)
                    stats["u"] = (min(stats["u"][0], uu), max(stats["u"][1], uu))
        if clips:
            faces = _clip(bm, faces, clips)
        return list({v for f in faces for v in f.verts}), faces

    # Toes where they clear the metal; else the plain strip; and where even that dips (beads over bevels), the old lift.
    for t, lift, key in ((toes, LIFT, "toed"), (None, LIFT, "plain"), (None, LIFT_BEVEL, "old lift")):
        if key == "toed" and t is None:
            continue
        vs, fs = lay(t, lift)
        if key == "old lift" or _clear(fs):
            break
        bmesh.ops.delete(bm, geom=vs, context="VERTS")
    stats[key] = stats.get(key, 0) + 1
    stats["beads"] += 1


def _clear(faces):
    """Each face at least MIN_GAP off the metal under it, sampled as decal_snap.gaps does (7 points per triangle,
    along the triangle's own normal), on both ways of splitting a quad, since a twisted one folds either way. A
    triangle that faces away from its quad fails too: a toe's sliver quad at a mitred end can fold over, and the
    game culls the back-facing half, leaving a hole."""
    bary = ((.96, .02, .02), (.02, .96, .02), (.02, .02, .96), (1 / 3, 1 / 3, 1 / 3), (.5, .5, 0), (0, .5, .5), (.5, 0, .5))
    for f in faces:
        f.normal_update()
        vs = [v.co for v in f.verts]
        if len(vs) == 3:
            tris = [vs]
        elif len(vs) == 4:
            tris = [(vs[0], vs[1], vs[2]), (vs[0], vs[2], vs[3]), (vs[1], vs[2], vs[3]), (vs[1], vs[3], vs[0])]
        else:                                   # a mitre's cut leaves a few n-gons: as a fan
            tris = [(vs[0], vs[j], vs[j + 1]) for j in range(1, len(vs) - 1)]
        for t in tris:
            n = (t[1] - t[0]).cross(t[2] - t[0])
            if n.length < 1e-12:
                continue
            n = n.normalized()
            if n.dot(f.normal) < 0.5:
                return False
            if _SOLIDS is None:
                continue
            for b in bary:
                p = t[0] * b[0] + t[1] * b[1] + t[2] * b[2]
                h = _SOLIDS.ray_cast(p + n * 0.0025, -n, 0.0125)
                if h[0] is not None and abs(h[1].dot(n)) > 0.7 and h[3] - 0.0025 < MIN_GAP:
                    return False
    return True


def _solids(col):
    """BVH of every opaque face in col as built (modifiers applied), for _clear."""
    dg = bpy.context.evaluated_depsgraph_get()
    P, T = [], []
    for o in list(col.all_objects):
        if o.type != 'MESH' or "_Weld" in o.name:
            continue
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        mats = [m.name if m else "" for m in me.materials]
        b0 = len(P)
        P += [ev.matrix_world @ v.co for v in me.vertices]
        T += [tuple(b0 + i for i in p.vertices) for p in me.polygons
              if not (mats[p.material_index] if p.material_index < len(mats) else "").startswith(DEC)]
        ev.to_mesh_clear()
    return BVHTree.FromPolygons(P, T)


def _toes(A, nA, B, nB):
    """Where a fillet's toes end: TOE of the way from A and from B toward the joint line, the line where the two
    faces meet, at its point nearest the row (on a mitred row, the corner foot). None where the faces are near
    parallel or the strip does not span an inside corner (the halves of a convex fold)."""
    c = nA.dot(nB)
    if 1.0 - c * c < 0.09 or (B - A).dot(nA) < 1e-4 or (A - B).dot(nB) < 1e-4:
        return None
    dA, dB = nA.dot(A), nB.dot(B)
    x0 = ((dA - dB * c) * nA + (dB - dA * c) * nB) / (1.0 - c * c)
    j = nA.cross(nB).normalized()
    C = x0 + j * (0.5 * (A + B) - x0).dot(j)
    return A + (C - A) * TOE, B + (C - B) * TOE


def _untangle_b(lv, Q, E, rows):
    """Rows whose member edge B runs backward along the joint share one B, so their quad closes to a triangle instead
    of folding over: B is measured up a crease where there is one, and a leaning crease (an X-frame arm's foot, an
    arm meeting the bearing housing) carries it past its neighbour. The kept B is the one the next edge still runs
    forward from."""
    n, m = len(rows), len(E)
    for _ in range(n):
        Bq = [lv.to2d(r[2], Q[i]) for i, r in enumerate(rows)]
        j = next((j for j in range(m) if (Bq[(j + 1) % n] - Bq[j]).dot(E[j]) < -EPS), None)
        if j is None:
            return
        i0, i1 = j, (j + 1) % n
        nxt = (j + 1) % m if (j + 1 < m or m == n) else None
        keep0 = nxt is None or (Bq[(i1 + 1) % n] - Bq[i0]).dot(E[nxt]) >= -EPS
        if keep0:
            rows[i1] = rows[i1][:2] + rows[i0][2:]
        else:
            rows[i0] = rows[i0][:2] + rows[i1][2:]


def _run(bm, uvl, run, stats, clips=()):
    """One strip through rows of (A, nA, B, nB); U from the midline's length, each edge's share along the run."""
    M = [0.5 * (A + B) for A, _, B, _ in run]
    s, out = 0.0, []
    for i, (A, nA, B, nB) in enumerate(run):
        s += (M[i] - M[i - 1]).length if i else 0.0
        T = (M[min(i + 1, len(run) - 1)] - M[max(i - 1, 0)]).normalized()
        out.append((A, nA, s + (A - M[i]).dot(T), B, nB, s + (B - M[i]).dot(T)))
    s0 = min(min(r[2], r[5]) for r in out)          # a mitred end reaches back past the midline's start
    out = [(A, nA, sA - s0, B, nB, sB - s0) for A, nA, sA, B, nB, sB in out]
    _strip(bm, uvl, out, sum((A - B).length for A, _, B, _ in run) / len(run), stats, clips=clips)


def _path(bm, uvl, lv, els, closed, a, ends, sign, stats):
    """Bead along prepared elements: A mitred round the corners on the support, each open end per its spec
    (plane normal, c, leg on the support, leg on the member, bevel), or square for None."""
    if not closed:
        els = _merge(els, False)
        if len(els) < 2:
            return
    Q, prev = [], None
    for el in els:
        prev = lv.to2d(el["p0"], prev)
        Q.append(prev)
    n = len(els)
    m = n if closed else n - 1
    E = [(Q[(j + 1) % n] - Q[j]).normalized() for j in range(m)]
    DA = [Vector((E[j].y, -E[j].x)) * sign for j in range(m)]
    legs = [_leg(a, els[j]["nM"], E[j], 0.5 * (els[j]["p0"] + els[(j + 1) % n]["p0"])) *
            _k(els[j]["nM"], lv.grad(els[j]["p0"])) for j in range(m)]
    rows, pres, mit = [], {}, {}
    for i, el in enumerate(els):
        if closed or 0 < i < n - 1:
            j0, j1 = (i - 1) % m, i % m
            A = lv.from2d(_join(Q[i], E[j0], DA[j0], legs[j0], E[j1], DA[j1], legs[j1]))
            rows.append((A, lv.grad(A), el["B"], el["nB"]))
            continue
        j = 0 if i == 0 else m - 1
        A = lv.from2d(Q[i] + DA[j] * legs[j])
        nA, B = lv.grad(A), el["B"]
        spec = ends[0 if i == 0 else 1]
        if spec:
            nT, cT, LS, LM, bev = spec

            def on(P, d, lev):                  # P moved along d to level lev off the end plane
                t = nT.dot(d)
                return P + d * ((lev - (nT.dot(P) - cT)) / t) if abs(t) > 1e-6 else P
            d3, dB = lv.dir3d(E[j]), (els[j + 1]["p0"] - els[j]["p0"]).normalized()
            A0, B0 = A, B
            A, B = on(A0, d3, _f_at(LS, nA, nT)), on(B0, dB, _f_at(LM, els[j]["nM"], nT))
            if bev:
                # Round a convex support edge: a row where the bevel starts, then the edge row on the bevel.
                pres[i] = (on(A0, d3, _f_at(LS + bev, nA, nT)), nA, on(B0, dB, _f_at(bev, els[j]["nM"], nT)), el["nB"])
                A, nA = A + (nT - nA) * (0.5 * bev), (nA - nT).normalized()
            elif LS > 0.0 and LM > 0.0 and not lv.curved:
                # A three-way corner, a bead along the end plane on each face: on to the end plane, then cut on the
                # mitres. A and B, where the beads' outer edges cross, fix them; every cut lies within D of the end
                # plane, and K, D back along the bead, is on the side that stays.
                nM = els[j]["nM"]
                O = _solve([(nA, nA.dot(A0)), (nM, nM.dot(B0)), (nT, cT)])
                D = 1.5 * max(nT.dot(A) - cT, nT.dot(B) - cT) + 0.002
                K = 0.5 * (on(A0, d3, D) + on(B0, dB, D))
                planes = []
                for nf, Xf in ((nA, A), (nM, B)):
                    mn = nf.cross(Xf - O).normalized()
                    planes.append((O, mn if mn.dot(K - O) < 0.0 else -mn))
                A, B = on(A0, d3, 0.0), on(B0, dB, 0.0)
                mit[i] = (O, nT, cT, D, D + 4.0 * max((A - O).length, (B - O).length), planes)
        rows.append((A, nA, B, el["nB"]))
    _untangle_b(lv, Q, E, rows)
    turn = [(closed or 0 < i < n - 1) and E[(i - 1) % m].angle(E[i % m], 0.0) > CORNER for i in range(n)]
    cuts = [i for i in range(n) if turn[i]]
    if closed and not cuts:
        runs = [rows + rows[:1]]
    elif closed:
        runs = [[rows[q % n] for q in range(c, c1 + (n if c1 <= c else 0) + 1)]
                for c, c1 in zip(cuts, cuts[1:] + cuts[:1])]
    else:
        b = [0] + cuts + [n - 1]
        runs = [rows[b[q]:b[q + 1] + 1] for q in range(len(b) - 1)]
        if 0 in pres:
            runs[0].insert(1, pres[0])
        if n - 1 in pres:
            runs[-1].insert(len(runs[-1]) - 1, pres[n - 1])
    for k, run in enumerate(runs):
        if len(run) >= 2:
            clips = [mit[i] for i, kk in ((0, 0), (n - 1, len(runs) - 1)) if i in mit and k == kk]
            stats["mitred"] += len(clips)
            _run(bm, uvl, run, stats, clips)


def _bisect(a, b, regions):
    """Between points a and b, one blocked and one not: the free side of the boundary and the blocking region."""
    lo, hi = (0.0, 1.0) if _blocker(a, regions) is None else (1.0, 0.0)
    for _ in range(24):
        t = 0.5 * (lo + hi)
        if _blocker(a.lerp(b, t), regions) is None:
            lo = t
        else:
            hi = t
    return a.lerp(b, lo), _blocker(a.lerp(b, hi), regions)


def weld(bm, uvl, mem, lv, a, s, stats, h=H0, regions=()):
    """Beads wherever member mesh mem meets support lv. a(n, E, p) or a number: the leg on the support for a member
    face of normal n along 2D direction E; s(n, p) or a number: the leg up the member. regions: convex solids that
    stop the bead, {"planes": [(n, c)], inside where every n.p - c < 0, "ends": one end spec (leg on the support,
    leg on the member, bevel) for every plane, a list of one per plane, or None for a square end}. h: how far off
    the support to cut the member, past any bevel on its contact edges."""
    for loop in _sections(mem, lv, h):
        for el in loop:
            _prep(el, lv, s)
        if not lv.curved:
            # On a flat support the outline is straight between creases: points inside a face (triangle diagonals)
            # only add zigzags, where an oblique face lands them a fraction of a millimetre past the crease.
            cr = [el for el in loop if _crease(el)]
            loop = cr if len(cr) >= 3 else loop
        loop = _merge(loop, True)
        if len(loop) < 3:
            continue
        Q, prev = [], None
        for el in loop:
            prev = lv.to2d(el["p0"], prev)
            Q.append(prev)
        sign = 1.0 if sum(Q[i - 1].x * Q[i].y - Q[i].x * Q[i - 1].y for i in range(len(Q))) > 0.0 else -1.0
        if not regions:
            _path(bm, uvl, lv, loop, True, a, (None, None), sign, stats)
            continue
        # Walk the loop in short steps; at each boundary of a blocked stretch, a cut element with its end spec.
        seq, n = [], len(loop)
        for i in range(n):
            ea, eb = loop[i], loop[(i + 1) % n]
            free = _blocker(ea["p"], regions) is None
            seq.append(("el", ea, free))
            k = max(1, math.ceil((eb["p"] - ea["p"]).length / STEP))
            for q in range(1, k + 1):
                p = ea["p"].lerp(eb["p"], q / k)
                fr = _blocker(p, regions) is None
                if fr != free:
                    x, reg = _bisect(ea["p"].lerp(eb["p"], (q - 1) / k), p, regions)
                    j = max(range(len(reg["planes"])), key=lambda t: reg["planes"][t][0].dot(x) - reg["planes"][t][1])
                    end = reg["ends"][j] if isinstance(reg["ends"], list) else reg["ends"]
                    spec = None if end is None else tuple(reg["planes"][j]) + tuple(end)
                    cel = {"p": x, "edge": None, "face": ea["face"]}
                    _prep(cel, lv, s)
                    seq.append(("cut", cel, fr, spec))
                    free = fr
        if not any(t[0] == "cut" for t in seq):
            if seq[0][2]:
                _path(bm, uvl, lv, loop, True, a, (None, None), sign, stats)
            continue
        start = next(i for i, t in enumerate(seq) if t[0] == "cut" and t[2])
        cur = None
        for t in seq[start:] + seq[:start]:
            if t[0] == "cut" and t[2]:
                cur = ([t[1]], t[3])
            elif t[0] == "cut":
                if cur:
                    els = cur[0] + [t[1]]
                    if len(els) >= 2:
                        _path(bm, uvl, lv, els, False, a, (cur[1], t[3]), sign, stats)
                cur = None
            elif cur and t[2]:
                cur[0].append(t[1])


def _solve(rows):
    """The point on three planes, rows of (n, n.p)."""
    return Matrix([r[0] for r in rows]).inverted() @ Vector([r[1] for r in rows])


def fold(bm, uvl, ends, nA, nB, la, lb, stats):
    """Bead along a straight fold between flat faces A and B (normals nA, nB into the air). ends: two rows (A, M, B),
    a point la onto A, the fold point and a point lb onto B. Over a convex fold the bead is two strips meeting on the
    edge, lifted along the faces' mean normal there, so it clears the edge; in a concave one it is a fillet across
    the corner. U follows the fold, so a slanted end shears the ripples a little."""
    (A0, M0, B0), (A1, M1, B1) = ends
    if (A1 - A0).cross(M0 - A0).dot(nA + nB) < 0.0:            # _strip's winding test: run the other way, never flip
        (A0, M0, B0), (A1, M1, B1) = (A1, M1, B1), (A0, M0, B0)
    s1, w = (M1 - M0).length, la + lb
    if (B0 - M0).dot(nA) < 0.0:
        nM = (nA + nB).normalized()
        v0, v1 = D.UV_DEC_WELD_55[1], D.UV_DEC_WELD_55[3]
        vm = v0 + (v1 - v0) * la / w
        _strip(bm, uvl, [(A0, nA, 0.0, M0, nM, 0.0), (A1, nA, s1, M1, nM, s1)], w, stats, (v0, vm))
        _strip(bm, uvl, [(M0, nM, 0.0, B0, nB, 0.0), (M1, nM, s1, B1, nB, s1)], w, stats, (vm, v1))
    else:
        _strip(bm, uvl, [(A0, nA, 0.0, B0, nB, 0.0), (A1, nA, s1, B1, nB, s1)], w, stats)


def _wing_joint(g, top):
    """Where a wing's top or bottom face crosses the plate's side plane: its ends on the plate's front and back
    outer edges (EQ.wing_layout)."""
    (a0, a1), (b0, b1), P = g["a"], g["b"], g["P"]
    e = (lambda lam: a1 - (a1 - b1) * lam / EQ.WING_LEN) if top else (lambda lam: a0 + (b0 - a0) * lam / EQ.WING_LEN)
    return P(0.0, e(0.0)), P(g["lam_b"], e(g["lam_b"])) - g["nf"] * g["tw"]


def _aabb(lo, hi):
    """A box's planes, inside where n.p - c < 0: -x, +x, -y, +y, -z, +z."""
    return [(-X, -lo.x), (X, hi.x), (-Y, -lo.y), (Y, hi.y), (-Z, -lo.z), (Z, hi.z)]


def ribbed(bm, uvl, walls, ribs, up, zf, a_w, s_w, a_r, s_r, a_toe, a_end, stats, h_w=H0):
    """A ribbed box on a flange face facing up (an axis, either way) at zf along that axis: its walls on the flange,
    every rib on the flange and on its wall, wrapped round the rib's toe (a_toe(p)) and far end (a_end(p)), the three
    beads mitred in each corner where a rib's foot meets the wall and the flange. The walls' flats lie on their
    bounding box."""
    (_, wlo, whi), = _parts(walls)
    boxes = [(lo, hi) for _, lo, hi in _parts(ribs)]
    flange = Plane(up, Vector([abs(c) for c in up]) * zf)
    A0, A1 = [a for a in (X, Y, Z) if abs(a.dot(up)) < 0.5]
    weld(bm, uvl, walls, flange, a_w, s_w, stats, h=h_w,
         regions=[{"planes": _aabb(lo, hi), "ends": (a_r, a_r, 0.0)} for lo, hi in boxes])
    weld(bm, uvl, ribs, flange, lambda n, E, p: a_toe(p) if abs(n.dot(up)) > 0.05 else a_r, s_r, stats,
         regions=[{"planes": _aabb(wlo, whi), "ends": (a_w, s_r, 0.0)}])
    under = {"planes": [(up, flange.c)], "ends": (s_w, s_r, 0.0)}
    for nw, pw in ((-A0, wlo), (A0, whi), (-A1, wlo), (A1, whi)):
        weld(bm, uvl, ribs, Plane(nw, pw), lambda n, E, p: a_end(p) if abs(n.dot(up)) > 0.5 else a_r, s_r, stats,
             regions=[under])


def build_zone1_welds(col, d):
    """X frames, braces, bearings, equipment box, motor saddle and the armour mounts."""
    global _SOLIDS
    C.clear_collection_objects(col, prefix="AzB_Weld")
    _SOLIDS = _solids(col)
    stats = {"u": (9.0, -9.0), "beads": 0, "mitred": 0, "wmax": (0.0, None)}
    bm_f, bm_b = bmesh.new(), bmesh.new()
    uf, ub = bm_f.loops.layers.uv.verify(), bm_b.loops.layers.uv.verify()
    z0, zp, zt = d["z_deck"], d["z_pivot"], d["z_plate_bot"]
    xi, xo, ft, tt = d["frame_x_in"], d["frame_x_out"], d["x_base_t"], d["x_top_t"]

    # 1-3. Frames on their base flanges and under their top foot plates (cut below the top edges' 12 mm bevel), and
    # every arm into its bearing housing all the way round: 8 mm onto the housing past the frame faces (its flat
    # ends 1 cm out), 12 mm round the arms' sides.
    frame = _member("AzB_XFrame")
    weld(bm_f, uf, frame, Plane(Z, (0.0, 0.0, z0 + ft)), 0.012, 0.015, stats)
    weld(bm_f, uf, frame, Plane(-Z, (0.0, 0.0, zt - tt)), 0.012, 0.015, stats, h=0.013)
    weld(bm_f, uf, frame, Cylinder((0.0, 0.0, zp), X, d["brg_housing"][2]),
         lambda n, E, p: 0.008 + 0.004 * abs(E.y), 0.012, stats)
    # 4, 5. Outriggers into the posts' outer faces and onto their pads, cross ties into the posts' inner faces.
    brace = _member("AzB_BraceFrame")
    for sx in (-1, 1):
        weld(bm_f, uf, brace, Plane(X * sx, (sx * xo, 0.0, 0.0)), 0.012, 0.012, stats)
        weld(bm_f, uf, brace, Plane(-X * sx, (sx * xi, 0.0, 0.0)), 0.012, 0.015, stats)
    weld(bm_f, uf, brace, Plane(Z, (0.0, 0.0, z0 + 0.035)), 0.012, 0.015, stats)

    # 6, 7. Equipment box on its deck flange (ribs' tops 1 cm under the box's chamfers) and the motor saddle under
    # its flange (cut below the walls' 8 mm top bevel, which dips to 9.4 mm at the corners where Blender clamps it;
    # the front and rear ribs' toes 2 mm short of the flange's bevel, the ribs' ends 1 cm over the walls' chamfers).
    lay = EQ.armour_layout(d)
    ribbed(bm_b, ub, _member("AzB_ArmBox", lambda lo, hi: hi.z > -0.6), _member("AzB_ArmRibs"), Z, z0 + lay["ft"],
           0.012, 0.012, 0.008, 0.008, lambda p: 0.005, lambda p: 0.004, stats)
    zs0, zs1, sxh, syh, *_ = AB.saddle_layout(d)
    ribbed(bm_b, ub, _member("AzB_MotorSaddle", lambda lo, hi: lo.z < zs1 - 0.05), _member("AzB_MotorSaddleRibs"),
           -Z, zs1, 0.010, 0.010, 0.007, 0.007, lambda p: 0.0015 if abs(p.y) > syh else 0.007,
           lambda p: 0.005 if abs(p.y) > syh - 0.04 else 0.007, stats, h_w=0.012)
    # 7b. Each azimuth drive's gearbox on its base flange, all the way round (its foot has no bevel); 8 mm onto the
    # flange, clear of the rivets 2 cm out.
    bm_d = bmesh.new()
    ud = bm_d.loops.layers.uv.verify()
    drives = _member("AzB_AzDriveGearbox", lambda lo, hi: abs(lo.z - (z0 + 0.035)) < 1e-3)
    weld(bm_d, ud, drives, Plane(Z, (0.0, 0.0, z0 + 0.035)), 0.008, 0.010, stats)

    # 8. Upper plate into its foot rail and up into its top flange; each gusset on the plate's back face, under the
    # flange, round the flange's back edge and under the radome plate, both tips wrapped. The flange is bolted to
    # the radome plate and the rail to the box: no welds there.
    v = (lay["top"] - lay["F"]).normalized()
    nb = -X.cross(v)                                # the plate's back face, into the air
    back = Plane(nb, lay["F"])
    plate = _member("AzB_ArmPlates")
    # On the plate's sides the wings' bottoms come down to 9.6 mm over the rail at the front: there the bead takes
    # half the gap, the wing's bottom bead (8b) the rest.
    rail_top, wings = lay["zb"] + lay["rail_h"], EQ.wing_layout(lay)
    jf, jb = _wing_joint(wings[1], False)

    def up_plate(n, p):
        if abs(n.x) < 0.9:
            return 0.015
        q = min(1.0, max(0.0, 1.0 - (p - lay["F"]).dot(wings[1]["w"]) / lay["tu"]))
        return min(0.015, 0.5 * (jf.z + (jb.z - jf.z) * q - rail_top))
    weld(bm_b, ub, plate, Plane(Z, (0.0, 0.0, rail_top)),
         lambda n, E, p: 0.008 if n.dot(nb) > 0.9 else 0.012, up_plate, stats)
    gus = _member("AzB_ArmMounts", lambda lo, hi: hi.x - lo.x < 0.05)
    fl = _member("AzB_ArmMounts", lambda lo, hi: lo.z > zt - 0.05)
    (_, flo, fhi), = _parts(fl)
    fl.free()
    zfl, ag = flo.z, 0.010
    kp = _k(nb, -Z)
    ap = 0.010 * kp                                 # plate-to-flange legs at their 74 degree corner
    under = Plane(-Z, (0.0, 0.0, zfl))
    slabs = [{"planes": [(-X, -lo.x), (X, hi.x)], "ends": (ag, ag, 0.0)} for _, lo, hi in _parts(gus)]
    weld(bm_b, ub, plate, under, 0.010, 0.010, stats, regions=[
        {"planes": [(-X, -(fhi.x - 0.004))], "ends": (0.0, 0.0, 0.0)},
        {"planes": [(X, flo.x + 0.004)], "ends": (0.0, 0.0, 0.0)},
        {"planes": [(Y, flo.y + 0.025)], "ends": None}] + slabs)  # the front face is flush with the flange's
    in_flange = _aabb(flo, fhi)
    weld(bm_b, ub, gus, back, ag, ag, stats,
         regions=[{"planes": in_flange, "ends": [None, None, None, None, (ap, ag, 0.0), None]}])
    weld(bm_b, ub, gus, under, ag, ag, stats, regions=[
        {"planes": [(nb, back.c)], "ends": (ap, ag, 0.0)},
        {"planes": [(-Y, -fhi.y)], "ends": (0.0, -ag, 0.004)}])
    weld(bm_b, ub, gus, Plane(Y, fhi), ag, ag, stats, regions=[
        {"planes": [(-Z, -zt)], "ends": (0.0, ag, 0.0)},
        {"planes": [(Z, zfl)], "ends": (0.0, -ag, 0.004)}])
    weld(bm_b, ub, gus, Plane(-Z, (0.0, 0.0, zt)), ag, ag, stats,
         regions=[{"planes": in_flange, "ends": [None, None, None, (0.0, ag, 0.0), None, None]}])
    # 8b. Each side wing along both its folds off the upper plate: over the plate's outer edge on the front, in the
    # corner on the back; 8 mm onto the plate, 10 mm onto the wing. Each end stops 2 mm inside the wing's edge
    # bevel, along its line.
    wa, wb, wbev = 0.008, 0.010, 0.008 + 0.002
    for g in EQ.wing_layout(lay).values():
        (a0, a1), (b0, b1), P, U, w, nf = g["a"], g["b"], g["P"], g["U"], g["w"], g["nf"]
        st, sb = (a1 - b1) / EQ.WING_LEN, (b0 - a0) / EQ.WING_LEN       # the top edge falls, the bottom rises
        et, eb = wbev * math.hypot(1.0, st), wbev * math.hypot(1.0, sb)
        for lam0, off, nA, nB in ((0.0, Vector(), w, nf), (g["lam_b"], -nf * g["tw"], -w, -nf)):
            on = lambda lam, s: P(lam, s) + off                          # on the wing's front or back face
            rows = []
            for s in (a0 + sb * lam0 + eb, a1 - st * lam0 - et):
                ds = sb if s < 0.5 * (a0 + a1) else -st
                M = on(lam0, s)
                rows.append((M - U * wa, M, on(lam0 + wb, s + ds * wb)))
            fold(bm_b, ub, rows, nA, nB, wa, wb, stats)
        # Across the root at the wing's top and bottom (owner, 2026-11-29: "add the short welds at the top and bottom
        # too"): the wing's face onto the plate's side, square to the joint, the wing's edge stopping 2 mm inside the
        # bevels of its front and back edges.
        for top in (False, True):
            jf, jb = _wing_joint(g, top)
            J = (jb - jf).normalized()
            ed = g["dv"] - g["v"] * st if top else g["dv"] + g["v"] * sb
            nB = ed.cross(nf).normalized()
            nB = nB if nB.dot(g["v"]) * (1.0 if top else -1.0) > 0.0 else -nB
            dB = nB.cross(J).normalized()
            dB = dB if dB.dot(U) > 0.0 else -dB
            dA = U.cross(J).normalized()
            dA = dA if dA.dot(g["v"]) * (1.0 if top else -1.0) > 0.0 else -dA
            k = wb * dB.dot(nf)
            rows = [(jf.lerp(jb, q) + dA * wa, jf.lerp(jb, q), jf.lerp(jb, q) + dB * wb)
                    for q in ((wbev + k) / g["tw"], 1.0 - (wbev - k) / g["tw"])]
            fold(bm_b, ub, rows, U, nB, wa, wb, stats)

    for bm in (frame, brace, gus, plate, drives):
        bm.free()
    D._new_decal_obj(bm_f, "AzB_WeldsFrame", col, "PanelingDarker", "AvengerAzimuth")
    D._new_decal_obj(bm_b, "AzB_WeldsBox", col, "PanelingDarker", "AvengerAzimuth")
    D._new_decal_obj(bm_d, "AzB_WeldsDrives", col, "PanelingDarker", "AvengerAzimuth")
    return {"beads": stats["beads"], "mitred ends": stats["mitred"], "u": tuple(round(x, 4) for x in stats["u"]),
            "widest (m, at)": stats["wmax"], "strips": {k: stats.get(k, 0) for k in ("toed", "plain", "old lift")}}


def build_pod_welds(col, d):
    """Each pod's barrel drive, as the equipment box (owner, 2026-11-29): the gearbox on its flange, every rib on the
    flange and on the gearbox, wrapped round its toe and far end, mitred at each rib's foot. The flange is bolted to
    the pod: no weld there. The side ribs' toes end 1 cm inside the flange's sides, so their beads stop short of its
    bevel."""
    global _SOLIDS
    stats = {"u": (9.0, -9.0), "beads": 0, "mitred": 0, "wmax": (0.0, None)}
    for side in ("L", "R"):
        C.clear_collection_objects(col, prefix=f"El{side}_Weld")
    _SOLIDS = _solids(col)
    yf = d["pod_y_back"] + PD.DRIVE_FLANGE_T
    in_flange = lambda lo: abs(lo.y - (yf - 0.005)) < 1e-3        # the gearbox and ribs stand 5 mm into the flange
    for side, sx in (("L", 1), ("R", -1)):
        C.clear_collection_objects(col, prefix=f"El{side}_Weld")
        bm = bmesh.new()
        uvl = bm.loops.layers.uv.verify()
        arm, gx = f"El{side}_PodArmour", sx * d["gun_x"]
        walls = _member(arm, lambda lo, hi: in_flange(lo) and hi.x - lo.x > 0.3)
        ribs = _member(arm, lambda lo, hi: in_flange(lo) and hi.x - lo.x < 0.3)
        ribbed(bm, uvl, walls, ribs, Y, yf, 0.010, 0.010, 0.007, 0.007,
               lambda p: 0.0015 if abs(p.x - gx) > 0.27 else 0.007, lambda p: 0.007, stats)
        walls.free()
        ribs.free()
        D._new_decal_obj(bm, f"El{side}_WeldsDrive", col, "PanelingDarker", "AvengerElevCenter")
    return {"beads": stats["beads"], "mitred ends": stats["mitred"], "u": tuple(round(x, 4) for x in stats["u"]),
            "widest (m, at)": stats["wmax"], "strips": {k: stats.get(k, 0) for k in ("toed", "plain", "old lift")}}
