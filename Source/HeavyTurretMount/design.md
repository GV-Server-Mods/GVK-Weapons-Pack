# Heavy Turret Mount Plate (`GVK_HeavyTurretMount_3x3x1`)

A 3x3x1 large-grid armored base for heavy turrets, with a large conveyor port at the centre of its top and bottom. Its sides follow Keen's Structural Platform on purpose, but look tougher (owner, 2026-11-07).

![The mount](hero.jpg)

The public mod Heavy Turret Mounts (`source/repos/MDK2 Mods/Heavy-Turret-Mounts`) carries this block under the same id, plus a 5x5x1 version, so blueprints move between Kharak and public worlds. A world loads one mod or the other. Only the look is shared: the public one takes full damage and has fewer parts and shorter build and grind times, and those values stay out of this mod (owner, 2026-12-25). A shape change here goes there too.

## Block

| | |
| --- | --- |
| Definition | `Content/Data/CubeBlocks/CubeBlocks_Other_Structural.sbc`, type `Conveyor` |
| Size | 7.5 x 7.5 x 2.5 m; decals reach 6 mm past the cell, as vanilla's do |
| Health | 140,310: nine times the parts of the Buster Armored Conveyor, Motor critical, 187 s weld time by the pack's formula (owner, 2026-11-07) |
| Armor | in `GVK_BusterArmor` (`CoreParts/Armor_Blocks.cs`), Heavy, 1.00 kinetic and energetic |
| Mount points | all six faces, whole |
| Conveyor ports | top and bottom centre only; the sides have none |
| Port highlight | none: the ports are `detector_conveyorline_N`, as on Keen's conveyors, so they only pass items. The block has no inventory, and with `detector_conveyor_N` anyone could open the ship's terminal there |
| Collision | one box, inside the main `.mwm` |

## Source

`GVK_HeavyTurretMount_3x3x1.blend` is the model's only source. The look is frozen (owner, 2026-12-25), so ask before changing a shape. Edit the file, then export with `../ThorTurret/tools/flush_export.py -- --sbc none`, which lays the side lines on the metal (a plain export leaves them 3 mm off), and check with `python ../ThorTurret/tools/side_line_check.py 3.75 <models>`. The block definition is kept by hand.

The scripts that first built it were removed on 2026-12-29; they are in git at commit `2d8c0dcb`, and the vanilla parts they cut from are in this .blend at commit `3eba6ef3`. Running one would undo the finished look. The Avenger's plinth sides are this .blend's own faces, cut at its port plates, and the Thor's are the 5x5x1 mount's: a change to the mount's sides goes to them too.

## Parts from Keen's models

- **Ports:** `Structural_5_platformConveyor`, in the clean yellow paint, dull metal and yellow shutter.
- **Sides:** `Structural_5_platform`, cut from 5 cells to 3. Its rim, girders, corner posts, brackets and braces line up with a vanilla platform next door: rim band 0.914 to 1.250 m from the middle, girder 0.756 to 0.904 m and 25 mm in, back wall 100 mm in.
- **Build stages 1 and 2:** the construction frames of `Structural_5_platformConnector`, cut the same way. That frame has a connector ring on top and conveyor ports on its sides, which promised ports the block doesn't have (owner, 2026-12-25: "the build stage is misleading"). So the sides are the plain `Structural_5_platform` struts, and the top has the same square port as the bottom.

## Look

- **Braces:** a mirrored W on each side at 45 degrees, 479 mm wide against Keen's 354 mm (owner, 2026-12-25: "stronger and more distinct look from the keen platforms"). The joint plates grew to match.
- **Trough:** 35 mm deep round the deck, painted walls and dark floor (owner, 2026-12-25), with a joint block over each of vanilla's rim joints.
- **Deck** (owner, 2026-11-07, "layout A"): the port's collar and the deck plate each have a closed outline, with 8 seams between them, 8 tie-down cleats and four corner plates. The first deck's extra hatches and vents looked "shotgun blasted" and are gone.
- **Corners:** the corner plate is Keen's Structural Platform one, line for line (owner, 2026-12-29: "match keen's seam better"). The seam meets the block's edge 0.98 m from the corner, runs straight for 0.35 m, then cuts across at 45 degrees with rounded bends, so four blocks meeting at a corner complete Keen's octagon. Five bolts sit where Keen's do, the seam carries on down the rim's side, and it clears the trough by 88 mm. Top and underside are the same.
- **Underside:** the same layout as the top (owner, 2026-11-29).
- **Riveted bands down the corners and joints were rejected** (owner, 2026-11-07: "randomly stuck onto the sides"). Leave them off.

## Seams and decals

- Every seam corner is mitred and every T-joint pointed. Decals write no depth, so the outlines come first in the mesh and the seams that end on them sit 1 mm higher.
- Decals sit 1.5 mm off the surface. The bracket vents sit 3.8 mm off, not vanilla's 5.3 mm: at the block's edge the game rounds positions to 2.9 mm steps, and vanilla's height read as floating (owner, 2026-11-29).
- The sides keep Keen's own shading. The port's sloped collar is shaded flat.

## Distance models and build stages

| Model | Triangles | From |
| --- | --- | --- |
| Finished | 9,214 | |
| Distance 1 / 2 / 3 | 5,508 / 3,344 / 1,332 | 10 / 45 / 90 m |
| Stage 1, 2, 3 | 3,982 / 4,926 / 8,662 | up to 33 / 66 / 100% built |

- The first distance model keeps every decal, the second keeps the seams and dark panels, and the third has none. The first two have flat sides with square corners, so their lines lie on the metal too.
- Each stage has its own three distance models, at the finished block's distances. On stages 1 and 2 the middle one is the near one without its small loose parts. Stage 3 is the finished shape in bare steel.
- Faces nobody can see are cut from every model.

## Known limits

- Stage 2 is an open frame, so you can see through it.
