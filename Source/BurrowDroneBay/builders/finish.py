"""Turn a part into a finished object: vanilla materials, bevels, texture scale and shading."""
import math
from collections.abc import Callable, Sequence

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

from bevels import WEIGHT, dress, drop_specks, mark
from common import BLACK, BLENDED, GLASS, GUN, HULL, LIGHT, PAINT, PLASTIC, STEEL, TURNED, UNDER, YELLOW, Part, apply_modifiers, light_uv
from shading import settle, shade

UV_PER_M = 0.40                     # Keen's scale for the painted metals
YELLOW_PER_M = 0.724                # and for its yellow
LEVEL = math.cos(math.radians(35))  # a face leaning further than this is mapped along its slope
DRAPE_STEP = 0.020                  # metres between the slopes read along a curved skin
SMOOTH_DEG = 35.0
GLASS_PATCH = Vector((0.50, 0.74))
OVER_EDGES = (PAINT, YELLOW, PLASTIC, BLACK, GUN, STEEL, HULL, UNDER)         # where two materials meet at an edge, the first of these runs on over its bevel


def box_uv(bm: bmesh.types.BMesh, materials: Sequence[str], shift: float = 0.13) -> None:
    """Map every face along its main axis at Keen's scale for its material; the shift picks another patch of the texture."""
    layer = bm.loops.layers.uv.verify()
    for face in bm.faces:
        across, up = _directions(face.normal)
        scale = YELLOW_PER_M if materials[face.material_index] == YELLOW else UV_PER_M
        for loop in face.loops:
            loop[layer].uv = (loop.vert.co.dot(across) * scale + shift, loop.vert.co.dot(up) * scale + shift)
    blended = bm.faces.layers.int.get(BLENDED)
    if blended:
        _drape(bm, [f for f in bm.faces if f[blended]], shift)


def _drape(bm: bmesh.types.BMesh, faces: Sequence[bmesh.types.BMFace], shift: float) -> None:
    """Map a curved skin from above as one piece, let out along the drone where it falls steeply, so it neither breaks nor stretches."""
    layer = bm.loops.layers.uv.verify()
    index = {v: k for k, v in enumerate({v: None for f in faces for v in f.verts})}
    tree = BVHTree.FromPolygons([v.co for v in index], [[index[v] for v in f.verts] for f in faces])
    let_out = {v: _let_out(tree, v.co) for v in index}
    for face in faces:
        for loop in face.loops:
            x, y, _ = loop.vert.co
            loop[layer].uv = (x * UV_PER_M + shift, (y + let_out[loop.vert]) * UV_PER_M + shift)


def _let_out(tree: BVHTree, place: Vector) -> float:
    """How much longer the skin is, from its rear edge to a place on it, than a picture from above may be stretched over it."""
    total, y = 0.0, place.y - DRAPE_STEP / 2
    while True:
        _, normal, _, _ = tree.ray_cast(Vector((place.x, y, 5)), Vector((0, 0, -1)))
        if normal is None:
            return total
        total += DRAPE_STEP * max(0.0, math.hypot(1, normal.y / normal.z) - 1 / LEVEL)
        y -= DRAPE_STEP


def _directions(normal: Vector) -> tuple[Vector, Vector]:
    """The two world axes nearest to a face; on a steep one laid along its slope, so nothing stretches."""
    axis = max(range(3), key=lambda i: abs(normal[i]))
    a, b = [i for i in range(3) if i != axis]
    units = Matrix.Identity(3)
    if abs(normal[axis]) > LEVEL:
        return units[a], units[b]
    flat, steep = (a, b) if abs(normal[a]) < abs(normal[b]) else (b, a)
    along = (units[flat] - normal * normal[flat]).normalized()
    down = normal.cross(along)
    if down[steep] < 0:
        down.negate()
    return (along, down) if flat == a else (down, along)


def bevelled(part: Part, width: float) -> Part:
    """The part with its sharp edges cut off by width, where there is room; takes the part with it."""
    mark(part.bm, width)
    ob = _object(part, "bevelled", bpy.context.scene.collection)
    new = len(part.materials)
    ob.data.materials.append(None)          # the new facets' own slot, until dress() hands out their materials
    modifier = ob.modifiers.new("Bevel", 'BEVEL')
    modifier.width, modifier.segments, modifier.limit_method = width, 1, 'WEIGHT'
    modifier.use_clamp_overlap = False      # it would shrink every bevel to suit the tightest corner; mark() leaves those out
    modifier.material = new
    modifier.loop_slide = False             # sliding along the next edge made some chamfers a third as wide on one side
    apply_modifiers(ob)
    result = Part()
    result.materials = part.materials
    _refuse_folds(ob.data, part.materials)
    result.bm.from_mesh(ob.data)
    result.bm.normal_update()
    dress(result.bm, new, [OVER_EDGES.index(m) if m in OVER_EDGES else len(OVER_EDGES) for m in part.materials])
    drop_specks(result.bm)
    mesh = ob.data
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(mesh)
    return result


def _object(part: Part, name: str, collection: bpy.types.Collection) -> bpy.types.Object:
    mesh = bpy.data.meshes.new(name)
    part.bm.to_mesh(mesh)
    part.bm.free()
    for material in part.materials:
        mesh.materials.append(bpy.data.materials[material])
    ob = bpy.data.objects.new(name, mesh)
    collection.objects.link(ob)
    return ob


def make_object(part: Part, name: str, collection: bpy.types.Collection,
                bevel: float = 0.0, smooth_deg: float = SMOOTH_DEG,
                uv: Callable[[bmesh.types.BMesh, Sequence[str]], None] | None = box_uv) -> bpy.types.Object:
    """Turn a part into an object with vanilla materials, applied bevels and Keen's weighted shading."""
    ob = _object(bevelled(part, bevel) if bevel > 0 else part, name, collection)
    for used in (TURNED, WEIGHT):
        if used in ob.data.attributes:
            ob.data.attributes.remove(ob.data.attributes[used])
    if uv is not None:
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        drop_specks(bm)
        uv(bm, part.materials)
        if GLASS in part.materials:
            _plain_glass(bm, part.materials.index(GLASS))
        if LIGHT in part.materials:
            _lit(bm, part.materials.index(LIGHT))
        bm.to_mesh(ob.data)
        bm.free()
    if BLENDED in ob.data.attributes:
        ob.data.attributes.remove(ob.data.attributes[BLENDED])
    held = shade(ob, smooth_deg)
    apply_modifiers(ob)                 # the export's decal snap skips every object that still has a modifier
    if held:
        settle(ob)
    return ob


def _refuse_folds(mesh: bpy.types.Mesh, materials: list[str]) -> None:
    """Stop at a face whose triangles cover more than it does: bevels have met and folded over each other."""
    covered = [0.0] * len(mesh.polygons)
    mesh.calc_loop_triangles()
    for triangle in mesh.loop_triangles:
        covered[triangle.polygon_index] += triangle.area
    folded = [tuple(round(c, 3) for c in p.center) for p in mesh.polygons if covered[p.index] > p.area * 1.05 + 1e-4]
    if folded:
        raise ValueError(f"part of {', '.join(materials)}: {len(folded)} folded faces, at {folded[:4]}")


def _plain_glass(bm: bmesh.types.BMesh, index: int) -> None:
    """Lay the panes on the sheet's smooth blue corner, lighter towards the front."""
    layer = bm.loops.layers.uv.verify()
    for face in (f for f in bm.faces if f.material_index == index):
        for loop in face.loops:
            loop[layer].uv = GLASS_PATCH + Vector((loop.vert.co.y * 0.30, loop.vert.co.x * 0.20))


def _lit(bm: bmesh.types.BMesh, index: int) -> None:
    """Centre each light on the glow sheet's even white patch."""
    layer = bm.loops.layers.uv.verify()
    for face in (f for f in bm.faces if f.material_index == index):
        middle, level = face.calc_center_bounds(), abs(face.normal.z) > 0.999
        right = Vector((1, 0, 0)) if level else Vector((0, 0, 1)).cross(face.normal).normalized()
        up = Vector((0, 1, 0)) if level else face.normal.cross(right)
        for loop in face.loops:
            off = loop.vert.co - middle
            loop[layer].uv = light_uv(off.dot(right), off.dot(up))
