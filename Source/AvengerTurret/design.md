# Avenger point-defence turret (`GVK_AvengerTurret`): design

A 3x3x3 large-grid point-defence turret: twin six-barrel gatlings on open braced X frames, a squat straight-walled radome with the sight in its front, and the Heavy Turret Mount's plinth. It uses only vanilla materials and is built to the Sentinel's standard (`Source/SentinelTurret/design.md`). The look is frozen: every change is an edit of `AvengerTurret.blend`, and an edit that moves a surface lays its decals again in the same step.

![From the front](hero_front.jpg)
![From behind, with the terminal screen in the deck's rear rim](hero_rear.jpg)

The reference pictures are another game's art, so they stay out of this public repo: `C:\Users\blayl\source\reference\GVK_Weapons\AvengerTurret`.

## Name and ids

| | |
|---|---|
| Player block | `ConveyorSorter/KharakArsenal_AvengerTurret`, "*Gatling* Avenger Turret" |
| NPC copy | `KharakArsenal_AvengerTurret_NPC`, "*NPC-Gatling* Avenger Turret" |
| Legacy | `GVK_AvengerGatlingTurret`, hidden, "*Gatling* Legacy PD Turret", until a season wipe |
| CoreParts | `GVK_AvengerTurret_Aim`, `_PodDrive`, `_L`, `_R` in `Ballistics_Gatling_Weapons.cs` |
| Model files | `Models\GVK_AvengerTurret\*`, `Textures\GUI\Icons\Cubes\GVK_AvengerTurret.dds` |

This repo is the gun's source; Kharak Arsenal's export copies the player block with vanilla parts and a public name.

## Block

| | |
|---|---|
| Size | 3 x 3 x 3 large cells; the plinth is the bottom cell (z -3.75 to -1.25), the deck is its top |
| Mount points | the whole bottom face and the bottom row of each side; `MirroringY` Z, `MirroringZ` Y |
| Movement | elevation -15 to +80 degrees, full azimuth, each gun toes in or out up to 20 degrees |
| Heights above the mount face | gun pivot 4.05 m, top 6.91 m |
| Inventory | 0.45 m3, `InventorySize` on the WeaponCore entries; WeaponCore ignores the block's `InventoryMaxVolume` |
| Triangles | 75,517; LOD1 50,083 at 30 m, LOD2 15,799 at 90 m, LOD3 5,662 at 220 m |
| Build stages | BS1 to BS3 at 0.33, 0.67 and 1.00, each the whole outline with the guns at rest |
| Collision | four convex shapes on the fixed base: plinth box, turntable, body, radome; subparts have none |

## How it aims

The sight drum in the radome is the aim weapon, and the two guns are slaved to its target (owner, 2026-11-29). One WeaponCore entry tilts one part, and the sight and the pods tilt separately, so there are four:

| Entry | Moves | Notes |
|---|---|---|
| `_Aim` | azimuth `AvengerAzimuth`, elevation `AvengerSight` | tracks and controls the turret, never fires |
| `_PodDrive` | elevation `AvengerElevCenter` only | hidden; follows the sight's target, never fires |
| `_L`, `_R` | toe-in on `AvengerMantletL` and `AvengerMantletR` | the guns; +-20 degrees at 0.003 rad/tick (owner, 2026-12-02: "at least for now") |

- **Firing barrel:** the bottom barrel of each cluster fires, so the muzzle and scope dummies sit level with it (owner, 2026-11-29).
- **Pod height:** WeaponCore pitches the pods from their box centre, 7.65 cm above the firing barrels. `PodDrive`'s `Offset` y -0.0765 corrects that; without it every round lands 7.65 cm low. Change it if the pods' box, the gun axis or the firing barrel moves.
- **Shared target:** all four entries share the sight's target, and any one that fails to track drops it for all. `PodDrive` therefore turns at rate 0, because stepping its unused azimuth leaves its narrow window two ticks into a swing. Its own line-of-sight check is off, since the sight's check covers the target. Keep the sight's on.
- **Toe-in rate:** at 0.003 a 180 degree slew swings a gun 16.3 degrees, short of the stop, so no gun drops the target. Run `tools/toe_swing.py` before changing the rate or the stop.
- **Line of sight** is traced from `scope_sight`, 0.95 m past the lens. A ray that meets the turret's own collision drops the target, and a shorter arm swings into the radome as the sight pitches up. The scope clears every shape by 12 cm at every pitch; `check()` in `tools/collision.py` tests it.
- Barrels spin about their own long axis (`RotateBarrelAxis` 3).

## Plinth

- **Body and sides** are the finished 3x3x1 Heavy Turret Mount's own geometry, so the two match side by side (owner, 2026-12-29). The sides are cut at the port plate's edge, 0.91 m from the port's centre, so more of the braces shows (owner, 2026-12-28).
- **Corners:** the corner plate is Keen's Structural Platform one, line for line, with five bolts, top and underside, so four blocks meeting at a corner complete Keen's octagon (owner, 2026-12-29). Measurements: the mount's design doc.
- **Port plates** are the Thor's: a seam 38 mm in from the edge, rounded at the corners on a 10 mm radius, a triangle vent in each corner, and two rivets on each of the four sides, evenly between the vents (owner, 2026-12-29).
- **Troughs and ring trench:** painted walls and dark floors (owner, 2026-12-29). The turntable sits low in the trench, with no stepped barbette.
- **Terminal:** the Thor's 22 x 14 cm screen on top of the rear rim, just outboard of the trough, centred behind the guns (0, 3.59); no keypads beside the ports (owner, 2026-12-28 and 29). The whole width of the rim dips for it, after Keen's Prototech drill: a flat floor 36 cm long, 24 mm down, between two slopes that drop over 30 mm each. The slopes and long sides carry the rim edge's 14 mm chamfer and smooth shading. The dark housing, 28 x 17 cm, tops out 8 mm below the rim with a screw in each corner, and the screen lies 14 mm below the rim. The picture is the blue ring display of `CockpitFighter_Interior`, upright for a player behind the turret facing the guns. The detector box reaches 18 mm above the rim, because the collision stays flat over the dip and the use ray must meet the detector first.

## Turret

- **Frame:** open braced X frames, legs inward, never boxed-in walls.
- **Guns:** the Sentinel's barrels, flash hiders and mantlets 1:1, the barrels 0.75 m longer and set 0.20 m into the mantlet. The pods are octagonal, 0.86 x 0.98 x 1.20 m, with the gun axis 6 cm above the pod axis.
- **Radome:** straight walls, seams as decals and nothing more on it (owner, 2026-12-01: "too many decals on the radome").
- **Front armour plate:** upright, with a split X that stays dark, and short side wings angled 30 degrees toward the legs.
- **Power box:** the Sentinel's rounded box with its fins at 1.15 times the size; the window is a 6 cm recess on a `BlackMetal` floor.
- **Turntable rim:** a seamless yellow and black band, `Atlas2` #66.
- **Decals and welds:** Keen decals in place of small 3D bolts, and fillet welds on structural joints. Labels go only where a crew would meet them; the frames, braces, bearings and equipment box carry none.
- **Worn edges** only on the X legs, base flanges, outrigger braces, turntable rim and equipment box.
- **Turned down by the owner, so leave off:** cooling fins, cheek plates, rear scoops, breech covers, ammo doors, status lamps and a single gas cylinder on the pods; hazard stripes round the gun wells and on the legs; a wider port frame that hides the braces.

## Materials

| Surface | Material | Paintable |
|---|---|---|
| Radome, plinth outer plates, gun pods and their armour, front armour plate and its wings | `PaintedMetal_Colorable` | yes |
| Plinth frame, azimuth collar, collar plate, mantlets | `PaintedMetal_Darker`; worn edges `PaintedMetalScratched_Darker` | no |
| Turret core, race and clamp rings, inner pockets | `PaintedMetal_VeryDark` | no |
| Barrels, clamp rings, flash hiders | `BlackMetal` | no |
| Bearing hubs, slew gear, conduits, port bars | `Metal_Dull` | no |
| Conveyor ports | `PaintedMetal_Yellow`, `Conveyor` | no |
| Terminal screen | `CockpitFighter_Interior` | no |

## Interaction points

| Detector | Lights up | Use |
|---|---|---|
| `detector_conveyor_1` to `_5` | the four side ports and the bottom port | conveyor connection; F opens the inventory, K the terminal |
| `detector_terminal_1` | `Pl_Screen_section_1`, the screen in the rear rim | terminal |

## Subparts

| Scene | Holds | Origin in its parent | Empties |
|---|---|---|---|
| `GVK_AvengerTurret` | plinth, ports, terminal, detectors | block centre | `subpart_AvengerAzimuth` |
| `_Azimuth` | turntable, X frames, drives, drums, radome | (0, 0, -1.25), turned 180 degrees | `subpart_AvengerElevCenter`, `subpart_AvengerSight` |
| `_ElevCenter` | cross shaft and both pods | (0, 0, 1.55) | `subpart_AvengerMantletL`, `_R`; `muzzle_center`, `scope_center` |
| `_MantletL`, `_MantletR` | mantlet cone and its ring seam | (∓1.75, 0.46, 0.06) | `subpart_Barrels_L` or `_R` at (0, 0.14, 0); `muzzle_missile_1` or `_2`; `scope_L` or `_R` |
| `_Barrel` | the six barrels, shared by both guns | in the mantlet | none |
| `_Sight` | the sight drum | its tilt axis in the radome's front | `muzzle_sight`, `scope_sight` |

The main scene faces -Y and the subpart scenes +Y.

## Changing and exporting

After an edit, run the tools that apply, then export with the Thor's `flush_export.py -- --sbc none`, which lays the plinth's side lines on the metal; a plain export leaves them 3 mm off (the block definitions are kept by hand). Check with the Thor's `side_line_check.py 3.75 <plinth models>`. Render the icon last. Then regenerate Kharak Arsenal's copy.

| Tool | Does |
|---|---|
| `tools/build_stages.py` | BS1 to BS3, run on `AvengerTurret_before_freeze.blend`, which holds the whole turret in one scene. Rebuild only BS3 (`-- 3`): BS1 and BS2 come from the mount's stages, which no longer have the side ports the Avenger's show |
| `tools/lods.py` | LOD1 to LOD3, with the Thor's `lods.py` |
| `tools/collision.py` | the collision shapes and the sight's line-of-sight check |
| `tools/icon.py` | the block icon, with the Thor's renderer and lighting |
| `tools/toe_swing.py` | how far a gun swings sideways during a slew, for a given toe-in rate |

The scripts that first built the model were removed on 2026-12-29; they are in git at commit `2d8c0dcb`.

## Known limits

- Past 15 degrees of toe-in the barrels pass through the radome at high pitch.
- With the guns straight, a barrel passes over the screen while the turret points about 23 to 37 degrees to either side of straight back, at least 0.5 m above the deck (0.45 m at full toe-in). K still works under a barrel, since the game tests the fixed base before the turning parts.
- The screen lies in the deck, 2.5 m above the plinth's foot. With the plinth sunk level with a hull, K works from up to about 4 m behind it, anywhere on the screen; with the turret on top of a hull, a player climbs onto the plinth or uses a port.
- The screen is in the finished model and LOD1 only: the build stages have none, and past 90 m the housing and screen are left out and the dip stays.
