# Avenger PD Turret: Design Document

Status: **Gate 1 signed off — Gate 2 v11 Silhouette Blockout ready for sign-off.**
Reference photos: `ref_avenger_high3q.jpg` (high front-left 3/4), `ref_avenger_low3q.png` (low front-right 3/4), `ref_avenger_side.png` (straight-on side profile).
Style baseline: Sentinel turret (`Source/GatlingTurret/GatlingTurret.blend` & `design.md`) and Keen newer large-grid style (`se-dev-seut` `keen-style.md`).

### Locked Owner Decisions (2026-11-28)
- **Plinth style:** Hybrid `3 x 3 x 1` Heavy Turret Mount (`GVK_HeavyTurretMount_3x3x1`) × Hurricane Platform (`HurricanePlatform`) plinth (`h = 0..2.50 m`): reinforced Structural Platform truss sides (widened `0.30 m` corner columns, vanilla-aligned top/bottom bands, girders, doubler strips, 45-deg diagonal box-truss struts, recessed `PaintedMetal_Colorable` backing wall), Hurricane-style dark chamfered center port surrounds with kitbashed vanilla large cargo container yellow ports (with crossbars) + right-jamb blue keypads on all 4 sides + bottom port, and Heavy Turret Mount octagonal top/bottom decks (35 mm perimeter moat channel, 8 joint clamps, corner armor pads) with a tight Hurricane-style recessed circular ring trench framing the azimuth ring (`R_out` 1.84 m then; now `trench_r_out` 2.82 m). Rebuilt 2026-11-30 on the finished heavy mount: a port surround on each side, its jambs under the heavy mount's band, which runs straight across over and under the port (the heavy mount's top brackets stay at 1.75 m; jambs 1.00 m out, four screw heads each), and the Hurricane's ring trench profile with the trim line and T-joins (`build-log.md`).
- **NO stepped barbette:** Circular azimuth ring (`D = 3.44 -> 3.32 m`) seats low/nearly flush inside the top deck's circular ring trench (`+0.24 m` above deck, Hurricane style). A taller, stout dark armored turret body (`2.36 x 2.32 m`) raises the barrels to old-Avenger height cleanly without a stepped barbette.
- **Heights:** Barrel pivot at old-Avenger height (`h_pivot = 4.05 m` vs old `4.08 m`); total top height strictly `<=` old Avenger (`h_total = 6.66 m` vs old `6.96 m` — 30 cm lower).
- **Front radome optic:** Sentinel-style flush-recessed camera/IR optic + `Emissive` status lamp on lower front radome (zero side-profile protrusion).
- **Radome proportion:** Wider/squatter (`D = 2.16 m`, `H = 2.00 m`, `H/D = 0.93`) with **regular straight vertical cylinder walls** like Sentinel up to the horizontal cap seam.
- **Side profile & barrels:** Compact horizontal chamfered cheek pods with open space underneath, flared core foot, tapered inverted under-collar skirt, no front/rear wedges (`ref_avenger_side.png`), and punchy twin 6-barrel gatlings (`y_muzzle = -3.92 m`, `+0.17 m` proud of plinth face, `clamp_r = 0.250 m`, 1 mid clamp + 2 close muzzle clamps, mounts recessed `0.20 m` in the mantlet face).
- **Export naming:** Export cleanly to `Models\GVK_AvengerTurret\GVK_AvengerTurret*.mwm` + `Textures\GUI\Icons\GVK_AvengerTurret.png` (matching `GVK_GatlingTurret`); remove `GVK_AvengerTest*.mwm` after in-game sign-off.

## 1. Intent

Redesign the `GVK_AvengerGatlingTurret` (`GVK_AvengerGatlingTurret_NPC`) 3D model in Blender/SEUT so its craft quality, vanilla material palette, bevels, shading, and mechanical detailing match the new **Sentinel** turret while restoring the **squat, low-slung proportions and signature details** of the original Avenger reference photos:

- Low, wide circular azimuth base hugging the deck instead of the tall skinny pedestal in `AvengerTurretTest.blend`.
- Chunky chamfered cheek gun pods hugged tight against the center core with bolted outer trunnion hubs.
- Crisp low octagonal collar plate sitting directly over the guns.
- Squat, slightly tapered domed radome (`PaintedMetal_Colorable`, not unpaintable `PlasticWhite`) with horizontal cap groove, circular front sensor-dish ring + mitred panel seams, side stacked louver vents, and lower flank hazard diamond.
- Twin Sentinel-grade `BlackMetal` 6-barrel rotary clusters featuring one mid clamp ring, **two close-spaced heavy muzzle clamp rings**, and exposed multi-barrel tips.
- Restyled `3 x 3 x 1` armored plinth using clean vanilla materials (removing `SE_Blocks Slot #1`, `Doodads`, `MetalMilitary_Scratched`, and duplicate `.001..009` material slots) plus proper Havok collision, LOD1–3, BS1–3, and new GUI icon.

## 2. Replacement Contract (Fixed by Existing Block)

| Contract Item | Fixed Value |
|---|---|
| Block Type | `MyObjectBuilder_ConveyorSorterDefinition` (WeaponCore 3-part converging multiturret) |
| SubtypeIds | `GVK_AvengerGatlingTurret`, `GVK_AvengerGatlingTurret_NPC` |
| BlockPairName | `GVK_AvengerGatlingTurret`, `GVK_AvengerGatlingTurret_NPC` |
| Grid & Size | Large grid, `3 x 3 x 3` cells (`7.50 x 7.50 x 7.50 m`, `x,y,z in [-3.75, +3.75]`) |
| Mount Points | Bottom `3x3` (`0..3 x 0..3`); Front, Back, Left, Right lower row `3x1` (`0..3 x 0..1`) |
| Mirroring | `MirroringY = Z`, `MirroringZ = Y` |
| Conveyor Ports | 5 large ports (`Bottom` center + `Front/Back/Left/Right` lower center) with `detector_conveyor_1..5` + highlight meshes (inventory block, `InventoryMaxVolume = 0.144`, full yellow crossbars) |
| Terminal Keypads | 4 side keypads beside the 4 side ports (`detector_terminal_1..4` + highlight meshes) |
| Subpart Hierarchy | `Base` -> `subpart_AvengerAzimuth` -> `subpart_AvengerElevCenter` (shaft and both pods) -> (`subpart_AvengerMantletL`, `subpart_AvengerMantletR`) -> (`subpart_Barrels_L`, `subpart_Barrels_R`). The pods only pitch; the mantlets and barrels toe in and out (owner, 2026-11-28). `subpart_AvengerSight` on `AvengerAzimuth` carries the sight drum recessed in the radome's front (owner, 2026-11-29). The sight is the aim weapon the guns are slaved to; a hidden elevation-only entry tilts the pods |
| CoreParts Dummies | `muzzle_center`, `scope_center` (on `AvengerElevCenter`); `muzzle_missile_1`, `scope_L` (on `AvengerMantletL`); `muzzle_missile_2`, `scope_R` (on `AvengerMantletR`); `muzzle_sight` (on `AvengerSight`); `scope_sight` (on `AvengerSight`, 0.95 m past `muzzle_sight`) |
| Rotation / Aim Limits | `_Aim`: Az `+/-180 deg`, El `-15..+80 deg` (turns the turret, pitches the pods). `_L` / `_R`: azimuth-only on the mantlet (azimuth and elevation part both `AvengerMantlet*`), toe-in `+/-20 deg` at `0.003 rad/tick` (owner, 2026-12-02, for now; was `+/-12` at `0.0015`), pitch `0..0`; a side gun at its limit resets the shared target, and this rate keeps a 180 deg slew under 16.3 deg. `Barrels_L` / `Barrels_R` spin about local Z (`GVK_AvengerTest_Anim_L/R`) |
| Shared Legacy Assets | `HWK_TwinPointDefense_BS1..3.mwm` and `HWK_TwinPointDefense.dds` are referenced only by `GVK_AvengerGatlingTurret` and `_NPC`; safe to replace in SBC once new BS1–3 and icon are exported |
| Proposed Export Path | `Models\GVK_AvengerTurret\GVK_AvengerTurret*.mwm` + `Textures\GUI\Icons\GVK_AvengerTurret.png` (matching `GVK_GatlingTurret` convention; legacy `GVK_AvengerTest*.mwm` removed after in-game sign-off) |

## 3. Coordinate System & Parts Table

Heights `h` are measured upward from the bottom mount face (`z = -3.75 m`, so `h = z + 3.75 m`). Single-scene modeling uses Blender `-Y` = front, `+X` = turret left, `-X` = turret right; split rotates subparts 180 deg about Z to match the tested `GVK_AvengerTest` sorter orientation (`+Y` forward in subpart scenes, `subpart_AvengerAzimuth` rotated `pi` about Z).

### Proposed Proportions (Option A — Stepped Armored Barbette, Zero `-15 deg` Clipping)

| Part | Height `h` (m) | Blender `z` (m) | Key Dimensions (m) | Moves With | Kitbash / Custom | Notes |
|---|---|---|---|---|---|---|
| Armored Plinth (`3x3x1`) | 0.00 – 2.50 | -3.75 – -1.25 | `7.50 x 7.50` flush mount rim, chamfered recessed side bays | Fixed (`Base`) | Custom frame + vanilla ports/keypads | Clean Keen-style `Colorable` + `Darker` hull; 5 stock `1.36 m` ports + 4 `254x150 mm` side keypads |
| Stepped Barbette Ring | 2.50 – 2.85 | -1.25 – -0.90 | `D = 5.10 -> 4.50` chamfered skirt + `D = 3.85` `Metal_Dull` slew gear | Fixed (`Base`) | Custom | Raises turret base so barrels clear `-15 deg` over full neighboring armor blocks while keeping the turret visually squat |
| Azimuth Circular Collar | 2.85 – 3.25 | -0.90 – -0.50 | `D = 4.10` low drum, clamp rim, front feed apron ribs | `AvengerAzimuth` | Custom | Low-slung circular collar from reference photos; `subpart_AvengerAzimuth` pivot at `z = -0.90` |
| Central Core: Motor, Drum & Feed | 2.69 – 4.67 | -1.06 – +0.92 | TEFC-style direct-drive motor on the shaft (finned frame 0.88 m square, `L = 0.80` plus end shield and fan cowl) hung feet-up from rails under the plate; under it two ammo drums along y (`D = 0.76`, `y = -0.50..0.60`, `x = ±0.57`), one beside each X frame, each with a rear loading hatch; a Y splitter from a slip-ring coupling on the deck centre feeds both through square ammo arms and trapezoidal ports; an outlet hood on each drum's top, its ribbed chute dipping under the bearing housing into the pod's feed slot at `r = 0.515` | `AvengerAzimuth` | Custom + Sentinel drum | Owner, 2026-11-28: motor on the shaft, drum low and to the rear with its ends front and back; then a TEFC-look motor; 2026-11-29: twin drums front-to-back under the motor, fed by a Y splitter from the deck centre (no service box); outlet hoods and link chutes from the owner's sketch |
| Octagonal Collar Plate | 4.25 – 4.45 | +0.50 – +0.70 | `2.65 x 2.65` chamfered square (`0.45 m` corner cuts), `0.20` thick | `AvengerAzimuth` | Custom | Sits directly atop the gun pods & core, matching Sentinel's `El_Plate` and both Avenger photos |
| Squat Domed Radome | 4.45 – 6.65 | +0.70 – +2.90 | Base `D = 2.10` (`R = 1.05`), gentle taper to `R = 0.98` at `h = 5.95`, cap dome to `6.65` (`H/D = 1.05`) | `AvengerAzimuth` | Custom | Stays level with azimuth (matches existing hierarchy & photos); `0.31 m` lower than `AvengerTurretTest` (`6.96 m`). Optional recessed Sentinel-style optic/lamp on lower front |
| Twin Cheek Gun Pods & Cross-Trunnion | 3.56 – 4.54 (pivot `4.05`) | -0.58 – +0.62 (pivot `0.00`) | Pod centers `x = +/-1.75`, each `0.86 W x 0.98 H x 1.20 L` with flat chamfers (`0.025 m` round both ends, `0.015 m` on the long edges), round `0.395 m` mantlet well in the front face on the gun axis (`gun_z`, `0.06 m` above the trunnion), twin gas buffers under it, the barrel drive (ribbed gearbox and drive motor, `0.41 m` deep) on the rear face | `AvengerElevCenter` | Custom | Hugged `0.13 m` tighter inward than `AvengerTurretTest` (`+/-1.454`); front chamfered embrasure clears `+/-15 deg` convergence yaw |
| Barrel Mantlets | Pivot `4.11` | Pivot `+0.36` (gun axis) | Cone `r 0.36 -> 0.31`, from the well floor (`y = -0.46`) to `y = -1.04`, `0.28 m` bore in its face, no retainer ring (owner, 2026-11-28) | `AvengerMantletL` / `R` | Custom | Toes in and out inside the pod's `0.395 m` well about the pod's up axis through the well floor centre (`+/-12 deg`); carries `muzzle_missile_1/2` and `scope_L/R`, level with the bottom barrel, which fires. As built: the pods sit on `AvengerElevCenter` (`gun_x = 1.75`) and the gimbal yokes are gone |
| Twin 6-Barrel Rotary Clusters | Center `4.11` | Center `+0.36` (gun axis) | Sentinel kitbash: 6 barrels on `R = 0.155`, rotor, barrel bands and clamps, muzzle block, hollow flash hiders; breech plate (`PaintedMetal_VeryDark`) and `BlackMetal` root collars; `y = -0.40..-3.92` | `Barrels_L` / `Barrels_R` (shared `_Barrel` scene) | Kitbash (Sentinel) | Mounts sit `0.20 m` back in a `0.28 m` bore in the mantlet face (owner, 2026-11-28). Muzzles at `y = -3.92` (`0.17 m` proud of plinth face) |

*(Alternative Option B — Flush Deck without Barbette: azimuth collar starts directly at `h = 2.50 m`, pivot at `h = 3.45 m`, radome top at `h = 6.30 m`. Even lower profile, but barrel tips dip ~25 cm below `h = 2.50 m` at full `-15 deg` depression over the plinth edge / adjacent full armor blocks.)*

## 4. Materials Plan (Vanilla SEUT Library Only)

Zero baked textures, zero custom DDS files, zero legacy `SE_Blocks Slot #1` / `Doodads` / `PlasticWhite` / `.001` duplicate slots.

| Surface / Part | Material | Colorable | Notes |
|---|---|---|---|
| Radome shell, plinth outer armor plates, barbette/collar accent plates, gun pods and their armour, front armour plate and its wings (the plate's X stays dark) | `PaintedMetal_Colorable` | Yes | Takes player paint & armor skins identically to Sentinel; pods, plate and wings since 2026-12-14 (owner) |
| Plinth recessed armor frame, barbette, azimuth collar, octagonal collar plate, mantlets | `PaintedMetal_Darker` (+ `PaintedMetalScratched_Darker` on the bevels of the X legs, base flanges, outrigger braces, coin rim and equipment box only) | No | Matches Sentinel's dark mechanical finish; edge wear kept to the frame (owner, 2026-11-29) |
| Turret core, race rings, clamp rings, gimbal yokes, barrel shrouds, keypad bezels, inner pockets | `PaintedMetal_VeryDark` | No | Deep structural contrast |
| 6-barrel clusters, mid & double muzzle clamp rings, flash hiders, lens bezel | `BlackMetal` | No | Dark gun metal matching Sentinel `Sp_Barrels` and reference photos |
| Shallow barrel bore floors | `BlackMattePlastic` | No | Non-reflective dark bore interiors |
| Trunnion bearing hubs, slew gear, hex bolts, conduits, conveyor port bars/strips | `Metal_Dull` | No | Mechanical hardware & shafts |
| Conveyor port frames & shutters | `PaintedMetal_Yellow`, `Conveyor` | No | Vanilla kitbashed large ports |
| Terminal keypads | `Terminal` | No | 4 side access panels |
| Optional front optic & state lamp | `CockpitGlassOutside`, `Emissive` | No | Matches Sentinel's recessed camera/IR optic (`Emissive` follows block state) |
| Surface decals (`DECAL_CUTOUT`, ~1.5 mm offset, snapped) | `PanelingColorable`, `PanelingDarker`, `Atlas3_Colorable`, `Atlas3_Darker`, `Atlas4_Colorable`, `Atlas4_Darker`, `Atlas1`, `Atlas2`, `Decals` | Mixed | Contact sheet sign-off at Gate 5 before placing |

## 5. Decal & Surface Detail Plan (Decals Before Geometry)

| Surface | Planned Decals (Contact Sheet at Gate 5) | 3D Geometry Kept & Why |
|---|---|---|
| Radome shell | Sentinel's seams in `PanelingColorable` #54, 28.5 mm (2026-11-30): crown seam where the mesh groove was, top ring at 43 % of the radius, side seams at ±90° and the rear one at 180°, dome seams at ±40°; `Atlas3_Colorable` window slot, lid and access panel (owner, 2026-12-01: both vents, the square hatch and the MAGNET sign came off) | Dome silhouette and the recessed sight opening at the front (the drum needs real depth) |
| Octagonal collar plate | Edge trim & bolt tabs (`Atlas4_Darker`, `Atlas3_Darker`), underside seams (`PanelingDarker`) | Plate slab & chamfered corners (primary silhouette) |
| Cheek pods & trunnions | Bolt rings around outer trunnion hubs (`Decals`), recessed vent/access plates (`Atlas3_Darker`), hazard mark (`Atlas2`) | Chamfered pod shells, bolted circular hubs, embrasure openings (silhouette + convergence clearance) |
| Azimuth collar & barbette | Circular deck seams (`PanelingDarker`), clamp ring bolts (`Decals`), coin hazard stripe (yellow `Atlas2 #66`, seamless), access hatches (`Atlas3_Darker`) | Low drum, slew gear teeth ring, front feed apron ribs & ammo chutes (silhouette + visible ammo path) |
| Plinth (`3x3x1`) | Corner bays, seam rings (`Atlas4_Colorable`/`Darker`), port arrows (`Atlas2`), bolt rows (`Decals`), warning plates (`Atlas2`) | Flush mount frames, recessed side bays, 5 stock ports, 4 raised/recessed keypad housings (mount faces + interaction highlights) |

### Decal pass, zone by zone (owner, 2026-11-29)

The owner's picks: weld lines on all structural joints; a designation stencil, data plates and side and drum numbers; industrial density. Each zone is sketched, approved, then built. Labels go only where a crew would meet them; a panel label belongs on the panel it warns about.

| Zone | Status | Decals |
|---|---|---|
| 1. X frames, braces, bearings, equipment box | Reviewed 2026-11-30: welds kept, every marking removed | Fillet welds on every structural joint (`build_welds.py`), the azimuth drives' feet, the pods' barrel drives and the armour wings' folds included (2026-11-29), toes flat on the plates (2026-11-30). No markings: the data plates (XF 01 / XF 02 / EQ 01), GREASE points, CAUTION MOVING PARTS and the access panels' RESTRICTED AREA and HV labels were removed (owner, 2026-11-30: "I don't like any of them"), as were the outriggers' hazard stripes and the trial leg slots (owner, 2026-11-29). |
| 2+. Radome, pods, drums, motor, coin deck | Sketched and built 2026-11-30 | LIFT between each pod's lifting eyes and the drum numbers 1 (+x) and 2 (-x) on the loading lids (`build_markings.build_zone2_markings`). The radome designation and the pod side numbers were dropped at the sketch; the MAGNET, AMMUNITION and HIGH VOLTAGE signs already there stay (owner, 2026-11-30); the MAGNET sign came off the radome on 2026-12-01. |

### Plain-face sweep (owner, 2026-11-30)

More seams, panels, vents and bolts, no text, on the barest visible faces, one area at a time with a trial render first:

| Area | Status |
|---|---|
| Radome | Built 2026-11-30: Sentinel's seams, crown groove made a decal, square hatch at +60° and vent at −120° |
| Coin deck | Built 2026-12-01: inner plate course (ring at r 1.50, radials lined up with the outer 12), pointed radial ends, hex tabs in the inner plates' corners; no hatches |
| X frames | Left as they are 2026-12-01: the owner took none of the trial's leg splice plates, knee tie bolts, sill bolt row or lower window seam |
| Box and motor | Built 2026-12-01: vents in the box front's second and sixth bays and a plate seam round the box under its top; no front access panel or top lids. The motor is left alone, hidden on every side by the upper plate, the power box and the pods |
| Gun pods | Built 2026-12-01: a ring seam round each mantlet cone 15 cm behind its front, and two slatted vents under each pod's front panel; no lengthwise mantlet seams |

## 6. Collision, LODs, Build Stages & Superfiring

- **Collision (Main scene `Base` only, max 10 convex shapes, inside `3x3x3` bbox, with UVs):**
  1. `Collision_Plinth` (BOX, `7.46 x 7.46 x 2.48 m`, `z = -3.74..-1.26`).
  2. `Collision_Barbette` (CONVEX_HULL octagon/cylinder prism covering barbette + azimuth collar, `z = -1.26..-0.50`).
  3. `Collision_Core` (CONVEX_HULL cylinder covering core + cheek pods at rest, `R ≈ 1.75 m`, `z = -0.50..+0.70`).
  4. `Collision_Radome` (CONVEX_HULL cylinder + dome cap covering radome up to `z = +2.88 m`, kept tight so superfiring twins clear cleanly and all `scope_*` dummies stay outside collision at every elevation `-15..+80 deg`).
- **LODs:** Clean `LOD1` / `LOD2` / `LOD3` on `Base` and every subpart scene, keeping every material of `Main` and renaming section meshes during export to avoid `.001` section-name bugs.
- **Build Stages:** Custom `BS1` (33%: plinth skeleton + barbette frame), `BS2` (67%: plinth hull + azimuth collar + core/pods frame), `BS3` (100% unpainted construction silhouette with barrels at rest), all in `Construction` material.
- **Keen Style Craft Rules:** `8–10 mm` 45 deg chamfers on housings, `7 mm` on small parts, `shade_smooth_by_angle(30 deg)` + Weighted Normals (Face Area, Keep Sharp), `~0.40–0.50 UV/m` functional tiling scale, decal offset check + `decal_snap.py` per subpart scene after split.

## 7. Review Checkpoints (Gates)

1. **Gate 1 — Design Doc (current):** Confirm proportions, barbette vs flush stance, barrel reach, optional Sentinel optic, export naming, and reference workflow.
2. **Gate 2 — Silhouette Blockout:** Single-scene blockout + numeric clearance sweep (`-15..+80 deg` pitch, `+/-15 deg` convergence yaw) + critic review; renders at both photo angles + orthos + low-angle mount view.
3. **Gate 3 — Kitbash & Detailing (one group at a time):** (a) Plinth + ports/keypads, (b) Barbette + azimuth collar + core/conduits, (c) Cheek pods + trunnions + gimbals + twin barrels, (d) Collar plate + radome.
4. **Gate 4 — Shading Check & Triangle Trim:** Flat-face normal audit (`< 1-2 deg` deviation) + segment trim on decal hosts.
5. **Gate 5 — Decal Pass:** Labelled contact sheets first, owner selection, raycast placement + obstruction check + snap.
6. **Gate 6 — Freeze, Split, LODs, Collision, BS1–3, Export & Icon:** Subpart split (sharing one `_Barrel` scene), re-snap decals per scene, collision + superfiring scope check, export `.mwm`s, render new GUI icon, update `CubeBlocks_Ballistics_Gatlings.sbc`, build/deploy, full-restart in-game verification.

## 8. Open Questions for Owner Sign-Off

1. **Stance vs `-15 deg` clearance:** **Option A (stepped 0.35 m armored barbette)** so the turret sits squat on the barbette while barrels still clear adjacent full armor blocks at `-15 deg`, OR **Option B (flush on `h = 2.50 m` plinth)** ~0.35 m lower overall, accepting slight barrel-tip dip below deck level at full `-15 deg`?
2. **Front radome optic:** Add a small **Sentinel-style recessed camera/IR optic + `Emissive` status lamp** on the lower front radome (under the circular sensor ring) to tie Avenger visually to Sentinel and show power state, OR keep the front radome pure to the reference photos (circular sensor ring + seams only)?
3. **Barrel reach:** End the muzzles around **`y = -3.85 m`** (`0.10 m` proud of the `3x3` plinth face, ~`3.25 m` barrel length — shorter and punchier than `AvengerTurretTest`'s `4.40 m`), or keep them longer (~`4.1–4.3 m`)?
4. **Export naming:** Export cleanly to `Models\GVK_AvengerTurret\GVK_AvengerTurret*.mwm` + `Textures\GUI\Icons\GVK_AvengerTurret.png` (matching `GVK_GatlingTurret`) and remove `GVK_AvengerTest*.mwm` once verified in game?
5. **Ortho references:** Proceed straight to Gate 2 blockout using the two reference photos + this dimension table (matched camera angles + orthos), or generate straight-on front/side/top concept sheets first?
