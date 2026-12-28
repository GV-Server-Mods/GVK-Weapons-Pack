"""The bay's three build stages, shown while it is welded up or ground down, each with its own distance models.

Stage 1 is the frame on its floor plates, with the port's trunk framed at the back. Stage 2 adds the deck, the rear wall with
the real port, side walls, braces, the lift with the raised track, and frames for both doors. Stage 3 is the finished shell
and room with everything not yet fitted that comes last: loose plates, glass, latches, boxes, lights, the walls' stores, and
half the upper door's plates. Bars are straight and square, every plate has a back, and each stage has fewer triangles than
the finished bay. Bars of one kind have one size, so where two kinds cross their faces never lie level.
"""
import math
from collections.abc import Callable, Iterator, Sequence

import bmesh
import bpy
from mathutils import Matrix, Vector

import bay
import cleanup
import lods
from common import Part, link_materials
from finish import box_uv
from seut_scene import HALF_TURN, Built, seut_collection, triangles, window

METAL = "Construction"
EDGE, RIB, BEAM, BRACE, DOOR = 0.100, 0.088, 0.076, 0.060, 0.070         # metres: the bars' sizes by kind
SIDE, TOP = 3.655, 1.155                    # the middles of the long edges' bars
BACK, FRONT = -3.690, 1.120                 # where they end
RIBS = (-3.640, -2.450, -1.250, -0.050, 1.060)
FLOOR = -TOP + EDGE / 2 - 0.010             # floor plates lie on the bottom bars
STRINGER = 1.300
PORT = 0.740                                # half the opening the port's frame leaves
TRUNK = -3.150                              # how far in its trunk reaches
DECK, PIT = -0.945, 0.420                   # the deck's top, and half the gap in it that the lift stands in
SKIN = 0.020                                # how thick loose plates are
DOOR_Y, DOOR_SIDE = 1.200, 3.590
DOORS = {True: (0.060, 1.100), False: (-1.100, -0.060)}       # each door's frame, low and high, shut
SMALL = 0.120                               # finished pieces under this size aren't in yet

Low = tuple[float, float, float]
Test = Callable[[Vector, Vector], bool]


def bar(part: Part, start: Sequence[float], end: Sequence[float], size: float) -> None:
    """A square bar between two points; an upright or level one has its sides along the block's."""
    a, b = Vector(start), Vector(end)
    along = (b - a).normalized()
    beside = along.cross(Vector((0, 0, 1)))
    beside = beside.normalized() if beside.length > 0.01 else Vector((1, 0, 0))
    turn = Matrix((beside, along.cross(beside), along)).transposed().to_4x4()
    before = set(part.bm.faces)
    bmesh.ops.create_cube(part.bm, size=1.0, matrix=Matrix.Translation((a + b) / 2) @ turn @ Matrix.Diagonal((size, size, (b - a).length, 1.0)))
    for face in part.bm.faces:
        if face not in before:
            face.material_index = part.slot(METAL)


def frame(part: Part) -> None:
    """The box's long edges, its ribs, the bars between them, and the port's opening with the trunk behind it."""
    for x in (-SIDE, SIDE):
        for z in (-TOP, TOP):
            bar(part, (x, BACK, z), (x, FRONT, z), EDGE)
        for y in RIBS:
            bar(part, (x, y, -TOP), (x, y, TOP), RIB)
        bar(part, (x, RIBS[0], 0), (x, RIBS[-1], 0), BEAM)
    for z in (-TOP, TOP):
        for y in RIBS:
            bar(part, (-SIDE, y, z), (SIDE, y, z), RIB)
        for x in (-STRINGER, STRINGER):
            bar(part, (x, RIBS[0], z), (x, RIBS[-1], z), BEAM)
    mid = PORT + BEAM / 2
    for way in (-1, 1):
        bar(part, (way * mid, RIBS[0], -TOP), (way * mid, RIBS[0], TOP), BEAM)
        bar(part, (-SIDE, RIBS[0], way * mid), (SIDE, RIBS[0], way * mid), BEAM - 0.006)
        bar(part, (way * mid, TRUNK, -mid), (way * mid, TRUNK, mid), BRACE)
        bar(part, (-mid, TRUNK, way * mid), (mid, TRUNK, way * mid), BRACE - 0.006)
        for z in (-mid, mid):
            bar(part, (way * mid, RIBS[0], z), (way * mid, TRUNK, z), BRACE + 0.006)


def panel(part: Part, low: Low, high: Low) -> None:
    part.box(low, high, METAL)


def floor_plates(part: Part, bays: Sequence[tuple[int, int]]) -> None:
    """Plates on the bottom frame, by bay along the room and by lane across it."""
    edges = (-SIDE, -STRINGER, STRINGER, SIDE)
    for along, lane in bays:
        panel(part, (edges[lane] + 0.004, RIBS[along] + 0.006, FLOOR), (edges[lane + 1] - 0.004, RIBS[along + 1] - 0.006, FLOOR + SKIN))


def braces(part: Part) -> None:
    """Slanted bars across the roof's and the sides' open bays, every other one leaning the other way."""
    for k, (a, b) in enumerate(zip(RIBS, RIBS[1:])):
        for way in (-1, 1):
            near, far = (STRINGER, SIDE) if k % 2 else (SIDE, STRINGER)
            bar(part, (way * near, a, TOP), (way * far, b, TOP), BRACE)
            low, high = (0, TOP) if k % 2 else (TOP, 0)
            bar(part, (way * SIDE, a, low), (way * SIDE, b, high), BRACE)


def walls(part: Part) -> None:
    """The deck either side of the lift's pit, the lower side walls, and the rear wall round the port."""
    inner = SIDE - RIB / 2 - SKIN
    for way in (-1, 1):
        a, b = sorted((way * PIT, way * (inner - 0.004)))
        panel(part, (a, RIBS[0] + RIB / 2, FLOOR + 0.004), (b, bay.ROOM_FRONT, DECK))
        a, b = sorted((way * inner, way * (inner + SKIN)))
        panel(part, (a, RIBS[0] + 0.030, FLOOR + 0.002), (b, RIBS[-1] - 0.030, 0.0))
        a, b = sorted((way * PORT, way * (inner - 0.002)))
        rear = RIBS[0] + RIB / 2 + 0.003
        panel(part, (a, rear, DECK + 0.002), (b, rear + SKIN, TOP - EDGE / 2))
        a, b = sorted((way * PORT, way * (TOP - EDGE / 2)))
        panel(part, (-PORT, rear, a), (PORT, rear + SKIN, b))
    panel(part, (-PIT + 0.004, RIBS[0] + RIB / 2, FLOOR + 0.002), (PIT - 0.004, bay.ROOM_FRONT - 0.004, FLOOR + SKIN))


def door_frames(part: Part, uppers: Sequence[bool]) -> None:
    for upper in uppers:
        low, high = DOORS[upper]
        for z in (low, high):
            bar(part, (-DOOR_SIDE, DOOR_Y, z), (DOOR_SIDE, DOOR_Y, z), DOOR)
        for x in (-DOOR_SIDE, *(h for h in bay.HINGES), DOOR_SIDE):
            bar(part, (x, DOOR_Y, low), (x, DOOR_Y, high), DOOR - 0.008)
        hinge = 1.0 if upper else -1.0
        for x in bay.HINGES:                # the lugs that carry the door on the front rib
            panel(part, (x - 0.110, RIBS[-1] + 0.030, hinge * 1.150 - 0.030), (x + 0.110, DOOR_Y + 0.010, hinge * 1.150 + 0.030))


def door_plates(part: Part) -> None:
    """The upper door's two outer plates; the middle ones still show its frame."""
    low, high = DOORS[True]
    for way in (-1, 1):
        a, b = sorted((way * (bay.HINGES[-1] + 0.030), way * DOOR_SIDE))
        panel(part, (a, DOOR_Y + DOOR / 2 - 0.002, low), (b, DOOR_Y + DOOR / 2 + SKIN, high))
        a, b = sorted((way * (bay.HINGES[-2] + 0.030), way * (bay.HINGES[-1] - 0.030)))
        panel(part, (a, DOOR_Y - DOOR / 2 - SKIN, low), (b, DOOR_Y - DOOR / 2 + 0.002, high))


def is_lift(low: Vector, high: Vector) -> bool:
    """The lift, the raised track on it, and the lower drones' rails."""
    middle = max(-low.x, high.x) < 0.48 and low.y > -2.95 and high.y < 0.45 and high.z < 0.0
    rails = min(abs(low.x), abs(high.x)) > 1.40 and max(abs(low.x), abs(high.x)) < 2.10 and high.z < -0.80
    return middle or rails


def is_fitted(low: Vector, high: Vector) -> bool:
    """In place before the last touches: not small, and not a store on a side wall."""
    store = min(abs(low.x), abs(high.x)) > 2.95 and low.z > 0.05 and high.y < 0.0
    return max(high - low) > SMALL and not store


def take(part: Part, objects: Sequence[bpy.types.Object], wanted: Test) -> None:
    """The finished pieces that pass, bare metal now."""
    for ob in objects:
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        for faces in lods.pieces(bm):
            corners = list(zip(*(v.co for f in faces for v in f.verts)))
            if wanted(Vector(map(min, corners)), Vector(map(max, corners))):
                _copy_faces(part, faces)
        bm.free()


def _copy_faces(part: Part, faces: Sequence[bmesh.types.BMFace]) -> None:
    verts = {v: part.bm.verts.new(v.co) for v in dict.fromkeys(v for f in faces for v in f.verts)}
    for face in faces:
        copy = part.bm.faces.new([verts[v] for v in face.verts])
        copy.material_index = part.slot(METAL)


def stages(find: Callable[..., list[bpy.types.Object]]) -> Iterator[Part]:
    first = Part()
    frame(first)
    floor_plates(first, [(0, 0), (0, 1), (0, 2), (1, 0), (1, 1), (1, 2), (2, 1)])
    yield first
    second = Part()
    frame(second)
    floor_plates(second, [(along, lane) for along in range(4) for lane in range(3)])
    braces(second)
    walls(second)
    door_frames(second, (True, False))
    take(second, find("Bay_Room"), is_lift)
    take(second, find("Conveyor_section_1"), lambda low, high: True)
    yield second
    third = Part()
    take(third, find("Bay_Shell", "Bay_Room", "Bay_Works", "Door_Lower_Door", "Door_Lower_Works"), is_fitted)
    take(third, find("Conveyor_section_1", "Door_Lower_Kit", "Door_Upper_Kit"), lambda low, high: True)
    door_frames(third, (True,))
    door_plates(third)
    yield third


def build(scene: bpy.types.Scene, built: Built) -> None:
    """Fill BS1 to BS3 and their distance models; built holds the finished bay in one piece, doors shut."""
    link_materials([METAL])
    window().scene = scene
    parts = [ob for group in ("Bay", "Door_Upper", "Door_Lower") for ob in built[group]]
    finished = sum(triangles(ob.data) for ob in parts)

    def find(*names: str) -> list[bpy.types.Object]:
        return [ob for ob in parts if ob.name.removeprefix("Built_") in names]

    for index, part in enumerate(stages(find), 1):
        name = f"{scene.name}_BS{index}"
        mesh = bpy.data.meshes.new(name)
        part.bm.normal_update()
        box_uv(part.bm, part.materials, 0.37)
        part.bm.transform(HALF_TURN)
        part.bm.to_mesh(mesh)
        part.bm.free()
        mesh.materials.append(bpy.data.materials[METAL])
        ob = bpy.data.objects.new(name, mesh)
        collection = seut_collection(scene, 'bs', index)
        collection.objects.link(ob)
        hidden = cleanup.drop_buried([ob])
        full = triangles(ob.data)
        lods.finish_stage(ob, scene)
        counts = [triangles(ob.data), *lods.build_stage(scene, collection, ob, index)]
        print(f"STAGE {index}: {counts} of the finished bay's {finished}; {hidden} hidden faces out, {full} before thinning")
        if counts[0] >= finished:
            raise ValueError(f"stage {index} has more triangles than the finished bay")
