# 480 mm APHE shell (`GVK_480mmShell`, `GVK_480mmProjectile`): design

The round the Thor and the Odin fire: the `Ballistics_HeavyCannon` magazine, "*H.Cannon* 480mm APHE" on Kharak and
"480mm APHE Shell" in Kharak Arsenal (hub GVK-Settings#876). It replaces Aryx Weapon Enterprises' shell and icon, so
Kharak Arsenal carries no other author's art. Files, models, icon and particles are named for 480 mm; only the
server's save-referenced ids keep theirs: the magazine `Ballistics_HeavyCannon`, its blueprint
`006_Ballistics_HeavyCannon` and the ammo definition `Blank_HeavyCannon480mm`. Kharak Arsenal, not yet published, uses
`KharakArsenal_480mmShell` for all three.

![Cartridge, three-quarter view](hero_34.png)
![Cartridge base, three-quarter rear view](hero_base34.png)

## Key decisions

- **Named 480 mm, though the model is sized for the bore.** The Thor's barrel has a 300 mm bore in a 620 mm barrel,
  and the shell is modelled to fit it. The name stays 480mm, as players have called it for years on Discord, so old
  conversations about it can still be searched; the name doesn't need to match the model (owner, 2026-12-23, hub
  GVK-Settings#912, which undid a 2026-12-20 rename). The Odin's four tubes are about 730 mm across and
  share the magazine.
- **Two models, Keen's way.** Like the vanilla Artillery shell, the item is a whole cartridge, a case with the
  projectile seated in it; the case is left behind on firing, so WeaponCore flies the projectile alone
  (`AmmoGraphics.ModelName`). The projectile's widest point, the fins at 0.283 m, fits the 300 mm bore.
- **Keen style, larger and its own.** Proportions, materials and decals follow the vanilla Artillery shell, scaled up
  and reshaped: a bottleneck case with a long shoulder, flush bands framed by seam decals rather than raised rings
  (owner rule: minimal 3D panels, seam decals for the depth).
- **The case shape came from four owner reviews (2026-12-17):** thin case walls and a big shoulder; the shoulder twice
  as long and the body narrower; the body 20% longer; a sci-fi, machined base with concentric features, after the
  vanilla Artillery, Assault Cannon and Railgun bases.

## Cartridge (`GVK_480mmShell`, the item and magazine model)

- 1.65 m long, 0.336 m across the body, 0.348 m across the grip band. The vanilla Artillery shell is 1.08 x 0.22 m.
- Body: 0.66 m from the base to the shoulder, `PaintedMetal_Colorable` (it shows neutral grey as a floating item).
  From the base: the rim, a 23 mm deep extractor groove, two rows of vents, a flush yellow stripe with seams, then a
  dark grip band 6 mm proud, and clip rows below and above it and just below the shoulder.
- Shoulder: 14 cm long, about 11 degrees, from the body down to the neck, with a seam ring at each edge.
- Neck: 0.28 m across and 0.17 m long, a thin sleeve with 5.6 mm of wall showing at the mouth. 0.68 m of the
  projectile stands out of it.
- Base: real geometry for the steps, seam decals for the fine lines. From the centre out:
  - a shiny firing contact, 44 mm across and recessed 4 mm, carrying the vanilla primer decal, in an 8 mm groove;
  - a dark primer collar, 0.096 m across;
  - a ring recessed 7 mm, so the primer housing is 0.13 m across;
  - a bolt track 26 mm wide and 3 mm deep, with six bolt heads;
  - a groove, a 14 mm flush `Metal_Shiny` inlay ring, another groove (the Artillery base's pattern);
  - two seam rings near the rim and one on the collar.

## Projectile (`GVK_480mmProjectile`, the in-flight model)

- 1.10 m long. Body 0.269 m across in `PaintedMetal_VeryDark`; a `Metal_Shiny` driving ring 0.275 m across, 3 mm proud,
  and a flush shiny rib; a flush yellow band behind the nose; every band edge framed by seam decals.
- Nose: a grey ogive in two stages to a `Metal_Shiny` tip cap 55 mm across with a blunt 35 mm face, and four fuze
  slot decals. Tail: four swept fins, tips 0.283 m apart.
- In flight the ammo's tracer, trail and `MD_BulletGlowMedRed` particle still draw with it.

## Values

- Nose at the model's -Z (Blender -Y): WeaponCore poses the model with `MatrixD.CreateWorld(position, direction, up)`
  (`Projectiles.cs:447`), so its Forward, -Z, points along the flight, as on vanilla `Projectile_Missile.mwm`. The
  cartridge follows the same convention.
- `ModelName = "\\Models\\GVK_Ammo\\GVK_480mmProjectile.mwm"`: the leading backslash loads it from the mod
  (WeaponCore `AmmoConstants.cs:1253`). `tests/test_source_pipeline.js` checks that every such path exists.
- LODs: 64, 32, 16 and 12 sides, switching at 12, 35 and 70 m. LOD1 keeps the seams and clips; LOD2 and LOD3 have no
  decals and a flat base.
- Collision: one convex hull for each model.
- The fins have no root faces: those lie inside the body (buried-face cull). The z-fight scan is clean.
- Icon: `Textures\GUI\Icons\ammo\GVK_480mmShell.dds`, 128 px BC7, full colour, SEUT render rotation (-40, 0, -35),
  nose to the lower right, 77% fill, rendered with se-dev-blender's `icon_render_bg.py`.

## Known limits

- The magazine's SBC `Size` is still 0.8 x 0.4 x 0.4 from Aryx's shell.

## Files

- Models: `Content/Models/GVK_Ammo/GVK_480mmShell.mwm`, `GVK_480mmProjectile.mwm` and their `_LOD1` to `_LOD3`.
- Source: `C:\Users\blayl\source\reference\GVK_Weapons\480mmShell\GVK_480mmShell.blend` (two SEUT scenes), built
  from scratch by `build_shell.py` there: `blender -b --python build_shell.py -- <out.blend> <render dir> <prefix>
  [<vanilla LargeCalibreShell.blend>]`. With the vanilla file it renders review shots; `SHELL_HERO`, `SHELL_BASE`,
  `SHELL_FUZE` and `SHELL_BASECMP` render the close-ups instead. `icon_angle.py` sets the icon angle.
- Export: se-dev-blender's `export_scenes.py -- GVK_480mmShell GVK_480mmProjectile --sbc none`.
