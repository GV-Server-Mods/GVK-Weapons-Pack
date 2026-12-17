# 480 mm APHE shell (`GVK_480mmShell`): design

The item model and icon of the `Ballistics_HeavyCannon` magazine, "*H.Cannon* 480mm APHE", which the Thor and the
Odin fire. It replaces Aryx Weapon Enterprises' `Aryx480mmShell.mwm` and `AWEHurricaneAmmo.dds` (hub
GVK-Settings#876), so Kharak Arsenal's public "480mm APHE Shell" carries no other author's art.

![Side view](hero_side.png)
![Three-quarter rear view](hero_rear34.png)

## Look

A sci-fi finned slug (owner picked concept 2 of four, 2026-12-16), built out as the owner asked: hardened steel nose,
armour rings, swept tail fins, tracer at the base, vanilla materials, seam decals over 3D panels, nothing that reads
low-poly, and the "480MM APHE" stencil. The owner dropped the concept's stabilising ring: "is that round disc on the
fins supposed to be there? doesn't seem very aerodynamic" (2026-12-16), so the four swept fins stand free, like a
long-rod dart's, and the base ends in a slim tracer cup.

| Part | Shape | Material |
|---|---|---|
| Body | 0.36 m across, 64 sides, filleted edges | `PaintedMetal_Darker` |
| Armour rings | aft ring, forward double ring, 0.392 m across | `PaintedMetal_VeryDark` |
| ID band | flush yellow band behind the nose | `PaintedMetal_Yellow` |
| Nose | ogive from 0.372 m to a 28 mm tip, a step at its base | `Metal_Dull` (bare steel) |
| Tail | cone from the body down to a 0.13 m stem, then the tracer cup | `PaintedMetal_Darker`, `PaintedMetal_VeryDark` |
| Fins | four, at 45 degrees to the stencil, swept back, 20 to 12 mm thick, tips 0.233 m from the axis | `PaintedMetal_VeryDark` |
| Tracer | a pellet recessed 16 mm in the cup, under ButtonsAtlas piece 18 (red LED lens) | `ButtonsAtlas_Darker` decal |
| Panel lines | four body meridians, one ring behind the nose, one on the tail cone, one on the nose | `Atlas4_Darker` piece 3, 12 mm |
| Stencil | "480MM APHE" on both sides, 27 mm glyphs, reading nose-right | `TextAtlas` |

- The tracer is a decal because `PaintedMetal_Red` is a DLC material (SEUT W012), which Keen's rules would make the
  item DLC-locked. Items have no emissive state, so the tracer does not glow.
- The meridians run whole between the rings; a ring seam across them would need pointed T-joins.

## Values

- Size 1.40 m long, 0.392 m across the rings (bounding box), 0.466 m across the fin tips; Aryx's shell was
  0.458 x 1.40 m. The axis is the model's Z (Blender +Y), nose forward, centred on the origin.
- LODs: 64, 32, 16 and 12 sides; LOD1 keeps the panel lines and tracer, drops the stencil; LOD2 and LOD3 have no
  decals. Switch at 12, 35 and 70 m (vanilla Artillery Shell, about half the size: 8, 25 and 45).
- Collision: one convex hull round body and fins.
- Main is 23,768 triangles.
- Icon: `Textures\GUI\Icons\ammo\GVK_480mmShell.dds`, 128 px BC7, full colour, Keen's ammo camera from SE Icon Studio's
  overrides (40 up, 145 around), nose to the lower right, 77% fill. SE Icon Studio itself could not be driven without
  taking the owner's screen (no accessibility tree), so it was rendered with se-dev-blender's `icon_render_bg.py`.

## Files

- Model: `Content/Models/GVK_Ammo/GVK_480mmShell.mwm` and `_LOD1` to `_LOD3`.
- Source: `C:\Users\blayl\source\reference\GVK_Weapons\HeavyCannonShell\GVK_480mmShell.blend`, built from scratch by
  `build_shell.py` there (`blender -b --python build_shell.py -- <out.blend> <render dir> <prefix>`); the icon angle is
  set by `icon_angle.py`. Export with se-dev-blender's `export_scenes.py -- GVK_480mmShell --sbc none`.

