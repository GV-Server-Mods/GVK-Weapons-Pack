# Apollo Railgun Turret (`GVK_ApolloTurret`): Design Document

Status: **Stage 1, model and critic rounds (not frozen).** Hub issue: GV-Server-Mods/GVK-Settings#866.

## Brief (owner's words)

1. "I want you to take the current artemis railgun, then build a weaponcore turret version of that gun. It should remain mostly the same except it needs to be mounted on a rotating pedestal following the attached image. I want it to also include the conical radome on its right side as seen in the attached images."
2. "this turret should be a brand new block called the Apollo"
3. "I want you to do multiple rounds with a critic until you are nearly out of tokens, just before model freeze"

**Decision (owner, 2026-12-11):** the new Apollo is a brand new block, and the old `*Railgun* Apollo Turret` (`ARYXRailgunTurret`, `ARYXRailgunTurret_NPC` on the Aryx model) is removed from the mod. The new block does not have to match the old turret's footprint, mount points or subtype.

## References

- `concept-sheet-top-side-front.png`: the target (top, side and front views).
- `old-apollo-radome-front.png`, `old-apollo-radome-side.png`: the old Apollo's white conical radome with its flat grey face.
- The Artemis gun: `docs/design/artemis-railgun/` and `Source/ArtemisRailgun/`. The Apollo appends the Artemis pre-freeze objects (`ArtemisRailgun_before_freeze.blend`) rather than remodelling them, so the gun stays the Artemis 1:1.

## Footprint: 3 × 2 × 5 large cells (7.50 W × 5.00 H × 12.50 L m)

Origin at the block centre; Blender `-Y` is the front (muzzle), `-X` the gun's right.

| What | Value | Why |
|---|---|---|
| Azimuth axis | `X 0, Y +2.50` | The Artemis drum centre. With the axis 3.75 m from the rear face, the barrel tip (8.70 m ahead) ends 5 cm inside the front face and the booms end on the rear face, so at rest the whole turret sits inside 5 cells. |
| Length | 5 cells | Artemis gun 12.45 m long. |
| Width | 3 cells | The rear booms' outer corners swing on a 3.95 m radius; 3 cells (3.75 m half-width) keeps everything but those corners inside the block at every azimuth (they pass 0.20 m outside on the diagonals). 2 cells would let them sweep 1.45 m into neighbours. The radome reaches 2.8 m from the axis. |
| Height | 2 cells | Base underside to drum top 3.25 m (3.39 m to the top sensor). |
| Mount face | Bottom | The base plate's underside, `z = -2.50`. |

Turret stack (from the concept's side and front views, scaled to the Artemis drum, which the concept shows at the same height as the Artemis's):

| Part | z (m) | Size (m) | Concept source |
|---|---|---|---|
| Base plate | -2.50 .. -2.10 | 4.60 W × 7.90 L; 0.14 vertical edge band, 45° chamfer to the top; elongated octagon round the pedestal tapering into a prow that runs 5.6 m forward of the axis | Plate 4.0 m (front view) to 4.75 m (top view) wide, 8.4 m long (side view) |
| Pedestal | -2.10 .. -1.20 | Octagonal frustum, 3.70 m across the flats at the bottom, 2.70 m at the top, one chamfered panel per face | Side view 3.6 → 2.7 m, 0.95 m tall; front view shows the octagon's front flat and two angled faces |
| Bull gear (fixed) | -1.20 .. -0.99 | 120 teeth, 2.65 m diameter | Toothed ring under the turning plate |
| Turning plate (turns) | -0.99 .. -0.86 | 2.64 m diameter, 36 bolts | Thin dark plate between the teeth and the drum |
| Artemis gun | bore at z = +0.20 | Artemis 1:1 | The drum, booms, breech and barrel |

## Turret parts (the WeaponCore split)

Built in one scene as parent chains under marker empties; stage 2 turns them into subpart scenes.

| Part | Empty | Holds |
|---|---|---|
| Fixed base (`GVK_ApolloTurret`) | root | Base plate, pads and seams, pedestal, bull gear, bearing race, the Artemis's slimmed bottom conveyor port (`detector_conveyor_1`), centred under the axis |
| Azimuth (turns) | `subpart_ApolloAzimuth` at `(0, 2.50, -0.99)` | Turning plate, both drum halves (the gunhouse), the rear fan/capacitor booms, trunnion bearing housings, the top sensor, the radome |
| Elevation (pitches) | `subpart_ApolloElevation` at the trunnion axis `(0, 2.50, 0.20)` | Three-blade barrel, `Emissive3` rails, the whole coaxial breech and its trunnion axles; `muzzle_projectile_1` at `(0, -5.95, 0.20)` |

- **Why the drum does not pitch:** the drum is a vertical cylinder centred on the azimuth axis, so it reads the same at every azimuth, and its two halves are the natural supports for the gun. The Artemis already hangs its breech on trunnion axles in the drum walls (`Breech_TrunnionAxles` in `Breech_TrunnionHousings`, axis `Y 2.50`, bore height); the Apollo pitches the gun on exactly those. Pitching the drum would swing its lower rim into the turntable.
- **Why the booms turn but do not pitch:** they sit outboard of the channel, at the same X as the drum halves, and run into the drum's rear. Pitching them would cut them through the drum halves; the breech pitches in the 1.08 m gap between them.
- **Radome:** on the gun's right (`-X`), on the azimuth part, bolted to the right drum half by a stub arm with a collar and a gusset. It turns with the turret but does not pitch: on the elevation part it would hang outside the drum halves (the supports) and its arm would have to slide through the drum wall. A search radar that turns with the gun and does not pitch is also how such sensors usually work.
- **Removed from the Artemis:** its pedestal, the breech saddle post under the trunnions (the breech now hangs on its trunnions), and the keypad and inventory detectors, which would not work on a subpart (stage 2 puts the terminal and inventory on the base).

## Elevation range (open for stage 2)

`Source/ApolloTurret/tools/sweep_check.py` pitches the gun about the trunnion axis and tests every elevation mesh against every azimuth and base mesh. With the concept's proportions the model is clear from **-20° to +20°**; at +25° the long breech dips into the turning plate behind the drum, and from +30° into the bull gear and pedestal. The old Apollo was configured -15° to +45°.

Reaching more needs a breech well cut through the turning plate and drum floor behind the trunnions, plus more height between the bull gear and the gun (a taller turning collar): about 0.2 m more for +30°, about 0.85 m for +45°, which would visibly change the concept's low silhouette.

## Materials

The Artemis's own vanilla materials, plus `PaintedMetal_Colorable` (paintable armour: base plate, pedestal, radome shell), `PaintedMetal_Darker` (turning plate, radome face), `PaintedMetal_VeryDark` (bull gear, pads, panel seams, radome mount) and `Metal_Dull` (bolts, bearing race). The renders paint the colorable surfaces light grey-white, as on the concept sheet.

## Source

- Builders: `Source/ApolloTurret/builders/` (`build_all.py` rebuilds everything headless in about 5 s).
- Tools: `Source/ApolloTurret/tools/run_round.py` (rebuild, render, compose the critic sheet), `render_views.py`, `compose_sheet.py`, `sweep_check.py`.
- `.blend` (outside git): `C:\Users\blayl\source\reference\GVK_Weapons\apollo-turret\ApolloTurret.blend`.
- Renders: `docs/design/apollo-turret/renders/`; round log: `build-log.md`.
