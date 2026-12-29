# Avenger PD Turret — Handoff for Claude

**Repo:** `GVK_Weapons` (branch `main`). **Skill:** load `se-dev-seut` before editing the model.
**What it is:** the model and WeaponCore setup behind `KharakArsenal_AvengerTurret` and `KharakArsenal_AvengerTurret_NPC` (a hidden legacy block keeps the old player id `GVK_AvengerGatlingTurret`, hub GVK-Settings#868), a `3×3×3` large-grid dual-gatling point-defence turret on vanilla materials, built to the Sentinel's standard. Every step, measurement and owner quote: `build-log.md`. The design and its decisions: `design.md`.

---

## 1. State

- **Frozen** 2026-12-01, **exported** 2026-12-28 and committed: 31 `.mwm` in `Content/Models/GVK_AvengerTurret/` (the main model with `LOD1..3`, `BS1..3` and collision; `_Azimuth`, `_ElevCenter`, `_MantletL`, `_MantletR`, `_Sight` and `_Barrel` with `LOD1..3` each) and the icon `Content/Textures/GUI/Icons/Cubes/GVK_AvengerTurret.dds` (`tools/icon.py`). Both SBC entries name them.
- **Source:** `AvengerTurret.blend`, the split SEUT scenes with modifiers applied. Change it only with editors (section 4). The builders (`builders/`, `tools/rebuild_upper.py`, `tools/rebuild_plinth.py`, `tools/split_subparts.py`) are retired: rerunning one rebuilds from numbers and throws away every edit since the freeze. To see the whole turret in one scene, open `AvengerTurret_before_freeze.blend` (`tools/build_stages.py` reads it too); the split file's main scene shows only the plinth.
- **Owner workflow:** while iterating on the look, export only LOD0 of the changed scenes and copy those `.mwm` into the deployed `Models\GVK_AvengerTurret\` for Reload Models. The full export, build and Studio pass (section 5) wait for the owner's yes on the look.

---

## 2. Contract (do not break)

- **Block:** `MyObjectBuilder_ConveyorSorterDefinition`, `3×3×3` large grid (`7.50 m` cube, `x,y,z ∈ [-3.75, +3.75]`), `MirroringY = Z`, `MirroringZ = Y`, `MountPoints`: bottom `3×3`, the four sides' lower row `3×1`.
- **Heights (from the bottom face, `z = -3.75`):** barrel pivot `≈ 4.05 m` (`z = +0.30`, the old Avenger's `4.08 m`); total `<= 6.96 m` (now `6.91 m`, `z_top = +3.16`).
- **Interaction points (Main):** 5 large cargo ports `Pl_Port_L/R/B/F/D_section_1..5` (`detector_conveyor_1..5`); the deck terminal screen `Pl_Screen_section_1` in its frame `Pl_ScreenPocket`, on top of the rear rim (`detector_terminal_1`).
- **Subparts (Main faces `-Y`; the 5 subpart scenes face `+Y`, turned `180°` about Z):**
  - `GVK_AvengerTurret` → `subpart_AvengerAzimuth` at `(0, 0, -1.25)`, `rot = (0, 0, pi)` → `GVK_AvengerTurret_Azimuth`.
  - `_Azimuth` → `subpart_AvengerElevCenter` at `(0, 0, +1.55)` → `_ElevCenter` (shaft and both pods; `muzzle_center`, `scope_center`).
  - `_ElevCenter` → `subpart_AvengerMantletL/R` at `(∓gun_x, +0.46, +0.06)` (the gun axis, 6 cm above the trunnion) → `_MantletL` / `_MantletR` (cone and its ring seam decal; `subpart_Barrels_L/R` at `(0, +0.14, 0)` → shared `_Barrel`; `muzzle_missile_1/2`, `scope_L/R`). Muzzles and scopes sit level with the bottom barrel, which fires (owner, 2026-11-29).
  - `_Azimuth` → `subpart_AvengerSight` at the sight drum's tilt axis (y −0.90, z 1.69, in the radome's front) → `_Sight` (`muzzle_sight`; `scope_sight` 0.95 m past it, 1.22 m ahead of the tilt axis).
- **WeaponCore (`CoreParts/Ballistics_Gatling_Weapons.cs`; owner, 2026-11-29: the sight is the non-firing aim weapon the two guns are slaved to):**
  - `GVK_AvengerTurret_Aim`, the sight: Az `AvengerAzimuth`, El `AvengerSight`, `muzzle_sight`/`scope_sight`; tracks, controls the turret, fire suppressed; elevation −15..80.
  - `GVK_AvengerTurret_PodDrive`, hidden: Az `AvengerAzimuth`, El `AvengerElevCenter`, MinAzimuth = MaxAzimuth = 0, `muzzle_center`/`scope_center`; follows the sight's target, fire suppressed, UI off, a dummy ammo. One weapon entry tilts one part, and the sight and pods tilt separately. It never writes the azimuth part and measures its tilt against the azimuth body (`WeaponController.cs`), so it is stable.
    - `HardWare.Offset` y −0.0765: WC pitches from ElevCenter's origin raised to its box centre (`UpdatePivotPos`, 1.85 cm below the trunnion), and the firing bottom barrels sit 9.5 cm below that, so without it rounds land 7.65 cm low at every range. Change it if the pods' box, the gun axis or the firing barrel moves.
    - `RotateRate` 0 and its own `OtherDef` with `DisableLosCheck`: the pod drive and both guns share the sight's `Target`, and any of them failing to track resets it for all (`SessionUpdate.AimAi`). An elevation-only weapon gets an azimuth window of only ±`AimingTolerance` (`InitTracking`); stepping at 0.03 left it two ticks into every swing. At rate 0 it reads as locked mid-swing, which would cast LOS rays from `scope_center` under the body's top, so its LOS check is off; the sight's check covers the shared target.
  - `_L`/`_R`: the guns, toe-in only (azimuth on the mantlet).
  - **Line of sight from the sight:** WC casts LOS rays from `scope_sight` against physics only, so only the block's static collision model can block them (subparts have none). A ray that hits the turret's own grid drops the target, and a missile is only taken when the scope ray hits nothing. WC aims and leads from the pivot and barrel origin, never the scope. At 0.95 m past the lens the scope clears every piece by at least 5 cm at −15..80° (`tools/collision.py` `check()`); a shorter arm swings into the radome as the sight pitches up. Keep the sight's `DisableLosCheck` off.
- **Barrel spin:** `RotateBarrelAxis = 3` (barrels along `+Y` in Blender subpart space = `-Z` in the `.mwm`).
- **Motion envelope:** pitch `-15°..+80°`; toe-in `±20°` at 0.003 rad/tick (owner, 2026-12-02, for now; past 15° the barrels pass through the radome at high pitch). The rate keeps a 180° slew's swing at 16.3°, short of the stop, so no gun drops the shared target. Rerun `tools/toe_swing.py` before changing the rate or the stop.

---

## 3. Owner decisions that bind any edit

Details and dates in the build log.
- **Plinth:** the finished 3x3 Heavy Turret Mount's body and sides (owner, 2026-12-29) with the Thor's 5 cargo ports, crossbars and ring trench, and its terminal screen in a dip across the rear rim; no keypads beside the ports (owner, 2026-12-28). Port surrounds: the mount's band and bevel run straight over and under each port; jambs at 0.91 m, as wide as the band over the port, so more of the braces shows (owner, 2026-12-28), with no warning markings, their seam, corner vents and rivets as on the Thor (design.md); top brackets at 1.75 m.
- **Guns:** the Sentinel's barrels, flash hiders and mantlets 1:1, barrels extended 0.75 m and recessed 0.20 m into the mantlet. Octagonal pods `0.86 × 0.98 × 1.20 m`, the gun axis 6 cm above the pod axis. Removed and staying out: cooling fins, the cheek plate, the rear scoop, the old sensor housing, hazard arcs round the well, the breech cover, the ammo door, the hatch decal, AMMUNITION, CAUTION MOVING PARTS, the status lamps, the single gas cylinder.
- **Frame:** open braced X frames, legs inward (about 2.28 m), never boxed-in walls.
- **Power boxes:** the Sentinel's rounded box with its fins, the window a 6 cm recess with a `BlackMetal` floor.
- **Radome:** straight-walled Sentinel style with seams as decals; no camera, louvers, dish or diamond on it, and no more decals (owner, 2026-12-01: "too many decals on the radome"). The camera lives in the lower body's front bay.
- **Decals:** Keen decals in place of tiny 3D bolts; the coin rim's yellow and black `Atlas2 #66` band runs seamlessly round; worn edges only on the X legs, base flanges, outrigger braces, coin rim and the front equipment box's chamfers and flange. Labels only where a crew would meet them; the frames, braces, bearings and equipment box carry no markings. New decals go zone by zone: sketch over a render, get a yes, build.

---

## 4. Changing the frozen model

Editors, each rerunnable on `AvengerTurret.blend`: `tools/cull_buried.py` (faces inside closed solids), `tools/zfight_scan.py` and `tools/fix_zfight.py`, `tools/seam_ends.py`, `tools/lods.py` (`LOD1..3` at 30 / 90 / 220 m, the Thor method), `tools/build_stages.py` (`BS1..3`, run on the freeze file), `tools/collision.py` (4 Havok convex shapes on Main; `check()` traces the sight's LOS rays). The .blend keeps its faces as modelled; the triangle split, degenerate faces and the decal snap happen in memory at export (owner, 2026-12-02). After any geometry edit, in this order:
1. `tools/zfight_scan.py -- --packed`, then `tools/fix_zfight.py -- --apply`: it deletes only exact duplicates and lists every other find as FIX BY HAND (owner, 2026-12-02). Fix those one at a time until the scan is clean.
2. `tools/seam_ends.py` (square seam ends; known-good ends are in the 2026-12-02 log).
3. `tools/lods.py`, then score the switches with se-dev-seut `scripts/lod_switch.py`.
4. Export with se-dev-seut `scripts/export_scenes.py -- --sbc none` in a fresh Blender. It checks, exports, puts back files that differ only in MwmBuilder's 16-byte block, and reads the export back. One 1.3 cm sliver on the plinth's top chamfer reads as missing though the file holds it (build log, 2026-12-02).

---

## 5. Release check (once the owner approves the look)

`dotnet build -c Release && node tools/export_snapshots.js && node tests/run_studio_tests.js`, then check the deployed `Data` and `Models` dates in `%APPDATA%\SpaceEngineers\Mods\GVK_Weapons`.

---

## 6. References

- **Sentinel (the quality bar):** `Source/SentinelTurret/SentinelTurret.blend` (scene `GT_Preview`) and its `design.md`.
- **Plinth sources:** `Source/HeavyTurretMount/GVK_HeavyTurretMount_3x3x1.blend`, `Source/ThorTurret/ThorTurret.blend`.
- **Owner reference photos:** `ref_avenger_high3q.jpg`, `ref_avenger_low3q.png`, `ref_avenger_side.png`, local only until the owner says they can go in a public repo.

---

## 7. Traps

1. **Subpart and highlight custom properties:** SEUT's `linkedScene` or `highlight_objects` alone does not write `file=` / `highlight=` into the `.mwm`; set the custom property (`e["file"]`, `e["highlight"]`) too, and check with `mwm_dummies.py`.
2. **Stale window after `open_mainfile`:** a `win` / `area` / `region` held across `bpy.ops.wm.open_mainfile()` crashes live Blender (`WinError 10054`). Fetch `bpy.context.window_manager.windows[0]` again after it.
3. **Headless EEVEE can stall** over 60 s compiling shaders; render previews with Workbench or in the live Blender.
4. **Library-loaded `matrix_world` is `Identity(4)`** until linked: compute world matrices from the parent chain and `matrix_basis` (`sentinel_kitbash._eval_true_world_matrix`).
5. **`Atlas1 #10` hazard stripes end at `u = 0.7085`**, and past it wrap into `#7`; keep tiles inside `u ∈ [0.01, 0.69]`. Its tiles do not join: for an unbroken band use a tileable piece (`Atlas2 #66`) and split faces at each repeat end.
6. **Curved parts need 16 sides or more:** at 12 the faces meet at 30°, on the smoothing limit, and shade as facets (owner, 2026-11-29).
7. **Reload Models keeps dummies:** after a dummy or subpart change (`gun_x`, `barrel_y_start`), restart SE.
8. **Decals cannot stack:** decal materials write no depth, so a label on a plate decal fights it. Cut a window in the base decal (`D._add_cut_quad`) and lay the label in the hole.
