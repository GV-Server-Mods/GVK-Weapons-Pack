"""Render the Apollo critic views: orthographic top / side / front framed like the concept sheet, a perspective
3/4 view and a radome-side view. Never saves the .blend.

    blender.exe -b ApolloTurret.blend --python render_views.py -- <out_dir> [--prefix r01] [--elev DEG] [--az DEG]

Top: barrel to the right, gun's left up. Side: from the gun's right (barrel to the right, as on the sheet).
Front: looking into the muzzle. All three at 100 px/m, so they compose into one sheet (compose_sheet.py).
Paintable materials get a light grey-white paint, as on the concept sheet (render-only copies).
"""
import math
import os
import sys
import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = argv[0]
PREFIX = argv[argv.index("--prefix") + 1] if "--prefix" in argv else "view"
ELEV = float(argv[argv.index("--elev") + 1]) if "--elev" in argv else 0.0
AZ = float(argv[argv.index("--az") + 1]) if "--az" in argv else 0.0
ONLY = argv[argv.index("--only") + 1].split(",") if "--only" in argv else None
PPM = 100
PAINT = (0.42, 0.44, 0.46, 1.0)

sc = bpy.context.scene
os.makedirs(OUT, exist_ok=True)

# Pose the turret.
az = bpy.data.objects.get("subpart_ApolloAzimuth")
el = bpy.data.objects.get("subpart_ApolloElevation")
if az:
    az.rotation_euler.z = math.radians(AZ)
if el:
    el.rotation_euler.x = math.radians(-ELEV)     # muzzle toward -Y: negative X rotation raises it

# Paint the colorable materials (local copies, this session only).
for m in list(bpy.data.materials):
    if "Colorable" not in m.name or not m.node_tree:
        continue
    lm = m.copy()
    nt = lm.node_tree
    grp = next((n for n in nt.nodes if n.type == 'GROUP'), None)
    sock = grp.inputs.get("CM Color") if grp else None
    if sock and sock.is_linked:
        src = sock.links[0].from_socket
        mix = nt.nodes.new("ShaderNodeMixRGB")
        mix.blend_type = 'MIX'
        mix.inputs[0].default_value = 0.85
        mix.inputs[2].default_value = PAINT
        nt.links.new(src, mix.inputs[1])
        nt.links.new(mix.outputs[0], sock)
    m.user_remap(lm)

# PlasticWhite has no texture in the SEUT library and renders blown out: give it an off-white.
for m in list(bpy.data.materials):
    if m.name.startswith("PlasticWhite") and m.node_tree:
        lm = m.copy()
        grp = next((n for n in lm.node_tree.nodes if n.type == 'GROUP'), None)
        sock = grp.inputs.get("CM Color") if grp else None
        if sock and sock.is_linked:
            mix = lm.node_tree.nodes.new("ShaderNodeMixRGB")
            mix.blend_type = 'MULTIPLY'
            mix.inputs[0].default_value = 1.0
            mix.inputs[2].default_value = (0.66, 0.65, 0.60, 1.0)
            lm.node_tree.links.new(sock.links[0].from_socket, mix.inputs[1])
            lm.node_tree.links.new(mix.outputs[0], sock)
        elif sock:
            sock.default_value = (0.66, 0.65, 0.60, 1.0)
        m.user_remap(lm)

# Light the emissive strips (WeaponCore drives Emissive3 in game; idle cyan here).
for m in list(bpy.data.materials):
    if m.name.startswith("Emissive") and m.node_tree:
        lm = m.copy()
        grp = next((n for n in lm.node_tree.nodes if n.type == 'GROUP'), None)
        if grp and grp.inputs.get("Emission Strength"):
            grp.inputs["Emission Strength"].default_value = 1.8
        sock = grp.inputs.get("CM Color") if grp else None
        if m.name == "Emissive3" and sock and sock.is_linked:
            mix = lm.node_tree.nodes.new("ShaderNodeMixRGB")
            mix.blend_type = 'MULTIPLY'
            mix.inputs[0].default_value = 1.0
            mix.inputs[2].default_value = (0.55, 0.90, 1.0, 1.0)
            lm.node_tree.links.new(sock.links[0].from_socket, mix.inputs[1])
            lm.node_tree.links.new(mix.outputs[0], sock)
        m.user_remap(lm)

# Render settings.
r = sc.render
r.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in r.bl_rna.properties['engine'].enum_items] \
    else 'BLENDER_EEVEE_NEXT'
sc.eevee.taa_render_samples = 24
r.film_transparent = True
r.image_settings.file_format = 'PNG'
r.image_settings.color_mode = 'RGBA'
sc.view_settings.view_transform = 'Standard'
world = bpy.data.worlds.new("apollo_world")
world.use_nodes = True
bg = next(n for n in world.node_tree.nodes if n.type == 'BACKGROUND')
bg.inputs[0].default_value = (0.42, 0.45, 0.50, 1.0)
bg.inputs[1].default_value = 0.9
sc.world = world


def light(name, rot, energy, kind='SUN', size=0.3):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    if kind == 'SUN':
        ld.angle = size
    o = bpy.data.objects.new(name, ld)
    sc.collection.objects.link(o)
    o.rotation_euler = [math.radians(a) for a in rot]
    return o


light("key", (40, 0, 35), 3.2)
light("fill", (60, 0, 200), 1.0)
light("rim", (75, 0, 120), 0.8)
light("side", (72, 0, -90), 1.3)

cam_d = bpy.data.cameras.new("cam")
cam = bpy.data.objects.new("cam", cam_d)
sc.collection.objects.link(cam)
sc.camera = cam

ORTHO = {   # name: (location, rotation deg, width m, height m)
    "top": ((0, 0, 20), (0, 0, -90), 13.2, 6.0),
    "side": ((-20, 0, -0.65), (90, 0, -90), 13.2, 4.6),
    "front": ((-0.4, -20, -0.65), (90, 0, 0), 6.8, 4.6),
}
PERSP = {   # name: (eye, target, lens)
    "persp": ((12.5, -12.0, 6.0), (0, -0.9, -0.5), 50),
    "radome": ((-9.5, -6.0, 3.2), (-0.8, 1.6, -0.3), 40),
}
for name, (loc, rot, w, h) in ORTHO.items():
    if ONLY and name not in ONLY:
        continue
    cam_d.type = 'ORTHO'
    cam_d.ortho_scale = max(w, h)
    cam_d.clip_end = 100
    r.resolution_x, r.resolution_y = int(w * PPM), int(h * PPM)
    cam.location = loc
    cam.rotation_euler = [math.radians(a) for a in rot]
    r.filepath = os.path.join(OUT, "%s_%s.png" % (PREFIX, name))
    bpy.ops.render.render(write_still=True)
for name, (eye, tgt, lens) in PERSP.items():
    if ONLY and name not in ONLY:
        continue
    cam_d.type = 'PERSP'
    cam_d.lens = lens
    r.resolution_x, r.resolution_y = 1400, 900
    cam.location = eye
    d = Vector(tgt) - Vector(eye)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    r.filepath = os.path.join(OUT, "%s_%s.png" % (PREFIX, name))
    bpy.ops.render.render(write_still=True)
print("RENDERED", OUT, PREFIX)
