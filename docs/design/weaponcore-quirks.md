---
title: WeaponCore ModAPI discoveries and engine quirks
covers:
  - CoreParts/*.cs
  - VisualAmmo/*.cs
checked: 2026-12-20
---

# WeaponCore ModAPI discoveries and engine quirks

Generic WeaponCore behavior (targeting filters, `TopTargets` shuffling, `NoTargetApproach`, `PointType`, `TargetLossDegree` on orbiting drones, `AllowNoTargetFiring`, fire direction from the muzzle dummy, azimuth-only and follower turret parts, end-of-life bursts against missiles) lives in the [se-dev-weaponcore](https://github.com/GV-Server-Mods/se-dev-weaponcore) skill, `references/quirks.md`, with source citations. Lint CoreParts with its `audit_coreparts.py`. This page keeps only where GVK relies on or works around those quirks.

| Quirk | GVK workaround or value |
| :--- | :--- |
| **A reload restarts the burst count** | With `ReloadTime = 0` and `ShotsInBurst > 0`, a magazine that empties mid-burst swaps instantly and the next one fires a full burst straight away, with no `DelayAfterBurst` pause. The flare launchers rely on this (`Other_Flare_Weapons.cs`). |
| **Keen's visual ammo stays empty** | Keen's `VisualAmmoComponent` (the Torpedo Launcher's tube model) reads Keen's own gun, which WeaponCore never loads. A vanilla weapon definition with only the `Energy` magazine keeps Keen's gun from eating real ammo but leaves the tube empty. `VisualAmmo/TorpedoVisualAmmo.cs` copies WeaponCore's ready-to-fire state into Keen's gun as rounds of the display-only `GVK_TorpedoVisual` magazine. |
| **End-of-life bursts take a flat `HealthHitModifier` from each missile in the radius** | Bursts-to-kill is the same anywhere in the radius, so Proximity Flak's `HealthHitModifier` (`Ballistics_Flak_Ammos.cs`) alone sets how many missiles it kills. |
| **`MaxLateralThrust` and `SteeringLimit` work as on master again** (history) | Workshop WeaponCore `0b0b547`/`edc89ad` briefly made `MaxLateralThrust` a turn limit in radians per tick, so 1 or more stalled a Smart round with `SteeringLimit = 0`. `4da52ab` (live 2026-12-21) reverted it: 1 or more no longer stalls, and with `SteeringLimit` above 0 the nose follows the velocity again (hub GVK-Settings#893). `4da52ab` adds `SmartsDef.DegreesPerSecLimit` (field 29, unused here) and dropped Smart ammo without it to 1 m/s at its speed cap (`Projectiles/Projectile.cs:924`); the Workshop upload of 2026-12-21 17:30 UTC fixed that (hub GVK-Settings#896). Steering values: [weapon tuning notes](weapon-tuning-notes.md#smart-missile-steering). |
| **One definition mounts the player block, the NPC copy and a hidden legacy block** | The Sentinel, Avenger and Thor each list their `KharakArsenal_<Name>` player and `_NPC` ids plus the old player id (`SentinelTurret`, `GVK_AvengerGatlingTurret`, `ARYXHurricaneCannon`) in `Assignments.MountPoints`, so saves that still hold the old block keep a working gun until a season wipe (`Ballistics_Gatling_Weapons.cs`, `Ballistics_HeavyCannon_Weapons.cs`). |
| **Azimuth-only parts and followers** | The Avenger's toe-in mantlets are azimuth-only parts (same subpart for azimuth and elevation, `MinElevation == MaxElevation`). Its pod drive is an elevation-only follower with `RotateRate = 0` and `DisableLosCheck = true`, so it never drops the shared target (`Ballistics_Gatling_Weapons.cs`). |
| **Beams sometimes did not register a hit** (history) | The MAC (`Ballistics_MAC_Ammos.cs`) was built with a fragment to make sure a shot landed, and its `EnergyCost = 0.01071` (383.75 MW) was set so a beam hit plus the fragment would not deal double damage. The player MAC's fragment was empty and is now off (`Fragments = 0`); the NPC MAC still spawns `LargeRailgunSabot_NPC_Fragment`. The unused torpedo fragment ammo was removed the same way (6d4822e). |
| **Fixed weapons lost WeaponCore's terminal controls** (history) | Before WeaponCore's 2026-11-27 Workshop update (`BDCarrillo/WeaponCore` `98e3bf7`), the first `SmallMissileLauncherReload` block of a session hid WeaponCore's controls on every `SmallMissileLauncher` block until a world reload. GVK carried a terminal workaround until the fix shipped (hub GVK-Settings#814, #827). |
