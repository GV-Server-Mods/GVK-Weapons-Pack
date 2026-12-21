"""Give the Artemis the Anubis's gun (hub GVK-Settings#883): everything of the Anubis above its cone pedestal except
the radome, its arm and fixings (the owner, 2026-12-19: "literally everything except for the radome and its arm and
fixings"), on the Artemis's own bottom bracket, control panel, ammo hatch, bottom port and dummies.

1. Build the Anubis's gun alone: no radome, so no line is cut under its mount, and no buried-face cull.

    set ANUBIS_ARTEMIS_GUN=1 & set ANUBIS_BLEND=<work>/G.blend & blender -b --python builders/build_all.py

2. Keep the gun's parts of that build (the turning and pitching parts less the cone, turning plate and their
   decals, plus the drum's channel floor), lowered by Z_BORE back to the Artemis's height, each part's two decal
   halves joined again:

    blender -b <work>/G.blend --python tools/artemis_from_anubis.py -- gun <work>/G2.blend

3. Put them on the Artemis: its gun parts, the breech saddle post's bolts and its gun decals go (its pedestal's
   decals stay), the Anubis's parts come in under its root, each decal part joined into the Artemis's object of
   that name, and the whole block is culled as one part (builders/cull.py):

    blender -b ArtemisRailgun_before_freeze.blend --python tools/artemis_from_anubis.py -- assemble <work>/G2.blend
        <reference>/artemis-railgun/ArtemisRailgun_v2_before_freeze.blend

The Anubis's pod stays where the Anubis has it, on the left drum half (the owner: "just reuse the apollo one and keep
it in the apollo spot"). The Artemis's finalize script (its branch, tools/finalize_production.py) takes it from there.
"""
import os
import sys

import bmesh
import bpy
from mathutils import Matrix

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "builders"))
from common import Z_BORE  # noqa: E402
from cull import cull_buried  # noqa: E402
from import_gun import AZ, DECALS, ELEV, PEDESTAL_Z, _keep_faces  # noqa: E402

GUN_PARTS = ("subpart_AnubisAzimuth", "subpart_AnubisElevation")
ANUBIS_ONLY = ("Az_", "Base_", "Helper_", "Decals_Plate", "Decals_Rotor", "Decals_Pit", "Decals_Gear",
               "Decals_ConeClamps", "Decals_Radome")
ANUBIS_KEPT = {"Az_ChannelFloor"}           # the drum's closed floor under the breech, which hangs on its trunnions
ARTEMIS_OWN = {"AmmoHatch_L_section_1"}     # the same mesh in both; the Artemis's own is wired to its detector
ARTEMIS_ROOT = "GVK_ArtemisRailgun"
ARTEMIS_GUN = [n for n in ELEV + AZ if n not in ARTEMIS_OWN] + ["Receiver_LockdownBolts"]


def in_gun(ob: bpy.types.Object) -> bool:
    p = ob.parent
    while p is not None and p.name not in GUN_PARTS:
        p = p.parent
    return p is not None


def kept(ob: bpy.types.Object) -> bool:
    if ob.type != 'MESH' or ob.hide_render or ob.name in ARTEMIS_OWN or not in_gun(ob):
        return False
    return ob.name in ANUBIS_KEPT or not ob.name.startswith(ANUBIS_ONLY)


def join(objects: list[bpy.types.Object], name: str) -> bpy.types.Object:
    """objects joined into the first, which takes name."""
    first = objects[0]
    if len(objects) > 1:
        bpy.context.view_layer.update()
        for ob in bpy.context.view_layer.objects:
            ob.select_set(ob in objects)
        bpy.context.view_layer.objects.active = first
        faces = sum(len(o.data.polygons) for o in objects)
        with bpy.context.temp_override(active_object=first, object=first, selected_objects=objects,
                                       selected_editable_objects=objects):
            bpy.ops.object.join()
        if len(first.data.polygons) != faces:
            raise RuntimeError("join into %s kept %d of %d faces" % (first.name, len(first.data.polygons), faces))
    first.name = name
    first.data.name = name
    return first


def gun(out: str) -> None:
    bpy.context.view_layer.update()
    keep = [o for o in bpy.data.objects if kept(o)]
    lower = Matrix.Translation((0.0, 0.0, -Z_BORE))
    worlds = {o.name: o.matrix_world.copy() for o in keep}
    for ob in keep:
        ob.parent = None
        ob.matrix_world = lower @ worlds[ob.name]
    for ob in [o for o in bpy.data.objects if o not in keep]:
        bpy.data.objects.remove(ob, do_unlink=True)
    for base in DECALS:
        halves = [bpy.data.objects[base + s] for s in ("_Az", "_El") if base + s in bpy.data.objects]
        if halves:
            join(halves, base)
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=False, do_recursive=True)
    names = sorted(o.name for o in bpy.data.objects)
    print("ARTEMIS gun %d objects: %s" % (len(names), names))
    bpy.ops.wm.save_as_mainfile(filepath=out, relative_remap=True)


def drop_hidden_trim() -> int:
    """Drop the pedestal trim's bottom faces lying 1 mm inside the base's bottom (a flush pair in zfight_scan)."""
    base, trim = bpy.data.objects["Pedestal_Base"], bpy.data.objects["Pedestal_TrimAndLugs"]
    floor = min((base.matrix_world @ v.co).z for v in base.data.vertices)
    bm = bmesh.new()
    bm.from_mesh(trim.data)
    mw, rot = trim.matrix_world, trim.matrix_world.to_3x3()
    hidden = [f for f in bm.faces
              if (rot @ f.normal).normalized().z < -0.99 and floor < (mw @ f.calc_center_median()).z <= floor + 0.0015]
    bmesh.ops.delete(bm, geom=hidden, context='FACES')
    bm.to_mesh(trim.data)
    bm.free()
    return len(hidden)


def assemble(gun_blend: str, out: str) -> None:
    root = bpy.data.objects[ARTEMIS_ROOT]
    main = root.users_collection[0]
    for name in ARTEMIS_GUN:
        bpy.data.objects.remove(bpy.data.objects[name], do_unlink=True)
    pedestal = {n: _keep_faces(bpy.data.objects[n], lambda c: c.z <= PEDESTAL_Z) for n in DECALS}
    print("ARTEMIS pedestal decal faces kept %s" % pedestal)
    with bpy.data.libraries.load(gun_blend, link=False) as (src, dst):
        names = list(src.objects)
        dst.objects = list(names)       # the load swaps each name in this list for its object
    arrived = dict(zip(names, dst.objects))
    for ob in arrived.values():
        main.objects.link(ob)
        world = ob.matrix_basis.copy()  # gun() leaves no parents; appended matrix_world reads identity till evaluated
        ob.parent = root
        ob.matrix_parent_inverse = root.matrix_world.inverted()
        ob.matrix_world = world
    for n in DECALS:
        own = bpy.data.objects[n]
        if n not in arrived:
            continue
        if len(own.data.polygons) == 0:
            bpy.data.objects.remove(own, do_unlink=True)
            join([arrived[n]], n)
        else:
            join([own, arrived[n]], n)
    bpy.context.view_layer.update()
    cut = cull_buried(main)
    print("ARTEMIS buried tris cut %d %s" % (sum(cut.values()), cut))
    print("ARTEMIS hidden trim faces dropped %d" % drop_hidden_trim())   # after the cull, which needs the trim closed
    meshes = [o for o in main.all_objects if o.type == 'MESH' and not o.hide_render]
    tris = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in meshes)
    print("ARTEMIS %d meshes, %d triangles" % (len(meshes), tris))
    bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=False, do_recursive=True)
    bpy.ops.wm.save_as_mainfile(filepath=out, relative_remap=True)
    print("ARTEMIS saved", out)


def main() -> None:
    args = sys.argv[sys.argv.index("--") + 1:]
    if args[0] == "gun":
        gun(args[1])
    elif args[0] == "assemble":
        assemble(args[1], args[2])
    else:
        raise SystemExit("usage: -- gun <out.blend> | -- assemble <gun.blend> <out.blend>")


main()
