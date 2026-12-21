"""Every decal laid over a line (a hinge across a hatch's line, a #36 recess with its wide edge on a line's middle)
lies on the paint instead: the line is cut away under the part of the decal the game draws. In game overlapping decals
draw in a fixed order with no depth write, not by height, and the lines drew over them (the owner, of the h85 look
test: "the hinges on the access panels hinge decals are underneath the seams instead of on top of them like I
wanted", 2026-12-17; se-dev-blender references/decals.md, "Lay layered decals side by side, not stacked").

What the game draws of a decal is the convex hull of its texels whose alpha mask is at least half (every decal
material here is DECAL_CUTOUT), so the line still runs under a piece's clear corners (a #36's slanted ends).

Run on the finished decal objects, after the line tips and the grooves.
"""
import math
import os
import xml.etree.ElementTree as ElementTree
from collections import defaultdict
from collections.abc import Callable

import bmesh
import bpy
import numpy as np
from mathutils import Vector

from common import MATERIALS_BLEND, unique
from joins import (CELL, FLAT, ON_CUT, ON_TOP, SAME_POINT, SMALLEST, Line, Patch, Plane2D, clip, grid_of, lines_of,
                   signed_area, snap_to_sides, splits, thin_for)

ASSETS = os.path.dirname(os.path.dirname(MATERIALS_BLEND))
SHOWN = 0.5                 # the alpha a DECAL_CUTOUT texel is drawn from
TRIM = 1.0                  # texels: an outline's corner standing less than this off the line past it is cut off (a
                            # round end's many short sides each cut the line again)
REACH = 0.001               # m: a cover's sides farther than this outside a line face do not cut it: a rounded
                            # end's many short sides each sliced the whole line along its length (h86 first build)
TEXTURE_FILES = (".TIF", ".tif", ".png", ".dds")

UV = tuple[float, float]


def alpha_paths() -> dict[str, str]:
    """Each vanilla material's alpha mask file (Materials.xml beside Materials.blend)."""
    root = ElementTree.parse(os.path.join(os.path.dirname(MATERIALS_BLEND), "Materials.xml")).getroot()
    out = {}
    for material in root.iter("Material"):
        for param in material.iter("Parameter"):
            if param.get("Name") == "AlphamaskTexture" and param.text:
                out[material.get("Name")] = os.path.splitext(os.path.join(ASSETS, param.text))[0]
    return out


class AlphaMasks:
    """Alpha masks by material, loaded on first use, as arrays indexed [row from the bottom, column]."""

    def __init__(self):
        self.paths = alpha_paths()
        self.loaded: dict[str, np.ndarray | None] = {}

    def of(self, material: str) -> np.ndarray | None:
        if material not in self.loaded:
            self.loaded[material] = self._load(self.paths.get(material))
        return self.loaded[material]

    @staticmethod
    def _load(stem: str | None) -> np.ndarray | None:
        path = next((stem + ext for ext in TEXTURE_FILES if stem and os.path.exists(stem + ext)), None)
        if path is None:
            return None
        image = bpy.data.images.load(path, check_existing=False)
        w, h = image.size
        pixels = np.empty(w * h * 4, np.float32)
        image.pixels.foreach_get(pixels)
        bpy.data.images.remove(image)
        return pixels.reshape(h, w, 4)[:, :, 0].copy()


def hull(points: list[UV]) -> list[UV]:
    """Convex hull, anticlockwise (monotone chain)."""
    pts = sorted(set(points))
    if len(pts) < 3:
        return pts

    def half(seq: list[UV]) -> list[UV]:
        out: list[UV] = []
        for p in seq:
            while len(out) >= 2 and ((out[-1][0] - out[-2][0]) * (p[1] - out[-2][1])
                                     - (out[-1][1] - out[-2][1]) * (p[0] - out[-2][0])) <= 0:
                out.pop()
            out.append(p)
        return out[:-1]
    return half(pts) + half(pts[::-1])


def trimmed(poly: list[UV], within: float) -> list[UV]:
    """A convex polygon less each corner standing under within off the line between its neighbours, smallest first:
    the line is left a hair under the decal's edge there, never cut past it."""
    poly = list(poly)
    while len(poly) > 3:
        heights = [_height(poly[k - 1], poly[k], poly[(k + 1) % len(poly)]) for k in range(len(poly))]
        k = min(range(len(poly)), key=heights.__getitem__)
        if heights[k] >= within:
            break
        del poly[k]
    return poly


def _height(a: UV, p: UV, b: UV) -> float:
    run = math.hypot(b[0] - a[0], b[1] - a[1])
    if run < 1e-12:
        return 0.0
    return abs((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])) / run


def shown_outline(sts: list[UV], alpha: np.ndarray) -> list[UV]:
    """The part of a face's uv polygon the game draws: the hull of its shown texels, within the polygon."""
    h, w = alpha.shape
    x0 = max(int(min(s for s, _ in sts) * w) - 1, 0)
    x1 = min(int(max(s for s, _ in sts) * w) + 2, w)
    y0 = max(int(min(t for _, t in sts) * h) - 1, 0)
    y1 = min(int(max(t for _, t in sts) * h) + 2, h)
    shown = alpha[y0:y1, x0:x1] >= SHOWN
    points: list[UV] = []
    for row in np.nonzero(shown.any(axis=1))[0]:
        cols = np.nonzero(shown[row])[0]
        for col in (cols[0], cols[-1] + 1):
            points += [((x0 + col) / w, (y0 + row) / h), ((x0 + col) / w, (y0 + row + 1) / h)]
    outline = trimmed(hull(points), TRIM / w)
    turn = 1.0 if signed_area(sts) > 0 else -1.0
    for a, b in zip(sts, sts[1:] + sts[:1]):
        outline = clip(outline, a, b, turn) if len(outline) >= 3 else []
    return outline


def uv_to_world(corners: list[Vector], sts: list[UV]) -> Callable[[UV], Vector] | None:
    """The affine map from a flat face's uv to its points, from its best-spread three corners."""
    def spread(i: int) -> float:
        (s0, t0), (s1, t1), (s2, t2) = (sts[(i + k) % len(sts)] for k in range(3))
        return abs((s1 - s0) * (t2 - t0) - (s2 - s0) * (t1 - t0))
    i = max(range(len(sts)), key=spread)
    if spread(i) < 1e-12:
        return None
    (s0, t0), (s1, t1), (s2, t2) = (sts[(i + k) % len(sts)] for k in range(3))
    p0, p1, p2 = (corners[(i + k) % len(corners)] for k in range(3))
    det = (s1 - s0) * (t2 - t0) - (s2 - s0) * (t1 - t0)

    def to_world(st: UV) -> Vector:
        ds, dt = st[0] - s0, st[1] - t0
        a = (ds * (t2 - t0) - (s2 - s0) * dt) / det
        b = ((s1 - s0) * dt - ds * (t1 - t0)) / det
        return p0 + (p1 - p0) * a + (p2 - p0) * b
    return to_world


def covers(objects, masks: AlphaMasks, line_faces: set) -> list[Patch]:
    """What the game draws of every decal face that is no line's, as outlines in world space."""
    out = []
    for ob in objects:
        names = [m.name.split(".")[0] if m else "" for m in ob.data.materials]
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        uv = bm.loops.layers.uv.active
        mw = ob.matrix_world
        for f in bm.faces:
            if (ob.name, f.index) in line_faces or f.material_index >= len(names):
                continue
            alpha = masks.of(names[f.material_index])
            if alpha is None:
                continue
            corners = [mw @ v.co for v in f.verts]
            sts = [tuple(loop[uv].uv) for loop in f.loops]
            to_world = uv_to_world(corners, sts)
            outline = shown_outline(sts, alpha) if to_world is not None else []
            if len(outline) < 3:
                continue
            nrm = (mw.to_3x3() @ f.normal).normalized()
            out.append(Patch(tuple(to_world(st) for st in outline), nrm))
        bm.free()
    return out


def grown(poly: list[UV], by: float) -> list[UV]:
    """A convex polygon with each side moved out by by."""
    turn = 1.0 if signed_area(poly) > 0 else -1.0
    outs = []
    for a, b in zip(poly, poly[1:] + poly[:1]):
        run = math.hypot(b[0] - a[0], b[1] - a[1])
        outs.append((turn * (b[1] - a[1]) / run, -turn * (b[0] - a[0]) / run) if run > 1e-12 else None)
    out = []
    for k, p in enumerate(poly):
        n1, n2 = outs[k - 1], outs[k]
        if n1 is None or n2 is None:
            continue
        scale = by / (1.0 + n1[0] * n2[0] + n1[1] * n2[1])
        out.append((p[0] + (n1[0] + n2[0]) * scale, p[1] + (n1[1] + n2[1]) * scale))
    return out


def near_line(cover: Patch, line: Line) -> Patch:
    """The cover less what lies beyond REACH outside the line face: only its sides crossing the face cut it."""
    plane = Plane2D.of(list(cover.points), cover.nrm)
    outline = plane.flat(list(cover.points))
    around = grown(plane.flat(line.corners()), REACH)
    turn = 1.0 if signed_area(around) > 0 else -1.0
    for a, b in zip(around, around[1:] + around[:1]):
        outline = clip(outline, a, b, turn) if len(outline) >= 3 else []
    points = [plane.origin + plane.x * x + plane.y * y for x, y in outline]
    return Patch(tuple(points), cover.nrm)


def cut_out(bm: bmesh.types.BMesh, line: Line, cover: Patch, pieces: list) -> list:
    """Cut pieces (faces of line's mesh) along each side of cover, each side only through what still lies inside the
    sides before it, and delete what lies under it; returns the rest."""
    local, rot = line.world.inverted(), line.world.to_3x3().transposed()
    scale = line.world.median_scale
    snap_to_sides(line, cover, pieces)
    corners = list(cover.points)
    plane = Plane2D.of(corners, cover.nrm)
    turn = 1.0 if signed_area(plane.flat(corners)) > 0 else -1.0
    inside, rest = list(pieces), []
    for a, b in zip(corners, corners[1:] + corners[:1]):
        if (b - a).length < 1e-6:
            continue
        out = (rot @ ((b - a).cross(cover.nrm) * turn)).normalized()
        run = (rot @ (b - a)).normalized()
        co = local @ a
        split = [f for f in inside if splits(f, co, out, thin_for(f, line.uv, run, False) / scale)]
        if split:
            edges = unique(e for f in split for e in f.edges)
            verts = unique(v for f in split for v in f.verts)
            made = bmesh.ops.bisect_plane(bm, geom=split + edges + verts, dist=ON_CUT / scale, plane_co=co,
                                          plane_no=out)
            inside = [f for f in inside if f not in split and f.is_valid]
            inside += [g for g in made["geom"] if isinstance(g, bmesh.types.BMFace)]
        beyond = [f for f in inside if (f.calc_center_median() - co).dot(out) > 0]
        rest += beyond
        inside = [f for f in inside if f not in beyond]
    bmesh.ops.delete(bm, geom=inside, context='FACES')
    rest = [f for f in rest if f.is_valid]
    bmesh.ops.remove_doubles(bm, verts=unique(v for f in rest for v in f.verts), dist=SAME_POINT / scale)
    return [f for f in rest if f.is_valid]


def lies_on(cover: Patch, line: Line) -> float:
    """The area of line lying under cover: parallel, within ON_TOP, overlapping in the cover's plane."""
    if cover.nrm.dot(line.normal()) < FLAT:
        return 0.0
    theirs = line.corners()
    if max(abs(cover.nrm.dot(p - cover.points[0])) for p in theirs) > ON_TOP:
        return 0.0
    plane = Plane2D.of(list(cover.points), cover.nrm)
    mine = plane.flat(list(cover.points))
    turn = 1.0 if signed_area(mine) > 0 else -1.0
    poly = plane.flat(theirs)
    for a, b in zip(mine, mine[1:] + mine[:1]):
        poly = clip(poly, a, b, turn) if len(poly) >= 3 else []
    return abs(signed_area(poly)) if len(poly) >= 3 else 0.0


def cut_under_covers(objects) -> dict[str, int]:
    """Every line face cut away under each decal laid over it."""
    meshes = {}
    for ob in objects:
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        meshes[ob] = bm
    lines = [line for ob, bm in meshes.items() for line in lines_of(ob, bm)]
    masks = AlphaMasks()
    patches = covers(objects, masks, {(line.ob.name, line.face.index) for line in lines})
    grid = grid_of(lines)
    over: dict[int, list[Patch]] = defaultdict(list)
    used = set()
    for k, patch in enumerate(patches):
        near = set().union(*(grid.get(c, set()) for c in _cells(patch.points)))
        for i in sorted(near):
            if lies_on(patch, lines[i]) > SMALLEST:
                over[i].append(near_line(patch, lines[i]))
                used.add(k)
    for i, found in over.items():
        pieces = [lines[i].face]
        for patch in found:
            pieces = cut_out(meshes[lines[i].ob], lines[i], patch, pieces)
    left = clear_left_under([patches[k] for k in sorted(used)], meshes)
    for ob, bm in meshes.items():
        bm.to_mesh(ob.data)
        bm.free()
    return {"covers": len(used), "line faces cut": len(over), "left under": left}


def under(cover: Patch, line: Line) -> bool:
    """Whether the middle of a line face lies under cover."""
    if lies_on(cover, line) <= SMALLEST:
        return False
    plane = Plane2D.of(list(cover.points), cover.nrm)
    mine = plane.flat(list(cover.points))
    turn = 1.0 if signed_area(mine) > 0 else -1.0
    corners = line.corners()
    x, y = plane.flat([sum(corners, Vector()) / len(corners)])[0]
    return all(turn * ((b[0] - a[0]) * (y - a[1]) - (b[1] - a[1]) * (x - a[0])) > 0
               for a, b in zip(mine, mine[1:] + mine[:1]))


def clear_left_under(found: list[Patch], meshes) -> int:
    """Delete line faces whose middle still lies under a cover after the cuts: where a line's edge lies on a cover's
    side, a cut's snap can leave a piece under it (h87: a 4 mm wedge of the thin line under the prow's middle #36)."""
    lines = [line for ob, bm in meshes.items() for line in lines_of(ob, bm)]
    grid = grid_of(lines)
    dead = defaultdict(list)
    for patch in found:
        near = set().union(*(grid.get(c, set()) for c in _cells(patch.points)))
        for i in sorted(near):
            if lines[i].face not in dead[lines[i].ob] and under(patch, lines[i]):
                dead[lines[i].ob].append(lines[i].face)
    for ob, faces in dead.items():
        bmesh.ops.delete(meshes[ob], geom=faces, context='FACES')
    return sum(len(faces) for faces in dead.values())


def _cells(points) -> list[tuple[int, int, int]]:
    """The grid cells (joins.grid_of) a box round points touches."""
    lo = [int(min(p[i] for p in points) // CELL) for i in range(3)]
    hi = [int(max(p[i] for p in points) // CELL) for i in range(3)]
    spans = [range(a, b + 1) for a, b in zip(lo, hi)]
    return [(x, y, z) for x in spans[0] for y in spans[1] for z in spans[2]]
