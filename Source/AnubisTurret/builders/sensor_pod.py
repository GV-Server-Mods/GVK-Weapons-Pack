"""The twin sensor pod on the gun's left drum half, after move_sensor has placed and doubled the Artemis's (h95).

- The bracket (the dark base plate, the saddle bridge on it and the base's four bolts) slides 45 mm toward the box
  pod (the owner: "I want it's bracket evenly distributed", 2026-12-18). Centred on the pods' outer edges (9 mm)
  it still read as off to the round pod's side ("you didn't move it over far enough"); of a sheet of 9 to 45 mm the
  owner picked 45, the round pod's riser hanging 27 mm past the bridge's end.
- The round pod's front is a lens in Keen's camera lens, sunk inside a rim of its bezel (the owner: "I want the
  round sensor to have a glass front face").
- The box pod's light is larger. It stays on `Emissive`, the material the block's status colours drive, on subparts
  too (MyCubeBlock.SetEmissiveState -> MyEntity.SetEmissivePartsForSubparts); WeaponCore's charge glow drives
  `Emissive3` (the barrel rails and launch ring).
"""
from dataclasses import dataclass

import bmesh
import bpy
from mathutils import Vector

from common import link_vanilla_materials

HOUSING, HOODS, YOKE, BOLTS, LIGHT = ("Receiver_SensorHousing", "Receiver_SensorHoods", "Receiver_SensorYoke",
                                      "Receiver_ShinyHardware", "Receiver_SensorScanner")
LENS = "CameraLens"         # Keen's camera lens: dark glass, glossy in its middle, rough round its edge
LENS_RIM = 0.005            # the bezel's front face left as a rim round the lens
LENS_SINK = 0.0015          # the lens's edge this far behind the rim
LENS_DOME = ((0.35, 0.0030), (0.35, 0.0012), (0.20, 0.0004))  # the lens bulges in rings: each this share of its
                            # radius in, this much higher, so it catches the light across it (flat and sunk, it read
                            # as the open end of a tube)
LENS_UV = 0.50              # the lens spans this share of the texture: its glossy middle, clear of the rough ring
BRACKET_SHIFT = 0.045       # the bracket's slide toward the box pod
LIGHT_SIZE = (0.130, 0.016)  # the box pod's light, wide and high (the Artemis's doubled: 0.100 by 0.012)


@dataclass
class Island:
    verts: list
    lo: Vector
    hi: Vector

    @property
    def centre(self) -> Vector:
        return (self.lo + self.hi) / 2


def islands(bm: bmesh.types.BMesh) -> list[Island]:
    """The mesh's connected pieces with their bounds (in the mesh's own coordinates)."""
    seen, out = set(), []
    for v in bm.verts:
        if v in seen:
            continue
        seen.add(v)
        piece, stack = [], [v]
        while stack:
            a = stack.pop()
            piece.append(a)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b not in seen:
                    seen.add(b)
                    stack.append(b)
        out.append(Island(piece, Vector([min(p.co[i] for p in piece) for i in range(3)]),
                          Vector([max(p.co[i] for p in piece) for i in range(3)])))
    return out


def world_mesh(name: str) -> tuple[bpy.types.Object, bmesh.types.BMesh]:
    """The object and its mesh in world coordinates (write back with save)."""
    ob = bpy.data.objects[name]
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.transform(ob.matrix_world)
    return ob, bm


def save(ob: bpy.types.Object, bm: bmesh.types.BMesh) -> None:
    bm.transform(ob.matrix_world.inverted())
    bm.to_mesh(ob.data)
    ob.data.update()
    bm.free()


def lowest(pieces: list[Island]) -> Island:
    return min(pieces, key=lambda p: p.lo.z)


def move_verts(name: str, pick, offset: Vector) -> None:
    """Move the world-space verts of the island pick chooses (all verts if pick is None) by offset."""
    ob, bm = world_mesh(name)
    idx = [v.index for v in (bm.verts if pick is None else pick(islands(bm)).verts)]
    bm.free()
    local = ob.matrix_world.inverted().to_3x3() @ offset
    for i in idx:
        ob.data.vertices[i].co += local
    ob.data.update()


def slide_bracket(pods: list[Island], round_pod: Island) -> float:
    """Slide the base plate, the bridge and the bolts BRACKET_SHIFT toward the box pod; returns the shift."""
    box = next(p for p in pods if p is not round_pod)
    shift = Vector((BRACKET_SHIFT if box.centre.x > round_pod.centre.x else -BRACKET_SHIFT, 0.0, 0.0))
    move_verts(HOODS, lowest, shift)
    move_verts(YOKE, lowest, shift)
    move_verts(BOLTS, None, shift)
    return shift.x


def lens(round_pod: Island) -> int:
    """Set a lens into the round pod's front: its bezel's flat front face, less a rim, its edge set back, bulging
    and given Keen's camera lens; returns the lens faces."""
    link_vanilla_materials([LENS])
    ob, bm = world_mesh(HOODS)
    axis = round_pod.centre
    radius = (round_pod.hi.x - round_pod.lo.x) / 2
    front = [f for f in bm.faces if f.normal.y < -0.999 and abs(f.calc_center_median().x - axis.x) < radius
             and abs(f.calc_center_median().z - axis.z) < radius]
    front_y = min(f.calc_center_median().y for f in front)
    front = [f for f in front if f.calc_center_median().y < front_y + 1e-4]
    bmesh.ops.inset_region(bm, faces=front, thickness=LENS_RIM, depth=-LENS_SINK, use_even_offset=True)
    lens_faces = list(front)
    reach = max((v.co - axis).xz.length for f in front for v in f.verts)
    for share, rise in LENS_DOME:
        lens_faces += bmesh.ops.inset_region(bm, faces=front, thickness=reach * share, depth=rise,
                                             use_even_offset=True)["faces"]
    if ob.data.materials.find(LENS) < 0:
        ob.data.materials.append(bpy.data.materials[LENS])
    slot = ob.data.materials.find(LENS)
    uv = bm.loops.layers.uv.verify()
    for f in lens_faces:
        f.material_index = slot
        for loop in f.loops:
            d = (loop.vert.co - axis) / (2 * reach) * LENS_UV
            loop[uv].uv = (0.5 + d.x, 0.5 + d.z)
    count = len(lens_faces)
    save(ob, bm)            # its live Bevel, Smooth by Angle and WeightedNormal shade the new faces
    return count


def light() -> tuple[float, float]:
    """Grow the box pod's light about its middle to LIGHT_SIZE; returns its old width and height."""
    ob = bpy.data.objects[LIGHT]
    mw = ob.matrix_world
    pts = [mw @ v.co for v in ob.data.vertices]
    lo = Vector([min(p[i] for p in pts) for i in range(3)])
    hi = Vector([max(p[i] for p in pts) for i in range(3)])
    was, mid = (hi.x - lo.x, hi.z - lo.z), (lo + hi) / 2
    back = mw.inverted()
    for v, p in zip(ob.data.vertices, pts):
        v.co = back @ Vector((mid.x + (p.x - mid.x) * LIGHT_SIZE[0] / was[0], p.y,
                              mid.z + (p.z - mid.z) * LIGHT_SIZE[1] / was[1]))
    ob.data.update()
    return was


def sensor_pod() -> None:
    ob, bm = world_mesh(HOUSING)
    pods = sorted(islands(bm), key=lambda p: p.centre.x)
    bm.free()
    round_pod = min(pods, key=lambda p: abs((p.hi.x - p.lo.x) - (p.hi.z - p.lo.z)))
    shift = slide_bracket(pods, round_pod)
    faces = lens(round_pod)
    was = light()
    print("ANUBIS sensor pod: bracket moved %.1f mm, lens %d faces, light %.0f x %.0f mm to %.0f x %.0f mm" % (
        shift * 1000, faces, was[0] * 1000, was[1] * 1000, LIGHT_SIZE[0] * 1000, LIGHT_SIZE[1] * 1000))
