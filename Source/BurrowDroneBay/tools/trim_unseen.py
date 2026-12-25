"""Cut the faces no player can ever see out of a build and join the ones that lie level. Two steps:

    blender -b <build>.blend --python trim_unseen.py -- look <share> <shares> <folder>
    blender -b <build>.blend --python trim_unseen.py -- cut <folder> <trimmed>.blend

"look" does one share of the search (run the shares side by side). A face is a candidate when no straight line from it
reaches a place where a player or a camera can be, the open bay's room included; back faces let the line through, as the game
doesn't draw them. Then every face is drawn in a colour of its own from all round, from inside and close up, and a candidate
whose colour shows once is dropped. Only what never moves against a
face can hide it: the doors, sleds, gun, cradle, latch and wing pieces are each searched alone. Decals, glass and the
conveyor port, whose outline the game draws, are left whole. "cut" takes the rest out, joins level faces and saves.
"""
import json
import math
import os
import random
import sys
from collections.abc import Iterator, Sequence
from dataclasses import dataclass

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "builders"))
import bay  # noqa: E402
import cleanup  # noqa: E402
import kitbash  # noqa: E402
from build_all import MOVING  # noqa: E402
from common import GLASS  # noqa: E402

GROUPS = ("Bay", "Door_Upper", "Door_Lower", "Sled", "Drone_Body", "Drone_Wing", "Drone_Fin")
CLEAR = (GLASS, "GlassOutside")
RAYS = 256
NUDGE = 0.0005                      # metres off the face, where its lines start
SIZE = 1400                         # pixels
VIEWS = {"Bay": (300, 900)}        # from all round, and from places in and near the piece
FEW_VIEWS = (100, 100)              # the small pieces have no room inside
CLOSE = 0.25                        # metres: candidates this near each other share their close-ups
CLEARANCE, STRIDE = 0.07, 0.08      # metres: how near a camera gets to a face, and the grid its places lie on
PORT_REACH = kitbash.PORT_HALF + 0.05


@dataclass(frozen=True)
class Face:
    ob: str
    index: int
    corners: list[int]
    middle: Vector
    normal: Vector
    fixed: bool                     # never cut


@dataclass
class Piece:
    """What moves as one."""
    name: str
    places: list[Vector]
    faces: list[Face]
    tree: BVHTree

    def bounds(self) -> tuple[Vector, Vector]:
        spots = np.array(self.places)
        return Vector(spots.min(0)), Vector(spots.max(0))


@dataclass(frozen=True)
class View:
    eye: Vector
    way: Vector
    angle_deg: float


def spread(count: int) -> list[Vector]:
    """Directions evenly over a sphere."""
    found = []
    for k in range(count):
        z = 1 - 2 * (k + 0.5) / count
        turn = k * math.pi * (3 - math.sqrt(5))
        found.append(Vector((math.sqrt(1 - z * z) * math.cos(turn), math.sqrt(1 - z * z) * math.sin(turn), z)))
    return found


WAYS = spread(RAYS)


def pieces() -> Iterator[Piece]:
    for group in GROUPS:
        obs = [o for o in bpy.data.collections[group].objects if o.type == 'MESH' and not o.name.endswith("Decals")]
        still = [o for o in obs if not o.name.endswith(MOVING)]
        yield read(group, still)
        for ob in (o for o in obs if o not in still):
            yield read(ob.name, [ob])


def read(name: str, obs: Sequence[bpy.types.Object]) -> Piece:
    places: list[Vector] = []
    faces: list[Face] = []
    port = bay.PORT_PLACE.translation
    for ob in obs:
        base, mesh = len(places), ob.data
        places += [ob.matrix_world @ v.co for v in mesh.vertices]
        for p in mesh.polygons:
            if mesh.materials[p.material_index].name in CLEAR:
                continue
            corners = [base + i for i in p.vertices]
            in_port = ob.name == "Bay_Kit" and all((places[i] - port).length < PORT_REACH * 1.5 for i in corners)
            faces.append(Face(ob.name, p.index, corners, ob.matrix_world @ p.center, p.normal.copy(), in_port))
    return Piece(name, places, faces, BVHTree.FromPolygons(places, [f.corners for f in faces]))


class Air:
    """Every place round and inside a piece that a camera could be moved to from outside, on a grid."""

    def __init__(self, piece: Piece) -> None:
        low, high = piece.bounds()
        margin = Vector((1.0, 1.0, 1.0))
        self.low, high = low - margin, high + margin
        counts = [int((b - a) / STRIDE) + 1 for a, b in zip(self.low, high)]
        free = np.empty(counts, bool)
        for spot in np.ndindex(*counts):
            free[spot] = piece.tree.find_nearest(self.low + Vector(spot) * STRIDE, CLEARANCE)[0] is None
        self.reached = np.zeros(counts, bool)
        self.reached[0] = free[0]
        size = 0
        while self.reached.sum() > size:
            size = self.reached.sum()
            for axis in range(3):
                _flow(np.moveaxis(self.reached, axis, 0), np.moveaxis(free, axis, 0))
        self.places = [self.low + Vector(spot) * STRIDE for spot in np.argwhere(self.reached).tolist()]

    def holds(self, place: Vector) -> bool:
        spot = [round((p - l) / STRIDE) for p, l in zip(place, self.low)]
        if any(not 0 <= i < n for i, n in zip(spot, self.reached.shape)):
            return True
        return bool(self.reached[tuple(spot)])


def _flow(reached: np.ndarray, free: np.ndarray) -> None:
    """Run on through free places along the first axis, both ways."""
    for i in range(1, len(reached)):
        reached[i] |= reached[i - 1] & free[i]
    for i in range(len(reached) - 2, -1, -1):
        reached[i] |= reached[i + 1] & free[i]


def _shows(piece: Piece, air: Air, start: Vector, way: Vector) -> bool:
    """Is there a place along this line from which someone looking back sees its start?"""
    for _ in range(60):
        place, normal, _, distance = piece.tree.ray_cast(start, way)
        reach = 12.0 if place is None else distance
        if any(air.holds(start + way * (i * STRIDE / 2)) for i in range(1, int(reach / STRIDE * 2) + 1)):
            return True
        if place is None or normal.dot(way) > 1e-4:
            return False
        start = place + way * 1e-5
    return False


def is_candidate(piece: Piece, air: Air, face: Face) -> bool:
    corners = [piece.places[i] for i in face.corners]
    sides = [(a + b) / 2 for a, b in zip(corners, [*corners[1:], corners[0]])]
    starts = [face.middle, *(face.middle.lerp(p, 0.92) for p in corners + sides), *(face.middle.lerp(p, 0.5) for p in corners)]
    ways = [way for way in WAYS if way.dot(face.normal) > 0.02]
    return not any(_shows(piece, air, p + face.normal * NUDGE, way) for p in starts for way in ways)


def cell(place: Vector) -> tuple[int, ...]:
    return tuple(math.floor(c / CLOSE) for c in place)


def views(piece: Piece, air: Air, candidates: Sequence[Face], share: int, shares: int) -> Iterator[View]:
    chance = random.Random(share)
    around, inside = VIEWS.get(piece.name, FEW_VIEWS)
    low, high = piece.bounds()
    middle, reach = (low + high) / 2, (high - low).length / 2
    for way in spread(around)[share::shares]:
        yield View(middle + way * reach * 2.4, -way, 50)
    for eye in chance.sample(air.places, inside // shares):
        aim = Vector([chance.uniform(a, b) for a, b in zip(low, high)])
        yield View(eye, (aim - eye).normalized(), 95)
    near = KDTree(len(air.places))
    for i, eye in enumerate(air.places):
        near.insert(eye, i)
    near.balance()
    done: set[tuple[int, ...]] = set()
    for face in candidates:
        if cell(face.middle) in done:
            continue
        done.add(cell(face.middle))
        eyes = [Vector(place) for place, _, _ in near.find_n(face.middle, 60)]
        for eye in (eyes[0], eyes[25], eyes[59]):
            yield View(eye, (face.middle - eye).normalized(), 50)


class Painter:
    """Draws a piece with every face in its own colour, and reads back which colours show."""

    def __init__(self, piece: Piece, file: str) -> None:
        self.count = len(piece.faces)
        self.file = file
        self.scene = bpy.data.scenes.new("ids")
        self.scene.collection.objects.link(self._object(piece))
        self.camera = bpy.data.objects.new("eye", bpy.data.cameras.new("eye"))
        self.camera.data.clip_start, self.camera.data.clip_end = 0.01, 60
        self.scene.collection.objects.link(self.camera)
        self.scene.camera = self.camera
        self._plain()

    def _object(self, piece: Piece) -> bpy.types.Object:
        mesh = bpy.data.meshes.new("ids")
        mesh.from_pydata([piece.places[i] for f in piece.faces for i in f.corners], [], list(_runs(len(f.corners) for f in piece.faces)))
        numbers = np.repeat(np.arange(1, self.count + 1), [len(f.corners) for f in piece.faces])
        srgb = np.stack([numbers >> 16 & 255, numbers >> 8 & 255, numbers & 255], 1) / 255
        linear = np.where(srgb <= 0.04045, srgb / 12.92, ((srgb + 0.055) / 1.055) ** 2.4)
        colours = mesh.color_attributes.new("ids", 'FLOAT_COLOR', 'CORNER')
        colours.data.foreach_set("color", np.concatenate([linear, np.ones((len(numbers), 1))], 1).astype(np.float32).ravel())
        mesh.color_attributes.active_color = colours
        return bpy.data.objects.new("ids", mesh)

    def _plain(self) -> None:
        scene, shading = self.scene, self.scene.display.shading
        scene.render.engine = 'BLENDER_WORKBENCH'
        scene.display.render_aa = 'OFF'
        shading.light, shading.color_type = 'FLAT', 'VERTEX'
        shading.show_backface_culling = True
        shading.show_object_outline = shading.show_cavity = shading.show_shadows = False
        scene.view_settings.view_transform, scene.view_settings.look = 'Standard', 'None'
        scene.render.dither_intensity = 0
        scene.render.film_transparent = True
        scene.render.resolution_x = scene.render.resolution_y = SIZE
        scene.render.resolution_percentage = 100
        scene.render.image_settings.file_format = 'TARGA_RAW'
        scene.render.image_settings.color_mode = 'RGB'
        scene.render.filepath = self.file

    def seen(self, view: View) -> np.ndarray:
        """How many pixels each face covers in a view."""
        self.camera.location = view.eye
        self.camera.rotation_euler = view.way.to_track_quat('-Z', 'Y').to_euler()
        self.camera.data.angle = math.radians(view.angle_deg)
        bpy.ops.render.render(write_still=True, scene=self.scene.name)
        data = np.fromfile(self.file, np.uint8)
        start = 18 + int(data[0])           # the file's header, and the note it may carry
        blue, green, red = data[start:start + SIZE * SIZE * 3].reshape(-1, 3).T.astype(np.int32)
        shown = np.bincount(red << 16 | green << 8 | blue, minlength=self.count + 1)
        if len(shown) > self.count + 1:
            raise ValueError("a colour came back that no face has: the render blends or grades its colours")
        return shown[1:]

    def close(self) -> None:
        bpy.data.scenes.remove(self.scene)


def _runs(lengths: Iterator[int]) -> Iterator[list[int]]:
    start = 0
    for length in lengths:
        yield list(range(start, start + length))
        start += length


def look(share: int, shares: int, folder: str) -> None:
    found: dict[str, dict[str, list[int]]] = {}
    for piece in pieces():
        air = Air(piece)
        mine = [i for i, f in enumerate(piece.faces) if not f.fixed and sum(cell(f.middle)) % shares == share]
        candidates = [i for i in mine if is_candidate(piece, air, piece.faces[i])]
        painter = Painter(piece, os.path.join(folder, f"ids_{share}.tga"))
        shown = np.zeros(len(piece.faces), np.int64)
        count = 0
        for view in views(piece, air, [piece.faces[i] for i in candidates], share, shares):
            shown = np.maximum(shown, painter.seen(view))
            count += 1
        painter.close()
        found[piece.name] = {"candidates": candidates, "pixels": shown.tolist()}
        print("LOOK", share, piece.name, "candidates", len(candidates), "views", count, "faces seen", np.count_nonzero(shown), "of", len(piece.faces))
    with open(os.path.join(folder, f"look_{share}.json"), "w", encoding="utf-8") as file:
        json.dump(found, file)


def cut(folder: str, out: str) -> None:
    shares = []
    for name in sorted(n for n in os.listdir(folder) if n.startswith("look_")):
        with open(os.path.join(folder, name), encoding="utf-8") as file:
            shares.append(json.load(file))
    hidden: dict[str, set[int]] = {}
    for piece in pieces():
        candidates = {i for s in shares for i in s[piece.name]["candidates"]}
        pixels = np.max([s[piece.name]["pixels"] for s in shares], 0)
        seen = {i for i in candidates if pixels[i]}
        print("SPARED", piece.name, len(seen), "of", len(candidates), "candidates, seen in a view; by pixels", _histogram(pixels[list(seen)]))
        for i in candidates - seen:
            hidden.setdefault(piece.faces[i].ob, set()).add(piece.faces[i].index)
    for ob in (o for group in GROUPS for o in bpy.data.collections[group].objects if o.type == 'MESH'):
        whole = triangles(ob.data)
        if ob.name in hidden:
            cleanup.drop_faces(ob.data, hidden[ob.name])
        bare = triangles(ob.data)
        cleanup.join_level(ob.data)
        print("TRIMMED", ob.name, whole, "unseen", whole - bare, "joined", bare - triangles(ob.data))
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
    print("TRIM SAVED", {c.name: sum(triangles(o.data) for o in c.objects) for c in bpy.data.collections if c.name in GROUPS})


def _histogram(pixels: np.ndarray) -> dict[str, int]:
    steps = (1, 3, 6, 21, 101, SIZE * SIZE + 1)
    return {f"{a}-{b - 1}": int(((pixels >= a) & (pixels < b)).sum()) for a, b in zip(steps, steps[1:])}


def triangles(mesh: bpy.types.Mesh) -> int:
    return sum(len(p.vertices) - 2 for p in mesh.polygons)


if __name__ == "__main__":
    step, *args = sys.argv[sys.argv.index("--") + 1:]
    if step == "look":
        look(int(args[0]), int(args[1]), args[2])
    elif step == "cut":
        cut(args[0], args[1])
    else:
        raise SystemExit(__doc__)
