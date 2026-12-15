# Gatling Turret: design document

Status: draft for owner review. Concept art: owner image (three-quarter front view, beige capsule radome,
hex plate, A-frame legs, round base disc, front-mounted 6-barrel gatling).

## Intent

Alternative to the vanilla gatling turret, and a replacement model for the Sentinel turret. Missile-turret
style subpart chain, with a spinning barrel subpart attached to the elevation subpart.

## Block

| Item | Value |
|---|---|
| Grid | Large |
| Block size | 3 x 3 x 3 cells (7.5 m cube) |
| Body | 1 x 1 x 2 cells in the bottom centre column (2.5 m wide, 5 m tall); the base may flare a little past one cell |
| Mount point | Bottom face, centre cell only |
| Conveyor | One large conveyor port on that bottom face |

Heights below are measured from the mount face (the bottom of the block).

## Parts and heights

| Part | Height (m) | Moves with | Notes |
|---|---|---|---|
Settled in blockout v7 (`GatlingTurret.blend`, renders `blockout_*.png`):

| Part | Height (m) | Moves with | Notes |
|---|---|---|---|
| Mount slab | 0.00 to 0.18 | fixed | Square with cut corners, 2.7 m across (0.1 m overhang per side); yellow conveyor port set into it, surround blended into the slab |
| Yellow conveyor port | -0.01 to 0.29 | fixed | Vanilla port section, 1.36 m square; reaches up into a round recess under the coin |
| Azimuth coin | 0.18 to 0.30 | azimuth | Straight-sided disc, 2.7 m across (meets the slab's flat edges); azimuth pivot on its centre at 0.18 |
| A-frame legs | 0.30 to 1.50 | azimuth | x = +-0.74 to 0.96, feet y = +-0.85, narrowing to the bearing; no pistons |
| Bearings | 1.05 to 1.65 | azimuth | Round bosses at the leg tops, radius 0.3 |
| Elevation pivot axis | 1.35 | (axis) | Left to right through the bearings |
| Trunnion shaft | 1.19 to 1.51 | elevation | Between the bearings |
| Ammo can | 0.90 to 1.73 | elevation | Front of the housing hung from the plate, 1.24 m wide |
| Electronics box | 1.05 to 1.73 | elevation | Back of the housing |
| Gun receiver and mantlet | 1.35 to 2.25 | elevation | Mantlet ring cuts into the radome front |
| Barrel axis | 1.80 | spin | 6 barrels, cluster radius 0.13 m, y = -0.6 to -3.5 (muzzle 0.25 m inside the block face) |
| Muzzle dummy | 1.93 | elevation | Tip of the uppermost barrel |
| Plate | 1.73 to 1.88 | elevation | 8-sided (square with cut corners), 2.3 m across |
| Radome | 1.88 to 4.53 | elevation | Radius 1.05 m, cylinder plus hemisphere cap |
| Camera window and dummy | 2.42 | elevation | Radome front, above the mantlet |

Owner's minimum: barrel base at least 1.75 to 2 m above the mount, so it clears blocks in front.

## Subpart chain (WeaponCore)

The block is a WeaponCore `ConveyorSorter`. WeaponCore reads the subpart names from its `MountPoints` entry, so
the names are ours to pick. Checked in the WeaponCore source (`Coreparts/Definitions/Gatlings.cs`,
`WeaponState.cs`): the vanilla gatling example uses `AzimuthPartId` `GatlingTurretBase1`, `ElevationPartId`
`GatlingTurretBase2`, `SpinPartId` and `MuzzlePartId` `GatlingBarrel`, and `HardPoint.Other.RotateBarrelAxis = 3`
(spin about the spin part's own Z axis; 1 = X, 2 = Y). `Loading.SpinFree` keeps the barrel spinning when not firing.

1. Main scene: plinth, base disc, conveyor port, mountpoint, conveyor highlight.
2. Azimuth subpart `MissileTurretBase1`: turntable, A-frame legs, pistons. Pivot on the vertical axis through
   the block centre. Its empty in the main scene, `subpart_MissileTurretBase1`, is turned 180 degrees about Z
   (2026-12-13, hub GVK-Settings#869): the G-menu placement ghost draws this subpart at the empty's full
   rotation, while the turret code keeps only its position, so an unrotated empty showed the ghost backwards.
   Keep it turned on every re-export. The ghost never draws the nested elevation and barrel subparts.
3. Elevation subpart `MissileTurretBarrels`: cradle, mantlet, hex plate, radome, camera window. Pivot on the
   leg bearing axis.
4. Spin subpart (proposed name `GatlingBarrel`): the 6-barrel cluster. Origin on the barrel axis, barrels along
   the axis WeaponCore spins (Z, value 3). Check the spin axis in game, since SEUT exports subparts facing the
   other way from main scenes.

WeaponCore does all the animation (azimuth, elevation, barrel spin); the model only supplies the subparts and
dummies. WeaponCore config (written after the model): `SpinPartId` = the spin subpart, `MuzzlePartId` =
`MissileTurretBarrels`, `AzimuthPartId` = `MissileTurretBase1`, `ElevationPartId` = `MissileTurretBarrels`,
`RotateBarrelAxis = 3`, `SpinFree` as wanted, elevation limits from below.

Dummies (owner):
- One muzzle dummy, `muzzle_projectile_001`, on the elevation subpart (not the spin part, so it does not
  spin), at the tip of the uppermost barrel, +Y pointing out along the barrel. With the cluster axis at about
  2.1 m and a cluster radius of about 0.15 m, the muzzle sits at about 2.25 m, which also helps the minimum
  height.
- Camera dummy behind the camera window on the elevation subpart.

## Materials (vanilla only, no baking)

| Part | Material | Colorable |
|---|---|---|
| Radome | `PaintedMetal_Colorable` (takes paint and skins) | yes |
| Barrels | dark non-colorable gun metal, chosen from the catalog at modelling time | no |
| Plinth, base, legs, cradle, hex plate | dark worn metal (candidate `PaintedMetalScratched_Darker`) | no |
| Camera window | glass or screen material from the catalog | no |
| Details | decals before geometry: vents, hazard stripes, panel lines | per decal |

## Shared with the Avenger

The Avenger turret's builder (`Source/AvengerTurret/builders/build_equipment.py`, `build_power_box`) copies the
power box parts (`Prev_El_ElecBox`, `Prev_El_ElecFins`, converter, lamp and their decals) from this file at x1.15.
Since 2026-12-01 the box's window is a 5.2 cm recess with a `BlackMetal` floor, the fins running down into it
(owner: the Avenger's 6 cm divided by 1.15), so the Avenger takes the recess from here and does not cut its own.
Any change to those objects here reaches the Avenger at its next build.

## Limits and other plans

- Elevation range: -20 to +85 degrees (owner). Slight clipping between subparts at the extreme angles is
  acceptable.
- Collision: at most 10 shapes per model; plan per subpart at modelling time.
- LODs: `tools/lods.py` (the Hurricane and Avenger method) builds LOD1 to LOD3 at 30 / 90 / 220 m from Main; rerun
  it after any change to Main, then export. Since 2026-12-02; the first LODs (25 / 60 m, no LOD3) left the LOD1
  radome faceted with scrambled shading (owner: "looks like broken trash").
- Build stages: BS1 to BS3 for the main scene.
- Shading (2026-12-14, hub GVK-Settings#869): every smooth part carries a Weighted Normal modifier (`FACE_AREA`,
  keep sharp) at weight 100, except `El_Radome` at 50: at 100 its big front panels pull their neighbours' normals
  10 faces up to 8 degrees off. The radome chin's two side facet fans shade flat (sharp edges). The electronics
  box's 20 rounded fin faces shade smooth and its other faces stay flat (smoothing the whole box folded its flat
  panels up to 48 degrees); the status lamp shades smooth, sharp by 30 degrees. `shading_check.py` evaluates
  modifiers only in the active scene, so run it with each scene active, and save the file with
  `GVK_GatlingTurret` active (`scene_checks.py` reads positions the same way).
- Forward marker (owner, 2026-12-14): `Az_DecalForwardArrow`, vanilla `Atlas2` piece #7 (white triangle), 0.338 x
  0.22 m on the hub plate in front of the centre ring, pointing forward, so the placement ghost (which draws the
  azimuth subpart but not the gun) shows which way the gun faces. `tools/lods.py` keeps it in LOD1 and LOD2.

## Open questions

1. Elevation range: settled, -20 to +85 degrees.
2. Muzzles: settled, one dummy on the elevation subpart at the uppermost barrel's tip.
3. Sentinel turret: settled, WeaponCore. Do you have its existing WeaponCore definition file, so the new
   model's subpart and dummy names can match it, or will the definition be written fresh?
