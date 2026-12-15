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

from decals import CLASSIC_CLEAN_U, CLASSIC_SEAM, LIGHT_BANDS, SEAMS

STRIP_MATERIALS = (SEAMS, LIGHT_BANDS)
BAND = (CLASSIC_SEAM[1], CLASSIC_SEAM[3])
TOUCH = 0.0025              # corners this close meet
SQUARE = 0.2                # faces whose U meet nearer square than this are left as they are
FOLDED_BACK = -0.2          # faces meeting at a sharper fold than this are not one run


@dataclass
class _Strip:
    """One face of the strip: its bmesh face and uv layer, and the object's world matrix."""
    face: bmesh.types.BMFace
    uv: bmesh.types.BMLayerItem
    world: Matrix

    def corners(self) -> list[Vector]:
        return [self.world @ v.co for v in self.face.verts]

    def normal(self) -> Vector:
        return (self.world.to_3x3() @ self.face.normal).normalized()

    def axes(self) -> tuple[Vector, Vector] | None:
        """dP/du and dP/dv in world space, from the corner triple that maps best."""
        loops, best = list(self.face.loops), None
        for i in range(len(loops)):
            a, b, c = loops[i], loops[(i + 1) % len(loops)], loops[(i + 2) % len(loops)]
            s0, s1, s2 = a[self.uv].uv, b[self.uv].uv, c[self.uv].uv
            det = (s1.x - s0.x) * (s2.y - s0.y) - (s2.x - s0.x) * (s1.y - s0.y)
            if best is None or abs(det) > abs(best[0]):
                best = (det, a, b, c)
        det, a, b, c = best
        if abs(det) < 1e-10:
            return None
        s0, s1, s2 = a[self.uv].uv, b[self.uv].uv, c[self.uv].uv
        e1, e2 = self.world @ b.vert.co - self.world @ a.vert.co, self.world @ c.vert.co - self.world @ a.vert.co
        du1, dv1, du2, dv2 = s1.x - s0.x, s1.y - s0.y, s2.x - s0.x, s2.y - s0.y
        return (e1 * dv2 - e2 * dv1) / det, (e2 * du1 - e1 * du2) / det

    def us(self) -> list[float]:
        return [loop[self.uv].uv.x for loop in self.face.loops]

    def flip_u(self) -> None:
        lo, hi = min(self.us()), max(self.us())
        for loop in self.face.loops:
            loop[self.uv].uv.x = lo + hi - loop[self.uv].uv.x

    def turn(self) -> None:
        """Half a turn in the strip: the same piece, run the other way."""
        self.flip_u()
        for loop in self.face.loops:
            loop[self.uv].uv.y = BAND[0] + BAND[1] - loop[self.uv].uv.y


def _strips(bm, world: Matrix, materials: list[str]) -> list[_Strip]:
    uv = bm.loops.layers.uv.active
    out = []
    for f in bm.faces:
        name = materials[f.material_index] if f.material_index < len(materials) else ""
        if name.split(".")[0] not in STRIP_MATERIALS:
            continue
        if all(BAND[0] - 0.002 < loop[uv].uv.y < BAND[1] + 0.002 for loop in f.loops):
            out.append(_Strip(f, uv, world))
    return out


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
        for loop in strip.face.loops:
            loop[strip.uv].uv.x += shift
        return True
    scale = min(1.0, (hi - lo) / max(u1 - u0, 1e-9))
    for loop in strip.face.loops:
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
    moved = sum(_off_scratches(s) for s in strips)
    for ob, bm in meshes:
        bm.to_mesh(ob.data)
        bm.free()
    return {"faces": len(strips), "mirrored": mirrored, "turned": turned, "moved": moved}
