# Tuukka flame

The Tuukka heavy missile's exhaust flame (`CoreParts/Missiles_HeavyMissile_Ammos.cs`, hub GVK-Settings#893). The owner asked for a long, bright, white-to-peach solid-motor plume like a real anti-air missile's, with no shock diamonds (2026-12-20). The Griffin's flame is in `../GriffinPlume/design.md`; the shader and WeaponCore rules there apply here too.

## Layout

- **Model:** `mediumMissile01_model.mwm`, z −2.48 to +2.53 (+Z = back), about 0.48 m across. Both lines start at z 2.55.
- **Outer flame:** `MD_TuukkaPlume_0..15`, 10 m long (z 2.55 to 12.55), `Width` 1.1, peach 20/10/4.5, no tip jitter (`P1RandomOffset` 0): with the flowing frames, a moving tip "looks bad" (owner, 2026-12-20). The plume fills 0.22 of the strip at the nozzle (about the missile's width) and 0.9 at its widest, 72 % along (about 2 m across).
- **Core:** the same frames, 7.5 m long, `Width` 0.55, white-hot 40/34/26.
- **Start-up ramp:** at launch the flame grows out of the nozzle over 0.5 s (`MD_TuukkaPlumeRamp_0..14`, 2 ticks each), then the 16-frame loop runs, so it doesn't appear at full size behind the launcher (owner, 2026-12-21). WeaponCore picks a line's material by the missile's age, wrapping round the list, so `TuukkaLineFrames` in the ammo file lists one material per tick for the missile's whole life (3,720 ticks): the ramp once, then the loop. Each ramp step is a loop frame squeezed into the first `1 − (1 − s)²` of the strip and dimmed by `√s`.
- **Disc seen from behind:** the Griffin's "flame disc" emitter (`../GriffinPlume/design.md`) in `MD_HeavyMissileSmoke`, about 2.25 m behind the nozzle (z 4.8, where the owner marked it on a screenshot, 2026-12-21; at the flame's widest point, z 9.75, it sat too far back): radius 2.45 and offset z 9.6, which the particle's `Scale` 0.5 halves to 1.22 m and 4.8 m. It has no start-up ramp: the effect loops every 5 s, so a ramp keyed on effect time would replay.
- **No smoke line:** a 14 m smoke line (`MD_TuukkaSmoke_*`) wrapped the flame until 2026-12-21. The particle's streak smoke overlaps the flame, so it was dropped to save its 31 textures (owner, 2026-12-21).
- **Smoke and light:** the particle `MD_HeavyMissileSmoke` (the owner's editor save, 2026-12-21) has a launch cloud ("side Smoke", `Atlas_D_01`), two trail emitters ("streak smoke 1" and "2", streaks on, `Atlas_D_Greyscaled_01` cells 144 and 176, life 2 s ± 0.5) and its light. The trail puffs used to start white-hot and turn grey, so the emitter was both flame and trail; the line flame now does the flame. The particle trail stays because a line trail could start in the wrong spot once WeaponCore lets the nose drift off the flight path (owner, 2026-12-20). The ammo particle has `DisableCameraCulling = true`: without it WeaponCore stops the effect whenever the missile leaves the screen, so the smoke vanished and restarted each time the player looked away and back (owner, 2026-12-20).

## Trail smoke frames

Streaked GPU particles keep their animation but lose rotation, so the smoke is drawn into the atlas as frames that read well stretched along the flight path. `tools/make_smoke_frames.py` draws them into `Content/Textures/Particles/Atlas_D_Greyscaled_01.dds` (8192², BC7, 14 mips; the mod's other emitters use cells 0–63, 137 and 224–243, and every cell outside 64–127 and 144–211 that no particle uses is blank (`../ParticleAtlas/design.md` has the map); the flame discs use 208–211, drawn by `../GriffinPlume/tools/make_plume_disc.py`, run after this script).

- **Streak sets A and B** (cells 144–175 and 176–207, 32 frames each): the texture's top is the thruster end. A frame starts at full width (0.85 of the cell) hard against the top and evens out to the cell's centre as it fades; streaks already look thin at spawn, so it never starts small (owner, 2026-12-21). Its envelope is smooth all round so the top and bottom don't show a pattern, and its sides wobble ±30 % so a stretched streak keeps some plume detail. Flat grey tone (0.85); the editor's color sets the shade.
- **Billow puff sets** (B at cell 64, A at 96: the billow block 64–127): round, unstreaked puffs from an earlier round, kept for the owner to switch between. Unrotated oblong puffs read as stair steps when the missile climbs, so they were dropped (owner, 2026-12-21).
- Frames are premultiplied (RGB = grey × density). Straight RGB draws every particle as a grey square.
- Frame time: the shown frame is `(life − age) / frameTime` modulo the frame count, so a frame time too short for the longest-lived puff wraps it back to the first frame. The owner's save uses 0.07.

## Flowing texture

The owner liked how the particle flame looked pushed away from the missile rather than placed on it. A line is pinned to the missile, so the motion is in the texture: 16 frames, one per tick, looping every 16 ticks. The 8-frame loop let a billow travel only about 3.5 m before fading; at 16 frames it travels nearly the whole flame, and the loop repeats about 4 times a second instead of 7.5 (owner, 2026-12-20).

- The flame sits between round billows and fast exhaust: billows 11 × 7 cells (along × across, ±42 %), lengthwise streaks 4 × 22 (±42 %, also raggedizing the sides), edges bulging up to 13 %, and a tail where the streaks end at different lengths. Round, puffy billows (18 × 5) "don't convey high velocity" at 250 m/s; thin streaks (6 × 9 billows, 3 × 30 streaks) "kinda helped", so the owner asked for halfway (2026-12-20).
- Everything slides away from the nozzle half a cell a frame, so longer cells flow faster: about 27 m/s for the billows and 75 m/s for the streaks (round billows: 17 m/s). Each noise is two layers that cross-fade half a loop apart, each resetting while it is invisible, so the loop has no seam. The mix is rescaled so it doesn't pulse in strength.
- A flicker layer, different every frame, varies brightness by ±13 % and width by ±5 %.
- Earlier rounds: billows ±30 % starting halfway along looked "too even and smooth" (owner, 2026-12-20). The strip's outer 10 % across and last 8 % along fade out, so nothing gets cut flat.
- 1024×256 RGBA, BC7, premultiplied (RGB = shape, alpha = shape × 1.6), about 350 KB each, 10.8 MB for all 31 (loop and ramp). A fine grain of up to one 8-bit step (triangular dither) covers them, since `Color` multiplies the texture up to 40× and the steps could show as rings in faint areas; empty pixels stay 0, so the strip adds no haze. Generator: `tools/make_plume.py <out_dir>`, then `texconv -f BC7_UNORM` and rename to lowercase `.dds`.

## Tuning

- **Length:** the lines' `P1` z. **Thickness:** `Width`. **Brightness and tint:** `Color`.
- **Flow speed:** longer noise cells along the line in `FlameNoise.random`; `FLOW_CELLS` past half of `FRAMES` (half a cell a frame) strobes.
- **Ramp length:** `RAMP_STEPS` and `RAMP_TICKS_PER_STEP` in `make_plume.py`, and the same numbers in `TuukkaLineFrames`.
- **Smoke puffs and light:** in Digi's particle editor; frame shapes in `make_smoke_frames.py`.
