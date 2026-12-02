"""Welded lattice frames for the Avenger upper turret.

A frame is one manifold plate: an outline, minus windows cut between member centrelines.
Window corners are chamfered (gussets) and every edge gets a flange step, so joints are
welded by construction and no member pokes through another.
"""
import math
import bmesh
from mathutils import Matrix, Vector


def _area(poly):
    n = len(poly)
    return 0.5 * sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))


def _isect(a0, a1, b0, b1):
    x1, y1 = a0
    x2, y2 = a1
    x3, y3 = b0
    x4, y4 = b1
    den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
    return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))


def offset_convex(poly, dists):
    """Move edge i (poly[i] -> poly[i+1]) inward by dists[i]. poly must be CCW and convex."""
    n = len(poly)
    lines = []
    for i in range(n):
        p0, p1 = poly[i], poly[(i + 1) % n]
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy)
        nx, ny = -dy / L, dx / L
        d = dists[i]
        lines.append(((p0[0] + nx * d, p0[1] + ny * d), (p1[0] + nx * d, p1[1] + ny * d)))
    return [_isect(*lines[i - 1], *lines[i]) for i in range(n)]


def clip_halfplane(poly, pt, nrm):
    """Keep the part of a convex polygon where (p - pt) . nrm >= 0."""
    out = []
    n = len(poly)
    f = [(p[0] - pt[0]) * nrm[0] + (p[1] - pt[1]) * nrm[1] for p in poly]
    for i in range(n):
        j = (i + 1) % n
        if f[i] >= 0:
            out.append(poly[i])
        if (f[i] >= 0) != (f[j] >= 0):
            t = f[i] / (f[i] - f[j])
            out.append((poly[i][0] + t * (poly[j][0] - poly[i][0]), poly[i][1] + t * (poly[j][1] - poly[i][1])))
    return out


def chamfer(poly, c):
    """Cut every corner by c along both edges (clamped to 40 % of the shorter edge)."""
    n = len(poly)
    out = []
    for i in range(n):
        p, a, b = Vector(poly[i]), Vector(poly[i - 1]), Vector(poly[(i + 1) % n])
        ca = min(c, 0.4 * (a - p).length)
        cb = min(c, 0.4 * (b - p).length)
        out.append(tuple(p + (a - p).normalized() * ca))
        out.append(tuple(p + (b - p).normalized() * cb))
    return out


def chamfer_at(poly, idxs, c):
    """Chamfer only the corners whose index is in idxs."""
    out = []
    n = len(poly)
    for i in range(n):
        if i not in idxs:
            out.append(poly[i])
            continue
        p, a, b = Vector(poly[i]), Vector(poly[i - 1]), Vector(poly[(i + 1) % n])
        ca = min(c, 0.4 * (a - p).length)
        cb = min(c, 0.4 * (b - p).length)
        out.append(tuple(p + (a - p).normalized() * ca))
        out.append(tuple(p + (b - p).normalized() * cb))
    return out


def window(nodes, cell, members, hubs=(), gusset=0.06):
    """Window polygon for a cell (list of node names) of a frame.

    members: {frozenset((a, b)): (width, centred)}; an outline member (centred=False) lies wholly
    inside the outline, so its edge moves in by the full width.
    hubs: [(node_name, radius)]: a solid node plate round that node, cut off by a chord.
    """
    pts = [nodes[k] for k in cell]
    names = list(cell)
    if _area(pts) < 0:
        pts.reverse()
        names.reverse()
    n = len(pts)
    d = []
    for i in range(n):
        w, centred = members[frozenset((names[i], names[(i + 1) % n]))]
        d.append(0.5 * w if centred else w)
    poly = offset_convex(pts, d)
    for hn, r in hubs:
        if hn in names:
            h = Vector(nodes[hn])
            c = Vector(sum((Vector(p) for p in poly), Vector((0, 0))) / len(poly))
            nv = (c - h).normalized()
            poly = clip_halfplane(poly, tuple(h + nv * r), tuple(nv))
    return chamfer(poly, gusset)


def lattice_plate(bm, outer, holes, thickness, M, flange_w=0.026, flange_d=0.012, segs_note=None):
    """Plate in local XY (outer loop minus holes), thickness along local +Z, placed by matrix M.
    Returns the new faces. A flange step (inset flange_w, depth flange_d) runs round every edge
    on both faces."""
    if _area(outer) < 0:
        outer = outer[::-1]
    loops = [outer] + [h if _area(h) < 0 else h[::-1] for h in holes]
    layers = []
    new_faces = []
    for z in (0.0, thickness):
        vl = []
        edges = []
        for lp in loops:
            vs = [bm.verts.new(M @ Vector((p[0], p[1], z))) for p in lp]
            for i in range(len(vs)):
                edges.append(bm.edges.new((vs[i], vs[(i + 1) % len(vs)])))
            vl.append(vs)
        ret = bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=edges,
                                      normal=(M.to_3x3() @ Vector((0, 0, 1))).normalized())
        faces = [g for g in ret["geom"] if isinstance(g, bmesh.types.BMFace)]
        layers.append((vl, faces))
        new_faces += faces
    for li in range(len(loops)):
        a, b = layers[0][0][li], layers[1][0][li]
        for i in range(len(a)):
            j = (i + 1) % len(a)
            new_faces.append(bm.faces.new((a[i], a[j], b[j], b[i])))
    bmesh.ops.recalc_face_normals(bm, faces=new_faces)
    if flange_w > 0.0:
        for _, faces in layers:
            bmesh.ops.inset_region(bm, faces=faces, thickness=flange_w, depth=-flange_d,
                                   use_even_offset=True, use_boundary=True)
    return new_faces


def plane_matrix(origin, u_axis, v_axis, w_axis):
    u, v, w = Vector(u_axis).normalized(), Vector(v_axis).normalized(), Vector(w_axis).normalized()
    m = Matrix((
        (u.x, v.x, w.x, origin[0]),
        (u.y, v.y, w.y, origin[1]),
        (u.z, v.z, w.z, origin[2]),
        (0.0, 0.0, 0.0, 1.0),
    ))
    return m
