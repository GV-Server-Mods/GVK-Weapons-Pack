# Avenger PD Turret: design

The model and WeaponCore setup behind `KharakArsenal_AvengerTurret` ("*Gatling* Avenger Turret") and
`KharakArsenal_AvengerTurret_NPC`: a 3 x 3 x 3 large-grid point-defence turret with twin 6-barrel gatlings, a squat
straight-walled radome and an armoured plinth, on vanilla materials and built to the Sentinel's standard
(`Source/SentinelTurret/design.md`). It replaced the old `HWK_TwinPointDefense` model. Reference photos:
`ref_avenger_high3q.jpg`, `ref_avenger_low3q.png`, `ref_avenger_side.png`, local only until the owner says they can
go in a public repo. How to change the frozen model: `HANDOFF.md`.

A Kharak Arsenal gun since 2026-12-16 (hub GVK-Settings#868): this repo is its source, and Kharak-Arsenal's export
copies the player block with vanilla parts and a public name. The player id before the move, `GVK_AvengerGatlingTurret`,
stays as a hidden, non-Public "*Gatling* Legacy PD Turret" on the same WeaponCore definitions until a season wipe; the
old NPC id has no legacy block (owner, 2026-12-13: NPC content moves with no backwards compatibility).
The model, the weapon and ammo definitions and every firing value stayed the same.

## Block

| Item | Value |
|---|---|
| Type | `ConveyorSorter`, large grid, 3 x 3 x 3 cells (7.5 m cube) |
| Mount points | Bottom 3 x 3; the four sides' lower row, 3 x 1 |
| Interaction | 5 large conveyor ports (bottom and each side's lower centre): F opens the inventory, K the terminal. 1 terminal screen in the deck's rear rim: K |
| Inventory | 0.144 m3 |
| Mirroring | `MirroringY` Z, `MirroringZ` Y |
| Models | `Models\GVK_AvengerTurret\`: Main with LOD1 to LOD3, BS1 to BS3 and collision; subparts `_Azimuth`, `_ElevCenter`, `_MantletL`, `_MantletR`, `_Sight`, `_Barrel`, each with LOD1 to LOD3 |
| LODs | 30 / 90 / 220 m (`tools/lods.py`) |
| Icon | `Textures\GUI\Icons\Cubes\GVK_AvengerTurret.dds` (`tools/icon.py`, the Thor's lighting) |
| Heights | Barrel pivot 4.05 m above the mount face (the old Avenger's 4.08 m); top 6.91 m (old 6.96 m) |

## How it aims

The sight drum, recessed in the radome's front, is the aim weapon; the two guns are slaved to its target (owner,
2026-11-29). One WeaponCore entry tilts one part, and the sight and the pods tilt separately, so there are four:

| Entry | Moves | Notes |
|---|---|---|
| `GVK_AvengerTurret_Aim` | Azimuth `AvengerAzimuth`, elevation `AvengerSight` | Tracks and controls the turret, never fires; elevation -15 to +80 degrees |
| `GVK_AvengerTurret_PodDrive` | Elevation `AvengerElevCenter` only | Hidden; follows the sight's target, never fires |
| `_L`, `_R` | Toe-in on `AvengerMantletL/R` | The guns; +-20 degrees at 0.003 rad/tick (owner, 2026-12-02) |

- The pods pitch on `AvengerElevCenter`; the mantlets and barrels toe in and out inside each pod's well. The
  bottom barrel of each cluster fires, and the muzzle and scope dummies sit level with it.
- `PodDrive`'s `HardWare.Offset` y -0.0765 m corrects for WeaponCore pitching from the pods' box centre, which would
  land every round 7.65 cm low. Change it if the pods' box, the gun axis or the firing barrel moves.
- `PodDrive` turns at rate 0 with its own line-of-sight check off: a weapon that fails to track resets the target
  for all four, and the sight's check covers the shared target.
- The toe-in rate keeps a 180-degree slew's swing at 16.3 degrees, short of the stop, so no gun drops the shared
  target. Rerun `tools/toe_swing.py` before changing the rate or the stop.
- Line of sight is traced from `scope_sight`, 0.95 m past the lens, which clears the static collision by at least
  5 cm at every pitch (`tools/collision.py` `check()`); a shorter arm swings into the radome.
- Barrels spin about their own Z (`RotateBarrelAxis` 3).

## Owner decisions

- **Plinth:** the Heavy Turret Mount's body with the Thor's ports, crossbars and ring trench. Its sides are the finished
  3x3 mount's own geometry (owner, 2026-12-29): the wide 45 degree braces, joint and corner plates with their vents, back
  wall and girders, cut at the port plate's edge 0.91 m from the port's centre. The last build stage has the same sides. The
  port plates carry the gussets' seam 38 mm in from the edge, rounded at the corners on their 10 mm radius, their
  triangle vent in each corner and two rivets on each of the four sides, evenly between the vents, as on the Thor
  (owner, 2026-12-29); the last build stage shows the seam. The corner plates, top and underside, carry Keen's Structural
  Platform seam and five bolts, so four blocks meeting at a corner complete Keen's octagon (owner, 2026-12-29). The
  walls of the deck's troughs and ring trench are painted and their floors dark, as on the mount and the Thor (owner,
  2026-12-29). The
  azimuth ring sits low in the trench, with no stepped barbette; a taller body raises the barrels instead.
- **Terminal:** the Thor's screen in the same place, with no keypads beside the ports (owner, 2026-12-28). A 22 x 14 cm
  screen sits on top of the rear rim, just outboard of the trough, centred behind the guns (0, 3.59) (owner, 2026-12-29).
  The whole width of the rim dips for it, after Keen's Prototech drill ("Whole rim dips", owner, 2026-12-29): a flat
  floor 36 cm long, 24 mm down, between two slopes that drop over 30 mm each. The top and foot of each slope and both
  long sides carry the rim edge's own 14 mm chamfer and smooth shading, so the dip reads as one piece with the rim (owner,
  2026-12-29). A dark metal housing 28 x 17 cm stands on the floor, its top 8 mm below the rim, with a screw in each
  corner; the screen lies 14 mm below the rim. The picture is the blue ring display of the vanilla
  `CockpitFighter_Interior`, upright for a player behind the turret facing the guns. The detector box covers the
  housing and reaches 18 mm above the rim, because the collision stays flat at the rim's height over the dip and the use
  ray must meet the detector first.
- **Frame:** open braced X frames, legs inward, never boxed-in walls.
- **Guns:** the Sentinel's barrels, flash hiders and mantlets 1:1, barrels 0.75 m longer and set 0.20 m into the
  mantlet. Octagonal pods 0.86 x 0.98 x 1.20 m, the gun axis 6 cm above the pod axis. Kept off: cooling fins, cheek
  plate, rear scoop, breech cover, ammo door, status lamps, gas cylinder.
- **Power boxes:** the Sentinel's rounded box with its fins, copied at x1.15, the window a 6 cm recess on a
  `BlackMetal` floor.
- **Front armour plate:** the X-panelled plate on the equipment box stands upright (2026-12-14).
- **Radome:** straight-walled Sentinel style, seams as decals and nothing else on it (owner, 2026-12-01: "too many
  decals on the radome"). The camera sits in the lower body's front bay.
- **Decals:** Keen decals in place of small 3D bolts; the coin rim carries a seamless yellow and black `Atlas2` #66
  band; fillet welds on structural joints; no markings on the frames, braces, bearings or equipment box; labels only
  where a crew would meet them.

## Materials

| Surface | Material | Paintable |
|---|---|---|
| Radome, plinth outer plates, gun pods and their armour, front armour plate and its wings | `PaintedMetal_Colorable` | yes (pods, plate and wings since 2026-12-14, owner; the plate's X stays dark) |
| Plinth frame, azimuth collar, collar plate, mantlets | `PaintedMetal_Darker`; worn `PaintedMetalScratched_Darker` only on the X legs, base flanges, outrigger braces, coin rim and equipment box | no |
| Turret core, race and clamp rings, inner pockets | `PaintedMetal_VeryDark` | no |
| Barrels, clamp rings, flash hiders | `BlackMetal` | no |
| Bearing hubs, slew gear, conduits, port bars | `Metal_Dull` | no |
| Conveyor ports | `PaintedMetal_Yellow`, `Conveyor` | no |
| Terminal screen | `CockpitFighter_Interior` | no |

## Known limits

- Past 15 degrees of toe-in the barrels pass through the radome at high pitch; +-20 is the owner's setting for now.
- With the guns straight, a barrel passes over the screen while the turret points about 23 to 37 degrees to either side
  of straight back, at least 0.5 m above the deck (0.45 m at full toe-in). Pointing straight back, the barrels lie either
  side of it. K still works under a barrel, since the game tests the fixed base before the turning parts.
- The screen lies in the deck, 2.5 m above the plinth's foot. With the plinth sunk level with a hull, K works from up to
  about 4 m behind it, anywhere on the screen; with the turret on top of a hull, a player climbs onto the plinth or uses a port.
- The screen is in the finished model and LOD1 only: past 90 m the housing and screen are left out and the dip stays, as
  in the last build stage.
- Only the Main model has collision (4 convex shapes); subparts have none.
- The model is frozen: the builders are retired, and edits go through the editors in `HANDOFF.md` §4.
