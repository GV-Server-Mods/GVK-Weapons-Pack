---
title: Marmot combat drone architecture (`AryxSmallFighterHangar`)
covers:
  - CoreParts/Other_Drones_Weapons.cs
  - CoreParts/Other_Drones_Ammos.cs
checked: 2026-12-28
---

# Marmot combat drone architecture (`AryxSmallFighterHangar`)

The Marmot is the drone the Burrow Drone Bay launches. One magazine is one drone with its rounds inside, and the player picks its mode as the bay's ammo. How the bay and the drone look, and the slide out of the bay, are in [Burrow Drone Bay and Marmot drone model](drone-bay/design.md).

| | Strike (Offense) | CAP (Defense) |
| :--- | :--- | :--- |
| Definition | `Others_Drone_Offense_Advanced` | `Others_Drone_Defense_Main` |
| Circles | the target, 600 m out and 200 m above the ground | the grid that launched it, 300 m out and 150 m above the ground |
| Fires at | its target, within 1 km | the closest hostile grid within 2 km |
| Rounds fired | 640, about 2 minutes of steady fire | 1,300, about 3 minutes of steady fire |
| Ends | dives into the target for 20,000 damage | blows up where it is with its last round |
| Longest flight | 3 minutes | 6 minutes |
| Damage per magazine | 650,000 | 1,300,000 |
| DPS of a full bay, every shot hitting | 16,469 (24,458 on armor) | 21,706 (32,476 on armor) |

With perfect aim from Strike's circle, about 630 m from the target, 45% of the shots hit a target 5 m across, 91% one of 10 m and all of them one of 30 m (`WcMath.fragmentHitFraction`).

## Strike

- **Finds its own target.** Launched without one, it takes the nearest hostile grid within 3 km.
- **Leash.** It stops circling and dives when the target gets 3.5 km away. The circle starts only once there is a target, or the leash would measure from the world's origin and trip on the first tick.
- **Dive.** After 640 rounds the circle ends and it steers straight at the target. The dive runs only while there is a target; without one the drone roams.

## CAP

- **Launches without a target**, straight from the toolbar, and circles its own grid from the start.
- **Closest threat first.** It looks again every 3 seconds and switches to a closer hostile.
- **Frees its place when empty.** A drone in the air counts toward the bay's three, so an empty one would keep the bay from launching a new one.

## Values

| Value | Strike | CAP | Why |
| :--- | :--- | :--- | :--- |
| Round | `AutocannonClip_Drone` | same | The pack's 30mm: 1,000 damage, x1.5 on armor, 900 m/s, 2,000 m. Its own firing sound (`MD_GatlingBlisterFire`) and a yellower tracer set it apart from the guns. |
| `Fragment.Degrees` | 1 | same | Up to 0.5° off aim, 5.5 m at 630 m: a balance between shots that all hit and shots that scatter. WeaponCore spreads a drone's shots by up to half of this, a gun's by up to its full `DeviateShotAngle`. |
| `Interval` / `GroupSize` / `GroupDelay` | 2 / 20 / 171 | 2 / 20 / 111 | Bursts of 20, shots 3 ticks apart, 2.9 s (Strike) or 1.9 s (CAP) between bursts. |
| `Proximity` | 1000 | 2000 | The range it opens fire at. CAP's is as far as the round flies; it tracks targets out to 3 km. |
| `Fragment.Offset`, `AdvOffset` (round) | 1.645, y -0.126 | same | The nose gun's muzzle. WeaponCore adds `Offset` before it aims and the round's own `AdvOffset` after, so the forward part sits on the drone and the drop on the round. |
| `MaxSpawns`, `ParentDies` | 650, false | 1300, true | Strike's 650,000 base damage prices the magazine (260,000 SC). CAP gets twice the rounds for the same price; without a limit it would fire about 2,570 in 6 minutes. |
| Circle's end conditions | 640 rounds, 3500 m leash, 12 s without a target | lifetime | Strike's rounds must be whole bursts, or it starts the dive in the middle of one. |
| `MaxLifeTime` | 10800 (3 min) | 21600 (6 min) | Strike: room for pursuit, gun run and dive. CAP: the patrol; the circle's end condition matches it, and `EndEvent = EndProjectile` detonates it. |
| `MaxTrajectory` | 30000 | same | Total distance flown, enough for a long chase of a 90 m/s rover. |
| `SteeringLimit`, `Aggressiveness`, `MaxLateralThrust` | 150, 2.5, 0.8 | same | Smooth banking turns, with enough sideways thrust to climb over terrain. |
| `AccelPerSec`, stages' `AccelMulti` | 300, 0.6667 | same | WeaponCore starts a shot at a 60th of `AccelPerSec`; at 200 the drone drops behind the 15 m/s slide out of the bay. The stages bring the turning back to 200 m/s². |
| `TrackingDelay` | 20 | same | Metres past the slide before it steers, so its first turn shows 45 to 50 m from the bay. Sooner, and it slides sideways through that turn. |
| `DesiredElevation`, `OrbitRadius` | 200, 600 | 150, 300 | Height above the ground, and the circle's radius. |
| Circle's `PositionB` / `PositionC` / `Elevation` | Surface / Target / Target | Surface / Shooter / Target | B follows the ground under the drone, C is the circle's centre (see [Drone orbit terrain following](drone-orbit-terrain-following.md)). |
| Circle's `OffsetMinRadius` / `OffsetMaxRadius`, `OffsetTime` | 4, 180 | same | Shifts the circle's middle a little, so flight looks less mechanical. The drone steers at a point only 100 m (Strike) or 50 m (CAP) ahead, so even 10 makes it swerve. |
| `OffsetRatio` | 0.05 | same | Slight drift, for the same reason. |
| Circle's `AlternateModelForwardUp`, `ModelUp`, `ModelMaximumAngleToRotate` | true, acceleration, 60 | same | Banking, looks only. Without it a drone keeps the up its bay had, and a bay pointing at the sky sends its drones round on their side. Slower than 60, the nose lags quick turns and the drone slides sideways; faster rolls it further over on dunes. The dive allows 90, since the pull into it turns up to 97 degrees a second. |
| `GravityMultiplier` | 0.001 | same | Makes `ModelUp` count gravity; at 0 a drone flying straight would have no up. Too small to change the flight. |
| `MaxChaseTime` | 0 | 180 | Strike keeps its first target until it dies; CAP picks the closest hostile again every 3 s. |
| `OverideTarget`, `CheckFutureIntersection`, `ScanRange` | true, true, 3000 | same | Finds its own target as far out as the bay's targeting range; avoids terrain and obstacles. |
| `NoTargetApproach`, `NoTargetExpire` | false, true | true, false | Strike's circle waits for a target, and a drone that never had one ends itself. CAP circles without one. |
| Circle's `LeadDistance`, `TrajectoryRelativeToB`, `SelfAvoidance` | 0, false, true | same | A lead pulls the circle's middle down into valleys; relative to B, the drone circles itself. It steers clear of the grid that launched it. |
| Hangar `DelayUntilFire`, `RateOfFire`, `ShotsInBurst`, `FireFull` | 72, 60, 1, true | same | The 1.2 s slide. A shot may take no longer than the slide (3600 / `RateOfFire` ticks), or the drone vanishes before the flying one is there. One shot per burst gives each drone its own slide; `FireFull` finishes a launch that has begun. |
| Hangar `MaxActiveProjectiles` | 3 | same | Drones in the air per bay. |
| Hangar `ClosestFirst`, `TopTargets` | true, 0 | same | Always the closest hostile, no random shuffle. |
| Hangar `TrackTargets`, `AllowNoTargetFiring` | true, true | same | Tracks targets for its drones, and can launch without one. |

`Others_Drone_Gunship` is still in the file, but no weapon uses it.
