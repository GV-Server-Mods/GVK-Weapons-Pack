# Tuukka flame

The Tuukka heavy missile's exhaust flame (`CoreParts/Missiles_HeavyMissile_Ammos.cs`, hub GVK-Settings#893). The owner asked for a long, bright, white-to-peach solid-motor plume like a real anti-air missile's, with no shock diamonds (2026-12-20). The Griffin's flame is in `../GriffinPlume/design.md`; the shader and WeaponCore rules there apply here too.

## Layout

- **Model:** `mediumMissile01_model.mwm`, z −2.48 to +2.53 (+Z = back), about 0.48 m across. All three lines start at z 2.55.
- **Outer flame:** `MD_TuukkaPlume_0..15`, 10 m long (z 2.55 to 12.55), `Width` 1.1, peach 20/10/4.5, no tip jitter (`P1RandomOffset` 0): with the flowing frames, a moving tip "looks bad" (owner, 2026-12-20). The plume fills 0.22 of the strip at the nozzle (about the missile's width) and 0.9 at its widest, 72 % along (about 2 m across).
- **Core:** the same frames, 7.5 m long, `Width` 0.55, white-hot 40/34/26.
- **Smoke line:** `MD_TuukkaSmoke_0..15`, 14 m long (z 2.55 to 16.55), `Width` 1.6, warm grey 8/7/6. Churning smoke peels off the flame's sides from about a fifth of the way along and spreads into a cloud behind it, where the particle's puffs take over; the owner asked for "more chaotic smoky elements to really sell that rocket booster smoke" (2026-12-20). It is masked out of the flame's body, so it never dims the flame whichever line the game draws last. Its texture is brightest beside the flame (lit by it) and greys toward the end. `Color` is fixed light, so it reads darker than the sky by day and as a faint warm glow at night.
- **Smoke and light:** the particle `MD_HeavyMissileSmoke` keeps its launch cloud ("side Smoke": 300 puffs a second for the first 0.1 s), its trail smoke ("Trail_Smoke") and its light. Each Trail_Smoke puff used to start white-hot (emissivity 300, intensity 50), turn orange and then dark grey, so the emitter was both flame and trail. Now a puff starts invisible and fades in to dark grey (0.05, alpha 0.6) by 8 % of its life, about where the line flame ends, so the trail starts behind the flame. Its puff radius is 1.5× the original (0.45 to 1.5 to 2.25 over a puff's life, × the effect's `Scale` 0.5): the original looked "too narrow compared to the new flame" and double "too wide" (owner, 2026-12-20). The puffs are lit by the sun (`Light` on; `Render.hlsl` shades them with the sun, shadow and ambient), and their base color is a very dark grey (0.05); the owner will tune color and lighting in the particle editor once the animation is settled. The particle trail stays because a line trail could start in the wrong spot once WeaponCore lets the nose drift off the flight path (owner, 2026-12-20). In hard turns the puffs spread apart, since they spawn once a tick about 4.5 m apart; in gradual turns they read as one plume. The ammo particle has `DisableCameraCulling = true`: without it WeaponCore stops the effect whenever the missile leaves the screen, so the smoke vanished and restarted each time the player looked away and back (owner, 2026-12-20).

## Flowing texture

The owner liked how the particle flame looked pushed away from the missile rather than placed on it. A line is pinned to the missile, so the motion is in the texture: 16 frames, one per tick, looping every 16 ticks. The 8-frame loop let a billow travel only about 3.5 m before fading; at 16 frames it travels nearly the whole flame, and the loop repeats about 4 times a second instead of 7.5 (owner, 2026-12-20).

- The flame sits between round billows and fast exhaust: billows 11 × 7 cells (along × across, ±42 %), lengthwise streaks 4 × 22 (±42 %, also raggedizing the sides), edges bulging up to 13 %, and a tail where the streaks end at different lengths. Round, puffy billows (18 × 5) "don't convey high velocity" at 250 m/s; thin streaks (6 × 9 billows, 3 × 30 streaks) "kinda helped", so the owner asked for halfway (2026-12-20).
- Everything slides away from the nozzle half a cell a frame, so longer cells flow faster: about 27 m/s for the billows and 75 m/s for the streaks (round billows: 17 m/s). Each noise is two layers that cross-fade half a loop apart, each resetting while it is invisible, so the loop has no seam. The mix is rescaled so it doesn't pulse in strength.
- A flicker layer, different every frame, varies brightness by ±13 % and width by ±5 %.
- The smoke is three scales of churn (4 × 4, 9 × 8 and 20 × 16 cells) plus per-frame flicker; each scale flows at its own speed, so the smoke changes shape instead of sliding as one piece.
- Earlier rounds: billows ±30 % starting halfway along looked "too even and smooth" (owner, 2026-12-20). The strip's outer 10 % across and last 8 % along fade out, so nothing gets cut flat.
- Flame 1024×256, smoke 512×128; RGBA, BC7, premultiplied (flame: RGB = shape, alpha = shape × 1.6; smoke: alpha = density × 0.75, RGB dimmer). About 6.7 MB for all 32. A fine grain of up to one 8-bit step (triangular dither) covers both, since `Color` multiplies the texture up to 40× and the steps could show as rings in faint areas; empty pixels stay 0, so the strip adds no haze. Generator: `tools/make_plume.py <out_dir>`, then `texconv -f BC7_UNORM` and rename to lowercase `.dds`.

## Tuning

- **Length:** the lines' `P1` z. **Thickness:** `Width`. **Brightness and tint:** `Color`.
- **Flow speed:** longer noise cells along the line in `FlameNoise.random` / `SmokeNoise.random`; `FLOW_CELLS` past half of `FRAMES` (half a cell a frame) strobes.
- **Smoke puffs and light:** in Digi's particle editor.
