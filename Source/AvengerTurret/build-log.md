# Avenger PD Turret — Build Log

## 2026-11-28 — Gate 1: Design Doc Drafted
- **Done:**
  - Copied original reference photos to `Source/AvengerTurret/ref_avenger_high3q.jpg` and `Source/AvengerTurret/ref_avenger_low3q.png` and inspected 3x enlarged crops.
  - Audited `AvengerTurretTest.blend`, `GatlingTurret.blend`, `GVK_AvengerTest*.mwm` dummies, `CubeBlocks_Ballistics_Gatlings.sbc`, `CoreParts/Ballistics_Gatling_Weapons.cs`, and `CoreParts/Ballistics_Gatling_Animations_Vulcan2.cs`.
  - Confirmed `HWK_TwinPointDefense_BS1..3.mwm` and `HWK_TwinPointDefense.dds` are used only by `GVK_AvengerGatlingTurret` and `GVK_AvengerGatlingTurret_NPC`.
  - Confirmed live Blender 5.3.0 MCP connection (`C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`).
  - Drafted `Source/AvengerTurret/design.md` with replacement contract, parts/heights table, material palette, decal plan, collision plan, and 5 open questions.
- **Model source of truth:** Not yet created (will use per-part builders in Gate 2 until Stage 8 freeze).
- **Next:** Owner sign-off on Gate 1 (`design.md` + open questions), then Gate 2 silhouette blockout in `Source/AvengerTurret/AvengerTurret.blend`.

## 2026-11-28 — Gate 2 Silhouette Blockout (v1 → v11)
- **Owner decisions settled during Gate 2:**
  - Removed stepped barbette; tight circular azimuth ring (`D = 3.44 -> 3.32 m`, `+0.24 m` above deck) seats low/nearly flush inside a Hurricane-style circular ring trench (`R_out = 1.84 m`) on the plinth top deck.
  - Plinth rebuilt as a `3x3x1` **Heavy Turret Mount × Hurricane Platform hybrid** (reinforced truss sides, Hurricane dark port surrounds, kitbashed vanilla large cargo container yellow ports with crossbars + right-jamb blue keypads from `HurricanePlatform.blend`, Heavy Turret Mount octagonal top/bottom decks + 35 mm perimeter channel + 8 joint clamps + corner pads).
  - Stout, taller dark armored turret body (`2.36 x 2.32 m`, wider than `2.16 m` radome — zero hourglass) raises barrels to old-Avenger height (`h_pivot = 4.05 m` vs old `4.08 m`) while total height stays 30 cm below old Avenger (`h_total = 6.66 m <= 6.96 m`).
  - Radome uses straight vertical cylinder walls like Sentinel (`D = 2.16 m`, `H = 2.00 m`, `H/D = 0.93`) with a flush-recessed Sentinel-style camera/IR optic + `Emissive` state lamp.
  - Added owner's straight-on side photo (`Source/AvengerTurret/ref_avenger_side.png`); removed front/rear wedges, tightened base ring, widened core, widened barrel track (`gun_x = 1.68 m`), restored crisp chamfered-square collar plate, and lengthened/beefed barrels (`y_muzzle = -4.25 m`, `clamp_r = 0.250 m`).
- **Clearances verified (v11, dense 5 cm barrel sampling across -15..+80° pitch × ±15° yaw):** `plinth_edge_clear_at_neg15 = +286 mm`, `gimbal_vs_cheek_slot_at_15yaw = +120 mm`, `shroud_vs_cheek_slot_at_15yaw = +46 mm`, `barrel_vs_plate_0yaw = +240 mm`, `barrel_vs_plate_15yaw = +50 mm`, `barrel_vs_radome_15yaw = +293 mm`, `barrel_pair_15yaw = +660 mm`.
- **Model source of truth:** Per-part builder scripts in `Source/AvengerTurret/builders/` (`common.py`, `build_hybrid_plinth.py`, `build_blockout.py`), outputting `Source/AvengerTurret/AvengerTurret.blend` (not yet frozen).
- **Next:** Gate 2 v11 critic check and owner sign-off on Gate 2 silhouette before Gate 3 detailing.

## 2026-11-28 — Option 2 Sentinel-Grade Rebuild
- **Done:** Replaced the boxy v11 blockout with a fresh Sentinel-grade upper turret (`Source/AvengerTurret/builders/build_upper_turret.py`) built on `AvengerTurretTest`'s silhouette + the `3x3x1` Heavy Turret Mount × Hurricane hybrid plinth:
  - Wide low flush segmented turntable (`D = 5.72 m`, `+0.16 m` proud of plinth deck) seated in widened `R_out = 2.94 m` circular ring trench with recessed `Metal_Dull` slew gear teeth, 16 flush radial bevel ribs, and 24 hex deck bolts.
  - Sloped trapezoidal armored tower with flush front glacis armor frame + paintable bevel shield, rear radiator cowl with 6 cooling fins, side knee pedestals + diagonal A-frame deck outriggers, and ribbed ammo feed trunks into horizontal trunnion necks.
  - Chunky closed octagonal side gun pods (`AvengerElevL/R`) with `PaintedMetalScratched_Darker` bevel edge wear, 8-bolt outer trunnion drums, 10-bolt mantlet collars, and Sentinel-grade twin `BlackMetal` 6-barrel double-ring clusters with flash hiders.
  - Crisp overhanging chamfered-square collar plate with underside structural ribs and straight vertical-wall Sentinel-style radome (`D = 2.22 m`, `H = 1.96 m`, seamless cylindrical UVs, dark cap-seam groove, recessed front optic + `Emissive` lamp, 3 flush side louvers).
- **Verified clearances:** `h_pivot = 4.05 m`, `h_total = 6.78 m <= 6.96 m`, `plinth_edge_clear_at_neg15 = +291 mm`, `pod_vs_tower_at_15yaw = +233 mm`, `barrel_vs_plate_0yaw = +220 mm`, `barrel_vs_plate_15yaw = +35 mm`, `barrel_vs_radome_15yaw = +247 mm`, `barrel_pair_15yaw = +654 mm`.
- **Model source of truth:** `Source/AvengerTurret/builders/` (`common.py`, `build_hybrid_plinth.py`, `build_upper_turret.py`) -> `Source/AvengerTurret/AvengerTurret.blend` (not frozen yet).
- **Plinth upgraded to true kitbash:** Replaced procedural plinth in `build_hybrid_plinth.py` with genuine `Body` + all 6 `Decals_*` layers appended from `Source/HeavyTurretMount/GVK_HeavyTurretMount_3x3x1.blend` (preserving Keen custom normals via `DATA_TRANSFER`), cut clean `|u| <= 1.00 m` side openings inside the unbroken 30 mm top/bottom rim chamfers, extracted HurricanePlatform's dark chamfered port surrounds + right-jamb keypad cutouts, fitted 5 vanilla large cargo container yellow crossbar ports (`Pl_Port_F/B/L/R/D`) + 4 right-jamb blue keypads (`Pl_Keypad*`), and cut a 35 mm circular top ring trench (`R_out = 2.94 m`) under the flush turntable while keeping the bottom deck 100% untouched.
- **Next:** Owner review of kitbashed plinth -> Gate 4 shading check & triangle trim -> Gate 5 decal contact sheet & pass -> Gate 6 freeze, split, LODs, collision, BS1–3, export & icon.

## 2026-11-28 — Final Hard-Sci-Fi Redesign, Decals, Freeze, Split, LODs, BS1–3, Collision, Export & Deploy
- **Concept art:** Generated studio front-3/4 and rear-3/4 hard-sci-fi reference sheets (`Source/AvengerTurret/concept_front3q.jpg`, `concept_rear3q.jpg`).
- **Owner fixes applied:**
  - Replaced chunky front/rear tower frames with sleek faceted pyramidal-octagonal armored lower body (`Az_TowerHull`).
  - Moved Sentinel-style EO/FLIR camera + dual-IR optics + glowing `Emissive` state bar into the front lower body (`Az_Optic*`), keeping the straight vertical-wall cylinder radome clean (`Az_RadomeShell`, seamless cylindrical UVs, horizontal cap-seam groove, flush side louver banks).
  - Rebalanced gun pods & barrels: heavy stepped bolted circular mantlets (`D=0.61 m`) and armored barrel jackets (`D=0.52 m`) tapering into slimmer crisp twin `BlackMetal` 6-barrel clusters (`D=0.41 m` mid + double muzzle clamp rings).
  - Removed broken diagonal side stubs under gun pods; added clean curved rear-flank armored conduits into beefy horizontal trunnion sleeves and tucked lower rear gusset ribs.
- **Gate 4 & 5:** Verified clearances (`h_pivot=4.05 m`, `h_total=6.78 m <= 6.96 m`, `plinth_edge_clear_at_neg15=+333 mm`, `pod_vs_tower_at_15yaw=+138 mm`, `barrel_vs_plate_15yaw=+10 mm`, `barrel_vs_radome_15yaw=+285 mm`); laid verified Keen `Atlas2`/`Atlas3`/`Atlas4` decals (front radome circular sensor-dish ring + mitred panel frame + explosive diamond + service stencil, front glacis panel seam + rivets, twin rear service hatches + caution label, pod flank access panels + ammo stencil).
- **Stage 8 Freeze:** Saved checkpoint `Source/AvengerTurret/AvengerTurret_before_freeze.blend` (not committed). Model source of truth is now frozen `Source/AvengerTurret/AvengerTurret.blend`.
- **Stage 9–12 Split, LODs, BS1–3, Collision & Export:**
  - Split via `Source/AvengerTurret/tools/split_subparts.py` into 8 SEUT scenes (`GVK_AvengerTurret`, `_Azimuth`, `_ElevCenter`, `_ShroudAzL`, `_ShroudAzR`, `_ElevL`, `_ElevR`, shared `_Barrel`) matching `GVK_AvengerTest` sorter orientations, wired `detector_conveyor_1..5` + `detector_terminal_1..4` with `highlight` properties, and ran `decal_snap.py` per scene.
  - Built `LOD1..3` (`30 / 90 / 220 m`, `22,734 -> 18,604 -> 9,836 -> 3,657` polys) across all 8 scenes, custom whole-outline `BS1..3` (`Construction` material) on Main, and 4 tight Havok convex `Collision_*` shapes on Main (`Collision_Plinth`, `_Turntable`, `_Tower`, `_Radome`, all with UVs inside `3x3x3` bbox).
  - Exported all 35 `.mwm` files to `Content/Models/GVK_AvengerTurret/` with zero SEUT errors/warnings; verified every subpart `file=`, muzzle/scope dummy, 9 `highlight=` links, `HavokCollisionGeometry`, and `LOD1` links via `mwm_dummies.py`.
  - Rendered full-color 256×256 GUI icon (`Content/Textures/GUI/Icons/GVK_AvengerTurret.png`) via `icon_render_bg.py --subparts --fit 0.85`.
  - Updated `GVK_AvengerGatlingTurret` and `GVK_AvengerGatlingTurret_NPC` in `Content/Data/CubeBlocks/CubeBlocks_Ballistics_Gatlings.sbc` (`Model`, `BuildProgressModels`, `Icon`, `EmissiveColorPreset`). Legacy `GVK_AvengerTest*.mwm` kept until owner confirms in-game test.

## 2026-11-28 — Lower Body Redesign (Slim Center Spine + Open Diagonal Trusses) & Re-Deploy
- **Owner pick:** Replaced the faceted pyramidal monolith lower body with a slim vertical dark center spine (`1.44 x 1.60 m`, rotary seal base, front EO/FLIR camera + glowing `Emissive` bar, front access hatch, rear Sentinel-style finned cooling pack) braced by genuine open diagonal steel A-frame & X-truss frames (`C.add_strut` endpoint-to-endpoint beams) + upper collar-support struts + low open front/rear deck brace triangles.
- **Re-built & re-exported:** Re-froze `AvengerTurret_before_freeze.blend`, re-ran `split_subparts.py` + `build_lods_bs_collision.py`, re-exported all 35 `.mwm` files, re-rendered 256×256 GUI icon (`GVK_AvengerTurret.png`), rebuilt & deployed via `dotnet build -c Release`, and re-verified all Studio tests.

## 2026-11-28 — Sentinel-Kitbash v2 Redesign (All 11 Owner Points) & Re-Deploy
- **Kitbashed directly from `Source/GatlingTurret/GatlingTurret.blend` (`sentinel_kitbash.py`):**
  - Exact 1:1-diameter Sentinel 6-barrel clusters (barrels, notches, mid/front clamps, muzzle block, hollow flash hiders, recessed `BlackMattePlastic` bore floors, `Atlas3_Darker` flash-slot decals) extended cleanly to `y_muzzle = -4.12 m` (`barrel_pitch_r = 0.155 m`), plus Sentinel domed bolted mantlets & `0.61 m` dark barrel shrouds.
  - Exact Sentinel `24 cm` octagonal radome plate (`Prev_El_Plate` + `PlateBeams` + `Atlas4_Darker #1` alternating trapezoid pockets on all 4 unbroken sides + `Atlas3_Darker #13` corner dimple pads + `Atlas4_Darker #2` dome collar band).
  - Sentinel open mechanical guts inside the new node-to-node welded A-frame exoskeleton (`Az_ExoFrame`, no grey box spine): Sentinel rear Power Unit Box (vertical fins, power converter, slatted rear vent, glowing white status lamp, 5×5 side grilles, `DANGER HIGH VOLTAGE`), enlarged horizontal `MetalMilitary` Ammo Drum with twin trunnion feed chutes & central yellow-black hazard rotary feed column rising straight from plinth hub, Sentinel left electric drive motor, right hydraulic aux manifold + twin cylinders, rigid `Metal_Dull` conduit pipes + aligned clamps + `PaintedMetal_Colorable` armor guards, and twin armored cable trunks.
  - Enlarged octagonal gun pods (`0.86 x 0.98 x 1.20 m`) topped with Old Avenger sloped trapezoidal sensor housing & forward-facing `ButtonsAtlas_Darker #18` red domed LED decal.
  - Squared-up Sentinel-style Azimuth Coin (`Atlas1 #10` hazard rim band, `Atlas3_Darker #14` decal clamp bolts) bridged cleanly to the exo-frame via a chamfered-square subframe + sloped `45°`/cardinal buttress wedges with subtle `PaintedMetal_Colorable` Hub Plate & cheek accents.
  - Clean Sentinel-style straight vertical-wall radome (`D = 2.00 m` cylinder, `2.042 m` flared base skirt, `h_total = 6.91 m <= 6.96 m`, flush Sentinel decals only).
- **Verified clearances (`-15°..+80°` pitch × `±15°` yaw):** `plinth_edge_clear_at_neg15 = +286 mm`, `pod_vs_tower_at_15yaw = +95 mm`, `barrel_vs_plate_0yaw = +345 mm`, `barrel_vs_plate_15yaw = +121 mm`, `barrel_vs_radome_15yaw = +434 mm`, `barrel_pair_15yaw = +978 mm`.
- **Re-frozen, exported & deployed:** `LOD_POLY_TOTALS: {'Main': 29297, 'LOD1': 24555, 'LOD2': 14684, 'LOD3': 5878}`, `BS1..3: 484 / 542 / 418`, 4 Havok convex collision shapes, 35 `.mwm` files verified with `mwm_dummies.py`, `dotnet build -c Release` (`0` warnings / `0` errors), all 19 Studio test suites passed, deployed to `%APPDATA%\SpaceEngineers\Mods\GVK_Weapons`.

## 2026-11-28 — Azimuth body rebuilt from the ground up (X frames, Sentinel drum, link chutes)
- **Owner direction:** redo everything under the radome plate and between the gun mounts in Sentinel's style: Sentinel's drum on the trunnion axis, X side frames crossing at the trunnion bearings with the lower half larger, a little more open than Sentinel's A-legs, and a flexible link chute each side from the drum to just outside the trunnion bearing.
- **New builder `builders/build_azimuth_body.py`** (prefix `AzB_`), called from `build_all`; dims in `common.get_dims()`.
  - X side frames: one welded plate per side (`frame_lattice.lattice_plate`), x 0.82..1.00, feet at y ±1.25 on the deck, crossing at the pivot round a 0.44 m boss, open V on top, one big lower window over a 0.14 m sill. Flange step, scratched bevels as on Sentinel's legs. Bolted base flanges with `Atlas3_Darker #14` bolts.
  - Sentinel bearings ×1.15 (hex nuts and nut decals), outer cap at x ±1.214; fixed axle sleeves from drum caps to bearings.
  - Sentinel drum ×1.2, lathed full circle from Sentinel's profile (Sentinel's is cut open on top), Sentinel caps, Sentinel's three `Atlas4_Darker` bands at the same texel density.
  - Sentinel ammo feed column ×1.2 from the deck to the drum, tube stretched to reach; the receiver sits on the rotary seal, so the seal's hidden top bolt-ring decal is left out.
  - Two `Metal_Dull` link chutes (26 links each, dark core). Owner's pick: they hang. Each drops from a throat under the drum, hangs down through the X frame's lower window (lowest point 0.34 m above the deck) and rises outside the frame into a feed port under the fixed bearing housing. Each hangs in the plane y = 0, the plane a link chute bends in. Nothing that moves passes through them; outermost link at x ±1.115 (gimbal and pods sweep from 1.235).
- **Retired:** v4 coin bridge/knees/aprons, hub plate, plate beams, exo-frame, closed drum and feed channels, power unit, optics, equipment boxes and their decals. `build_radome_plate` still clears the old prefixes. Motor, hydraulics, power unit and camera return in the next equipment pass, using Sentinel's parts at their original orientation. Gemini's flipped cones came from `add_cyl_axis(r0, r1)` used the same way at ± positions.
- **Fixes in passing:** the coin hazard band now has 64 segments to match the coin's 64 sides (it had 72, so some chords sat 0.14 mm inside the rim); tiles are 12 % wider.
- **Tools:** `tools/rebuild_upper.py` rebuilds coin, plate, body and upper decals in the freeze file without touching the plinth; `tools/split_subparts.py` then writes `AvengerTurret.blend`. Decal snap: all Azimuth decals clean (drum bands 36 rounding breaks fixed, 0 left). The plinth's `Base_Plinth_Decals_Atlas4_Darker` still reports 16 design faults (built before this work, not touched).
- **Clearances:** h_pivot 4.05 m, h_total 6.91 m, pod vs body at 15° yaw +81 mm, barrel vs plate at 15° yaw +21 mm, chutes ≥ 8 cm from the gimbal and pod sweep.
- **Owner review (same day):** keep the scratched bevels on the X frames and base flanges, as on Sentinel's legs. Chutes rerouted to hang through the legs (above). Next, in order: a little more aesthetic bracing and camber on the X frames (feet standing wider at the bottom), then the equipment pass once the bracing is approved. Each piece of equipment brings a little bracing of its own.
- **Not yet done:** LOD0 export and in-game check, LODs/BS/collision/icon, equipment pass.

## 2026-11-28 — X-frame camber and bracing, arc feed channels, new chute end

- **Owner picks:** 12° camber; knee tie in the X window, gusset fins under the plate, front and rear cross ties; an arced black channel outside each bearing for the chutes to feed into, on the part that only pitches.
- **Camber:** each frame is sheared outward below the trunnion axis (x shifts by depth × tan 12°), not rotated, so the top and foot faces stay level and circles round the axis stay on their cylinders. Feet and base flanges sit 0.29 m further out; the upper ends lean 0.13 m in.
- **Bearing bosses:** a straight boss (r 0.45, x 0.715–1.11) through each frame, square to the axis, with a `Metal_Dull` race at its outer end. The cambered plate passes through it. The Sentinel bearings, their hex nuts and nut decals are gone (owner: the bolts there were meaningless).
- **Bracing:** knee tie in each frame at 0.83–0.93 m below the axis (splits the lower window in two); front and rear cross ties between the lower legs at the same height; a triangular gusset fin on the outer face of each upper member under the plate.
- **Arc feed channels (`ElC_FeedChannel`, `ElC_FeedWheel`, on AvengerElevCenter):** a black U channel, open outward, round the lower half of each bearing (−188° to +8°, x 1.12–1.235, r 0.40–0.555), on a wheel fixed to the trunnion shaft. It pitches with the shaft; the fixed feed shoe's tongue stays inside it over the whole −15° to +80° range.
- **Chute end:** each chute now hangs inside the frames, lies over the knee tie through the upper window and bends up into a feed shoe under the channel. Two cheek plates either side of the chute hold the shoe and stand on the knee tie. 23 links per side.
- **Clearances:** h_pivot 4.05 m, h_total 6.91 m, pod vs body at 15° yaw +60 mm (body max x now 1.235, the channel), barrel vs plate at 15° yaw +21 mm. Swept pod envelope (yaw ±15°, pitch −15° to +80°, binned by radius and angle): channel +26 mm, wheel +39 mm, shoe and cheeks +108 mm, frames +126 mm, ties and gussets +180 mm. Decal snap: all Azimuth decals clean.
- **Motion note:** in the WeaponCore setup each whole gun pod yaws on its `AvengerShroudAz*` gimbal and pitches on `AvengerElev*`; only AvengerElevCenter (the shaft and channels) is pitch-only. The channel only needs AvengerElevCenter, so it works with the current setup.
- **Not yet done:** owner review of the bracing, equipment pass, LOD0 export and in-game check, LODs/BS/collision/icon.

## 2026-11-28 — Pods tucked in, feed slot on the pods, vertical posts, chutes from the drum's rear

- **Owner asks:** feed integrated into the pods as a curved black slot following the pitch arc (no U channel); pods further in; vertical posts on the X frames as one part with them; then a much shorter chute along the owner's markup, leaving the drum on its end chamfer.
- **Pods:** `gun_x` 1.86 → 1.77 (pod faces derived as gun_x ∓ 0.43). Tried 1.69 first; the owner picked 1.77 after the plate-clip numbers below. The gimbal collar is shortened to x_in − 0.04 … x_in + 0.07 and the inner trunnion collars (`ElC_TrunnionCollars`) are gone.
- **Feed slot (`El*_FeedPlate` + slot in `El*_DecalPodA3`):** a raised arc plate on each pod's inner face round the trunnion axis (r 0.35–0.51, 20 mm proud, filling the lower inner chamfer), carrying Atlas3 #20 (black pill slot) bent along the arc, r 0.435 ± 0.055, −128° to +13° in pod axes, round ends kept, only the middle stretched. The chute stays at −90°, so in pod axes it sits at −90° + pitch; pitch −15…+80 plus the chute's 29° of width needs about 124° of dark slot.
- **Chutes:** a throat box on the drum's end chamfer at −65° (25° toward the rear), then one cubic Bezier with a shallow sag, through the frame's upper window under the bearing, arriving along x into the slot 45 mm past the pod face. 0.80 m and 17 links per side (the long sag under the knee tie was 1.76 m). Links twist from the drum's tangent to +y. Shoe, tongue and cheek plates removed. Clear of the window edge by 12 mm, the boss by 46 mm, the swinging pod by ≥ 77 mm at ±15° yaw.
- **Bearing:** hub arc r 0.44 → 0.37, boss r 0.45 → 0.38 (x 0.73–1.095), race r 0.19–0.33, so the chute (r 0.40–0.47) passes under it.
- **Posts:** each X frame plate now runs straight down from the plate at |y| 0.73–0.95 into the outer edge of each lower leg, with a tall window between post, arms and hub, closed by a 0.10 m rail under the plate. The gusset fins moved onto the posts' outer faces.
- **Clearances (mesh sweep, gun_x 1.77):** no radome-plate clip straight ahead or up to 5° inward yaw; the mantlet clips it 28 mm at 7.5°, 55 mm at 10°, 108 mm at 15° (at 1.69: 51 mm straight ahead and 188 mm at 15°). Swept pod envelope vs the fixed body ≥ 32 mm at ±15° yaw. WeaponCore leaves the side guns' yaw unlimited (±180) and their pitch −20…+85.
- **Not yet done:** owner review; equipment pass; LOD0 export and in-game check; LODs/BS/collision/icon.

## 2026-11-28 — Cone mantlets

- **Owner ask:** simpler, smaller cone mantlets with no air gap to the pod; the gatling rotor ring shows between the cone and the barrels.
- **Mantlet (`El*_Mantlet`):** one 48-segment frustum per pod, `mantlet_cone` (0.41, 0.31, −1.04): r 0.41 starting 25 mm inside the pod front face, r 0.31 at y −1.04, flat front, 12 mm bevel, PaintedMetal_Darker. Replaces the Sentinel mantlet, retainer, mantlet decals and barrel shroud. The rotor ring (r 0.27, spins with the barrels) now shows ahead of the cone face.
- **Front scoop:** slimmed to 0.30 × 0.07 m and moved down so the cone base doesn't swallow it; the rear scoop is unchanged.
- **Clearances (mesh sweep):** the radome plate is now clear up to 10° inward yaw; the cone clips it 10 mm at 12.5° and 41 mm at 15° (was 108 mm). Swept pod envelope vs the fixed body ≥ 70 mm at ±15° yaw.

## 2026-11-28 — Mantlet well, barrel carrier, vertical frames, bearing housings, outriggers

- **Owner asks:** smaller cone back sitting in a recess in the pod with black metal at the back, so it reads as gimballed; a more structural barrel-to-mantlet junction; vertical legs centred on the trunnion bearings with angled braces at the bottom; legs that capture the bearings; a horizontal top connection under the radome plate; pods in a little.
- **Mantlet:** `mantlet_cone` (0.36, 0.31, −1.04). The pod front face is now a ring round a 0.395 m well, 0.12 m deep (`mantlet_well`); the well floor is BlackMetal (third material slot on `El*_GunPod`). The cone starts at the floor, so a 35 mm dark gap shows round it. A bolted retainer ring (`El*_MantletRing`, r 0.30, 12 Decals #4 nuts) sits on the cone face round the rotor.
- **Barrel carrier (`Sp*_Carrier`, `Sp*_CarrierSteel`, `Sp*_DecalCarrier`, on the spinning Barrels part):** a six-lobed breech plate on the rotor face with six nuts between the barrels, steel collars round the barrel roots, a centre spindle, and a six-lobed clamp spider over the barrels' thicker band at y −1.56 with a hex nose nut. The split now decal-snaps the shared Barrel scene too.
- **Frames:** the 12° camber is gone (`_camber` and `x_camber_deg` removed), so the frames stand vertical at x 0.82–1.00, centred on the bearing bosses. Each frame carries a bolted housing ring round its boss (`AzB_BrgHousing`, x 0.79–1.03, r 0.465, 10 nuts on each face); the plate's hub arc grew to r 0.44 to run into it. The V between the upper arms is closed by a straight top chord under the plate (0.08 m, also over the post windows), leaving a crown window over the housing. Post gusset fins trimmed to 0.13 m so the swinging pods clear them.
- **Outriggers:** in line with the knee cross ties, one box strut per lower leg from inside the frame plate out and down to a shoe on a bolted foot pad at |x| 1.48 (`brace_foot_x`), 4 rivets per pad.
- **Chute:** two Beziers now, dipping under the housing (`chute_dip`: y 0.10, 0.56 below the axis) and rising into the slot; 0.80 m, 17 links. Clear of the housing by ≥ 30 mm, the boss by 101 mm, frame windows by 23 mm.
- **Pods:** `gun_x` 1.77 → 1.75 (owner's pick). At 1.72 the pod's inner top edge cut the radome plate edge 2–3 cm at 55–75° pitch even straight ahead; narrowing the plate to 2.50 m would have cleared it, and the owner kept the plate.
- **Clearances (mesh sweep, gun_x 1.75):** no plate clip from −10° to +10° yaw; 6 mm at −15° (pitch 75), the cone 27 mm at 12.5° and 60 mm at 15° inward. Swept pod envelope vs the fixed body ≥ 50 mm at ±15° yaw.

## 2026-11-28 — Frames out by their thickness, box legs, raised ties, pods pitch only

- **Owner rule:** the pods only pitch; the mantlets and barrels toe in and out for convergence. Body clearances are now checked against the pitch sweep only (q_env2 at 0 yaw). The subpart chain still has the pods under the yawing gimbal yoke (`AvengerShroudAz*`), so that chain needs reworking to match.
- **Frames:** out by their 0.18 m thickness to x 1.00–1.18. Bearing stack moved with them and shortened: housing x 0.97–1.21, boss to 1.225, race 1.22–1.255 (35 mm thick, was 45); axle sleeves now run to x 0.98. The race is 25 mm from the gimbal collar (`collar_vs_race`, was a 15° yaw figure).
- **Posts:** `x_post_y` (0.73, 0.95) → (0.62, 0.80) so the frame tops stay inside the plate's chamfer. The upper arms now meet the posts just under the top chord, so each post window closes at that meeting point.
- **Legs:** plain box members with the 12 mm bevel; the raised edge flanges (the I-beam look) are gone.
- **Ties and outriggers:** the front and rear cross ties and the outrigger tops moved up to `tie_h` (0.63–0.73 below the axis, was the knee tie's 0.83–0.93); the knee tie stays in each frame. Outrigger feet moved in to |x| 1.40 (about 71°), and the shoes are gone: the struts run straight into the bolted pads. Post gusset fins cut to 0.07 m.
- **Pods:** the dark front collar band and the front scoop are removed; the rear scoop stays.
- **Chute:** the dip now sits under the housing's outer half (`chute_dip` 0.7, 0.06, 0.56), and the chute runs 0.14 m into the pod (`chute_in`) so it can climb into the slot. Length 0.90 m, 19 links; 37 mm clear of the housing, 61 mm of the frame windows, 127 mm of the boss.

## 2026-11-28 — Pods on the trunnion shaft, mantlets toe in

- **Chain:** `Base` → `AvengerAzimuth` → `AvengerElevCenter` (shaft, both pods, their decals and the trunnion collars; pitch only) → `AvengerMantletL/R` (cone, retainer ring and its 12 nuts in `El*_DecalMantletBolts`) → `Barrels_L/R` (shared Barrel scene, spin). The gimbal yokes (`AvengerShroudAz*`) and the `AvengerElevL/R` parts are gone; the split writes 6 scenes, not 8. Each mantlet yaws about the pod's up axis through the well floor centre (`mantlet_pivot_y` −0.46). Muzzles and scopes moved onto the mantlets.
- **WeaponCore (`_L` / `_R`):** the mantlet is both azimuth and elevation part, which makes the gun azimuth-only (`WeaponController.UpdatePivotPos`); pitch 0..0 with `ElevateRate` 0, yaw ±12°, `RotateRate` 0.0015 rad/tick (about 5°/s). A side gun that reaches its yaw limit fails tracking and resets the target it shares with the centre aim (`SessionUpdate` AimAi), so the limit must stay out of reach in normal play. The side guns yaw toward the target in the pitched pod's frame while the centre aim slews; simulated over start pitch, target azimuth and elevation, the worst swing is 8.5° on a 180° slew at this rate (37.6° at the old 0.008). `ElevationPartId = "None"` was not used: WeaponCore then measures the pivot and alignment from the block, not the mantlet.
- **Clearances (mesh sweep, mantlets and barrels yawed then pitched):** at ±10° toe-in ≥ 45 mm to the plate (pitch 45) and 86 mm to the radome (pitch 80); at ±12° 28 mm to both; at 15° the barrels hit the radome at 80° pitch. The cone stays inside the 0.395 m well up to well past 15°; its back face sinks into the well floor on one side, inside the pod.
- **Weapon Studio:** a multi-part block now takes its traverse (rates, azimuth, elevation) from the aimer; the side guns' ±12° had made the Avenger read as a limited-arc turret.
- **Not yet done:** owner review; LOD0 export of the 6 scenes, `dotnet build` and an in-game check (full restart: new subparts); the old `_ShroudAz*` and `_Elev[LR]*` MWMs to delete at export; LODs/BS/collision/icon.

## 2026-11-28 — Barrel mounts recessed in the cone, carrier trimmed

- **Owner markup:** the grey six-lobed clamp spider over the barrel band, the centre spindle and its hex nose nut are gone, so Sentinel's black barrel bands and clamps show again. The barrel-root collars (`Sp*_CarrierSteel`) are `BlackMetal`, vanilla's dark polished metal, instead of `Metal_Dull`.
- **Recess:** the whole barrel cluster and breech plate sit 0.20 m further back (`barrel_recess` in `common.py`; `barrel_y_start` −0.40, `barrel_y_muzzle` −3.92, 0.17 m proud of the plinth face). The mantlet cone is now a lathe with a 0.28 m bore in its face, floored in `BlackMetal` 3 cm behind the rotor face (y −0.87); the retainer ring is an annulus round the bore, its 12 nuts at r 0.2925. The breech plate and collars sit inside the bore, the collar lips flush with the cone face.
- **Clearances:** `rebuild_upper.py` at ±10°: plate 41 mm, radome 31 mm. Mesh sweep at ±12°: 28 mm to the plate (pitch 45, the cone, unchanged), 64 mm barrels to radome (pitch 80). The rotor and barrel back ends now reach 6 cm behind the well floor into the pod; with the cone's back face, they cut only the floor, inside the pod and cone.

## 2026-11-28 — Round pod wells, no mantlet ring, flat breech cover

- **Pod well:** the front face joined the octagon's 8 corners straight to the 48-point well rim, so on the long flat sides some faces cut across the hole (6 per pod even faced backward) and the opening read flat-sided. The outline now gets a vertex wherever a rim vertex's ray from the gun axis meets it (`_octagon_ray_verts`); the rim measures 0.402 m all round after the 9 mm bevel, with no flipped faces.
- **Mantlet:** the retainer ring (`El*_MantletRing`) and its 12 nut decals (`El*_DecalMantletBolts`) are gone (owner); the cone face is a plain lip round the bore. The MantletL/R scenes now hold the cone only.
- **Pod rear:** the three stepped, tapered drums (0.62 m drum, 0.48 m drum, octagonal cap, 33 cm deep) read as rocket stages (owner). One flat cover replaces them: `pod_breech_cover` (r 0.26, 0.06 m), PaintedMetal_Darker, centred on the gun axis, with 10 bolt decals at r 0.225.

## 2026-11-28 — Direct-drive motor on the shaft, ammo drum on the deck

- **Motor (`AzB_Motor*`, AvengerAzimuth):** owner: a large direct-drive motor on the shaft with brackets to the top plate. Housing r 0.40 × 0.90 m (PaintedMetal_VeryDark) with 11 cooling ribs to r 0.42, end bells and BlackMetal bearing caps; two 4 cm saddle hangers at |x| 0.38 hug its top and flare to bolted flanges under the plate (10 nut decals each); terminal box on the rear with a DANGER HIGH VOLTAGE decal. The axle sleeves now start at the bearing caps (x 0.55).
- **Ammo drum (`AzB_Drum*`):** owner: on the bottom, turned 90° so its ends face front and back, biased to the rear, with an ammo access. Sentinel's profile at r 0.38, y −0.25..1.05, axis z −0.58, on two saddle cradles (y 0.50, 0.88); Sentinel's cap on the front end; on the rear end, a hinged loading hatch with a pull handle and an AMMUNITION label (Atlas2 #52). The drum bands follow it round (8 faces per atlas repeat); the band faces inside the feed neck are left out.
- **Feed:** Sentinel's hub plate and rotary seal stay on the deck; a short neck (r 0.18) runs from the seal into the drum's belly. Sentinel's tall feed tube, receiver and hazard decal are gone, and so are the old link chutes; the chutes are to be rebuilt from this drum.
- **Rear cross tie:** owner picked raising it over the drum (`tie_h_rear` 0.35..0.45 below the axis, y ±0.37) with its outriggers; the front tie is unchanged. Gaps: about 5 cm to the drum top and 5.7 cm to the motor ribs.
- **Feed slot:** owner: it was blocked by the bearing housing (r 0.465). `feed_slot_r` 0.435 → 0.53 and `feed_plate_r` (0.35, 0.51) → (0.445, 0.615), same arc; under the axis the plate now hangs 0.125 m below the pod (owner: fine). Swept over pitch −15..80°, the plate keeps ≥ 87 mm from the bearing parts, frames, braces and plate.

## 2026-11-28 — TEFC motor, service box on the deck centre, larger drum further back

- **Motor (`AzB_Motor*`):** owner, after a photo of an industrial TEFC motor: make it look like this. Cast frame (`motor`: core r 0.36, fin envelope 0.88 m square, 0.80 m long, PaintedMetal_VeryDark) with horizontal cooling fins on the sides and vertical fins under it and between the feet; end shield on +x with 8 radial ribs, 8 bolt decals and a BlackMetal bearing cap; fan cowl on −x (r 0.42) with six vent decals on its end, the shaft running through it; feet up, bolted to two I-beam rails under the radome plate (`motor_rail_x` 0.26); terminal box with a DANGER HIGH VOLTAGE lid and two cable glands pointing down on the rear side. The saddle hangers are gone. The axle sleeves start at the bearing cap (x 0.56) and at the cowl face (x −0.68).
- **Service box (`AzB_Svc*`):** owner: no stacked circles on the deck centre; a big utility/service box there instead. Sentinel's hub plate, rotary seal and feed neck are gone. Box 1.10 × 0.90 m, deck to z −0.25 (`service_box`), lidded, on a base skirt with corner posts; two access-door decals and a gauge on the front, two vents on each side.
- **Drum:** owner: larger and further back, joined to the box. `ammo_drum` r 0.38 → 0.52, y −0.25..1.05 → 0.60..1.75, axis z −0.486 (5 cm off the deck); saddles at y 0.74 and 1.61, outboard of the outer bands; band decals 5 faces per atlas repeat; Sentinel's front cap dropped. A flanged square feed duct (0.30 m) runs from the box's rear face into the drum's front end. The rear hatch hinges now sit on the lid's edge.
- **Gaps:** motor fins 4.5 cm above the raised rear tie and 11 cm above the box lid; cowl 5.7 cm from the tie; box 7.3 cm and its frame 5.6 cm from the ties; drum 17 cm from the braces. No overlaps but the sleeve meeting the cowl face. Decal snap: no misses on the new decals. The chutes are still to be rebuilt from this drum.

## 2026-11-29 — Twin drums under the motor, Y splitter from the deck centre

- **Owner:** the motor is good, the drum looked misplaced. Service box removed; two smaller drums under the turret centre, just under the motor, one beside each leg; a Y splitter feeding ammo and power from the platform centre to the drums; chutes from the drums to the pods later. Blocked out two ways (drums along the shaft, or front-to-back); owner picked front-to-back.
- **Drums (`AzB_DrumL/R`):** Sentinel's profile at r 0.38 (`ammo_drum`), y −0.50..0.60, axes at x ±0.57 (`ammo_drum_x`), 5 cm inboard of the X frames, axis z −0.626 (5 cm off the deck); tops 10.6 cm under the motor fins. Two saddle cradles each (`drum_saddle_y` −0.37, 0.47, outboard of the bands); a hinged loading hatch with an AMMUNITION label on each rear end, hinge outboard. Band decals 7 faces per atlas repeat.
- **Y splitter (`AzB_YSplit*`):** slip-ring coupling on the deck centre (bolted base flange, seal band); a Y-shaped junction block with 45° shoulders and a DANGER HIGH VOLTAGE sign on its front; two square ammo arms, flanged at the root (the flange fills its shoulder face), square out of the shoulders into a port on each drum's inner side. The port is a trapezoid in the front view, its base following the drum's curve (0.36 m chord) and its 0.24 m face square to the drum, centred where the arm crosses it. Owner review: the power cables along the arms and their gland block came off (too cluttered), and the ports went from square blocks to trapezoids. The 0.38 m gap between the drums keeps the arms short (about 0.15 m).
- **Checks:** drums 5 cm from the X frames, 6.7 cm from the ties, saddles 9 cm from the coupling; the only overlaps are the ports sunk into the drums. Decal snap: no misses.

## 2026-11-29 — Outlet hoods on the drums, link chutes to the pods

- **Owner sketch:** the chute comes out of a hood on top of each drum (then: a little longer, more pronounced out of the top), runs out level, sags a little and rises into the pod.
- **Outlet hood (`AzB_ChuteOutlet`):** on each drum's top, running outboard (`chute_outlet`): base on the drum's curve from |x| 0.50 to 0.80, a 45° slope on the inboard end, flat top at z −0.15 (3 cm under the motor's fan cowl on −x), square outboard face with a dark mouth (`AzB_ChuteOutletMouth`), 0.32 m deep.
- **Chutes (`AzB_ChuteLinks`, `AzB_ChuteCore`):** the old link builder (0.22 m links, 0.046 m pitch) on a new path in the x-z plane at y 0: level out of the mouth at z −0.21 (`chute_exit_z`), level at the bottom of a dip under the bearing housing (|x| 1.07, z −0.265, `chute_dip`), level into the feed slot directly under the axis, 0.14 m into the slot plate (`chute_in`); 0.67 m, 14 links a side. The links keep their width along y the whole way, so no twist. The old throat on the drum's end chamfer and its settings (`chute_throat_*`, `drum_scale`) are gone.
- **Checks:** links 5.9 cm under the bearing housing, 8.4 cm from the X frame, 7.3 cm above the drum; hood 6.1 cm from the cowl. Swept over pitch −15..80°: nothing on the pods comes within 6.7 cm of the links, except the pod body where the chute end sits inside the feed slot plate (0.22 m deep, hidden at every pitch).

## 2026-11-29 — Slimmer hoods, slot 1.5 cm up, chutes as a ribbed duct

- **Owner:** the hoods looked too chunky, the chutes met the pods 1 or 2 cm too low, and the chutes looked like a dinosaur fossil rather than real chutes.
- **Hoods:** 0.32 → 0.27 m deep; top z −0.15 → −0.155, 1 cm over the mouth; the underside now runs level 1 cm under the mouth and leaves the drum at |x| 0.65 instead of dropping to the drum at the face, so the face is 0.11 m tall instead of 0.19.
- **Pod connection:** `feed_slot_r` 0.53 → 0.515, so the slot decal and the chute's end sit 1.5 cm higher; the chute stays centred in the slot, its end still inside the slot plate.
- **Chutes:** the separate light Metal_Dull links and their black core (the fossil spine) are replaced by one continuous swept duct (`AzB_ChuteDuct`, PaintedMetal_Darker, 0.22 × 0.07 m), with a raised rib at every link joint (0.055 m pitch, `AzB_ChuteRibs`), a hinge-pin rivet decal on each side of every link (`AzB_ChuteDecalRivets`, Atlas3_Darker) and a collar at the hood mouth and at the slot plate.
- **Checks:** chute 6.1 cm under the bearing housing, 8.6 cm from the X frame, 5.7 cm above the drum; hood 6 cm from the cowl. Pitch sweep −15..80°: nothing on the pods within 7 cm, except the chute end inside the slot plate. Decal snap: no misses.

## 2026-11-29 — Box saddle, Sentinel power box, tilting sight, azimuth drives, conduits, side units

- **Owner:** the I-beam rails under the motor looked jury-rigged; wanted Sentinel-inspired details (a power supply on the back, a sight on the front but not on the radome) and large features to fill the negative space. Picks from the proposal sheet: box saddle, sight as a tilting head on its own subpart, power box hung from the plate, azimuth drives, armoured conduits and side units; no front armour plates. The two concept images are not to be used.
- **Saddle (`AzB_MotorSaddle`):** the rails and foot flanges are gone. A 0.80 × 0.92 m box saddle from the motor feet to the plate, chamfered bottom edges, a 3 cm overhanging top flange with bolts underneath, three ribs front and rear and two each side, nut decals beside each foot.
- **Power box (`AzB_Pwr_*`, `build_equipment.py`):** Sentinel's finned electronics box, converter and status lamp x1.15 under the rear of the plate (box y 0.82..1.23, fins to 1.29, top sunk into the plate; converter z 0.15..0.46). Its vents, window, HV sign and one panel decal came with it.
- **Sight (`AzB_SightYoke*`, `Sgt_*`):** a bolted yoke under the plate front (mount plate, two tapered cheeks with a lightening hole, capped bearings) holds a chamfered head (0.54 × 0.34 × 0.30 m) on a trunnion pin, tilt axis y −0.98, z 0.40. Sunshade hood, Sentinel's camera window x1.10 on its face, hatch and rivet decals, cable connector behind. The head is part `AvengerSight`: `split_subparts.py` now writes `GVK_AvengerTurret_Sight` (7 meshes) under `subpart_AvengerSight` on the azimuth, with `muzzle_sight` and `scope_sight` at the lens. It needs a fourth, non-firing WC weapon to tilt it (not added yet).
- **Azimuth drives (`AzB_AzDrive*`):** one on each rear corner of the deck at (±1.65, 1.40): bolted base flange, chamfered gearbox and cover, upright finned motor, fan cowl with vent decals, outboard terminal box with an HV sign.
- **Conduits (`AzB_Cond*`):** twin pipes with clamps and end glands. Power box to each trunnion bearing under two plate hangers each; Y splitter rear face between the drums, in a guard channel on a pedestal, up behind the rear tie (bracketed to it) into the converter. A single black feed from each motor terminal-box gland into the converter.
- **Side units (`AzB_SideL/R_*`):** Sentinel's finned auxiliary unit x0.8 on the deck under each pod, between the outrigger feet; the −x one is a mirror copy with its custom normals carried over.
- **Checks:** no overlaps except intended contacts (parts sunk into the plate or deck, pipes into their boxes, the sight's trunnion pin through the yoke). Pitch sweep −15..80°: nothing on the pods or the elevation centre within 3 cm of the new parts except the cross trunnion, 2.5 cm from a conduit clamp at 80°; the sight head swept about its own axis touches only its pin. Decal snap: no misses.

## 2026-11-29 — Front armour, sight drum in the radome

- **Owner:** keep the front apron (proposal C) and add a narrower plate above it, from under the radome plate's front edge, its foot sloping in. That plate would hide the sight, so the sight moves into the base of the radome as on the Sentinel: a rotating drum recessed in an opening. It keeps its own rotating part and is the non-firing aim weapon the guns are slaved to (a hidden elevation-only entry tilts the pods; HANDOFF §2 has the WC entries).
- **Radome opening (`Az_RadomeShell`, `build_equipment._cut_radome_opening`):** the shell is rebuilt each run and cut with an Exact boolean: a rounded rectangle 0.84 × 0.60 m (corners r 0.10) centred at z 1.69, above the skirt step, as a pocket back to y −0.51. Its walls take PaintedMetal_VeryDark, its lip is bevelled 1.8 cm. No radome decals were in the way.
- **Sight drum (`Sgt_Drum*`, `Sgt_El_Camera*`, part `AvengerSight`):** r 0.26, 0.68 m long on an axis at y −0.83, z 1.69, with a flat across its face 0.20 m from the axis carrying Sentinel's camera window x1.10 and four bolts. End caps with bolt rings and axle stubs run in two bearings (`AzB_SightBrg*`) set into the opening's side walls. Turned to any pitch, the drum stays 1.9 cm (ends) to 7 cm (middle) behind the radome's surface and 4 cm clear of the opening. The old yoke and head under the plate are gone.
- **Armour (`AzB_ArmPlates`, `AzB_ArmMounts`, `AzB_DecalArm`):** paintable plates with bolt rows round their edges. Apron: 1.80 m wide, 45 mm, from the deck at y −1.30, standing in a bolted foot rail. Upper plate: 1.20 m wide, 50 mm, from under the radome plate's front edge (y −1.24), under a bolted top flange, with two gussets behind it up to the plate's underside. Owner: the upper plate runs on down and meets the apron at the lower front tie, so both end at y −0.695, z −0.38 on the tie's front face in a chevron; their ends cross inside each other, so the joint reads as one bent plate. The apron's struts are gone.
- **Checks:** only intended contacts (plates in their rail and flange, gussets in the plate, axle stubs in the bearings); the plates sit 1.1 cm off the brace frame. Pitch sweep −15..80°: nothing on the pods within 3 cm of the new parts except the earlier conduit clamp (2.5 cm at 80°); the drum swept about its axis touches only its bearings. Decal snap: no misses.

## 2026-11-29 — Dark armour with a split X, smaller sight, fewer signs

- **Owner:** a split X decal on the upper plate; the perimeter bolts fastened nothing; plates very dark metal, not paintable; the apron as narrow as the upper plate; too many HIGH VOLTAGE signs; the sight camera and opening a little smaller and the camera nearer flush with the radome's front; the two side units at the foot of the legs deleted.
- **Armour:** both plates `PaintedMetal_VeryDark` (no colour mask, so not paintable) and 1.20 m wide; the apron's foot rail 1.24 m with four bolts. The perimeter bolt rows are gone; bolts stay only on the foot rail and the top flange.
- **Split X (`AzB_DecalArmX`, Atlas3_Darker, `_x_panel`):** on both plates, the Atlas3 X panel's recessed top triangle (#42) turned to all four sides, every copy with the same UVs. Each copy is mapped by the triangle's ideal corners (where its straight edges meet) onto one quarter of the face cut by its diagonals, so the gaps are exact: 4 cm (`X_GAP`) between the triangles and to each face's visible edges (the sides and top end inside the 8 mm bevel, the crease into the other plate, the top of the foot rail). Owner: equal gaps, and the same X on the lower plate. Tried first: the panel built from #42 top and bottom and #43 left and right (owner: not the one meant), then Atlas1 #8, the split X of pill grooves (owner: cartoonish).
- **Signs:** the high-voltage signs on the motor's terminal box, the Y-splitter and both azimuth drives are gone; the power box keeps its two.
- **Side units (`AzB_Side*`):** deleted.
- **Sight:** axis moved forward to y −0.90 (z 1.69). Drum r 0.205, 0.60 m long, flat 0.19 m from the axis; Sentinel's camera x0.95 on a pad 2 mm proud of the flat, so its lens sits 0.6–1.3 cm behind the radome's surface (was 6.7 cm). Opening 0.76 × 0.49 m (corners r 0.09; was 0.84 × 0.60). The drum's ends still stay 1.5 cm behind the curved shell, so the camera stands proud of the drum; to let it tilt to 80° a second Exact cut adds a round chamber (r 0.278, 0.48 m long) round the axis, and the camera swings up behind the opening's top lip.
- **Checks:** only intended contacts; the camera stays more than 2 cm from the shell over −15..80°, the pad 1.4 cm at 80°. Decal snap: no misses.

## 2026-11-29 — Deck plates: seams, splice bolts, grilles

- **Owner:** the turntable deck looked too bland; decals only, from a proposal sheet: A (seams and bolts) and C (grille plates), no new geometry.
- **Seams (`Az_DecalDeckSeams`, PanelingDarker #58, `build_decals._add_deck_plating`):** 1.6 cm strips 1.5 mm above the clamp ring's top (z −1.0485): rings at r 1.95 and 2.62 and 12 radials between them every 30° (0°, 30°, ...), so the deck reads as a centre disc, 12 outer plates and the bolted clamp band. Rule: V1 outward on the rings, counter-clockwise from above on the radials; the radials run 2 mm into each ring and draw after it. The r 1.95 ring runs on under the azimuth drives' bases. The proposal's second ring stopped at 2.58; it moved to 2.62 so every radial ends in a seam.
- **Splice bolts (`Az_DecalCoinAndEquip`, Atlas3 #14):** 5 cm, three per plate on each side of the r 1.95 seam (r 1.905 and 1.995), none under the drive bases.
- **Grilles (Atlas3 #37, 5 × 5 holes):** 0.42 m square, facing the centre, in the outer plates at 75°, 105° (rear), 195°, 345° (sides) and 225°, 315° (front corners); moved from the sheet onto plate centres so no seam crosses one. The plates under the drives (45°, 135°) stay plain.
- **Checks:** a ray-cast clearance map of the deck (nothing but the drive bases on the seam rings); renders top, both 3/4 views and a side close-up. Decal snap: no misses.

## 2026-11-29 — Smaller deck

- **Owner:** reduce the deck's radius a little.
- **Turntable (`common.get_dims`):** `turntable_r_out` 2.86 → 2.74 m (Ø 5.48 m), `turntable_r_inner` 2.56 (was 2.62), so the clamp band is 18 cm wide (was 24). 12 cm is about as far as it goes with the azimuth drives where they are: their bases reach r 2.52, and the band's seam is at 2.56. The coin, clamp ring, deck floor, slew race and gear, rim hazard band and the LOD/BS coin frustums all follow the dims.
- **Plinth trench (`Base_PlinthBody`, `tools/resize_plinth_trench.py`):** `trench_r_out` 2.94 → 2.82, so the gap round the coin stays 8 cm. The tool moves the trench's 96 vertices along their radius in place (the plinth is never rebuilt) and gives their loops the builder's planar UVs.
- **Deck decals:** the outer seam ring follows `turntable_r_inner` (2.56); the radials and grilles fit between 1.95 and 2.56 (grille centre r 2.255). The 24 clamp rivets sit mid-band at r 2.6225, 6.2 cm (was 6.8).
- **Checks:** a new clearance map: the 2.56 seam and the rivet ring clear the drive bases; renders top, both 3/4 views and the side close-up. Decal snap: no misses.

## 2026-11-29 — Bigger saddle, radial drives, Sentinel plate corners, leg foot plates, square armour

- **Owner:** the elevation motor's saddle about 50% larger in plan; the azimuth drives turned square to the deck's radius and centred in their outer deck plates; the radome plate's corner bevels as small as Sentinel's, with 5 trapezoids (4+1) on each long side; the 4 triangle gussets at the top of the legs removed; the legs bolted up to the plate through a foot plate along their tops, without the bevelled corners at their top front and back; the armour a little wider so the upper panel is square; new options for the six deck vent decals.
- **Saddle (`AzB_MotorSaddle`):** 1.20 × 1.38 m (was 0.80 × 0.92), top flange 6 cm overhang. Ribs: five on the front and rear faces (over each foot, the centre and the ends), three on each side; flange bolts between them on all four sides. It stays 9.5 cm from the conduit hangers and 7 cm from the power box.
- **Azimuth drives:** at 45° and 135°, r 2.255 (mid-plate between the 1.95 and 2.56 seams; was (±1.65, 1.40)), turned so the base flange's edges run radial and tangential and the terminal box faces out (`build_decals.az_drive_centres`). The flange keeps 1.7 cm to each seam and 8.7 cm to the X frame's base flange. Splice bolts under a drive are skipped by its turned square (`_under_drive`).
- **Radome plate:** `plate_chamfer` 0.56 → 0.35 (Sentinel's 0.311 of a 1.15 m half width, scaled). Each flat carries Sentinel's trapezoid layout scaled by flat length: the 4-pocket Atlas4 #1 strip, a 6 mm gap, its first pocket again (u 0.0068–0.2441), as on Sentinel's `Prev_El_DecalPlateTrim`. Barrel clearance to the plate is unchanged (9.3 cm at zero toe, 4.1 cm toed in); the pods' worst gap stays 1.9 cm at 80° (feed plate, flat side).
- **Legs:** the gusset fins under the plate are gone. Each X frame now stops 3 cm under the plate (`x_top_t`) on a 3 cm foot plate along its top (|y| ≤ 0.86, 7 cm overhang each side, like the base flange), with seven bolts in a row under each overhang. The post tops are square (no 4.5 cm chamfer).
- **Armour:** both plates 1.36 m wide (was 1.20), worked out so the upper plate's visible face is square (1.36 m from the crease to the top flange's underside); foot rail, top flange, bolts and gussets follow.
- **Checks:** overlaps only where intended (motor feet into the saddle, frames on their foot plates, drives and armour on the deck, gussets into the plate). Decal snap: no misses.

## 2026-11-29 — Dimple vents in the deck plates

- **Owner:** turned down two sets of six vent decals (A–F, G–L); asked for the many-holes decal, curved to the plate's radius and framed by a seam; picked the dimple field over the Atlas4 perforated tray; then a different outline and a field grown until the frame keeps the same gap to the plate's seams all round; picked the Paneling #61 double strip out of six outlines (thin groove, double strip, riveted band, bolt-hole band, V-groove, raised rib).
- **Vents (`build_decals._add_deck_vents`):** the six Atlas3 #37 grilles (0.42 m squares) are gone. Each of the plates at 75/105/195/225/315/345° now carries an Atlas3 #46 dimple field, 26 × 10 holes, in r 2.094–2.416, framed by the 40 mm Paneling #61 strip (bevel strip + seam, V1 outward all round, mitred corners). The frame sits 79 mm (`DECK_VENT_GAP`) from the edges of all four plate seams, so its sides run parallel to the radial seams rather than radially; the field sits 17 mm inside the frame.
- **Seamless dimples:** #46 tiles from its first hole column's centre to its last (columns measured from the normal map at 546.5–732.5 px, pitch 37.2 px), so the half holes at each join make whole ones; tiled whole, it doubled a column at every join.
- **Checks:** the splice bolts inside the inner seam (outer edge r 2.02) clear the frame by 1.7 cm. Clearances unchanged. Decal snap: no misses.

## 2026-11-29 — Corner bolt tabs, front equipment box, drums moved back

- **Owner:** replace the splice bolts with a different fastener, one in each corner of the outer deck plates (picked Atlas3 #16 from a numbered sheet of the atlas fasteners); remove the lower front armour plate for a sloped equipment box with an armoured front, as wide as the armour, steeper than the apron but footed where it was; move the ammo drums and their mounts back one band spacing so the chutes and the Y splitter stay put.
- **Deck fasteners:** the 66 Atlas3 #14 splice bolts at r 1.905 and 1.995 are gone. Each corner of the 12 outer plates has an Atlas3 #16 hex-bolt tab, 61 × 42 mm (Keen's large-grid median), long axis square to the ring seam, flat end 5 mm off it, head into the plate, its centre line 45 mm from the radial seam (48 tabs; none fall under the azimuth drives).
- **Equipment box (`build_equipment.build_armour`):** the apron is gone. A box 1.366 m wide (the armour's width, 2 cm narrower behind the armour plate) stands on the deck from y -1.30 back to y -0.30 (3 cm clear of the Y splitter's coupling), its top at z -0.43, the lower front tie's underside. Its front is a 45 mm armour plate leaning 25° back (`BOX_FRONT_DEG`; the apron leaned 42°) from the apron's old foot to the box top at y -1.008, standing 1.9 cm proud of the top at its front edge, with the split X decal and the apron's foot rail (front bolt row only). Each side carries an Atlas3 #33 access panel and a #24 slatted vent.
- **Upper plate:** same line as before, now run down 5 cm to the box top (foot at y -0.674, its back face 1.3 cm into the tie's lower front edge) on a bolted 5 cm foot rail. Width re-solved so the visible face stays square: 1.366 m (was 1.36).
- **Drums:** 0.306 m back (one band spacing): y -0.194 to 0.906. The chute hoods and Y splitter stay at y 0 and now sit over each drum's front band. Saddles at y -0.064 and 0.776, plate half width 0.30 → 0.24 and flange 0.70 → 0.54 m, so the front one keeps 1.3 cm off the Y splitter's junction and 3 cm off its coupling. The box's back is 10.6 cm from the drums.
- **Checks:** overlaps only where intended (box on the deck, under the tie and behind its armour and rails; saddles on the deck and drums; drums with their hatches, hoods and Y-splitter arms). Clearances unchanged. Decal snap: no misses.

## 2026-11-29 — Level cross ties

- **Owner:** the front and rear cross ties and their angled outriggers at the same height and angle.
- **Change:** one `tie_h` (0.35–0.45 m below the axis, z -0.15..-0.05) for both ends; `tie_h_rear` is gone. The rear tie kept its height (raised over the drums, owner 2026-11-28; it can't drop without hitting them), and the front tie and its outriggers rose from 0.63–0.73 to match, moving from y -0.627 to -0.369 along the legs. The front and rear brace geometry now mirrors exactly.
- **Box:** its top no longer follows the front tie: `BOX_TOP_Z` keeps it at -0.43, and the tie now runs 28 cm above it.
- **Checks:** overlaps only where intended (tie ends in the legs, outrigger pads on the deck, the conduit bracket on the rear tie). Clearances unchanged. Decal snap: no misses.

## 2026-11-29 — Outrigger posts spread, rectangular equipment box

- **Owner:** the outrigger posts were too close together (markup: about 1.4 m apart, front and rear); the front equipment box becomes a rectangular box in the motor saddle's cheeked, gusseted style, with no sloped armour face.
- **Outriggers:** new `brace_h` (0.70–0.80 m below the axis) for both ends, where the legs are at |y| 0.69: the posts now stand 1.38 m apart (were 0.74), tops at z -0.39. The cross ties stay at `tie_h` over the drums: at the posts' height a rear tie would run through both drums.
- **Equipment box (`build_armour`):** the 25° armour plate and its deck foot rail are gone. The box is 1.366 m wide (the armour's full width; was 2 cm narrower each side), from y -1.30 (`BOX_FRONT_Y`) to -0.30, deck to z -0.43. Like the motor saddle turned up the other way: 35 mm chamfers on its front and back top edges, a 30 mm bolted deck flange with a 6 cm overhang on the front and sides (flush at the back, by the Y splitter's coupling), and tapered 24 mm ribs (5.5 cm deep at the flange, 2 cm at the top): five on the front, three on each side. Flange bolts sit between the ribs. The side vent (#24) and access panel (#33) are centred in their bays (y -1.01 and -0.59).
- **Checks:** overlaps only where intended (box and pads on the deck, the conduit bracket on the rear tie). Clearances unchanged. Decal snap: no misses.
- **Ribs, second pass (owner: 50% further out at the bottom, 50% more of them):** 8.25 cm deep at the flange (was 5.5; still 2 cm at the top), eight on the front evenly from corner to corner and four on each side (16, was 11). The flange overhang grew from 6 to 9 cm to carry them. Side decals: the vent in the front bay (y -1.08), the access panel cut to 84 % (0.236 × 0.335 m) in the back bay (y -0.52). Checks: overlaps unchanged, decal snap clean.

## 2026-11-29 — Braces on the frame posts, box ribbed all round

- **Owner:** the cross bars and angled outriggers still weren't where the markup put them; more ribs on the box sides, ribs on its back, cutting the back if needed.
- **Braces:** the markup's boxes sit on the X frames' vertical posts (`x_post_y` 0.62–0.80), not lower on the legs. Ties and outriggers are back at `tie_h` (z -0.15..-0.05), now at the posts' centre, |y| 0.71 (1.42 m apart; were 0.74 on the legs, then 1.38 low on the legs). `brace_h` is gone. The rear tie clears the drums by 9.6 cm, the front tie clears the upper armour plate.
- **Deck conduit:** its run back to the converter rose 2 cm to z -0.01 to pass over the moved rear tie, and its bracket now sits on the tie's top at y 0.71 (was on the tie's back face at y 0.429).
- **Box:** back cut 9 cm to y -0.39 (`BOX_BACK_Y`), so the deck flange now overhangs the back by 9 cm too and keeps 3.1 cm off the Y splitter's coupling. Ribs: eight on the back (in line with the front's), six on each side (15 cm apart, was four at 28 cm): 28 in all. Bolts between every pair. Side decals fit their 12.6 cm bays: vent in the second bay from the front, access panel in the fourth, both 10.6 cm wide.
- **Checks:** overlaps only where intended (pads, box and bracket on the deck, tie ends in the posts, the conduit glands in their boxes). Clearances unchanged. Decal snap: no misses.
- **Outrigger feet out (owner: the heights are good; step the feet out to give the pads some space):** `brace_foot_x` 1.40 → 1.52. The pads' inner edges were flush with the frame base flanges (both at |x| 1.25); they now stand 12 cm off, their outer corners 8 cm inside the deck's 1.95 m seam. The struts' tops are unchanged. Checks: the braces now touch only the deck and the posts. Decal snap clean.

## 2026-11-29 — Steeper upper armour plate

- **Owner:** less slope on the front armour plate, its foot brought forward to about the middle of the box.
- **Change:** the plate keeps its top (y -1.24, under the radome plate's front edge); its foot moves from y -0.674 to the middle of the box top, y -0.845 (`BOX_FRONT_Y`/`BOX_BACK_Y` midpoint). The old line through J is gone. The visible face stays square (owner rule), so the shorter plate narrows the armour and the box with it: 1.366 → 1.317 m. The box's front and back ribs now space from 8.3 cm inside its corners at any width.
- **Checks:** overlaps unchanged (box and rails), the front tie is further from the plate. Clearances unchanged. Decal snap clean.

## 2026-11-29 — Gun pod detail (ideas A–I)

- **Owner:** the pods look bland; detail them without changing their shape much. Picked all nine ideas from the callout sheet.
- **Layout:** two ring seams (PanelingDarker #58, V1 to the rear, laid onto the bevelled pod so they run over the edges) at y ±0.25 split each pod into front, middle and rear panels. They run from the inner face's top edge round the outside to the bottom's inner edge; the front one breaks under the sensor housing. Nothing goes on the inner face or the lower inner chamfer (radome plate, trunnion collar, feed plate).
- **Parts (`build_pod_details.py`):** front: five 16 mm cooling fins, 3.5 cm high, round the bottom, outer chamfers, outer side and top. Middle: a 3 cm cheek plate (0.42 × 0.46 m) with a hub boss (r 0.13) over the trunnion. Rear: a raised hatch frame with its door 6 mm below it, five hinge knuckles along the top, a pull handle and a dark latch; an ejection hood under the rear with a dark mouth facing down; two lifting eyes on bolted bases on the top. Seven tapered gussets round the breech cover (none at the bottom, over the rear scoop).
- **Decals:** #16 hex tabs at the seams where the faces are free (not on the fins, the outer face or under the housing). Dimple vents (#46 in #61 frames) on both upper chamfers. Hazard arcs (Atlas1 #10, grey like the coin rim) above and below the muzzle well. CAUTION MOVING PARTS (Atlas2 #17) with green and red lamps on the upper outer chamfer. AMMUNITION and the explosive diamond (Atlas2 #19, laid by its outline to keep its neighbours out) on the door. Split X (Atlas3 #42) on the cheek plate, the hub cap on the boss, bolts round the plate, the hatch frame and the eye bases. The old side hub cap, access panel, AMMUNITION and corner rivets are gone.
- **Checks:** pitch sweep −15..80°: the new parts touch nothing (closest 5.3 cm, gussets to the ammo chute at 80°); the feed plate's contact with the chute is as before. The hub boss is sunk past its foot bevel (it poked 2 mm out of the plate face). Decal snap clean.
- **Pared back (owner markup: "it feels a bit cluttered"; "remove the heat fins, its too much"):** the cheek plate, its hub boss, bolts and hub cap are gone, and the split X now sits straight on the outer face's middle panel, 4 cm inside the seams and the face's bevels. The cooling fins are gone, so the front panel is plain. The rear scoop is gone too, which reverses the 2026-11-28 decision to keep it; with it gone the breech cover has its eighth gusset at the bottom. Its black inner box went with it; the sensor pocket's black box is now `El*_PodSensorPocket` (was `El*_PodScoops`). Checks: the sweep is unchanged (new parts clear, closest 5.3 cm at 80°), decal snap clean.

## 2026-11-29 — Barrel drive, gun raised, gas cylinder

- **Top box gone (owner: "out of place and boring looking now"):** the old Avenger's sensor housing on each pod top, its black pocket (`El*_PodSensorPocket`) and its red LED. The front seam now runs unbroken over the top, with #16 tabs there like the other faces.
- **Hazard arcs gone (owner: "look bad and incomplete"):** mocked up no stripes, a 1.8 cm Atlas2 #66 yellow ring round the well (all the side flats leave room for) and two straight #66 bars above and below it; the owner picked no stripes.
- **Rear (owner: "more substantial", the gusseted round plate "doesn't do it for me"):** mocked up a ribbed receiver box (+24 cm), a gearbox with the drive motor (+41 cm) and a flanged end cap with a breech block (+26 cm); the owner picked the drive. The breech cover (`El*_PodTopAndBreech`), its gussets and bolt ring are gone. In their place (`drive_parts` in `build_pod_details.py`): a bolted flange plate (0.66 × 0.80 m), a gearbox (0.52 × 0.64 × 0.15 m, rear edges chamfered) with eight tapered ribs, and the motor (r 0.14, 0.175 m can, end bell, shaft cap) 10 cm above the pod axis on a bolted mounting flange, cradled by two saddle cheeks, its terminal box and gland outboard; an inspection cover under the motor. Bolts between the ribs, round the motor flange and on the cover. Before deciding, a ray map of the free depth behind the rear face over the whole pitch range found 25 cm at the inner edge and over 60 cm from x 1.45 out (the brace frame is the nearest part).
- **Gun raised (owner: close the gap at the top, the pod stays put):** the barrel axis, the mantlet cone and the well sit 6 cm above the trunnion axis (`gun_z` 0.36 in `common.py`), so the well's rim is 3.5 cm at the top as at the sides, and the face under it is 15.5 cm deep. The Mantlet and Barrels subpart pivots, the barrel markers, the build-stage barrels and the clearance check follow `gun_z`.
- **Bottom barrel fires (owner: keep the line of fire centred):** `muzzle_center` and `muzzle_missile_1/2` (and their scopes) were level with the top barrel, 15.5 cm above the trunnion axis; they now sit level with the bottom barrel, 9.5 cm below it.
- **Gas cylinder (owner: "a small gas chamber or motor or something" in the enlarged face):** mocked up a gas cylinder, twin recoil buffers and a side-mounted motor; the owner picked the gas cylinder (`gas_parts`): a bolted block (0.20 × 0.12 m, 4 cm proud) and a cylinder (r 0.048, 0.27 m) pointing forward with two bands and a hex end nut, all below the cone however it toes.
- **Checks:** pitch sweep −15..80°: the new parts touch nothing (closest 9.9 cm, the flange to the ammo chute at 70°); the feed plate's chute contact as before. Barrels to radome at full 10° toe and high pitch: 9 mm (31 mm before the rise). Decal snap clean on the pods. The rear bolts' decal frame no longer flips with the side, so the right pod's bolts face out too.
- **Side door simplified (owner: "simplify the access doors"):** mocked up a bolted cover plate, a plain door (one dark hinge bar and handle) and a flat decal hatch; the owner picked the decal. The hinged door, its frame, five-knuckle hinge, handle, latch, corner bolts and explosive diamond are gone. In their place an Atlas3 #30 square hatch (0.30 m) on the rear panel's outer face with the AMMUNITION label under it (`HATCH_*` in `build_pod_details.py`). The pitch sweep matches the last round and the decal snap is clean.

## 2026-11-29 — Doubled X panels, flat chamfers, twin gas buffers

- **Panels (owner's mockup: the middle panel's decals doubled):** the seams moved from ±0.25 to y −0.48, +0.02 and +0.52 (`POD_SEAMS`), so each pod has two 0.50 m panels between 10 cm end bands. Each panel has a split X on the outer face and dimple vents on both upper chamfers. Hex tabs sit on the panel sides of each seam, none on the end bands. The hatch decal, AMMUNITION, CAUTION MOVING PARTS and the two status lamps are gone (owner: drop them all), and with them the pods' Atlas2 and ButtonsAtlas decal objects. The ejection hood moved 8 cm forward (y 0.26..0.50) to clear the rear seam; the lifting eyes sit on the rear panel's centre (y 0.27).
- **Chamfers (owner: "some small chamfers around the gun pod bodies"):** the first try cut 2 cm chamfers into the geometry and let the 9 mm bevels run along both sides of them (owner: "huge ugly ass multi-step chamfer"); single 1.2 and 1.8 cm bevels then read as no chamfer at all. Kept (picked from two): one flat 45° face 2.5 cm deep round both ends (`pod_rim_chamfer`) and 1.5 cm flats on the eight long edges (`pod_edge_chamfer`), none of them bevelled; the 9 mm bevel stays on the other hard edges and round the mantlet well (bevel weights). The flat round the well is now 1 cm.
- **Twin gas buffers (owner: the single gas cylinder looked "too phallic"; the earlier twin idea "done better"):** mocked up an accumulator lying across the face, a finned block, a louvred vent and a plain face first; the owner asked for the twin instead. `front_parts`: a bolted base block (0.36 × 0.10 m, chamfered front), two cylinders (r 0.036, 0.16 m) at a ±0.10 with base collars and gland rings, piston rods and a crosshead yoke with two nuts across the rod ends, all dark except the rods; three bolts on the block. All of it stays below b −0.35.
- **Checks:** pitch sweep: no new contacts; the hood's closest approach to the ammo chute is now 17.0 cm (was 17.5). Seams on the surface everywhere; decal snap clean on the pods.

## 2026-11-29 — Fewer worn edges, flat painted chamfers, clean gusset joints

- **Worn edges (owner: "tone down the amount of scratched chamfer edges", keep the narrow wear on the X legs):** `PaintedMetalScratched_*` bevels stay on the X legs (12 mm, clamped by the mesh to about 5 mm; 7 mm visible), the base and top foot flanges (8 mm), the outrigger braces and cross ties (5 mm, to match the legs) and the coin rim (10 mm). The coin's 2.6 cm top chamfer is gone (owner: too large). The front equipment box gets 5 mm worn edges on its chamfers and deck flange (owner); its ribs are a painted object of their own (`AzB_ArmRibs`).
- **Painted bevels everywhere else:** `finalize_obj(flat_chamfers=True)` raises the angle limit to 50°, so a 45° chamfer cut into the mesh stays one flat face, as on the gun pods (owner: "that style of chamfer looks great"). Sized per part (owner: case by case): bearing housing and arm box 12 mm, bearing boss and motor cowl 10 mm, drive gearbox, drive cowl and motor saddle 8 mm, motor frame 6 mm, drive motor 5 mm, the rest unchanged.
- **Gussets (owner: connect better, no chamfer under their contact edges):** `C.contact_weights` sets bevel weights and leaves every edge of a contact face (in a wall, on a flange, in the radome plate) unbevelled; `finalize_obj(weighted=True)` bevels by weight. Used on the equipment box ribs, the motor saddle ribs (`AzB_MotorSaddleRibs`) and the rail, top flange and two gussets behind the upper armour plate (`AzB_ArmMounts`).
- **Checks:** decal snap unchanged on the body; split clean.

## 2026-11-29 — Zone 1 decals: welds and markings

The owner asked for "a full aesthetic decal pass … intricate, not just slap some stickers and labels randomly". They picked weld lines on all structural joints, a designation stencil, data plates and side and drum numbers, industrial density, and a zone-by-zone pass (sketch, approval, build, then the next zone). Zone 1 is the X frames, braces, bearings and equipment box. Its sketch was approved with one change. The owner on the AUTHORIZED PERSONNEL ONLY sign: "don't bother with that unless it looks like its a label you'd encounter when attempting to open up a panel".

- **Fillet welds (`build_welds.py`, Decals #55 on PanelingDarker, 320 beads):** each bead is a strip folded into the corner, one edge on each face, each edge lifted 1.5 mm along its own face's normal. U tiles at 74 px per bead width, so the bead's ripples keep their size; rows split at the texture's repeat window (u 0.0303–0.9429).
  - Frame toes on the base flange and under the top foot plate: mitred closed loops.
  - Bearing housings: arcs on both faces, clipped to the frame plate.
  - Outrigger braces: into the post and onto the pad.
  - Cross ties: into the posts.
  - Equipment box and motor saddle ribs: on both sides of every rib and round the wall foot.
  - The upper plate's foot rail and both gussets.
  - The outrigger-to-post joints use a longer leg on the post side, which keeps their 23° wedge from tilting into the post.
- **Markings (`build_markings.py`):**
  - Data plates (Atlas3 #34, 7.2 cm, two TextAtlas lines in windows cut through the plate): XF 01 / SN 4416 on the left frame's front post, XF 02 / SN 4417 on the right frame's, EQ 01 / SN 3108 in a front bay of the equipment box. The frame plates sit above the outriggers, which hide the posts lower down from the side.
  - Side stencils: L and R, 9 cm, on each rear post.
  - GREASE: 1.4 cm, with a nipple decal (Decals #4), at the top of each bearing housing.
  - CAUTION MOVING PARTS (Atlas2 #17): on the right frame's front post by the trunnion.
  - Trip-hazard stripes (Atlas1 #10): on both side faces of every outrigger's lower half.
  - L is the +x frame and R the −x frame.
- **Panel labels (`build_equipment.py`):** RESTRICTED AREA on the +x access panel and the HV triangle (Decals #38) on the −x panel, each in a window cut through the panel decal (`D._add_cut_quad`). These are the labels a crew meets when opening a panel. The AUTHORIZED PERSONNEL ONLY sign on the frame was dropped.
- **Layouts shared with the decals:** `EQ.armour_layout(d)` (box ribs, flanges, gussets) and `AB.saddle_layout(d)` (motor saddle) now feed both the geometry and the welds.
- **Checks:** decal snap reports 0 for all eight new decal objects; the existing decals are unchanged. In the renders, every weld meets its joint and every label is readable.

## 2026-11-29 — Zone 1 welds traced from the meshes and mitred

The owner on the first weld pass: "You are missing welds around the tips of all of the gussets and also around the joints at the bearing frame mounts. They also need to be mitered correctly and I see many welds that are not mitered".

- **New engine (`build_welds.py`, 681 beads, 92 corner caps):** every joint now comes from the built meshes. The member's evaluated mesh (bevels applied) is cut just off its support, a plane or the bearing housing's cylinder, so each bead follows the member's real outline and mitres round every corner.
  - Legs scale with the joint's angle.
  - A bead that runs into another solid stops on that solid's bead edges, and a weld triangle closes each three-way corner.
  - Over a convex flange edge, a bead rolls onto the next face.
- **Gussets:** welded round both tips: on the plate's back face, under the top flange, up the flange's back edge and under the radome plate. The gusset's front edge sat 7 mm off the plate at the top; it now runs 2 mm into it (`build_equipment.py`).
- **Bearing mounts:** a closed loop round each of the eight frame arms where it enters the housing, including the arm's sides inside the frame holes.
- **Ribs:** every box and saddle rib is welded round its toe and over its far end, with a cap at each foot corner. The upper plate is now also welded under its top flange.
- **Bolted joints stay unwelded:** rail to box, top flange to radome plate, saddle flange to radome plate, hub boss to housing.
- **Checks:** decal snap reports no design faults. 10 triangles on the saddle's front and rear rib ends rounded onto their face, along the bead's outer edge only; the se-dev-seut `decal_snap.py` fix the same day (a vertex where decal faces fold clears the surface under each face, not only the one under their average) leaves 0. Close renders of every joint type show the beads meeting at each corner.
- **Side letters dropped:** the owner on the L and R stencils on the rear posts: "look dumb just sitting there by themselves". They are gone; the XF 01 / XF 02 data plates tell the frames apart, and zone 2 is to add pod side numbers.

## 2026-11-29 — Azimuth drive feet and the pod barrel drives welded

The owner: the azimuth motors "have an unnecessary chamfer at the bottom of them between the body and their footing, remove that chamfer and weld around that edge"; the pod drive's gearbox chamfer "would look good if it matched the style you did on the front and back of the gun pods (large 1 step chamfer with shade smoothing)"; then weld the gearbox's footer and gussets "similar to how you did the other boxes".

- **Azimuth drives:** the gearbox's foot on the base flange has no bevel (`C.contact_weights`), and a bead runs round it (`AzB_WeldsDrives`, 8 mm onto the flange, 10 mm up the box, clear of the rivets).
- **Pod gearbox:** its outline now has the pod body's 1.5 cm edge flats (`gearbox_section`), and its rear end has the pod ends' chamfer: one flat 45° face, 2.5 cm deep (`pod_rim_chamfer`; was 2 cm). On the plain octagon the chamfer's faces met at 31°, over the 30° smoothing angle, so the band broke into flat facets at every corner. With the flats they meet at about 16° and shade as one band, as on the pod ends.
- **Pod drive welds (`build_pod_welds`, `ElL_` / `ElR_WeldsDrive`, 208 beads, 32 caps):** the gearbox on its flange, every rib on the flange and on its wall, wrapped round its toe and far end, a cap at each rib's foot. The side ribs' toes are 1 cm from the flange's side, so their beads there reach 1.5 mm onto the flange. The gearbox and ribs stand in the flange with no bevel at their front faces. The flange stays bolted to the pod: no weld there. `ribbed` now takes a flange facing along any axis.
- **Checks:** decal snap 0 left in every scene, the new beads included; the design faults are the old 16 plinth, 4 + 4 drum band and 12 box window triangles. Close renders of both drives show the beads closed round every joint.

## 2026-11-29 — Azimuth drive bodies chamfered, cap seams as decals

The owner: "add a similar smooth chamfer around the bodies of the azimuth drive units"; the conical caps on the ends of cylinders "have a mesh seam which could be switched to decal seams (top of the azimuth drive motors, ends of the ammo drums, backs of the gatling barrel motors)".

- **Azimuth drive gearbox:** the pod gearbox's finish: 1.5 cm flats on its upright edges and one flat 45° chamfer, 2 cm, round its top (`C.add_poly_loft_z`). Its cover follows the top face, 5 mm in, so the motor flange above keeps its old overhang. The foot and its weld are unchanged.
- **Caps lathed with their cylinders (`C.add_lathe`):** the drive's fan cowl and its cap; the drums, whose profile loses Sentinel's V groove where the barrel meets each end cone (the barrel now runs into the cone at full radius); the pod drive motor's can and end bell (`PD.motor_profile`). No groove is left between them.
- **Decal seams (`D.ring_seam`, PanelingDarker #58):** a ring 1.2 cm onto the cylinder from each cap, on the cylinder's own facets, V1 towards the cap: `AzB_DecalAzDriveSeams`, `AzB_DecalDrumSeamsL` / `R`, and the motor rings in `ElL_` / `ElR_DecalPodSeams`.
- **Checks:** decal snap 0 left in every scene. Three drum seam triangles count as design faults: they lie inside the Y splitter's couplings on the drums' inner sides, where the couplings cover them.

## 2026-11-29 — Side wings on the upper armour plate

The owner: "short angled side wings attached to the front armor plate, they'd be trapezoidal shaped and angle back toward the legs, but not full reach the legs". Three mockups (A: 45°, B: 45° with the tip high, C: 30° and wider); the owner picked "C: 30°, wider".

- **Shape (`EQ.wing_layout`, `AzB_ArmWings`, very dark metal like the plate):** each wing is swept 30° back from the plate's plane and reaches 24 cm out. Its root runs up the plate's outer edge from 1 cm above the foot rail to the top corner's chamfer (1.30 m). Its tip spans 20–80% of that (0.78 m). It stops 13 cm short of the frame's inner face, 3.7 cm under the radome plate, 6 cm from the box and 6.6 cm from the front tie.
- **Folds:** each wing is the plate's thickness × cos 30° thick, so its front face folds off the plate's front face at the outer edge and its back face off the plate's back face. The square-cut root end stands in the plate. The plate's side faces and the wings' root ends have no bevel (`C.contact_weights`), so neither fold leaves a groove; the exposed plate edge is the 1 cm above the rail.
- **Welds (`WD.fold`, in `AzB_WeldsBox`):** a bead along both folds, 8 mm onto the plate and 10 mm onto the wing. On the front it wraps the convex fold as two strips meeting on the edge. On the back it is a fillet in the 150° corner. Each end stops 2 mm inside the wing's edge bevel, along its line.
- **Checks:** decal snap 0 left in every scene; no new design faults. The wing beads use u 0.0303–0.9429 and sit 1.5 mm off the solids. Close renders of the front, back, top and bottom of the right wing and the front of the left show both beads closed along the folds.

## 2026-11-29 — Wing end welds, yellow rim band, smoother curves

The owner, on a render from behind: "add the short welds at the top and bottom too, also the warning stripes on the legs look dumb, just remove those. The warning stripe around the edge of the azimuth platform should switch to yellow and be patterned seamlessly all the way around." They marked long slots on the front and back of the legs and picked "the groove inside #3" from an atlas sheet. They also asked for "a shade smoothing pass, especially on the conduit runs".

- **Wing end welds (`_wing_joint`, `fold`):** a short bead across each wing's root at its top and bottom, where the wing's face crosses the plate's side: 8 mm onto the plate, 10 mm onto the wing, square to the joint. Each stops 2 mm inside the bevels of the wing's front and back edges. The wing's bottom comes down to 9.6 mm over the rail at the front, so the rail bead on the plate's sides now takes at most half that gap.
- **Outrigger hazard stripes:** removed (`AzB_MarkHazard` is gone).
- **Rim band (`Az_DecalCoinHazard`):** yellow and black `Atlas2 #66`, a tileable piece, in 44 whole repeats round the coin's 64 sides (`D._add_cyl_seamless_band`). Each face is split where a repeat ends, so the stripes run on unbroken. `Atlas1 #10` was cut into 16 tiles that did not join.
- **Leg slots (`AzB_DecalFrameSlots`, `Atlas3_Darker`):** the recessed groove inside Atlas3 #3 (px 1952–2020 × 71–225), 10 cm wide on the 18 cm faces: on each post from 6 cm under the pivot to 9 cm under the top foot plate (0.56 m), on each lower leg 12.5 cm in from both chamfered ends (0.64 m). `D.groove_slot` cut it in three along its length so the end walls kept their size and only the middle stretched. The groove is a ramp, flush at its top and deepest at its bottom wall. **Dropped** after one look, owner: "I don't like those slots after all". `AzB_DecalFrameSlots` and `D.groove_slot` are gone; the rebuild snaps 0 left with the same design faults.
- **Smoothing:** a faceting audit of every solid found the conduit pipes and the motor feeds at 10 sides (36° between faces, over the 30° smoothing angle), and three parts at 12 (exactly 30°, on the limit): the drum hatch hinge knuckles, the azimuth drives' glands and the pod drive studs. All are 16 sides now. The other flat edges the audit found are bevels and intended 45° chamfers.
- **Checks:** decal snap 0 left in every scene, no new design faults. Close renders show the rim band where its repeats wrap round (angle 0), the smooth conduits, and both end beads on the right wing.

## 2026-11-30 — Plinth rebuilt on the finished Heavy Turret Mount

The owner: "rebuild the plinth using the latest version of the heavy turret mount", with only the trough and the ports changing, the side ports "integrated cleanly like I did on the Hurricane plinth". On the clash between the heavy mount's top brackets and the Hurricane's lintel corners, they kept the brackets at 1.75 m and took tighter corners.

- **Body and decals (`build_hybrid_plinth.py`):** the heavy mount's `Body` and six decal objects as it now stands, moved down 2.5 m, Keen's normals kept. The old cut-and-paste surround slab (`Base_PlinthPortSurrounds`), its keypad cutouts and the `DATA_TRANSFER` normals pass are gone.
- **Side surrounds (`plinth_surround.py`, ported from the Hurricane's `port_surround.py` and `cargo_ports.py`):**
  - Each side is split on its centre line, then cut along the old shroud's outline (|s|, |b| ≤ 1, chamfered at 1.79). Everything in front of n 3.35 inside it goes, the bottom centre bracket included.
  - Lintel and sill at band height down to b 0.755, with the band's rounded bevel. Jambs sit 1.54 cm over the struts (`raise_jambs`), with the 4 cm 45° bevel down to the yellow port.
  - The inner struts stop on the jambs' outer walls, closed with an end cap.
  - The corner pieces carry the vanilla band-end curve, pressed from 0.29 m into the 0.135 m to the bracket (from s 1.135, 14 mm short of the bracket at 1.149), top and bottom. They shade smooth along the curve, since the four facets showed at close range.
  - Decals inside the outline and under the corner pieces are trimmed.
  - A dark backing plate (n 3.40–3.44, 1.96 m square) sits behind each port.
- **Ring trough (`plinth_trench.py`, the Hurricane's `ring_trench.py` profile at `trench_r_out` 2.82):**
  - The top port, its moat and the deck inside the ring go. The deck is cut along a 64-sided outline, and cut lines over kept faces are dissolved.
  - The moat's 8 mm 45° bevel, a dark wall, and one dark floor face 35 mm down.
  - Atlas4 piece 3 runs round the ring as a trim line, 4.3–6.3 cm from the edge as beside the perimeter moat. The eight deck lines that crossed the ring end on it in pointed T-joins.
  - The seat ring, tie-downs, bars and arrows inside the trim line are gone.
- **Ports and keypads:** the Hurricane's five cargo ports and four keypads, moved in 2.5 m to the side faces (the bottom port stays put).
  - The shift now composes each part's own transform. Appended objects read an identity world matrix until evaluated, and the keypads' 15.5° housing turn and the bottom port's 13 mm lift had been dropped, which buried the keypads behind the jambs and left the bottom port 13 mm proud.
  - The keypads now stand flat on the right jambs as on the Hurricane.
- **Decal snap (`split_subparts.py`):** runs again while anything is left. 24 of the heavy mount's seam triangles over the bottom deck's edges, beside the corner posts, round on a coarser grid at z −3.75 than in the heavy mount's own file, and clear only on a second run (3.2 mm stand-off).
- **Tools:** `tools/rebuild_plinth.py` (new) rebuilds the plinth in the freeze. `tools/resize_plinth_trench.py` is gone, since the builder now takes `trench_r_out`. Checkpoint: `AvengerTurret_before_plinthv2.blend`.
- **Checks:**
  - Rays from outside into each surround (straight on and 35° from four sides) stop in front of n 3.38 inside the port and match the original heavy mount outside it. Rays from inside the plinth outward find no light gaps. Rays down into the ring all stop above the floor.
  - No body faces sit under the bottom port's frame.
  - All 9 detectors cover their meshes.
  - Decal snap: 0 left in every scene, no new design faults.
  - Renders: the side straight on and at 3/4, the corners close up, the keypad, the trough with the coin, a T-join, top and bottom.
- **se-dev-seut checks (owner: "Remember to follow /se-dev-seut"):**
  - Keen's normals on the heavy mount's kept faces: max 0.45° off. No back-facing first hits from grazing rays on game-rounded vertices. The ring trim's groove runs the same way as the heavy mount's moat trim.
  - Two decal faults found and fixed. The heavy mount's bay seam strips (5.5 m long triangles at n 3.653, b ±0.46) cross the port outline with no corner inside it, so the trim missed them and they floated 21 cm in front of the backing plate; `trim_decals` now also cuts faces that span the outline, down to n 3.35. The Hurricane keypad frames' two screw decals each sat 9 mm over their plate, which `decal_snap.py` does not lower; `_seat_decals` sets them 1.5 mm over it.
  - After the fixes: no decal face without UV area, nothing within 3 cm in front of a decal, and the only floating samples left are the bottom-edge seams' outer corners over the edge bevel (2.3–2.7 mm stand-off at their centres).
  - Workbench against a magenta world, back-face culling on and off, 7 views (3/4, two grazing, two corners, trench, bottom): no pixel shows magenta only with culling. Wireframes show no intersecting geometry.
  - Critic, round 1 (fresh context, renders only): 8/10.
    - The slew race had 48 sides in the 64-sided trench, so its facets crossed the trench wall's. Fixed: `build_slew_race` (split out of `build_coin_and_deck`) builds it with 64 sides on the trench's vertex angles, 7 mm inside the wall all round. `rebuild_plinth.py` now rebuilds it with the plinth.
    - Not changed, checked against Hurricane renders at the same angles:
      - The bright crescents at the keypad housing's sides are the Hurricane keypad frame's own screw decals on the housing's side walls.
      - At the bottom corners the strip's top edge meets the curve where it leaves the jamb, as on the Hurricane. The jamb's side wall shows wider because the heavy mount's strut beside it sits 3 cm under the jamb face.
      - The curves' 4-segment outline is Keen's band-end curve, as at the heavy mount's own band ends.
  - Critic, round 2 (fresh context, Hurricane renders at the same angles as reference): 8/10. Keypad, symmetry, strut ends, bottom port, grazing and low views clean.
    - "Shutter deeper than the Hurricane's": rays give the same profile on both (frame 3.6 cm, shutter 13.65 cm behind the band face); the shadow difference is the two files' render settings.
    - Left for the owner: between each jamb (s 1.0) and the heavy mount's top bracket (s 1.149), the gap shows the heavy mount's own parts under the tight curve (a strip stub, a small window of the light bay panel, the strut). The jamb's side wall there is 3 cm deep, against 1.5 cm on the Hurricane, since the heavy mount's struts sit 1.5 cm deeper than the Hurricane's.
  - From the heavy mount itself, also in its own file (`Decals_Atlas4_Darker`): 16 faces with no UV width in one direction (normal map flips), at the side faces' lower and upper strips (±3.753, ±1.501), and 128 floating triangles of the corner-post trim, 1.3–5.8 mm off at their centres.

## 2026-11-30 — Side bands straight across the ports

The owner, on a side view with the band's lower edge marked top and bottom: "lets remove that tight curve and just go straight across similar to the heavy turret mount", the frame round the port to be settled after.

- **Band (`plinth_surround.lintel`):** the heavy mount's band and its 45° bevel (one face, 9.7 mm) now run straight across over and under the port, at its own lower edge (b ±0.9154). Inside the outline the new band face and bevel meet the heavy mount's, cut at the outline's chamfer, on the cut's own vertices.
- **Jambs (`plinth_surround.jamb`):** built at the bevel's foot (n 3.7404), so the bevel comes down straight onto them. They fill from the port's bevel up to b ±0.9057, with the Hurricane's rounded outer edge. The rounded edge's top end stops on the heavy mount's wall under the band bevel. Beside each jamb the heavy mount's strip runs on to the jamb's outer wall and ends square on it.
- **Gone:** the corner pieces and their curve (`band_curve`, `corner_piece`, `smooth_along`), the band-height lintel and sill down to b 0.755, and `raise_jambs`, since the jambs are built at their final height. The decal trim now drops decals under the jambs outside the outline's chamfers, and keeps the strip's decals beside them. The curved version's scripts and .blend files are in the session scratchpad until the owner settles the frame.
- **Checks:** no magenta-only pixels in 7 back-face views. Keen's normals on the heavy mount's kept faces are at most 0.45° off. No back-facing hits from grazing rays on rounded vertices. The decal checks are unchanged, with only the bottom-edge seam stand-off and the heavy mount's own `Decals_Atlas4_Darker` faults left.

## 2026-11-30 — Port frame settled: jambs at 1.00 m, screw heads

The owner, shown the frame widened to the top brackets: "I dislike the widened variant a lot, I want to see more of the angled braces, not less". Then shown it narrowed to 0.88 and 0.80 m, which shows the V braces down to the port (with two places the keypad could go, since a 22 cm keypad no longer fits on the jamb): kept 1.00 m. Of the four detail mock-ups (plate seams, hazard stripe, warning sign, screw heads) the owner picked the screw heads and had no preference on markings, so none were added.

- **Screws (`plinth_surround.jamb_screws`):** the heavy mount's bracket screw decal (`Atlas3_Darker`, 4.39 cm, 3.8 mm off the face, its own UV orientation on every side), four per jamb at |a| 0.95, |b| 0.86 and 0.50, clear of the keypad. Added to `Base_Plinth_Decals_Atlas3_Darker` after the decal trim.
- **Checks:** decal snap moved nothing in `Base_Plinth_Decals_Atlas3_Darker`; side and grazing renders show the jamb screws sitting like the bracket ones.
- **Also fixed:** the previous section of this log had been saved in Windows-1252; it is UTF-8 again.

## 2026-11-30 — Welds sit on the metal

The owner: "All of the welds look to me like they are floating a little", then "Not from your angles, I see it at very shallow angles." Two causes: each edge stood 1.5 mm off its face, and the #55 texture is see-through over the outer ~9% of its width, so on a flat strip across the corner the visible edge of the bead stood about 2.4 to 3 mm off the plate.

- **Toes (`build_welds._toes`):** each bead edge now lies flat on its own face for a quarter of its leg toward the joint, so the ragged edge sits on the plate and only the bead's body crosses the corner. Each edge is lifted 0.8 mm (`LIFT`).
- **Fallbacks (`_clear`):** a toed strip that comes within 0.5 mm of the metal (sampled like `decal_snap`, on both splits of each quad), or folds a triangle over, is laid plain at 0.8 mm, then plain at the old 1.5 mm. 892 of 927 beads are toed, 35 plain, none at 1.5 mm.
- **Folded bead ends fixed (`_untangle_b`):** 16 quads at the X-frame arms' feet and where the arms meet the bearing housings had folded over since the welds were first built, since a leaning crease carried the member edge past its neighbour. Those rows now share one member-side point, so the quad closes to a triangle.
- **Checks:** decal snap leaves 0 broken and 0 design faults in every weld object. After the game's vertex rounding, 12 specks under 2 mm² still flip in the equipment box welds. Grazing renders at 8° from the plate show the dark gap under the old beads gone.

## 2026-11-30 — Zone 1 reviewed: no markings

Shown zone 1 from two overviews and a close-up of each of its eight markings, the owner said "I don't like any of them" and chose to remove them all, and to still sketch the zone 2+ markings (radome stencil, pod side numbers and LIFT marks, drum numbers).

- **Removed:** the data plates XF 01, XF 02 and EQ 01, both GREASE points with their nipples, CAUTION MOVING PARTS (`build_markings.build_zone1_markings`, gone, with the plate helper), and the access panels' RESTRICTED AREA and HV labels. The panels are laid whole again, with no label windows (`build_equipment.build_armour`). `rebuild_upper.py` clears the old `AzB_Mark` objects.
- **Kept:** the welds, seams, access panels, vents, bolts and the coin's hazard band. `build_markings` keeps its text helpers for zone 2.
- **Checks:** decal snap 0 left in every scene; the only design faults are the known 4 + 4 drum band, 3 drum seam and 12 box window triangles.

## 2026-11-30 — Zone 2 markings: LIFT and drum numbers

The sketch painted four proposed marks in perspective over renders (radome designation, pod side numbers, LIFT marks, drum numbers) and boxed the three signs already on the model (MAGNET on the radome, AMMUNITION on both drum lids, Sentinel's HIGH VOLTAGE on the power box). The owner picked LIFT marks and drum numbers only, and kept all three signs.

- **Built (`build_markings.build_zone2_markings`, run by `rebuild_upper.py`):** LIFT in TextAtlas (2.2 cm caps) on each pod's top between its two lifting eyes, upright for someone standing outboard (`ElL_` / `ElR_MarkLift`, ElevCenter); 1 on the +x drum's loading lid and 2 on the -x one (8.5 cm caps), under the AMMUNITION sign (`AzB_MarkDrums`, Azimuth).
- **Checks:** no other decal within 4 mm under any of the new faces; decal snap moved nothing in them. From low outboard angles the near lifting eye hides part of LIFT.

## 2026-11-30 — Radome: Sentinel's seams, crown groove now a decal

A plain-face sweep (faces a player can see with no decal on them) found the radome barest (16 m²), then the coin deck, the X frames, the box and motor and the gun pods. The owner asked for seams, panels, vents and bolts, no text, on all five, radome first. A first trial (six even gores, a belt seam, skirt nuts, two panels, dome gore seams, a hub cap) was turned down: "I dont like those, do some simple radome seams like the sentinel turret has. Also that big mesh seam around the crown can be converted to a" (the answer was cut off there; built as a seam decal). The owner kept the two panels. A second trial copied Sentinel's layout (`Prev_El_DecalDomeSeams`); the owner took all of it and kept the rear seam.

- **Shell (`build_sentinel_style_radome`):** the wall runs straight up to the dome; the 18 mm cap groove and its dark `Az_RadomeCapSeam` insert are gone. `radome_dome_rings` gives the dome's rings to the decal builder.
- **Seams (`build_decals._radome_seams`):** Sentinel's strip, Paneling #54 at 28.5 mm (it was #58 at 15 mm). A crown seam at the old groove's height, a ring round the dome top at 43 % of the radius as on Sentinel, side seams at ±90° and the rear one at 180° from the wall's foot to the crown seam, and dome seams at ±40° from the crown seam to the top ring. Each face lies inside one facet of the 48-sided shell; a seam that meets a ring ends in a point on its centre line, 1 mm above it.
- **Panels:** a square hatch (Atlas3 #30) at +60° and a vent (#24) at −120°, opposite the +128° one, split at the facet corners (`_radome_wall_panel`).
- **Checks:** no new face over another decal; decal snap fixed 8 seam faces and left 0 broken and 0 design faults. Still to dress: coin deck, X frames, box and motor, gun pods.

## 2026-12-01 — Coin deck: inner plate course, pointed radials

The deck's outer course (rings at 1.95 and 2.56 m, 12 radials, corner tabs, six vents) was dressed; inside r 1.95 the deck round the azimuth body was bare. The trial added an inner course, pointed radial ends, inner corner tabs, and Sentinel's coin hatch (Atlas3 #32) in the four bare outer plates. The owner took the first three, with the radials lined up across the courses, and left out the hatches.

- **Inner course (`_add_deck_plating`):** a seam ring at r 1.50 (`DECK_SEAM_RI`) and 12 radials from it to the 1.95 ring, on the outer radials' lines, so they cross that ring. The ring and radials stop short of anything standing on the deck: `_deck_clear_fn` drops a step under a part or within `DECK_PART_CLEAR` (34 mm: half a seam, a weld's leg, 4 mm) of one, since the welds are built after the decals.
- **Pointed radials (`_deck_radial`):** every radial, outer course included, now ends in a point on the centre line of the ring it meets, 1 mm over it; they had square ends 2 mm into the rings.
- **Inner corner tabs:** hex-bolt tabs (Atlas3 #16) in the inner plates' corners by the outer plates' rule, dropped where a tab would come within 26 mm of a part.
- **Checks:** decal snap 0 broken and 0 design faults in `Az_DecalDeckSeams` and `Az_DecalCoinAndEquip`.

## 2026-12-01 — X frames: trial, nothing taken

The pods hide the frames' upper half from outside, so the trial dressed the lower half: a framed splice plate with six bolts on each lower leg outside the posts, bolt pairs at the knee tie's ends, a bolt row along the sill, and, on one frame instead of those two, a seam round the lower window. Access panels low on the posts were dropped before the sheet, since the outriggers hide them from outside and the drums from inside. The owner took none of them. The frames keep their welds and flange bolts only.

## 2026-12-01 — Front equipment box: front vents and a plate seam

The sweep's "box and motor" came down to the box: the upper armour plate, the power box and the pods hide the motor from every side. The trial offered a plate seam round the box, vents in two front bays, an access panel in the front's centre bay and two hinged lids on the box top. The owner took the seam and the vents.

- **Vents (`build_armour`):** the side vents' Atlas3 #24 in the front's second and sixth bays, at their height (z −0.76), cut to the front bays' width with 1 cm either side of the ribs.
- **Plate seam (`EQ._box_seam`, `AzB_DecalArmSeam`, PanelingDarker #58):** 12.5 cm under the box top (`BOX_SEAM_DZ`), 9 cm under the top chamfer and 7 cm over the vents. One piece in each bay on all four faces, 1 cm off the ribs' sides where their welds run, and one round each vertical corner over the 5 mm bevel onto the side face. V1 up.
- **Checks:** decal snap 0 broken and 0 design faults in `AzB_DecalArmSeam` and `AzB_DecalArmX`; the seam and vents keep 2 mm from the rib welds, like the side vents.

## 2026-12-01 — Gun pods: mantlet ring seam, underside vents

The pods were already dressed (split X panels, dimple vents, seams, tabs, lifting eyes); the bare surfaces left were the mantlet cones and the pods' undersides. The trial offered a ring seam round each cone, four lengthwise seams on its diagonals, and two vents under each front panel. A bolt ring on the mantlet and hatches on the pods were left out, since the owner removed the retainer ring and its nuts (2026-11-28) and the pod hatch (2026-11-29). The owner took the ring seam and the vents. This finishes the plain-face sweep.

- **Mantlet ring seam (`El*_DecalMantletSeam`, PanelingDarker #58, on `AvengerMantletL/R`):** 15 cm behind the cone's front, V1 forward. Each row sits on one of the cone's 48 vertex lines at the cone's radius there, lifted 1.5 mm off both facets beside it, so every face lies on one facet. It turns with the cone.
- **Underside vents (`El*_DecalPodA3`):** two Atlas3 #24 slatted vents under each pod's front panel, 11 × 23 cm, 15 cm apart, along the pod.
- **Checks:** decal snap 0 broken and 0 design faults in both mantlet seams and both pods' decals.

## 2026-12-01 — Drum decals stop at the Y splitter's ports

The design faults left on the drums (4 + 4 band and 3 seam triangles) were where the front band and the front seam ran under the Y splitter's port on each drum's inner side: the port's sloped sides and the ammo arm's end cut through the decals' 1.5 mm layer. The 12 on the power box window are the same kind: Sentinel's cooling fins stand on the window decal, and their 45° back chamfers cut through it.

- **Drums (`_port_gap`, `_arc_keep`, `D.ring_seam(gap=...)`):** the port's footprint on the drum, 4 mm wider all round, in the drum's own frame. Band faces over it are cut on the facet chords, their U cut with them, and a seam over it runs as one open strip round the rest of the drum. Only the front band and the front seam reach the port. `_ys_port` now builds the arm and port geometry for both the Y splitter and the cut.
- **Box window:** not changed. The fins hide everything the chamfers cross, and the Sentinel it came from has the same fins on the same window. Lifting the fins 2.5 mm off the box would clear it; that is the owner's call.
- **Checks:** decal snap 0 broken in every scene; design faults 0 on the drums, 12 on the box window. `views.py` close-ups of the left drum's port from above and below show each band ending just short of the port.

## 2026-12-01 — Power box window: a recess in place of the decal

The owner asked for depth behind the fins instead of a large decal. A 4 cm trial went to 6 cm, with the fins run down across the recess's whole height.

- **Recess (`EQ._box_recess`, called from `build_power_box`):** the window's rounded rectangle (`PWR_WIN`: x ±0.46, z 0.494–0.972, 4.6 cm corners) sunk `PWR_RECESS` 6 cm into the box front. The front 20-gon became a ring of 20 quads to the window outline (five vertices a corner at the box corners' angles), 20 wall quads in the box's `PaintedMetal_VeryDark`, and a `BlackMetal` floor. The old faces keep their corner normals; the new ones shade flat. Walls and floor take the front's UV scale (0.348 per metre).
- **Fins:** the nine vertical fins' back halves run 6 cm back to the floor, and their lower halves drop 2.9 cm so they pass the window's bottom edge by as much as their tops pass its top edge (5.8 mm). The faces that lengthen keep their texture scale (`_stretch`). The top bar is unchanged.
- **Window decal:** `Prev_El_DecalBoxWindow` is no longer kitbashed, which takes its 12 design faults with it.
- **Checks:** decal snap 0 broken and 0 design faults on the power box's decals; no other scene changed. `views.py` renders from four angles show the fins standing in the recess and crossing its full height.

## 2026-12-01 — Azimuth drives: moving-parts warnings

The owner asked for moving-parts warnings on the azimuth drives' small grey boxes: the terminal box on each drive motor's outboard side.

- **Signs (`AzB_DecalAzDriveWarn`, Atlas2 #17 `D.UV_A2_CMP_17`):** CAUTION MOVING PARTS, black on yellow, centred on each terminal box's outer lid at Keen's size (112 × 79 mm), 1.5 mm proud. The lid faces radially out, so each sign faces away from the turret. Built in `build_az_drives` and turned with the rest of its drive.
- **Checks:** decal snap 0 broken and 0 design faults on the signs; no other faults in any scene. `views.py` close and wide renders of both drives show each sign upright on its lid.

## 2026-12-01 — Radome: four decals off

The owner found the radome too busy and picked from a numbered sheet of its seven shell decals.

- **Removed:** both slatted vents (#24, rear left and rear right), the DANGER STRONG MAGNETIC FIELD sign (Atlas2 #15, front left; `Az_DecalRadomeSigns` is gone with it) and the plain-face sweep's square hatch (#30, front right).
- **Kept:** the window slot (#1, front left), the hinged lid (#31, rear left) and the access panel (#33, rear right), all in `Az_DecalRadomePanels`. The seams are unchanged.
- **Checks:** decal snap 0 broken and 0 design faults in every scene. `views.py` renders from the four quarters show the three panels left.

## 2026-12-01 — Power box: Sentinel's recess comes through the kitbash

The Sentinel session put the same window recess into `GatlingTurret.blend`'s own `Prev_El_ElecBox` and `Prev_El_ElecFins` (5.2 cm deep there, so 6 cm at the Avenger's x1.15). The two rebuilds after that (warning signs, radome) recessed the copied box a second time: 12 cm, and the floor sunk again.

- **Fix (`build_power_box`):** `_box_recess` runs only on a box without `BlackMetal`, an older Sentinel copy. The Avenger now takes Sentinel's recess and fins as kitbashed: 131 faces, a 6 cm recess, fins from y 1.174 and z 0.489–1.023, the same as its own recess gave.
- **Checks:** decal snap 0 broken and 0 design faults in every scene; `views.py` renders of the power box show one 6 cm recess.

## 2026-12-01 — Shading check and triangle trim (stages 5 and 6)

Neither stage had run on this version of the model. The owner picked "both" after the audit and asked for the plinth's kitbashed body to be trimmed too, not skipped as Keen's mesh.

- **Shading:** three flat parts shaded as rounds because their 21–26° folds fell under the 30° smoothing limit: the X frames' outline folds (12 faces up to 21.5° off), the drive gearboxes' corner flats (8 faces, 6.4°) and the sight drum's front flat (3.9°). `finalize_obj(smooth_angle_deg=20.0)` on `AzB_XFrame`, `AzB_AzDriveGearbox` and `Sgt_Drum` makes those folds crisp. Every hit left is a round part at its facet step.
- **Triangles (113,336 → 92,835, decals 18,315 of them):**
  - Conduits: tubes take rings only at the bends and the ends, not every 2 cm; clamps still place on the dense samples (`_conduit`). `AzB_CondPipes` 14,120 → 3,496, `AzB_CondMotorFeed` 1,272 → 1,016.
  - Plinth body: `_merge_flat` merges the coplanar faces the surround and trench cuts split, kept apart at material and UV borders; corner normals within 2° of Keen's. 7,369 → 5,948.
  - Round parts to the skill's segment budget (`C.round_segs`): pod cylinders by radius (16–32, were all 48) and the pod motor can 48 → 32; trunnion bearings 48 → 40, sleeves 40 → 32; drive motor rings 48 → 40, its hub and cap 40 → 32; Y splitter coupling 48 → 40/32; drum hatches 48 → 32; sight chamber 48 → 40; barrel collars 20 → 16 and the breech plate outline 144 → 96 points.
  - By part: azimuth 50,094 → 36,838 solid, elevation 15,524 → 11,300, base 13,571 → 12,150, each barrel set 6,348 → 5,580.
- **Left as is:** bevel modifiers make 25,296 of the 74,520 solid triangles (fins, ribs and clamps carry many); the weld decals already follow only the creases; buried faces wait for the stage 10 cull.
- **Checks:** decal snap 0 broken and 0 design faults in every scene. `views.py` before/after renders of the conduits, a pod, the bearing and motor, and the plinth show no change; solid close-ups show the three folds crisp.

## 2026-12-01 — Bevel trim: buried and contact edges

The owner asked to trim bevels before the freeze. `builders/trim_bevels.py` runs in `rebuild_upper.py` after every solid and before the decals and welds. It keeps the bevel on every edge that shows and drops it on two kinds:

- **Buried** (2,341 edges): inside another solid of the same moving part, or inside another island of the same object (fin roots in the motor core, collars in their plates).
- **Contact** (1,189 edges): lying on another solid's surface with one face on it. The chamfer there only cut a groove, as on the gussets (2026-11-29).

- **Kept:** 7,868 bevelled edges. Short end edges keep theirs: a trial that dropped them left notches at the brace foot plates' corners.
- **Guard:** dropping edges can loosen the bevel clamp on their neighbours (the X legs' 12 mm bevel is held to about 5 mm by its short end edges, the narrow-wear pick). Each object takes the first level whose kept bevels come out within 0.3 mm of before: 53 objects drop both kinds, 2 only buried, and `AzB_XFrame`, `AzB_ArmPlates` and `AzB_DrumHatch` stay as built.
- **Triangles:** solid 74,520 → 68,172, total 92,835 → 86,499 (decals 18,327).
- **Left as is:** dropping every bevel of 3 mm or less (clamps, ribs, caps, fittings) would save about 4,500 more but changes the look.
- **Checks:** decal snap 0 broken and 0 design faults in every scene; weld beads and caps unchanged (719/92 zone 1, 208/32 pod drives). The coin rim's worst shading moved from 2.8° to 4.1° where faces next to dropped edges became 5- and 6-sided, still under its 5.6° facet step; a close-up shows no change. Before/after renders of the motor, drive, pod, frame, coin and a foot plate show the bottom bevels gone where parts sit on the deck and nothing else changed.

## 2026-12-01 — Owner review: missed bevels, sandwiched faces, weld corners

The owner found three faults on the motor saddle (the ribbed box the elevation motor hangs from) and elsewhere: bevels left on edges nobody can see, hidden faces pressed against bigger ones, and broken welds in the inside corners.

- **Bevel guard per edge:** the saddle had kept all 12 of its contact bevels (flange top under the radome plate, wall tops under the flange). Dropping them reshaped two wall-corner bevels where they end under the flange by 2–3 mm, and the guard then put the whole object back. `trim_bevels` now gives back only the dropped edges that touch a changed bevel and tries again (up to 6 rounds) before falling back a level. Saddle: 3 edges given back, 9 dropped. The X frames now trim too (104 given back) and the drum hatch (4); only `AzB_ArmPlates` stays as built. 2,461 buried and 1,199 contact edges dropped.
- **Contact-face cull:** `builders/cull_faces.py`, run by `split_subparts.py` right after the modifiers are applied. A face goes when every sample over it lies on a closed, opaque solid of the same moving part facing back (within 0.3 mm). 275 faces, 1,601 triangles: the saddle's flange top and wall tops, the X frame and brace foot plates on the deck, the radome's base on its plate, the ribs' tops and ends, end caps on housings. Custom normals kept through `open_bm` / `close_bm`.
- **Weld corners mitred:** where three beads met, each stopped at the next one's edge and a flat triangle (cap) filled the corner. The beads are bent strips (toe, body, toe), so the flat cap left slivers and caught the light. Now each bead runs on to the end plane and is cut on two mitres: the plane square to each face it shares with a neighbour, through the corner and the point where the two beads' outer edges cross. The three meet like a picture frame. `cap()` is gone; 276 mitred ends in zone 1 (92 corners) and 96 on the pod drives (32). The cut picks the strip's faces within reach of the end plane, so no extra row is added.
- **Triangles:** 86,679 in the freeze file (decals 18,575, up 248 from the cut n-gons). The split file loses another 1,601 to the cull.
- **Checks:** decal snap 0 broken and 0 design faults in every scene; 892 of 927 beads toed and 35 plain, as before. Close-up renders of the saddle, gusset and pod-drive corners show the three beads meeting on clean mitre lines. Saddle and frame renders show the flange's top bevel gone and the frames unchanged outside; the X frame's hub inside the bearing shows a crease where its buried bevels went, hidden by the elevation shaft in the bore.

## 2026-12-01 — Owner review: power box sunk into the radome plate

Owner: the vented power box looked sucked into the radome plate, with none of its rounded top edges showing. Sentinel's placement, carried over, put the box's top 12 cm above the plate's underside.

- **Box down 12.14 cm:** `build_power_box` places the set as before, then moves the whole set (box, fins, converter, decal panels) down until the box's flat top meets the plate's underside (z 0.92). Box z 0.327 to 0.92, converter z 0.028 to 0.339. Nothing of the set touches Az_Plate any more.
- **Feeds follow the box:** the deck conduit ends 6 mm into the converter's bottom and the motor feed turns into the converter's front; both read the converter's position, so they track it.
- **Side conduits:** they leave the box 10 cm up its side (under the HIGH VOLTAGE signs, which came down with it), run out past the box's front face, then take a 45° offset up to the old run at z 0.55, which reaches the bearing boss clear of the elevation shaft. Keeping the whole run low put it through the sleeve and cross trunnion, a different moving part. The rear hanger moved to y 0.94 to sit on the low run.
- **Triangles:** 87,989 in the freeze file (up 1,310, mostly the offset's four elbows on each side). The split file's contact cull takes 276 faces, 1,606 triangles.
- **Checks:** conduit overlaps back to the designed set (bearing boss, Y-split junction, box, converter, their own clamps and brackets); decal snap 0 broken and 0 design faults in every scene. Renders show the box's rounded top edges under the plate and the conduits clear of the signs.

## 2026-12-01 — Small bevels dropped

Owner, shown the 12 parts whose only bevel is 2 or 3 mm: "Drop them all".

- **What went:** the single-segment 2–3 mm chamfers on the conduit clamps and hanger brackets, ammo chute ribs, drum hatch hardware, motor caps, azimuth drive caps, Y-split seal, both pods' fittings and hardware, and the sight drum's end caps and window frame. Their edges were already marked sharp, and each keeps its weighted-normal modifier, so they shade flat with crisp corners. No bevel above 3 mm changed.
- **How:** `trim_bevels.SMALL = 0.003`. Before the buried and contact trim, `trim_bevels` removes every bevel modifier that narrow, and the worn-edge material slot only its faces used. It reports them as `small removed`.
- **Triangles:** 83,509 in the freeze file, 4,480 fewer. The split's contact cull takes 281 faces, 1,513 triangles.
- **Checks:** welds unchanged (927 beads, 372 mitred ends, 892 toed); decal snap 0 broken and 0 design faults in every scene. Rendered close-ups of a pod, the sight and the conduit clamps show clean, flat shading on the squared edges.

## 2026-12-01 — Freeze (stage 8)

Owner's go to freeze, without the rebuild check.

- **Builders retired.** `AvengerTurret.blend`, the split into 8 scenes with every modifier applied and the contact cull done, is the model's source from here. Change it with editors only; never rerun `rebuild_upper.py`, `rebuild_plinth.py` or `split_subparts.py` over it. `AvengerTurret_before_freeze.blend` (gitignored) is the last builder output, live modifiers and all.
- **Paths:** the builders and tools find their files from their own location (`common.AVENGER_DIR`, `REPO_DIR`, `FREEZE_PATH`) and decal_snap under `~/.agents/skills`, so no machine path is committed. A final rebuild and split with them: decal snap clean in every scene, contact cull 279 faces, 1,507 triangles.
- **Not quite repeatable:** that rebuild came out 6 triangles under the one before it (83,503 against 83,509 in the freeze file), with no change to any builder, so somewhere the build depends on run order. The freeze makes it moot: the committed file is the source.
- **Triangles at the freeze:** 83,503 in the freeze file, 81,996 in the split after the cull (decals 18,575).
- **Next:** stage 10 on `AvengerTurret.blend`: the buried-face cull, then `build_lods_bs_collision.py`.

## 2026-12-01 — Stage 10: buried-face cull, LODs, build stages, collision

Owner: do stage 10. Four editors on the frozen `AvengerTurret.blend`, each rerunnable; `tools/build_lods_bs_collision.py` (the v2 tool) is superseded.

- **Buried-face cull** (`tools/cull_buried.py`): a face goes when its corners, centre, fan centroids and edge midpoints, nudged 0.5 mm out along its normal, all lie inside one closed solid of the same scene. Decals, glass, highlight meshes and shared meshes are never cut; kept corners keep their normals. 4,422 triangles: base 768 (the whole slew gear, inside the race and turntable), azimuth 2,138, barrel 636 (the bore floors, behind the barrels' end faces), elevation centre 856, sight 24. Renders from 8 sides of each scene before and after: no change. The two parts left with no faces, `Base_SlewGear` and `Barrels_BoreFloors`, are deleted.
- **GunPod material slots:** `ElL_` / `ElR_GunPod` had 13 faces each on a third material slot the mesh lacked. They now use its last slot, BlackMetal, as Blender drew them.
- **LODs** (`tools/lods.py`, the Hurricane method at 30 / 90 / 220 m): LOD1 48,460, LOD2 15,811, LOD3 5,900 triangles against 72,294 in the Main meshes. Checked with changed-pixel renders from 16 views at each switch distance, at twice the game's draw size. Decimation leaves 21 to 32 tiny faces per scene with no UV area (PaintedMetal_Darker); the Main meshes have 12 such faces and 8 weld-bead faces from the builders.
- **Build stages** (`tools/build_stages.py`, run on the freeze file): BS1 20,340, BS2 17,408, BS3 18,763 triangles (head 6,040 / 5,336 / 5,148). The radome's 400-face hull had no face wide enough to frame, so BS1 and BS2 showed it solid: it is now a 16-sided loft through the shell's outer profile (skirt, wall, the seam at z 2.53, two dome bands, a crown cap), framed whole in BS1 and BS2 and above the seam in BS3. BS1's barrels are a framed six-sided cylinder. BS3 decal snap clean. Renders show every stage's outline whole and nothing floating.
- **Collision** (`tools/collision.py`, Hurricane's method): `Collision_Base` (box, the plinth cell), `Collision_Turntable` (24-sided, r 2.74), `Collision_Body` (r 2.2 to z 0.66, then in to r 1.3 at z 0.90), `Collision_Radome` (the shell's profile, widened to r 1.3 from the plate to z 2.10). The sight's line of sight set them (HANDOFF, "Line of sight from the sight"): the radome piece holds the scope's whole sweep (r 0.96 to 1.26, z 1.60 to 2.04 over −15..80°), and the body stays under every ray from it, so the pods' tops and the radome plate are left out. `check()`: no ray from the scope at −15..80°, in any direction, meets a shape that does not hold its start; the gun scopes never enter a shape; all inside the 3 × 3 × 3 box, with UVs, objects at the origin.
- **In game:** the radome piece rests on a Havok ray that starts inside a convex shape not hitting it [SOFT]. Check that the sight takes a missile at high and low pitch; if it never does, delete `Collision_Radome` and re-export.
- **Next:** export every scene, with the owner's go.

## 2026-12-02 — Owner review: build stages

Owner: the stages should show the body legs' X, and the azimuth drive motors and gun pods looked like ugly blobs. The blobs were convex hulls of several parts at once, with corners within 10 cm merged.

- **Own meshes:** the parts' bevels are modifiers in the freeze file, so each base mesh is the part's crisp shape at a few hundred triangles. `build_stages.real()` copies it, optionally only some of its pieces.
  - The two X-frame legs with their feet and top caps stand in every stage, where a strip-framed box on four corner posts and two side beams stood before.
  - The azimuth drives: gearbox and motor can from BS2, fins, cowl and caps in BS3.
  - The gun pods and mantlets from BS2, the pods' armour and fittings in BS3. BS1's pod frames are the pod's own hull, with nothing merged, as a strip frame.
  - From BS2, every other mechanism too (drums and saddles, power box, Y-split, arm box and plates, side braces, collars and feed plates, the sight drum and bearing). Hulls stay only for the elevation motor's finned frame (2,288 triangles of its own), the rotors, muzzle blocks, clamps and flash hiders.
- **Triangles:** BS1 20,908, BS2 23,098, BS3 30,865 (head 6,608 / 11,026 / 17,250). BS3 decal snap clean.
- **Checks:** close renders of each stage beside the finished model from the same views: BS3 reads as the finished turret, the legs' X shows in every stage where the pods do not cover it (as on the model), and nothing floats.

## 2026-12-02 — Export (owner: "Yes, export")

- **Export:** SEUT's export of each of the 7 scenes from a background Blender (se-dev-seut bpy-recipes.md, "From a background Blender"), `export_sbc_type = 'none'`, loose files deleted, into `Content\Models\GVK_AvengerTurret`. The collision collection was shown for the export and hidden again. Every scene ended with I007, no error or warning: 31 `.mwm` (main with LOD1..3, BS1..3 and collision; Azimuth, ElevCenter, MantletL, MantletR, Sight and Barrel with LOD1..3).
- **Removed:** the 16 `ShroudAz*` and `Elev[LR]` models of the old scenes; nothing in Data or CoreParts names them.
- **Dummies in the `.mwm`** (`mwm_dummies.py`), as HANDOFF lists them: the main model holds the 5 conveyor and 4 terminal detectors with their `highlight` sections and `subpart_AvengerAzimuth`; Azimuth holds `subpart_AvengerElevCenter` (z 1.55) and `subpart_AvengerSight` (y 0.90, z 2.94); ElevCenter holds both mantlet subparts (x ±1.75, y 0.46, z 0.06), `muzzle_center` and `scope_center`; each mantlet holds its `subpart_Barrels_*` (file `GVK_AvengerTurret_Barrel`), muzzle and scope; Sight holds `muzzle_sight` and `scope_sight` (0.36 m forward). Every dummy faces the scene's +Y. The main model carries its 9 port and keypad sections; the LODs, one merged mesh each, carry none.
- **SBC:** unchanged; both Avenger entries already name `Models\GVK_AvengerTurret\GVK_AvengerTurret.mwm` and `_BS1..3`.

## 2026-12-02 — Icon (owner: "Yes, render icon", then "why is it blue?")

- **Render:** se-dev-seut's `icon_render_bg.py` in a background Blender, `--subparts --fit 0.85`, 256 × 256, SEUT's saved camera (20° up, 45° around), fill 0.84. Written to `Content\Textures\GUI\Icons\GVK_AvengerTurret.png`, which the SBC already names.
- **Full colour:** the first render came out blue, because the main scene's `renderColorOverlay` was off and SEUT's icon rig then applies its blue filter, the look of Keen's icons before Warfare III. The owner asked why it was blue; the Hurricane and Heavy Turret Mount icons are full colour (owner's pick for the Hurricane, 2026-11-10). `renderColorOverlay` is now on and saved in `AvengerTurret.blend`, and the icon is the full-colour render, SEUT's rig otherwise as built, as the Hurricane's.
- **Weapon Studio:** the four Avenger icons in `studio/icons` (`GVK_AvengerGatlingTurret*`, `L__Gatling_Avenger_Turret*`) are the same render at 128 × 128. All Studio test suites pass.

## 2026-12-02 — Export fix: zero normals (owner: Icon Studio drew the plinth frame black, "why would those parts look any different than the heavy turret mount or the structural platforms it was kitbashed from?")

- **Fault:** SE Icon Studio drew the plinth frame near black, while the Heavy Turret Mount's frame, kitbashed from the same parts, is light in its Icon Studio icon. In the exported main model about half the outer frame's vertex normals pointed into the block (`Base_PlinthBody`: 3,211 vertices opposite to the .blend's normals, 1,592 at other angles, 3,478 agreeing). In the .blend every corner normal was right, and a round trip through Blender's FBX exporter with SEUT's settings kept them all.
- **Cause:** MwmBuilder loads the FBX with Assimp's `FindInvalidData` step [HARD, decompiled `MyModelBuilder.cs`]. One zero-length normal in a material's mesh makes Assimp drop that mesh's normals and rebuild them from the faces. `Base_PlinthBody` had 64 near-zero-area faces in `PaintedMetal_Darker` and a 19-sided face with six zero-length edges whose corners had no normal. Other meshes had them too (azimuth drive cowl, weld beads, LODs, BS3).
- **Fix:** `tools/drop_degenerate.py` deletes faces under 1e-8 m² and merges the ends of edges under 1 µm in every mesh of the file, keeping every other corner's normal, then saves. Run it before every export. Afterwards no mesh has a zero normal, and the re-export's `Base_PlinthBody` agrees with the .blend on 10,832 vertices (16 opposite, 15 other). All 31 models re-exported and deployed.

## 2026-12-02 — Icon from SE Icon Studio (owner: "that icon looks aweful, do better", then "Run Icon Studio myself")

- **Render:** the owner rendered the icon in Keen's SE Icon Studio from the deployed mod, after the export fix above (the first Icon Studio render showed the frame black). Its camera and lighting, 128 × 128 BC7 DDS, as Keen's Warfare III icons. Every subpart came out in place (barrels, mantlets, sight), though the skill warns Icon Studio can turn extra subparts wrong.
- **Installed:** `Content\Textures\GUI\Icons\Cubes\GVK_AvengerTurret.dds`, named in the `<Icon>` of both `GVK_AvengerGatlingTurret` and `_NPC`; the Blender PNG (`Textures\GUI\Icons\GVK_AvengerTurret.png`) is gone. The four Studio icons are the same image as PNG. All Studio test suites pass.

## 2026-12-02 — Stage 10 finished: z-fight scan, flush joints, checklist (owner: z-fighting on cylinder ends in game, "why did you suggest exporting when you haven't finished the required steps?", then "yes finish them")

The 12-01 stage 10 ran only the buried-face cull's inside test. This pass ran the rest of se-dev-seut's "Buried faces" recipe (flush joints, whole-model z-fight scan) and the open pre-export checklist items.

- **Cylinder ends in the owner's screenshot:** the drum hatch hinges (`AzB_DrumHatchHardware`). Each knuckle's 16-sided end cap lay 1 mm from the leaf's end face, facing the same way. The 8 leaf ends now stand 2.5 mm past the knuckles.
- **Scan (`tools/zfight_scan.py`, a checker):** every Main mesh of every scene, assembled at rest, on the game's rounded positions (`--packed`). Each face is probed at its triangles' centres and 15% in from their corners. A probe counts only where it lies straight over the other face, with normals within 3.6°; decal over decal is skipped, since decals write no depth. It reports two kinds: "same" within 0.3 mm, and "flush" within 1.5 mm with decals left out.
- **Fixer (`tools/fix_zfight.py`, an editor):** deletes a face that a twin face covers completely as built. Otherwise it moves the smaller face, with its island's faces in that plane, to 1.5 mm plus one grid step plus 0.5 mm clear, on the side it was already on. Fixed:
  - the hinge leaves;
  - the conduit clamps standing 2.2 mm proud of their brackets;
  - a motor frame plate 3 mm proud of the frame it lay level with;
  - eight small quads on the plinth underside sunk 4.9 mm. They were level with the bottom face, and standing out would have left the bounding box.
  - An earlier pass this day had deleted 6 doubled `SpL_CarrierSteel` faces and the chute mouth's 4 side faces, and moved faces of the pod armour and the sight camera's back 2 mm.
- **Regression found and undone:** that earlier pass also deleted the 24 pointed T-join tips of the plinth's Atlas4 deck lines (8 on the trench ring, 16 underneath) as "doubled" faces on their cross seams. The mesh was restored from the checkpoint; the scan now skips decal pairs.
- **Arm struts:** moving the struts' side faces 3.95 mm out cut 14 weld triangles, which the decal snap reported as design faults. That move is undone. The real overlap was each strut's toe dipping 6 mm into the arm box below: the toes now sit on the box top (`AzB_ArmPlates`, 5 vertices).
- **Checklist:**
  - 4a (detectors) stands from 11-30.
  - 4b: the 5 conveyor points sit in their ports' cells, 1.1 m toward the neighbour.
  - 7: `tools/seam_ends.py` (new) lists square ends on decal strips. With the tips back, close renders of two ends per object show the rest end against parts or edges as built (arm box ribs, drum port, deck parts, radome foot, pod inner edges, the plinth's corner posts), or are the Atlas3 slots' rounded ends.
  - The decal snap ran last (`tools/snap_decals.py`, new): 0 broken, 0 left, 0 design faults in all 7 scenes.
- **LODs** rebuilt from the fixed meshes (`tools/lods.py`): 48,304 / 15,741 / 5,875 triangles. `drop_degenerate.py` found nothing.
- **Export:** all 7 scenes, I007, 31 `.mwm`, deployed. Checks:
  - the main model's 9 highlight sections are in place, and no LOD section has a `.001` suffix;
  - `Base_PlinthBody`'s exported normals agree with the .blend on 10,830 vertices (16 opposite, 17 other, as after the zero-normal fix);
  - the muzzle and subpart dummies are as before.
- Checkpoints: `AvengerTurret_before_zfight.blend`, `_before_zfight2`, `_before_lods2` (session scratchpad).

## 2026-12-02 — Pod strip hole and sight pitch (owner: screenshot, "I can see inside the gun pod", and "the little sight cylinder in the radome camera doesn't rotate up and down")

- **Pod hole:** each pod's front bevel strip (`ElL_GunPod`/`ElR_GunPod`, a 3.5 x 51 cm face with 12 corners, 8 of them in a line along one edge) reached the `.mwm` as one real triangle and a fan of zero-area ones, so half the strip was missing: a wedge of sky beside the mantlet, widest at the top. Found by reading the exported `.mwm` back against the .blend (scratchpad `mwm_vs_all.py`); the .blend itself always looked right. The cull is not involved: the strip and what lies behind it are the same at the 12-01 freeze.
- **Fix:** `tools/triangulate.py` (new, in the run order before `drop_degenerate.py`) splits every exported, non-collision face into triangles in Blender, keeping every corner's normal, UVs and material: 126,591 faces to 212,071, normals unchanged against the checkpoint. `drop_degenerate.py` then removed 12 zero-area faces (`Base_PlinthBody`, `BS3`).
- **Export:** all 7 scenes, 31 `.mwm`, deployed (`dotnet build -c Release`). Read back: no face of any Main model is missing. The LODs, which lost faces before (a 16 m² face on the base's LOD2), now differ from the .blend only where a bent face was split along its other diagonal, all within 5 cm, on the base's LOD1..3 (30/90/220 m).
- **Sight pitch:** no WeaponCore weapon named `AvengerSight`, so nothing turned it. CoreParts now follow the 11-29 plan: `GVK_AvengerGatlingTurret_Aim` pitches `AvengerSight` from `muzzle_sight`/`scope_sight`, and the new hidden `GVK_AvengerGatlingTurret_PodDrive` (elevation only, `TrackTargets` off) pitches the pods. Build 0 errors; studio tests pass.
- **Background exports:** an SEUT error popup crashes a background Blender (`popup_menu_end`); the export script now prints SEUT reports instead. Run each export in a fresh Blender.
- Checkpoint: `AvengerTurret_before_tri.blend` (session scratchpad).

## 2026-12-02 — Sight scope above the radome (owner: "adjust the sight detection to be further away from the collision mesh")

- **Why:** WC casts missile acquisition and LOS rays from `scope_sight`'s current position to the target, and drops the target if the ray hits the turret's own grid (`AiTargeting.cs`). At 0.36 m ahead of the sight the scope sat inside `Collision_Radome`. Moved 1.5 m ahead (the owner's first pick), it cleared every shape, but rays to targets beside and behind crossed `Collision_Radome` and `Collision_Body`: 6.8% of directions over −15..80°.
- **Change (owner's pick):** `scope_sight` moved from the Sight scene to the Azimuth scene, parent `Az_Coin`, on the turn axis at block z 3.4 (Azimuth scene z 4.65), forward like the sight at rest. 0.25 m above the collision; no ray at any azimuth crosses a shape; inside the block's box. `tools/collision.py` checks the fixed point.
- **Export:** Azimuth and Sight scenes only, deployed by copy. Their LODs came out identical but for a 16-byte ID MwmBuilder writes each export, so they were put back.
- **Weld beads on the Azimuth (found by the new pre-export gate):** `AzB_WeldsBox` on Main and its copy on LOD1 had 7 bead triangles the game's rounding would break, since `triangulate.py` ran after a snap that covered Main only. `tools/snap_decals.py` now snaps Main, LODs and build stages; it moved 11 vertices by at most 1 mm, and the gate passed. Azimuth re-exported through the gated script (Main and LOD1 changed; LOD2 and LOD3 put back); readback 0 faces missing on every scene. `tools/triangulate.py` had also split the collision meshes (the parent `SEUT (...)` collection holds them); it now takes Main, LOD and build-stage collections only. Checkpoint: `AvengerTurret_before_snap2.blend` (session scratchpad).

## 2026-12-02 — Export mesh built at export; the .blend keeps its faces (owner: "Skill and Avenger", fixer "report only")

The owner asked whether the pipeline is what a professional hard-surface artist would do. Two differences: a pro keeps the working file editable and builds the export mesh at export time, and fixes z-fighting in the model rather than with a bulk mover.
- **.blend restored** from the checkpoint taken just before the triangle split (`AvengerTurret_before_tri.blend`, 20:57). Compared with the triangulated file: the same objects and meshes, and no vertex moved except the 11 weld-bead vertices on `AzB_WeldsBox` and its LOD1 copy (snapped at export now) and 6 merged on `Body` and `BS3` (dropped at export now). The scope move was replayed (`scope_sight` on the Azimuth, block z 3.4; `collision.py` check: no ray crosses a shape, 0.25 m clear). The collision shapes are back to plain hull faces.
- **Export:** se-dev-seut `scripts/export_scenes.py -- --sbc none`, all 7 scenes. In memory: 157 meshes, faces 126,363 to 211,495; 2 meshes' degenerate faces dropped; decals snapped (7 on the Azimuth's Main and LOD1). 27 of 31 files matched the shipped ones but for MwmBuilder's 16-byte block and were put back. The base and its three build stages hold the same visible mesh (positions and triangles identical); only their collision data differs, the same hulls built from plain faces. Readback: every Main model complete; the base's LODs show 195 faces about 1 cm off at their centres with every corner in place, the same 195 as before (the export joined some bent LOD faces along the other diagonal even from triangles; cause not found).
- **Tools:** `tools/triangulate.py`, `tools/drop_degenerate.py` and `tools/snap_decals.py` removed, replaced by the export script. `tools/fix_zfight.py` deletes only exact duplicates and lists every other find as FIX BY HAND; on the restored file it finds nothing (the sliver on the plinth's underside came from the split).
- Checkpoint of the triangulated file: `AvengerTurret_triangulated.blend` (session scratchpad).

## 2026-12-02 — Sight scope back on the sight, in front of the lens (owner: "why can't it just be a little further in front? ... no other gun I've ever seen does what you did")

- **Why it moved:** the axis spot above the radome chased clear rays toward the sides and back, so the sight could pick up a missile behind it before turning. WC takes grid targets without the scope ray and casts it only once aimed, and every turret lives with that shadow for missiles, so the requirement was wrong [HARD, `AiTargeting.cs` grid acquisition from `MyPivotPos`; `WeaponTracking.cs` casts the LOS ray only when aligned or locked]. The scope never touches aim or lead (`MyPivotPos`, `BarrelOrigin`).
- **Where:** `scope_sight` on `Sgt_Drum` in the Sight scene, at `(0, 1.22, 0)`, same rotation as `muzzle_sight` (0.95 m past it). The sight sits inside `Collision_Radome` under its overhang, so a short arm swings into the radome as the sight pitches up: 0.09 m past the lens always inside, 0.23 m from 39°, 0.33 m from 53°, 0.48 m from 67°, 0.89 m and more never (5 cm margin).
- **Check** (`tools/collision.py`, now sweeping the scope with the sight's pitch at every azimuth): never inside a piece, at least 0.12 m clear, forward rays clear, inside the block's box; at level pitch 11.7% of directions (behind and beside the head) are shadowed for missile pickup.
- **Export:** `export_scenes.py -- GVK_AvengerTurret_Azimuth GVK_AvengerTurret_Sight --sbc none`; no missing faces; the Sight model holds `scope_sight` at −1.22 along its forward, the Azimuth no longer has it. Deployed.
- Checkpoint: `AvengerTurret_before_scope_front.blend` (session scratchpad).

## 2026-12-02 — Pods aim from the firing barrels' height (owner: "Is there anything we can do about the 8cm low offset?")

- **Aim chain** [HARD, WC source]: the sight picks the target; the pod drive and both guns copy it (`SessionUpdate.cs`, non-`TrackTargets` weapons follow `PrimaryWeapon`) and each aims from its own pivot with its own lead (`WeaponTracking.cs`, `targetPos - MyPivotPos`). The sight and pod drive fire `NATO_25x184mm_CenterAim`, a copy of the guns' round with the same speed and drop, so the leads match. The mantlets converge on the target down to about 8 m (±12° toe-in, pivots at x ±1.75). The guns fire within 10° of the target (owner: keep 10°).
- **The offset:** WC's pivot is the elevation part's origin moved along the barrel's up to the muzzle part's box centre (`WeaponController.UpdatePivotPos`). For the pod drive that is ElevCenter's box centre, y −0.0185 from the trunnion; the firing bottom barrel is at y −0.095 (mantlet +0.06, `muzzle_missile_1/2` −0.155). The pods pitched so a line 7.65 cm above the firing barrels ran through the target, so rounds landed 7.65 cm low at every range.
- **Fix:** `GVK_AvengerGatlingTurret_PodDrive` `HardWare.Offset = Vector(0, -0.0765, 0)`; WC adds it to the pivot along the elevation part's up (`Vector3D.Rotate`, y → the `Up` row). Built and deployed.

## 2026-12-02 — Pod drive no longer drops the sight's target (owner: worse than the old model at hitting straight-fire Griffins at about 2 km)

- **What changed since the old model** (4179b8a, `GVK_AvengerTest`): only the aim hardware. Ammo, range, spread, rate of fire and targeting are the same. Then each gun was a full turret (yaw ±180° at 0.008 rad/tick, its own pitch); now the sight leads, the pod drive pitches both pods, and the guns toe in ±12° at 0.0015 rad/tick.
- **Fault** [HARD, WC source]: followers (`TurretAttached`, not `TrackTargets`) hold the sight's own `Target` object (`WeaponFields.cs`), and `SessionUpdate.AimAi` resets it when any weapon's `TrackingTarget` fails. `InitTracking` gives an elevation-only weapon an azimuth window of ±`AimingTolerance` (2°); `WeaponLookAt` steps its never-applied azimuth by `RotateRate` (0.03) toward the target, so two ticks into any swing of more than about 4° it hit that window, failed tracking and dropped the sight's target. With missiles near, the sight re-picks every tick (`seekProjectile`), possibly another Griffin, so the turret jerked and hopped targets on every swing and the guns stopped at each drop.
- **Fix:** pod drive `RotateRate` 0 (every WC use of the rate is safe at 0: `SessionControls` off-delay gives 0/0 → no delay; return-home and the azimuth-part setup skip elevation-only), and its own `OtherDef` with `DisableLosCheck` true: at rate 0 it reads as locked mid-swing, which would cast its LOS ray from `scope_center` toward targets beside or behind, through the body's collision. Built and deployed.
- **Left as is:** the guns' toe-in stays at 0.0015 rad/tick, slow so a swing can't push one into its ±12° stop (the same shared-target drop); after a 180° swing a gun can sit up to 8.5° off for about 1.6 s.

## 2026-12-02 — Gun toe-in stop ±20° (owner: "Increase the stop from 12 degrees to 20 at least for now")

- The turret's traverse and the pods' pitch already match the Sentinel (0.03 rad/tick). Only the guns' own sideways turn was slower than the old model's (0.0015 against 0.008 rad/tick).
- **Swing sim** (`tools/toe_swing.py`, plain Python: turret and pods step 0.03 rad/tick onto a far target, the gun steps its toe-in in the pitched pod frame; start pitch −15..80, bearing ±180°, target elevation −15..80): worst toe-in and worst time still off target after the turret arrives: 0.0015 → 8.5°, 1.47 s; 0.0025 → 13.8°, 1.40 s; 0.003 → 16.3°, 1.38 s; 0.0035 → 18.6°, 1.32 s; 0.008 → 37.6°, 0.98 s. The first and last match the 11-28 sim.
- **Set:** `_L`/`_R` `MinAzimuth`/`MaxAzimuth` ±20, `RotateRate` 0.003 (about 10°/s, 3.7° clear of the stop). Close-range convergence follows twice as fast; the time off target after a long swing barely changes, since a faster gun also drifts further. Past 15° the barrels pass through the radome at high pitch (11-28 clearance sweep). Built and deployed.

## 2026-12-02 — Readback axes fixed (found while rebuilding the Sentinel's LODs)

- se-dev-seut `mwm_vs_blend.py` read every model in subpart axes; SEUT exports main scenes a half turn apart (`mwm_dummies.py`, `TO_BLENDER`). Read in their own axes, the base's LODs are complete: the 195 faces "about 1 cm off" (2026-12-02 export) were the mirrored base read against itself.
- The same read flags one base face: a 5.85 m × 1.3 cm sliver on the plinth's top chamfer (`Base_PlinthBody` face 3410, x −3.75). The `.mwm` holds a triangle with its corners 0.43 mm away, so it is no hole; why the readback misses it was not found.

## 2026-12-14 — Upper armour plate upright (owner: "straighten up that angled front armor plate", then "pull the armore plate back just a little further? then build it"; hub GVK-Settings#868)

The plate leaned 16° forward, its foot on the middle of the box top and its top under the radome plate's front edge. It now stands upright, its back face at y 1.05 (Azimuth scene; builder y −1.05): the top 19 cm further back, the foot 20.5 cm further forward. The preview (`docs/design/AvengerTurret/front-armour-plate-now-after.png`) stood it 5 cm further forward; the owner asked for it a little further back.

- **Editor, not a rebuild:** the builders are retired and the freeze file is not on this PC, so a script moved the vertices in `AvengerTurret.blend` and turned their custom normals with them. `build_equipment.armour_layout` still describes the leaning plate.
- **Square face kept** (owner rule, 2026-11-29): the upright plate is shorter, so it and the box are 3.9 cm narrower (1.317 → 1.278 m). Wings, X decal, ribs, vents, seam and bolts follow; the wings keep their sweep and reach.
- **Mounts:** the foot rail keeps the 1.5 cm ledge behind the plate that the back weld stands on, and ends 9 cm short of the box's front chamfer. The top flange sits 5 mm behind the plate's front face (flush faces would z-fight); the gussets still run to y 0.84 under the radome plate (21 cm deep). Weld beads keep their height and their 1.5 mm lift off the faces; `drop_degenerate.py --apply` merged 4 zero-length edges at the gussets' back tips.
- **Build stages:** BS2's box and BS3's plate, rail, flange, gussets, box and ribs moved the same way. LODs of the Azimuth scene only rebuilt (`tools/lods.py`; rerunning it for every scene changes the barrel's LOD1, which this change does not touch).
- **Checks:** shading per scene, the same 8 older findings; decal snap 0 broken, 0 left, 0 design faults on the welds; no new overlap in the Azimuth scene; z-fight scan, only the rail's old contact with the box top; export of every scene I007, Azimuth, its LOD1–3, BS2 and BS3 changed (the rest the same). Before and after: `docs/design/AvengerTurret/front-armour-plate-built-now-after.png`.

## 2026-12-14 — Gun pods, pod armour, front plate and wings take paint (owner picked the right-hand option of `docs/design/AvengerTurret/paintable-pods-and-plate-options.png`: "keep the X on the plate dark"; hub GVK-Settings#868)

Before, only the radome shell and the plinth's outer plates took paint. Now the gun pods (`ElL/ElR_GunPod`, their `BlackMetal` slot unchanged), the pod armour (`ElL/ElR_PodArmour`), the front armour plate (`AzB_ArmPlates`) and its wings (`AzB_ArmWings`) take paint too. The X on the plate (`AzB_DecalArmX`, `Atlas3_Darker`) stays dark.

- **Material only:** a script moved those slots from `PaintedMetal_Darker` (pods, pod armour) and `PaintedMetal_VeryDark` (plate, wings) to `PaintedMetal_Colorable`. No vertex or UV changed.
- **LODs:** only the Azimuth and ElevCenter scenes rebuilt (`tools/lods.py`); triangle counts are the same as before.
- **Checks:** shading per scene, the same 8 findings as before this change; decal snap the same as the plate build; export of every scene I007. Azimuth and ElevCenter and their LOD1–3 changed, materials only (positions and dummies the same); the rest the same. Build stages use the Construction material and did not change. Before and after: `docs/design/AvengerTurret/paintable-pods-plate-built-now-after.png`.

## 2026-12-14 — The 8 shading findings fixed (owner: "explain, stop using was already there on an old model, that doesn't mean it was made right"; hub GVK-Settings#868)

Until now every export let these 8 through as a baseline. Each fix only corrects shading: no shape, UV or material changed, except the weld slivers. `tools/fix_shading_findings.py` rewrites only the normals it names; every other corner moved under 0.05°. Close-ups, where/now/after: `docs/design/AvengerTurret/shading-findings-now-after.png`.

- **Plinth (`Base_PlinthBody`, 128 faces):** the 2.7 cm lip round the turntable well (64 faces) and the 45° chamfer round each side's door opening (16 a side) were flat-shaded, so they showed facets. Now smooth inside each strip and sharp at its border. The lip faces the turntable under its rim, and the door frame covers most of the chamfer.
- **Equipment box fin frame (`AzB_Pwr_El_ElecBox`, 20) and status lamp bezel (`AzB_Pwr_El_StatusLamp`, 40):** rounded corners were flat-shaded; now round, as on the Sentinel's lamp.
- **Weld frame (`AzB_WeldsFrame`):** 8 sliver triangles (1 × 4 mm) whose UVs collapsed to a line, so the game could draw a speck where it works out the bump map. Their short edges were merged (beads move under 1 mm; faces 1332 → 1324).
- **Radome sight recess (`Az_RadomeShell`, 2 faces):** a 1 cm groove in the back wall, behind the sight. The wide panels beside it bent its edge faces 12.6°; its edges with the panels are now sharp, and the groove shades evenly inside.
- **Flash hiders, IR window, lens (`Barrels_FlashHiders`, `Sgt_El_CameraIR`, `Sgt_El_CameraLens`):** weighted normals stored. The flash hiders don't change (0°), the IR window up to 6.3° and the lens up to 3.1°.
- **Checks:** shading per scene 0 faults (was 8); Azimuth LODs rebuilt for the welds; export of every scene I007. Normals against the shipped models: the base, Azimuth with its LOD1–3, and Sight changed and were shipped. Barrel, ElevCenter, the mantlets, the Sight LODs and the base LODs didn't change.
