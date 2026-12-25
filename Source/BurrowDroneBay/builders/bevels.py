"""Which edges get a bevel: the sharp ones that have room for it."""
import math
from collections.abc import Container, Sequence

import bmesh

from common import TURNED

WEIGHT = "bevel_weight_edge"
SHARP = math.radians(40)            # edges sharper than this get a bevel
SPECK = 0.0010                      # metres: a cut through a rounded corner leaves edges shorter than this
LEVEL = math.radians(0.05)
STRAIGHT = math.radians(150)        # past this the next edge just carries on the line, and the bevel ends there
ROOM = 1.05                         # an edge must be this much longer than what the bevels at its two ends take off it


def drop_specks(bm: bmesh.types.BMesh) -> None:
    """Close the edges too short to see; they squeeze bevels and spoil the exported normals."""
    bmesh.ops.dissolve_degenerate(bm, edges=bm.edges[:], dist=SPECK)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    bmesh.ops.delete(bm, geom=[e for e in bm.edges if not e.link_faces], context='EDGES')
    bm.normal_update()


def mark(bm: bmesh.types.BMesh, width: float) -> None:
    """Weigh the edges that get a bevel: the sharp ones off turned parts, where the faces have room for it."""
    bmesh.ops.dissolve_limit(bm, angle_limit=LEVEL, verts=bm.verts[:], edges=bm.edges[:], delimit={'MATERIAL'})      # what a cut leaves across level faces
    drop_specks(bm)
    turned = bm.faces.layers.int.get(TURNED)
    weight = bm.edges.layers.float.new(WEIGHT)
    for edge in bm.edges:
        sharp = len(edge.link_faces) == 2 and edge.calc_face_angle(0.0) > SHARP
        sunk = not edge.is_convex and len({f.material_index for f in edge.link_faces}) > 1          # a wall simply ends on a floor of another material
        edge[weight] = float(sharp and not sunk and not (turned and any(f[turned] for f in edge.link_faces)))
    for edge in _ledges(bm, weight, width):
        edge[weight] = 0.0
    tight = _short(bm, weight, width)
    while tight:
        for edge in tight:
            edge[weight] = 0.0
        tight = _short(bm, weight, width)


def dress(bm: bmesh.types.BMesh, new: int, ranks: Sequence[int]) -> None:
    """Give each new facet its material: along an edge the higher ranked of the two sides', at a corner that of the facets it joins."""
    todo = {f: None for f in bm.faces if f.material_index == new}
    for face in todo:
        sides = _sides(face, todo)
        if sides:
            face.material_index = min((f.material_index for f in sides), key=lambda i: ranks[i])
    corners = [f for f in todo if f.material_index == new]
    while corners:
        found = {f: [n for n in _around(f) if n != new] for f in corners}
        ready = [f for f in corners if found[f]]
        if not ready:
            raise ValueError(f"{len(corners)} bevel facets touch nothing with a material")
        for face in ready:
            face.material_index = min(found[face], key=lambda i: ranks[i])
        corners = [f for f in corners if not found[f]]


def _around(face: bmesh.types.BMFace) -> list[int]:
    return [f.material_index for e in face.edges for f in e.link_faces if f is not face]


def _sides(face: bmesh.types.BMFace, new: Container[bmesh.types.BMFace]) -> list[bmesh.types.BMFace]:
    """The two older faces a facet along an edge lies between: opposite each other, their normals evening out to its own."""
    if len(face.edges) != 4:
        return []
    beyond = [next((f for f in loop.edge.link_faces if f not in new), None) for loop in face.loops]
    pairs = [[a, b] for a, b in (beyond[0::2], beyond[1::2]) if a and b]
    return max(pairs, key=lambda pair: (pair[0].normal + pair[1].normal).dot(face.normal), default=[])


def _ledges(bm: bmesh.types.BMesh, weight: bmesh.types.BMLayerItem, width: float) -> list[bmesh.types.BMEdge]:
    """The edges along strips too narrow for their bevels: the inner corner loses its bevel before the outer edge does."""
    found: dict[bmesh.types.BMEdge, None] = {}
    for face in bm.faces:
        for loop in face.loops:
            edge = loop.edge
            if not edge[weight] or edge in found:
                continue
            across = [other.edge for other in face.loops if other.edge not in found and _faces_across(loop, other, width * (2 if other.edge[weight] else 1))]
            for other in across:
                pair = [e for e in (edge, other) if e[weight]]
                found[min(pair, key=lambda e: (e.is_convex, e.calc_length()))] = None
    return list(found)


def _faces_across(loop: bmesh.types.BMLoop, other: bmesh.types.BMLoop, room: float) -> bool:
    """Whether another edge of the face runs back along this one closer than the room both need."""
    if set(loop.edge.verts) & set(other.edge.verts):
        return False
    a, b = loop.vert.co, loop.link_loop_next.vert.co
    c, d = other.vert.co, other.link_loop_next.vert.co
    ahead = (b - a).normalized()
    if ahead.dot((d - c).normalized()) > -0.9:
        return False
    inward = loop.face.normal.cross(ahead)
    low, high = max(0.0, (d - a).dot(ahead)), min((b - a).length, (c - a).dot(ahead))
    if high - low < room:
        return False
    gaps = [(d + (c - d) * ((s - (d - a).dot(ahead)) / (c - d).dot(ahead)) - a).dot(inward) for s in (low, high)]
    return min(gaps) > -1e-5 and min(gaps) < room * ROOM


def _short(bm: bmesh.types.BMesh, weight: bmesh.types.BMLayerItem, width: float) -> list[bmesh.types.BMEdge]:
    """At every edge too short for the bevels either side of it, the shorter of those."""
    found: dict[bmesh.types.BMEdge, None] = {}
    for loop in (l for f in bm.faces for l in f.loops):
        before, after = loop.link_loop_prev, loop.link_loop_next
        ends = ((before.edge, loop.calc_angle()), (after.edge, after.calc_angle()))
        taken = [_retreat(width, angle, bool(loop.edge[weight])) if edge[weight] else 0.0 for edge, angle in ends]
        if sum(taken) * ROOM > loop.edge.calc_length():
            found[min((edge for (edge, _), t in zip(ends, taken) if t), key=lambda e: e.calc_length())] = None
    return list(found)


def _retreat(width: float, angle: float, both: bool) -> float:
    """How far a bevel on one edge moves the corner along the next edge."""
    if both:
        return max(0.0, width * math.cos(angle / 2) / max(math.sin(angle / 2), 1e-6))
    return 0.0 if angle > STRAIGHT else width / max(math.sin(angle), 1e-6)
