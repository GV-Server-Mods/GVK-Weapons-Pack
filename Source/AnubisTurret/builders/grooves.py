"""Keen's classic seam (Decals_Atlas_A_01 #58) laid as the se-dev-blender skill asks (references/atlas-regions/
seams.md, "Groove direction"): its groove is one-sided, so every face is laid right-handed and each run of touching
faces runs one way, else a join shows a jog. Its U is kept off the strip's scratch marks (decals.CLASSIC_CLEAN_U).

Run on the finished decal objects, after every cut and drape.
"""
import math
from collections import defaultdict
from dataclasses import dataclass

import bmesh
from mathutils import Matrix, Vector
from mathutils.kdtree import KDTree

from common import unique
from decals import CLASSIC_CLEAN_U, CLASSIC_SEAM, LIGHT_BANDS, SEAMS, line_piece

STRIP_MATERIALS = tuple(m for m in (SEAMS, LIGHT_BANDS) if line_piece(m) == CLASSIC_SEAM)
BAND = (CLASSIC_SEAM[1], CLASSIC_SEAM[3])
TOUCH = 0.0025              # corners this close meet
SQUARE = 0.2                # faces whose U meet nearer square than this are left as they are
STRAIGHT = 0.9              # faces whose U meet nearer parallel than this run on along one line
FOLDED_BACK = -0.2          # faces meeting at a sharper fold than this are not one run
SAME_UV = 1e-5              # two pieces' corners carrying uvs this close are one corner of one laid face
SAME_MAP = 0.01             # and pieces whose dP/du differ by less than this share map U alike


@dataclass
class _Strip:
    """One face of the strip as it was laid, in its pieces: a join cuts a face where another line's tip lies over it,
    and the pieces share the cut's corners. The pieces turn and move as one, else each piece's U moves its own way and
    the cut shows as a joint at the wrong angle (the owner: "this miter has an incorrect angle", 2026-12-15)."""
    faces: list[bmesh.types.BMFace]
    uv: bmesh.types.BMLayerItem
    world: Matrix

    def loops(self) -> list[bmesh.types.BMLoop]:
        return [loop for f in self.faces for loop in f.loops]

    def corners(self) -> list[Vector]:
        return [self.world @ v.co for f in self.faces for v in f.verts]

    def normal(self) -> Vector:
        return (self.world.to_3x3() @ self.faces[0].normal).normalized()

    def axes(self) -> tuple[Vector, Vector] | None:
        """dP/du and dP/dv in world space, from the corner triple that maps best."""
        return _axes([loop for f in self.faces for loop in f.loops], self.uv, self.world)

    def us(self) -> list[float]:
        return [loop[self.uv].uv.x for loop in self.loops()]

    def flip_u(self) -> None:
        lo, hi = min(self.us()), max(self.us())
        for loop in self.loops():
            loop[self.uv].uv.x = lo + hi - loop[self.uv].uv.x

    def turn(self) -> None:
        """Half a turn in the strip: the same piece, run the other way."""
        self.flip_u()
        for loop in self.loops():
            loop[self.uv].uv.y = BAND[0] + BAND[1] - loop[self.uv].uv.y


def _axes(loops: list[bmesh.types.BMLoop], uv, world: Matrix) -> tuple[Vector, Vector] | None:
    """dP/du and dP/dv in world space, from the triple of consecutive corners of one face that maps best."""
    best = None
    for i, a in enumerate(loops):
        b, c = a.link_loop_next, a.link_loop_next.link_loop_next
        s0, s1, s2 = a[uv].uv, b[uv].uv, c[uv].uv
        det = (s1.x - s0.x) * (s2.y - s0.y) - (s2.x - s0.x) * (s1.y - s0.y)
        if best is None or abs(det) > abs(best[0]):
            best = (det, a, b, c)
    det, a, b, c = best
    if abs(det) < 1e-10:
        return None
    s0, s1, s2 = a[uv].uv, b[uv].uv, c[uv].uv
    e1, e2 = world @ b.vert.co - world @ a.vert.co, world @ c.vert.co - world @ a.vert.co
    du1, dv1, du2, dv2 = s1.x - s0.x, s1.y - s0.y, s2.x - s0.x, s2.y - s0.y
    return (e1 * dv2 - e2 * dv1) / det, (e2 * du1 - e1 * du2) / det


def _strips(bm, world: Matrix, materials: list[str]) -> list[_Strip]:
    uv = bm.loops.layers.uv.active
    faces = []
    for f in bm.faces:
        name = materials[f.material_index] if f.material_index < len(materials) else ""
        if name.split(".")[0] not in STRIP_MATERIALS:
            continue
        if all(BAND[0] - 0.002 < loop[uv].uv.y < BAND[1] + 0.002 for loop in f.loops):
            faces.append(f)
    return [_Strip(pieces, uv, world) for pieces in _laid_faces(faces, uv, world)]


def _laid_faces(faces: list[bmesh.types.BMFace], uv, world: Matrix) -> list[list[bmesh.types.BMFace]]:
    """The faces gathered into the faces they were laid as: pieces of one share corners that carry one uv and map
    U the same way (runs that meet at a mitre may share corners too, but turn there)."""
    index = {f: i for i, f in enumerate(faces)}
    parent = list(range(len(faces)))
    u_dirs = []
    for f in faces:
        axes = _axes(list(f.loops), uv, world)
        u_dirs.append(axes[0] if axes is not None else None)

    def one_map(i: int, j: int) -> bool:
        a, b = u_dirs[i], u_dirs[j]
        return a is not None and b is not None and (a - b).length < SAME_MAP * a.length

    def root(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for v in unique(v for f in faces for v in f.verts):
        mine = [loop for loop in v.link_loops if loop.face in index]
        for k, a in enumerate(mine):
            for b in mine[k + 1:]:
                i, j = index[a.face], index[b.face]
                if (a[uv].uv - b[uv].uv).length < SAME_UV and one_map(i, j):
                    parent[root(i)] = root(j)
    laid: dict[int, list[bmesh.types.BMFace]] = defaultdict(list)
    for f, i in index.items():
        laid[root(i)].append(f)
    return list(laid.values())


def _right_handed(strip: _Strip) -> bool:
    """Lay a face right-handed (U, V and its normal); True if it was mirrored."""
    axes = strip.axes()
    if axes is None or axes[0].cross(axes[1]).dot(strip.normal()) > 0:
        return False
    strip.flip_u()
    return True


def _agrees(a: _Strip, b: _Strip) -> bool:
    """Does b run a's way? Both laid right-handed, their U must point the same way along the line: a line's corners
    turn under 90 degrees at any one joint, its sharp corners being chamfered. A face's middle can't tell which end
    a joint is at: the drape leaves slivers under a millimetre long."""
    axes_a, axes_b = a.axes(), b.axes()
    if axes_a is None or axes_b is None:
        return True
    return axes_a[0].normalized().dot(axes_b[0].normalized()) > -SQUARE


@dataclass
class _Touching:
    """Which faces have two corners or more within TOUCH of another's (separate runs meeting at a fold or a cut are
    not welded)."""
    strips: list[_Strip]
    corners: list[list[Vector]]
    tree: KDTree
    owner: list[int]

    @classmethod
    def from_strips(cls, strips: list[_Strip]) -> "_Touching":
        corners = [s.corners() for s in strips]
        owner = [i for i, pts in enumerate(corners) for _ in pts]
        tree = KDTree(len(owner))
        for n, p in enumerate(p for pts in corners for p in pts):
            tree.insert(p, n)
        tree.balance()
        return cls(strips, corners, tree, owner)

    def neighbours(self, i: int) -> list[int]:
        """Each face joined to face i along an edge, not folded back on it."""
        near: dict[int, set[int]] = defaultdict(set)
        for k, p in enumerate(self.corners[i]):
            for _, n, _ in self.tree.find_range(p, TOUCH):
                if self.owner[n] != i:
                    near[self.owner[n]].add(k)
        normal = self.strips[i].normal()
        return [j for j, mine in near.items() if len(mine) >= 2 and normal.dot(self.strips[j].normal()) > FOLDED_BACK]


def _alignment(a: _Strip, b: _Strip) -> float:
    """How nearly a's U and b's run along one line (1: one line, 0: square across a mitre)."""
    axes_a, axes_b = a.axes(), b.axes()
    if axes_a is None or axes_b is None:
        return 0.0
    return abs(axes_a[0].normalized().dot(axes_b[0].normalized()))


def _one_way(strips: list[_Strip]) -> int:
    """Each run of touching faces turned to run one way, from its first face; returns how many faces turned."""
    touching = _Touching.from_strips(strips)
    seen, turned = set(), 0
    for seed in range(len(strips)):
        if seed in seen:
            continue
        seen.add(seed)
        queue = [seed]
        while queue:
            i = queue.pop()
            for j in touching.neighbours(i):
                if j in seen:
                    continue
                if not _agrees(strips[i], strips[j]):
                    strips[j].turn()
                    turned += 1
                seen.add(j)
                queue.append(j)
    return turned


def _straight_run(strips: list[_Strip], touching: _Touching, seed: int) -> dict[int, bool]:
    """Each face of seed's straight run (faces running on along one line, U within STRAIGHT of parallel), and
    whether it runs against seed."""
    against = {seed: False}
    queue = [seed]
    while queue:
        i = queue.pop()
        for j in touching.neighbours(i):
            if j not in against and _alignment(strips[i], strips[j]) >= STRAIGHT:
                against[j] = against[i] if _agrees(strips[i], strips[j]) else not against[i]
                queue.append(j)
    return against


def _mend(strips: list[_Strip]) -> int:
    """A face _one_way reached first across a square mitre, where U meets U square and either way agrees, kept its way
    though its own run went the other (h85: a run's end piece on the deck showed its groove reversed): in each straight
    run the faces running against the larger area turn; returns how many."""
    touching = _Touching.from_strips(strips)
    seen: set[int] = set()
    turned = 0
    for seed in range(len(strips)):
        if seed in seen:
            continue
        run = _straight_run(strips, touching, seed)
        seen.update(run)
        fewer = _area(strips, run, True) <= _area(strips, run, False)
        for i in (i for i in run if run[i] == fewer):
            strips[i].turn()
            turned += 1
    return turned


def _area(strips: list[_Strip], run: dict[int, bool], against: bool) -> float:
    return sum(f.calc_area() for i, side in run.items() if side == against for f in strips[i].faces)


def _off_scratches(strip: _Strip) -> bool:
    """Move a face's U into the strip's clean run: by whole repeats if it fits so, else to the run's start, squeezed
    if it is longer; True if it moved."""
    lo, hi = CLASSIC_CLEAN_U
    us = strip.us()
    u0, u1 = min(us), max(us)
    shift = -math.floor(u0)
    if lo <= u0 + shift and u1 + shift <= hi:
        if shift == 0:
            return False
        for loop in strip.loops():
            loop[strip.uv].uv.x += shift
        return True
    scale = min(1.0, (hi - lo) / max(u1 - u0, 1e-9))
    for loop in strip.loops():
        loop[strip.uv].uv.x = lo + (loop[strip.uv].uv.x - u0) * scale
    return True


def tidy_classic_seams(objects) -> dict[str, int]:
    """Every strip 58 face on objects laid right-handed, run one way along its run and moved off the scratches."""
    meshes, strips = [], []
    for ob in objects:
        materials = [m.name if m else "" for m in ob.data.materials]
        if not any(m.split(".")[0] in STRIP_MATERIALS for m in materials):
            continue
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        meshes.append((ob, bm))
        strips += _strips(bm, ob.matrix_world.copy(), materials)
    mirrored = sum(_right_handed(s) for s in strips)
    turned = _one_way(strips)
    mended = _mend(strips)
    moved = sum(_off_scratches(s) for s in strips)
    for ob, bm in meshes:
        bm.to_mesh(ob.data)
        bm.free()
    return {"faces": len(strips), "mirrored": mirrored, "turned": turned, "mended": mended, "moved": moved}
