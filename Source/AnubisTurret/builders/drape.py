"""Lay each decal face that hangs over a fold in the surface onto the faces it covers.

A flat decal face over a fold floats off the surface past the fold, or sinks into it where the fold is concave. As the
skill asks (se-dev-blender references/hard-surface.md, "Decals draped across several faces"), such a face is cut
where the faces under it meet, each part is laid on its own face at the decal's stand-off, and the points on a cut
sit on the mitred normal, so the parts meet. Parts under SLIVER are dropped: they fold and flip their tangents.
"""
import math
from dataclasses import dataclass

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

from decals import DL, GAP_SEAM, LINE_PIECES, PANEL_LINE, SEAMS, Corner, area, cut

FOLD = 1.0          # degrees: faces turned more than this from each other are two planes (as keen_check's regions)
STEEP = 30.0        # degrees: a face turned more than this from the decal is a wall it stops at, not one it lies on
REACH = 0.005       # m: how far a fold may lie off the decal's own surface and still be under it, plus BEND of the
BEND = 0.15         # decal's size: a wide decal tilted off its surface stands farther off it at its rim
ABOVE = 0.005       # m: rays look for the surface from this far above a decal point (a concave fold rises past it)
SAMPLE = 0.02       # m: folds are found from points this far apart along them
SLIVER = 1e-6       # m2
SAME_LINE = 1e-5    # m: two cuts this close are one
NARROW = 0.0003     # m: a fold that would cut off a strip narrower than this is left uncut: the strip stands off its
                    # face a few hundredths of a millimetre, where a cut would leave a sliver of a decal


@dataclass(frozen=True)
class Fold:
    a: Vector
    b: Vector
    normals: tuple[Vector, Vector]


@dataclass(frozen=True)
class Plane:
    point: Vector
    nrm: Vector


@dataclass(frozen=True)
class Line:
    """A cut in a decal's plane: a point on it and the side it keeps."""
    on: Vector
    keep: Vector


def _world_normals(o):
    return o.matrix_world.inverted_safe().transposed().to_3x3()


class Surface:
    """The faces decals lie on, in world space: a BVH to find the face under a point and the folds between faces."""

    def __init__(self, objects):
        dg = bpy.context.evaluated_depsgraph_get()
        verts: list[Vector] = []
        polys: list[tuple[int, ...]] = []
        self.folds: list[Fold] = []
        for o in objects:
            ev = o.evaluated_get(dg)
            me = ev.to_mesh()
            base = len(verts)
            verts += [o.matrix_world @ v.co for v in me.vertices]
            polys += [tuple(base + i for i in p.vertices) for p in me.polygons]
            self._add_folds(me, verts, base, _world_normals(o))
            ev.to_mesh_clear()
        self.bvh = BVHTree.FromPolygons(verts, polys)
        samples = []
        for k, f in enumerate(self.folds):
            n = max(1, math.ceil((f.b - f.a).length / SAMPLE))
            samples += [(f.a.lerp(f.b, s / n), k) for s in range(n + 1)]
        self.kd = KDTree(len(samples))
        for i, (p, _) in enumerate(samples):
            self.kd.insert(p, i)
        self.kd.balance()
        self.sample_fold = [k for _, k in samples]

    def _add_folds(self, me, verts, base, to_world) -> None:
        normals = [(to_world @ p.normal).normalized() for p in me.polygons]
        faces_of: dict[tuple[int, int], list[int]] = {}
        for p in me.polygons:
            for key in p.edge_keys:
                faces_of.setdefault(key, []).append(p.index)
        flat, steep = math.cos(math.radians(FOLD)), math.cos(math.radians(STEEP))
        for (i, j), fs in faces_of.items():
            if len(fs) == 2 and steep < normals[fs[0]].dot(normals[fs[1]]) < flat:
                self.folds.append(Fold(verts[base + i], verts[base + j], (normals[fs[0]], normals[fs[1]])))

    def plane_under(self, p: Vector, nrm: Vector) -> tuple[Plane, float] | None:
        """The face under a decal point and the point's height above it, if that face lies within STEEP of nrm."""
        loc, hn, _, dist = self.bvh.ray_cast(p + nrm * ABOVE, -nrm, ABOVE + 0.03)
        if loc is None or hn.dot(nrm) < math.cos(math.radians(STEEP)):
            return None
        return Plane(loc, hn.normalized()), (p - loc).dot(hn)

    def lines_under(self, corners: list[Corner], nrm: Vector, lift: float) -> list[Line]:
        """The folds under a decal face, as cuts in its plane, each carried up to it along the fold's mitred normal,
        where the parts' shared points go (_mitre). Carried along the face's own normal, a cut fell lift times the
        tangent of half the fold short of the edge of a line already laid round a round (Round.wrap), and cut off a
        strip that folded back on itself: 0.36 mm at the vents' corner rounds, two standing slivers at every fold
        that the export's decal snap could not lift clear (h92)."""
        centre = sum((p for p, _ in corners), Vector()) / len(corners)
        reach = max((p - centre).length for p, _ in corners) + SAMPLE
        steep = math.cos(math.radians(STEEP))
        lines: list[Line] = []
        for k in {self.sample_fold[i] for _, i, _ in self.kd.find_range(centre, reach)}:
            f = self.folds[k]
            if min(n.dot(nrm) for n in f.normals) < steep:
                continue
            d = f.b - f.a
            q = f.a + d * max(0.0, min(1.0, (centre - f.a).dot(d) / d.length_squared))
            if abs((centre - q).dot(nrm) - lift) > REACH + reach * BEND:
                continue
            mitre = (f.normals[0] + f.normals[1]).normalized()
            a, b = (x + mitre * ((centre - x).dot(nrm) / mitre.dot(nrm)) for x in (f.a, f.b))
            run = b - a
            if run.length < 1e-6:
                continue
            line = Line(a, nrm.cross(run).normalized())
            if self._crosses(corners, line, run) and not any(_same(line, other) for other in lines):
                lines.append(line)
        return lines

    @staticmethod
    def _crosses(corners: list[Corner], line: Line, run: Vector) -> bool:
        sides = [(p - line.on).dot(line.keep) for p, _ in corners]
        along = [(p - line.on).dot(run.normalized()) for p, _ in corners]
        return min(sides) < -NARROW and max(sides) > NARROW and max(along) > 0 and min(along) < run.length


def _split(part: list[Corner], line: Line) -> list[list[Corner]]:
    """The part cut in two along the line, unless that leaves a strip narrower than NARROW."""
    sides = [(p - line.on).dot(line.keep) for p, _ in part]
    if min(sides) > -NARROW or max(sides) < NARROW:
        return [part]
    return [cut(part, line.on, line.keep), cut(part, line.on, -line.keep)]


def _same(a: Line, b: Line) -> bool:
    return abs(a.keep.dot(b.keep)) > 0.99999 and abs((a.on - b.on).dot(b.keep)) < SAME_LINE


def _centre(corners: list[Corner]) -> Vector:
    return sum((p for p, _ in corners), Vector()) / len(corners)


def _key(p: Vector) -> tuple[int, int, int]:
    return tuple(round(c * 1e5) for c in p)      # 0.01 mm: one place, whichever face worked it out


Laid = list[tuple[Vector, Corner]]     # a part's corners: where each now lies, and where it lay with its uv


def drape_face(corners: list[Corner], nrm: Vector, surface: Surface) -> list[Laid] | None:
    """The face's parts laid on the faces under it, or None where it lies parallel to the one face under it. A face
    tilted off every face under it (a piece of a decal bent round a curve that is not the surface's own) is laid
    flat on it too."""
    under = [surface.plane_under(p, nrm) for p in [_centre(corners)] + [p for p, _ in corners]]
    under = [u for u in under if u is not None]
    if not under:
        return None
    lift = max(min(h for _, h in under), DL)
    parts = [corners]
    for line in surface.lines_under(corners, nrm, lift):
        parts = [half for part in parts for half in _split(part, line) if area(half) > 0]
    planes = [surface.plane_under(_centre(part), nrm) for part in parts]
    planes = [p[0] if p is not None and abs(p[1] - lift) < REACH + lift else None for p in planes]
    if all(p is None or p.nrm.dot(nrm) > math.cos(math.radians(FOLD)) for p in planes):
        return None
    laid: list[list[tuple[Vector, Corner]]] = []
    for part, plane in zip(parts, planes):
        laid.append([(_lay(p, nrm, lift, plane), (p, st)) for p, st in part])
    laid = _mitre(laid, planes, lift)
    return [part for part, plane in zip(laid, planes)
            if area([(q, st) for q, (_, st) in part]) >= SLIVER and not _folded(part, plane.nrm if plane else nrm)]


def _folded(part: Laid, nrm: Vector) -> bool:
    """Has the mitre carried the part's corners past each other, so it faces into its surface? Where three folds
    meet (a round's end at another round, the tail top's corners) a narrow part folds over (h68: 4.5 mm2)."""
    pts = [q for q, _ in part]
    newell = sum((a.cross(b) for a, b in zip(pts, pts[1:] + pts[:1])), Vector())
    return newell.dot(nrm) < 0


def _lay(p: Vector, nrm: Vector, lift: float, plane: Plane | None) -> Vector:
    """A decal point dropped to its own surface, carried along nrm onto plane and lifted off it again."""
    if plane is None:
        return p
    on = p - nrm * lift
    on += nrm * ((plane.point - on).dot(plane.nrm) / nrm.dot(plane.nrm))
    return on + plane.nrm * lift


def _mitre(laid, planes: list[Plane | None], lift: float):
    """Points shared by parts on different planes moved onto the mitred normal, so the parts meet."""
    shared: dict[tuple[int, int, int], list[tuple[int, int]]] = {}
    for i, part in enumerate(laid):
        for j, (_, (p, _)) in enumerate(part):
            shared.setdefault(_key(p), []).append((i, j))
    for users in shared.values():
        normals = [planes[i].nrm for i, _ in users if planes[i] is not None]
        if len(users) < 2 or len(normals) < len(users):
            continue
        mid = sum(normals, Vector()).normalized()
        on = sum((laid[i][j][0] - planes[i].nrm * lift for i, j in users), Vector()) / len(users)
        q = on + mid * (lift / mid.dot(normals[0]))
        for i, j in users:
            laid[i][j] = (q, laid[i][j][1])
    return laid


def drape(decals, surfaces) -> dict[str, int]:
    """Drape every face of the decal objects over the surface objects; returns how many faces each had redone."""
    bpy.context.view_layer.update()
    surface = Surface(surfaces)
    done = {}
    for o in decals:
        mw, inv, to_world = o.matrix_world, o.matrix_world.inverted(), _world_normals(o)
        bm = bmesh.new()
        bm.from_mesh(o.data)
        uv = bm.loops.layers.uv.active
        bm.normal_update()
        lay = Relay(bm, uv, mw)
        materials = [m.name if m is not None else "" for m in o.data.materials]
        for f in [f for f in bm.faces if f.calc_area() >= SLIVER]:
            parts = drape_face([(mw @ loop.vert.co, tuple(loop[uv].uv)) for loop in f.loops],
                               (to_world @ f.normal).normalized(), surface)
            if parts is not None:
                lay.add(f, parts, _is_line(f, uv, materials))
        if lay.count:
            lay.finish()
            bm.to_mesh(o.data)
            done[o.name] = lay.count
        bm.free()
    return done


class Relay:
    """The changes to one decal mesh. A face laid whole keeps its corners, which move (to the middle of where each
    face sharing them puts them, and with any other face's corner that lay there), so a panel line's pieces stay one
    stroke and strips laid side by side stay closed. A face cut in parts is replaced by its
    parts, each its own piece (a bolt draped over a fold is two decals, each inside its face), but a panel line's parts
    are welded to each other and to the line's other pieces, one stroke. Corners that lay on another face's corner
    are put together with it again."""

    def __init__(self, bm, uv, mw):
        self.bm, self.uv, self.mw, self.inv = bm, uv, mw, mw.inverted()
        self.lay_at = {v: _key(mw @ v.co) for v in bm.verts}
        self.moves: dict = {}
        self.dead: list = []
        self.joins: dict[tuple[int, int, int], list] = {}
        self.welds: set[tuple[int, int, int]] = set()
        self.count = 0

    def add(self, f, parts: list[Laid], weld: bool) -> None:
        self.count += 1
        if len(parts) == 1 and len(parts[0]) == len(f.loops):
            for loop, (q, _) in zip(f.loops, parts[0]):
                self.moves.setdefault(loop.vert, []).append(self.inv @ q)
            return
        self.dead.append(f)
        for part in parts:
            self._add_part(f, part)
            if weld:
                self.welds.update(_key(p) for _, (p, _) in part)

    def _add_part(self, like, part: Laid) -> None:
        verts = [self.bm.verts.new(self.inv @ q) for q, _ in part]
        for v, (_, (p, _)) in zip(verts, part):
            self.joins.setdefault(_key(p), []).append(v)
        nf = self.bm.faces.new(verts)
        nf.material_index, nf.smooth = like.material_index, like.smooth
        for loop, (_, (_, st)) in zip(nf.loops, part):
            loop[self.uv].uv = st

    def finish(self) -> None:
        for v, spots in self.moves.items():
            v.co = sum(spots, Vector()) / len(spots)
            self.joins.setdefault(self.lay_at[v], []).append(v)
        bmesh.ops.delete(self.bm, geom=self.dead, context='FACES')
        self.joins = {key: [v for v in vs if v.is_valid] for key, vs in self.joins.items()}
        self.joins = {key: vs for key, vs in self.joins.items() if vs}
        made = {v for vs in self.joins.values() for v in vs}
        for v in self.bm.verts:
            if v not in made and self.lay_at.get(v) in self.joins:
                self.joins[self.lay_at[v]].append(v)
        for key, vs in self.joins.items():
            mid = sum((v.co for v in vs), Vector()) / len(vs)
            if key in self.welds and len(vs) > 1:
                bmesh.ops.pointmerge(self.bm, verts=vs, merge_co=mid)
                continue
            for v in vs:
                v.co = mid


def _is_line(f, uv, materials: list[str]) -> bool:
    """Is the face a piece of a panel line (the line piece its material draws seams with)?"""
    name = materials[f.material_index] if f.material_index < len(materials) else ""
    box = LINE_PIECES.get(name) or (PANEL_LINE if name.startswith("Atlas4") else None)
    boxes = [box] + [GAP_SEAM] * (name == SEAMS) if box else []
    return any(all(b[1] - 1e-3 <= loop[uv].uv.y <= b[3] + 1e-3 for loop in f.loops) for b in boxes)
