# Apollo turret: stage 1 report (model, before freeze)

Hub: GV-Server-Mods/GVK-Settings#866. Branch `Blaylock1988/hub-866-apollo-turret`, model as of h97 (2026-12-19), its look locked by the owner at h84 (2026-12-16), no pull request. Nothing is frozen: no LODs, build stages, CubeBlocks or CoreParts for the real block. For a look test in game the whole model at rest is exported as one fixed block (two box collisions) to a local test mod, `Mods\GVK_ApolloTest` (`tools/look_test.py`): h85 as `GVK_ApolloLookTest`, and h86 as `GVK_ApolloLookTestA` (gap lines in Keen's thin panel line) and `GVK_ApolloLookTestB` (gap lines in the classic seam); the owner picked A. h87 adds `GVK_ApolloLookTestC`, Keen's thin panel line on every painted face and dark #36 recesses. h88 adds `GVK_ApolloLookTestD` (C with paintable #36s) and `GVK_ApolloLookTestE` (D with the footprint 20% wider, scaled from the built model). h89 adds `GVK_ApolloLookTestF`, the wider footprint built in the builders with every detail at its true size and the radome's lines in Keen's chrome thin line. h90 adds `GVK_ApolloLookTestG`, F with the radome's classic seam back, the gap over the toothed ring closed and the cone's foot 6 cm wider. h91 adds `GVK_ApolloLookTestH`, G less its hidden caps. h92 adds `GVK_ApolloLookTestI`, the radome's lines in Keen's paintable thin line and mitred at every crossing, the drum's top seam and the shrouds' fold lines run on to their ends. h93 adds `GVK_ApolloLookTestJ`, I with a second bottom conveyor port under the block's centre cell, where the old Apollo's lay. The owner, of J in game (2026-12-18): "J looks fabulous". h95 adds `GVK_ApolloLookTestK`, J with the top sensor pod reworked (its bracket moved, a glass lens, a larger status light) and the radome hatch's pulls paintable. h96 adds `GVK_ApolloLookTestL`, K with no line round the dark footplate pads and their #36s whole. h97 adds `GVK_ApolloLookTestM`, L with the prow brackets' #36s back up under the edge: the default build. The owner, of M in game (2026-12-19): "looks great". The test mod now holds only M; the older look test blocks were removed (2026-12-19) and their `.blend` files stay in `C:\Users\blayl\source\reference\GVK_Weapons\apollo-turret\look-test`. The builders in `Source/ApolloTurret/builders/` rebuild the whole model headless (`build_all.py`); `design.md` holds every measurement and the reasons behind it.

## Where the model stands

![front](hero_front.png)

The Apollo is the Artemis railgun, unchanged and at Artemis scale, pitching on the Artemis's own trunnions between its two drum halves. The drum, the rear booms and the radome turn on a round paintable cone (version B), which stands over a fixed toothed ring sunk in the footplate. The footplate is the concept's arrowhead made 20% wider and longer about the turning axis (h89), 9.47 x 5.29 m on the floor, with armoured shrouds over the prow and the tail, dark pads round its foot, Keen's Terminal keypad screen on the tail shroud and the Artemis's conveyor port underneath. The white conical radome (1.75 m across) sits on the gun's right on a bolted arm.

- **Footprint:** 3 wide x 2 high x 5 long cells; the turning axis 2.5 m behind the block centre. Only the rear booms' outer corners leave the block, 0.20 m on the diagonals.
- **Elevation:** clear from -20 to +45 degrees (`tools/sweep_check.py`; first contact at +47.5). A breech pit cut down the cone's rear makes room for the breech.
- **Subparts:** fixed base, azimuth (cone, drum halves, booms, radome) and elevation (barrel and breech), under marker empties; `muzzle_projectile_1`, `detector_terminal_1` and `detector_conveyor_1` are placed.
- **Surface detail** is all vanilla decals 1.5 mm off the surface: Keen's thin panel line (Atlas4 #3 on `Atlas4_Colorable`, 16 mm) on paint since h88 (until then Keen's classic seam, `Decals_Atlas_A_01` #58, 37 mm) the same line on the radome's fixed white since h92 (the classic seam at 16 mm before, which faded out a few metres off in game), gap lines where one plate meets another (access hatches, the shrouds' sides), Keen's thin panel line (Atlas4 #3, paintable, 16 mm) in look test A and the classic seam in B, as #49 drew as a wide doubled line in the game, and the Atlas4 #3 dark line (16 mm) on dark metal. The underside has four dark panels, ribs and a keel for the rare look from below.
- **Triangles** (after the buried-face cull): base 8,546 (A) or 8,644 (B), azimuth 26,722 (A) or 26,729 (B), elevation 15,747; C 8,504, 26,682, 15,667; F 8,716, 26,767, 15,667; G 8,716, 26,755, 15,667; h91 (G less its hidden caps) 8,520, 26,676, 15,667; h92 (I) 8,546, 26,627, 15,644; h93 (J) 9,560, 26,627, 15,644.

Hero shots: `hero_front.png`, `hero_rear.png`, `hero_top.png` in this folder. Every round's work renders are outside git in `C:\Users\blayl\source\reference\GVK_Weapons\apollo-turret\renders\`.

## Checks on the h86 builds (A and B)

- No faces level with others (`tools/zfight_scan.py`); with the game's vertex packing, only 12 decals on their own surfaces, which the export's decal snap moves. No buried faces left (`tools/check_buried.py`). No inside-out parts (`tools/check_winding.py`).
- The skill's checks: shading PASS, scene PASS, `keen_check` 40 PASS, 7 WARN, 4 INFO. Decal fit, groove direction and decal facing clean; mitres 1,433 joints (B 1,431), 7 broken and 2 sharp, each the check's own (the gun's slanted fold cuts and the radome's line ends).
- Two builds of the same code match object for object.
- A Gemini critic looked over 51 close-ups and the hero shots before the lock and found two things: the tail vent's straps standing above the shroud (measured, their tops are 4 mm under its edge, as at the prow: no fault), and two drum lines behind the breech ending 9.5 mm short of the dark slabs that pitch with the gun (run on to the slabs in h84).
- The look test's export (h85) passed the skill's export checks (0 missing faces) after two fixes in the builders: a 1 mm strip of line left in each of the four slits between the nose's and the tail's dark slabs is cut away, and a line face left running against its run is turned back. Every line is otherwise laid as in h84. `setk lint` on the test mod passes.
- In the h85 look test the lines drew over the decals laid on them (hinges, #36 recesses, clamp bolts) and #49 drew as a wide doubled line. In h86 each line is cut away under what the game draws of a decal on it (line area left under them 0.44 mm^2, from 109,257 in h85), the decals on paint are the paintable variant and the gun's take the variant of the metal under them. Both blocks exported with 0 missing faces.
- Look test C (h87): checks as A (mitres 1,444/7/2, grooves 231 faces on the radome, 0 reversed; overlaps 70; line area under decals 0.40 mm^2), `keen_check` 39 PASS, 8 WARN, 4 INFO (two thin-line corners at the tail's slabs 0.12 mm off the surface, which the export's snap lifted). Export: 0 missing faces, every decal snapped.
- Look test F (h89): shading, scene, winding, buried faces and sweep clean; decal fit clean but the plate's generic count (its own fit check 892/0); overlaps 71; mitres 1,462 joints, 9 broken and 4 sharp, the two beyond h88's being the radome's line crossings, clean in a render; `keen_check` 39 PASS, 8 WARN, 4 INFO. Export: every decal snapped, 0 design faults, 0 missing faces. `setk lint` on the test mod passes.
- Look test G (h90): as F, but mitres 1,480 joints, 7 broken and 2 sharp, as h88; grooves 231 faces, 0 reversed; overlaps 76 (the clamps' recesses over their lines, which are cut away under them). Export: every decal snapped, 0 design faults, 0 missing faces. `setk lint` on the test mod passes.
- Warnings the owner accepted: plain big faces; sign size and inset; VeryDark as shadow fill (45%); the barrel glow as plain Emissive; `Metal_Dull` at 3%; the paintable share at 30% of the surface, under Keen's band of 40 to 81; 132 decals that round onto their surface in the game's vertex packing (stage 2's export snaps them).

## Where the old Apollo block is used (stage 2; nothing changed)

The owner decided on 2026-12-11 that the new Apollo is a brand new block and the old one is removed from the mod.

- `Content/Data/CubeBlocks/CubeBlocks_Ballistics_Railguns.sbc`: subtypes `ARYXRailgunTurret` (line 8) and `ARYXRailgunTurret_NPC` (line 189), models `Models\AWERailTurret\LG_ARYXRailgunTurret_Base*.mwm` with build stages; the Ares descriptions (lines 128, 385) name "the Apollo and Artemis".
- `Content/Data/BlockVariantGroups.sbc` lines 79 and 275; `Content/Data/BlueprintClasses.sbc` line 92.
- `CoreParts/Ballistics_Railgun_Weapons.cs`: SubtypeIds at lines 26 and 35, `PartName = "Apollo Turret"` at line 71.
- Weapon Studio data: `studio/data/curation.js`, `shipcore_groups.js`, `wc_defs_data.js`, `weapons_data.js`, `weapons_db.json`.
- Tests: `tests/test_damage.js`, `test_shipcore_groups.js`, `test_studio_smoke.js`.
- No NPC prefab or spawn group in this repo names it; other repos (encounters, ship core limits, block restrictions) were not searched.

## Decisions for stage 2 (settled by the owner, 2026-12-18)

1. **Elevation limits: -15 to +45 degrees**, as the old Apollo's WeaponCore definition, so its gameplay doesn't change (the model clears -20).
2. **Radome shell: fixed white** (`PlasticWhite`), as now; its panel lines take the block's paint (h92). Sheet `h93_radome_shell_paint.png`.
3. **The drum's inner walls: kept.** The Artemis's `ExhaustPipe` on the slot's walls is heat tempering, or bluing, not rust (the owner). Sheet `h93_drum_slot_walls.png`.
4. **Mount points: the whole plate.** Four rectangles on the bottom face stepped to the footplate's outline, in metres about the block's centre (x across, y along, front -y): x +-0.78 from y -3.52 to 5.95; x +-1.59 from -1.6 to 5.6; x +-2.1 from 0 to 4.5; x +-2.6 from 1.57 to 3.43. All take in the centre cell, so old Apollo installs attach. Sheet `h93_mount_points.png`.
5. **Retiring the old block:** new subtypes, with the old ones hidden for backwards compatibility in this pack; only the new subtypes in the public mod (the owner). As for the Sentinel and the Thor (gvk-wiki decision 2026-12-13, Kharak Arsenal block ids): a `KharakArsenal_<Name>` player id and its `_NPC` copy, and `ARYXRailgunTurret` kept as a hidden, non-Public legacy block on the same WeaponCore definition until a season wipe. The Sentinel and the Thor kept no legacy block for their old NPC id; whether `ARYXRailgunTurret_NPC` gets one is settled in stage 2. The name (Apollo, or Horus when the railguns move to Kharak Arsenal) is settled with that move. A placed legacy block keeps its type (`LargeMissileTurret`).
6. **Inventory: on the ACCESS hatch.** A `detector_inventory` over the prow's ACCESS 01 hatch decal, outlined by a flush decal-only highlight mesh (se-dev-blender, interaction-highlights).

## Stage 2 work already known

LODs, collision, build stages, mount points, the icon, the export (with decal snap), the SBC and CoreParts entries, and an in-game test runbook entry. The owner locked the model's look on 2026-12-16; stage 2's freeze retires the builders, and from then on the `.blend` is edited by hand.

## Before merging

The branch carries about 1.2 GB of work renders committed before the owner's 2026-12-14 rule on design files; they are now deleted from the branch, and a squash merge keeps them out of `main`'s history. `build-log.md` is the turn-by-turn log; it moves to the reference folder when the task closes.
