"""Shared sizes and mesh helpers for the drone bay and its drone.

Metres, Blender axes: +Y is the front (the way the drones leave), Z is up. The game's forward (-Z) is Blender's +Y.
"""
import math
from collections.abc import Sequence

import bmesh
import bpy
from mathutils import Matrix, Vector

MATERIALS_BLEND = r"C:\SE_Assets\Materials\Materials.blend"
TURNED, ROUND, BLENDED = "turned", "round", "blended"
SOFT, HARD = 2, -1                  # marks in that layer
THIN_ROD = 0.035                    # metres

HULL, UNDER, GUN = "PaintedMetal_Darker", "PaintedMetal_VeryDark", "Metal_Dull"
SKIN = HULL                         # the drone's outer skin: plain metal grey that ignores paint, as a flying drone must
YELLOW = "PaintedMetal_Yellow"
GLASS = "ThrusterCones"             # one corner of its sheet fades from navy to blue-grey, like the concept's panes
BLACK, PAINT, MILITARY, RUBBER = "BlackMetal", "PaintedMetal_Colorable", "MetalMilitary", "Rubber"
STEEL = "Chrome"                    # small bright pins and ram rods, where Metal_Dull's wear reads as crumpled foil
PLASTIC = "PlasticWhite"            # the matt off-white of the Anubis radome
LIGHT = "EmissiveAtlas0"           # glows by itself, the game never recolours it, and unlike the light panel's sheet it belongs to no DLC

Point2 = tuple[float, float]
Point3 = tuple[float, float, float]


def light_uv(x: float, y: float) -> Vector:
    """Where a point x, y metres from a light's middle lies: on the even white patch of the glow sheet, however long the light."""
    return Vector((0.490 + x * 0.020, 0.260 + y * 0.010))


def link_materials(names: Sequence[str]) -> None:
    missing = [n for n in dict.fromkeys(names) if bpy.data.materials.get(n) is None]
    with bpy.data.libraries.load(MATERIALS_BLEND, link=True) as (source, target):
        unknown = set(missing) - set(source.materials)
        if unknown:
            raise ValueError(f"no vanilla material named {sorted(unknown)}")
        target.materials = missing


class Part:
    """One mesh under construction: a bmesh whose faces carry vanilla material names."""

    def __init__(self) -> None:
        self.bm = bmesh.new()
        self.turned_layer()             # both made before any face, since a new layer kills the faces held so far
        self.round_layer()
        self.materials: list[str] = []

    def slot(self, material: str) -> int:
        if material not in self.materials:
            self.materials.append(material)
        return self.materials.index(material)

    def _take(self, before: set, material: str) -> list:
        """Give the faces made since before their material."""
        made = [f for f in self.bm.faces if f not in before]
        for face in made:
            face.material_index = self.slot(material)
        return made

    def box(self, lo: Point3, hi: Point3, material: str) -> list:
        before = set(self.bm.faces)
        size, middle = Vector(hi) - Vector(lo), (Vector(hi) + Vector(lo)) / 2
        bmesh.ops.create_cube(self.bm, size=1.0, matrix=Matrix.Translation(middle) @ Matrix.Diagonal((*size, 1.0)))
        return self._take(before, material)

    def rod(self, start: Sequence[float], end: Sequence[float], radius: float, material: str, sides: int = 12,
            end_radius: float | None = None, flats: bool = False) -> list:
        """A round bar; with flats it is a real hexagon or the like, such as a bolt's head."""
        before = set(self.bm.faces)
        a, b = Vector(start), Vector(end)
        turn = (b - a).to_track_quat('Z', 'Y').to_matrix().to_4x4()
        bmesh.ops.create_cone(self.bm, cap_ends=True, segments=sides, radius1=radius,
                              radius2=radius if end_radius is None else end_radius, depth=(b - a).length,
                              matrix=Matrix.Translation((a + b) / 2) @ turn)
        made = self._take(before, material)
        if radius < THIN_ROD:
            self.turned(made)
        if not flats:
            self.shade_round([f for f in made if abs(f.normal.dot((b - a).normalized())) < 0.9])
        return made

    def lathe(self, base: Sequence[float], axis: Sequence[float], profile: Sequence[tuple[float, float, str]],
              sides: int = 24, caps: bool = True) -> None:
        """Turn a profile (distance along the axis, radius, material of the band up to the next point)."""
        turn = Vector(axis).to_track_quat('Z', 'Y').to_matrix()
        rings = []
        for along, radius, _ in profile:
            ring = [(radius * math.cos(2 * math.pi * i / sides), radius * math.sin(2 * math.pi * i / sides), along)
                    for i in range(sides)]
            rings.append([self.bm.verts.new(Vector(base) + turn @ Vector(p)) for p in ring])
        before, layer = set(self.bm.faces), self.round_layer()
        for (low, high), (_, _, material) in zip(zip(rings, rings[1:]), profile):
            for i in range(sides):
                j = (i + 1) % sides
                self.bm.faces.new((low[i], low[j], high[j], high[i])).material_index = self.slot(material)
            for a, b in zip(low, high):
                self.bm.edges.get((a, b))[layer] = 1
        if caps:
            self.bm.faces.new(rings[0][::-1]).material_index = self.slot(profile[0][2])
            self.bm.faces.new(rings[-1]).material_index = self.slot(profile[-1][2])
        self.turned([f for f in self.bm.faces if f not in before])

    def turned_layer(self) -> bmesh.types.BMLayerItem:
        """Marks faces that get no bevels: a turned or lofted part has its own chamfers, a small one shows none."""
        layers = self.bm.faces.layers.int
        return layers.get(TURNED) or layers.new(TURNED)

    def round_layer(self) -> bmesh.types.BMLayerItem:
        """Marks the edges between the sides of a round bar, which shade smooth however few sides it has: SOFT ones even beside a wide flat face. HARD ones never do."""
        layers = self.bm.edges.layers.int
        return layers.get(ROUND) or layers.new(ROUND)

    def blended_layer(self) -> bmesh.types.BMLayerItem:
        """Marks the faces of one curved skin, which are textured as one."""
        layers = self.bm.faces.layers.int
        return layers.get(BLENDED) or layers.new(BLENDED)

    def shade_round(self, sides: Sequence[bmesh.types.BMFace], always: bool = False) -> None:
        """Let the edges between these faces shade smooth, however far they turn; always, even beside a wide flat face."""
        layer, own = self.round_layer(), set(sides)
        for edge in {e for face in sides for e in face.edges}:
            if len(edge.link_faces) == 2 and own.issuperset(edge.link_faces):
                edge[layer] = SOFT if always else 1

    def turned(self, faces: Sequence[bmesh.types.BMFace]) -> None:
        layer = self.turned_layer()
        for face in faces:
            face[layer] = 1

    def prism(self, outline: Sequence[Sequence[float]], rise: Sequence[float], material: str,
              cap_material: str | None = None) -> None:
        """Extrude a flat outline by rise; both caps can take their own material."""
        low = [self.bm.verts.new(p) for p in outline]
        high = [self.bm.verts.new(Vector(p) + Vector(rise)) for p in outline]
        caps = [self.bm.faces.new(low[::-1]), self.bm.faces.new(high)]
        sides = [self.bm.faces.new((low[i], low[(i + 1) % len(low)], high[(i + 1) % len(low)], high[i]))
                 for i in range(len(low))]
        for face in sides:
            face.material_index = self.slot(material)
        for face in caps:
            face.material_index = self.slot(cap_material or material)
        normal = sum((Vector(low[i].co).cross(low[(i + 1) % len(low)].co) for i in range(len(low))), Vector())
        if normal.dot(Vector(rise)) < 0:
            bmesh.ops.reverse_faces(self.bm, faces=caps + sides)

    def tube(self, points: Sequence[Sequence[float]], radius: float, material: str, sides: int = 8) -> None:
        """A bent hose or handle through the points."""
        path = [Vector(p) for p in points]
        rings = []
        across = (path[1] - path[0]).orthogonal()       # carried from ring to ring, so the hose's flats never twist
        for i, point in enumerate(path):
            ahead = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
            across = (across - ahead * across.dot(ahead)).normalized()
            third = ahead.cross(across)
            rings.append([self.bm.verts.new(point + (across * math.cos(a) + third * math.sin(a)) * radius)
                          for a in (2 * math.pi * k / sides for k in range(sides))])
        index = self.slot(material)
        faces = [self.bm.faces.new((low[i], low[(i + 1) % sides], high[(i + 1) % sides], high[i]))
                 for low, high in zip(rings, rings[1:]) for i in range(sides)]
        layer = self.round_layer()
        for low, high in zip(rings, rings[1:]):
            for a, b in zip(low, high):
                self.bm.edges.get((a, b))[layer] = 1
        faces += [self.bm.faces.new(rings[0][::-1]), self.bm.faces.new(rings[-1])]
        for face in faces:
            face.material_index = index
        self.turned(faces)

    def loft(self, rings: Sequence[Sequence[Sequence[float]]], material: str, closed: bool = True) -> list:
        """A solid (or, not closed, an open skin) through rings of equal point count."""
        loops = [[self.bm.verts.new(p) for p in ring] for ring in rings]
        count = len(loops[0])
        faces = [self.bm.faces.new((a[k], a[(k + 1) % count], b[(k + 1) % count], b[k]))
                 for a, b in zip(loops, loops[1:]) for k in range(count)]
        if closed:
            faces += [self.bm.faces.new(loops[0][::-1]), self.bm.faces.new(loops[-1])]
            bmesh.ops.recalc_face_normals(self.bm, faces=faces)
        for face in faces:
            face.material_index = self.slot(material)
        return faces

    def add(self, other: "Part", matrix: Matrix | None = None) -> None:
        """Copy another part in; a mirroring matrix keeps the faces the right way out."""
        mesh = bpy.data.meshes.new("part_copy")
        other.bm.to_mesh(mesh)
        if matrix is not None:
            mesh.transform(matrix)
            if matrix.determinant() < 0:
                mesh.flip_normals()
        slots = [self.slot(m) for m in other.materials]
        before = len(self.bm.faces)
        self.bm.from_mesh(mesh)
        self.bm.faces.ensure_lookup_table()
        for i in range(before, len(self.bm.faces)):
            face = self.bm.faces[i]
            face.material_index = slots[face.material_index]
        bpy.data.meshes.remove(mesh)


def chamfered(x0: float, y0: float, x1: float, y1: float, cut: float) -> list[Point2]:
    """A rectangle with its four corners cut at 45 degrees, counter-clockwise."""
    return [(x0 + cut, y0), (x1 - cut, y0), (x1, y0 + cut), (x1, y1 - cut), (x1 - cut, y1), (x0 + cut, y1),
            (x0, y1 - cut), (x0, y0 + cut)]


def shrink(outline: Sequence[Point2], by: float) -> list[Point2]:
    """Pull a counter-clockwise outline in by a fixed distance."""
    return inset(outline, [by] * len(outline))


def inset(outline: Sequence[Point2], distances: Sequence[float]) -> list[Point2]:
    """Pull each side of a counter-clockwise outline in by its own distance; side k starts at corner k."""
    lines = []
    for a, b, by in zip(outline, [*outline[1:], outline[0]], distances, strict=True):
        d = (Vector(b) - Vector(a)).normalized()
        lines.append((Vector(a) + Vector((-d.y, d.x)) * by, d))
    corners = []
    for (p, d), (q, e) in zip([lines[-1], *lines[:-1]], lines):
        across = d.x * e.y - d.y * e.x
        t = ((q.x - p.x) * e.y - (q.y - p.y) * e.x) / across
        corners.append(tuple(p + d * t))
    return corners


def apply_modifiers(ob: bpy.types.Object) -> None:
    graph = bpy.context.evaluated_depsgraph_get()
    mesh = bpy.data.meshes.new_from_object(ob.evaluated_get(graph), depsgraph=graph)
    old = ob.data
    name = old.name
    ob.modifiers.clear()
    ob.data = mesh
    bpy.data.meshes.remove(old)
    mesh.name = name


def subtract(target: Part, cutter: Part) -> Part:
    """target minus cutter; the cut faces keep the cutter's materials."""
    obs = []
    for part in (target, cutter):
        mesh = bpy.data.meshes.new("boolean")
        part.bm.normal_update()
        part.bm.to_mesh(mesh)
        part.bm.free()
        for material in part.materials:
            mesh.materials.append(bpy.data.materials[material])
        ob = bpy.data.objects.new("boolean", mesh)
        bpy.context.scene.collection.objects.link(ob)
        obs.append(ob)
    modifier = obs[0].modifiers.new("Cut", 'BOOLEAN')
    modifier.operation, modifier.object, modifier.solver = 'DIFFERENCE', obs[1], 'EXACT'
    modifier.material_mode = 'TRANSFER'
    modifier.use_self = True
    apply_modifiers(obs[0])
    result = Part()
    mesh = obs[0].data
    result.materials = [m.name for m in mesh.materials]
    result.bm.from_mesh(mesh)
    result.turned_layer()
    result.round_layer()
    result.blended_layer()
    bmesh.ops.remove_doubles(result.bm, verts=result.bm.verts[:], dist=1e-5)
    for ob in obs:
        data = ob.data
        bpy.data.objects.remove(ob)
        bpy.data.meshes.remove(data)
    return result
