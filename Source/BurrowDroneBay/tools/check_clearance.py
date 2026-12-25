"""Check that nothing touches: parked drones, the gun's swing, the fold, the doors, and each drone's way out on its sled.

    blender -b --factory-startup <build>.blend --python check_clearance.py -- <poses.txt>

Reads the .blend made by builders/build_all.py, and every part's place on every tick of the three launches as the game
plays them on the exported models: run `dotnet test tests/GVKWeapons.Tests` with BURROW_POSES set to that file first.
Prints one line per check and exits 1 when anything touches.
"""
import math
import os
import sys
from collections.abc import Iterable, Sequence

import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "builders"))
import bay  # noqa: E402
import bay_doors  # noqa: E402
import drone_hinge  # noqa: E402
import drone_size as drone  # noqa: E402
from drone_gun import tilt_matrix  # noqa: E402

TICK_STEP = 1                               # of the launches
MATCH = 0.0005                              # metres: how closely the exported parts have to stand where the build has them
PINS_OUT_DEG = 15                           # the fold past which the wing's lock pins have left their sockets

LATCH_BACK_DEG = (30, 60)                   # the door latch springs back somewhere between these door angles

OUTSIDE = ("Decals", "Shell", "Plates", "Works", "Kit")

Mesh = tuple[list[Vector], list[tuple[int, ...]]]
Poses = dict[str, Matrix]                   # every visible part's place on one tick
FROM_GAME = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))


def gather(objects: Iterable[bpy.types.Object]) -> Mesh:
    verts: list[Vector] = []
    faces: list[tuple[int, ...]] = []
    for ob in objects:
        base = len(verts)
        verts += [ob.matrix_world @ v.co for v in ob.data.vertices]
        faces += [tuple(base + i for i in p.vertices) for p in ob.data.polygons]
    return verts, faces


def solid(group: str, skip: Sequence[str] = ("Decals",)) -> Mesh:
    return gather(o for o in bpy.data.collections[group].objects if not o.name.endswith(tuple(skip)))


def tree(mesh: Mesh, matrix: Matrix = Matrix.Identity(4)) -> BVHTree:
    return BVHTree.FromPolygons([matrix @ v for v in mesh[0]], mesh[1])


def read_launches(path: str) -> list[list[Poses]]:
    """The three launches, tick by tick, turned from the game's row matrices and axes to Blender's."""
    launches: list[list[Poses]] = [[], [], []]
    with open(path, encoding="utf-8") as lines:
        for line in lines:
            bay_number, tick, part, *numbers = line.split()
            ticks = launches[int(bay_number) - 1]
            if int(tick) == len(ticks):
                ticks.append({})
            n = [float(v) for v in numbers]
            place = Matrix((*(n[i:i + 3] + [0.0] for i in (0, 3, 6)), n[9:] + [1.0])).transposed()
            ticks[int(tick)][part] = FROM_GAME @ place @ FROM_GAME.inverted()
    return launches


class Drone:
    """The drone's solid parts, posed by how far the wings are folded and the stabilizers laid flat."""

    def __init__(self) -> None:
        self.body = solid("Drone_Body")
        self.wing = solid("Drone_Wing")
        self.fin = solid("Drone_Fin")

    def pose(self, matrix: Matrix, fold_deg: float, flat: float) -> dict[str, BVHTree]:
        fold = drone.fold_matrix(fold_deg)
        fin = fold @ drone.fin_matrix(flat)
        mirror = drone.MIRROR
        return {"body": tree(self.body, matrix), "right wing": tree(self.wing, matrix @ fold),
                "left wing": tree(self.wing, matrix @ mirror @ fold), "right fin": tree(self.fin, matrix @ fin),
                "left fin": tree(self.fin, matrix @ mirror @ fin)}


def flying(ticks: list[Poses]) -> int:
    """The last tick before the drone is swapped for the flying one, with everything open."""
    return max(i for i, places in enumerate(ticks) if any(name.startswith("drone_") and places[name].translation.y > 5 for name in places))


def posed_drone(craft: Drone, places: Poses, opened: Poses, number: int) -> dict[str, BVHTree]:
    """The drone's parts as one tick has them; the open drone tells where each part sits on the body."""
    body = opened[f"drone_{number}"]

    def moved(part: str) -> Matrix:
        return places[f"{part}{number}"] @ opened[f"{part}{number}"].inverted() @ body

    mirror = drone.MIRROR
    return {"body": tree(craft.body, places[f"drone_{number}"]), "right wing": tree(craft.wing, moved("wing_r")),
            "left wing": tree(craft.wing, moved("wing_l") @ mirror), "right fin": tree(craft.fin, moved("fin_r")),
            "left fin": tree(craft.fin, moved("fin_l") @ mirror)}


def check_export(ticks: list[Poses], number: int, slot: bay.Slot) -> list[str]:
    """The exported parts at rest against the build: body, folded wings, flat stabilizers and sled."""
    rest, opened = ticks[0], ticks[flying(ticks)]
    body = opened[f"drone_{number}"]
    fold, mirror = drone.fold_matrix(drone.FOLD_DEG), drone.MIRROR
    fin = fold @ drone.fin_matrix(1.0)
    wanted = {"drone_": slot.matrix, "sled_": slot.matrix, "wing_r": slot.matrix @ fold, "wing_l": slot.matrix @ mirror @ fold @ mirror,
              "fin_r": slot.matrix @ fin, "fin_l": slot.matrix @ mirror @ fin @ mirror}
    found = []
    for part, want in wanted.items():
        have = rest[f"{part}{number}"]
        if part[:4] in ("wing", "fin_"):
            have = have @ opened[f"{part}{number}"].inverted() @ body
        off = max((have @ Vector(p) - want @ Vector(p)).length for p in ((0, 0, 0), (2.8, 0, 0), (-2.8, 0, 0), (0, 2, 0)))
        if off > MATCH:
            found.append(f"{part}{number} is {off * 1000:.1f} mm off")
    return found


def touches(a: dict[str, BVHTree], b: dict[str, BVHTree]) -> list[str]:
    return [f"{n} on {m}" for n, s in a.items() for m, t in b.items() if s.overlap(t)]


def without_pins(wing: Mesh) -> Mesh:
    """The outer wing less its lock pins: what lies ahead of the hinge and reaches in over the fold."""
    verts, faces = wing
    ahead, fold = drone_hinge.STOP + 0.05, drone.FOLD_X * drone.HALF_SPAN
    pins = {i for i, v in enumerate(verts) if v.y > ahead and v.x < fold + drone.GAP / 2}
    return verts, [f for f in faces if not pins.intersection(f)]


def check_fold(craft: Drone) -> list[str]:
    """Wings with their half of the hinge, and the stabilizers that stand up with them, against the body and each other."""
    found, locked = [], Drone()
    locked.wing = without_pins(craft.wing)
    for fold in (*range(0, int(drone.FOLD_DEG), 5), drone.FOLD_DEG):
        moving = (craft if fold > PINS_OUT_DEG else locked).pose(Matrix.Identity(4), fold, fold / drone.FOLD_DEG)
        body = {"body": moving.pop("body")}
        found += [f"fold {fold}: {hit}" for hit in touches(moving, body)]
        found += [f"fold {fold}: {a} on {b}" for a, b in (("right wing", "left wing"), ("right fin", "left fin"), ("right wing", "left fin")) if moving[a].overlap(moving[b])]
    return found


def check_gun() -> list[str]:
    """The turret through its full swing, the gun level and tilted down, against everything fixed."""
    moving = {name: gather([bpy.data.objects[name]]) for name in ("Drone_Body_Gun", "Drone_Body_Cradle")}
    fixed = {o.name: tree(gather([o])) for o in bpy.data.collections["Drone_Body"].objects
             if o.name not in moving and "Decals" not in o.name}
    axis = drone.TURRET
    found = []
    for deg in range(-drone.GUN_SWING_DEG, drone.GUN_SWING_DEG + 1, 5):
        turn = Matrix.Translation(axis) @ Matrix.Rotation(math.radians(deg), 4, 'Z') @ Matrix.Translation(-axis)
        posed = {"yoke": tree(moving["Drone_Body_Gun"], turn)}
        dip = 0 if abs(deg) <= drone.GUN_LEVEL_DEG else drone.GUN_DIP_DEG
        for down in (dip, *range(20, drone.GUN_DOWN_DEG + 1, 25)):
            posed[f"gun {down} down"] = tree(moving["Drone_Body_Cradle"], turn @ tilt_matrix(down))
        found += [f"{deg} degrees: {hit}" for hit in touches(posed, fixed)]
    return found


def check_tilt() -> list[str]:
    """The gun tilting between its arms and under the crown; the rams, which follow the gun, stand ahead of these."""
    verts, faces = gather([bpy.data.objects["Drone_Body_Gun"]])
    rams_from = drone.TURRET.y + 0.055
    yoke = {"yoke": tree((verts, [f for f in faces if sum(verts[i].y for i in f) / len(f) < rams_from]))}
    gun = gather([bpy.data.objects["Drone_Body_Cradle"]])
    return [hit for down in range(0, drone.GUN_DOWN_DEG + 1, 5)
            for hit in touches({f"gun {down} down": tree(gun, tilt_matrix(down))}, yoke)]


def check_doors(parked: dict[str, dict[str, BVHTree]]) -> list[str]:
    """The latch letting go, then each door from shut to open against the shell, the room, the parked drones and the other door."""
    fixed = {"shell": tree(solid("Bay", ("Decals", "Room"))),
             "room": tree(solid("Bay", OUTSIDE))}
    fixed |= {f"{n} {k}": t for n, parts in parked.items() for k, t in parts.items()}
    doors = {True: solid("Door_Upper"), False: solid("Door_Lower", ("Decals", "Latch"))}
    latch, plate = gather([bpy.data.objects["Door_Lower_Latch"]]), gather([bpy.data.objects["Door_Lower_Door"]])
    still = {"upper door": tree(doors[True]), "lower door": tree(plate)}
    found = [f"latch turned {turn}: {hit}" for turn in range(0, int(bay_doors.RELEASED_DEG) + 1, 5)
             for hit in touches({"latch": tree(latch, bay_doors.latch_matrix(turn))}, still)]
    for deg in range(0, 91, 3):
        lower = bay.door_matrix(False, deg)
        poses = ([bay_doors.RELEASED_DEG] if deg <= LATCH_BACK_DEG[1] else []) + ([0.0] if deg >= LATCH_BACK_DEG[0] else [])
        swung = {"lower door": tree(doors[False], lower)} | {f"latch turned {turn:.0f}": tree(latch, lower @ bay_doors.latch_matrix(turn)) for turn in poses}
        found += [f"{deg} degrees: {hit}" for hit in touches(swung, {"upper door": tree(doors[True], bay.door_matrix(True, deg))})]
    for upper, mesh in doors.items():
        for deg in range(0, 91, 3):
            swung = {("upper" if upper else "lower"): tree(mesh, bay.door_matrix(upper, deg))}
            found += [f"{deg} degrees: {hit}" for hit in touches(swung, fixed)]
    return found


def bay_trees() -> dict[str, BVHTree]:
    """Shell, room and the doors standing open."""
    trees = {"shell": tree(solid("Bay", ("Decals", "Room")))}
    for name, upper in (("Door_Upper", True), ("Door_Lower", False)):
        trees[name] = tree(solid(name), bay.door_matrix(upper, 90))
    trees["room"] = tree(solid("Bay", OUTSIDE))
    return trees


def main() -> int:
    craft, launches = Drone(), read_launches(sys.argv[sys.argv.index("--") + 1])
    results = {"wings against the body": check_fold(craft), f"gun through {2 * drone.GUN_SWING_DEG} degrees, tilting to {drone.GUN_DOWN_DEG} down": check_gun(),
               "gun tilting in its yoke": check_tilt()}
    walls, sled = bay_trees(), solid("Sled")
    parked = {s.name: craft.pose(s.matrix, drone.FOLD_DEG, 1.0) for s in bay.SLOTS}
    names = list(parked)
    results["parked drones against each other"] = [
        f"{a}/{b}: {hit}" for i, a in enumerate(names) for b in names[i + 1:] for hit in touches(parked[a], parked[b])]
    results["parked drones against the bay"] = [f"{a}: {hit}" for a in names for hit in touches(parked[a], walls)]
    results["parked sleds against the bay"] = [f"{s.name}: {hit}" for s in bay.SLOTS for hit in touches({"sled": tree(sled, s.matrix)}, {**walls, **parked[s.name]})]
    results["doors swinging"] = check_doors(parked)
    waiting = list(names)
    for number, (slot, ticks) in enumerate(zip(bay.SLOTS, launches), 1):
        waiting.remove(slot.name)
        results[f"{slot.name}, exported parts against the build"] = check_export(ticks, number, slot)
        others = {f"{n} {k}": t for n in waiting for k, t in parked[n].items()}
        gone, found = flying(ticks), []
        for tick in (*range(0, len(ticks), TICK_STEP), gone):
            places = ticks[tick]
            carried = {"sled": tree(sled, places[f"sled_{number}"])}
            posed = posed_drone(craft, places, ticks[gone], number) if tick <= gone else {}
            found += [f"tick {tick}: {hit}" for hit in touches(posed, {**walls, **others, **carried}) + touches(carried, {**walls, **others})]
        results[f"{slot.name} sliding out"] = found
    for check, found in results.items():
        print(f"CLEAR {check}" if not found else f"TOUCH {check}: {len(found)}, first {found[:4]}")
    return 1 if any(results.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
