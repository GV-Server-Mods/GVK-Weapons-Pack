"""Smooth shading as Keen lays it: soft folds roll, wide flat faces stay flat."""
import math
from collections.abc import Sequence
from dataclasses import dataclass, field
from functools import partial

import bpy
from mathutils import Vector

from common import HARD, ROUND, SOFT

WIDE_AREA, WIDE = 0.010, 0.040      # square metres, metres: a face this large must shade flat
TILT = math.radians(3.5)            # the most its corners may lean
SPARE = math.radians(0.1)
BLUR, ROUNDS = 0.25, 40             # metres: how far a soft fold's light spreads along the surface; how often it is evened out


def shade(ob: bpy.types.Object, smooth_deg: float) -> bool:
    """Smooth by angle, normals weighted to the big faces, and a crease wherever a fold would still smear a wide face; returns whether it holds folds for settle()."""
    mesh = ob.data
    mesh.polygons.foreach_set("use_smooth", [True] * len(mesh.polygons))
    mesh.set_sharp_from_angle(angle=math.radians(smooth_deg))
    rounded = _round_off(mesh)
    modifier = ob.modifiers.new("WeightedNormal", 'WEIGHTED_NORMAL')
    modifier.keep_sharp = True
    folds = _folds(mesh)
    for _ in range(8):
        smeared = [i for face in _leaning(ob, folds) if not any(rounded.get(i) == SOFT for near in _level(face, folds) for i, _, _ in folds[near])      # those wait for settle()
                   for near in _level(face, folds) for i, _, turn in folds[near]
                   if turn > TILT / 2 and rounded.get(i) != SOFT and (i not in rounded or _touches(mesh, i, face))]
        if not smeared:
            return SOFT in rounded.values()
        for i in smeared:
            mesh.edges[i].use_edge_sharp = True
    raise ValueError(f"{ob.name}: wide faces still shade uneven")


@dataclass
class Fan:
    """The corners round a vertex that share one normal."""
    corners: list[int]
    even: Vector                        # the middle of its faces' own
    normal: Vector
    near: list[tuple["Fan", float]] = field(default_factory=list)       # the fans a face away, the closer the more they count


def settle(ob: bpy.types.Object) -> None:
    """Along SOFT folds, spread the light over the faces either side, a narrow one with its neighbours, as far as the wide faces may lean."""
    mesh = ob.data
    marks = mesh.attributes[ROUND]
    spread = {vert for edge, mark in zip(mesh.edges, marks.data) if mark.value == SOFT for vert in edge.vertices}
    mesh.attributes.remove(marks)
    limits = _limits(mesh, _folds(mesh))
    fans = _fans(mesh, spread, limits)
    bounds = [(fans[i], mesh.polygons[face].normal, limit) for face, limit in limits.items() for i in mesh.polygons[face].loop_indices if i in fans]
    apart = {id(fan): fan for fan in fans.values()}.values()
    for _ in range(ROUNDS):
        for fan in apart:
            pull = sum((other.normal * weight for other, weight in fan.near), fan.even / BLUR ** 2)
            fan.normal = pull.normalized()
        _hold(bounds)
    if any(fan.normal.angle(flat) > limit + SPARE for fan, flat, limit in bounds):
        raise ValueError(f"{ob.name}: its soft folds cannot share a normal")
    mesh.normals_split_custom_set([fans[i].normal if i in fans else corner.vector for i, corner in enumerate(mesh.corner_normals)])


def _fans(mesh: bpy.types.Mesh, spread: set[int], limits: dict[int, float]) -> dict[int, Fan]:
    """By corner, the fans at these vertices that touch a wide face."""
    groups: dict[tuple[int, tuple[float, ...]], list[int]] = {}
    face_of = {i: polygon for polygon in mesh.polygons for i in polygon.loop_indices}
    for i, loop in enumerate(mesh.loops):
        groups.setdefault((loop.vertex_index, mesh.corner_normals[i].vector.to_tuple(4)), []).append(i)
    fans: dict[int, Fan] = {}
    for (vert, _), corners in groups.items():
        if vert in spread and any(face_of[i].index in limits for i in corners):
            even = _even([face_of[i].normal for i in corners])
            fans |= dict.fromkeys(corners, Fan(corners, even, even))
    for polygon in mesh.polygons:
        ring = list(polygon.loop_indices)
        for a, b in zip(ring, ring[1:] + ring[:1]):
            if a in fans and b in fans:
                weight = 1 / (mesh.vertices[mesh.loops[a].vertex_index].co - mesh.vertices[mesh.loops[b].vertex_index].co).length_squared
                fans[a].near.append((fans[b], weight))
                fans[b].near.append((fans[a], weight))
    return fans


def _hold(bounds: Sequence[tuple[Fan, Vector, float]]) -> None:
    """Turn back every normal that leans too far from one of its wide faces, until none does or they cannot agree."""
    for _ in range(100):
        held = True
        for fan, flat, limit in bounds:
            lean = fan.normal.angle(flat, 0.0)
            if lean > limit:
                fan.normal, held = fan.normal.slerp(flat, 1 - (limit - SPARE / 10) / lean), False
        if held:
            return


def _even(flats: Sequence[Vector]) -> Vector:
    """The middle of some faces' normals, each direction counted once however large or many its faces."""
    planes: list[Vector] = []
    for flat in flats:
        if all(flat.angle(plane, 0.0) > TILT / 2 for plane in planes):
            planes.append(flat)
    return sum(planes, Vector()).normalized()


def _limits(mesh: bpy.types.Mesh, folds: list[list[tuple[int, int, float]]]) -> dict[int, float]:
    """How far each wide face may lean."""
    limits = {}
    for polygon in filter(partial(_wide, mesh), mesh.polygons):
        soft = [turn for edge, _, turn in folds[polygon.index] if turn > TILT / 2 and not mesh.edges[edge].use_edge_sharp]
        limits[polygon.index] = max(TILT, _roll(soft)) - SPARE
    return limits


def _roll(soft: Sequence[float]) -> float:
    """The lean that belongs to a curve with these folds."""
    return max(soft, default=0.0) * 0.7 + math.radians(1.5)


def _wide(mesh: bpy.types.Mesh, polygon: bpy.types.MeshPolygon) -> bool:
    longest = max((mesh.vertices[a].co - mesh.vertices[b].co).length for a, b in polygon.edge_keys)
    return polygon.area > max(WIDE_AREA, WIDE * longest)


def _touches(mesh: bpy.types.Mesh, edge: int, face: int) -> bool:
    return not set(mesh.edges[edge].vertices).isdisjoint(mesh.polygons[face].vertices)


def _round_off(mesh: bpy.types.Mesh) -> dict[int, int]:
    """A round bar shades round, though eight sides turn further from one to the next than the angle allows; returns those edges and their marks."""
    marks = mesh.attributes.get(ROUND)
    if marks is None:
        return {}
    rounded = {i: mark.value for i, mark in enumerate(marks.data) if mark.value}
    for i, mark in rounded.items():
        mesh.edges[i].use_edge_sharp = mark == HARD
    if SOFT not in rounded.values():
        mesh.attributes.remove(marks)
    return rounded


def _folds(mesh: bpy.types.Mesh) -> list[list[tuple[int, int, float]]]:
    """For each face its edges with one other face: the edge, that face and the angle between them."""
    sides: dict[int, list[int]] = {}
    for polygon in mesh.polygons:
        for corner in polygon.loop_indices:
            sides.setdefault(mesh.loops[corner].edge_index, []).append(polygon.index)
    folds: list[list[tuple[int, int, float]]] = [[] for _ in mesh.polygons]
    for edge, faces in sides.items():
        if len(faces) != 2:
            continue
        a, b = faces
        turn = mesh.polygons[a].normal.angle(mesh.polygons[b].normal, 0.0)
        folds[a].append((edge, b, turn))
        folds[b].append((edge, a, turn))
    return folds


def _level(face: int, folds: list[list[tuple[int, int, float]]]) -> list[int]:
    """The face and all that carry on level from it."""
    patch = [face]
    for one in patch:                   # grows while it runs
        patch += [other for _, other, turn in folds[one] if turn <= TILT / 2 and other not in patch]
    return patch


def _leaning(ob: bpy.types.Object, folds: list[list[tuple[int, int, float]]]) -> list[int]:
    """The wide faces whose shading leans, leaving out the steps of an even curve."""
    graph = bpy.context.evaluated_depsgraph_get()
    shaded = ob.evaluated_get(graph)
    mesh, edges = shaded.to_mesh(), ob.data.edges
    found = []
    for polygon in ob.data.polygons:
        if not _wide(mesh, polygon):
            continue
        lean = max(mesh.corner_normals[i].vector.angle(polygon.normal, 0.0) for i in polygon.loop_indices)
        soft = [turn for edge, _, turn in folds[polygon.index] if turn > TILT / 2 and not edges[edge].use_edge_sharp]
        rolls = len(soft) > 1 and lean <= _roll(soft)
        if lean > TILT and not rolls:
            found.append(polygon.index)
    shaded.to_mesh_clear()
    return found
