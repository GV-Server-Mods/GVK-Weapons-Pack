---
title: Marmot combat drone architecture (`AryxSmallFighterHangar`)
covers:
  - CoreParts/Other_Drones_Weapons.cs
  - CoreParts/Other_Drones_Ammos.cs
checked: 2026-12-28
---

# Marmot combat drone architecture (`AryxSmallFighterHangar`)

#### 1. Marmot Strike (Offense Mode - `Others_Drone_Offense_Advanced`)
- **ProNav Flight Dynamics**: `AltNavigation = false`, `SteeringLimit = 150`, `MaxLateralThrust = 0.8f` for natural aerodynamic curved flight and banking rather than rigid ZeroEffort lines.
- **Combat Orbit**: 600m radius combat orbit with 200m terrain contouring clearance, delivering 625 30mm rounds (25 bursts of 25) with velocity-lead prediction (`PointType = Lead`).
- **Autonomous Hunter AI (`OverideTarget = true`)**: Seamlessly acquires the nearest armed hostile within 3km when launched blind without an active HUD target lock.
- **3.5km Pursuit Leash**:
  - `NoTargetApproach = false`: Skips approach execution on Frame 1 when no target is locked, preventing `DistanceToTarget` from false-tripping against $(0,0,0)$.
  - `EndCondition2 = DistanceToTarget` (`3500m`): Actively leashes pursuit so the drone breaks orbit and dives/self-destructs if a fleeing target pulls $>3.5\text{km}$ away from the drone.
- **Kamikaze Finisher**:
  - `EndCondition1 = RelativeSpawns` (`End1Value = 625`), `EndEvent = DoNothing`.
  - When 625 rounds are spent, the orbit stage ends and the dive stage steers straight at the target for **20,000 damage**. It runs only while there is a target (`StartCondition1 = ReaquiredTarget`, 0); without one WeaponCore's plain guidance roams, as it did before the stage was added.

#### 2. Marmot CAP (Defense Mode - `Others_Drone_Defense_Main`)
- **Carrier/Rover Defense Umbrella**: Orbits the launcher grid at a tight 300m radius (`PositionC = Shooter`, `Orbit = true`) with 150m terrain contouring clearance (`DesiredElevation = 150`).
- **Target-Free Hangar Launch**: `AllowNoTargetFiring = true` on `HardPoint.Other` enables blind launching from cockpit toolbar without requiring an active HUD/radar lock.
- **Deterministic Threat Prioritization**:
  - `OverideTarget = true` + `Targeting.ClosestFirst = true` + `Targeting.TopTargets = 0` (disables RNG shuffling for deterministic closest-target priority).
  - `MaxChaseTime = 180`: Re-evaluates active threats every 3 seconds to dynamically switch fire to closer hostiles.
- **Sustained 30mm Fire**: 25-round autocannon bursts with lead prediction (`PointType = Lead`) at targets within 2 km (`Proximity = 2000`, as far as the round flies; 3000 before 2026-12-24, when shots past 2 km fell short; it still tracks targets out to 3 km) and a 12,500 round ammunition reserve for a full 6-minute patrol (`MaxLifeTime = 21600`) before safely detonating with a 20,000 damage explosion.

#### 3. Tuning values

These were comments next to the values in `Other_Drones_Ammos.cs` and `Other_Drones_Weapons.cs` until the 2026-12-05 comment cleanup. Comments that warn what breaks if a value changes stayed in the code.

| Value | Strike | CAP | Why |
| :--- | :--- | :--- | :--- |
| Round | `AutocannonClip_Drone` | same | The pack's 30mm with its armor bonus and hit sound (1,000 damage, x1.5 on armor, 900 m/s, 2,000 m), since 2026-12-23; `Others_Drone_Gunship` (2,500 damage, 500 m/s, 1,500 m) before; that one is still in the file, but no weapon uses it. Owner: "Increase ROF so DPS and cost is the same", then "Give it the sounds and armor scales too". Since 2026-12-24 it fires with the old round's sound (`MD_GatlingBlisterFire`) and a yellower tracer, both owner's calls after hearing and seeing it. |
| `Fragment.Degrees` | 0.3 | same | The Sentinel's and CIWS's accuracy, up to 0.15° off aim (1.6 m at 630 m): WeaponCore spreads a drone's shots by up to half of this, a gun's by up to its full `DeviateShotAngle`. 4 before 2026-12-24 (up to 22 m wide at 630 m), then 0.15 until 2026-12-26 (owner: "decrease accuracy just a tad"). |
| Damage that lands | see right | | The damage per second on paper is the old drones', but far more shots hit. On Strike's circle, 630 m from the target and with perfect aim, the old spread put 11% of the shots on a target 5 m across, 23% on 10 m and 68% on 30 m; now all of them hit. That is 8.8, 4.4 and 1.5 times the damage, and half again on armor (`WcMath.fragmentHitFraction`). A full bay does 19,619 DPS (Strike) or 24,770 (CAP) if every shot hits, 29,136 or 37,072 on armor; the MAC does 27,771 and the Thor 30,428 on armor (Studio, 2026-12-28). |
| `Interval` / `GroupSize` / `GroupDelay` | 2 / 25 / 171 | 2 / 25 / 111 | Shots 3 ticks apart; 2.9 s (Strike) or 1.9 s (CAP) between bursts. A burst cycle lasts 243 or 183 ticks and does 25,000 damage before the armor bonus (37,500 on armor), the pace and base damage of the old 6 / 10 / 180 and 6 / 10 / 120. |
| `Fragment.Offset`, `AdvOffset` (round) | 1.645, y -0.126 | same | The nose gun's muzzle. WeaponCore adds `Offset` before it aims and the round's own `AdvOffset` after, so the forward part sits on the drone and the drop on the round. |
| Hangar `DelayUntilFire`, `RateOfFire`, `ShotsInBurst`, `FireFull` | 72, 60, 1, true | | The 1.2 s slide out of the bay (see [drone-bay/design.md](drone-bay/design.md)). A shot may take no longer than the slide (3600 / `RateOfFire` ticks), or the drone vanishes before the flying one is there. One shot per burst gives each drone its own slide; `FireFull` finishes a launch once it has begun. |
| `MaxSpawns`, `ParentDies` | 650, false | 12500, false | Strike: 650,000 base damage per drone, which prices the magazine (260,000 SC). CAP: more than it can fire, about 2,950 rounds in 6 minutes, so up to 2,950,000 base damage for the same magazine price, as before 2026-12-23; the drone stays up after its ammo runs out. |
| `MaxLifeTime` | 10800 (3 min) | 21600 (6 min) | Strike: room for pursuit, gun run and dive. CAP: the patrol length; the orbit's end condition matches it and `EndEvent = EndProjectile` detonates it. |
| `MaxTrajectory` | 30000 | - | Total distance flown, enough for a long chase of a 90 m/s rover. |
| `SteeringLimit`, `Aggressiveness`, `MaxLateralThrust` | 150, 2.5, 0.8 | same | Smooth banking turns and tracking, with enough lateral thrust to climb over terrain. |
| `TrackingDelay` | 20 | 20 | Metres past the slide before homing starts, so its first turn shows 45 to 50 m from the bay. 60 before 2026-12-24 (owner: "can the drones start guidance sooner"); sooner than 20, and it slides sideways through that turn. |
| `MaxChaseTime` | 0 | 180 | Strike keeps its first target until it dies; CAP re-picks the closest hostile every 3 s. |
| `OverideTarget`, `CheckFutureIntersection` | true, true | true, true | Picks its own target when launched without one; avoids terrain and obstacles. |
| `NoTargetExpire`, `Roam` | true, true | - | Roams after losing its target and self-destructs if it never had one. The orbit ends after 12 s without a target (`End3Value = 720`). |
| `AccelPerSec`, stages' `AccelMulti` | 300, 0.6667 | same | WeaponCore starts a shot at a 60th of `AccelPerSec`, so 200 dropped the drone behind the 15 m/s slide out of the bay for two frames; 300 never does. The stages hold the turning at the 200 m/s² the flight was tuned with. The first 20 m are flown straight in either case. |
| `OffsetRatio` | 0.05 | 0.05 | Slight drift so flight looks less mechanical. |
| Orbit `OffsetMinRadius` / `OffsetMaxRadius`, `OffsetTime` | 4, 180 | same | Shifts the circle's middle at random. The drone steers at a point 9 degrees round the circle, only 100 m ahead on Strike's and 50 m on CAP's, so a small shift is a big swerve. At the old 50 m every second both swung either way (CAP 185 degrees a second at worst, on a path 93 m wide; Strike 94 and 84 m). At 4 m every 3 s CAP turns 5 to 48 degrees a second on a path 8 m wide, Strike 0 to 28 on 9 m. Owner, 2026-12-24, of CAP: it "shifts its trajectory way too much with its offsets"; then yes to the same for Strike. |
| `ScanRange` | 3000 | 3000 | Matches the hangar's 3 km targeting range. |
| `FocusEviction`, `NoTargetApproach` | - | false, true | Keeps fighting when the HUD target is cleared; starts the CAP orbit with no target. |
| Orbit `AlternateModelForwardUp`, `ModelUp`, `ModelMaximumAngleToRotate` | true, acceleration, 60 | same | Looks only. WeaponCore flies a model at the up its bay had, so a bay pointing at the sky sent its drones round on their side. The orbit stage points the model's up along its acceleration less gravity instead, which is how a plane banks. The limit holds nose and roll alike: a quick redirect turns the path about 80 degrees per second, so at 30 the nose hung 40 degrees off it for 3 s and the drone slid sideways (owner, 2026-12-24); at 60 it stays within about 10. Faster rolls the drone further over on dunes. The dive stage allows 90, as the pull into it turns up to 97. Outside the stages the bay's up counts: before a Strike drone has a target. |
| `GravityMultiplier` | 0.001 | same | Makes `ModelUp` count gravity: at 0 WeaponCore leaves it out, and a drone flying straight would have no up. Too small to change the flight. |
| Orbit `PositionB` / `PositionC` / `Elevation` | Surface / Target / Target | Surface / Shooter / Target | B follows the ground under the drone (`AdjustPositionB`); C is the orbit center. Elevation from the target or shooter plane gives terrain clearance (see [Drone orbit terrain following](drone-orbit-terrain-following.md)). |
| `DesiredElevation`, `OrbitRadius` | 200, 600 | 150, 300 | Height above local ground and orbit radius. |
| Orbit end conditions | 625 spawns, 3500 m leash, target lost | lifetime | Strike dives after 25 bursts, or when the target gets 3.5 km away. |
| `SelfAvoidance`, `TrajectoryRelativeToB`, `LeadDistance` | - | true, false, 0 | CAP steers clear of the launcher and orbits it without lead offset. |
| Hangar `ClosestFirst`, `TopTargets` | true, 0 | | Always the closest hostile, no random shuffle. |
| Hangar `TrackTargets`, `AllowNoTargetFiring` | true, true | | The hangar tracks targets for its drones and can launch from the toolbar without a target. |

---
