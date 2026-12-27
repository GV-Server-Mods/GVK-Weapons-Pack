# Sentinel Gatling Turret: design

The model behind the Sentinel: a 3 x 3 x 3 large-grid WeaponCore turret with a 6-barrel gatling under a beige
capsule radome, on A-frame legs over a round turntable. It is the quality bar for GVK turret models; the Avenger
copies its barrels, mantlets and power box. Source: `SentinelTurret.blend` (scene `GT_Preview` shows it whole).
Until 2026-12-20 its files were named `GatlingTurret` (`GatlingTurret.blend`, `Models\GVK_GatlingTurret`,
`GVK_GatlingTurret.png`); they were renamed and re-exported unchanged (hub GVK-Settings#876, the owner's naming rule).

## Blocks

| Block | Mod | Notes |
|---|---|---|
| `KharakArsenal_SentinelTurret` | Kharak Arsenal | The player block |
| `KharakArsenal_SentinelTurret_NPC` | GVK_Weapons | "*NPC-Gatling* Sentinel Turret" |
| `SentinelTurret` | GVK_Weapons | Hidden legacy block for grids and blueprints that already hold it |

All three use `Models\GVK_SentinelTurret\GVK_SentinelTurret.mwm` and share the CoreParts `PartName` "Sentinel Turret"
(`CoreParts/Ballistics_Gatling_Weapons.cs`; Kharak Arsenal has an identical copy).

| Item | Value |
|---|---|
| Size | 3 x 3 x 3 cells (7.5 m cube); the body fills the bottom centre column, 2.5 m wide |
| Mount point and conveyor | Bottom face, centre cell only, one large conveyor port |
| Placement centre | `<Center x="1" y="0" z="1"/>`: placed by the middle of its base (owner, 2026-12-14) |
| Build stages | BS1 to BS3 at 33 / 66 / 100 % |
| LODs | LOD1 to LOD3 at 30 / 90 / 220 m, built by `tools/lods.py` from Main |
| Elevation | -20 to +85 degrees (owner); slight clipping between subparts at the extremes is accepted |

## Heights (from the mount face)

| Part | Height (m) | Moves with |
|---|---|---|
| Mount slab, 2.7 m across with cut corners | 0.00 to 0.18 | fixed |
| Azimuth coin (pivot at 0.18) | 0.18 to 0.30 | azimuth |
| A-frame legs and bearings | 0.30 to 1.65 | azimuth |
| Elevation axis, through the bearings | 1.35 | |
| Ammo can and electronics box | 0.90 to 1.73 | elevation |
| Barrel axis: 6 barrels on a 0.13 m radius, muzzles 0.25 m inside the block face | 1.80 | spin |
| Plate, 8-sided, 2.3 m across | 1.73 to 1.88 | elevation |
| Radome, radius 1.05 m | 1.88 to 4.53 | elevation |

The barrels sit at least 1.75 m above the mount so they clear blocks in front (owner).

## Subparts and dummies

WeaponCore reads the subpart names from the CoreParts entry and does all the motion.

1. Main: slab, conveyor port, mountpoint, conveyor highlight.
2. Azimuth `MissileTurretBase1`: coin, legs, bearings. Its empty `subpart_MissileTurretBase1` is turned 180 degrees
   about Z: the placement ghost draws this subpart at the empty's full rotation while the turret code keeps only its
   position, so an unturned empty shows the ghost backwards. Keep it turned on every export. The ghost never draws
   the elevation or barrel subparts.
3. Elevation `MissileTurretBarrels`: cradle, mantlet, plate, radome, camera window. Carries the muzzle and scope
   dummy `Sentinelmuzzle_1` at the uppermost barrel's tip, so the dummy does not spin.
4. Spin `SentinelBarrel`: the barrel cluster, spinning about its own Z (`RotateBarrelAxis` 3, `SpinFree`).

Loading: 1800 rounds a minute, one round every 2 ticks, with `BarrelSpinRate` 1500 (hub GVK-Settings#909: the 1500 written
before already fired 1800, since WeaponCore fires on whole ticks, and the spin rate keeps the old barrel spin).
Neither Sentinel uses WeaponCore bursts: each fires one load, then reloads. In a reload longer than 60 ticks the barrels
spin down, and they take 9 ticks to spin up again (`SessionUpdate.cs:950`, `WeaponController.cs:424`).
- On Kharak: 4 boxes of 30 (120 rounds), then a 192-tick reload, so 201 ticks (3.35 s) pass between bursts
  (hub GVK-Settings#904). Bursts longer than a box run in WeaponCore's shot-delay mode, which never ends the firing
  state, so the loop, flash and spin ran on through the pause.
- Kharak Arsenal: 1 vanilla box of 140 rounds, then a 182-tick reload, so 192 ticks (3.2 s) pass between bursts. Its
  sustained rate is 1,072 rounds a minute (1,787 DPS). The terminal reads 2.2% high, 1,096 rounds a minute, because it
  leaves out the reload's start tick and the spin-up (owner, 2026-12-26, hub GVK-Settings#909). It replaced 120-round
  bursts, which a reload cut short: the burst count resets on a reload, and a load that wasn't whole bursts ran on into
  the next one, 200 rounds with no pause. With one box a load every burst is 140, however few boxes the inventory holds,
  and a force-reload loses at most that one box.
The export swaps in the public block (`public-changes.psd1` `Members`). `AimingTolerance` 30.

## Look

| Part | Material | Paintable |
|---|---|---|
| Radome | `PaintedMetal_Colorable` | yes |
| Barrels | `BlackMetal` | no |
| Slab, legs, cradle, plate | dark worn metal | no |
| Details | vanilla decals before geometry | per decal |

- **Forward marker** (owner, 2026-12-14): `Az_DecalForwardArrow`, `Atlas2` piece #7 (white triangle), 0.338 x 0.22 m
  on the hub plate in front of the centre ring, so the placement ghost, which shows only the azimuth subpart, shows
  which way the gun faces. `tools/lods.py` keeps it in LOD1 and LOD2.
- **Ring gear** (owner, 2026-12-23): `Base_SlewGear`, a plain 32-sided rim, 1.85 m across, in the Anubis disc's
  `PaintedMetal_VeryDark`, open top and bottom because the turning disc and the slab close it. Its teeth are a decal,
  `Base_DecalSlewGear`: the gear band the Anubis uses (`Atlas4_Darker`, Atlas4 piece #6), unstretched, 64 blocks
  round, 4 cm tall from the slab up. Only the 1.5 cm gap under the turning disc shows it.
- **Shading** (2026-12-14): every smooth part carries a Weighted Normal modifier (`FACE_AREA`, keep sharp) at 100,
  except `El_Radome` at 50, where 100 pulled neighbouring normals up to 8 degrees off. The radome chin's side facet
  fans shade flat. The electronics box's rounded fin faces shade smooth and its flat panels stay flat; the status
  lamp shades smooth, sharp by 30 degrees.
- **Flash hiders:** the ring where each collar steps down to the barrel faces the breech; facing the muzzle, the
  game hid it and showed a gap.

## Shared with the Avenger

The Avenger copies the power box (`Prev_El_ElecBox`, `Prev_El_ElecFins`, converter, lamp and their decals) from
this file at x1.15, with its window a 5.2 cm recess on a `BlackMetal` floor. A change to those objects here reaches
the Avenger only when its power box is copied again.

## Known limits

- Collision: at most 10 convex shapes per model; subparts have none.
- Rerun `tools/lods.py` after any change to Main, before export.
