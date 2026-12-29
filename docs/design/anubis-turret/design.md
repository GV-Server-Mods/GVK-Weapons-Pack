# Anubis railgun turret (`KharakArsenal_AnubisTurret`)

The Osiris railgun as a WeaponCore turret on a rotating pedestal, with a conical radome on its right side (hub GV-Server-Mods/GVK-Settings#866). Its model files are `Content/Models/GVK_AnubisTurret`.

![Front](hero_front.png)

![Rear](hero_rear.png)

![Top](hero_top.png)

What makes it read as the Anubis:

- The Osiris gun unchanged and at its own scale, pitching between the two halves of an upright drum, with the two capacitor booms behind.
- A white radome with a flat grey slab on its nose, on a bolted elbow arm on the gun's right.
- A round paintable cone with industrial clamps and a hazard stripe, on a toothed ring sunk in the footplate.
- A long arrowhead footplate with armoured shrouds over the prow and tail and dark pads round its foot.
- A keypad terminal screen on the tail shroud.

## Key decisions and why

- **A new block, not a reskin** (owner). The old Aryx turret `ARYXRailgunTurret` stays on its own model as a hidden, non-Public `*Railgun* Legacy Turret` until a season wipe. `ARYXRailgunTurret_NPC` has no legacy block: NPC content uses `KharakArsenal_AnubisTurret_NPC`. The public mod has only the new ids.
- **Swaps onto Aryx installs** (owner). Both turrets are 3 x 2 x 5 cells, the mount points take in the centre cell, and a second bottom conveyor port sits under the centre cell, where the Aryx turret's was, beside the one under the turning axis.
- **The gun is the Osiris 1:1.** Its pedestal, saddle post, floor shell and subpart-unsafe detectors are gone; the breech hangs on its own trunnions.
- **The drum turns but does not pitch.** It reads the same at every azimuth, its halves carry the trunnions, and pitching it would swing its rim into the turntable. The booms sit outboard of the channel and turn only, for the same reason.
- **The radome turns but does not pitch**, as a search radar would. On the pitching part its arm would have to slide through the drum wall.
- **The radome shell is fixed white** (`PlasticWhite`), as on the Aryx turret. Its panel lines take the block's paint.
- **The footplate and cone foot are 20 % wider and longer than the concept's** about the turning axis (owner). Lines, bolts, decals, chamfers and heights keep their true size.
- **The drum slot's `ExhaustPipe` walls stay:** heat bluing, not rust (owner).
- **Status light:** the sensor pod's light is on `Emissive`, which the game drives with the block's status in the block and its subparts. WeaponCore's charge glow drives `Emissive3` on the barrel rails and launch ring.

## Block and weapon

| What | Value |
|---|---|
| Ids | `KharakArsenal_AnubisTurret`, `KharakArsenal_AnubisTurret_NPC`, legacy `ARYXRailgunTurret` (all `LargeMissileTurret`, one WeaponCore definition, "Anubis Turret") |
| Size | 3 x 2 x 5 large cells, bottom mount face |
| Mount points | four overlapping strips stepped to the footplate's outline (`CubeBlocks_Ballistics_Railguns.sbc`) |
| Elevation | -15 to +45 degrees, as the Aryx turret; the model is clear from -20 and first touches at +47.5 |
| Azimuth | full turn |
| SBC | `<EmissiveColorPreset>Default</EmissiveColorPreset>`, without which the status light stays white |

## Measurements

Origin at the block centre; Blender `-Y` is the muzzle end, `-X` the gun's right.

| What | Value |
|---|---|
| Turning axis | `X 0, Y +2.50`; the barrel tip ends 5 cm inside the front face and the booms end on the rear face |
| Elevation axis | `(0, 2.50, 0.43)`, 2.93 m over the mount face |
| Footplate on the floor | 9.47 x 5.29 m: 3.52 m ahead of the block centre, 5.95 m behind it, 2.65 m each side |
| Footplate thickness | 0.48 m at the pedestal to 0.36 m at the nose; 12.5 cm upright foot, 45 degree skirt |
| Cone | 1.06 m tall, 4.10 m across at the foot (4.26 m over its band), 2.48 m at the top, side 38 degrees from upright |
| Toothed ring | 4.14 m across, its top 1 cm inside the cone's foot band so no gap shows |
| Drum bottom / top over the mount face | 1.87 m / 3.48 m (3.62 m top sensor, 4.08 m radome) |
| Radome | 1.75 m across, 1.05 m long, centre 0.27 m over the bore; its outer edge swings on a 3.6 m radius |
| Prow shroud top | 1.67 m wide, 0.54 m over the deck at its vent |
| Rear booms | outer corners swing on a 3.95 m radius, 0.20 m outside the block on the diagonals only |

## Parts and dummies

| Part | Empty / subpart | Holds |
|---|---|---|
| Base (`GVK_AnubisTurret`) | root | footplate, shrouds, ring, terminal screen, conveyor ports; all collision |
| Azimuth (`_Azimuth`) | `subpart_MissileTurretBase1` at `(0, 2.50, -0.79)` | cone, clamps, turning plate, drum halves, booms, radome, sensor pod |
| Elevation (`_Elevation`) | `subpart_MissileTurretBarrels` at the elevation axis | barrel, rails, breech and trunnion axles |

The names are the vanilla missile turret's, which the WeaponCore definition expects. In the frozen `.blend` the two pivots are the empties `subpart_AnubisAzimuth` and `subpart_AnubisElevation`; `tools/function_test.py` renames and splits them.

- Base: `detector_conveyor_1` and `_2`, `detector_terminal_1` (on the base because the game ignores detectors in subparts), `detector_inventory_1` on the ACCESS 01 hatch, outlined by the flush section `AccessHatch_section_1`. The screen is `TerminalScreen_section_1`.
- A detector is a unit box under the dummy's matrix: keep the empty's display size 0.5 and set its size with its scale.
- Elevation: `muzzle_projectile_1` at `(0, 0.11, 0.43)`, the launch ring's centre (owner: inside the barrel; the frozen `.blend`'s empty sits at `Y -5.95` and `function_test.py` moves it), `scope` 3 cm past the barrel tip at `Y -6.23`, where WeaponCore's line-of-sight rays start, and `camera` 0.35 m ahead of the drum. The legacy model has no `scope`, so WeaponCore aims it from its muzzle.

## Surface detail

All detail is vanilla decals 1.5 mm off the surface, on the Osiris's vanilla materials plus `PaintedMetal_Colorable` (armour, cone, radome arm), `PaintedMetal_Darker` and `_VeryDark` (slabs, pads, linings), `PlasticWhite`, `Metal_Dull` (cone foot band and clamps), `Rubber` and `BlackMetal`.

Rules to keep when editing:

- **Detail is seam decals, not raised 3D panels** (owner): one line weight, long unbroken strokes, no dashes, ticks or doubled lines.
- **Panel lines are Keen's thin line, Atlas4 #3, 13 to 22 mm wide**, in the variant of the metal under it (`Atlas4_Colorable` on paint and radome, `_Darker` on dark metal, `_Chrome` on the barrel's steel). The owner picked it over Keen's classic seam and over the #49 gap line, which drew in game as a wide doubled line. Its mask holds at any distance down the mips; a narrow classic seam fades out a few metres off, and at 16 mm this line vanishes near 65 m.
- A `#36` recess, hinge or bolt on paint is the paintable variant (`Atlas3_Colorable`); on dark metal, `Atlas3_Darker`.
- **A `#36` recess scales uniformly, never stretched** (owner). Its only cut is the wide-side wall (UV `v` from 0.2036), with that edge on a seam's centre line or the foot.
- Footplate bolts follow the owner's red dots on `refs/footplate-mockup-2026-12-12.png`: Atlas3 #14 at 45 mm, dark heads on the pads, never crowded in a panel. The gun's dark trim bolts stay 26 mm, as a 45 mm head overhangs the boom strips.
- **No decal lies over another:** the game draws decals in a fixed order whatever their height, so lines are cut away under hinges, recesses and bolts, and a line ending on another closes in a point cut out of it.
- A line ends on a part, on another line or round a corner, never short of one. The drum's lines stop on the dark slabs that pitch with the gun, flush at rest.
- Lines stand 5 cm from the edge or feature beside them; bolts on paint are 45 mm; corners of 45 degrees or more are chamfered about half the line's width.
- The dark footplate pads have no line round them (their rounded walls mark the edge) and carry whole `#36` recesses.
- Edges under 35 degrees shade smooth with weighted normals; the footplate's folds and the pads' edges are 3-facet rounds; the barrel blades and armour trim keep shallow folds sharp.
- Decals round a fold are cut at the fold and laid on each face; the shroud and skirt runs are laid flat and wrapped onto the rounds.
- No two faces within 1.5 mm facing the same way (`tools/zfight_scan.py`); no face buried inside a closed solid of the same moving part (`tools/check_buried.py`). Highlight sections and screens are never culled.

## Shrouds, terminal, cone and pit

- The shrouds carry the footplate's 45 degree skirt on up to a flat top the full width of the plate, coming down to the deck at the nose and tail with no lip. Each has a louvred vent facing the cone, dark slabs following its top 4 cm proud, and the gun clears both at every elevation.
- The terminal screen is Keen's keypad (146 x 250 mm) in an 18 mm recess on the tail shroud's top, facing an engineer behind the turret, over the rear seam (owner).
- The cone has five paintable panels between the clamp columns, ACCESS 02 under AZIMUTH DRIVE on the front, and a `Metal_Dull` foot band with a 60 mm hazard stripe. Its clamps are sized along the cone's face, not by height, and the lower ones have equal clearance from the panels all round.
- The breech pit is cut down the rear of everything that turns, with a level floor at its foot, so the breech clears to +45 degrees.

## Underside

Seen only where no block lies under the turret (owner: "simple and clean but interesting"). Six dark `PaintedMetal_VeryDark` panels (nose, tail, a wing and a cheek each side) sit between a painted rim, three cross ribs and a 1.90 m keel under both ports, edged in the dark metal's own line, with bolts, `#36` recesses, direction arrows and a jack point on the front and rear ribs. The field is sunk 4 mm so nothing stands past the mounting face.

## LODs, build stages, collision

- **LODs** per part at 40, 120 and 300 m; highlight sections and emissives stay whole. Triangles: base 9,214 / 6,238 / 3,271 / 763, azimuth 26,827 / 15,837 / 6,405 / 2,401, elevation 15,644 / 10,030 / 4,999 / 2,037.
- **Build stages** (`BS1` to `BS3`, at 0.33 / 0.67 / 1.00, each with LOD1 to LOD3 at the same distances): the whole turret at rest in one Construction mesh, built from the ground up as closed 15 mm plates over a bar frame, with no decals. About 25,700 / 36,800 / 41,900 triangles; no stage may outweigh the finished turret (owner). Internals never cross a wall, and no stage has a see-through panel.
- **Collision:** five convex hulls on the base: three under the footplate, a 24-sided hull for the cone and a 24-sided prism of 1.30 m radius for the gun head, both on the turning axis so they hold at every azimuth. A shape for the booms, radome or barrel would stand in mid-air once the turret turned. `tools/collision.py`'s `check()` keeps the scope outside every shape, because a line-of-sight ray that hits the turret drops the target.

## Changing and exporting the model

`Source/AnubisTurret/AnubisTurret_before_freeze.blend` is the source, edited by hand. The builders in `builders/` made it and are retired: running them would overwrite hand edits.

```
blender -b AnubisTurret_before_freeze.blend --python tools/finalize_production.py -- AnubisTurret_production.blend
blender -b AnubisTurret_production.blend --python tools/export_turret.py -- --sbc none
```

`finalize_production.py` splits the parts and makes the LODs and stages. It finds parts by name, so keep `Base_Plate`, `Az_Cone`, `Barrel_ThreeBlades`, `Breech_LaunchRingEmissive`, `Decals_Plate_Atlas4_Colorable` and the two `subpart_Anubis*` empties.

- **Keep `builders/`:** the tools still import its `common.py` and `cull.py`. A builder run makes the model as first frozen, without later hand edits.
- **Line cuts and the buried-face cull are baked into the `.blend`.** After moving a line, hinge, recess or bolt by hand, cut the line under the decal yourself, then run `tools/check_buried.py` and `tools/zfight_scan.py`.
- The Osiris's gun was built from these builders (`ANUBIS_OSIRIS_GUN=1`, `tools/osiris_from_anubis.py`), so a hand edit to the Anubis gun does not reach it.

`export_turret.py` runs the se-dev-blender export with two extra decal-snap passes. Check elevation clearance with `tools/sweep_check.py --headings 8` (one heading misses a cutter left on the base), winding with `tools/check_winding.py`, and try a build in game as one fixed block with `tools/look_test.py`.

Icon: `Content/Textures/GUI/Icons/GVK_AnubisTurret.dds`, made in SE Icon Studio; `icon.png` here is the same render.

## Known limits

- The boom corners leave the block on the diagonals; the booms, radome and barrel have no collision.
- Keen's Neon Colorable Surface skin blanks the `#27` hinges and paintable `#36` recesses, as on Keen's own blocks. Left as is (owner): a renamed material would lose other skin finishes.
- Style warnings the owner accepted: paintable share about 30 % (under Keen's band), much dark metal, plain big faces on the gun, one 300 mm CAUTION sign in the pit, `Metal_Dull` at only 3 %, and the large plain-`Emissive` barrel glow.
- Turned down by the owner, don't propose again: a raised gun or longer pedestal, armoured pedestal plating, an 8-sided footplate, a thicker or wider nose, raised deck strips, scope tubes by the radome.

## References

- `concept-sheet-top-side-front.png` (the target; top and side views share a scale, the Osiris gun 12.45 m long) and `concept-sheet-base-only.png`. AI drawings, not to scale in places.
- `aryx-radome-front.png`, `aryx-radome-side.png`: screenshots of the Aryx turret's radome, the shape to match. Kept on the owner's PC, not in this repo.
- `refs/cone-clamps-concept-2026-12-13.png`, `refs/shroud-concept-2026-12-14.png`: concepts for the clamps and the nose shroud.
- `refs/footplate-mockup-2026-12-12.png`: the owner's drawing of the footplate's lines and bolts. The builders' comments also name `footplate-markup-*` and `cone-clamp-markup-*` pictures: review drawings, no longer in the repo (git history has them).
- The gun's own design: `../osiris-railgun/design.md`.
