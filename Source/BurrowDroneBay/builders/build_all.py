"""Build the drone bay and its drone into one .blend, doors closed and drones parked.

    blender -b --factory-startup --python build_all.py -- <out>.blend

Collections: Bay, Door_Upper, Door_Lower, Sled (one, in the drone's own space), Drone_Body, Drone_Wing and Drone_Fin
(the right-hand ones, open; the split into game models mirrors and folds them), and Carton, the loose drone's cardboard box.
"""
import os
import sys
from functools import partial

import bmesh
import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bay_doors  # noqa: E402
import bay_room  # noqa: E402
import bay_shell  # noqa: E402
import carton  # noqa: E402
import cleanup  # noqa: E402
import common  # noqa: E402
import decals  # noqa: E402
import drone  # noqa: E402
import finish  # noqa: E402

MATERIALS = (common.GLASS, common.HULL, common.UNDER, common.GUN, common.BLACK, common.PAINT, common.MILITARY, common.RUBBER,
             common.PLASTIC, common.STEEL, "Atlas1", "Atlas2", "Atlas3_Colorable", "Atlas3_Chrome", "Atlas3_Darker", "Atlas4_Colorable", "Atlas4_Chrome", "Atlas4_Darker",
             "Atlas4_VeryDark", common.YELLOW, "Metal_Shiny", "Conveyor", "Doodads", "Decals", "ButtonsAtlas_Darker", "TextAtlasDark", "TextAtlas", common.LIGHT, "GlassOutside", "GratingMetallic")
BEVELS = {"Gun": 0.004, "Cradle": 0.003, "Nose": 0.005, "Engines": 0.005, "Fittings": 0.005, "Shell": 0.008, "Room": 0.005,
          "Works": 0.004, "Latch": 0.005, "Sled": 0.005}         # the drone's hull and the doors come with their own
READY = ("Kit", "Box", "Flaps", "Tape")          # these bring their own texture mapping
CREASED = {"Drone_Body_Hull": 12.0, "Drone_Wing_Hull": 12.0, "Drone_Body_Nose": 24.0, "Drone_Body_Engines": 12.0}
TEXTURE_SHIFT = {"Nose": 0.52, "Gun": 0.41, "Cradle": 0.67, "Dome": 0.29,         # so the hull's scratches don't run on across them
                 "Room": 0.36}        # its long dashed scratch lies on a frame, not across a station


def new_collection(name: str) -> bpy.types.Collection:
    collection = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(collection)
    return collection


def place(parts: dict[str, common.Part], group: str) -> bpy.types.Collection:
    """Make one object per part in the collection of the group's name."""
    collection = bpy.data.collections.get(group) or new_collection(group)
    for kind, part in parts.items():
        name = f"{group}_{kind}"
        ready_uv = kind.endswith("Decals") or kind in READY
        if kind.endswith("Decals"):
            decals.weld(part)
        finish.make_object(part, name, collection, bevel=BEVELS.get(kind, 0.0), smooth_deg=CREASED.get(name, finish.SMOOTH_DEG),
                           uv=None if ready_uv else partial(finish.box_uv, shift=TEXTURE_SHIFT.get(kind, 0.13)))
    return collection


def skin(name: str) -> tuple[bmesh.types.BMesh, list[str]]:
    """A finished object's faces, for lines to follow, and the names of its materials."""
    bm, mesh = bmesh.new(), bpy.data.objects[name].data
    bm.from_mesh(mesh)
    return bm, [m.name for m in mesh.materials]


def build() -> None:
    common.link_materials(MATERIALS)
    room, room_marks = bay_room.build_room()
    box = place({"Shell": bay_shell.build_shell(), "Plates": bay_shell.build_plates(), "Works": bay_shell.build_works(), "Kit": bay_shell.build_kit(),
                 "Room": room, "RoomDecals": room_marks}, "Bay")
    _trim(box)
    place({"Decals": bay_shell.build_marks(*skin("Bay_Shell"))}, "Bay")
    for name, upper in (("Door_Upper", True), ("Door_Lower", False)):
        _trim(place(bay_doors.build_door(upper), name))
        place({"Decals": bay_doors.build_marks(upper, *skin(f"{name}_Door"))}, name)
    _trim(place({"Sled": bay_room.build_sled()}, "Sled"))
    for name, make in (("Drone_Body", drone.build_body), ("Drone_Wing", drone.build_wing), ("Drone_Fin", drone.build_fin)):
        _trim(place(make(), name))
    carton.material()
    place({"Box": carton.build_body(), "Flaps": carton.build_flaps()}, "Carton")
    place({"Tape": carton.build_tape(*skin("Carton_Box"))}, "Carton")


MOVING = ("Gun", "Cradle", "Latch")     # these turn against the rest of their piece, or look as if they did: neither may hide the other's faces


def _trim(group: bpy.types.Collection) -> None:
    """Drop one piece's hidden faces."""
    solid = [o for o in group.objects if not o.name.endswith(("Decals", "Kit"))]
    fixed = [o for o in solid if not o.name.endswith(MOVING)]
    saved = [cleanup.drop_buried(obs) for obs in (fixed, *([o] for o in solid if o not in fixed))]
    print("BURIED", group.name, saved)


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    build()
    out = sys.argv[sys.argv.index("--") + 1]
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
    total = {c.name: sum(len(p.vertices) - 2 for o in c.objects for p in o.data.polygons)
             for c in bpy.data.collections}
    print("BUILT", total)
