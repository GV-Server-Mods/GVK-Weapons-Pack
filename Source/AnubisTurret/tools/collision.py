"""Collision for the Anubis (se-dev-blender modeling-rules.md, "Collision"; ThorTurret/tools/collision.py's method).

Turret subparts get no physics, so every shape sits on the base scene, each object at the origin with its points in
block space, with box UVs, as a Convex Hull. The footplate's three are plain shapes on its floor, measured off its
outline, not following its folds and rounds (the owner, 2026-12-20: "keep the collisions simple"). The head turns, so
its shapes are the same at every azimuth:
- Collision_Prow: a box tapering from the prow's tip to the pad, its top rising with the prow to the vent ramp's crest
- Collision_Pad: an eight-sided slab, the pad's chamfered outline at the floor, up to the deck (DECK)
- Collision_Tail: a box tapering from the pad to the tail's end, its top falling with the tail lip
- Collision_Cone: a hull of SIDES rings about the turning axis through the profile of the bull gear, the cone, its
  rings and clamps and the turning plate
- Collision_Head: a prism of SIDES sides about the turning axis, r HEAD_R (just over the cowls' sides, as the Thor's
  gunhouse prism), from the turning plate to the cowls' top
The capacitor boxes, radome and barrel reach past HEAD_R and get none: a shape there would stand where they sit at
rest whenever the turret turns. WeaponCore's line-of-sight rays start at the scope, past the barrel's tip, which
check() keeps clear of every shape over the elevation range at every azimuth.
"""
import math
from collections.abc import Sequence
from dataclasses import dataclass

import bmesh
import bpy
from mathutils import Matrix, Vector

AXIS = Vector((0.0, 2.5))           # the turning axis in block space (x, y)
FLOOR, DECK = -2.50, -2.04
PROW = ((-3.54, 1.00, -2.10), (0.40, 1.96, -1.49))     # (y, half width at the floor, top) at each end
TAIL = ((4.60, 1.96, -1.88), (5.97, 1.42, -2.25))
PAD = ((0.40, 1.96), (1.70, 2.66), (3.30, 2.66), (4.60, 1.96))   # (y, half width at the floor) round the outline
HEAD_R = 1.30                       # the cowls' sides are 1.25 to 1.35 from the axis
HEAD_Z = (-0.63, 0.98)              # the turning plate's top to the cowls' top
SIDES = 24
WELD = 0.03                         # hull points this close merge, so a round outline keeps few points
ROUND = ("Base_BullGear", "Az_ConeRing", "Az_ConeUndercut", "Az_ConeFootClamps", "Az_Cone", "Az_ConeTopClamps",
         "Az_TurningPlate")


@dataclass
class Shape:
    name: str
    bm: bmesh.types.BMesh


def part_points(objects: list[bpy.types.Object]) -> dict[str, list[Vector]]:
    """Each named part's evaluated vertices in block space (read before the split moves the turning parts)."""
    dg = bpy.context.evaluated_depsgraph_get()
    points = {}
    for ob in objects:
        if ob.name not in ROUND:
            continue
        ev = ob.evaluated_get(dg)
        me = ev.to_mesh()
        points[ob.name] = [ob.matrix_world @ v.co for v in me.vertices]
        ev.to_mesh_clear()
    return points


def hull(points: list[Vector]) -> bmesh.types.BMesh:
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in points]
    bmesh.ops.convex_hull(bm, input=vs)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=WELD)
    again = [v.co.copy() for v in bm.verts]
    bm.clear()
    vs = [bm.verts.new(p) for p in again]
    bmesh.ops.convex_hull(bm, input=vs)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(0.5), verts=bm.verts[:], edges=bm.edges[:])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return bm


def ring(r: float, z: float) -> list[Vector]:
    return [Vector((AXIS.x + r * math.cos(2 * math.pi * (i + 0.5) / SIDES),
                    AXIS.y + r * math.sin(2 * math.pi * (i + 0.5) / SIDES), z)) for i in range(SIDES)]


def profile(points: list[Vector]) -> list[tuple[float, float]]:
    """The outer side of the parts' (radius, height) outline: its convex hull, away from the axis."""
    rz = sorted({(round((p.xy - AXIS).length, 3), round(p.z, 3)) for p in points}, key=lambda q: (q[1], q[0]))
    lo, hi = rz[0][1], rz[-1][1]
    pts = rz + [(0.0, lo), (0.0, hi)]
    pts = sorted(set(pts))

    def cross(o: tuple[float, float], a: tuple[float, float], b: tuple[float, float]) -> float:
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    chain: list[tuple[float, float]] = []
    for p in pts + pts[-2::-1]:         # Andrew's monotone chain: lower then upper
        while len(chain) >= 2 and cross(chain[-2], chain[-1], p) <= 0:
            chain.pop()
        chain.append(p)
    return [p for p in chain if p[0] > 0.0]


def slab(outline: Sequence[tuple[float, float]], tops: Sequence[float]) -> list[Vector]:
    """Points of a shape symmetric about x 0: each (y, half width) of the outline from the floor to its top."""
    points = []
    for (y, half), top in zip(outline, tops):
        for z in (FLOOR, top):
            points += [Vector((-half, y, z)), Vector((half, y, z))]
    return points


def wedge(ends: tuple[tuple[float, float, float], ...]) -> list[Vector]:
    return slab([(y, half) for y, half, _ in ends], [top for _, _, top in ends])


def shapes(points: dict[str, list[Vector]]) -> list[Shape]:
    round_pts = [p for name in ROUND for p in points[name]]
    cone = [p for r, z in profile(round_pts) for p in ring(r, z)]
    head = ring(HEAD_R, HEAD_Z[0]) + ring(HEAD_R, HEAD_Z[1])
    return [
        Shape("Collision_Prow", hull(wedge(PROW))),
        Shape("Collision_Pad", hull(slab(PAD, [DECK] * len(PAD)))),
        Shape("Collision_Tail", hull(wedge(TAIL))),
        Shape("Collision_Cone", hull(cone)),
        Shape("Collision_Head", hull(head)),
    ]


def box_uv(bm: bmesh.types.BMesh, per_m: float = 0.4, origin: float = 0.37) -> None:
    uv = bm.loops.layers.uv.get("UVMap") or bm.loops.layers.uv.new("UVMap")
    bm.normal_update()
    for f in bm.faces:
        ax = max(range(3), key=lambda i: abs(f.normal[i]))
        a, b = [(1, 2), (0, 2), (0, 1)][ax]
        for lp in f.loops:
            lp[uv].uv = (lp.vert.co[a] * per_m + origin, lp.vert.co[b] * per_m + origin)


def inside(p: Vector, me: bpy.types.Mesh) -> bool:
    """p inside a convex mesh at the origin."""
    return all((p - me.vertices[f.vertices[0]].co).dot(f.normal) <= 0 for f in me.polygons)


@dataclass
class Report:
    shapes: list[tuple[str, int, int]]      # name, vertices, faces
    scope_hits: list[tuple[int, int, str]]  # elevation, azimuth, shape
    scope_gap: float                        # the scope's least distance outside every shape's bounds
    out_of_box: list[str]


def check(objects: list[bpy.types.Object], scope: Vector, el_pivot: Vector, elevation: tuple[int, int],
          half: Vector) -> Report:
    """The scope over the elevation range at every 5 degrees of azimuth, inside any shape; and the block's box."""
    hits = []
    gap = 1e9
    axis3 = Vector((AXIS.x, AXIS.y, 0.0))
    bounds = [([min(v.co[i] for v in ob.data.vertices) for i in range(3)],
               [max(v.co[i] for v in ob.data.vertices) for i in range(3)]) for ob in objects]
    for e in range(elevation[0], elevation[1] + 1):     # positive elevation raises the barrel, which points -Y
        pe = el_pivot + Matrix.Rotation(-math.radians(e), 3, 'X') @ (scope - el_pivot)
        for a in range(0, 360, 5):
            p = axis3 + Matrix.Rotation(math.radians(a), 3, 'Z') @ (pe - axis3)
            for ob, (lo, hi) in zip(objects, bounds):
                if inside(p, ob.data):
                    hits.append((e, a, ob.name))
                gap = min(gap, max(max(lo[i] - p[i], p[i] - hi[i]) for i in range(3)))
    out = [ob.name for ob in objects if any(abs(v.co[i]) > half[i] + 1e-6 for v in ob.data.vertices for i in range(3))]
    return Report([(ob.name, len(ob.data.vertices), len(ob.data.polygons)) for ob in objects], hits[:10], gap, out)
