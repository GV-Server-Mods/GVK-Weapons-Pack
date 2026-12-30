# Thor heavy cannon turret (`GVK_ThorTurret`): design

A twin 480 mm turret on a 5x5 heavy mount: a wide angular gunhouse with a rear bustle, two long barrels on an open trunnion drum, and a truss-sided plinth whose deck carries the turret's service gear. The look is frozen: every change is an edit of `ThorTurret.blend`, and an edit that moves a surface lays its decals again in the same step.

![From the front](hero_front.jpg)
![From behind, with the terminal screen in the deck's rear rim](hero_rear.jpg)

## Name and ids

| | |
|---|---|
| Player block | `LargeMissileTurret/KharakArsenal_ThorTurret`, "*H.Cannon* Thor Turret"; publicly "Thor Heavy Cannon Turret" |
| NPC copy | `KharakArsenal_ThorTurret_NPC`, "*NPC-H.Cannon* Thor Turret" |
| Legacy | `ARYXHurricaneCannon`, hidden, "*H.Cannon* Legacy Turret", until a season wipe |
| CoreParts | `ThorTurret` (PartName "Thor Turret"), `ThorTurretAnims`, muzzle particle `MD_480_Muzzle_Thor` |
| Model files | `Models\GVK_ThorTurret\*`, `Textures\GUI\Icons\GVK_ThorTurret.png` |

It took the name Thor on joining Kharak Arsenal, whose guns keep no other author's names or ids. To rename it, replace `ThorTurret`, `Thor Turret` and `MD_480_Muzzle_Thor` here and in the repos that place it, then rename or re-export the models. Only the save-referenced ids keep an old name.

## Block

| | |
|---|---|
| Size | 5 x 5 x 3 large cells; the plinth is the bottom cell (z -3.75 to -1.25), the deck is its top |
| Mount points | the whole bottom face and the bottom row of each side; no mirroring |
| Movement | elevation -10 to +45 degrees, full azimuth; the gunhouse sweeps a radius of 7.3 m |
| Triangles | 82,902; LOD1 56,822 at 40 m, LOD2 21,484 at 120 m, LOD3 9,626 at 300 m |
| Build stages | BS1 to BS3 at 0.33, 0.66 and 1.00, each the whole outline with the guns at rest |
| Collision | three convex shapes: base box, disc (4.6 m radius), gunhouse (4.5 m radius); none on the service boxes, the terminal, the roof gear or the barrels |

## Plinth

- **Sides, rim, trough and underside** are the 5x5x1 Heavy Turret Mount's own geometry, so the two match side by side, with 8 tie-down loops, two on each side 4 m from its middle. The centre bay round each port is the Thor's and joins the mount's bands 0.91 m from the port's centre. The rim meets the dark bands above and below in a flush joint under one panel line, dark on the band and paintable on the rim, which runs unbroken along every side, stops only at the tie-down brackets and turns the corners on a mitre. The groove 0.36 m below it, and its twin at the foot, close round each corner with one flat piece across the bevel, as Keen's does. Each band and rim face carries one texture map end to end, so the wear doesn't jump. The lines lie on the metal itself, as on Keen's platform (owner, 2026-12-29: a gap reads as floating), which takes `tools/flush_export.py` in place of a plain export.
- **Plinth corners:** the corner plate is Keen's Structural Platform one, line for line (owner, 2026-12-29: "match keen's seam better"). The seam meets the block's edge 0.98 m from the corner, runs straight for 0.35 m, then cuts across at 45 degrees with rounded bends, so four blocks meeting at a corner complete Keen's octagon. Five bolts sit where Keen's do, the seam carries on down the rim's side, and it clears the trough by 88 mm. Top and underside are the same.
- **Port surround:** the Avenger's dark plate: it ends 0.91 m from the port's centre on every side, the rim runs straight across above and below it. Like the brace gussets, it has a seam 38 mm in from its edge, turning the corners on their 10 mm radius, and their triangle vent in each corner, the right angle toward the corner; two rivets on each of the four sides divide the space between its vents in thirds (owner, 2026-12-29). The jambs stand 1.2 cm over the 45 degree braces beside them, and a 4 cm bevel leads down to the yellow port. No grey shroud and no keypad. The bottom port keeps its paintable frame.
- **Deck:** the mount's deck pattern stretched to 5x5 round the slew disc. One planar paint map runs over every plate, trench and bevel, so the wear runs one way. A sunken rivet sits in every plate corner and nowhere else.
- **Trenches:** one runs round the disc, as wide as the mount's trough floor (18.2 cm), and one under each service box joins it to the trough.
- **Service gear:** pressure box with gauges, valves and pipes on one side, power cabinet and conduits on the other, power socket in one corner. The boxes stand 17 cm above the trench floor.
- **Cargo hatch and placard:** in the +X -Y field, a pocket with a hinged lid (0.91 x 1.36 m), and beside it a raised ammunition placard of the same width.
- **Terminal:** a 22 x 14 cm screen on top of the rear rim, just outboard of the trough, on the centreline behind the turret (0, 6.09) (owner, 2026-12-29). The whole width of the rim dips for it, as the hull of Keen's Prototech drill does round its screen ("Whole rim dips", owner, 2026-12-29): a flat floor 36 cm long lies 24 mm down, between two slopes that drop over 30 mm each. The top and foot of each slope and both long sides carry the rim edge's own 14 mm chamfer and smooth shading, so the dip reads as one piece with the rim (owner, 2026-12-29). A dark metal housing 28 x 17 cm stands on the floor, its top 8 mm below the rim, with a screw in each corner; the screen lies 14 mm below the rim. The picture is the blue ring display of the vanilla `CockpitFighter_Interior`, turned to face a player standing behind the turret. The detector box covers the housing and reaches 18 mm above the rim, because the collision stays flat at the rim's height over the dip and the use ray must meet the detector first.

## Turret

- **Bearing collar** (owner, 2026-12-29): one straight dark face, 6.20 m across, from the gunhouse floor down to the disc. That is 8 cm short of where the painted floor ends at the chin, and about 6.3 m is the most that fits. Keen's slanted pocket band (`Atlas4_Darker` piece 1) runs round it, 28 slots 180 mm tall. The disc's raised rim hides the collar's foot, so the slots sit higher than its middle: from a low side view they show 66 mm of face above and below. A recessed gap under the face was turned down. The collar has no inner wall or foot, and the disc under it carries no seams, rivets or cap where nobody can see them.
- **Centre brace:** a bolted, paintable housing round the middle of the drum. Its front stands forward of the gun slot, and its top runs back level into the slot's black wall, so no gap shows behind it. It belongs to the gunhouse and stays still while the guns elevate.
- **Gunhouse:** dark and paintable plates with silver bands, the roof stencil THOR 480MM, a periscope, a sensor dome and side boxes. The embrasure behind the drum is `BlackMetal`. Rivets are Keen's sunken head at 65 mm.
- **Welds** run only where two dark plates meet, mitred at every joint and ending rounded 2 cm short of painted metal. None runs where the dark armour or the centre brace meets the gun slot's black back wall.
- **Panel lines** are Keen's Atlas4 piece 3 in the variant of the paint under them. Corners are mitred, and a stem ends in a point on the line it meets.
- **Shading:** edges up to 65 degrees are smooth, 90 degree corners hard, and large flat faces stay flat. Keen's own parts keep their normals.

## Interaction points

| Detector | Lights up | Use |
|---|---|---|
| `detector_conveyor_1` to `_5` | the four side ports and the bottom port | conveyor connection; F opens the inventory, K the terminal |
| `detector_terminal_1` | `Pl_Screen_section_1`, the screen in the rear rim | terminal |
| `detector_inventory_1` | `Pl_CargoHatch_section_1`, the hatch pocket | inventory |

A mesh that a detector lights up needs a name ending in `_section_<n>`, or it shows no outline in game. All detectors stay on the fixed base, since the game ignores them in subparts.

## Subparts

| Scene | Holds | Origin in the block | Empties |
|---|---|---|---|
| `GVK_ThorTurret` | plinth, deck gear, ports, terminal, hatch, detectors | block centre | `subpart_MissileTurretBase1` (0, 0, 1.9) |
| `GVK_ThorTurret_Az` | bearing ring, gunhouse, bustle, roof gear | (0, 0, 1.9) | `subpart_MissileTurretBarrels` (0, 2.2, 0) |
| `GVK_ThorTurret_El` | drum, cones, ridges, lamps | trunnion axis (0, -2.2, 1.9) | `subpart_salvo_barrel_1`, `_2` (∓1.9, 2.5, 0); `muzzle_projectile_1`, `_2` (∓1.9, 9.38, 0); `camera` (0, 1.3, 0.9) |
| `GVK_ThorTurret_Barrel_1`, `_2` | left and right barrel with brake and stencils | cone tips (±1.9, -4.7, 1.9) | none |

- Subpart content is turned 180 degrees about Z, so the guns point +Y in their own scenes.
- `subpart_MissileTurretBase1` is turned 180 degrees too. The G-menu ghost uses the dummy's rotation and the placed turret doesn't, so without it the ghost shows the gunhouse backward.
- The azimuth origin sits at trunnion height because the game rounds positions more coarsely the farther they are from the origin, and the roof's decals need the finer steps.
- The two barrels are separate scenes because each has its stencils on the outboard side.

## Changing and exporting

After an edit, run the tools that apply, then export with `tools/flush_export.py -- --sbc none`, which runs se-dev-blender's `export_scenes.py` and lays the lines on the metal; a plain export leaves the base's 6 mm off and the turret's 1 to 3 mm. Name the scenes `GVK_ThorTurret GVK_ThorTurret_Az GVK_ThorTurret_El` to export the base, gunhouse and gun cradle (the block definitions are kept by hand). Check with `tools/side_line_check.py`. Render the icon last. Then regenerate Kharak Arsenal's copy.

| Tool | Does |
|---|---|
| `tools/shade_pass.py` | the base's shading rule |
| `tools/welds.py` | the weld network on the chin and bustle |
| `tools/build_stages.py` | BS1 to BS3; the base is the mount's own stage meshes, kept in the file as `Mount5x5_BS1` to `_BS3` |
| `tools/lods.py` | LOD1 to LOD3: panel lines only in LOD1, no decals in LOD3, lamps in every level. The Avenger and Sentinel run it too |
| `tools/collision.py` | the collision shapes |
| `tools/interaction_check.py` | checks mount faces, conveyor directions and detector cover |
| `tools/flush_export.py` | the export, for the Avenger and the 3x3x1 mount too. It leaves the gunhouse's rivets, which turn lumpy when moved, and its raised welds. Keep it the same as the Heavy Turret Mounts copy |
| `tools/side_line_check.py` | fails when a line floats or sinks in the built models: `python side_line_check.py 6.25 <base models>`, and `all <gunhouse and cradle models>` |
| `tools/icon.py` | the block icon, lit to match the other turrets |

The scripts that first built the model were removed on 2026-12-28; they are in git at commit `c3f82190`.

## Known limits

- At some angles the gunhouse's overhang passes over the cargo hatch.
- The gunhouse hangs over the screen while the guns point within about 48 degrees of straight ahead, with 1.9 m of room at straight ahead and 0.65 m at the lowest. K still works then, since the game tests the fixed base before the turning parts.
- The screen lies in the deck, 2.5 m above the plinth's foot. With the plinth sunk level with a hull, K works from up to about 4 m behind it, anywhere on the screen; with the turret on top of a hull, a player climbs onto the plinth or uses a port.
- The screen is in the finished model and LOD1 only: the build stages have none, and past 120 m the housing and screen are left out and the dip stays.
- 29 small decal triangles on the gunhouse's LOD1 lie under their surface, out of sight past 40 m.
