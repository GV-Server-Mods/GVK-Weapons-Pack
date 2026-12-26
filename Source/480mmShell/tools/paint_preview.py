"""Show an item's SBC <DefaultColor> paint in Blender the way the game draws it, in memory only.

As a module: apply(objects, rgb) swaps each paintable material for a copy painted with the game's own formula.
As a script, before a render script (it never saves):
    blender -b GVK_480mmShell.blend --python paint_preview.py --python icon_render_bg.py -- <out.png> ...

Formula: ColorToHSVDX11 (MyPhysicalItemDefinition.cs:190), ColorizeGray and RemoveMetalnessFromColoring
(Shaders/Geometry/Materials/PixelUtilsMaterials.hlsli:15, 60), ColorizeHSV (0, 0.8, -0.1)
(MyTextureDebugMultipliers.cs:45).
"""
import colorsys

import bpy
import numpy as np

SCENE = "GVK_480mmShell"
OLIVE_DRAB = (117, 113, 80)            # the magazine's <DefaultColor>; shows as #5d5835 (owner's pick O1, 2026-12-23)
PAINTABLE = ("PaintedMetal_Colorable", "Atlas3_Colorable", "Atlas4_Colorable")
MAX_SIDE = 1024


def _pixels(image):
    width, height = image.size
    data = np.empty(width * height * 4, np.float32)
    image.pixels.foreach_get(data)
    step = max(1, width // MAX_SIDE)
    return data.reshape(height, width, 4)[::step, ::step].copy()


def _to_linear(x):
    return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)


def _to_srgb(x):
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - 0.055)


def painted(material, rgb):
    """A copy of a paintable SEUT material with the paint baked into its colour map."""
    hue, sat, val = colorsys.rgb_to_hsv(*(c / 255 for c in rgb))
    copy = material.copy()
    nodes = {n.name: n for n in copy.node_tree.nodes if n.type == "TEX_IMAGE" and n.image}
    colour_node = nodes["CM"]
    colour, extra = _pixels(colour_node.image), _pixels(nodes["ADD"].image)
    if extra.shape != colour.shape:                       # a 4 x 4 ADD is one flat value
        extra = np.broadcast_to(extra.mean((0, 1)), colour.shape)
    amount = extra[..., 3] * np.clip(1 - np.clip(colour[..., 3] - 0.4, 0, 1) / 0.3, 0, 1)
    value = np.clip(colour[..., :3].max(-1) + (2 * val - 1) - 0.1, 0, 1)
    saturation = float(np.clip((2 * sat - 1) + 0.8, 0, 1))
    paint = value[..., None] * (1 + (np.array(colorsys.hsv_to_rgb(hue, 1, 1)) - 1) * saturation)
    mixed = _to_linear(colour[..., :3]) * (1 - amount[..., None]) + _to_linear(paint) * amount[..., None]
    colour[..., :3] = _to_srgb(mixed)
    image = bpy.data.images.new(material.name + "_painted", colour.shape[1], colour.shape[0], alpha=True)
    image.colorspace_settings.name = "sRGB"
    image.alpha_mode = colour_node.image.alpha_mode
    image.pixels.foreach_set(colour.astype(np.float32).ravel())
    image.pack()
    colour_node.image = image
    return copy


def apply(objects, rgb=OLIVE_DRAB):
    copies = {}
    for ob in objects:
        if ob.type != "MESH":
            continue
        for slot, material in enumerate(ob.data.materials):
            if material and material.name in PAINTABLE:
                if material.name not in copies:
                    copies[material.name] = painted(material, rgb)
                ob.data.materials[slot] = copies[material.name]
    print("PAINTED", sorted(copies))


if __name__ == "__main__":
    apply(bpy.data.scenes[SCENE].objects)
