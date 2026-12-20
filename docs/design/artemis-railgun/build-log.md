# Artemis Railgun Build Log

## 2026-12-04 — Stage 1: Design Doc Locked
- Verified existing `ARYXRailgun` / `ARYXRailgun_NPC` contract (`1x1x5` large grid `ConveyorSorter`, fixed WeaponCore weapon, `muzzle_projectile_1`, `ARYX_Railgun*.mwm` unshared).
- Measured `ref_concept_sheet.png` (Top `L/W = 4.21`, Side `L/H = 6.06`) and reviewed `ref_dok_marked.jpg` markup.
- Owner locked:
  - Cell 3 (`Y = +2.50 m`) bottom conveyor port (vanilla standard port with slimmed interior) + bottom mount only.
  - 120° inverted-Y 3-blade barrel (`12, 4, 8` o'clock) with open air gaps.
  - Barrel inner rail strips as block-status `Emissive` (White/Red/Black).
  - Symmetric curved-front receiver cowls (no conical radome, no far-cheek lump), small shoulder sensor boxes kept, side terminal keypad added.
- Next: Stage 2 Silhouette Blockout (`builders/common.py`, `builders/build_blockout.py`), `ortho_measure.py` sheet & check, critic pass, Gate 2 renders.

## 2026-12-04 — Stage 2: Silhouette Blockout (v6, Gate 2 Review)
- Updated barrel emissives from status `Emissive` to WeaponCore animated blue `Emissive3` per owner override.
- Iterated v1 -> v6 with `ortho_measure.py` + fresh-context Critic review (v5 scored 7.5/10 with 7 findings):
  - Changed white receiver front to a true circular arc (`R = 1.21 m` centered on `X = 0, Y = +1.98 m`) per owner request; added angled rear cowl V-sweep (`Y = 3.16 -> 2.52`), recessed top semicircular pockets, and recessed lower-front circular cheek bosses.
  - Steepened 3-blade inverted-Y to `0° / 140° / 220°` (`1.13×` lower radial reach) so Side lower profile & Top width both match; tightened central bore slot and raised `Emissive3` rail height.
  - Narrowed rear ribbed breech cap (`~19 cm` daylight to prongs), made dorsal paintable core + dark ribbed mid-yoke distinct, recessed the 6 prong capacitor drums flush in framed top bays, and raised prongs + collared rear end flange to match Side profile.
- Renders: `renders/blockout6_eevee.png`, `renders/blockout6_closeup.png`, `renders/blockout6_wire.png`.
- Waiting for owner Gate 2 sign-off before Stage 3 (kitbash slimmed bottom conveyor port + side keypad) and Stage 4 (detailing).

## 2026-12-04 — Stage 2: Silhouette Blockout (v7 -> v8)
- v7: Shortened rear prongs & circular receiver to un-stretched art ratio centered naturally on Cell 3 (`Y = +2.50 m`).
- v8 (owner feedback):
  - Widened central opening between white cowls to `|X| = 0.54 m` (`1.08 m` wide) for ~10 cm clear air space beside lower blades.
  - Removed rear blade shoulder step; blades now taper linearly & slightly thinner (`r_out 0.58 -> 0.36 m`, `wi 5.6 -> 4.0 cm`) all the way to the front of Cell 0 (`Y = -6.20 m`, 5 cm inside `-6.25 m` block face).
  - Added exact `1x1x5` cell-grid scale overlay (`renders/blockout8_cells.png`).
- v9 -> v10 (owner breech markup):
  - Rebuilt entire breech assembly as 100% coaxial cylinders: 6-rib corrugated dark rear cap, smooth 32-seg paintable cylindrical drum (`R = 0.43 m`) with twin circular port dimples, smooth dark mid-drum -> 5-ribbed stepped collar -> smooth dark cylindrical throat, and 12-sided perforated paintable breech coupler with circular dark vent holes + central dark injector rod.
  - Replaced the 4 boxy shoulder blocks with 2 sleek cylindrical shoulder optic pods cradled neatly on the white cowl deck (`renders/blockout10_closeup.png`, `renders/blockout10_cells.png`).
- v11 (owner red-circle drum body markup):
  - Rebuilt the white main receiver body as a full continuous round barrel drum (`R = 1.22 m` centered dead-on Cell 3 `Y = +2.50 m`), split cleanly down the middle by the `1.08 m` breech channel, with the twin dark rear capacitor prongs extruding directly out of its curved rear (`renders/blockout11_cells.png`, `renders/blockout11_closeup.png`).
- v12 (owner top-chamfer feedback):
  - Added a bold 8 cm 45° chamfer crown around the entire top rim of the round white barrel body (`h = 1.72..1.80 m`, `R = 1.22 -> 1.14 m`).
  - Lowered the twin rear capacitor boxes (`h_top = 1.67 m`, 5 cm below the chamfer line) and tucked their outer edge to `|X| = 1.10 m` so they extrude cleanly from the vertical cylinder wall (`renders/blockout12_cells.png`, `renders/blockout12_closeup.png`).

## 2026-12-04 — Stage 3 (Kitbash) & Stage 4 (Mesh Refinement)
- Owner signed off Gate 2; transitioned from `build_blockout.py` to 5 modular per-part builders (`build_kitbash.py`, `build_pedestal.py`, `build_receiver.py`, `build_breech_and_prongs.py`, `build_barrel.py`, orchestrated by `build_all.py`).
- **Stage 3 Kitbash:** Reused clean pre-remapped vanilla `Pl_Port_D` (`ConveyorPort_Bottom_section_1`, 36 interior vertices slimmed to `h <= 0.23 m` inside Cell 3 pedestal, wired to `detector_conveyor_1`) and vanilla `Pl_Keypad_R` + `Pl_KeypadFrame_R` (`TerminalKeypad_R_section_1`, seated on right drum flank inside `-1.236 m`, wired to `detector_terminal_1`) from `HurricanePlatform.blend`.
- **Stage 4 Detail (35 objects, 30,058 evaluated tris):**
  - Pedestal: chamfered octagonal port surround, 12 bolted perimeter clamp lugs, twin truss gusset webs, armored hydraulic conduits.
  - Round white drum: 8 cm top chamfer + 5 cm bottom chamfer, dark inner trough liner, rear box mounting collars, louvered top pockets, bolted recessed trunnion hubs, banded cylindrical shoulder optics with recessed lenses & `Emissive` status pills.
  - Coaxial breech & rear capacitor boxes: metallic drum clamp bands, breech-to-prong power conduits, 3-lug bolted blade root clamp, metallic vent collars & stepped injector rod, stepped capacitor drums with central metallic busbars, framed outer cooling louvers, rear grab handles, ribbed underside accumulator drum.
  - 3-blade barrel: sculpted 8-point blade profile, two-tone flank inlays, 5 accelerator coil clamp brackets per blade, recessed dark channel lips framing `Emissive3` rails, metallic bayonet muzzle crowns.
- Renders: `renders/detail1_eevee.png`, `renders/detail2_closeups.png`, `renders/detail1_barrel_rear.png`.

## 2026-12-06 — Stage 8: Shape Freeze (`ArtemisRailgun_before_freeze.blend`)
- Completed Rounds 18–50 iterative hard-surface detailing, kitbash integration, decals, and owner + AAA Art Director Critic reviews:
  - Bore, breech, blades, and capacitor boxes raised `+4.5 cm` to exact vertical/horizontal cell center (`h_bore = 1.250 m`, `Z = 0.000 m`).
  - Full-width circular painted drum (`R = 1.246 m`) tangent to enlarged `PaintedMetal_VeryDark` capacitor boxes (`Y = 2.50..6.246 m`) with continuous cylindrical UVs (zero front-drum texture seam).
  - DoK green-markup capacitor box flank layout: solid `10.05°` angled armored cheek fairing (recessed 10-louver rear exhaust), Zone 1 vertical 2-port (`Atlas3_Darker #4`) + bottom sub-box column, Zone 2 single unbroken 4-bolt panel (recessed vanilla `Terminal` keypad deboss + `detector_terminal_1` on right, `OB40-E` on left), and Zone 3 connected 6-slot horizontal seam-row vent bay mirrored onto inner canyon walls.
  - Coaxial breech with 6 equal-width `52 mm` turned valleys inlaid with full-width `48 mm` `Atlas4_Darker #5` perforated bare-metal bands, BVH-snapped dorsal/ventral wrap-around clamshell seams, concentric 48-seg rounded breech bracket base plate & canyon floor, `2×` `Chrome` pivot bar, `1.5×` perforated sabot muzzle, `1:1` world-scaled `Emissive3` launch ring, and `1.58 m` deep `BlackMetal` + non-DLC matte `BlackMattePlastic` hollow bore.
  - Balanced larger 3-blade barrel (`0° / 120° / 240°`) ending in a vertical dark-armor step (`Y = -6.04`) and projecting planar `Chrome` inner rail noses (`Y = -6.20`) framing `Emissive3` U-rails.
  - Simple hard sci-fi twin sensor pack on right top deck (angular inboard pod with `5 mm` proud vanilla block-state `Emissive` bar + cylindrical outboard pod).
  - Pre-freeze cleanup verified: `0` decal misses/gaps/obstructions (`2,759` faces), `0` decal design faults (`PREP decals: (52, 0, 0)`), `0` W012 DLC warnings, 45° mitred drum L-corners & pointed T-joins verified in macro renders.
- Frozen copy saved to `ArtemisRailgun_before_freeze.blend`. Proceeding to Stages 10–13 (LOD1–3, BS1–3, Havok collision, mountpoints, mirroring, final MWM export, CoreParts `Emissive3` animation, SBC, and GUI icon).


## 2026-12-06 — Stages 10–13: Final Production Package (`ArtemisRailgun_final.blend`)
- **Stage 10A (Main Freeze & Hierarchy):** Applied all Bevel/WeightedNormal modifiers on `Main` (preserving vanilla `ConveyorPort_Bottom_section_1`), reparented all objects & empties under `Pedestal_Base` (`0` W005), 37 meshes + 4 empties (`36,372` tris).
- **Stage 10B (LODs):** Built `LOD1` (25 m, `19,894` tris), `LOD2` (50 m, `13,460` tris), and a hand-crafted watertight `LOD3` silhouette (100 m, `1` mesh, `686` tris, `4` materials, `64 KB` `.mwm`, flat capacitor boxes with no drums/bolts/sockets). `lod_switch.py`: `Main->LOD1` `2.2%`, `LOD1->LOD2` `2.4%`, `LOD2->LOD3` `12.9%`.
- **Stage 10C (Build Stages):** Built Keen-style `Construction` stages (`BS1` `1,952` tris, `BS1_LOD1` `380` tris, `BS2` `2,324` tris, `BS3` `1,840` tris) with curved circular drum arcs, open welded trusses, offset box UVs (`0.37`), flat shading, and zero floating parts.
- **Stage 11 (Collision, Mountpoints, Mirroring):** Simplified to 3 Havok primitives (1 cylinder + 2 boxes, `68` tris total) strictly inside `1x1x5` cell bounds (`[-1.25, +1.25] x [-6.25, +6.25] x [-1.25, +1.25]`): `Col_Drum` (12-seg vertical cylinder), `Col_RearBoxes` (single rear capacitor box), and `Col_Barrel` (single barrel box). Configured mirroring (`MirroringY=Z`, `MirroringZ=Y`).
- **Stage 12A (MWM Export & Verification):** Exported all 8 `.mwm` files to `Content/Models/GVK_ArtemisRailgun/` (`I007`, `0` W005, `0` W012, `GRAND 0` missing faces). Re-exported `LOD1` and `LOD2` with exact base `_section_1` highlight names (`AmmoHatch_L_section_1`, `ConveyorPort_Bottom_section_1`, `TerminalPanel_R_section_1`, zero `.001`/`.002` suffixes). Verified `mwm_dummies.py` (`muzzle_projectile_1` fwd `(0, 0, -1)` in SE coords) and `HavokCollisionGeometry` + `Emissive3` presence.
- **Stage 12B (CoreParts `Emissive3` Animation):** Added `ArtemisRailgunAnims` in `CoreParts/Ballistics_Railgun_Animations.cs` (`SubpartId = Names("None")`, targeting ONLY `"Emissive3"` — cyan-blue idle glow, 2 s `PreFire` charge overglow, discharge flash, 10 s `Reloading` recovery, leaving vanilla block-state `"Emissive"` on the sensor bar untouched) and wired `AryxRailgun` / `AryxRailgun_NPC` in `CoreParts/Ballistics_Railgun_Weapons.cs` (`AryxRailgunTurret` untouched). `audit_coreparts.py`: `0` errors, `0` warnings.
- **Stage 12C (CubeBlocks SBC):** Updated `ARYXRailgun` & `ARYXRailgun_NPC` in `Content/Data/CubeBlocks/CubeBlocks_Ballistics_Railguns.sbc` (`GVK_ArtemisRailgun.mwm`, `BS1` `0.33` / `BS2` `0.67` / `BS3` `1.00`, `GVK_ArtemisRailgun.png`, `Center` `0,0,3`, `Bottom` Cell 3 default mountpoint + twin `Back` capacitor box pads, `IsAirTight=false`).
- **Stage 13 (GUI Icon, Build & Cleanup):** Rendered 256×256 full-color Warfare III GUI icon (`Content/Textures/GUI/Icons/GVK_ArtemisRailgun.png`, fill `0.87`, center `+0.000/+0.000`), built & deployed `GVK_Weapons` (`dotnet build -c Release`, `0` errors / `0` warnings), and removed temporary preview mod (`GVK_ArtemisRailgun_Preview` & `ArtemisRailgun_preview.blend`).


## 2026-12-19 — v2: the Apollo's gun (hub GVK-Settings#883)
- The owner: "bring just about everything over from the apollo's main gun from above the cone pedestal including the top body vents and textures, literally everything except for the radome and its arm and fixings"; of the sensor pod, "just reuse the apollo one and keep it in the apollo spot"; then "go, finish it and make the test block".
- **Assembly:** the Apollo branch's `Source/ApolloTurret/tools/artemis_from_apollo.py` built the Apollo's gun alone (no radome), lowered it by the Apollo's bore height (0.43 m), removed the Artemis's gun parts and gun decals (its pedestal's decals stay), joined each gun decal object into the Artemis's of the same name, and culled the whole block of buried faces (4,345 triangles). It then dropped the pedestal trim's 8 bottom faces, which lay 1 mm inside the base's bottom (a flush pair since v1). Result: `ArtemisRailgun_v2_before_freeze.blend`, 36 meshes, 31,679 triangles. The first export had the channel floor (`Az_ChannelFloor`) standing 0.43 m up in the open channel between the drum halves (the owner, in game: "why is this big plate floating in the middle here?"): it was the one part whose drop sat in its object transform, and an appended object's `matrix_world` reads identity until evaluated, so the assembly put it back at its Apollo height. The assembly now takes `matrix_basis`; the floor lies on the base again, 3 cm proud of it.
- **Checks on v2:** `shading_check` PASS; `scene_checks` PASS; `check_buried` 0; `zfight_scan` 0 same and 0 flush (packed: 5 decal-over-surface pairs on the barrel tip and rear cap, all in v1 too, which the export's decal snap clears); `check_winding` 44 closed parts, 0 inside out; inside-facing faces 0; decal overlaps 0; `seam_joints` 0 broken, 6 sharp 53-degree turns on the receiver's front outline (the frozen Apollo has the same six); `keen_check` 8 WARN: style measures (round edges over 20 mm, decal cover, bolt inset, material shares and roles) and decal rounding, which the export's snap clears. The receiver stands 10 to 13 cm past the cell's sides, as in v1.
- **Finalize (`tools/finalize_production.py`, now v2 to `ArtemisRailgun_v2_final.blend`):** the v1 gun's shading passes are gone (v2's gun comes shaded from the Apollo's builders); the skill path is `se-dev-blender`; LOD3's sensor box and a fourth collision box, `Col_Pod`, are measured from the pod. LOD1 18,277, LOD2 12,905, LOD3 686 triangles; BS1 1,952, BS1_LOD1 380, BS2 2,324, BS3 1,840. `lod_switch.py`: 1.8% (worst 3.1%) at 25 m, 6.3% (9.3%) at 50 m, 15.2% (21.3%) at 100 m.
- **Export:** 8 `.mwm` to `Content/Models/GVK_ArtemisRailgun/`, with a lifting decal snap on Main and the LODs (LOD decal triangles too close to the decimated shell: 76 to 36 on LOD1, 54 to 41 on LOD2). `mwm_vs_blend` 0 missing faces on Main and LOD1 to 3; no suffixed `_section` or muzzle names; dummies as v1 (`muzzle_projectile_1` forward `(0, 0, -1)`, on BS1 to 3 too).
- **Test block:** `GVK_ApolloTest` (local mod, not in git) gained `GVK_ArtemisTestRailgun`, a copy of the `ARYXRailgun` block (shown in the G menu, cheap components) on a copy of `AryxRailgun` and `ArtemisRailgunAnims`. `setk lint` 0 errors, `setk check` scripts compile, `audit_coreparts.py` clean.
- The icon still shows v1.
- **Muzzle at the launch ring (2026-12-19):** the owner: "make the projectile muzzle inside the barrel right at the round emissive part". The finalize moves `muzzle_projectile_1` to the ring's centre (`Y = +0.11`) and adds `scope` 3 cm past the barrel's tip (`Y = -6.23`); the old note that the muzzle stood clear of the collision was wrong (`Col_Barrel` runs to `Y = -6.20`). `ARYXRailgun`'s `Scope` is now `scope`. Export: 0 missing faces; both dummies read back on Main and BS1 to BS3. The Apollo's test turret got the same (Apollo branch, `tools/function_test.py`).
