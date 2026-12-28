# Thor heavy cannon turret (`GVK_ThorTurret`): design

A twin 480 mm turret on a 5x5 heavy mount: a wide angular gunhouse with a rear bustle, two long barrels on an open trunnion drum, and a truss-sided plinth whose deck carries the turret's service gear. The look is frozen: every change is an edit of `ThorTurret.blend`, and an edit that moves a surface lays its decals again in the same step.

![From the front](hero_front.jpg)
![From behind, with the terminal on the near corner](hero_rear.jpg)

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
| Triangles | 83,822; LOD1 57,149 at 40 m, LOD2 21,845 at 120 m, LOD3 9,679 at 300 m |
| Build stages | BS1 to BS3 at 0.33, 0.66 and 1.00, each the whole outline with the guns at rest |
| Collision | three convex shapes: base box, disc (4.6 m radius), gunhouse (4.5 m radius); none on the service boxes, the terminal, the roof gear or the barrels |

## Plinth

- **Sides, rim, trough and underside** are the 5x5x1 Heavy Turret Mount's own geometry, so the two match side by side, with 8 tie-down loops, two on each side 4 m from its middle. The centre bay round each port is the Thor's and joins the mount's bands at 1 m.
- **Port surround:** a dark border in a 2 m chamfered outline. The jambs stand 1.2 cm over the 45 degree braces beside them, and a 4 cm bevel leads down to the yellow port. No grey shroud and no keypad: the jambs are plain. The bottom port keeps its paintable frame.
- **Deck:** the mount's deck pattern stretched to 5x5 round the slew disc. One planar paint map runs over every plate, trench and bevel, so the wear runs one way. A sunken rivet sits in every plate corner and nowhere else.
- **Trenches:** one runs round the disc, as wide as the mount's trough floor (18.2 cm), and one under each service box joins it to the trough.
- **Service gear:** pressure box with gauges, valves and pipes on one side, power cabinet and conduits on the other, power socket in one corner. The boxes stand 17 cm above the trench floor.
- **Cargo hatch and placard:** in the +X -Y field, a pocket with a hinged lid (0.91 x 1.36 m), and beside it a raised ammunition placard of the same width.
- **Terminal:** a low sloped console on the rear corner plate at -X +Y, facing the turret, with the vanilla keypad on its 28 degree face. It stands 7.83 to 8.43 m from the slew axis, outside the gunhouse's sweep, and is 0.35 m tall. The barrels pass more than a metre over it at full depression.

## Turret

- **Gunhouse:** dark and paintable plates with silver bands, the roof stencil THOR 480MM, a periscope, a sensor dome and side boxes. The embrasure behind the drum is `BlackMetal`. Rivets are Keen's sunken head at 65 mm.
- **Welds** run only where two dark plates meet, mitred at every joint and ending rounded 2 cm short of painted metal. None runs where the dark armour meets the gun slot's black back wall.
- **Panel lines** are Keen's Atlas4 piece 3 in the variant of the paint under them. Corners are mitred, and a stem ends in a point on the line it meets.
- **Shading:** edges up to 65 degrees are smooth, 90 degree corners hard, and large flat faces stay flat. Keen's own parts keep their normals.

## Interaction points

| Detector | Lights up | Use |
|---|---|---|
| `detector_conveyor_1` to `_5` | the four side ports and the bottom port | conveyor connection; F opens the inventory, K the terminal |
| `detector_terminal_1` | `Pl_Keypad_Top_section_1`, the deck terminal | terminal |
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

After an edit, run the tools that apply, then export with se-dev-blender's `export_scenes.py -- --sbc none` (the block definitions are kept by hand). Render the icon last. Then regenerate Kharak Arsenal's copy.

| Tool | Does |
|---|---|
| `tools/shade_pass.py` | the base's shading rule |
| `tools/welds.py` | the weld network on the chin and bustle |
| `tools/build_stages.py` | BS1 to BS3; the base is the mount's own stage meshes, kept in the file as `Mount5x5_BS1` to `_BS3` |
| `tools/lods.py` | LOD1 to LOD3: panel lines only in LOD1, no decals in LOD3, lamps in every level. The Avenger and Sentinel run it too |
| `tools/collision.py` | the collision shapes |
| `tools/interaction_check.py` | checks mount faces, conveyor directions and detector cover |
| `tools/icon.py` | the block icon, lit to match the other turrets |

The scripts that first built the model were removed on 2026-12-28; they are in git at commit `c3f82190`.

## Known limits

- At some angles the gunhouse's overhang passes over the cargo hatch. The deck terminal is always clear.
- The keypad faces the deck, so a player uses it from on top of the plinth. From the ground they use a port.
- 29 small decal triangles on the gunhouse's LOD1 lie under their surface, out of sight past 40 m.
