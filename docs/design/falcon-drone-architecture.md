---
title: Falcon combat drone architecture (`AryxSmallFighterHangar`)
covers:
  - CoreParts/Other_Drones_Weapons.cs
  - CoreParts/Other_Drones_Ammos.cs
checked: 2026-12-05
---

# Falcon combat drone architecture (`AryxSmallFighterHangar`)

#### 1. Falcon Strike (Offense Mode - `Others_Drone_Offense_Advanced`)
- **ProNav Flight Dynamics**: `AltNavigation = false`, `SteeringLimit = 150`, `MaxLateralThrust = 0.8f` for natural aerodynamic curved flight and banking rather than rigid ZeroEffort lines.
- **Combat Orbit**: 600m radius combat orbit with 200m terrain contouring clearance, delivering 250 fragment rounds (25 ten-round bursts) with velocity-lead prediction (`PointType = Lead`).
- **Autonomous Hunter AI (`OverideTarget = true`)**: Seamlessly acquires the nearest armed hostile within 3km when launched blind without an active HUD target lock.
- **3.5km Pursuit Leash**:
  - `NoTargetApproach = false`: Skips approach execution on Frame 1 when no target is locked, preventing `DistanceToTarget` from false-tripping against $(0,0,0)$.
  - `EndCondition2 = DistanceToTarget` (`3500m`): Actively leashes pursuit so the drone breaks orbit and dives/self-destructs if a fleeing target pulls $>3.5\text{km}$ away from the drone.
- **Single-Stage Kamikaze Finisher**:
  - `EndCondition1 = RelativeSpawns` (`End1Value = 250`), `EndEvent = DoNothing`.
  - When all 250 fragment rounds are spent, the orbit approach naturally concludes, and WeaponCore falls back to base `Guidance = Smart`, plunging directly into the target hull for **20,000 damage**.

#### 2. Falcon CAP (Defense Mode - `Others_Drone_Defense_Main`)
- **Carrier/Rover Defense Umbrella**: Orbits the launcher grid at a tight 300m radius (`PositionC = Shooter`, `Orbit = true`) with 150m terrain contouring clearance (`DesiredElevation = 150`).
- **Target-Free Hangar Launch**: `AllowNoTargetFiring = true` on `HardPoint.Other` enables blind launching from cockpit toolbar without requiring an active HUD/radar lock.
- **Deterministic Threat Prioritization**:
  - `OverideTarget = true` + `Targeting.ClosestFirst = true` + `Targeting.TopTargets = 0` (disables RNG shuffling for deterministic closest-target priority).
  - `MaxChaseTime = 180`: Re-evaluates active threats every 3 seconds to dynamically switch fire to closer hostiles.
- **Sustained Gunship Fire**: 10-round autocannon bursts with lead prediction (`PointType = Lead`, `Proximity = 3000`) and a 5,000 round ammunition reserve for a full 6-minute patrol (`MaxLifeTime = 21600`) before safely detonating with a 20,000 damage explosion.

#### 3. Tuning values

These were comments next to the values in `Other_Drones_Ammos.cs` and `Other_Drones_Weapons.cs` until the 2026-12-05 comment cleanup. Comments that warn what breaks if a value changes stayed in the code.

| Value | Strike | CAP | Why |
| :--- | :--- | :--- | :--- |
| Gunship fire `Interval` / `GroupDelay` | 6 / 180 | 6 / 120 | Shots 100 ms apart; 3 s (Strike) or 2 s (CAP) between bursts. |
| `MaxSpawns`, `ParentDies` | - | 5000, false | Enough rounds for the whole patrol; the drone stays up after its ammo runs out. |
| `MaxLifeTime` | 10800 (3 min) | 21600 (6 min) | Strike: room for pursuit, gun run and dive. CAP: the patrol length; the orbit's end condition matches it and `EndEvent = EndProjectile` detonates it. |
| `MaxTrajectory` | 30000 | - | Total distance flown, enough for a long chase of a 90 m/s rover. |
| `SteeringLimit`, `Aggressiveness`, `MaxLateralThrust` | 150, 2.5, 0.8 | same | Smooth banking turns and tracking, with enough lateral thrust to climb over terrain. |
| `TrackingDelay` | 60 | 60 | Lets the drone climb out of the hangar before homing starts. |
| `MaxChaseTime` | 0 | 180 | Strike keeps its first target until it dies; CAP re-picks the closest hostile every 3 s. |
| `OverideTarget`, `CheckFutureIntersection` | true, true | true, true | Picks its own target when launched without one; avoids terrain and obstacles. |
| `NoTargetExpire`, `Roam` | true, true | - | Roams after losing its target and self-destructs if it never had one. The orbit ends after 12 s without a target (`End3Value = 720`). |
| `OffsetRatio` | 0.05 | 0.05 | Slight drift so flight looks less mechanical. |
| `ScanRange` | 3000 | 3000 | Matches the hangar's 3 km targeting range. |
| `FocusEviction`, `NoTargetApproach` | - | false, true | Keeps fighting when the HUD target is cleared; starts the CAP orbit with no target. |
| Orbit `PositionB` / `PositionC` / `Elevation` | Surface / Target / Target | Surface / Shooter / Target | B follows the ground under the drone (`AdjustPositionB`); C is the orbit center. Elevation from the target or shooter plane gives terrain clearance (see [Drone orbit terrain following](drone-orbit-terrain-following.md)). |
| `DesiredElevation`, `OrbitRadius` | 200, 600 | 150, 300 | Height above local ground and orbit radius. |
| Orbit end conditions | 250 spawns, 3500 m leash, target lost | lifetime | Strike dives after 25 bursts, or when the target gets 3.5 km away. |
| `SelfAvoidance`, `TrajectoryRelativeToB`, `LeadDistance` | - | true, false, 0 | CAP steers clear of the launcher and orbits it without lead offset. |
| Hangar `ClosestFirst`, `TopTargets` | true, 0 | | Always the closest hostile, no random shuffle. |
| Hangar `TrackTargets`, `AllowNoTargetFiring` | true, true | | The hangar tracks targets for its drones and can launch from the toolbar without a target. |

---
