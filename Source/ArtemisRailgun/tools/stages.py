"""Build stages BS1 to BS3 for the Artemis, on the Anubis's stage builder (Source/AnubisTurret/tools/build_stages.py:
cells, real panels closed into plates, frame bars, braces, the buried-face cut, box UVs and shading).

The gun is the Anubis's, lowered by the Anubis's bore height (DZ), so its shells take the Anubis's cuts and cells
moved down by DZ. Every stage keeps the gun's whole outline, the barrel's too: a stage uses Main's collision, so a
stage without its barrel would leave an invisible wall in front of it (se-dev-blender block-scenes.md).

- BS1 foundation: the pedestal with its port, the channel floor, the cowls' channel walls and the whole breech on its
  trunnions (it carries the barrel: in the Anubis it goes in with BS2, as its BS1 has no gun; here the yoke shaft's
  faces the breech covers would show as holes without it); the blades' roots and tips, with frames between (a tip
  left as bars read as loose sticks); frames over the cowls, the drum core and the capacitor boxes. Inside: the ammo
  trunk from the port up to the yoke, an ammo box behind the ammo hatch with its feed into the trunk, a circuit rack
  in the other cowl, empty capacitor cans.
- BS2 structure: more plating and braces; the blades plated but one band behind the tip.
- BS3 fit-out: shells real but for two cowl hatches (the deck under the sight is plated); capacitors in; the sensor
  pod's housing and yoke, trim.

`capture` reads Main before the LODs are built; `build` fills the BS collections, each stage with the muzzle and
scope empties and LOD1 to LOD3 at the gun's distances (`turret_lods.build_stage_lods`).
"""
import math
import os
import sys
from typing import Callable

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

ANUBIS = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "AnubisTurret")
for sub in ("tools", "builders"):
    if os.path.join(ANUBIS, sub) not in sys.path:
        sys.path.append(os.path.join(ANUBIS, sub))
import build_stages as core  # noqa: E402
import turret_lods  # noqa: E402

DZ = -0.43                      # the Anubis's Z_BORE: its gun stands this much higher
AXIS = Vector((0.0, 2.5, 0.0))  # the drum's centre line, as the Anubis's turning axis
# A bar is moved back inside this box (core.into_block): the block's, but as wide as the finished model, whose
# drum and trim stand 13 cm past the cell's sides.
core.INSIDE = Vector((1.376, 6.25, 1.25)) - Vector((0.004,) * 3)
DUMMIES = ("muzzle_projectile_1", "scope")
Face = bmesh.types.BMFace
Key = tuple
Shells = list[tuple[core.Shell, dict[int, core.Look]]]


def capture(main: bpy.types.Collection) -> core.Proxies:
    """Main's parts but the decals, in block space, the detailed ones collapsed to core.DETAIL, with a BVH tree each."""
    dg = bpy.context.evaluated_depsgraph_get()
    proxies = core.Proxies()
    scene = next(sc for sc in bpy.data.scenes if sc.seut.sceneType == 'mainScene')
    for ob in list(main.all_objects):       # decimate adds and removes objects: never iterate the live list
        if ob.type != 'MESH' or ob.hide_render:
            continue
        mats = [m for m in ob.data.materials if m]
        if mats and all(getattr(m.seut, "technique", "") in core.DECALS for m in mats):
            continue
        bm = core.evaluated(ob, dg)
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=0.0005)
        bm.normal_update()
        core.smooth_by_angle(bm)
        part = turret_lods.Part(ob.name, bm, [], False)
        if core.tri(bm) >= core.DETAIL_FROM and turret_lods.needs_decimation(part):
            turret_lods.decimate(part, core.DETAIL, None, scene)
            part.bm.normal_update()
        proxies.parts[ob.name] = part.bm
        proxies.trees[ob.name] = BVHTree.FromBMesh(part.bm)
    return proxies


# ---------------------------------------------------------------- the shells and how each stage shows them

COWL_LEVELS = [z + DZ for z in (-0.55, 0.15, 0.88)]
CORE_LEVEL = 0.06 + DZ
PRONG_STATIONS = [3.64, 4.41, 5.20, 5.98]
BARREL_STATIONS = [-5.0, -3.8, -2.6, -1.4]


def cowl_cell(f: Face) -> Key:
    """Side, top deck, height band, angle band, channel wall (core.cowl_cell, moved down by DZ)."""
    c = core.centroid(f)
    phi = math.degrees(math.atan2(c.y - AXIS.y, abs(c.x)))
    channel = abs(f.normal.x) > 0.9 and abs(abs(c.x) - 0.54) < 0.01
    top = f.normal.z > 0.8 and c.z > 0.8 + DZ
    return core.side(c.x), top, core.band(c.z, COWL_LEVELS), core.band(phi, [-30.0, 0.0, 30.0]), channel


def prong_cell(f: Face) -> Key:
    """Side, length band, which face of the box (core.prong_cell, moved down by DZ)."""
    c, n = core.centroid(f), f.normal
    big = max(range(3), key=lambda i: abs(n[i]))
    x_face = "outer" if abs(c.x) > 1.22 else ("inner" if abs(c.x) < 0.57 else "slot")
    z_face = "top" if c.z > 0.6 + DZ else ("bottom" if c.z < 0.25 + DZ else "slot")
    return core.side(c.x), core.band(c.y, PRONG_STATIONS), (x_face, "end", z_face)[big]


def shells() -> Shells:
    hatches_cowl = {(1, False, 2, 1, False), (-1, False, 1, 2, False)}
    return [
        (core.Shell("Receiver_Cowls", core.meridians(AXIS, [0, 30, -30]) + core.levels(COWL_LEVELS), cowl_cell), {
            1: core.Look(lambda k: k[4] or (not k[1] and (k[2] == 0 or (k[2] == 1 and k[3] == 3)))),
            2: core.Look(lambda k: k[4] or (not k[1] and (k[2] in (0, 1) or (k[2] == 2 and k[3] in (0, 3)))),
                         lambda k: 1 if not k[1] and k[2] == 2 else 0),
            3: core.Look(lambda k: k not in hatches_cowl)}),   # the deck the sight stands on is plated
        (core.Shell("Receiver_Core", core.levels([CORE_LEVEL]) + core.stations(0, [-0.6, 0.6]),
                    lambda f: (core.band(core.centroid(f).z, [CORE_LEVEL]), core.band(core.centroid(f).x, [-0.6, 0.6]))), {
            1: core.Look(lambda k: False),
            2: core.Look(lambda k: k[0] == 0),
            3: core.ALL}),
        (core.Shell("Prongs_Hull", core.stations(1, PRONG_STATIONS), prong_cell,
                    cap=lambda pts: all(abs(p.y - 2.5) < 0.02 for p in pts), inserts=("Prongs_ShadowCavities",)), {
            1: core.Look(lambda k: k[2] == "bottom"),
            2: core.Look(lambda k: k[2] in ("bottom", "inner") or k[1] == 0,
                         lambda k: 1 if k[2] == "outer" else 0),
            3: core.ALL}),
        (core.Shell("Barrel_ThreeBlades", core.stations(1, BARREL_STATIONS),
                    lambda f: (core.band(core.centroid(f).y, BARREL_STATIONS),), inserts=("Barrel_EmissiveRails",)), {
            1: core.Look(lambda k: k[0] in (0, 4)),     # both ends plated: the frame between is anchored
            2: core.Look(lambda k: k[0] != 1),
            3: core.ALL}),
    ]


BACKED = {"Receiver_SensorHousing"}     # single-sided parts other parts hide when finished
REAL = {
    1: ("Pedestal_Base", "Pedestal_TrimAndLugs", "ConveyorPort_Bottom_section_1", "Az_ChannelFloor",
        "Breech_TrunnionHousings", "Breech_TrunnionAxles", "Breech_YokeShaft", "Breech_GroovedDrum", "Breech_RearCap",
        "Breech_DorsalCore", "Breech_Coupler", "Breech_SabotBore"),
    2: (),
    3: ("Prongs_DrumsAndFins", "Receiver_SensorHousing", "Receiver_SensorYoke", "Receiver_ShinyHardware",
        "Receiver_ArmorTrim"),
}


# ---------------------------------------------------------------- internals: plain shapes the finished gun hides

TRUNK = Vector((AXIS.x, AXIS.y, 0.0))


def trunk(out: bmesh.types.BMesh) -> None:
    """The ammo trunk from the channel floor over the port up to the yoke (the Anubis's top run, moved down)."""
    core.add_duct(out, 2, -0.54 + DZ, -0.10 + DZ, TRUNK, half=0.17, collars=[-0.10 + DZ])
    core.add_frame(out, TRUNK, 0.16, 0.24, -0.54 + DZ, -0.51 + DZ)


def add_flange_x(out: bmesh.types.BMesh, x: float, centre: Vector, inner: float, outer: float,
                 thick: float = 0.03) -> None:
    """A flat square ring across the x axis: a flange where a duct along x passes a wall."""
    x0, x1 = x - thick / 2, x + thick / 2
    cy, cz = centre.y, centre.z
    core.add_box(out, (x0, cy - outer, cz - outer), (x1, cy + outer, cz - inner))
    core.add_box(out, (x0, cy - outer, cz + inner), (x1, cy + outer, cz + outer))
    core.add_box(out, (x0, cy - outer, cz - inner), (x1, cy - inner, cz + inner))
    core.add_box(out, (x0, cy + inner, cz - inner), (x1, cy + outer, cz + inner))


FEED = Vector((0.0, 2.30, -0.80))     # the feed's centre line, along x from the ammo box into the trunk's side


def ammo(out: bmesh.types.BMesh) -> None:
    """The ammo box in the cowl behind the ammo hatch, on two feet, and its feed through the channel wall."""
    for y in (2.00, 2.48):
        core.add_box(out, (0.66, y, -1.03), (1.00, y + 0.08, -0.99))
    core.add_box(out, (0.68, 1.98, -0.99), (0.98, 2.58, -0.40))
    for y in (2.15, 2.40):
        core.add_box(out, (0.66, y, -0.99), (1.00, y + 0.07, -0.38))
    core.add_box(out, (0.72, 2.04, -0.40), (0.94, 2.52, -0.37))
    core.add_duct(out, 0, AXIS.x + 0.17, 0.68, FEED, half=0.075, collars=[0.68], lip=0.012)
    add_flange_x(out, 0.54, FEED, 0.08, 0.14)


def rack(out: bmesh.types.BMesh) -> None:
    """Circuit boards in the cowl on the other side (the Anubis's cowl racks, moved down)."""
    def box(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> None:
        core.add_box(out, (-x1, y0, z0 + DZ), (-x0, y1, z1 + DZ))
    box(0.93, 0.96, 1.95, 3.05, -0.45, -0.03)
    box(0.93, 0.96, 1.95, 2.44, -0.03, 0.55)
    for y in (2.0, 2.94):
        box(0.92, 0.97, y, y + 0.06, -0.63, -0.45)
    for y0, y1, z0, z1 in ((2.05, 2.35, 0.25, 0.45), (2.05, 2.30, 0.02, 0.18), (2.10, 2.60, -0.30, -0.08),
                           (2.70, 2.95, -0.38, -0.15)):
        box(0.96, 1.00, y0, y1, z0, z1)


def cans(out: bmesh.types.BMesh, proxies: core.Proxies) -> None:
    """The capacitor cans, empty, on the slot floors where the drums go in BS3 (core.add_cans, moved down)."""
    drums = proxies.parts["Prongs_DrumsAndFins"]
    for s in (1, -1):
        for y0, y1 in ((3.66, 4.37), (4.45, 5.16), (5.24, 5.95)):
            pts = [v.co for v in drums.verts if s * v.co.x > 0.55 and y0 <= v.co.y <= y1]
            if not pts:
                continue
            cx = (min(p.x for p in pts) + max(p.x for p in pts)) / 2
            cy = (min(p.y for p in pts) + max(p.y for p in pts)) / 2
            core.add_cylinder(out, cx, cy, 0.26, core.SLOT_FLOOR + DZ, 0.70 + DZ, 16, hollow=0.015)


Piece = tuple[str, Callable[[bmesh.types.BMesh], None]]


def internal_pieces(index: int, proxies: core.Proxies) -> list[Piece]:
    """The stage's internals as named builders, so each can be checked against the walls."""
    pieces: list[Piece] = [("trunk", trunk), ("ammo", ammo), ("rack", rack)]
    if index <= 2:
        pieces.append(("cans", lambda o: cans(o, proxies)))
    return pieces


# ---------------------------------------------------------------- assembling a stage

def real_piece(name: str, proxies: core.Proxies) -> bmesh.types.BMesh:
    """A real part as a stage shows it: single-sided ones closed into plates."""
    if name not in BACKED:
        return proxies.parts[name].copy()
    return core.panel(proxies.parts[name])


def stage_shell(index: int, proxies: core.Proxies, counts: dict[str, int]) -> bmesh.types.BMesh:
    """Everything in a stage but the internals: real parts and the framed shells."""
    out = bmesh.new()
    taken: set = set()
    for i in range(1, index + 1):
        for name in REAL[i]:
            piece = real_piece(name, proxies)
            core.append(out, piece)
            piece.free()
    counts["parts"] = core.tri(out)
    for shell, looks in shells():
        if index in looks:
            core.shell_stage(out, shell, looks[index], proxies, taken, counts)
    return out


def stage_bmesh(index: int, proxies: core.Proxies) -> bmesh.types.BMesh:
    counts: dict[str, int] = {}
    out = stage_shell(index, proxies, counts)
    before = core.tri(out)
    for _name, build_piece in internal_pieces(index, proxies):
        build_piece(out)
    counts["internals"] = core.tri(out) - before
    out.normal_update()
    counts["duplicates"] = core.drop_duplicates(out)
    hidden = core.buried(out)
    counts["buried"] = sum(len(f.verts) - 2 for f in hidden)
    bmesh.ops.delete(out, geom=hidden, context='FACES')
    core.box_uv(out)
    bmesh.ops.triangulate(out, faces=out.faces[:])
    out.normal_update()
    core.smooth_by_angle(out, flat_is_sharp=False)
    print("BUILD STAGE BS%d: %d triangles %s" % (index, len(out.faces), counts))
    return out


def add_dummies(col: bpy.types.Collection, parent: bpy.types.Object) -> None:
    """The muzzle and scope empties, as in Main, so WeaponCore finds them while the gun is being built."""
    for name in DUMMIES:
        src = bpy.data.objects[name]
        dummy = bpy.data.objects.new(name, None)
        dummy.empty_display_type, dummy.empty_display_size = src.empty_display_type, src.empty_display_size
        col.objects.link(dummy)
        dummy.parent = parent
        dummy.matrix_world = src.matrix_world.copy()


def build(scene: bpy.types.Scene, proxies: core.Proxies, material: bpy.types.Material) -> None:
    """BS1 to BS3 into scene's BS collections, one mesh each, shaded as the Anubis's stages are."""
    for index in (1, 2, 3):
        col = turret_lods.seut_col(scene, 'bs', index)
        turret_lods.clear(col)
        name = "%s_BS%d" % (scene.seut.subtypeId, index)
        bm = stage_bmesh(index, proxies)
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(material)
        ob = bpy.data.objects.new(name, me)
        col.objects.link(ob)
        turret_lods.shade(ob, scene, from_angle=False)
        add_dummies(col, ob)
        print("BUILD STAGE %s: %d triangles" % (name, len(ob.data.polygons)))
    turret_lods.build_stage_lods(scene, core.box_uv)
