---
title: Burrow Drone Bay and Marmot drone model
covers:
  - Source/BurrowDroneBay/**
checked: 2026-12-28
---

# Burrow Drone Bay and Marmot drone model

![A drone launching](hero_launch.png)

The Burrow Drone Bay is a large-grid hangar that holds and launches three Marmot combat drones. Block `ARYX_Small_Sidekick_Hangar` and its `_NPC` copy, ammo `Others_Drone_Falcon`: ids that saves hold, so they keep names the players don't see. How the drones fly and shoot is in [Marmot combat drone architecture](../marmot-drone-architecture.md).

| | |
| --- | --- |
| Size | 3 x 1 x 3 large blocks; the doors open into the front row of cells |
| Conveyor | one large port in the middle of the back, the only part that lights up when you aim at it |
| Moving parts | 9: two doors, and three drones, the first with two wings and a stabilizer on each |
| Paint | the light armour panels take the block's paint; the dark parts and the drones don't |

## The bay

![The doors shut](hero_shut.png)

**Doors and box.** One rounded armour box in Keen's style, with a little Kharak: big plain light plates, split by dark channels that jog at 45 degrees, and a dark rear frame. The two doors meet along a stepped line on eight visible hinges. A yellow latch holds them in the middle, between two warning bands. Two pipe runs lie under dark glass in the roof, and two electrical boxes stand in a dark recess on the right side. The detail sits in those few places; the plates are plain on purpose.

![The back](back.jpg)

**Back.** One sunk field with leaning walls round the conveyor port. A rib runs out from the port each way and forks to the cut corners, with mesh in the forks, a framed triangle vent in each corner and a white light over and under the port.

![The hangar inside](inside.jpg)

**Inside.** A small hangar without doors or walkways for people. The drones come in through a loading gate in the rear wall, made from Keen's large conveyor port, and park right side up on low rails with their wings folded: two on the floor, and the middle one 0.85 m higher on a car-style lift. One side wall has a hose reel, the other a rack of 30mm magazines. Six white lights sit at the top of the walls. The only big numbers are the parking places, 1 to 3.

## The drone

![The drone](hero_drone.png)

A flying wing 5.64 m across in plain dark greys, with a white nose block and a six-barrel gun on a yoke under the nose. Behind the gun hangs a white radome, in the right cheek sits a camera. The wings fold 166 degrees flat on to the back and the wing-tip stabilizers lie down over them. The hinge is for show: each half belongs to the body or the wing, so nothing between them moves.

The loose ammo is the folded drone in a battered cardboard box, open at the nose. Its icon shows the drone unfolded, without the box.

## How it works

1. A loaded bay stands with its doors open and three drones inside. A new one stands open and empty until it loads.
2. On a launch order a drone slides out, 14 m in 1.2 s, with small engine flames lit from 0.4 s. Its wings and stabilizers unfold together on the way.
3. There the flying drone takes over, in the same place and pose and at the same speed, with full flames. The drones leave 1.2, 2.4 and 3.6 s after the order. One that has begun to slide always launches.
4. It steers from 20 m past the slide and banks into its turns. The smoke trail fades in behind it.
5. After the third drone the doors shut, stay shut for 6.7 s while the bay reloads, and open on three new drones. A bay that is switched off shuts its doors.

Only the first drone is animated. As the second and third leave, it takes their place unseen, so they can be plain models in one piece.

In the air, an Offense drone fires 640 rounds in about two minutes and then dives into its target. A Defense drone patrols round the bay's grid for 6 minutes with 1,300 rounds, about three minutes of steady fire. It blows up where it is as soon as it has fired its last round, or when its 6 minutes are up, which frees its place for a new one.

The engine sound (`MD_MarmotEngine`) is one loop that fades evenly out to 2 km. WeaponCore can't blend in a distant recording as a drone flies.

## Values

| What | Value |
| --- | --- |
| Launch | 72 ticks (`DelayUntilFire`): speeding up for 32, then a steady 15 m/s; wings turn from tick 16 to 49; flames (`MD_MarmotSlideFlame`) from tick 23, since sooner they would reach through the back wall |
| `RateOfFire` | 60: a shot may take no longer than the slide, or the drone vanishes before the flying one is there |
| Doors | open in 110 ticks, shut in 90, stay shut 400 on a reload |
| Smoke trail | starts inside the tail, 0.48 m wide; 0.85 m from 150 m away, 1.5 m from 400 m |
| Triangles, bay | 24,676; from 25, 70 and 170 m 14,441 / 6,902 / 3,172 |
| Triangles, flying drone | 11,049; from 25, 70 and 170 m 6,518 / 2,815 / 1,279 |
| Triangles, loose ammo | 10,691; from 8, 25 and 45 m 6,839 / 3,566 / 1,018 |
| Build stages | at 33, 67 and 100%: 468, 4,318 and 8,999 triangles, each with three LODs |

The measurements of every part are in the builders: `bay.py`, `room_size.py` and `drone_size.py`.

## Rules for changes

- **Space is tight.** The parked drones' wings pass 1 to 3 cm from the walls and the lift, and the folded wings lie close over the drone's back. Run `check_clearance.py` after moving anything.
- **Vanilla materials only**, from blocks that need no DLC. The one exception is the cardboard: three pictures drawn by `tools/carton_sheet.py`, 1024 px on purpose. The eight corner latches come from the Industrial Assembler; small stock hardware like that needs no DLC tag.
- **White lights use `EmissiveAtlas0`.** The game recolours plain `Emissive` on this kind of block by its power state.
- **Decals keep their proportions.** Only plain lines and strips stretch, and every panel line runs on to a gap, another line or a part. Raised plates, signs and frames stay raised.
- **Smooth shading is lighting only.** It never reshapes the drone. The two ridge lines on its back stay crisp.
- **The sleds grip nothing**, so a second kind of drone can ride them (hub GVK-Settings#917).
- **The doors are open in the model itself** and turn by their markers, shut and opened by the block's switch (`TurnOff`, `TurnOn`). `WhileOn` would play again after every power cut.

## Rebuilding it

`Source/BurrowDroneBay/BurrowDroneBay.blend` holds the finished models, one scene each, as exported. To change one part, edit it there and export. To rebuild from the scripts:

1. Draw the cardboard box's pictures with `tools/carton_sheet.py <folder>`, if they changed.
2. Build: `blender -b --factory-startup --python Source/BurrowDroneBay/builders/build_all.py -- <out>.blend`.
3. Drop the faces nobody can see with `tools/trim_unseen.py`: `look`, then `cut`. `BurrowDroneBay_frozen_build.blend` is the result for the current design.
4. `tools/finalize.py` makes one SEUT scene per moving part, with markers, collision, LODs and build stages.
5. Export with se-dev-blender's `export_scenes.py`, without `--factory-startup`.

Checks: `tests/GVKWeapons.Tests/BurrowLaunch.cs` plays the real launch and doors on the exported models, `tools/check_clearance.py` looks for parts that touch, and `tools/zfight_scan.py` for faces that would flicker. Run the se-dev-blender checks on `finalize.py`'s file; on the builders' plain output they pass without looking at anything.

The launch is written in `CoreParts/Other_Drones_Animations_Marmot.cs`, one small move per tick.

The concept pictures are someone else's art, so they stay out of this public repo: `C:\Users\blayl\source\reference\GVK_Weapons\drone-bay\refs`.

## Known limits

- Keep the first 14 m in front of the doors clear. The sliding drone is only a picture until the flying one takes over, so it passes through whatever stands there.
- As the wings open they cut through the doorway's edges and the open upper door for about a quarter of a second, and the latch's claws pass through their bars as the doors shut.
- A launch more than 8 km from the viewer isn't animated; the flying drone just appears.
- An Offense drone launched straight away from its target flies far before it turns.
- A bay has at most three drones in the air. It launches the next one when one of them is gone.
- Over dunes a drone sometimes banks past 90 degrees. On a full reversal it slides sideways for 2 to 4 s.
- Other players still see the doors of a switched-off bay open: WeaponCore plays that animation only for whoever used the switch.
- A bay switched off in the middle of a launch leaves that drone's place empty until the next launch or reload.
- An engine sound that starts while the drone is off screen can stay silent until its next flight stage (WeaponCore bug, hub GVK-Settings#934).
- The nose gun never visibly turns, since WeaponCore can't animate a flying drone's parts.
- The white lights glow with or without power.
