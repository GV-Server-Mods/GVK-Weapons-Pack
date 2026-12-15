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

## Footprint: 3 Ã— 2 Ã— 5 large cells (7.50 W Ã— 5.00 H Ã— 12.50 L m)

Origin at the block centre; Blender `-Y` is the front (muzzle), `-X` the gun's right.

| What | Value | Why |
|---|---|---|
| Azimuth axis | `X 0, Y +2.50` | The Artemis drum centre, where the concept puts the turntable. With the axis 3.75 m from the rear face, the barrel tip (8.70 m ahead) ends 5 cm inside the front face and the booms end on the rear face, so at rest the whole turret sits inside 5 cells. |
| Length | 5 cells | Artemis gun 12.45 m long. |
| Width | 3 cells | The rear booms' outer corners swing on a 3.95 m radius; 3 cells (3.75 m half-width) keeps everything but those corners inside the block at every azimuth (they pass 0.20 m outside on the diagonals). 2 cells would let them sweep 1.45 m into neighbours. The radome reaches 3.6 m from the axis. |
| Height | 2 cells | Base underside to drum top 3.48 m (3.62 m to the top sensor, 4.08 m to the radome top). |
| Mount face | Bottom | The base plate's underside, `z = -2.50`. |

## Measured targets (concept sheet)

Scale: the Artemis gun is 12.45 m long and 1,832 px long on the sheet's top and side views, so 147.1 px/m; the boom width (2.50 m) and gear ring check out at that scale. The front view is drawn at about 152 px/m. Positions are metres from the azimuth axis (`Y +2.50`), forward positive.

| Part | Concept | Model |
|---|---|---|
| Base plate length | 7.92 m: nose 5.02 m ahead of the axis, rear edge 2.90 m behind it | 7.83 m on the floor (`Y -2.49 .. +5.35`) |
| Base plate width | 4.51 m (top view); 4.18 m (front view) | 4.35 m on the floor |
| Plate outline, half-width at station | nose 0.44; 0.92 at +4.67; 1.40 at +2.05; 2.255 from +0.88 to -0.90; 1.60 at -1.83; 1.39 at the rear edge | same |
| Plate thickness | 0.47 m at the pedestal, thinning to about 0.30 m at the nose; 45 degree edge chamfer | 0.48 m to 0.36 m: a 12.5 cm upright band all round the foot (the #36 recesses at the foot sit on it, the prow bracket's two hang from its long side on the slope; the dark pads stand 4 cm proud on it too), a 45 degree slope from its top to the deck |
| Dark pads | one on each side flat, one on each front and rear diagonal (side and front views; the top view shows only the side flats) | six pads round the cone; the whole front and rear edges (the four corners, and the nose's and the tail's faces between them, each its own pad with a seam groove between); the prow's two skirt brackets (h51, the owner's red marks; the deck strips that drawing marked too were built and turned down, h52) |
| Pedestal | octagonal frustum 0.95 to 1.05 m tall, 3.47 m across at the foot and 2.63 m at the top (side view; the front view draws the foot 3.04 m) | 1.02 m, 3.51 m, 2.48 m (flanks 27°, re-measured in round 5), with a dark channel and a painted kerb round the foot |
| Gear ring and turning plate | 2.49 m (side view) to 2.67 m (top view) diameter, 0.37 to 0.41 m tall together, bolts on the turning plate | 2.62 m gear with 100 teeth showing from above, 0.19 m gear + 0.03 m race + 0.13 m plate (2.47 m), 16 bolts on the plate's top |
| Drum bottom above the mount face | 1.88 m | 1.87 m |
| Gun bore above the mount face | (follows from the Artemis drum) | 2.93 m (`Z +0.43`) |

The three views of the sheet disagree in places (pedestal foot width, pad positions); the model follows the top and side views, which share a scale, and takes the front view for the look of the pedestal's front face.

## Turret parts (the WeaponCore split)

Built in one scene as parent chains under marker empties; stage 2 turns them into subpart scenes.

| Part | Empty | Holds |
|---|---|---|
| Fixed base (`GVK_ApolloTurret`) | root | Base plate, pads and seams, pedestal, bull gear, bearing race, the Artemis's slimmed bottom conveyor port (`detector_conveyor_1`), centred under the axis |
| Azimuth (turns) | `subpart_ApolloAzimuth` at `(0, 2.50, -0.79)` | Turning plate, both drum halves (the gunhouse), the rear fan/capacitor booms, trunnion bearing housings, the top sensor, the radome |
| Elevation (pitches) | `subpart_ApolloElevation` at the trunnion axis `(0, 2.50, 0.43)` | Three-blade barrel, `Emissive3` rails, the whole coaxial breech and its trunnion axles; `muzzle_projectile_1` at `(0, -5.95, 0.43)` |

- **Why the drum does not pitch:** the drum is a vertical cylinder centred on the azimuth axis, so it reads the same at every azimuth, and its two halves are the natural supports for the gun. The Artemis already hangs its breech on trunnion axles in the drum walls (`Breech_TrunnionAxles` in `Breech_TrunnionHousings`, axis `Y 2.50`, bore height); the Apollo pitches the gun on exactly those. Pitching the drum would swing its lower rim into the turntable.
- **Why the booms turn but do not pitch:** they sit outboard of the channel, at the same X as the drum halves, and run into the drum's rear. Pitching them would cut them through the drum halves; the breech pitches in the 1.08 m gap between them.
- **Radome:** on the gun's right (`-X`), on the azimuth part. Shape from the old Apollo: 1.75 m across and 1.05 m long (the old one's squat 0.6 length to diameter): a white drum at the rear and a cone narrowing forward to a grey slab on its nose, as on the old Apollo: 0.72 m across with an 8 cm white margin of the cone's front face round it, standing 1.6 cm proud with a chamfered front edge, and four notches in its rim (top, bottom, both sides). Centre 0.27 m above the bore (lowered 6 cm in h37 so the arm meets its middle); the cone's front edge 1.00 m ahead of the drum front, the rear 0.05 m behind it. Mount: a paintable beam, level with the radome's middle, from a bolted foot plate on the right drum half (15° forward of square), straight out, then forward through a bolted corner piece (its outer corner cut off, both ends of the cut rounded) to a round plate on the radome's back. It turns with the turret but does not pitch: on the elevation part it would hang outside the drum halves (the supports) and its arm would have to slide through the drum wall. Four seam rings wrap the beam over its rounded edges (one on each leg 3 cm past the elbow's inner corner, one 4.4 cm from each end) with a pair of bolts beside each; under it a power conduit between two data cables runs from the drum to the radome's back plate round a 15 cm bend, held by three clamps, with a flange and gland nut at each end. A search radar that turns with the gun and does not pitch is also how such sensors usually work. Its outer edge swings on a 3.6 m radius, inside the block's 3.75 m half-width; at rest it overhangs the base plate's right edge. Its detail is decals on its fixed white. The seams are Keen's classic panel seam (`Decals` #58, a fixed mid grey; Atlas4 #3 in its dark variant was too contrasted, h38): four seams, 45° and 135° each way from the top, from a belt on the cone over its edge and along the drum to a rear belt, and a belt centred on the cone-to-drum edge. Light bare-metal bolts (`Decals` bolt head #1, two opposed notches, h39) sit in the panels' corners by the outer belts and round the rear cover; the outboard panel is a service hatch with two brushed-steel round ports, a rectangular vent hole (the opening of Atlas3 #38, its frame cut off) butted against the rear belt and a brushed-steel #36 pull on each of its seams; the slab carries a dark seam ring; a bolted round cover sits on the rear face.
- **Pedestal cone** (turns): five paintable panels, upright seams at 28 and 90 degrees each way (the 28 under the drum's front seams) and lines 5 cm outside the breech pit's walls, belts 5 cm from its top edge and 5 cm above the panels' foot edge, a 45 mm bolt in each panel corner; an ACCESS 02 hatch on the front under AZIMUTH DRIVE, matched to the footplate's ACCESS 01, each with two hinges over its bottom seam; four slanted vent slots each side of it, as on the drum above. A separate `Metal_Dull` band wraps its foot, its face upright 4.6 cm out from the cone's at the band's top, with a 60 mm hazard stripe all the way round at the piece's own 45 degrees; the panels stop over a 4 cm undercut (a `PaintedMetal_Darker` wall), so the band's top is a ledge. Clamps on each upright seam, and one of each on a seam each side of the breech pit at the rear (h55), the rear top clamp's step opening onto the pit line and an upright seam drawn from step to step (h53, after the owner's concept `refs/cone-clamps-concept-2026-12-13.png` and markup `refs/cone-clamp-markup-2026-12-14.png`): at the foot a `Metal_Dull` U clamp that reads as part of the band, its feet sunk into it, two legs sloping in to a bar, its face leaning with the cone 2.5 cm proud, round a pocket cut into the cone to an upright `PaintedMetal_Darker` face (6 cm behind the frame under the bar, about 14.5 cm at the foot) with the large bolt that holds it, the panels cut back 2 cm round it; at the top a `Metal_Dull` box clamp (h54), one 17 cm width: a 6 cm block over the cone's top edge onto the turning plate, its underside sloping 3 cm down at 45 degrees to a 3 cm tab with two chrome bolts, its foot and sides square to its faces, 8 mm chamfers as on the foot clamps. The panel lines step round each clamp 5 cm off it (off the panels' 2 cm gap round a U clamp), their corners cut as the panels' are. Every panel line on the cone, and the frame lines on the gun's drum halves (moved in from the Artemis's 8.5 cm), stand 5 cm from the edge or feature beside them (h55); a line that passes under a part (the radome mount) runs on under it, and the canyon walls' lines stay on their material border; the toothed ring under it carries the gear band's blocks at their own spacing, about 16 cm apart. The gun pit is lined with `PaintedMetal_Darker`, its decals closed outlines: a seam at each join, a bolt row, a CAUTION MOVING PARTS sign (its two hazard bands removed in h55), a drain grate, a bolted plate with an access panel on each wall.
- **Removed from the Artemis:** its pedestal, the breech saddle post under the trunnions (the breech now hangs on its trunnions), its open floor shell between the drum halves and the ring the saddle post left (a closed slab at the same height, `Az_ChannelFloor`, replaces them), and the keypad and inventory detectors, which would not work on a subpart (stage 2 puts the terminal and inventory on the base).

## Elevation range (WeaponCore limits set in stage 2)

`Source/ApolloTurret/tools/sweep_check.py` pitches the gun about the trunnion axis and tests every elevation mesh against every azimuth and base mesh. The built version (B, the turning cone) is clear from **-20° to +45°**: the breech pit is cut through the parts that turn with the gun behind the trunnions (`build_azimuth.build_breech_pit`), and the first contact is at +47.5°. The old Apollo was configured -15° to +45°.

## Materials

The Artemis's own vanilla materials, plus `PaintedMetal_Colorable` (paintable armour: base plate, pedestal, raised panels, radome arm), `PaintedMetal_Darker` (radome slab, gun pit lining, channel floor, conduit fittings, the cone's undercut and clamp recesses), `PaintedMetal_VeryDark` (the footplate's dark pads and ring, the gun's rear boxes and barrel blades, gear teeth and rims, turning plate, foot channel, pocket fills, radome foot and back plates), `PlasticWhite` (radome shell: fixed white, does not take paint, as on the old Apollo) `Metal_Dull` (the cone's foot band, its clamps and their bolts), `Rubber` (the data cables) and `BlackMetal` (gear tooth roots, bearing race, pod lenses). The renders paint the colorable surfaces light grey, as on the concept sheet.

Panel lines, bolts, recesses, vents, lettering and signs are vanilla decals 1.5 mm off the surface (`builders/decals.py`). Panel lines on painted faces are Keen's classic seam, `Decals_Atlas_A_01` #58 (a groove with one bevelled side) on that atlas's paintable variant `PanelingColorable`, 37 mm wide, the median of Keen's classic blocks (h56, the owner: "Keen seam, 37 mm"; until h55 Atlas4 #3 at 16 mm), the Artemis drum's painted lines in the Apollo's copy too, so the gun, the cone and the footplate match; each line keeps its centre where it was, 5 cm from its edge. Lines on dark faces stay Atlas4 #3 in its Darker variant, 16 mm. The radome's fixed white shell is the other exception: Keen's classic seam at 16 mm on the plain `Decals` material, lighter than Atlas4 #3 in its Darker variant. Every bolt head on paintable white is 45 mm, the Apollo's copy of the gun's drum included, its edge as far from a line's edge as before the wider line (14.5 mm on the cone, the radome arm and the gun, 19.5 mm on the footplate); every line corner of 45° or more that is no join has a chamfer of about half the line's width, 17.5 mm (7.5 mm on the 16 mm lines), the gun's seams included. A decal laid across a fold in its surface is cut at the fold and each part laid on its own face (`builders/drape.py`), and the Artemis pieces whose art it stretched more than 5% are squared in the Apollo's copy (`import_gun.SQUARE_TEXELS`). The 12 vent pockets on the cowl tops hold the vent grille the Artemis lays round the cowls' inner curve (`Decals` #30), whole slots at that grille's scale, in place of its stretched slatted vents. The raised dark pads and the sunk ring are geometry. Bevels over about 20 mm are 3-facet rounds shaded smooth, as Keen's are: the footplate's folds (12 mm back on each face) and the dark pads' edges (16 mm). Every edge under 35 degrees shades smooth, chamfers included, as on Keen's blocks, with weighted normals keeping the big faces flat (`common.KEEN_SMOOTH`); the barrel blades and the armour trim keep their shallow folds hard for the shading check. Every fold of the footplate over 10 degrees has the round, the shallow valleys at its inside corners too (h48).

## Source

- Builders: `Source/ApolloTurret/builders/` (`build_all.py` rebuilds everything headless in about 5 s).
- Tools: `Source/ApolloTurret/tools/run_round.py` (rebuild, render, compose the critic sheet), `render_views.py`, `compose_sheet.py`, `sweep_check.py` (elevation clearance), `check_winding.py` (no inside-out parts).
- `.blend` (outside git): `C:\Users\blayl\source\reference\GVK_Weapons\apollo-turret\ApolloTurret.blend`.
- Renders: `docs/design/apollo-turret/renders/`; round log: `build-log.md`.
