"""Build stages BS1 to BS3 for the Anubis's base scene (owner brief 2026-12-20; se-dev-blender block-scenes.md).

A stage model has no subparts, so every stage is the whole turret at rest in one Construction mesh, built from the
ground up. Each shell (footplate, cone, cowls, drum, prong boxes, barrel, radome) is cut into cells by a few planes.
A stage plates some cells with the finished model's own faces, closed into 15 mm plates, and frames the open ones
with square bars on the cut lines and the part's own edges (three bar sizes, so joints never z-fight). Plated cells
and braces grow stage by stage. A shell's inserts (slot liners, clamp pockets, barrel rails) go in wherever it is
plated, so no opening looks through to nothing.

Cells are classed by where a face sits as well as which way it faces: a recess lip, a slot ceiling or a vent
groove faces the same way as a deck but is not one. Cone cut levels clear the foot-clamp pockets, so a pocket is
plated or open whole. A frame bar follows a straight stretch of a part's outline: runs that zigzag through steps
are split at the steps, small curls get no bar, and braces are straight. A real part whose faces only a later
stage's part hides (the undercut ends inside the foot clamps) loses those faces until that part goes in.

- BS1 foundation: footplate (tongue deck open, vent slope plated), bull gear, ports, cone foot and lip rings on a
  sparse frame, turning plate, bare frames for the cowls and capacitor boxes; inside: ammo trunk up the turning axis
  from the rear port, flanged at the deck and under the turning plate; an ammo container in the tongue with a junction on the front port
  and a feed back to the trunk inside the pad (never through the bull gear or the cone); a battery bank, a circuit
  rack, four struts from a trunk collar to the cone's ring bar. Empty capacitor cans on the slot floors. No gun.
- BS2 structure: the gun's mechanisms (breech, trunnions, yoke) go in, with the cowls' channel walls that carry them;
  the trunk reaches the breech; more plating and diagonal braces; eight struts; circuit racks in the cowls; barrel
  half framed.
- BS3 fit-out: shells real, a few hatches still open onto the internals; capacitors installed; last parts going on:
  radome half-plated on its frame, the sensor pod's housing and yoke, trim.

Internals are plain shapes the finished turret hides. None crosses a wall: only flanged pass-throughs and joints
into frame bars. No decal is ever in a stage (Keen's stages have none either); parts that carry emissive or
fake-shadow materials go in only as Construction inserts, and bolts and the sensor's lens hoods never. Detailed
parts go in at LOD1's detail (collapsed to half, as turret_lods does), so no stage outweighs the finished turret. Faces
wholly inside another closed piece (bar ends in plates, rims in their neighbours) are cut. Box UVs
offset from the origin, one axis per face, and a face near a tie takes its smooth neighbours' axis, so a curved
shell gets a few straight seams. Each stage is shaded like the finished model: smooth, sharp where a real part
marks an edge (the cone's facet creases) and from 35 degrees, then an applied Weighted Normal, so plates stay flat.

`capture` reads the one-scene build (block space, turret at rest) before `function_test.split_turret` moves the
turret's parts into their own scenes; `build` fills the base scene's BS collections afterwards.
"""
import math
from dataclasses import dataclass, field
from itertools import pairwise
from typing import Callable

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

import turret_lods
from cull import inside, islands, probes      # builders/cull.py, on the path finalize_production sets

AXIS = Vector((0.0, 2.5, 0.0))
BAR = (0.064, 0.056, 0.048)     # square bar size by rank: outline, ribs, braces (different so joints never z-fight)
CHORD = 0.02
FEATURE = math.radians(35.0)
MIN_RUN = 0.2
KINK = math.radians(45.0)       # an outline corner this sharp beside a segment under SHORT is a step, not a frame corner
SHORT = 0.25
MAX_KINKS = 2
SMALL_LOOP = 0.5                # closed or curling outline runs smaller than this across get no bar
VOXEL = 0.07                    # a bar is skipped when most of it lies in cells an earlier bar took
BACK = 0.015                    # a cut real panel's back face, this far behind it
TIE = 0.15                      # a normal whose two largest parts differ by less than this may take either box axis
DETAIL = 0.5                    # detailed parts go in at LOD1's detail, so no stage outweighs the finished turret
DETAIL_FROM = 1000              # parts with fewer triangles keep their own (collapsing the faceted cone flipped a face)
INSIDE = Vector((3.75, 6.25, 2.5)) - Vector((0.004,) * 3)     # the 3x5x2 block's half size, less the model's 4 mm
DECALS = {"DECAL", "DECAL_NOPREMULT", "DECAL_CUTOUT", "ALPHA_MASKED"}
Face = bmesh.types.BMFace
Key = tuple
Run = tuple[list[Vector], list[Vector], bool]       # points, out directions, closed


@dataclass
class Proxies:
    parts: dict[str, bmesh.types.BMesh] = field(default_factory=dict)
    trees: dict[str, BVHTree] = field(default_factory=dict)


def evaluated(ob: bpy.types.Object, dg: bpy.types.Depsgraph) -> bmesh.types.BMesh:
    """ob's evaluated surface in block space."""
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    bm = bmesh.new()
    bm.from_mesh(me)
    ev.to_mesh_clear()
    bmesh.ops.transform(bm, matrix=ob.matrix_world, verts=bm.verts)
    if ob.matrix_world.determinant() < 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bm.normal_update()
    return bm


def smooth_by_angle(bm: bmesh.types.BMesh, flat_is_sharp: bool = True) -> None:
    """Every face smooth; an edge stays sharp where it is marked, open, at FEATURE or more, or beside a flat face."""
    for e in bm.edges:
        e.smooth = (e.smooth and e.is_manifold and e.calc_face_angle(math.pi) < FEATURE
                    and (not flat_is_sharp or all(f.smooth for f in e.link_faces)))
    for f in bm.faces:
        f.smooth = True


def append(dst: bmesh.types.BMesh, src: bmesh.types.BMesh) -> None:
    """src's faces into dst, with their shading and sharp edges."""
    verts = {v: dst.verts.new(v.co) for v in src.verts}
    for f in src.faces:
        try:
            nf = dst.faces.new([verts[v] for v in f.verts])
        except ValueError:
            continue
        nf.smooth = f.smooth
    for e in src.edges:
        if not e.smooth:
            de = dst.edges.get([verts[v] for v in e.verts])
            if de:
                de.smooth = False


def voxels(points: list[Vector]) -> list[tuple[int, int, int]]:
    out = []
    for a, b in pairwise(points):
        steps = max(1, int((b - a).length / (VOXEL * 0.5)))
        for k in range(steps + 1):
            p = a.lerp(b, k / steps)
            out.append((math.floor(p.x / VOXEL), math.floor(p.y / VOXEL), math.floor(p.z / VOXEL)))
    return out


def projection_axes(bm: bmesh.types.BMesh) -> dict[Face, int]:
    """Each face's box axis: its normal's largest; a face near a tie takes the axis its smooth neighbours use most."""
    axis: dict[Face, int] = {}
    near: dict[Face, set[int]] = {}
    for f in bm.faces:
        n = [abs(c) for c in f.normal]
        axis[f] = max(range(3), key=lambda i: n[i])
        ties = {i for i in range(3) if n[i] >= n[axis[f]] - TIE}
        if len(ties) > 1:
            near[f] = ties
    for _ in range(3):
        for f, ties in near.items():
            votes = dict.fromkeys(ties, 0.0)
            for e in f.edges:
                if not e.is_manifold or e.calc_face_angle(math.pi) >= FEATURE:
                    continue
                g = next(g for g in e.link_faces if g is not f)
                if axis[g] in votes:
                    votes[axis[g]] += g.calc_area()
            if any(votes.values()):
                axis[f] = max(votes, key=votes.get)
    return axis


def box_uv(bm: bmesh.types.BMesh, scale: float = 0.40, origin: float = 0.37) -> None:
    uv = bm.loops.layers.uv.get("UVMap") or bm.loops.layers.uv.new("UVMap")
    plane = {0: (1, 2), 1: (0, 2), 2: (0, 1)}
    for f, a in projection_axes(bm).items():
        u, v = plane[a]
        for loop in f.loops:
            co = loop.vert.co
            loop[uv].uv = (co[u] * scale + origin, co[v] * scale + origin)


def capture(scene: bpy.types.Scene) -> Proxies:
    """Every part but the decals, in block space, the detailed ones collapsed to DETAIL, with a BVH tree each."""
    dg = bpy.context.evaluated_depsgraph_get()
    proxies = Proxies()
    for ob in scene.objects:
        if ob.type != 'MESH' or ob.hide_render:
            continue
        mats = [m for m in ob.data.materials if m]
        if mats and all(getattr(m.seut, "technique", "") in DECALS for m in mats):
            continue
        bm = evaluated(ob, dg)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.0005)
        bm.normal_update()
        smooth_by_angle(bm)
        proxies.parts[ob.name] = bm
    for name, bm in list(proxies.parts.items()):
        part = turret_lods.Part(name, bm, [], False)
        if tri(bm) >= DETAIL_FROM and turret_lods.needs_decimation(part):
            turret_lods.decimate(part, DETAIL, None, scene)
            part.bm.normal_update()
        proxies.parts[name] = part.bm
        proxies.trees[name] = BVHTree.FromBMesh(part.bm)
    return proxies


# ---------------------------------------------------------------- bars

def bar(out: bmesh.types.BMesh, pts: list[Vector], outs: list[Vector], rank: int, closed: bool) -> None:
    """A square bar along pts, one face turned to outs."""
    half = BAR[rank] / 2
    n = len(pts)
    bm = bmesh.new()
    rings = []
    prev: Vector | None = None
    for i in range(n):
        t = Vector()
        if closed or i > 0:
            t += (pts[i] - pts[i - 1]).normalized()
        if closed or i < n - 1:
            t += (pts[(i + 1) % n] - pts[i]).normalized()
        if t.length < 1e-6:
            t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)])
        t.normalize()
        o = outs[i] - t * outs[i].dot(t)
        o = o.normalized() if o.length > 1e-6 else t.orthogonal().normalized()
        b = t.cross(o)
        if prev is not None:        # a square is the same turned 90 degrees: take the quarter turn nearest the last ring
            o, b = max(((o, b), (b, -o), (-o, -b), (-b, o)), key=lambda ob: ob[0].dot(prev))
        prev = o
        rings.append([bm.verts.new(pts[i] + o * half * sx + b * half * sy)
                      for sx, sy in ((1, 1), (1, -1), (-1, -1), (-1, 1))])
    pairs = list(pairwise(rings)) + ([(rings[-1], rings[0])] if closed else [])
    for lo, hi in pairs:        # wound outward by construction: a kinked bar can fool recalc_face_normals
        m = min(range(4), key=lambda m: sum((lo[k].co - hi[(k + m) % 4].co).length for k in range(4)))
        hi = hi[m:] + hi[:m]    # the loop's closing joint, too, meets at the quarter turn with least twist
        for k in range(4):
            bm.faces.new((lo[k], hi[k], hi[(k + 1) % 4], lo[(k + 1) % 4]))
    if not closed:
        bm.faces.new(rings[0])
        bm.faces.new(list(reversed(rings[-1])))
    for f in bm.faces:
        f.smooth = False
    into_block(bm)
    append(out, bm)
    bm.free()


def into_block(bm: bmesh.types.BMesh) -> None:
    """Move a bar back inside the block where it pokes out: a bar sits half proud of the surface it follows."""
    shift = Vector()
    for i in range(3):
        over = max(v.co[i] for v in bm.verts) - INSIDE[i]
        under = -INSIDE[i] - min(v.co[i] for v in bm.verts)
        shift[i] = -over if over > 0 else (under if under > 0 else 0.0)
    if shift.length_squared:
        bmesh.ops.translate(bm, vec=shift, verts=bm.verts[:])


def keep_points(pts: list[Vector], i: int, j: int, keep: set[int]) -> None:
    a, b = pts[i], pts[j]
    ab = b - a
    worst, at = 0.0, -1
    for k in range(i + 1, j):
        t = 0.0 if ab.length_squared < 1e-12 else max(0.0, min(1.0, (pts[k] - a).dot(ab) / ab.length_squared))
        d = (pts[k] - (a + ab * t)).length
        if d > worst:
            worst, at = d, k
    if worst > CHORD:
        keep.add(at)
        keep_points(pts, i, at, keep)
        keep_points(pts, at, j, keep)


def simplified(run: Run) -> Run:
    pts, outs, closed = run
    if closed:
        far = max(range(len(pts)), key=lambda k: (pts[k] - pts[0]).length)
        ring = pts + [pts[0]]
        keep = {0, far}
        keep_points(ring, 0, far, keep)
        keep_points(ring, far, len(pts), keep)
        keep.discard(len(pts))
    else:
        keep = {0, len(pts) - 1}
        keep_points(pts, 0, len(pts) - 1, keep)
    idx = sorted(keep)
    return [pts[k] for k in idx], [outs[k] for k in idx], closed


def length(pts: list[Vector], closed: bool = False) -> float:
    return sum((b - a).length for a, b in pairwise(pts + ([pts[0]] if closed else [])))


def kinks(pts: list[Vector], closed: bool) -> list[int]:
    """Corners turning sharply beside a short segment: the steps of a recess or notch outline."""
    n = len(pts)
    out = []
    for i in (range(n) if closed else range(1, n - 1)):
        u, v = pts[i] - pts[i - 1], pts[(i + 1) % n] - pts[i]
        if u.length > 1e-6 and v.length > 1e-6 and u.angle(v) > KINK and min(u.length, v.length) < SHORT:
            out.append(i)
    return out


def straight_pieces(run: Run) -> list[Run]:
    """An outline run split at its kinks, short pieces dropped; one with more kinks than MAX_KINKS meanders: none."""
    pts, outs, closed = run
    at = kinks(pts, closed)
    if not at:
        return [run]
    if len(at) > MAX_KINKS:
        return []
    if closed:
        order = list(range(at[0], len(pts))) + list(range(at[0] + 1))
        pts, outs = [pts[i] for i in order], [outs[i] for i in order]
        at = [0] + [order.index(i) for i in at[1:]] + [len(order) - 1]
    else:
        at = [0] + at + [len(pts) - 1]
    return [(pts[a:b + 1], outs[a:b + 1], False) for a, b in pairwise(at) if length(pts[a:b + 1]) >= MIN_RUN]


def small_curl(run: Run) -> bool:
    """A small closed or curling outline: the rim of a socket or a recess, which a bar turns into a floating ring."""
    pts, _outs, closed = run
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    return (hi - lo).length < SMALL_LOOP and (closed or length(pts) > 1.5 * (pts[-1] - pts[0]).length)


def emit(out: bmesh.types.BMesh, runs: list[Run], rank: int, taken: set) -> None:
    """Each run as a bar, longest first, unless most of it lies on a bar already made.

    Outline runs (rank 0) frame big shapes only: small closed loops (a socket's rim) and meandering steps go."""
    pieces = []
    for run in runs:
        run = simplified(run)
        if rank == 0 and small_curl(run):
            continue
        pieces.extend(straight_pieces(run) if rank == 0 else [run])
    for pts, outs, closed in sorted(pieces, key=lambda r: length(r[0], r[2]), reverse=True):
        pts_c = pts + ([pts[0]] if closed else [])
        if len(pts) < 2 or length(pts, closed) < MIN_RUN:
            continue
        cells = voxels(pts_c)
        if sum(c in taken for c in cells) > 0.6 * len(cells):
            continue
        taken.update(cells)
        if closed and len(pts) < 3:
            continue
        bar(out, pts, outs, rank, closed)


def chains(edges: list[bmesh.types.BMEdge]) -> list[tuple[list[bmesh.types.BMVert], bool]]:
    links: dict[bmesh.types.BMVert, list[bmesh.types.BMEdge]] = {}
    for e in edges:
        for v in e.verts:
            links.setdefault(v, []).append(e)
    used: set[bmesh.types.BMEdge] = set()
    out = []
    for start in [v for v, es in links.items() if len(es) != 2] + list(links):
        for first in links[start]:
            if first in used:
                continue
            run, v, e = [start], start, first
            while e is not None and e not in used:
                used.add(e)
                v = e.other_vert(v)
                run.append(v)
                nxt = [x for x in links[v] if x not in used] if len(links[v]) == 2 else []
                e = nxt[0] if nxt else None
            closed = run[0] is run[-1] and len(run) > 3
            out.append((run[:-1] if closed else run, closed))
    return out


def out_of(v: bmesh.types.BMVert, faces: Callable[[Face], bool], plane_no: Vector | None) -> Vector:
    n = Vector()
    for f in v.link_faces:
        if faces(f):
            n += f.normal * max(f.calc_area(), 1e-6)
    if n.length < 1e-9:
        n = v.normal.copy()
    if plane_no is not None:
        n -= plane_no * n.dot(plane_no)
    return n.normalized() if n.length > 1e-9 else Vector((0, 0, 1))


# ---------------------------------------------------------------- shells and cells

@dataclass(frozen=True)
class Cut:
    co: Vector
    no: Vector
    where: Callable[[Face], bool] | None = None     # bars only along faces this accepts


@dataclass
class Shell:
    part: str
    cuts: list[Cut]
    cell: Callable[[Face], Key]
    drop: Callable[[Face], bool] | None = None      # faces no stage shows (the cone's underside)
    cap: Callable[[list[Vector]], bool] | None = None   # open loops to close (ends other parts hide when finished)
    inserts: tuple[str, ...] = ()                   # parts that close this shell's openings: shown where it is plated


@dataclass
class Look:
    plated: Callable[[Key], bool]
    braced: Callable[[Key], int] = lambda k: 0      # 1 one diagonal, 2 an X


ALL = Look(lambda k: True)


def angle_about(p: Vector, centre: Vector) -> float:
    return math.degrees(math.atan2(p.y - centre.y, p.x - centre.x)) % 360.0


def band(z: float, levels: list[float]) -> int:
    return sum(z > lv for lv in levels)


def meridians(centre: Vector, angles: list[float]) -> list[Cut]:
    cuts = []
    for a in angles:
        d = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0.0))
        cuts.append(Cut(centre.copy(), Vector((0, 0, 1)).cross(d).normalized()))
    return cuts


def levels(zs: list[float], where: Callable[[Face], bool] | None = None) -> list[Cut]:
    return [Cut(Vector((0, 0, z)), Vector((0, 0, 1)), where) for z in zs]


def stations(axis: int, values: list[float], where: Callable[[Face], bool] | None = None) -> list[Cut]:
    out = []
    for v in values:
        co, no = Vector(), Vector()
        co[axis], no[axis] = v, 1.0
        out.append(Cut(co, no, where))
    return out


def on_plane(e: bmesh.types.BMEdge, cut: Cut) -> bool:
    return all(abs((v.co - cut.co).dot(cut.no)) < 1e-4 for v in e.verts)


def outline(faces: list[Face]) -> list[Vector]:
    inside = set(faces)
    pts = []
    for f in faces:
        for e in f.edges:
            if sum(g in inside for g in e.link_faces) == 1:
                pts.extend(v.co.copy() for v in e.verts)
    return pts


def brace_runs(pts: list[Vector], kind: int, tree: BVHTree) -> list[Run]:
    if len(pts) < 4:
        return []
    a, b = max(((p, q) for i, p in enumerate(pts) for q in pts[i + 1:]), key=lambda pq: (pq[0] - pq[1]).length)
    pairs = [(a, b)]
    if kind == 2:
        ab = (b - a).normalized()
        side = [(p - a) - ab * (p - a).dot(ab) for p in pts]
        c = pts[max(range(len(pts)), key=lambda k: side[k].length)]
        ref = side[pts.index(c)]
        d = pts[max(range(len(pts)), key=lambda k: -side[k].dot(ref))]
        pairs.append((c, d))
    runs = []
    for p, q in pairs:      # straight from corner to corner, never bent over the surface between
        ends = [tree.find_nearest(p), tree.find_nearest(q)]
        if all(hit[0] is not None for hit in ends):
            runs.append(([hit[0] for hit in ends], [hit[1] for hit in ends], False))
    return runs


def panel(src: bmesh.types.BMesh, keep: set[int] | None = None) -> bmesh.types.BMesh:
    """A closed plate from a part's faces: the faces, a copy BACK behind them reversed, and rims on the open edges."""
    bm = src.copy()
    if keep is not None:
        bmesh.ops.delete(bm, geom=[f for i, f in enumerate(bm.faces) if i not in keep], context='FACES')
    bm.normal_update()
    faces = list(bm.faces)
    rims = [(lp.vert, lp.link_loop_next.vert, f.calc_center_median())
            for f in faces for lp in f.loops if len(lp.edge.link_faces) == 1]
    sharp = [tuple(e.verts) for e in bm.edges if not e.smooth]
    back = {v: bm.verts.new(v.co - v.normal * BACK) for v in list(bm.verts)}
    for f in faces:
        try:
            nf = bm.faces.new([back[v] for v in reversed(f.verts)])
        except ValueError:
            continue
        nf.smooth = f.smooth
    for a, b in sharp:          # the back creases where the front does
        e = bm.edges.get((back[a], back[b]))
        if e:
            e.smooth = False
    for a, b, centre in rims:
        try:
            rim = bm.faces.new((b, a, back[a], back[b]))
        except ValueError:
            continue
        rim.normal_update()
        if rim.normal.dot((a.co + b.co) / 2 - centre) < 0:    # a crease can shift the back edge: face away from the plate
            rim.normal_flip()
    return bm


def capped(shell: Shell, src: bmesh.types.BMesh) -> None:
    """Close the open loops the shell asks for, each with one face."""
    if shell.cap is None:
        return
    edges = [e for e in src.edges if len(e.link_faces) == 1]
    for vs, closed in chains(edges):
        if not (closed and shell.cap([v.co for v in vs])):
            continue
        try:
            face = src.faces.new(vs)
        except ValueError:
            continue
        lp = face.loops[0]
        other = next(f for f in lp.edge.link_faces if f is not face)
        if next(o for o in other.loops if o.edge is lp.edge).vert is lp.vert:    # wound against its neighbour
            bmesh.ops.reverse_faces(src, faces=[face])
    src.normal_update()


def cut_copy(shell: Shell, part: bmesh.types.BMesh) -> bmesh.types.BMesh:
    src = part.copy()
    # a concave ngon split by a plane can come out flipped: triangulate those first
    bmesh.ops.triangulate(src, faces=[f for f in src.faces if len(f.verts) > 4], quad_method='BEAUTY',
                          ngon_method='EAR_CLIP')
    for cut in shell.cuts:
        bmesh.ops.bisect_plane(src, geom=src.verts[:] + src.edges[:] + src.faces[:], plane_co=cut.co,
                               plane_no=cut.no)
    src.normal_update()
    return src


def add_inserts(out: bmesh.types.BMesh, shell: Shell, look: Look, proxies: Proxies) -> None:
    """The parts that close the shell's openings, where the shell is plated."""
    for name in shell.inserts:
        src = cut_copy(shell, proxies.parts[name])
        bmesh.ops.delete(src, geom=[f for f in src.faces if not look.plated(shell.cell(f))], context='FACES')
        plate = panel(src)
        append(out, plate)
        plate.free()
        src.free()


def shell_stage(out: bmesh.types.BMesh, shell: Shell, look: Look, proxies: Proxies, taken: set,
                counts: dict[str, int]) -> None:
    part = proxies.parts[shell.part].copy()
    if shell.drop is not None:
        bmesh.ops.delete(part, geom=[f for f in part.faces if shell.drop(f)], context='FACES')
    capped(shell, part)
    src = cut_copy(shell, part)
    part.free()
    key = {f: shell.cell(f) for f in src.faces}
    plated = {f for f in src.faces if look.plated(key[f])}
    before = tri(out)
    add_inserts(out, shell, look, proxies)
    if len(plated) == len(src.faces):
        append(out, src)
        counts["real"] = counts.get("real", 0) + tri(out) - before
        src.free()
        return
    plate = panel(src, {i for i, f in enumerate(src.faces) if f in plated})
    append(out, plate)
    plate.free()
    counts["plates"] = counts.get("plates", 0) + tri(out) - before
    before = tri(out)

    def is_open(f: Face) -> bool:
        return f not in plated

    edges = [e for e in src.edges if any(is_open(f) for f in e.link_faces)
             and not any(on_plane(e, c) for c in shell.cuts)
             and (len(e.link_faces) == 1 or (len(e.link_faces) == 2 and e.calc_face_angle(0.0) > FEATURE))]
    runs = [([v.co.copy() for v in vs], [out_of(v, lambda f: True, None) for v in vs], c) for vs, c in chains(edges)]
    emit(out, runs, 0, taken)
    for cut in shell.cuts:
        along = [e for e in src.edges if on_plane(e, cut) and any(is_open(f) for f in e.link_faces)
                 and (cut.where is None or any(cut.where(f) for f in e.link_faces))]
        runs = [([v.co.copy() for v in vs], [out_of(v, lambda f: True, cut.no) for v in vs], c)
                for vs, c in chains(along)]
        emit(out, runs, 1, taken)
    cells: dict[Key, list[Face]] = {}
    for f in src.faces:
        if is_open(f):
            cells.setdefault(key[f], []).append(f)
    for k, faces in cells.items():
        kind = look.braced(k)
        if kind:
            emit(out, brace_runs(outline(faces), kind, proxies.trees[shell.part]), 2, taken)
    counts["bars"] = counts.get("bars", 0) + tri(out) - before
    src.free()


def tri(bm: bmesh.types.BMesh) -> int:
    return sum(len(f.verts) - 2 for f in bm.faces)


# ---------------------------------------------------------------- the Anubis's shells and how each stage shows them

def centroid(f: Face) -> Vector:
    return f.calc_center_median()


def side(x: float) -> int:
    return 1 if x >= 0 else -1


CONE_LEVELS = [-1.58, -1.22, -0.84]    # the lowest clears the foot clamp pockets, so each is whole in band 0


def cone_cell(f: Face) -> Key:
    c = centroid(f)
    return band(c.z, CONE_LEVELS), int(((angle_about(c, AXIS) - 15.0) % 360.0) // 30.0)


def cowl_cell(f: Face) -> Key:
    """Side, top deck, height band, angle band, channel wall: small faces (a recess's lip) go by position."""
    c = centroid(f)
    phi = math.degrees(math.atan2(c.y - AXIS.y, abs(c.x)))
    channel = abs(f.normal.x) > 0.9 and abs(abs(c.x) - 0.54) < 0.01
    top = f.normal.z > 0.8 and c.z > 0.8
    return side(c.x), top, band(c.z, [-0.55, 0.15, 0.88]), band(phi, [-30.0, 0.0, 30.0]), channel


VENT_Y = -0.01          # the tongue's back slope and its grille start here: plated with the pad from BS1


def tongue(c: Vector) -> bool:
    return c.y < 0.3 and c.z > -2.30


def deck(f: Face) -> bool:
    return f.normal.z > 0.45 and tongue(centroid(f))


def base_cell(f: Face) -> Key:
    c = centroid(f)
    if not tongue(c) or c.y > VENT_Y or (f.normal.z < -0.9 and c.z < -2.2):
        return ("pad",)     # the pad, the vent on the tongue's back slope, and the front port recess's ceiling
    return ("deck" if f.normal.z > 0.45 else "side"), band(c.y, [-2.6, -1.6, -0.6]), side(c.x)


def prong_cell(f: Face) -> Key:
    c, n = centroid(f), f.normal
    s = side(c.x)
    big = max(range(3), key=lambda i: abs(n[i]))
    x_face = "outer" if abs(c.x) > 1.22 else ("inner" if abs(c.x) < 0.57 else "slot")
    z_face = "top" if c.z > 0.6 else ("bottom" if c.z < 0.25 else "slot")     # by height: a slot's ceiling is no floor
    face = (x_face, "end", z_face)[big]
    return s, band(c.y, [3.64, 4.41, 5.20, 5.98]), face


def shells(proxies: Proxies) -> list[tuple[Shell, dict[int, Look]]]:
    rs = proxies.parts["Az_RadomeShell"]
    lo = Vector([min(v.co[i] for v in rs.verts) for i in range(3)])
    hi = Vector([max(v.co[i] for v in rs.verts) for i in range(3)])
    rc = (lo + hi) / 2

    def radome_cell(f: Face) -> Key:
        c = centroid(f)
        return band(c.z, [rc.z - 0.3, rc.z + 0.3]), int(angle_about(c, rc) // 60.0)

    hatches_cone = {(1, 10), (2, 10), (2, 4)}
    hatches_cowl = {(1, False, 2, 1, False), (-1, False, 1, 2, False)}
    return [
        (Shell("Base_Plate", stations(1, [-2.6, -1.6, -0.6]) + stations(0, [0.0], deck) + levels([-2.30]), base_cell), {
            1: Look(lambda k: k[0] == "pad" or (k[0] == "side" and k[1] == 1)),
            2: Look(lambda k: k[0] in ("pad", "side") or k[1] in (0, 2), lambda k: 1 if k[0] == "deck" else 0),
            3: ALL}),
        (Shell("Az_Cone", meridians(AXIS, [15, 45, 75, 105, 135, 165]) + levels(CONE_LEVELS), cone_cell,
               lambda f: f.normal.z < -0.9, inserts=("Az_ConeClampRecesses",)), {
            1: Look(lambda k: k[0] in (0, 3) or (k[0] == 1 and k[1] in (1, 7)),
                    lambda k: 1 if k[0] == 2 and k[1] in (0, 6) else 0),
            2: Look(lambda k: k[0] in (0, 3) or (k[0] == 1 and k[1] in (0, 1, 2, 5, 6, 7, 8))
                    or (k[0] == 2 and k[1] in (0, 1, 6, 7)),
                    lambda k: 2 if k[0] == 1 and k[1] in (3, 9) else (1 if k[0] == 2 and k[1] % 2 else 0)),
            3: Look(lambda k: k not in hatches_cone)}),
        (Shell("Receiver_Cowls", meridians(AXIS, [0, 30, -30]) + levels([-0.55, 0.15, 0.88]), cowl_cell), {
            1: Look(lambda k: not k[1] and (k[2] == 0 or (k[2] == 1 and k[3] == 3))),
            2: Look(lambda k: k[4] or (not k[1] and (k[2] in (0, 1) or (k[2] == 2 and k[3] in (0, 3)))),
                    lambda k: 1 if not k[1] and k[2] == 2 else 0),
            3: Look(lambda k: k not in hatches_cowl and not (k[1] and k[0] == 1),
                    lambda k: 1 if k[1] else 0)}),
        (Shell("Receiver_Core", levels([0.06]) + stations(0, [-0.6, 0.6]),
               lambda f: (band(centroid(f).z, [0.06]), band(centroid(f).x, [-0.6, 0.6]))), {
            1: Look(lambda k: False),
            2: Look(lambda k: k[0] == 0),
            3: ALL}),
        (Shell("Prongs_Hull", stations(1, [3.64, 4.41, 5.20, 5.98]), prong_cell,
               cap=lambda pts: all(abs(p.y - 2.5) < 0.02 for p in pts), inserts=("Prongs_ShadowCavities",)), {
            1: Look(lambda k: k[2] == "bottom"),
            2: Look(lambda k: k[2] in ("bottom", "inner") or k[1] == 0,
                    lambda k: 1 if k[2] == "outer" else 0),
            3: ALL}),
        (Shell("Barrel_ThreeBlades", stations(1, [-5.0, -3.8, -2.6, -1.4]),
               lambda f: (band(centroid(f).y, [-5.0, -3.8, -2.6, -1.4]),), inserts=("Barrel_EmissiveRails",)), {
            2: Look(lambda k: k[0] == 4),
            3: Look(lambda k: k[0] >= 2)}),
        (Shell("Az_RadomeShell", meridians(rc, [0, 60, 120]) + levels([rc.z - 0.3, rc.z + 0.3]), radome_cell), {
            3: Look(lambda k: k[0] == 0, lambda k: 1 if k[0] == 1 and k[1] % 2 else 0)}),
    ]


BACKED = {"Base_BullGear", "Az_ConeUndercut", "Az_RadomeFace", "Az_RadomeBackPlate",
          "Receiver_SensorHousing"}                    # single-sided parts other parts hide when finished
REAL = {
    1: ("Base_BullGear", "ConveyorPort_Bottom_section_1", "ConveyorPort_Bottom_section_2", "Az_ConeRing",
        "Az_ConeUndercut", "Az_TurningPlate"),
    2: ("Az_ChannelFloor", "Breech_TrunnionHousings", "Breech_TrunnionAxles", "Breech_YokeShaft",
        "Breech_GroovedDrum", "Breech_RearCap", "Breech_DorsalCore", "Breech_Coupler", "Breech_SabotBore"),
    3: ("Prongs_DrumsAndFins", "Az_ConeFootClamps", "Az_ConeTopClamps", "Az_RadomeArm",
        "Az_RadomeMountBase", "Az_RadomeBackPlate", "Az_RadomeFace", "Az_RadomeConduits", "Az_RadomeConduitFittings",
        "Az_RadomeConduitClamps", "Receiver_SensorHousing", "Receiver_SensorYoke", "Receiver_ShinyHardware",
        "Receiver_ArmorTrim"),
}


# ---------------------------------------------------------------- internals: plain shapes the finished turret hides

def add_box(out: bmesh.types.BMesh, lo: tuple[float, float, float], hi: tuple[float, float, float]) -> None:
    a, b = Vector(lo), Vector(hi)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((a + b) / 2) @ Matrix.Diagonal((*(b - a), 1.0)))
    for f in bm.faces:
        f.smooth = False
    append(out, bm)
    bm.free()


def add_cylinder(out: bmesh.types.BMesh, x: float, y: float, r: float, z0: float, z1: float, segments: int = 12,
                 hollow: float = 0.0) -> None:
    """A vertical cylinder; hollow > 0 makes it an open-topped can with that wall."""
    bm = bmesh.new()
    rings = []
    radii = (r, r) if not hollow else (r, r, r - hollow, r - hollow)
    heights = (z0, z1) if not hollow else (z0, z1, z1, z0 + hollow)
    for rad, z in zip(radii, heights):
        rings.append([bm.verts.new((x + rad * math.cos(2 * math.pi * k / segments),
                                    y + rad * math.sin(2 * math.pi * k / segments), z)) for k in range(segments)])
    for lo, hi in pairwise(rings):
        for k in range(segments):
            bm.faces.new((lo[k], lo[(k + 1) % segments], hi[(k + 1) % segments], hi[k]))
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1] if not hollow else list(rings[-1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    for f in bm.faces:
        f.smooth = False
    append(out, bm)
    bm.free()


def add_duct(out: bmesh.types.BMesh, axis: int, t0: float, t1: float, centre: Vector, half: float = 0.21,
             collars: list[float] | None = None, lip: float = 0.05) -> None:
    """A square conveyor duct along axis: corner bars, two side plates, collars (default every half metre)."""
    u, w = [i for i in range(3) if i != axis]

    def span(a: float, b: float, du: tuple[float, float], dw: tuple[float, float]) -> None:
        lo, hi = Vector(centre), Vector(centre)
        lo[axis], hi[axis] = a, b
        lo[u], hi[u] = centre[u] + du[0], centre[u] + du[1]
        lo[w], hi[w] = centre[w] + dw[0], centre[w] + dw[1]
        add_box(out, tuple(lo), tuple(hi))

    bar_w = 0.06
    for su in (-1, 1):
        for sw in (-1, 1):
            span(t0, t1, tuple(sorted((su * half, su * (half - bar_w)))), tuple(sorted((sw * half, sw * (half - bar_w)))))
        span(t0, t1, tuple(sorted((su * (half - 0.005), su * (half - 0.02)))), (-(half - bar_w), half - bar_w))
    if collars is None:
        steps = max(1, round(abs(t1 - t0) / 0.5))
        collars = [t0 + (t1 - t0) * k / steps for k in range(steps + 1)]
    ring = half + lip
    for t in collars:
        a, b = sorted((t - 0.025, t + 0.025))
        a, b = max(a, min(t0, t1)), min(b, max(t0, t1))
        for su in (-1, 1):
            span(a, b, tuple(sorted((su * ring, su * (half - 0.01)))), (-ring, ring))
            span(a, b, (-(half - 0.01), half - 0.01), tuple(sorted((su * ring, su * (half - 0.01)))))


def add_frame(out: bmesh.types.BMesh, centre: Vector, inner: float, outer: float, z0: float, z1: float) -> None:
    """A flat square ring about a vertical axis: a flange where a duct passes a floor."""
    cx, cy = centre.x, centre.y
    add_box(out, (cx - outer, cy - outer, z0), (cx + outer, cy - inner, z1))
    add_box(out, (cx - outer, cy + inner, z0), (cx + outer, cy + outer, z1))
    add_box(out, (cx - outer, cy - inner, z0), (cx - inner, cy + inner, z1))
    add_box(out, (cx + inner, cy - inner, z0), (cx + outer, cy + inner, z1))


STRUT_Z = -1.22        # the cone's middle ring cut, so each strut lands on its ring bar
GAP = 0.016            # strut ends this far inside the cone's surface: behind a panel's back face, inside a ring bar


def add_struts(out: bmesh.types.BMesh, proxies: Proxies, angles: list[float]) -> None:
    """Square struts from a collar on the trunk to the cone wall, each end cut parallel to the wall."""
    centre = Vector((AXIS.x, AXIS.y, STRUT_Z))
    add_frame(out, centre, 0.20, 0.27, STRUT_Z - 0.035, STRUT_Z + 0.035)
    tree = proxies.trees["Az_Cone"]
    half = BAR[1] / 2
    for a in angles:
        d = Vector((math.cos(math.radians(a)), math.sin(math.radians(a)), 0.0))
        start = centre + d * (0.24 / max(abs(d.x), abs(d.y)))
        loc, no, _i, _dist = tree.ray_cast(start, d)
        if loc is None:
            continue
        across = Vector((-d.y, d.x, 0.0))
        corners = [across * half * sx + Vector((0, 0, half * sz)) for sx, sz in ((1, 1), (1, -1), (-1, -1), (-1, 1))]
        bm = bmesh.new()
        inner = [bm.verts.new(start + c) for c in corners]
        outer = []
        for c in corners:
            p = start + c
            t = (-GAP - (p - loc).dot(no)) / d.dot(no)
            outer.append(bm.verts.new(p + d * t))
        for k in range(4):
            bm.faces.new((inner[k], inner[(k + 1) % 4], outer[(k + 1) % 4], outer[k]))
        bm.faces.new(inner)
        bm.faces.new(list(reversed(outer)))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        for f in bm.faces:
            f.smooth = False
        append(out, bm)
        bm.free()


def add_rack(out: bmesh.types.BMesh) -> None:
    """The circuit rack at the cone's rear left, on two feet, chips on both faces and a heat sink outboard."""
    for y in (2.60, 3.45):
        add_box(out, (-1.10, y, -2.04), (-0.86, y + 0.08, -2.00))
    add_box(out, (-1.00, 2.55, -2.00), (-0.96, 3.55, -1.32))
    for y0, y1, z0, z1 in ((2.65, 2.90, -1.85, -1.62), (3.00, 3.25, -1.92, -1.72), (2.70, 3.10, -1.55, -1.40),
                           (3.20, 3.45, -1.70, -1.45)):
        add_box(out, (-0.96, y0, z0), (-0.925, y1, z1))
    for k in range(6):
        y = 2.68 + 0.08 * k
        add_box(out, (-1.08, y, -1.85), (-1.00, y + 0.02, -1.55))
    bar(out, [Vector((0.80, 2.32, -2.01)), Vector((0.80, 3.00, -2.01)), Vector((-0.97, 3.00, -2.01))],
        [Vector((0, 0, 1))] * 3, 2, False)


def add_batteries(out: bmesh.types.BMesh) -> None:
    """Three battery cells on a tray at the cone's front right, terminals and bus bars on top."""
    add_box(out, (0.38, 1.46, -2.04), (1.27, 2.32, -2.00))
    for x0 in (0.42, 0.70, 0.98):
        add_box(out, (x0, 1.50, -2.00), (x0 + 0.25, 2.28, -1.50))
        for y in (1.68, 2.10):
            add_cylinder(out, x0 + 0.125, y, 0.035, -1.50, -1.45, 8)
    for y in (1.68, 2.10):
        add_box(out, (0.50, y - 0.03, -1.45), (1.15, y + 0.03, -1.425))


FEED_Z = -2.155         # the hidden feed under the pad deck: below its back face (-2.055), above the port recesses (-2.27)


def add_ammo(out: bmesh.types.BMesh) -> None:
    """The ammo container in the footplate's nose, its junction on the front port, and the feed back to the trunk.

    The feed runs inside the pad, under the tongue's back slope: it never crosses the bull gear or the cone."""
    add_box(out, (-0.55, -3.00, -2.48), (0.55, -0.72, -2.455))
    add_box(out, (-0.50, -2.00, -2.455), (0.50, -0.85, -1.97))
    for y in (-1.75, -1.15):
        add_box(out, (-0.52, y, -2.455), (0.52, y + 0.07, -1.95))
    add_box(out, (-0.42, -1.92, -1.97), (0.42, -0.93, -1.94))
    add_duct(out, 1, -0.85, -0.40, Vector((0.0, 0.0, -2.10)), half=0.12, lip=0.03)
    add_box(out, (-0.25, -0.40, -2.254), (0.25, 0.05, -1.95))
    add_duct(out, 1, 0.05, AXIS.y - 0.21, Vector((0.0, 0.0, FEED_Z)), half=0.075, lip=0.012)


def add_cowl_racks(out: bmesh.types.BMesh) -> None:
    """Circuit boards inside each cowl, clear of the capacitor box that starts behind the turning axis."""
    for s in (1, -1):
        def box(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> None:
            xa, xb = sorted((s * x0, s * x1))
            add_box(out, (xa, y0, z0), (xb, y1, z1))
        box(0.93, 0.96, 1.95, 3.05, -0.45, -0.03)
        box(0.93, 0.96, 1.95, 2.44, -0.03, 0.55)
        for y in (2.0, 2.94):
            box(0.92, 0.97, y, y + 0.06, -0.63, -0.45)
        for y0, y1, z0, z1 in ((2.05, 2.35, 0.25, 0.45), (2.05, 2.30, 0.02, 0.18), (2.10, 2.60, -0.30, -0.08),
                               (2.70, 2.95, -0.38, -0.15)):
            box(0.96, 1.00, y0, y1, z0, z1)


SLOT_FLOOR = 0.093   # the top of a capacitor slot's floor (the slot liner's floor goes in with the box's bottom)


def add_cans(out: bmesh.types.BMesh, proxies: Proxies) -> None:
    """The capacitor cans, empty: open-topped shells on the slot floors, where the drums go in BS3."""
    drums = proxies.parts["Prongs_DrumsAndFins"]
    for s in (1, -1):
        for y0, y1 in ((3.66, 4.37), (4.45, 5.16), (5.24, 5.95)):
            pts = [v.co for v in drums.verts if s * v.co.x > 0.55 and y0 <= v.co.y <= y1]
            if not pts:
                continue
            cx = (min(p.x for p in pts) + max(p.x for p in pts)) / 2
            cy = (min(p.y for p in pts) + max(p.y for p in pts)) / 2
            add_cylinder(out, cx, cy, 0.26, SLOT_FLOOR, 0.70, 16, hollow=0.015)


Piece = tuple[str, Callable[[bmesh.types.BMesh], None]]
TRUNK = Vector((AXIS.x, AXIS.y, 0.0))


def trunk_lower(out: bmesh.types.BMesh) -> None:
    """The ammo trunk up the turning axis from the rear port to the turning plate, flanged where it leaves the deck."""
    add_duct(out, 2, -2.25, -0.76, TRUNK, collars=[-2.225, -1.72, -0.785])
    add_frame(out, TRUNK, 0.20, 0.30, -2.04, -2.01)
    add_frame(out, TRUNK, 0.20, 0.30, -0.79, -0.76)


def trunk_upper(out: bmesh.types.BMesh) -> None:
    """The trunk's top run, from the channel floor up to the breech."""
    add_duct(out, 2, -0.54, -0.10, TRUNK, half=0.17, collars=[-0.10])
    add_frame(out, TRUNK, 0.16, 0.24, -0.54, -0.51)


def internal_pieces(index: int, proxies: Proxies) -> list[Piece]:
    """The stage's internals as named builders, so each can be checked against the walls."""
    pieces: list[Piece] = [
        ("trunk_lower", trunk_lower),
        ("ammo", add_ammo),
        ("batteries", add_batteries),
        ("rack", add_rack),
        ("struts", lambda o: add_struts(o, proxies, [45, 135, 225, 315] + ([0, 90, 180, 270] if index >= 2 else []))),
    ]
    if index >= 2:
        pieces += [("trunk_upper", trunk_upper), ("cowl_racks", add_cowl_racks)]
    if index <= 2:
        pieces.append(("cans", lambda o: add_cans(o, proxies)))
    return pieces


def internals(out: bmesh.types.BMesh, index: int, proxies: Proxies) -> None:
    for _name, build in internal_pieces(index, proxies):
        build(out)


HIDERS = {"Az_ConeFootClamps": 3, "Az_ConeTopClamps": 3}     # parts that cover others, and the stage they go in


def covered(f: Face, tree: BVHTree) -> bool:
    c = f.calc_center_median()
    loc, no, _i, d = tree.find_nearest(c)
    return loc is not None and d < 0.05 and (d < 0.01 or (c - loc).dot(no) < 0)


def real_piece(name: str, proxies: Proxies, index: int = 3) -> bmesh.types.BMesh:
    """A real part as a stage shows it: single-sided ones closed into plates, less what a part not yet in covers."""
    if name not in BACKED:
        return proxies.parts[name].copy()
    src = proxies.parts[name].copy()
    for hider, stage in HIDERS.items():
        if index < stage:
            tree = proxies.trees[hider]
            bmesh.ops.delete(src, geom=[f for f in src.faces if covered(f, tree)], context='FACES')
    plate = panel(src)
    src.free()
    return plate


def stage_shell(index: int, proxies: Proxies, counts: dict[str, int]) -> bmesh.types.BMesh:
    """Everything in a stage but the internals: real parts and the framed shells."""
    out = bmesh.new()
    taken: set = set()
    for i in range(1, index + 1):
        for name in REAL[i]:
            piece = real_piece(name, proxies, index)
            append(out, piece)
            piece.free()
    counts["parts"] = tri(out)
    for shell, looks in shells(proxies):
        if index in looks:
            shell_stage(out, shell, looks[index], proxies, taken, counts)
    return out


def self_crossing(faces: list[Face]) -> bool:
    """Two faces of one piece that cross without sharing a corner: a plate whose back folds over itself in a tight
    corner, whose inside test is wrong."""
    verts = list(dict.fromkeys(v for f in faces for v in f.verts))
    index = {v: i for i, v in enumerate(verts)}
    polys = [[index[v] for v in f.verts] for f in faces]
    tree = BVHTree.FromPolygons([v.co for v in verts], polys)
    corners = [set(p) for p in polys]
    return any(a != b and not corners[a] & corners[b] for a, b in tree.overlap(tree))


def buried(bm: bmesh.types.BMesh) -> list[Face]:
    """Faces wholly inside another closed piece of the stage, which no one can see: the stage is one static mesh,
    so the finished model's cull test (builders/cull.py) holds without its same-part rule. Only pieces whose
    faces never cross hide others."""
    bm.faces.index_update()
    solids, owner = islands(bm)
    pieces: dict[int, list[Face]] = {}
    for f in bm.faces:
        if owner[f.index] is not None:
            pieces.setdefault(owner[f.index], []).append(f)
    sound = [k for k in range(len(solids)) if not self_crossing(pieces[k])]
    if not sound:
        return []
    lo = np.array([solids[k].lo for k in sound])
    hi = np.array([solids[k].hi for k in sound])
    out = []
    for f in bm.faces:
        pts = probes(f)
        a = np.array(pts)
        near = np.nonzero((a.min(0) >= lo).all(1) & (a.max(0) <= hi).all(1))[0]
        others = [solids[sound[k]] for k in near if sound[k] != owner[f.index]]
        if others and inside(pts, others):
            out.append(f)
    return out


def drop_duplicates(out: bmesh.types.BMesh) -> int:
    """Delete faces with the same corners and facing as an earlier one (a rib two shells both framed would z-fight);
    returns the triangles dropped."""
    seen: set = set()
    dup: list[Face] = []
    for f in out.faces:
        key = (frozenset(tuple(round(c, 4) for c in v.co) for v in f.verts), tuple(round(c, 2) for c in f.normal))
        if key in seen:
            dup.append(f)
        else:
            seen.add(key)
    dropped = sum(len(f.verts) - 2 for f in dup)
    bmesh.ops.delete(out, geom=dup, context='FACES')
    return dropped


def stage_bmesh(index: int, proxies: Proxies) -> bmesh.types.BMesh:
    counts: dict[str, int] = {}
    out = stage_shell(index, proxies, counts)
    before = tri(out)
    internals(out, index, proxies)
    counts["internals"] = tri(out) - before
    out.normal_update()
    counts["duplicates"] = drop_duplicates(out)
    hidden = buried(out)
    counts["buried"] = sum(len(f.verts) - 2 for f in hidden)
    bmesh.ops.delete(out, geom=hidden, context='FACES')
    box_uv(out)
    bmesh.ops.triangulate(out, faces=out.faces[:])
    out.normal_update()
    smooth_by_angle(out, flat_is_sharp=False)       # built shapes are flat-faced: their round ones shade round
    print("BUILD STAGE BS%d: %d triangles %s" % (index, len(out.faces), counts))
    return out


def build(scene: bpy.types.Scene, proxies: Proxies, material: bpy.types.Material, seut_col,
          shade: Callable[[bpy.types.Object, bpy.types.Scene], None]) -> None:
    """BS1 to BS3 into scene's BS collections, one mesh each; shade applies a Weighted Normal on its sharp edges."""
    for index in (1, 2, 3):
        col = seut_col(scene, 'bs', index)
        for ob in list(col.objects):
            bpy.data.objects.remove(ob)
        name = "%s_BS%d" % (scene.seut.subtypeId, index)
        bm = stage_bmesh(index, proxies)
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(material)
        ob = bpy.data.objects.new(name, me)
        col.objects.link(ob)
        shade(ob, scene)
        print("BUILD STAGE %s: %d triangles" % (name, len(ob.data.polygons)))
