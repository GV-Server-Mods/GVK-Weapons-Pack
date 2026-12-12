# Apollo turret: stage 1 report (model, before freeze)

Hub: GV-Server-Mods/GVK-Settings#866. Branch `Blaylock1988/hub-866-apollo-turret`, last commit of the rounds `bfb8b95` (round 6), no pull request. Nothing is frozen: no LODs, build stages, collision, export, CubeBlocks or CoreParts.

## Where the model stands

The Apollo is the Artemis railgun, unchanged and at Artemis scale, sitting in its drum on a turning plate and toothed ring, on an eight-sided pedestal, on the concept's arrowhead base plate with the prow running forward under the barrel. The white conical radome sits on the gun's right on a bolted arm, with two scope tubes beside it.

Seven critic rounds ran, each with a fresh Fable critic that saw only the three reference images, the current renders and the owner's words. Six led to changes; round 7 led to none. The last three critics measured the plate's length, width, thickness and outline, the pedestal height, the turret axis, the bore height and the overall height within 1 to 5% of the sheet, and the radome's position, height and face matching the old Apollo. Rounds 5, 6 and 7 found three, one and no new real differences; what round 7 called real contradicts earlier rounds (below), so the loop ended there rather than swing the model back and forth.

## Kept and rebuilt from the inherited first pass

- **Kept:** the scripted builders and their layout, the Artemis import and its split into fixed base, azimuth and elevation parts under marker empties, the 3 x 2 x 5 footprint, the gun's seat on its own trunnions, the render, sheet and sweep tools.
- **Rebuilt:** the base plate (outline re-measured from the sheet at 147 px/m, sloping prow, edge pads, deck detail), the pedestal (measured twice), the gear ring and turning plate, the radome (the first pass had it backwards and 1.32 m; now the old one's shape at 1.75 m), its mount, all surface detail, and how normals are set (a new winding check found two parts inside out).

## Final renders

- Top: `C:\Users\blayl\orca\workspaces\GVK_Weapons\hub-866-apollo-turret\docs\design\apollo-turret\renders\final_top.png`
- Side: `C:\Users\blayl\orca\workspaces\GVK_Weapons\hub-866-apollo-turret\docs\design\apollo-turret\renders\final_side.png`
- Front: `C:\Users\blayl\orca\workspaces\GVK_Weapons\hub-866-apollo-turret\docs\design\apollo-turret\renders\final_front.png`
- Perspective: `C:\Users\blayl\orca\workspaces\GVK_Weapons\hub-866-apollo-turret\docs\design\apollo-turret\renders\final_persp.png`
- Radome side: `C:\Users\blayl\orca\workspaces\GVK_Weapons\hub-866-apollo-turret\docs\design\apollo-turret\renders\final_radome.png`
- All three flat views on one sheet: `C:\Users\blayl\orca\workspaces\GVK_Weapons\hub-866-apollo-turret\docs\design\apollo-turret\renders\final_sheet.png`

Each round's sheet is beside them (`r00_sheet.png` to `r06_sheet.png`). Work file: `C:\Users\blayl\source\reference\GVK_Weapons\apollo-turret\ApolloTurret.blend` (rebuilt by `Source/ApolloTurret/builders/build_all.py`).

## Footprint and radome

- **Footprint: 3 wide x 2 high x 5 long cells** (7.5 x 5.0 x 12.5 m), turning axis on the block's centre line 2.5 m behind the block centre (where the Artemis drum sits). Length holds the 12.45 m gun. Width: the rear booms' outer corners swing on a 3.95 m radius, so 3 cells keeps everything but those corners inside at every heading (they pass 0.20 m outside on the diagonals); 2 cells would let them sweep 1.45 m into neighbours. Height: 4.14 m to the radome top.
- **The radome rides the azimuth part** (turns with the turret, does not pitch). On the pitching part it would hang outside the drum halves that carry the gun and its arm would have to pass through the drum wall. It swings on a 3.6 m radius, inside the 3.75 m half-width, and overhangs the base plate's right edge at rest.

## What the last critic still found, not fixed

1. Pedestal too wide seen from the front (flanks 25 degrees against 19). The sheet's front view draws the foot 3.04 m wide and its side view 3.51 m; the model follows the top and side views. Two earlier critics called this the sheet disagreeing with itself.
2. Radome too short (length 0.60 of its diameter against 0.73). Round 6's critic measured the old one at 0.58 and asked for the shortening; my own reading of the old side view is about 0.6.
3. Nitpicks: front and rear pedestal flanks not equal on the sheet; diagonal pads as light panels (the sheet's top and side views disagree); pedestal panel slots and filled prow triangles (round 4 asked for both); rounder plate corners; gear ring tone (rounds 3 and 4 swung it both ways); a heavier radome bracket.

Standing, from several rounds: differences inside the gun (the sheet's front view draws it about 20% wider than the Artemis) and the rust-streaked inner slot walls, which are the Artemis's own `ExhaustPipe` material.

## Where the old Apollo block is used (stage 2; nothing changed)

- `Content/Data/CubeBlocks/CubeBlocks_Ballistics_Railguns.sbc`: subtypes `ARYXRailgunTurret` (line 8) and `ARYXRailgunTurret_NPC` (line 189), models `Models\AWERailTurret\LG_ARYXRailgunTurret_Base*.mwm` with build stages; the Ares descriptions (lines 128, 385) name "the Apollo and Artemis".
- `Content/Data/BlockVariantGroups.sbc` lines 79 and 275; `Content/Data/BlueprintClasses.sbc` line 92.
- `CoreParts/Ballistics_Railgun_Weapons.cs`: SubtypeIds at lines 26 and 35, `PartName = "Apollo Turret"` at line 71.
- Weapon Studio data: `studio/data/curation.js`, `shipcore_groups.js`, `wc_defs_data.js`, `weapons_data.js`, `weapons_db.json`.
- Tests: `tests/test_damage.js`, `test_shipcore_groups.js`, `test_studio_smoke.js`.
- No NPC prefab or spawn group in this repo names it; other repos (encounters, ship core limits, block restrictions) were not searched.

## Decisions for the owner before stage 2

1. **Elevation range.** The gun pitches clear from -20 to +20 degrees; at +22.5 the breech meets the turning plate. The old Apollo had -15 to +45. Reaching +45 needs about 0.75 to 0.85 m more height under the gun or a well for the breech, which changes the concept's low look.
2. **Radome size and paint.** 1.75 m across (four of six critics asked for 1.75 to 1.85 m; the coordinator saw a 1.32 m one as oversized). Its shell is `PlasticWhite`, fixed white as on the old Apollo; it could be made paintable instead.
3. **Pedestal width from the front** (item 1 above): keep the top view's width or narrow it across the plate to the front view's.
4. **Footprint and mount points.** The plate is 7.93 x 4.51 m, not a whole number of cells, inside a 3 x 5 cell floor. Stage 2 has to say where it mounts, or the plate could be trimmed to the cell grid.
5. **Old block removal.** The new subtype name, whether an NPC variant is needed as before, and what happens to placed `ARYXRailgunTurret` blocks in the world.
6. **Slot wall material**: keep the Artemis's scorch streaks or swap them on this block.
7. **Terminal, inventory and conveyor.** The Artemis's keypad and inventory detectors were removed because they would not work on a moving part; stage 2 puts them on the base. The bottom conveyor port is kept, centred under the axis.
8. **Detail method.** The deck lines, panels, pockets and pads are thin raised slabs, not cut into the mesh; stage 2 should turn the flat ones into vanilla decals where one fits, with the collision and LOD work.

Lesson filed: `C:\Users\blayl\source\reference\_lessons\inbox\se-dev-blender\2026-12-11-recalc-normals-flips-thin-slab.md` (bmesh `recalc_face_normals` turns a thin closed slab, and parts moved with `bm.transform`, inside out; set the winding from the signed volume and check it).

Skills used: se-dev-blender, se-dev-weaponcore, se-dev-kharak, python-guidelines.

Tests: on the final model, `tools/sweep_check.py` (gun clear of every azimuth and base part from -20 to +20 degrees), `tools/check_winding.py` (317 closed parts, none inside out) and the skill's `keen_check.py` (all rows pass except two warnings: smooth shading under 35 degrees 75% against a band of 83 to 99, and decal cover, from the Artemis's own decals). No repo tests apply: only Blender builders, render tools and design docs changed, no SBC, C# or exported model. Stage 2 adds the in-game runbook entry with the export.
