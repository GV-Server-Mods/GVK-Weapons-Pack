---
title: Weapon tuning notes
covers:
  - CoreParts/Ballistics_Cannon_Ammos.cs
  - CoreParts/Ballistics_HeavyRailgun_Ammo.cs
  - CoreParts/Ballistics_Railgun_Ammo.cs
  - CoreParts/Lasers_AMS_Ammos.cs
  - CoreParts/Lasers_Light_Ammos.cs
  - CoreParts/Missiles_HeavyMissile_Ammos.cs
  - CoreParts/Missiles_LightMissile_Ammo.cs
  - CoreParts/Missiles_LightMissile_Animations_Griffin.cs
  - CoreParts/Missiles_Rocket_Weapons.cs
  - CoreParts/Missiles_Siege_Ammos.cs
  - CoreParts/Missiles_Torpedo_Ammos.cs
  - CoreParts/Other_Drones_Ammos.cs
  - CoreParts/Other_Flare_Weapons.cs
  - CoreParts/Other_Warheads_Ammos.cs
checked: 2026-12-26
---

# Weapon tuning notes

Why some values in the CoreParts definitions are what they are. These notes were comments next to the values until the 2026-12-05 comment cleanup; comments that warn what breaks if a value changes stayed in the code. What each WeaponCore field does is in the [se-dev-weaponcore](https://github.com/GV-Server-Mods/se-dev-weaponcore) skill.

## Damage targets

| Ammo | Value | Aim |
| :--- | :--- | :--- |
| `LargeCalibreAmmo` (Artillery) | `BaseDamage = 6000` | Breaks one heavy or one light armor cube per round. |
| `LargeCalibreAmmoHE` (155 HE) | `Heavy = 0.5` | A third of AP's damage to Heavy Armor; Light Armor and equipment take HE's full 12,000 (hub GVK-Settings#761). |
| `SmallRailgunAmmo`, `SmallRailgunAmmo_NPC` | `BaseDamage = 66500` | A little more than four heavy armor cubes. |
| `SmallRailgunAmmo_Ares` | `BaseDamage = 33250` | Carried the same note at half the damage. |
| `HeavyRailgunAmmo` (Harbinger) | `BaseDamage = 1000000` | About 60 large heavy armor cubes' worth of damage (16,500 each). |

## Power and visuals

- **`Lasers_AMS`**: a low-power purple pulse for point defence. Its `EnergyCost = 0.3` was set by eye: the damage spreadsheet works from `BaseDamage`, but this ammo only deals `HealthHitModifier` damage to missiles.
- **`Lasers_Laser_Light_LG`**: styled as the blue Receptor laser.
- **`LargeCalibreAmmo`**: the base shell's tracer is the dark `Color(40, 40, 32)`; the `LargeCalibreAmmoHE` copy (155 HE) overrides it with the red-orange `Color(60, 20, 5)` and the `MD_BulletGlowMedRed` glow.
- **`Missiles_Siege_Fragment`**: the Longsword's warheads. The missile itself has `BaseDamage = 1` and splits into 10 of them; their 17,000 blasts (`AreaOfDamage.EndOfLife`) are its damage.

## Particle timers

The game has 1,024 emitter places. A one-shot effect holds one per part (switched-off parts too) for its `DurationMin`, then for that part's particle `Life`. So the timer (hub GVK-Settings#911) covers only what happens while the effect runs:

- each part's last burst (or the end of its `Particles per second`) plus its `Life var`;
- the light going dark;
- on an effect that follows a moving target (a hit or an end-of-life blast), the full life of any part with `Motion inheritance`. When the timer ends those particles stop following. `RailgunHitBlue` takes 3.6 s for its `Ashes`, where its bursts need only 2.1. A muzzle effect stays on its gun either way.

Never set 0: the effect would never end. The GVK-named copies (`MD_Explosion_AmmunitionSmall` and `Medium`, `MD_Muzzle_Flash_Autocannon` and `MediumCalibre`) are Keen's effects with only the name, `ParticleId` and timer changed. Copies leave the game's own uses of the originals alone.

## Smart missile steering

The Tuukka HE, Longsword MIRV, Griffin HE (all three: block, Straight, handheld) and Harpoon HE fly with `SteeringLimit = 90` (advanced steering); the Falcon drones with 150. In this mode WeaponCore sets the nose from the velocity each tick, so the nose stays on the flight path and swings no faster than the path bends: at most `AccelPerSec` ÷ speed: 1 to 4 degrees a tick when steering starts at `MinTurnSpeed` (80 m/s Tuukka and Longsword, 100 Griffins, 50 Harpoon and Falcons), and 14 (Harpoon) to 76 (Falcons) degrees a second at cruise, 46 on the Tuukka. 90 keeps the full turn; the owner passed this flight in runbook G32 (2026-12-20). `MaxLateralThrust` is not read while `SteeringLimit` is above 0; it holds the season's values (1 Tuukka, Longsword and Griffin Straight, 0.5 Griffin HE and Harpoon) in case steering goes back to basic. `tests/GVKWeapons.Tests/SmartSteering.cs` pins `SteeringLimit` and the launch swing from `MinTurnSpeed`, not `MaxLateralThrust`.

History (hub GVK-Settings#893, #896): Workshop WeaponCore `0b0b547`/`edc89ad` (2026-12-20) briefly read `MaxLateralThrust` as radians per tick and drew the nose on the thrust, which snapped noses; `4da52ab` (2026-12-21 15:59 UTC) reverted that, and its speed-cap slip (Smart rounds dropped to 1 m/s at top speed, `Projectiles/Projectile.cs:924`) was fixed in the Workshop upload of 2026-12-21 17:30 UTC. `DegreesPerSecLimit` (field 29, new in `4da52ab`) is not used: it turns the nose at a fixed rate apart from the velocity, so the nose can point off the path, and it holds course within about 7.6 degrees of the command.

## Drunk Griffin: one pass

A Drunk Griffin (`Griffin HE`) that misses drops its target and flies on until its range runs out (hub GVK-Settings#953). Straight and handheld Griffins keep chasing. Two approach stages in `Missiles_Missile_OnePass` do it, and neither changes the steering:

1. **On the way in:** ends once the missile is within 200 m of its target and has flown for 1 s.
2. **The pass:** ends 300 m from the target, or after 2 s for a slow missile circling closer than that. `ForceRetarget` then counts a second target, which is over `MaxTargets = 1`, so WeaponCore clears the target.

`TargetLossDegree` can't do this. WeaponCore turns the angle into a cosine and reads 0 or less as off, so 90 (these missiles) and 100 (Tuukka, Longsword, Harpoon) never trigger. Below 90 it would drop the target of any missile launched sideways or upward, before it had turned onto it.

Known limit: from about 150 m, fewer missiles hit a large target, since a second pass no longer counts. `griffin-drunk-one-pass` and `griffin-launch-away` (setk) test the flight.

## Shared definitions

- **Rocket turrets and launcher** (`Missiles_Rocket_Weapons.cs`): `ARYXHydraTurret`, `LargeMissileTurret` and `SmallMissileTurret` share `Missiles_Rocket_Targeting`; `LargeMissileLauncher` uses the shared fixed no-targeting definition.
- **Flare launchers** (`LargeFlareWC`, `SmallFlareWC`): `Other_Flare_Targeting` makes them launch on their own at missiles locked onto their grid.
- **`Large HE Fragment`** (`Other_Warheads_Ammos.cs`): its graphics block is only there to see the blast while debugging warhead damage.

## Griffin subparts

`Missiles_LightMissile_Animations_Griffin.cs` drives these model parts:

- Azimuth: `subpart_MissileTurretBase1`
- Elevation: `subpart_MissileTurretBarrels`
- Missiles: `subpart_Missile_1` to `subpart_Missile_36`
- Muzzles: `muzzle_missile_1` to `muzzle_missile_36`
- Doors: `subpart_Hatch_1` to `subpart_Hatch_4`
