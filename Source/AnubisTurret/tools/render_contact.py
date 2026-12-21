"""Show where the pitching gun meets the turning plate, gear ring and pedestal. Never saves the .blend.

    blender.exe -b AnubisTurret.blend --python render_contact.py -- <out_dir> [--max 45]

Finds the first contact angle (0.1 degree steps), then renders a side view and a three-quarter view at the last
clear angle, at first contact and at --max. The turret is cut away on the gun's left (x > 0) so the breech shows;
the turning plate, gear ring and pedestal are drawn as plain solids cut on the centre line, and the gun is painted
red where it is inside them. Two last images cut the pit the gun's rear end sweeps out. Numbers go to contact.json
(compose_contact.py puts the images on one labelled sheet).
"""
import json
import math
import os
import sys
import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "builders"))
from build_base import ped_ring
from common import AXIS_Y, BASE_TOP, GEAR_TOP, PED_TOP, ROTOR_BOTTOM, ROTOR_TOP, add_cyl, loft_loops
from render_common import add_camera, paint_for_render, setup_scene, shoot_ortho, shoot_persp

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0]
MAX_DEG = float(argv[argv.index("--max") + 1]) if "--max" in argv else 45.0
CLEAR_DEG = 20.0
PLATE_R, GEAR_R = 1.235, 1.32                 # turning plate and gear ring radii
PED_HEAD_R, PED_FOOT_R = 1.31, 1.725          # pedestal apothems along the gun (top, foot)
RED = (1.0, 0.03, 0.02, 1.0)

sc = bpy.context.scene
os.makedirs(OUT, exist_ok=True)
el = bpy.data.objects["subpart_AnubisElevation"]
pivot = el.matrix_world.translation.copy()
dg = bpy.context.evaluated_depsgraph_get()


def under(o, root):
    while o is not None:
        if o is root:
            return True
        o = o.parent
    return False


def world_mesh(o):
    """World-space vertices and polygons of an object with its modifiers applied."""
    ev = o.evaluated_get(dg)
    me = ev.to_mesh()
    verts = [o.matrix_world @ v.co for v in me.vertices]
    polys = [tuple(p.vertices) for p in me.polygons]
    ev.to_mesh_clear()
    return verts, polys


def pitch(deg):
    return Matrix.Translation(pivot) @ Matrix.Rotation(math.radians(-deg), 4, 'X') @ Matrix.Translation(-pivot)


meshes = [o for o in sc.objects if o.type == 'MESH']
gun = {o.name: world_mesh(o) for o in meshes if under(o, el)}
rest = {o.name: world_mesh(o) for o in meshes if not under(o, el)}
rest_trees = {n: BVHTree.FromPolygons(v, p, epsilon=0.0) for n, (v, p) in rest.items()}


def contacts(deg, skip=frozenset()):
    """(gun object, other object, contact point) for every overlapping pair at this elevation."""
    rot = pitch(deg)
    found = []
    for gname, (verts, polys) in gun.items():
        moved = [rot @ v for v in verts]
        tree = BVHTree.FromPolygons(moved, polys, epsilon=0.0)
        for rname, rtree in rest_trees.items():
            pairs = tree.overlap(rtree)
            if pairs and (gname, rname) not in skip:
                pts = [moved[i] for gi, _ in pairs for i in polys[gi]]
                found.append((gname, rname, sum(pts, Vector()) / len(pts)))
    return found


baseline = frozenset((g, r) for g, r, _ in contacts(0.0))


def first_contact(lo, hi, skip):
    deg = lo
    while deg <= hi:
        hits = contacts(deg, skip)
        if hits:
            return deg, hits
        deg = round(deg + 0.1, 1)
    return None, []


def surface_top(r):
    """Height of the fixed and turning parts under the gun at radius r from the turning axis."""
    if r < PLATE_R:
        return ROTOR_TOP
    if r < GEAR_R:
        return GEAR_TOP
    return min(PED_TOP, PED_TOP - (r - PED_HEAD_R) / (PED_FOOT_R - PED_HEAD_R) * (PED_TOP - BASE_TOP))


def swept_points(lo, hi, step=0.5):
    """(angle, point, radius from the turning axis) for every gun vertex behind the axis, angle by angle."""
    deg = lo
    while deg <= hi + 1e-6:
        rot = pitch(deg)
        for verts, _ in gun.values():
            for v in verts:
                p = rot @ v
                if p.y >= AXIS_Y:
                    yield deg, p, math.hypot(p.x, p.y - AXIS_Y)
        deg = round(deg + step, 2)


def sweep_stats(lo, hi):
    """How deep and how far out the gun goes below the parts under it, over lo..hi degrees."""
    stats = {"depth_below_plate_top": 0.0, "lowest_z": 0.0, "max_radius": 0.0, "half_width": 0.0,
             "raise_to_clear": 0.0, "slot_in_plate_last_clear_deg": None}
    profile = {}       # y bin -> lowest z, for the pit cutter
    slot_blocked = False
    for deg, p, r in swept_points(lo, hi):
        top = surface_top(r)
        # under the turning plate sit the fixed race and gear ring: a slot through the plate ends there
        fixed_top = ROTOR_BOTTOM if r < PLATE_R else top
        if not slot_blocked and p.z < fixed_top:
            slot_blocked = True
            stats["slot_in_plate_last_clear_deg"] = deg - 0.5
        if p.z > top:
            continue
        stats["depth_below_plate_top"] = max(stats["depth_below_plate_top"], ROTOR_TOP - p.z)
        stats["raise_to_clear"] = max(stats["raise_to_clear"], top - p.z)
        stats["lowest_z"] = min(stats["lowest_z"], p.z)
        stats["max_radius"] = max(stats["max_radius"], r)
        stats["half_width"] = max(stats["half_width"], abs(p.x))
        key = round(p.y / 0.05)
        profile[key] = min(profile.get(key, 0.0), p.z)
    return stats, profile


def insert_mix(material, mask_builder, shader_type):
    """Local copy of a material whose surface is mixed with shader_type where the mask is 1."""
    lm = material.copy()
    nt = lm.node_tree
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL' and n.is_active_output)
    surface = out.inputs["Surface"].links[0].from_socket
    mix = nt.nodes.new("ShaderNodeMixShader")
    other = nt.nodes.new(shader_type)
    if shader_type == "ShaderNodeEmission":
        other.inputs["Color"].default_value = RED
        other.inputs["Strength"].default_value = 2.5
    nt.links.new(mask_builder(nt), mix.inputs[0])
    nt.links.new(surface, mix.inputs[1])
    nt.links.new(other.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    return lm


def math_node(nt, op, a, b=None):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    for sock, val in zip(n.inputs, (a, b)):
        if val is None:
            continue
        if isinstance(val, (int, float)):
            sock.default_value = val
        else:
            nt.links.new(val, sock)
    return n.outputs[0]


def position(nt):
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    return sep.outputs


def inside_mask(nt):
    """1 where the point is inside the turning plate, gear ring or pedestal (surface_top as nodes)."""
    x, y, z = position(nt)
    dy = math_node(nt, 'SUBTRACT', y, AXIS_Y)
    r = math_node(nt, 'SQRT', math_node(nt, 'ADD', math_node(nt, 'MULTIPLY', x, x), math_node(nt, 'MULTIPLY', dy, dy)))
    slope = (PED_TOP - BASE_TOP) / (PED_FOOT_R - PED_HEAD_R)
    ped = math_node(nt, 'MINIMUM', PED_TOP,
                    math_node(nt, 'SUBTRACT', PED_TOP, math_node(nt, 'MULTIPLY', math_node(nt, 'SUBTRACT', r, PED_HEAD_R), slope)))
    in_gear = math_node(nt, 'LESS_THAN', r, GEAR_R)
    in_plate = math_node(nt, 'LESS_THAN', r, PLATE_R)
    outer = math_node(nt, 'ADD', math_node(nt, 'MULTIPLY', in_gear, GEAR_TOP),
                      math_node(nt, 'MULTIPLY', math_node(nt, 'SUBTRACT', 1.0, in_gear), ped))
    top = math_node(nt, 'ADD', math_node(nt, 'MULTIPLY', in_plate, ROTOR_TOP),
                    math_node(nt, 'MULTIPLY', math_node(nt, 'SUBTRACT', 1.0, in_plate), outer))
    behind = math_node(nt, 'GREATER_THAN', y, AXIS_Y)
    return math_node(nt, 'MULTIPLY', behind, math_node(nt, 'LESS_THAN', z, top))


def cutaway_mask(nt):
    """1 on the gun's left (x > 0) above the base plate: that half is not drawn."""
    x, _, z = position(nt)
    return math_node(nt, 'MULTIPLY', math_node(nt, 'GREATER_THAN', x, 0.0),
                     math_node(nt, 'GREATER_THAN', z, BASE_TOP + 0.03))


def remap_materials(objects, mask_builder, shader_type, cache):
    for o in objects:
        for slot in o.material_slots:
            m = slot.material
            if m is None or not m.node_tree:
                continue
            if m.name not in cache:
                cache[m.name] = insert_mix(m, mask_builder, shader_type)
            slot.material = cache[m.name]


def add_marker(point):
    """A red ring round the contact point, facing the side camera, with a ball at the point."""
    red = bpy.data.materials.new("contact_marker")
    red.use_nodes = True
    nt = red.node_tree
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = RED
    em.inputs["Strength"].default_value = 3.0
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=0.03)
    ring, inner = ([bm.verts.new((0, r * math.cos(a), r * math.sin(a)))
                    for a in (2 * math.pi * i / 48 for i in range(48))] for r in (0.19, 0.16))
    for i in range(48):
        bm.faces.new((ring[i], ring[(i + 1) % 48], inner[(i + 1) % 48], inner[i]))
    me = bpy.data.meshes.new("contact_marker")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(red)
    o = bpy.data.objects.new("contact_marker", me)
    o.location = (0.62, point.y, point.z)      # just outside the gun, so the ring is never hidden
    sc.collection.objects.link(o)
    return o


def flat_material(name, colour):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    bsdf.inputs["Base Color"].default_value = colour
    bsdf.inputs["Roughness"].default_value = 0.7
    return m


def build_sections(half):
    """Plain solids for the turning plate, bearing race, gear ring and pedestal; cut on the centre line if half."""
    shapes = {
        "Section_TurningPlate": ((0.30, 0.42, 0.60, 1.0), lambda bm: add_cyl(
            bm, PLATE_R, PLATE_R, ROTOR_TOP - ROTOR_BOTTOM, (0, AXIS_Y, (ROTOR_TOP + ROTOR_BOTTOM) / 2), 'Z', 64)),
        "Section_BearingRace": ((0.05, 0.05, 0.05, 1.0), lambda bm: add_cyl(
            bm, PLATE_R - 0.005, PLATE_R - 0.005, ROTOR_BOTTOM - GEAR_TOP, (0, AXIS_Y, (ROTOR_BOTTOM + GEAR_TOP) / 2),
            'Z', 64)),
        "Section_GearRing": ((0.16, 0.16, 0.17, 1.0), lambda bm: add_cyl(
            bm, GEAR_R, GEAR_R, GEAR_TOP - PED_TOP, (0, AXIS_Y, (GEAR_TOP + PED_TOP) / 2), 'Z', 64)),
        "Section_Pedestal": ((0.62, 0.64, 0.66, 1.0), lambda bm: loft_loops(
            bm, [ped_ring(0, BASE_TOP), ped_ring(1, PED_TOP)])),
    }
    made = []
    for name, (colour, build) in shapes.items():
        bm = bmesh.new()
        build(bm)
        if half:
            cut = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0),
                                         plane_no=(1, 0, 0), clear_outer=True)
            bmesh.ops.triangle_fill(bm, edges=[e for e in cut["geom_cut"] if isinstance(e, bmesh.types.BMEdge)],
                                    use_beauty=True)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        me.materials.append(flat_material(name, colour))
        o = bpy.data.objects.new(name, me)
        sc.collection.objects.link(o)
        made.append(o)
    return made


def cut_pit(sections, profile, half_width):
    """Cut the volume the gun's rear end sweeps (plus 5 cm) out of the plate, gear ring and pedestal solids."""
    keys = sorted(profile)
    floor = [(k * 0.05, profile[k] - 0.05) for k in keys]
    pts = [(floor[0][0] - 0.05, ROTOR_TOP + 0.2)] + floor + [(floor[-1][0] + 0.05, floor[-1][1]),
                                                               (floor[-1][0] + 0.05, ROTOR_TOP + 0.2)]
    bm = bmesh.new()
    w = half_width + 0.05
    left = [bm.verts.new((-w, y, z)) for y, z in pts]
    right = [bm.verts.new((w, y, z)) for y, z in pts]
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((left[i], left[j], right[j], right[i]))
    bm.faces.new(left)
    bm.faces.new(list(reversed(right)))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("pit_cutter")
    bm.to_mesh(me)
    bm.free()
    cutter = bpy.data.objects.new("pit_cutter", me)
    sc.collection.objects.link(cutter)
    cutter.hide_render = True
    for o in sections:
        mod = o.modifiers.new("pit", 'BOOLEAN')
        mod.operation = 'DIFFERENCE'
        mod.solver = 'EXACT'
        mod.object = cutter


contact_deg, hits = first_contact(CLEAR_DEG, MAX_DEG, baseline)
bolts = frozenset((g, r) for g in gun for r in rest if "Bolts" in r)
plate_deg, plate_hits = first_contact(contact_deg, MAX_DEG, baseline | bolts)
stats, profile = sweep_stats(CLEAR_DEG, MAX_DEG)
report = {
    "clear_deg": CLEAR_DEG,
    "first_contact_deg": contact_deg,
    "first_contact_pairs": sorted({(g, r) for g, r, _ in hits}),
    "first_contact_without_bolts_deg": plate_deg,
    "first_contact_without_bolts_pairs": sorted({(g, r) for g, r, _ in plate_hits}),
    "max_deg": MAX_DEG,
    "sweep": stats,
    "plate_radius": PLATE_R, "gear_radius": GEAR_R, "plate_top_z": ROTOR_TOP, "plate_bottom_z": ROTOR_BOTTOM,
    "pedestal_top_z": PED_TOP,
}
with open(os.path.join(OUT, "contact.json"), "w") as f:
    json.dump(report, f, indent=1)
print("CONTACT", json.dumps(report))

paint_for_render()
setup_scene(sc, samples=48)
sc.render.film_transparent = False
cam = add_camera(sc)
gun_objects = [o for o in meshes if under(o, el)]
SOLIDS = ("Az_TurningPlate", "Base_BullGear", "Base_BearingRace", "Base_Pedestal")
for o in meshes:
    o.hide_render = o.name.startswith(SOLIDS)
remap_materials(gun_objects, inside_mask, "ShaderNodeEmission", {})
remap_materials([o for o in meshes if o not in gun_objects], cutaway_mask, "ShaderNodeBsdfTransparent", {})
marker = add_marker(sum((p for _, _, p in hits), Vector()) / len(hits))
QUARTER = ((5.2, 8.6, 2.0), (0.0, 3.4, -0.75))


def shoot(tag, deg, show_marker):
    el.rotation_euler.x = math.radians(-deg)
    marker.hide_render = not show_marker
    shoot_ortho(sc, cam, os.path.join(OUT, "contact_%s_side.png" % tag), (20, 3.5, -0.35), (90, 0, 90), 6.2, 4.3, 220)
    shoot_persp(sc, cam, os.path.join(OUT, "contact_%s_quarter.png" % tag), QUARTER[0], QUARTER[1], 50, (1500, 1000))


sections = build_sections(half=True)
shoot("clear", CLEAR_DEG, False)
shoot("first", contact_deg, True)
shoot("max", MAX_DEG, False)
for o in sections:
    bpy.data.objects.remove(o)
cut_pit(build_sections(half=False), profile, stats["half_width"])
marker.hide_render = True
shoot_persp(sc, cam, os.path.join(OUT, "contact_pit_gun.png"), (4.4, 8.4, 3.4), (0.0, 3.5, -1.0), 50, (1500, 1000))
for o in gun_objects:
    o.hide_render = True
shoot_persp(sc, cam, os.path.join(OUT, "contact_pit_empty.png"), (4.4, 8.4, 3.4), (0.0, 3.5, -1.0), 50, (1500, 1000))
print("RENDERED", OUT)
