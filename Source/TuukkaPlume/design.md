# Tuukka flame

The Tuukka heavy missile's exhaust flame (`CoreParts/Missiles_HeavyMissile_Ammos.cs`, hub GVK-Settings#893). The owner asked for a long, bright, white-to-peach solid-motor plume like a real anti-air missile's, with no shock diamonds (2026-12-20). The Griffin's flame is in `../GriffinPlume/design.md`; the shader and WeaponCore rules there apply here too.

## Layout

- **Model:** `mediumMissile01_model.mwm`, z −2.48 to +2.53 (+Z = back), about 0.48 m across. Both flame lines start at z 2.55.
- **Outer flame:** `MD_TuukkaPlume_0..7`, 10 m long (z 2.55 to 12.55), `Width` 1.1, peach 20/10/4.5, no tip jitter (`P1RandomOffset` 0): with the flowing frames, a moving tip "looks bad" (owner, 2026-12-20). The plume fills 0.22 of the strip at the nozzle (about the missile's width) and 0.9 at its widest, 72 % along (about 2 m across).
- **Core:** the same frames, 7.5 m long, `Width` 0.55, white-hot 40/34/26.
- **Smoke and light:** the particle `MD_HeavyMissileSmoke` keeps its launch cloud ("side Smoke": 300 puffs a second for the first 0.1 s), its trail smoke ("Trail_Smoke") and its light. Each Trail_Smoke puff used to start white-hot (emissivity 300, intensity 50), turn orange and then dark grey, so the emitter was both flame and trail. Now a puff starts invisible and fades in to dark grey (0.05, alpha 0.6) by 8 % of its life, about where the line flame ends, so the trail starts behind the flame. Its puff radius is 1.5× the original (0.45 to 1.5 to 2.25 over a puff's life, × the effect's `Scale` 0.5): the original looked "too narrow compared to the new flame" and double "too wide" (owner, 2026-12-20). The puffs are lit by the sun (`Light` on; `Render.hlsl` shades them with the sun, shadow and ambient), and their base color is a very dark grey (0.05); the owner will tune color and lighting in the particle editor once the animation is settled. The particle trail stays because a line trail could start in the wrong spot once WeaponCore lets the nose drift off the flight path (owner, 2026-12-20). In hard turns the puffs spread apart, since they spawn once a tick about 4.5 m apart; in gradual turns they read as one plume. The ammo particle has `DisableCameraCulling = true`: without it WeaponCore stops the effect whenever the missile leaves the screen, so the smoke vanished and restarted each time the player looked away and back (owner, 2026-12-20).

## Flowing texture

The owner liked how the particle flame looked pushed away from the missile rather than placed on it. A line is pinned to the missile, so the motion is in the texture: 8 frames, one per tick, looping every 8 ticks.

- The flame is drawn as fast exhaust: thin streaks along its length (noise 3 cells long × 30 across, ±60 % brightness, also raggedizing the sides), long billows (6 × 9 cells, ±30 %), nearly straight sides, and a tail where the streaks end at different lengths. Round, puffy billows (18 × 5 cells) animated fine but "don't convey high velocity" at 250 m/s (owner, 2026-12-20).
- Everything slides away from the nozzle half a cell a frame, so longer cells flow faster: about 50 m/s for the billows and 100 m/s for the streaks (the round billows flowed about 17 m/s). Each noise is two layers that cross-fade half a loop apart, each resetting while it is invisible, so the loop has no seam. The mix is rescaled so it doesn't pulse in strength.
- A flicker layer, different every frame, varies brightness by ±12 % and width by ±4 %.
- Earlier rounds: billows ±30 % starting halfway along looked "too even and smooth" (owner, 2026-12-20). The strip's outer 10 % across and last 8 % along fade out, so nothing gets cut flat.
- 1024×256 RGBA, BC7, premultiplied (RGB = shape, alpha = shape × 1.6), about 350 KB each (2.8 MB in all). A fine grain of up to one 8-bit step (triangular dither) covers the flame, since `Color` multiplies the texture up to 40× and the steps could show as rings in faint areas; empty pixels stay 0, so the strip adds no haze. Generator: `tools/make_plume.py <out_dir>`, then `texconv -f BC7_UNORM` and rename to lowercase `.dds`.

## Tuning

- **Length:** the lines' `P1` z. **Thickness:** `Width`. **Brightness and tint:** `Color`.
- **Flow speed:** longer noise cells along the flame in `PlumeNoise.random`; `FLOW_CELLS` past 4 (half a cell a frame) strobes.
- **Smoke puffs and light:** in Digi's particle editor.
