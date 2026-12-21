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
  - CoreParts/Other_Flare_Weapons.cs
  - CoreParts/Other_Warheads_Ammos.cs
checked: 2026-12-20
---

# Weapon tuning notes

Why some values in the CoreParts definitions are what they are. These notes were comments next to the values until the 2026-12-05 comment cleanup; comments that warn what breaks if a value changes stayed in the code. What each WeaponCore field does is in the [se-dev-weaponcore](https://github.com/GV-Server-Mods/se-dev-weaponcore) skill.

## Damage targets

| Ammo | Value | Aim |
| :--- | :--- | :--- |
| `LargeCalibreAmmo` (Artillery) | `BaseDamage = 6000` | Breaks one heavy or one light armor cube per round. |
| `SmallRailgunAmmo`, `SmallRailgunAmmo_NPC` | `BaseDamage = 66500` | A little more than four heavy armor cubes. |
| `SmallRailgunAmmo_Ares` | `BaseDamage = 33250` | Carried the same note at half the damage. |
| `HeavyRailgunAmmo` (Harbinger) | `BaseDamage = 1000000` | A little more than four heavy armor cubes. |

## Power and visuals

- **`Lasers_AMS`**: a low-power purple pulse for point defence. Its `EnergyCost = 0.3` was set by eye: the damage spreadsheet works from `BaseDamage`, but this ammo only deals `HealthHitModifier` damage to missiles.
- **`Lasers_Laser_Light_LG`**: styled as the blue Receptor laser.
- **`LargeCalibreAmmo`**: the base shell's tracer is the dark `Color(40, 40, 32)`; the `LargeCalibreAmmoHE` copy (155 HE) overrides it with the red-orange `Color(60, 20, 5)` and the `MD_BulletGlowMedRed` glow.
- **`Missiles_Siege_Fragment`**: its effect is purely visual.

## Smart missile steering

`MaxLateralThrust` is 0.99 on the Tuukka HE (`Missiles_HeavyMissile_Ammos.cs`), the Longsword MIRV (`Missiles_Siege_Ammos.cs`) and Griffin HE (Straight) (`Missiles_LightMissile_Ammo.cs`); it was 1 until 2026-12-20 (hub GVK-Settings#893). Workshop WeaponCore `0b0b547`/`edc89ad` briefly made it a turn limit in radians per tick, so 1 or more stalled a round with `SteeringLimit = 0`; `4da52ab` (live 2026-12-21) reverted that, so the field works as on master again and no under-1 rule applies (se-dev-weaponcore `references/quirks.md` §8). The 0.99 values can stay. The new build drops Smart ammo without `DegreesPerSecLimit` (field 29) to 1 m/s at its speed cap (`Projectiles/Projectile.cs:924`, hub GVK-Settings#896). The other missiles, torpedoes and drones already sit below 1 (0.5 to 0.8).

## Shared definitions

- **Rocket turrets and launcher** (`Missiles_Rocket_Weapons.cs`): `ARYXHydraTurret` and `LargeMissileTurret` share `Missiles_Rocket_Targeting`; `LargeMissileLauncher` uses the shared fixed no-targeting definition.
- **Flare launchers** (`LargeFlareWC`, `SmallFlareWC`): `Other_Flare_Targeting` makes them launch on their own at missiles locked onto their grid.
- **`Large HE Fragment`** (`Other_Warheads_Ammos.cs`): its graphics block is only there to see the blast while debugging warhead damage.

## Griffin subparts

`Missiles_LightMissile_Animations_Griffin.cs` drives these model parts:

- Azimuth: `subpart_MissileTurretBase1`
- Elevation: `subpart_MissileTurretBarrels`
- Missiles: `subpart_Missile_1` to `subpart_Missile_36`
- Muzzles: `muzzle_missile_1` to `muzzle_missile_36`
- Doors: `subpart_Hatch_1` to `subpart_Hatch_4`
