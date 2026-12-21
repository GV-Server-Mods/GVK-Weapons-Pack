# Griffin missile plume

The rocket flame on the Griffin missiles (Griffin HE and Griffin Straight, `CoreParts/Missiles_LightMissile_Ammo.cs`). It's modelled on air-to-air missiles like the Sidewinder: an orange plume that tapers to a point, with a white-hot core of shock diamonds (hub GVK-Settings#893).

## How it is drawn

- **Two WeaponCore advanced lines** (`AmmoGraphics.AdvancedLines`, `UseModelRotation`) are drawn from the nozzle, z 2.45 m. The missile model's origin is at its nose and the body runs 0 to 2.44 m behind it (+Z = back).
  - **Outer flame:** `MD_GriffinPlume_0..3`, 3.6 m long, `Width` 0.3, colored orange by `Color`. Its tip jitters by up to 0.25 m (`P1RandomOffset`).
  - **Core:** `MD_GriffinShockCore_0..3`, 2.5 m long, `Width` 0.22, colored white-yellow. It has no tip jitter, so the diamonds stay put.
- A line is a camera-facing strip, and its texture runs along it: texture x=0 is at `P0`. `Width` is half the strip's width.
- **Flicker:** each line's `Materials` lists its four frames twice in a row. WeaponCore steps one entry per tick, so each frame shows for 2 ticks. Don't use `DelayBetweenSpawns` for this: it skips drawing the line on those ticks.
- **Smoke:** made of two parts.
  - **The trail:** an `AdvTrails` entry (`WeaponTrail`, `Width` 1, 120 ticks, `ColorFade`) starting at z 5.1 m. It was `Width` 1.5 and 60 ticks; the owner asked for it "thinner and longer" (2026-12-20). The lead-in's `Width` follows it. Every trail segment draws at full width and full color, and WeaponCore can only shrink a trail as it ages, never grow it. So a trail that starts at the nozzle shows a hard square end.
  - **The lead-in:** a smoke line (`MD_GriffinSmokeLeadIn`) from z 2.6 to z 5.1 m, with the trail's `Color` and `Width`. It fades in and widens from nozzle width, and its far end matches `WeaponTrail.dds` across, so the trail joins it without a visible edge. WeaponCore has no age gate for lines, so at launch the lead-in also draws behind the launcher, where the missile hasn't been. At 8 m that showed (owner, 2026-12-20). The owner then asked for a shorter, more aggressive fade, so it is now 2.5 m, reaching full darkness linearly at 70 % of its length (`FULL_AT`). The trail's first segment still leaves a square edge at the launch spot, which fades in about 1 s; WeaponCore has no trail fade-in. Its RGB ramps up with its fade-in, so its faint start adds no reddish haze to what is behind it.
- **Flame light:** the ammo particle `MD_GriffinFlameLight` (`Content/Data/Particles`), at `Offset` z 3 m just behind the nozzle. It's a light-only effect that the owner tuned in Digi's particle editor plugin (2026-12-20).
  - **Values:** a point light with color 1/0.45/0.12, range 20 m (±0.5) and falloff 1. Intensity fades from 0 to 10 over 0.25 s, with ±3 re-rolled every 0.05 s for flicker.
  - **Timing:** `Length` 30 s with `Loop` off. That outlasts the Griffin's 20 s life, and key times are seconds, so the fade plays once. WeaponCore plays the effect only while the missile is on screen (it restarts when the missile comes back on screen), and the effect stops drawing beyond 1,200 m.
  - **Launch smoke:** the owner also turned off the light inside `MD_GriffinLaunchSmoke`, a strong red light at intensity 50.
  - **Tuning:** tune lights in the particle editor in game, not by numbers. Agent-picked values were too bright, with a hard edge, and then too soft.
- **Harpoon torpedo** (`CoreParts/Missiles_Torpedo_Ammos.cs`, owner, 2026-12-20: "same issues and fixes as the griffin", "in the torpedo colors"): the same textures and setup, sized for Keen's `Torpedo_Heavy` model, which is centred on its origin and runs z −2.4 to +2.4, about 0.7 m across.
  - **Flame:** outer flame z 2.45 to 11.05, `Width` 0.65, blue 7/16/24, tip jitter 0.3 m (halved from 0.6, which "wobbles around a bit too much", owner, 2026-12-20); core z 2.45 to 8.05, `Width` 0.47, white-cyan 24/34/40. The first fit (1.6× the Griffin) looked small in game; the owner asked for "longer and wider".
  - **Smoke:** blue glow, color 0.2/0.5/1 with alpha 0.6, 300 ticks, for a sci-fi look (owner, 2026-12-20). The old trail was white (1/1/1); it only looked blue where the old blue tracer and glow particle lit it. A billboard's RGB is fixed light that the sun doesn't change, and the game's eye adaptation scales it: at 0.4/1/2 with alpha 1 it read dark blue against the day sky and too bright at night. Halving the RGB tames the night glow; alpha 0.6 lets 40 % of the sky through, so by day it reads lighter. The lead-in runs z 2.6 to 6.6 with the same color, and the trail starts there, `Width` 1.
  - **Light:** `MD_HarpoonFlameLight` is the owner's Griffin light with color 0.3/0.65/1, at `Offset` z 3. It replaced `MD_BulletGlowBigBlue` (range 50, intensity 200).
- **Why not a tracer:** a WeaponCore tracer starts at the projectile's origin, which is this model's nose, so it ran through the body. A tracer also stretches with speed.

## Textures

- 1024×256 RGBA, BC7, in `Content/Textures/Particles`, about 350 KB each with mipmaps (2.9 MB in all). Raised from 512×64 because, in game, the flame edges and diamonds looked stair-stepped. The noise that wobbles the outline is eased between its points, so the edges have no kinks.
- **How SE blends them** (`Content/Shaders/Transparent/Billboards.hlsl` `CalculateColor`, `OIT/Globals.hlsli`): the pixel is texture × `Color` and is treated as premultiplied. RGB is added as light whatever the alpha; alpha only sets how much background is hidden, and pixels with alpha 0 are skipped.
  - **The flames:** RGB holds the shape, so the glow fades toward the edges and tip. Alpha is the shape × 1.6 (`FLAME_COVERAGE`), so the body hides the sky.
  - **What went wrong before:** round 2 had near-white RGB with the shape only in alpha. Every part of the flame glowed equally, out to a hard outline, and orange light over the visible blue sky showed pink.
  - **The smoke lead-in:** takes its RGB and alpha from `WeaponTrail.dds`, so it matches the trail. Both used to keep RGB full white to the edge with only alpha fading, which showed hard edges in game (owner, 2026-12-20); both now fade RGB to 0 too (`../WeaponTrail/design.md`).
- **Envelope:** a third of the strip wide at the nozzle. It swells to 62 % at 18 % of its length, then tapers to a point at the end.
- **Core:** pinches from nozzle width to a first node, then four diamonds over the first 60 % of the line, about 1.5 m. Each diamond is 10 % longer and 10 % narrower than the one before, and 15 % dimmer. The gaps between diamonds are fully dark, and each diamond dims toward its points. The outer flame's `Color` stays below the core's, so the diamonds stand out (owner, 2026-12-20: "more visible and distinct").
- **Smoke lead-in:** a single frame whose light and coverage are the trail texture's, ramping up with the fade-in.
  - It starts at 11 % of the trail's width with alpha 0. From 70 % of its length on, it is `WeaponTrail.dds`'s own cross-section (RGB and alpha), which the script reads from the file, so it updates if that texture changes: regenerate the lead-in after changing the trail.
  - It's saved without mipmaps (`texconv -m 1`). With mipmaps, at a distance the smaller copies blended the faint start into the end and left a lighter band where the trail joins.

To regenerate (from the repo root):

```
python Source/GriffinPlume/tools/make_plume.py <tmp>
texconv -nologo -f BC7_UNORM -y -o Content/Textures/Particles <tmp>/MD_GriffinPlume_*.png <tmp>/MD_GriffinShockCore_*.png
texconv -nologo -f BC7_UNORM -m 1 -y -o Content/Textures/Particles <tmp>/MD_GriffinSmokeLeadIn.png
```

`texconv` ships with the SE Mod SDK (`Tools/TexturePacking/Tools`). It writes `.DDS`: rename the files to lower-case `.dds` to match the materials. The materials are in `Content/Data/TransparentMaterials.sbc`.

## Tuning

- **Length:** the lines' `P1` z.
- **Thickness:** `Width`.
- **Hue and brightness:** `Color`.
- **Diamond count, spacing and size:** `CELLS` and the factors in `shock_core()`. Then regenerate.
- **Smoke fade-in length:** the lead-in's `P1` z and the trail's `P0` z. Keep the two equal.
