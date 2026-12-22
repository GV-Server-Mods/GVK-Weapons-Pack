# Gatling and autocannon tracers

The tracers of the 25 mm gatling round (`NATO_25x184mm`, `CoreParts/Ballistics_Gatling_Ammos.cs`) and the 30 mm autocannon round (`AutocannonClip`, `CoreParts/Ballistics_Chaingun_Ammos.cs`), modelled on real tracer fire: a long glowing streak that weaves gently, flickers, sheds sparks and leaves a fading wisp; ricochet sparks on grazing hits (hub GVK-Settings#903). Colours by calibre (owner, 2026-12-21): 25 mm red, 30 mm green, handguns yellow-orange (not done yet). Reference screenshots: `C:\Users\blayl\source\reference\GVK_Weapons\tracers\owner-refs-2026-12-21\`.

## How it is drawn

- **Tracer:** one camera-facing strip, `Length` = `DesiredSpeed` / 60, one frame of travel at 60 fps (owner's rule): 25 mm 1000 m/s → 16.67 m, 30 mm 900 m/s → 15 m. `Width` is half the strip's height: 0.2 (25 mm), 0.24 (30 mm).
- **Weave:** painted into the strip. Each calibre has 8 frames (`GVK_Tracer25_0..7`, `GVK_Tracer30_0..7`) with 2 whole sine waves along the strip (an 8.3 m and 7.5 m wavelength); frame k is shifted k/8 of a wave. `TextureMode = Cycle` steps one frame per tick of each round's life, so a round twists as it flies and rounds fired on different ticks twist out of step. A projected spiral looks like this sine from any side.
  - Not `OffsetEffect`: WeaponCore re-rolls it every tick as a random zigzag.
  - Not advanced lines or trails with `RotateSpeed`: WeaponCore caches one rotation per `RotateSpeed` value per frame, taken from whichever round it draws first (usually the newest), so every round shares that angle; at a gatling's rate the newest round is 0 or 1 tick old and the weave stands still (`AudioVisual/RunAv.cs:400-406` at `6e01748`).
- **Colour:** the ammo's `Color` sets the peak colour; each frame scales it for uneven hue and brightness within the calibre's colour (25 mm deep red to red-orange, 30 mm yellow-green to blue-green). `ColorVariance` 0.75-1.25 re-rolls brightness every tick (the burning flicker); `WidthVariance` ±0.02 does the same for width.
- **Wisp:** the classic trail (`Trail`, `Back = true`, so it starts at the tracer's tail), `GVK_TracerWisp`: the same 2-wave weave, softer and wider, broken into wisps along its length; `UseColorFade` dims each older piece. One piece per tick of travel: 4 ticks (67 m) on the 25 mm, 8 ticks (120 m) on the 30 mm, which fires few rounds. Tracer plus wisp is 83 m (25 mm), so a gatling at 1500 rounds/min (a round every 40 m) overlaps its own streaks.
- **Shed sparks:** one advanced line (`GVK_TracerSpark`), a 1.5 m fleck pointing back at a random tilt, left in the air where it falls off (`VelocityInheritence` 0.1) and fading over its life. 25 mm: one every 3 ticks for 8 ticks; 30 mm: one every 2 ticks for 10 ticks. Not drawn beyond 300 m from the camera: lines don't widen with distance, so they are too thin to see there.
- **Ricochet sparks:** the hit particles `MD_25_Hit` and `MD_30_Hit` gained a `Ricochet` generation: a 12° cone of fast sparks (150 / 120 m/s, gravity 1, no collision) along the round's flight. The ammo's hit `Offset` of `double.MaxValue` aims the particle along the round's flight, so on a grazing hit the sparks skip on along the surface, and head-on they fly into the target and are hidden. The old all-round `Sparks` burst is halved (50 to 25 per frame), so a head-on hit still flashes. Hit particles play only on hits, never on misses.

## Cost per round

| Round | Tracer | Wisp | Sparks | Total quads | Particle emitters in flight |
| --- | --- | --- | --- | --- | --- |
| 25 mm | 1 | up to 5 | up to 3 (within 300 m) | 9 | none |
| 30 mm | 1 | up to 9 | up to 5 (within 300 m) | 15 | none |

All of it is drawn by each player's game only, never by the server. WeaponCore shortens the wisp when a player's game is busy (its `ClientAvScaler` level); the sparks and the tracer stay. The gatling still shows 70 % of rounds (`VisualProbability` 0.7, unchanged); a hidden round also skips its hit sparks and sound.

## Textures

`tools/make_tracers.py <out_dir>` draws the 18 PNGs (512×64); convert them with `texconv -nologo -f BC7_UNORM -y -o Content/Textures/Particles <out_dir>/*.png` (texconv ships with the SE Mod SDK, `Tools/TexturePacking/Tools`) and rename `.DDS` to `.dds`. The materials are in `Content/Data/TransparentMaterials.sbc`. Texture x runs along the strip (x=0 at the tracer's tail, at the spark's head); the glow is in RGB, alpha only hides what is behind (`../GriffinPlume/design.md`, "How SE blends them").

## Known limits

- First build, tuned by numbers only: setk can't draw billboards, so the look waits for the owner's in-game check (GVK wiki season 11 test runbook). Tune `Color`, `Width`, `DecayTime` and the spark line in the ammo files; tune `Ricochet` in Digi's particle editor.
- Every round of a calibre traces the same weave at the same age; only rounds fired on different ticks differ.
- Kharak Arsenal (Sentinel, Avenger) takes this with its next export, once the look passes.
