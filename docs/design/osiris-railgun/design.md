# Osiris Fixed Railgun (`KharakArsenal_OsirisRailgun`): Design Document

Status: **v2 (2026-12-19): the Anubis's gun on the Osiris's bracket, control panel and ports (hub GVK-Settings#883), in GVK_Weapons since PR #65. LODs, build stages and stage LODs redone 2026-12-21 on the Anubis's builders. The Artemis until 2026-12-21, when it moved to Kharak Arsenal as the Osiris (hub GVK-Settings#849).**
References:
- `ref_concept_sheet.png` (Top View, Right Side View, Isometric View; barrel pointing right, conical radome omitted)
- `ref_dok_marked.jpg` (Deserts of Kharak in-game render with owner markup: clean chamfered side cheeks, symmetric curved-front cowls, no conical radome, no overhanging far-cheek lump)
Style baseline: `Source/AvengerTurret` & `Source/SentinelTurret` (vanilla SEUT materials only, Keen newer large-grid style per `se-dev-seut` `keen-style.md`).

### Locked Owner Decisions (2026-12-04)
- **Fixed weapon, no radome:** Fixed railgun replacement (no moving subparts); conical/spherical radome and overhanging cheek lump omitted.
- **Conveyor port & mount:** 1 standard large conveyor access port (`1.36 m`) on the **Bottom** of **Cell 3** (2nd cell from rear, `Y = +2.50 m`), with its hidden interior housing slimmed vertically to fit cleanly inside the receiver/pedestal; the default mount is the pedestal's bottom (Cell 3), and the back two cells also attach on their sides and the boxes' back ends (Mount Points below).
- **3-blade barrel:** 3 separate tapered dark blades at **120° inverted-Y** (`12`, `4`, `8` o'clock) with open air gaps between them (no solid barrel tube).
- **Barrel emissives:** Vanilla **`Emissive3`** material on the recessed inner rail strips, driven by **WeaponCore `Emissives`** in `Ballistics_Railgun_Animations.cs` (idle blue glow, surges bright blue during 2 s `PreFire` charge-up like Harbinger, dims on reload/off).
- **Receiver top & terminal:** Keep the small shoulder sensor boxes on the receiver roof + add a dedicated vanilla **side terminal keypad** (`detector_terminal_1`) on the receiver cheek. (v2 replaces the sensor boxes with the Anubis's pod; the keypad stays.)

### v2: the Anubis's gun (2026-12-19, hub GVK-Settings#883)
- **What came over:** everything of the Anubis above its cone pedestal except the radome, its arm and fixings (the owner: "literally everything except for the radome and its arm and fixings"): drum, breech, barrel, prongs, top body vents, decals and materials. The Osiris keeps its own bottom bracket (pedestal), control panel and keypad on the right, ammo hatch, bottom conveyor port and dummies.
- **Sensor pod:** the Anubis's, in the Anubis's spot on the left drum half (the owner: "just reuse the apollo one and keep it in the apollo spot"). Its status light uses the vanilla block-state `Emissive`; the barrel rails and launch ring keep `Emissive3` for WeaponCore's charge glow.
- **Source:** `OsirisRailgun_v2_before_freeze.blend`, made by the Anubis branch's `Source/AnubisTurret/tools/osiris_from_anubis.py`: the Anubis's gun built alone, lowered by the Anubis's bore height (0.43 m), its decals joined into the Osiris's decal objects of the same names, and the whole block culled of buried faces. The gun's shapes and decals are described in the Anubis's design doc (`docs/design/anubis-turret/design.md` on that branch); the parts table below is v1's.
- **Finalize:** `tools/finalize_production.py` reads v2 and writes `OsirisRailgun_v2_final.blend`: LODs, build stages and their LODs, collision, dummies. The fourth collision box (`Col_Pod`) is measured from the pod.
- **LODs** (2026-12-21, the Anubis's `turret_lods.py`, the same gun so the same LODs): LOD1 to LOD3 at 40, 120 and 300 m, 19,921 / 9,483 / 3,707 triangles of Main's 31,667. Worst switch (`lod_switch.py`) 2.1%, 6.2% and 3.0% of the model's pixels (the hand-built v1 LODs at 25 / 50 / 100 m reached 21.3%).
- **Build stages** (2026-12-21, `tools/stages.py` on the Anubis's `build_stages.py`, the careful pass the Anubis got; the owner approved the renders): the gun's shells are the Anubis's, moved down by its bore height, cut into cells; a stage plates some cells with the finished faces closed into 15 mm plates and frames the rest with square bars, so every stage keeps the gun's whole outline. That matters more on a fixed gun: a stage uses Main's collision, so a stage without its barrel would leave an invisible wall. BS1: the pedestal with its port, the channel floor and the whole breech on its trunnions (without it the yoke shaft's covered faces show as holes), both ends of the barrel's blades plated with frames between (a tip left as bars read as loose sticks), frames over the cowls and capacitor boxes; inside, the ammo trunk, an ammo box behind the ammo hatch with its feed, a circuit rack and empty capacitor cans. BS2: more plating and braces, the blades plated but one band behind the tip. BS3: everything plated but two cowl hatches (the deck under the sight is plated), capacitors, sight and trim in. Triangles 17,335 / 20,570 / 21,273, all under the finished gun's 31,667. A ray scan finds no see-through spot in any stage, and the z-fight scan finds none (a rib both the cowl and the capacitor box framed is built once). The shading check's remaining flags are curved parts once triangulated (the breech drum and rear cap, under 9 degrees) and 6 thin faces at the barrel's root; Main and the LODs pass. A critic round's coil-strip "speckle" was the Construction texture at a distance (clean up close).
- **Build stage LODs** (the owner, 2026-12-21): each stage has LOD1 to LOD3 at 40, 120 and 300 m (`turret_lods.build_stage_lods`), as Keen's newer models do: 12,054 / 9,228 / 2,782 (BS1), 13,578 / 9,874 / 3,285 (BS2), 13,131 / 8,382 / 2,547 (BS3). Worst switch 4.4% (BS1 at 300 m, where the frame bars drop out).
- **Collision:** four simple shapes (`Col_Drum` cylinder, `Col_RearBoxes`, `Col_Barrel`, `Col_Pod`), shared by every stage.
- **Blocks** (hub GVK-Settings#849): player `KharakArsenal_OsirisRailgun` ("*Railgun* Osiris Gun") and NPC `KharakArsenal_OsirisRailgun_NPC`. The old player id `ARYXRailgun` stays as a hidden, non-Public legacy block ("*Railgun* Legacy Gun") on the same model, so Kharak's grids and blueprints keep working until a season wipe; the old NPC id `ARYXRailgun_NPC` is gone (NPC grids use the new NPC id). WeaponCore definition `OsirisRailgun` ("Osiris Railgun") mounts the player and legacy blocks; `OsirisRailgun_NPC` mounts the NPC block with the NPC ammo. The player block keeps BlockPairName `Railgun`, the Ares's, for the size switch; Kharak Arsenal sets its own.
- **Known limits:** the receiver and its decals stand 10 to 13 cm past the cell's sides (as in v1).

## 1. Replacement Contract (Fixed by Existing Block)

| Contract Item | Fixed Value |
|---|---|
| Block Type | `MyObjectBuilder_ConveyorSorterDefinition` (fixed WeaponCore weapon) |
| SubtypeIds | `KharakArsenal_OsirisRailgun`, `KharakArsenal_OsirisRailgun_NPC`; hidden legacy `ARYXRailgun` |
| BlockPairName | `Railgun`, `Railgun_NPC`; legacy `KharakArsenal_OsirisRailgun_Legacy` |
| Grid & Size | Large grid, `1 × 1 × 5` cells (`2.50 m W × 2.50 m H × 12.50 m L`; `X, Z in [-1.25, +1.25]`, `Y in [-6.25, +6.25]`) |
| Center | `<Center x="0" y="0" z="3"/>` (or keep `z="4"`; confirm at SBC pass) |
| Mount Points | Bottom of Cell 3 (default, `0,3..1,4`); the capacitor boxes' back ends (Back, `0..0.28` and `0.72..1` by `0.33..0.67`); the drum's and the boxes' sides (Left `3.28..3.72` by `0..0.67` and `3.5..5` by `0.32..0.68`; Right the same from the back, `1.28..1.72` and `0..1.5`). No Top, and no Bottom under the boxes (owner, 2026-12-19: "it should not be able to mount from the top, or the areas underneath the capacitor boxes on the back"). Left and Bottom count from the front, Right and Top from the back (`MyCubeBlockDefinition.m_mountPointTransforms`). |
| Mirroring | `MirroringY = Z`, `MirroringZ = Y` (symmetric across `X = 0`) |
| Conveyor Port | 1 large bottom port centered on Cell 3 (`X = 0, Y = +2.50, Z = -1.25`), `detector_conveyor_1` + `_section` highlight mesh |
| Terminal Keypad | 1 side terminal keypad on receiver cheek, `detector_terminal_1` + `_section` highlight mesh |
| Subparts | None (`MuzzlePartId = AzimuthPartId = ElevationPartId = "None"`) |
| CoreParts Dummies | `muzzle_projectile_1` at the launch ring's centre inside the barrel (`Y = +0.11`, firing `-Y`; the charge and muzzle effects start there; the owner, 2026-12-19: "make the projectile muzzle inside the barrel right at the round emissive part"); `scope` 3 cm past the barrel's tip (`Y = -6.23`), clear of `Col_Barrel`, as WeaponCore's `Scope` (line-of-sight checks). Both on BS1 to BS3. |
| Export Path | `Models\GVK_OsirisRailgun\GVK_OsirisRailgun*.mwm` + `Textures\GUI\Icons\GVK_OsirisRailgun.dds` (v2 icon from SE Icon Studio, the owner, 2026-12-19: Keen's railgun camera, 20 degrees up and 147 around) |

## 2. Coordinate System & Parts Table

Blender coordinates: `-Y` = Front (muzzle), `+Y` = Back (rear prongs), `+X` = Left, `-X` = Right, `Z = -1.25` = Bottom mount face (`h = 0.00 m`).
Cell centers along `Y`: Cell 4 (rear) `+5.00`, Cell 3 (mount) `+2.50`, Cell 2 `0.00`, Cell 1 `-2.50`, Cell 0 (front) `-5.00`.
Bore centerline: `X = 0.00 m`, `Z = -0.05 m` (`h_bore = 1.20 m`).

| Part | `Y` Range (m) | Height `h` (m) | Key Dimensions (m) | Kitbash / Custom | Notes |
|---|---|---|---|---|---|
| Mount Base & Pedestal | `+1.30 .. +3.70` | `0.00 .. 0.42` | `2.40 × 2.40` chamfered/circular base flange (`h 0..0.10`), tapered neck (`h 0.10..0.42`) | Custom + vanilla bottom port | Centered on Cell 3 (`Y = +2.50`); houses slimmed-depth `1.36 m` vanilla large conveyor port |
| Central Armored Receiver & Side Cowls | `+1.15 .. +3.75` | `0.26 .. 1.84` | Max width `2.44 m` (`X ±1.22`); symmetric curved-front D-cowls, chamfered flat side cheeks with angled lower-rear bevel, recessed top semicircular pockets, recessed lower-front circular boss | Custom + vanilla side keypad | No conical radome; side terminal keypad inset on right/left cheek |
| Top Shoulder Sensor Boxes | `+1.75 .. +3.45` | `1.78 .. 2.18` | Compact stepped paintable sensor housings on receiver shoulders (`±X`) with dark forward optic bezels | Custom | Matches concept side/top views minus the painted-out side overhang |
| Central Dorsal Breech Core | `+1.15 .. +5.10` | `0.78 .. 1.78` | Rear dark finned cap (`Y +4.45..+5.10`, `D 0.72`), paintable dorsal cylinder (`Y +2.90..+4.45`, `D 0.80`), dark ribbed mid-yoke (`Y +1.15..+2.90`) | Custom | Bridges twin rear prongs into barrel root |
| Perforated Breech Coupler | `-0.35 .. +1.15` | `0.98 .. 1.42` | Paintable cylinder (`D 0.38`) with dark circular port recesses + stepped collar nose (`Y -0.35..+0.80`) | Custom | Visibly spans the open triangular root between the 3 blades |
| Twin Rear Capacitor Prongs | `+3.50 .. +6.20` | `0.86 .. 1.72` | Left & right pods `X = ±0.52..±1.18` (`0.66 W × 0.86 H × 2.70 L`), 3 recessed top capacitor drums each, rear outer cooling fins & thicker end flange | Custom | Open `1.04 m` central gap between prongs; cantilevered over Cell 4 |
| Rear Underside Manifold | `+3.55 .. +5.05` | `0.42 .. 0.86` | Stepped dark power conduit & cylinder manifold angling forward into pedestal rear | Custom | Matches side-view lower silhouette under prongs |
| 3-Blade Railgun Barrel | `-6.20 .. +1.05` | `0.62 .. 1.82` | 3 radial blades at `120°` (`12, 4, 8` o'clock), open central bore `D ≈ 0.26 m`; root `r_out = 0.56 m` tapering to `0.34 m` at `Y = -6.00`, angled muzzle bevels to `-6.20` | Custom | Zero solid barrel tube; clear horizontal gap in side view and open tri-blade muzzle |
| Status Emissive Rail Strips | `-5.65 .. -0.90` | Around `h_bore = 1.20` | Recessed rectangular `Emissive3` bars lining inner shoulders of all 3 blades (`L = 4.75 m`) | Custom | Mapped evenly on `EmissiveAtlas` bright patch; WeaponCore animated blue glow (`PreFire` surge) |

## 3. Materials Plan (Vanilla SEUT Library Only)

| Surface / Part | Material | Colorable | Notes |
|---|---|---|---|
| Curved receiver cowls, side cheek plates, dorsal breech cylinder, perforated breech coupler, shoulder sensor housings | `PaintedMetal_Colorable` | Yes | Takes player paint & armor skins |
| Mount pedestal, twin rear prong housings, top drum bays, underside manifold, mid breech yoke, blade side webs | `PaintedMetal_Darker` | No | Main mechanical dark chassis |
| 3-blade barrel outer fins, inner rail channels, rear cooling fins, recessed cowl pockets, optic bezels, keypad bezel | `PaintedMetal_VeryDark` / `BlackMetal` | No | Deep contrast on barrel & cooling hardware |
| Bolts, trunnion bosses, breech collar rings, conduit fittings, port crossbars | `Metal_Dull` | No | Mechanical accents |
| Bottom conveyor port frame & shutter | `PaintedMetal_Yellow`, `Conveyor` | No | Kitbashed vanilla large port, slimmed interior |
| Side terminal keypad | `Terminal` | No | Kitbashed vanilla keypad |
| Inner accelerator rail strips | `Emissive3` | No | WeaponCore animated blue glow (idle blue, surges on 2 s `PreFire`, dims on reload/off) |
| Decals (Gate 5 contact sheet) | `PanelingColorable`, `PanelingDarker`, `Atlas2`, `Atlas3_*`, `Atlas4_*`, `Decals` | Mixed | Prong side hazard stripes, cowl panel seams, bolt rows, port arrows |

## 4. Review Gates

1. **Gate 1 (Design Doc):** Locked 2026-12-04.
2. **Gate 2 (Silhouette Blockout):** `ortho_measure.py` PASS + fresh-context Critic (`>= 9/10`, 0 high) + owner sign-off on Top, Side, Front, Iso, and Under views.
3. **Gate 3 (Kitbash & Detail):** Slimmed bottom conveyor port, side keypad, receiver cowls, twin 3-drum prongs, perforated breech, 3-blade rail detail.
4. **Gate 4 (Shading & Triangle Trim):** Zero smeared flat faces (`<= 1–2°`), triangle budget check.
5. **Gate 5 (Decals & Freeze):** Contact sheet sign-off -> place decals -> freeze builders.
6. **Gate 6 (LODs, Build Stages, Collision, Dummies, Export):** Buried-face cull, z-fight scan, LOD1–3, BS1–3, Havok collision, mountpoints, `export_scenes.py` + readback, icon render, SBC update.


## Source & Reference Files
- **Blender source files (in repo):** `Source/OsirisRailgun/`: `OsirisRailgun_v2_final.blend` (the live model), `OsirisRailgun_v2_before_freeze.blend` (what the finalizer reads) and v1's `OsirisRailgun_before_freeze.blend` (the Anubis's builders take its gun). v1's other files are outside git, in `C:\Users\blayl\source\reference\GVK_Weapons\osiris-railgun\`.
- **Reference images & owner markups (outside git):** `C:\Users\blayl\source\reference\GVK_Weapons\osiris-railgun\refs\`
- **Reproducible builders & finalizer (in repo):** `Source/OsirisRailgun/builders/` (v1's gun) and `Source/OsirisRailgun/tools/finalize_production.py` (v2); v2's assembly is the Anubis branch's `Source/AnubisTurret/tools/osiris_from_anubis.py`
- **Hero render (in repo):** `docs/design/osiris-railgun/hero_osiris_railgun.png`
