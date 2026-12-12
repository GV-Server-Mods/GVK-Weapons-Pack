"""Shared render setup for the Apollo tools: render-only paint, world, lights and a camera. Never saves the .blend."""
import math
import bpy
from mathutils import Vector

PAINT = (0.42, 0.44, 0.46, 1.0)


def _group(material):
    return next((n for n in material.node_tree.nodes if n.type == 'GROUP'), None)


def _tint(material, colour, blend, factor):
    """Mix a colour into the SEUT group's CM Color input."""
    grp = _group(material)
    sock = grp.inputs.get("CM Color") if grp else None
    if not (sock and sock.is_linked):
        return
    nt = material.node_tree
    mix = nt.nodes.new("ShaderNodeMixRGB")
    mix.blend_type = blend
    mix.inputs[0].default_value = factor
    mix.inputs[2].default_value = colour
    nt.links.new(sock.links[0].from_socket, mix.inputs[1])
    nt.links.new(mix.outputs[0], sock)


def paint_for_render():
    """Light grey paint on colorable materials, a matte radome white, lit emissives (local copies only)."""
    for m in list(bpy.data.materials):
        if not m.node_tree:
            continue
        if "Colorable" in m.name:
            lm = m.copy()
            _tint(lm, PAINT, 'MIX', 0.85)
            m.user_remap(lm)
        elif m.name.startswith("PlasticWhite"):
            # no texture in the SEUT library: renders glossy and blown out
            lm = bpy.data.materials.new("render_radome_white")
            lm.use_nodes = True
            bsdf = next(n for n in lm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
            bsdf.inputs["Base Color"].default_value = (0.60, 0.59, 0.55, 1.0)
            bsdf.inputs["Roughness"].default_value = 0.8
            m.user_remap(lm)
        elif m.name.startswith("Emissive"):
            # WeaponCore drives Emissive3 in game; idle cyan here
            lm = m.copy()
            grp = _group(lm)
            if grp and grp.inputs.get("Emission Strength"):
                grp.inputs["Emission Strength"].default_value = 1.8
            if m.name == "Emissive3":
                _tint(lm, (0.55, 0.90, 1.0, 1.0), 'MULTIPLY', 1.0)
            m.user_remap(lm)


def setup_scene(scene, samples=24):
    """EEVEE, transparent film, flat grey world, four suns."""
    r = scene.render
    engines = [e.identifier for e in r.bl_rna.properties['engine'].enum_items]
    r.engine = 'BLENDER_EEVEE' if 'BLENDER_EEVEE' in engines else 'BLENDER_EEVEE_NEXT'
    scene.eevee.taa_render_samples = samples
    r.film_transparent = True
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode = 'RGBA'
    scene.view_settings.view_transform = 'Standard'
    world = bpy.data.worlds.new("apollo_world")
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs[0].default_value = (0.42, 0.45, 0.50, 1.0)
    bg.inputs[1].default_value = 0.9
    scene.world = world
    for name, rot, energy in (("key", (40, 0, 35), 3.2), ("fill", (60, 0, 200), 1.0), ("rim", (75, 0, 120), 0.8),
                              ("side", (72, 0, -90), 1.3)):
        ld = bpy.data.lights.new(name, 'SUN')
        ld.energy = energy
        ld.angle = 0.3
        o = bpy.data.objects.new(name, ld)
        scene.collection.objects.link(o)
        o.rotation_euler = [math.radians(a) for a in rot]


def add_camera(scene):
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
    scene.collection.objects.link(cam)
    scene.camera = cam
    return cam


def shoot_ortho(scene, cam, path, loc, rot_deg, width, height, ppm):
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = max(width, height)
    cam.data.clip_end = 100
    scene.render.resolution_x, scene.render.resolution_y = int(width * ppm), int(height * ppm)
    cam.location = loc
    cam.rotation_euler = [math.radians(a) for a in rot_deg]
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)


def shoot_persp(scene, cam, path, eye, target, lens, size):
    cam.data.type = 'PERSP'
    cam.data.lens = lens
    scene.render.resolution_x, scene.render.resolution_y = size
    cam.location = eye
    cam.rotation_euler = (Vector(target) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler()
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
