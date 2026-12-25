"""Turn the frozen design into the game's models: one SEUT scene per moving part, with its markers, solid shapes, distance
models and build stages, ready to export.

    blender -b <design>.blend --python finalize.py -- <out>.blend [--mod <folder>]

Reads a build trimmed by trim_unseen.py. The models go to Models/GVK_BurrowDroneBay (the bay and what moves in it) and
Models/GVK_MarmotDrone (the flying drone and the boxed one) in the mod's folder, this repo's Content unless --mod says otherwise.
Export in a fresh background Blender:

    blender -b <out>.blend --python <se-dev-blender>/scripts/export_scenes.py -- --sbc none
"""
import math
import os
import sys
from collections.abc import Sequence
from dataclasses import dataclass

import bpy
from mathutils import Matrix, Vector

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [TOOLS, os.path.join(TOOLS, "..", "builders")]
import bay  # noqa: E402
import bay_room  # noqa: E402
import build_stages  # noqa: E402
import carton  # noqa: E402
import cleanup  # noqa: E402
import drone_size as drone  # noqa: E402
import kitbash  # noqa: E402
import lods  # noqa: E402
from seut_scene import Built, Marker, Piece, add_markers, add_shape, drop_tucked, fill, new_scene, silence_popups, split_off, tree_of, triangles, window  # noqa: E402
from trim_unseen import spread  # noqa: E402

CONTENT = os.path.abspath(os.path.join(TOOLS, "..", "..", "..", "Content"))
DOORS_OPEN_DEG = 90                         # the game's resting place is a bay that is switched on
BAY, DRONE = "GVK_BurrowDroneBay", "GVK_MarmotDrone"
CELLS = (3, 3, 1)                           # width, depth, height
TRAVEL = Vector((0, 14.0, bay_room.LIFT))   # how far a drone slides out before it flies: the muzzles are there
SCOPE = Vector((0, -0.903, 0))              # where aiming looks from, unchanged from the old model
PORT_NAME = "Conveyor_section_1"            # the game outlines this mesh when a player points at the port
PORT_SPARE = 0.02                           # metres: its use area reaches this far past it all round
CARTON_LOW, CARTON_HIGH = Vector((-carton.SIDE, carton.BACK, carton.FLOOR)), Vector((carton.SIDE, carton.FRONT, carton.ROOF))
NOSE_LOW, NOSE_HIGH = Vector((-0.45, carton.FRONT - 0.10, -0.32)), Vector((0.45, 1.45, 0.30))         # what sticks out of the box, short of the barrels
RAYS, NUDGE = 256, 0.0005
FOLD_POINT, FIN_POINT = Matrix.Translation(drone.HINGE_POINT), Matrix.Translation(drone.FIN_FOOT)
MIRROR = drone.MIRROR


@dataclass(frozen=True)
class Part:
    """One model of the bay that moves: its pieces about its own turning point, and what hangs on it."""
    name: str
    pieces: Sequence[Piece]
    markers: Sequence[Marker] = ()


def door_pivot(upper: bool) -> Matrix:
    return Matrix.Translation((0, bay.HINGE_Y, bay.HINGE_Z if upper else -bay.HINGE_Z))


def moving_parts() -> list[Part]:
    """Each in the pose the build has it in, so its marker holds how it is parked; only the doors are turned open by theirs."""
    fold, lie = drone.fold_matrix(drone.FOLD_DEG), drone.fin_matrix(1.0)
    parts = [Part("UpperDoor", [Piece("Door_Upper", door_pivot(True).inverted())]),
             Part("LowerDoor", [Piece("Door_Lower", door_pivot(False).inverted())])]
    wings, fins = [], []
    for side, flip in (("R", Matrix.Identity(4)), ("L", MIRROR)):
        hinge, foot = flip @ FOLD_POINT @ flip, flip @ FIN_POINT @ flip
        name = side.lower()
        wings.append(link(f"wing_{name}", flip @ fold @ flip @ hinge, f"Wing{side}"))
        parts.append(Part(f"Wing{side}", [Piece("Drone_Wing", hinge.inverted() @ flip)],
                          [link(f"fin_{name}", hinge.inverted() @ flip @ lie @ flip @ foot, f"Fin{side}")]))
        fins.append(Part(f"Fin{side}", [Piece("Drone_Fin", foot.inverted() @ flip)]))
    return [*parts, *fins, Part("Drone", [Piece("Drone_Body")], wings)]


def link(name: str, matrix: Matrix, part: str) -> Marker:
    return Marker(f"subpart_{name}", matrix, {"file": f"{BAY}_{part}"})


def bay_markers(port: bpy.types.Object) -> list[Marker]:
    markers = [link(f"hangar_{part.lower()}_door", bay.door_matrix(upper, DOORS_OPEN_DEG) @ door_pivot(upper), f"{part}Door")
               for part, upper in (("Upper", True), ("Lower", False))]
    for number, slot in enumerate(bay.SLOTS, 1):            # they launch one at a time, so one drone with moving wings does for all three
        markers += [link(slot.name, slot.matrix, "Drone" if number == 1 else "ParkedDrone"),
                    Marker(f"muzzle_projectile_{number}", Matrix.Translation(TRAVEL) @ slot.matrix)]
    spots = list(zip(*(v.co for v in port.data.vertices)))
    low, high = Vector(map(min, spots)), Vector(map(max, spots))
    area = Matrix.Translation((low + high) / 2) @ Matrix.Diagonal((*(high - low + Vector((2 * PORT_SPARE,) * 3)), 1))
    return [*markers, Marker("scope", Matrix.Translation(SCOPE)), Marker("detector_conveyor_1", area, {"highlight": PORT_NAME})]


def drone_pieces(place: Matrix, folded: bool) -> list[Piece]:
    fold = drone.fold_matrix(drone.FOLD_DEG if folded else 0.0)
    fin = fold @ drone.fin_matrix(1.0 if folded else 0.0)
    return [Piece("Drone_Body", place), *(Piece(group, place @ side @ matrix) for group, matrix in (("Drone_Wing", fold), ("Drone_Fin", fin))
                                          for side in (Matrix.Identity(4), MIRROR))]


def drop_unseen(objects: Sequence[bpy.types.Object]) -> None:
    """Take out the faces of a model with nothing moving in it that can't be seen from anywhere outside."""
    solid = [ob for ob in objects if "Decals" not in ob.name]
    tree, ways = tree_of(solid), spread(RAYS)
    before = sum(triangles(ob.data) for ob in solid)
    for ob in solid:
        mesh = ob.data
        hidden = set()
        for face in mesh.polygons:
            corners = [mesh.vertices[i].co for i in face.vertices]
            sides = [(a + b) / 2 for a, b in zip(corners, [*corners[1:], corners[0]])]
            starts = [face.center + face.normal * NUDGE, *(face.center.lerp(p, 0.94) + face.normal * NUDGE for p in corners + sides)]
            if not any(_gets_out(tree, start, way) for start in starts for way in ways if way.dot(face.normal) > 0.02):
                hidden.add(face.index)
        if hidden:
            cleanup.drop_faces(mesh, hidden)
        cleanup.join_level(mesh)
    print("UNSEEN", before, "->", sum(triangles(ob.data) for ob in solid))


def _gets_out(tree, start: Vector, way: Vector) -> bool:
    """Does this line reach the open? The back of a face doesn't stop it: the game doesn't draw that."""
    for _ in range(40):
        place, normal, _, _ = tree.ray_cast(start, way)
        if place is None:
            return True
        if normal.dot(way) > 1e-4:
            return False
        start = place + way * 1e-5
    return False


def make_part(part: Part, built: Built, mod: str) -> bpy.types.Scene:
    scene = new_scene(f"{BAY}_{part.name}", 'subpart', CELLS, mod, BAY)
    fill(scene, part.pieces, built)
    add_markers(scene, part.markers)
    return scene


def make_bay(built: Built, mod: str) -> bpy.types.Scene:
    scene = new_scene(BAY, 'mainScene', CELLS, mod, BAY)
    kit = built["Bay"][[ob.name for ob in built["Bay"]].index("Bay_Kit")]
    reach = kitbash.PORT_HALF * math.sqrt(2)
    middle = bay.PORT_PLACE.translation
    in_port = {p.index for p in kit.data.polygons if all((kit.data.vertices[i].co - middle).length < reach for i in p.vertices)}
    built["Bay"].append(split_off(kit, in_port, PORT_NAME))
    fill(scene, [Piece("Bay"), *(Piece("Sled", slot.matrix) for slot in bay.SLOTS)], built)
    named(scene, PORT_NAME)
    add_markers(scene, bay_markers(built["Bay"][-1]))
    cut = bay.CORNER * (1 - 1 / math.sqrt(2)) * 2          # the solid shape: the box with its four long edges cut, doors left out
    corners = [(bay.HALF_W, bay.HALF_H - cut), (bay.HALF_W - cut, bay.HALF_H)]
    add_shape(scene, f"Collision_{BAY}", [Vector((sx * x, y, sz * z)) for x, z in corners for sx in (1, -1) for sz in (1, -1) for y in (bay.BACK, bay.FRONT)])
    return scene


def named(scene: bpy.types.Scene, name: str) -> None:
    """Give the scene's copy of a split-off object its bare name back."""
    mine = next(o for o in scene.collection.all_objects if o.name.startswith(name))
    other = bpy.data.objects[name]
    if other is not mine:
        other.name = other.data.name = "Built_" + name
        mine.name = mine.data.name = name


def make_parked(built: Built, mod: str) -> bpy.types.Scene:
    """The folded drone in one piece, for the places whose own wings never move."""
    scene = new_scene(f"{BAY}_ParkedDrone", 'subpart', CELLS, mod, BAY)
    merged = fill(scene, drone_pieces(Matrix.Identity(4), folded=True), built)
    drop_tucked(merged)
    drop_unseen(merged)
    return scene


def make_flying(built: Built, mod: str) -> bpy.types.Scene:
    """The drone in one piece, wings open: what flies."""
    scene = new_scene(DRONE, 'subpart', CELLS, mod, DRONE)
    merged = fill(scene, drone_pieces(Matrix.Identity(4), folded=False), built)
    drop_tucked(merged)
    drop_unseen(merged)
    return scene


def make_boxed(built: Built, mod: str) -> bpy.types.Scene:
    """The loose magazine: the folded drone in its cardboard box, about the box's middle."""
    middle = (CARTON_LOW + CARTON_HIGH) / 2
    shift = Matrix.Translation(-middle)
    scene = new_scene(f"{DRONE}_Boxed", 'item', (2, 2, 1), mod, DRONE)
    merged = fill(scene, [*drone_pieces(shift, folded=True), Piece("Carton", shift)], built)
    drop_tucked(merged)
    drop_unseen(merged)
    for name, low, high in (("Box", CARTON_LOW, CARTON_HIGH), ("Nose", NOSE_LOW, NOSE_HIGH)):
        add_shape(scene, f"Collision_{name}", [Vector((x, y, z)) - middle for x in (low.x, high.x) for y in (low.y, high.y) for z in (low.z, high.z)])
    return scene


def main() -> None:
    args = sys.argv[sys.argv.index("--") + 1:]
    mod = os.path.abspath(args.pop(args.index("--mod") + 1)) if "--mod" in args else CONTENT
    out = os.path.abspath(args[0])
    silence_popups()
    old = window().scene
    built = {c.name: list(c.objects) for c in old.collection.children}
    parts = [make_part(part, built, mod) for part in moving_parts()]
    main_scene = make_bay(built, mod)
    others = [make_parked(built, mod), make_flying(built, mod), make_boxed(built, mod)]
    for scene in (*parts, main_scene, *others):
        lods.build(scene)
    build_stages.build(main_scene, built)
    for ob in [ob for objects in built.values() for ob in objects]:
        bpy.data.objects.remove(ob)
    bpy.data.scenes.remove(old)
    window().scene = main_scene
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
    print("FINALIZED", out)


if __name__ == "__main__":
    main()
