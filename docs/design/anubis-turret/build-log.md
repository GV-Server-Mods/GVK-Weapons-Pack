# Anubis Railgun Turret Build Log

Each round: rebuild with `python Source/AnubisTurret/tools/run_round.py rNN`, renders in `renders/rNN_*` (`_sheet` = top, side and front laid out like the concept sheet; `_persp`; `_radome` = the radome side). Critics are fresh subagents given only the three reference images, the round's renders and the owner's words.

The renders this log names under `renders/`, and the gun contact sheets under `contact/`, moved out of the repo on 2026-12-16 with the same names: `C:\Users\blayl\source\reference\GVK_Weapons\anubis-turret\renders\` (the contact sheets in its `contact\` folder).

## 2026-12-11: Round 0, first complete build

- Appended the Artemis pre-freeze gun 1:1 and split it: barrel, rails and the whole breech pitch on the Artemis trunnion axles (`Y 2.50`, bore height); the drum halves, booms, bearing housings and top sensor turn. Dropped the Artemis pedestal, the breech saddle post, the keypad and the inventory detector.
- New: base plate (elongated octagon with a forward prow, 45° chamfered edge, dark pads, top seams), octagonal frustum pedestal with panel seams, 120-tooth bull gear, bearing race, turning plate with bolts, conical radome on the gun's right with a stub arm, collar and gusset.
- Footprint 3 × 2 × 5; reasoning in `design.md`.
- Sweep: clear from -20° to +20°; the breech reaches the turning plate at +25° (`design.md`, "Elevation range").
- Renders: `renders/r00_sheet.png`, `r00_persp.png`, `r00_radome.png`.

## 2026-12-11: Round 1 (critic on round 0)

The owner called round 0 "something, but it needs a lot of work". From here Fable owns the model. The concept sheet was measured in pixels first (`design.md`, "Measured targets").

Critic's findings, most important first, and what was done:

1. Radome built backwards (a horn flaring forward). **Rebuilt** as on the Aryx turret: a drum at the rear, a cone narrowing forward to a flat grey face half the diameter, with a centre emitter.
2. Radome too small, too low, too far aft (old one: 1.17 x the cheek height, centre above the bore, face ahead of the gunhouse). **Changed** to 1.50 m (was 1.32 m), centre 0.25 m above the bore, face 0.25 m ahead of the drum front. Not taken to the critic's 1.7 to 1.8 m: the coordinator read the 1.32 m one as oversized, so the size is left for the owner.
3. Dark pads all round the plate. **Fixed**: three per side (rear diagonal, side flat, front diagonal), trapezoids with a raised lip, none on the prow.
4. Panel lines drawn as wide black strokes, sparse detail. **Changed**: pedestal and prow panels are raised plates on a mid-grey backing that shows as a 12 mm line; added prow slots, shoulder triangles, bolts.
5. Pedestal squat and too flared. **Rebuilt** to the measured 0.95 m, 3.47 m foot, 2.63 m top (critic's 1.05 m includes the lip and plinth).
6. Plate 0.5 m too far forward. **Fixed**: nose 5.02 m ahead of the axis, rear 2.90 m behind.
7. Rear outline lacks the tail stub. **Fixed** from the measured outline.
8. Daylight under the barrel between the drum halves. **Added** a low saddle ridge across the channel under the trunnion axis; its flanks clear the gun at -20 and +20 degrees.
9. Floating nameplate and seam strips. **Fixed**: all panel details are closed slabs seated on their faces.
10. Radome mount a dark box. **Changed** to a short body-coloured arm with collars.
11. Whites too bright, pads too dark. **Changed** the render paint to a light grey and the pads to `PaintedMetal_Darker`.
12, 13. Prow too wide and pointed, constant thickness. **Fixed** from the measured outline; the prow top slopes from 0.46 m to 0.30 m.
14. No plinth. **Added** a dark lip round the pedestal foot. Corner gusset feet not added yet.
15. Front panel. **Added** stencil lettering "AZIMUTH DRIVE" and a hatch-shaped panel over the hinge lugs.
16. Radome face. **Changed** to `PaintedMetal_Darker`, 32 segments, emitter nub.
17. Glow too saturated. **Changed** in the render (it is WeaponCore's `Emissive3` in game).
18. Two studs floating under the barrel (left from the Artemis saddle post). **Removed**.
19. Gun-internal differences from the sheet. **Rejected**: the brief keeps the Artemis gun.

Stack is 0.18 m taller (bore at `Z +0.38`). Sweep still clear from -20 to +20 degrees. Renders: `renders/r01_sheet.png`, `r01_persp.png`, `r01_radome.png`.

## 2026-12-11: Round 2 (critic on round 1)

1. Radome standoff and mount (0.33 m gap on a bare tube). **Changed**: 0.18 m outside the boom line, on a boxy body-coloured bracket with two sensor balls above it.
2. Radome surface (paintable, featureless, centre pin). **Changed**: shell is fixed white `PlasticWhite`; added a seam, two ports and a slot on the band; pin removed.
3. Plate top detail a third of the concept's density, dark fills. **Changed** to tone-on-tone: border seam, tail panel, capsule panels on the diagonals, prow seams, raised triangles and slots, bolts, two plate labels.
4. See-through slot under the gun, no dark mantlet. **Added** a dark belly on the elevation part, round about the trunnion axis (0.58 m radius), over the saddle ridge.
5. Gear reads as a plain band, plate too tall and black, pegs. **Changed**: 100 teeth 3.5 cm deep with lighter crowns, 2.60 m across; turning plate 0.13 m, dark grey, 2.44 m, so the teeth show from above; low dome bolts in the plate colour.
6. Pedestal foot band too wide and black. **Changed** to a 0.05 m grey lip.
7. Rust-streaked inner walls of the drum slot. **Rejected**: that is the Artemis's own scorch material (`ExhaustPipe`) on the gun the brief keeps; owner's call.
8. Stance 0.15 m low. **Changed**: pedestal 1.02 m, ring stack 0.39 m; drum bottom 1.87 m above the mount face (concept 1.88 to 1.91), bore at `Z +0.43`.
9. Radome size and station. **Changed** to 1.65 m, face 0.55 m ahead of the drum front (two critics measured the Aryx turret's at 1.65 to 1.8 m).
10. Pedestal outline in the top view (wide front and rear flats). **Compromise**: front and rear flats 1.6 m, side flats 1.24 m (top view 2.2 m, front view 1.2 m).
11. Plate nose too narrow. **Fixed**: outline tip 1.50 m.
12. Plate octagon 0.08 m too far forward, hard vertices. **Shifted**; vertices not rounded yet.
13. Pads not inset. Not changed yet.
14, 15, 17, 20. Head side face, top sensor, fan pods, the gun itself. **Rejected**: Artemis parts the brief keeps.
16. Labels faint. **Changed**: larger pedestal lettering, labels on the plate.
18, 19. Side-view lighting, radome segments. **Changed** in the render; radome already 32 segments.

Found while checking: `recalc_face_normals` had turned the wide 15 mm prow panel inside out (it would be invisible in game). Slab winding is now set by the builder (`ccw_about`) and those meshes skip the recalc.

Sweep clear from -20 to +20 degrees. Renders: `renders/r02_sheet.png`, `r02_persp.png`, `r02_radome.png`.

## 2026-12-11: Round 3 (critic on round 2)

The critic measured plate length, width, thickness, shoulder, pedestal height, bore height and glow colour within 0.1 m (or a few RGB points) of the sheet, so its list is surface build-up and the radome's fit.

1. Radome mount a bare box. **Rebuilt**: bolted base plate on the right drum half, a stub arm with a gusset leaving the drum radially, a bolted flange on the radome's drum; gap to the boom line 0.22 m.
2. Deck relief too faint (1 cm hairlines, nested rectangles). **Changed**: lines 2 cm in the darker paint; border loop and second prow seam dropped; one 1.4 m raised strip and a larger raised triangle per prow side, a round port, dark slots at the pedestal foot.
3. Pads read as stickers. **Changed**: pads start at the edge band and stop 0.09 m below the top, framed on three sides so they sit inset, with a protruding foot block down to the underside. Not cut into the mesh (stage 2 can, with the collision).
4. Pedestal foot. **Changed** to a dark 0.08 m channel strip, slots on the four flats, corner gusset feet.
5. Radome shell tone. Already fixed white (`PlasticWhite`); render tint warmed.
6. Sensor pods. **Changed** the two balls to two dark forward-facing lens pods side by side on the mount arm.
7. Gear and flange. **Changed**: steel teeth 0.12 m tall caged between two dark rims; turning plate 2.54 m with 16 dome bolts on top and 16 on its rim.
8. Razor edges. **Changed**: plate and pedestal edges rounded at 25 mm with three facets.
9. Pedestal panels. Covered by the 2 cm lines.
10. Radome face. **Changed**: recessed 3 cm behind a 1.5 cm lip. Ring groove not added.
11. Radome height. **Raised** to 0.33 m above the bore.
12. Radome roundness. **Changed** to 48 segments.
13. Paint tone. Render paint desaturated.
14. Side flat 0.25 m short. **Extended** forward to 1.96 m. Pedestal foot width left (the sheet's views disagree).
15. Front frame clipped the radome. **Widened**.

Also added from round 2's list: plate outline vertices rounded (0.07 m), pedestal corner feet.

Found by the new `tools/check_winding.py` (signed volume of every closed part): the mount arm and base plate came out inside out, because `recalc_face_normals` reads stale normals after `bm.transform`. The recalc is now off for every Anubis mesh; `loft_loops` sets the winding from the shell's signed volume. 212 closed parts, none inside out. Sweep clear from -20 to +20 degrees.

Renders: `renders/r03_sheet.png`, `r03_persp.png`, `r03_radome.png`.

## 2026-12-11: Round 4 (critic on round 3)

The critic put the silhouette within about 5% in all three views; its list is surface detail, the gear band's tone and the radome.

1. Prow deck layout unlike the sheet. **Re-laid**: nose-cap cross seam, one inboard seam per side, a triangular pocket and a handle-slot pocket per side (dark fill inside a raised rim), three bolts; the round ports are gone.
2. Prow side faces and nose bare. **Added** a raised step, a triangular pocket, a nose-cap seam and bolts on each sloping side; a raised block with a pocket on the nose.
3. Gear band too bright. **Changed**: teeth very dark on black roots, black race, very dark turning plate 2.50 m across with taller top bolts; the rim lugs round 3 added are gone.
4. Radome plain. **Added** a seam ring at the cone/drum break, eight radial cone seams, a dark bezel with eight bolts round the 0.83 m face, rings round the two side ports.
5. Radome too far back and its mount weak. **Moved** 0.45 m forward (face 1.00 m ahead of the drum front); arm 0.40 m square with a bigger gusset, base plate and flange, leaving the drum 33° forward of square; lens pods longer and in the body paint.
6. Pedestal foot. **Added** a low painted kerb outside the dark channel, wedge feet at the corners, slots lifted onto the kerb.
7. Pedestal panels. **Changed**: dark washers under the bolts, a handle slot per panel, diagonal panels mirrored so their notches face the front and rear flats, lettering 25% larger.
8. Pads. **Added** four bolts each.
9. Line weight. **Settled** at 14 mm in the darker paint (rounds 2 and 3 asked for 1 cm, then 2 to 3 cm).

Rejected: differences inside the gun (muzzle, breech, fans, top sensor) and the rust-streaked slot walls, because the brief keeps the Artemis gun (the streaks are its own `ExhaustPipe` material: a question for the owner); a narrower pedestal foot and a thinner plate (the sheet's own views disagree); a sight tube along the gunhouse top (not on the sheet's top view); trimming the plate to the cell grid (owner's call in stage 2).

313 closed parts, none inside out. Sweep clear from -20 to +20 degrees. Top view frame widened to show the whole radome. Renders: `renders/r04_sheet.png`, `r04_persp.png`, `r04_radome.png`.

## 2026-12-11: Round 5 (critic on round 4)

The critic measured nine proportions (plate length and width, muzzle overhang, shoulder positions, total height, pedestal height, gear size, prow taper) within 3% of the sheet and the radome's shape and placement matching the Aryx turret. It named three real differences and marked the rest as nitpicks.

1. Radome 10% small (1.8 m wanted). **Not changed**: the critic notes the old screenshots are perspective views; rounds 1 and 2 measured 1.65 to 1.8 m, and the coordinator saw a smaller one as oversized. Left at 1.65 m for the owner.
2. Pedestal too upright in the side view. **Changed** after re-measuring the sheet: foot 3.51 m, top 2.48 m, flanks 27° (were 3.47 m, 2.63 m, 22°).
3. Scope tubes too short. **Changed**: the two tubes now run from their lenses beside the radome 0.9 m back along the drum top, thicker over the last 0.4 m, on two clamps.
4. Pads (nitpick). **Lengthened** on the two diagonals so the three read closer to equal in the side view; the sheet's top and side views disagree on the middle one.
5. Prow corner cuts (nitpick). The critic asked for 0.67 m cuts at 22°; a pixel scan of the sheet gives 0.22 by 0.25 m at about 45°. **Set** to that (was 0.15 by 0.20 m).
6. Pedestal panels: drop the slots (nitpick). **Rejected**: round 4 asked for them.
7. Rear plate corners rounder (nitpick). Left at the 0.07 m radius.
8. Radome face lighter (nitpick). Left: round 4 asked for the dark bezel.
9. Gear teeth not visible from above (nitpick). **Changed**: teeth 6 cm deep out to 2.62 m, upper rim and turning plate (2.47 m) stop at the tooth roots.

317 closed parts, none inside out. Sweep clear from -20 to +20 degrees. Renders: `renders/r05_sheet.png`, `r05_persp.png`, `r05_radome.png`.

## 2026-12-11: Round 6 (critic on round 5)

The critic measured plate length, width and thickness, the axis position, bore height, drum base height and pedestal height within 1% of the sheet, every break point of the plate outline within 1%, and the radome's station, offset, face size and height matching the Aryx turret. One real difference; the rest marked as nitpicks.

1. Radome too long for its diameter (0.75 against the old one's 0.58) and its diameter short. **Changed** after checking the old side view (about 0.6): 1.75 m across, 1.05 m long (drum 0.56 m, cone 0.49 m), face 0.88 m; front face station kept; mount arm now leaves the drum 40° forward of square to meet the shorter drum. Four of six critics asked for 1.75 to 1.85 m.
2. Pedestal flanks 27° against 24° (nitpick). Left: round 5's critic measured 29°, my scan 27°.
3. Gear ring 5% wide in the side view (nitpick). Left: the sheet's top view draws it 2.67 m and its side view 2.5 m; the model is 2.62 m so the teeth show from above.
4. Pedestal narrower in the front view (nitpick). Left: the sheet's top and front views disagree; the model follows the top view.
5. Diagonal pads charcoal, centre pad mid-grey (nitpick). **Changed**: diagonal pads and their foot blocks in the very dark paint.
6. Long inset on the prow's side face (nitpick). Left: round 4 asked for it.
7. Radome seams bold (nitpick). **Thinned** to 8 mm.
8. Plate side bevel in the front view (nitpick). Left: the top view agrees with the model.

The critic also notes the sheet's front view draws the gun about 20% wider against the plate than the Artemis is; the brief keeps the Artemis, so that stays.

317 closed parts, none inside out. Sweep clear from -20 to +20 degrees. Renders: `renders/r06_sheet.png`, `r06_persp.png`, `r06_radome.png`.

## 2026-12-11: Round 7 (critic on round 6): no changes, loop ended

The critic measured the plate, pedestal height and top, gear ring, bore height, overall height and the radome's station, height and face within 5% of the references. Its two real items both contradict earlier rounds, so nothing was changed:

1. Pedestal too wide in the front and top views (flanks 25° against 19°). The sheet's front view draws the foot 3.04 m and its side view 3.51 m; rounds 5 and 6 called this the sheet disagreeing with itself. An owner's call: the pedestal can take a narrower foot across the plate than along it.
2. Radome too short (0.60 length to diameter against 0.73). Round 6 measured the old one at 0.58 and asked for this shortening; my own reading of the old side view is about 0.6.

Nitpicks, not changed: asymmetric front and rear flanks; diagonal pads as light panels (the sheet's top and side views disagree); pedestal panel slots and filled prow triangles (round 4 asked for both); rounder plate corners; gear ring tone (rounds 3 and 4 swung it both ways); a heavier radome bracket.

Rounds 5 to 7 found three, one and no new real differences. `keen_check.py` on the round 6 model: all rows pass except two warnings, smooth shading under 35° (75%, band 83 to 99) and decal cover (92%), the second from the Artemis's own decals.

Final renders at 160 px/m: `renders/final_top.png`, `final_side.png`, `final_front.png`, `final_persp.png`, `final_radome.png`, `final_sheet.png`.

## 2026-12-12: Stage 1b, job 1: where the gun meets the base

The owner reviewed the stage 1 renders: overall shape approved, 3 x 2 x 5 footprint settled, base detail to be redone as decals from a new base-only sheet (`concept-sheet-base-only.png`), and "show me up close where it will hit the turning plate".

`tools/render_contact.py` (numbers in `contact/contact.json`, sheets by `tools/compose_contact.py`):

- Clear up to 23.2 degrees. At **23.3 degrees** the breech's underside (`Breech_DorsalCore`) meets the turning plate's top, 0.9 m behind the turning axis.
- At 45 degrees the breech's rear end is 1.07 m below the turning plate's top and 1.58 m behind the axis: past the plate's edge (1.24 m) and the gear ring (1.32 m), 0.68 m into the pedestal.
- A slot through the turning plate alone (it turns with the gun) reaches about 29 degrees; below it sit the bearing race, gear ring and pedestal, which do not turn, so a pit in them would only line up at one heading.
- Reaching 45 degrees at every heading needs the gun 0.78 m higher.

Images: `contact/contact_sheet.png` (20, 23.3 and 45 degrees, side and three-quarter, turret cut away on the gun's left), `contact/contact_pit_sheet.png` (the pit at 45 degrees), and the single frames beside them.

## 2026-12-12: Stage 1b, job 2, base round 1: the base rebuilt as decals

The owner's correction: "You added layers and layers of flat 3d panels when they should have just been decal seams that followed the concept art... I want minimal 3d panels, maximize the use of seam decals." The base is rebuilt from `concept-sheet-base-only.png` (2720 x 1530 px, 147.1 px/m, measured by pixel scan).

What changed:

- **All stacked slabs are gone.** The whole model went from 317 closed parts to 105. Panel outlines and seams are Atlas4 panel-line decals (16 mm wide, mitred), bolts are Atlas3 sunken-bolt decals, slots are Atlas3 pill and long-slot decals, "AZIMUTH DRIVE" is TextAtlas lettering. All sit 1.5 mm off the surface, none stacked. New module `builders/decals.py`.
- **Plate** (`builders/build_plate.py`): outline re-measured from the new sheet (7.94 m long, 4.46 m wide at the side flats, thickness 0.40 m, was 0.46 m; prow thins to 0.30 m). Skirt faces are flat planes (each deck corner is where two skirt planes meet the deck). Real geometry: the outline, the sloping skirt with rounded corners, six dark pads sunk 22 mm into the skirt and the dark channel around the pedestal's foot sunk 20 mm into the deck (one boolean on the plate; the cutter `Helper_PadCutter` sits outside the Main collection).
- **Pedestal** (`builders/build_base.py`): one eight-sided frustum, foot 3.45 m long by 3.20 m wide, top 2.62 m by 2.60 m, flanks 15.5 degrees at the sides and 21 degrees front and back (the sheet: 16.8 and 22.7). Its only other geometry is four latch wedges. The foot is one setting: `ANUBIS_PEDESTAL` (`common.PEDESTAL`), a key of `build_base.PEDESTALS`.
- **Toothed ring and drive:** 100 teeth on a dark rim, a bolted flange on top that stops at the tooth roots, and inside it the drive from the sheet's top view: hub, C-plate, motor, two 12-tooth pinions, a bracket pad. All of the drive sits under the turning plate (below z -0.765 m), so it cannot stand above the flange as the sheet's side view draws it.

Hidden once the turret sits on the base: everything inside the ring (hub, C-plate, motor, pinions, pad, the flange's bolts and the recess floor). The turning plate (radius 1.235 m) covers it; only the teeth and the ring's outer faces show.

Checks: 105 closed parts, none inside out; sweep clear from -20 to +20 degrees. Base tris 16,536 (turret 21,784, gun 17,322).

Renders (base alone): `renders/b01_sheet.png`, `b01_persp.png`, `b01_deck.png`, `b01_pedestal.png`, `b01_drive.png`.

Critic on round 1 (fresh, shown both sheets, these renders and the owner's words): no panel, seam or bolt on the plate or pedestal reads as a raised slab any more. Its real items, for round 2:

1. Prow centre panel is a bottle shape; the sheet's seams run parallel to the prow's edges with only a small jog.
2. The black pill slots are much heavier than the sheet's thin grey ticks; the slots at the top of the diagonal pedestal panels are not on the sheet.
3. The foot channel is about twice too wide and too dark.
4. Plate edge: the vertical lip is a third of the thickness (sheet 10 to 15%), pads fill 54% of the skirt height (sheet 73%).
5. Latches are solid wedges; the sheet draws small hollow clasps, and none at the rear in the top view.
6. Drive: tones inverted (white hub and motor on a black ring; the sheet is mid-grey), hub reads as flat discs, pinion caps and the pad's button faceted.
7. Rear block panel too thin; bolts read as glossy domes and a third too big; second "AZIMUTH DRIVE" label not on the sheet.

Sheet against itself: its top view shows dark pads on the two side flats only and light outlined panels on the four diagonals; its side and front views show dark pads on the diagonals too. The model follows the side and front views.

## 2026-12-12: Stage 1b, job 2, base round 2: drive removed, ring as a disc with a decal band

Owner, by mail during round 1: "I don't need all of those motor and gear details on top, no one is going to see those parts underneath the gun body"; "the gear ring should use a decal around a simple disc, not hundreds of small teeth models. The panel seams still are very lacking in detail compared to the concept art. also note the concept art is not to scale, it was AI generated."

What changed:

- **Drive removed.** Everything inside the ring (hub, C-plate, motor, pinions, pad, flange bolts) is gone; the ring is one plain 96-sided disc with a plain cap and a 3 cm race under the turning plate. Base triangles 16,536 to 7,860; the model's closed parts 105 to 76. `renders/b02_cap_check.png` shows the whole turret from above and from a low three-quarter angle at 20 down and 45 up: nothing missing or see-through.
- **Ring teeth are a decal.** The vanilla Atlas4 cell 6 (a band of raised square blocks, eight per repeat) on `Atlas4_Darker`, wrapped round the disc's rim and laid on the part of its top that shows round the turning plate. The owner confirmed this cell. Next-best candidates looked at: Decals_Atlas_A_01 cell 36 (a zipper strip) and Atlas4 cell 1 (recessed trapezoid pockets).
- **Sheets are not to scale.** Pixel measurements are no longer targets; sizes are set by the 3 x 2 x 5 footprint, the Artemis gun and what looks right.
- **Softer plate.** Corner radius 0.14 m in five segments, rim bevel 0.04 m in three, vertical lip 0.115 to 0.06 m.
- **Seams.** A denser pass over the deck, prow, skirt and every pedestal face; channel round the foot 0.20 to 0.12 m wide; the latch wedges became two low hollow clasps at the front only; bolts smaller.

Checks: 76 closed parts, none inside out; sweep clear from -20 to +22.5 degrees.

Critic on round 2 (fresh): outlines now read as surface marks, not slabs. Its real items: the pale Atlas3 pocket pieces (long bar, wedge, channel pocket, pill pocket) read as embossed slabs or lenses; seams faint; ring teeth too coarse; black slots read as holes.

Renders: `renders/b02_sheet.png`, `b02_persp.png`, `b02_deck.png`, `b02_pedestal.png`, `b02_drive.png`, `b02_ring.png`, `b02_rear.png`, `b02_cap_check.png`.

## 2026-12-12: Stage 1b, job 2, base round 3: outline marks only

- Every pale pocket piece and black slot is replaced by thin dark outline marks (`Decals.loop`, `tick`, `outlined_slot`), small bolts and stencil text. The panel line is cropped to the dark core of Atlas4 cell 3.
- Ring: 192 teeth (two per segment), the band's rails cropped off, a wider band on the top; ring radius 1.31 to 1.34 m and the pedestal head grown to match, so the disc does not overhang.
- Clasps lower, slimmer and darker; the prow's long seams close in with one small step; nose and tail skirts get a trapezoid outline with ticks; rear block gets a stepped cross seam and bolted hatch corners; front pedestal face gets a double outline, a waist seam and a "TRAVERSE LOCK" strip; a belt seam round the pedestal's foot and a lip line outside the channel.
- The model now follows the sheet's top view for the skirt pads: a sunk dark pad on the two side flats only, outlined panels on the four diagonals (the sheet's side and front views show dark pads on the diagonals too).

Could not be done as decals, and why:

- The slight value change between a panel and its inset sub-panel: a decal can only add a mark, and the vanilla atlases have no flat tint piece that tiles; it would need separate faces with another material, which is geometry.
- Wear and scratch blotches: they come from the vanilla paint texture, not from the model.
- Flatter bolt heads: the vanilla Atlas3 bolt is a domed head in a counterbore; no flatter vanilla bolt was found.

Real geometry left on the base: the plate's outline and sloping skirt, the two sunk side pads, the channel round the foot, the pedestal's eight planes, two clasps and the ring disc.

Renders: `renders/b03_sheet.png`, `b03_persp.png`, `b03_deck.png`, `b03_pedestal.png`, `b03_drive.png`, `b03_ring.png`, `b03_rear.png`.

## 2026-12-12: Versions A and B, round 1

Owner, 2026-12-12: "For now, Option 3 [45 up like the old Apollo]. I actually don't mind if it clips through the bottom some at severe angles... I think we could look at an alternative version where the octagonal pedestal is turned into a cone shape, has that cutout and the pedestal has the toothed ring below it and rotates on the footplate. This would not work with the elongated front/back pedestal sides though. I want to compare both".

One setting picks the design: `ANUBIS_VERSION` (`common.VERSION`), A by default. `ANUBIS_RISER` sets A's raise, `ANUBIS_PEDESTAL` A's foot variant, `ANUBIS_BLEND` where the .blend is saved.

**The breech pit (both versions).** Above about 26 degrees the gun's rear end swings down through the drum's floor, the saddle and the turning plate. `builders/breech_pit.py` measures what the gun sweeps from level to 45 degrees (points every 4 cm along every edge of the elevation part, one degree steps), takes the lower convex hull plus 5 cm, and cuts that pit, as wide as the channel between the drum halves, through the saddle, the turning plate and the collar or cone (booleans; cutter `Helper_PitCutter` outside Main) and through the drum's floor (`carve_pit`: the Artemis drum mesh is not closed, so it is split along the pit's planes and the faces inside are deleted; that cut is left open and needs caps before the freeze). The pit turns with the gun, so it lines up at every heading.

**Version A: fixed eight-sided pedestal, gun raised.** What was raised: the turning plate now stands on a round painted collar (`Az_Collar`, radius 1.235 m, the plate's own) between the fixed ring and the dark bolted plate; drum, cheeks, gun and radome ride up unchanged. The pit stops 2 cm above the fixed ring. Raise needed at 45 degrees, measured the same way as the pit:

| Raise | Fixed parts clear up to | At 45 degrees up |
|---|---|---|
| 0 | 27 degrees | 0.73 m into the ring's rim, 0.65 m into the pedestal |
| 0.40 m | 38 degrees | 0.33 m into the ring's rim, 0.25 m into the pedestal top |
| 0.50 m | 40 degrees | 0.23 m into the ring's rim, 0.15 m into the pedestal top |
| 0.66 m | 43 degrees | the rear cap dips up to 0.07 m into the ring's top band, under itself; pedestal and race clear |
| 0.75 m | 45 degrees | nothing clips |

0.656 m clears the pedestal with every foot variant and the race under the collar; the ring's rim (radius 1.34 m, the visible tooth band) needs 0.728 m. A is built at 0.66 m (overall height at rest 4.80 m; the block is 5.00 m); 0.75 m (4.89 m) is the no-clip raise. The earlier 0.78 m figure treated the turning plate as solid; the pit removes that. Sweep with the fixed base tried at 8 headings, -20 to +45 degrees in 2.5 degree steps: at 0.66 m clear to 42.5, at 45 only the rear cap against the ring's top band and the pit floor (1.4 cm); at 0.75 m clear throughout.

**Version B: round cone that turns with the gun.** The fixed part is the footplate and a toothed ring on it (radius 1.70 m, 0.23 m high, 240 teeth, the same Atlas4 cell 6 band, in the same sunk channel). On it turns a cone (`Az_Cone`, radius 1.595 m at the foot to 1.235 m under the dark plate, 1.09 m high, flank 18 degrees) that carries the pedestal's panels as decals laid facet by facet (`builders/revolved.py`, `builders/panels.py`): the "AZIMUTH DRIVE" panel on the front, notched panels on the sides, stepped panels beside the pit. The gun stays at its low height (overall height at rest 4.14 m). The pit runs down the cone's rear to 0.10 m above its foot and is open to the rear; at 45 degrees the rear cap stands about 5 cm proud of the cone's flank, 0.17 m above the ring. No clasps (they would bridge a turning part and a fixed one); "TRAVERSE LOCK" stays as a label at the cone's foot. No stretched foot. Sweep at 8 headings, -20 to +45 degrees: clear throughout.

What B does to the block:

- WeaponCore parts: the main model shrinks to the footplate and ring; the cone joins the azimuth subpart (`subpart_AnubisAzimuth`) with the drum, booms and radome. Nothing changes in the part definition: same azimuth and elevation subparts, same muzzle.
- Collision: turret subparts get no collision of their own (se-dev-blender, weapons-turrets: "put collision on the base"), so the main model's collision must cover the cone. A round cone looks the same at every heading, so a fixed cone-shaped hull does it; the pit gets no collision hole.
- Conveyor port and control panel empties belong on the main model, as on the pack's other turrets, so in B they can only go on the footplate (the rear block's deck or skirt, or the mount face underneath). In A they can go on a pedestal face.
- The "AZIMUTH DRIVE" panel and the panel marks turn with the gun in B, so the front panel always faces the muzzle. Build stages and LODs: the cone needs its place in the azimuth subpart's LODs; build stages of the main model show only the footplate and ring.

Triangles: A base 8,452, turning parts 23,223; B base 7,874, turning parts 22,905; gun 17,322 in both. Closed parts none inside out (A 75, B 68).

Critics (one fresh critic per version, both sheets, the version's renders, the owner's words): no stacked slabs left on either. Version A: lines about half again too heavy and all one weight; full double frames on the pedestal's diagonal faces and the collar where the sheet has one line with a partial echo; collar panels all alike; no seam along the top of the plate's bevel; prow field and rear block plainer than the sheet; a slot mark crossing a panel line on two diagonal skirt panels; teeth leaning on the ring's top band. Version B: the pit reads as a raw box cut when the gun is off (no frame, plain walls); the deck round the ring is the emptiest area (no radial seams or shoulder panels); the circle line on the deck shows its segments; a paint tile step down the middle of a cone side panel; the same slot mark fault. Both verdicts: more work needed. These go into round 2.

Renders: `renders/ab1_compare.png` (A at 0.66 m, A at 0.75 m, B: side, front, top and three-quarter at rest, side and two rear views at 45 degrees up), `ab1_A_*.png`, `ab1_A75_*.png`, `ab1_B_*.png` (persp, side45, behind45, rear45), and the bases with their turning plate: `vA1_sheet.png`, `vA1_persp.png`, `vA1_deck.png`, `vA1_pedestal.png`, `vA1_ring.png`, `vA1_rear.png`, `vA1_drive.png` and the same with `vB1_`.

## 2026-12-12: Version A dropped; version C (stretched pedestal, low gun) against B

The owner saw `ab1_compare.png` and dropped version A (2026-12-12): "that looks like utter trash"; "B looks good, I want to compare that to the original idea with the elongated octagonal base with clipping accepted at 45 degrees". A stays as a setting only; `ANUBIS_VERSION` now defaults to B. Standing rule from the same message: one rough preview render and the owner's go before building out any option that changes the turret's look.

**Version C** (`ANUBIS_VERSION=C`): the gun at its original low height (no collar, overall height at rest 4.14 m) on the fixed eight-sided pedestal with a stretched foot (`ANUBIS_PEDESTAL`, `long410` by default). The pit is still cut through what turns with the gun (saddle, turning plate, drum floor) and stops 2 cm above the fixed ring, so only the clipping into the fixed ring and pedestal is left, uncut and unhidden. Built from the round 3 base as it stands: no new seam work, no critic round, no sweep or winding check.

| Foot (`ANUBIS_PEDESTAL`) | Length x width | Flank front and back | Flank sides | Rear deck left behind the foot |
|---|---|---|---|---|
| `sheet` (unstretched) | 3.60 x 3.34 m | 21.7 degrees | 16.0 degrees | 0.72 m |
| `long380` | 3.80 x 3.10 m | 26.1 degrees | 10.0 degrees | 0.62 m |
| `long410` | 4.10 x 3.00 m | 32.2 degrees | 7.4 degrees | 0.47 m |
| `long440` | 4.40 x 2.90 m | 37.5 degrees | 4.8 degrees | 0.32 m |

Flank angles are from upright. The pedestal head (under the ring) is the same in all of them, so the stretch changes only the foot. The tail hatch decal is left off when less than 0.50 m of rear deck remains (`long410`, `long440`), and the longer the foot, the further its front runs onto the sloping prow deck.

**Clipping in C** (points every 4 cm along the gun's edges, ray cast down onto the fixed parts): the gun's rear end first touches the fixed ring at 28 degrees up, at every heading. At 45 degrees it is through the 0.23 m ring and 0.54 m into the pedestal head with the turret facing forward, 0.53 m at 45 degrees, 0.52 m facing 90 degrees to the side; it never reaches the footplate. The numbers are the same for all three stretches, because the clipping is at the head. B clips nothing from -20 to +45 degrees at 8 headings (round 1 sweep).

`tools/render_compare.py` takes `--heading` (turns the turret and the cameras with it); `tools/compose_compare.py` now reads a sheet description (blocks of labelled rows). Sheet: `renders/cb1_compare.png` (C at three stretches and B at rest: side, front, top, three-quarter; C `long410` and B at 45 degrees up from the side, directly behind and rear three-quarter, facing forward and facing 90 degrees to the side; nothing marked). Blends: `AnubisTurret_B.blend`, `AnubisTurret_C.blend` beside `AnubisTurret.blend` in the reference folder.

The round 2 seam work (thinner lines, partial echoes, deck corner seams, rear block split, pit frame, ring band fan, cone UVs, the diagonal skirt slot's mirror fix) was not reviewed and is not in the builders; it is parked as `C:\Users\blayl\source\reference\GVK_Weapons\anubis-turret\parked-round2-seams.patch` (against commit 097f521) for whichever version the owner picks.

## 2026-12-12: Owner picks B; the pit's cutter fixed, cone widened, ring tucked under

The owner picked the turning cone (2026-12-12): "go with the turning cone. Also looks like you messed up the 90 degree turned view. The cone didn't turn with the gun, I think your subparts are messed up. Anyway, I want the cone to be a little wider at the base. The gear is too thick and huge, I'd like it to be tucked up underneath the bottom of the cone, and the cone can come further out just shy of the dark grey ring under it on the footplate". Versions A and C are dropped; B is the Anubis.

**The 90 degree view.** The cone (`Az_Cone`), its decals and the turning plate were children of the azimuth empty all along, and only the footplate, ring and their decals were on the base. The fault was the pit: `Helper_PitCutter`, the object the cone's, plate's and saddle's boolean modifiers cut with, was linked without a parent, so it stayed on the base. With the turret turned in the scene the cone turned but the pit stayed at the footplate's rear, and the gun's rear end went through the uncut cone (from 25 degrees up at headings 90, 180 and 270). The cameras of `cb1_compare.png` turned with the gun as well, which hid the cone's own turn. `cut_pit` now parents the cutter to the azimuth empty. The old sweep check missed it because it turned a copy of the base under a still turret; `tools/sweep_check.py --headings N` now turns the azimuth empty itself and evaluates every mesh again at each heading (on the old build it reports the hits above; on the new one it is clear). So the "B clips nothing at 8 headings" line under round 1 and in the C comparison held for the export pose (heading 0) only.

**Cone and ring.** Cone foot radius 1.68 m (was 1.595), 2 cm short of the dark channel's old inner edge; the channel now shows from the cone's foot to 1.82 m. The foot comes down to 9 cm above the deck (was 25 cm), so the flank is 19.6 degrees from upright (was 18). The ring is a band 1.60 m in radius and 8 cm tall (was 1.70 m and 22 cm), 8 cm in under the cone's foot with a 1 cm gap above it, 200 teeth 5 cm apart on the same Atlas4 cell 6 band (7.5 cm tall); its top is hidden, so the top band is gone. The pit's outline is carried out past the cone's foot so no wall is left behind it. Sweep -20 to +45 degrees in 2.5 degree steps at 8 real headings: clear. Winding: 67 closed parts, none inside out. Triangles: base 5,918, turning parts 22,905, gun 17,322.

`tools/render_turning.py` renders the proof with cameras that never move. Sheet: `renders/t1_turning.png` (turret at 0, 45, 90 and 135 degrees from above, three-quarter, from behind with the gun 45 degrees up, and the cone alone; then the cone and ring at rest from the side, front, three-quarter and a low close-up of the ring under the cone's edge).

## 2026-12-12: Seam lines redone to the skill's panel-line rules; pods removed, sensor moved and doubled, radome bracket shortened

The owner, working directly in the workspace chat from here on (2026-12-12): "Delete those two large barrel scope things you added next to the radome. Then take the original artemis sensor scope pair and move that to the other side of the body and double their size. Then shorten radome bracket some so it doesn't stick out so far. Also your footplate seams look kinda trash still, and they are way overcomplicated with unnecessary short thinner lines everywhere. Are you even following the /se-dev-blender skill when making those seam lines? Also why do all of the seam line panels on the pedestal cone have doubled lines?"

**What was wrong.** The footplate and cone lines did not follow se-dev-blender's panel-line rules (`references/keen-style/panel-lines-bolts.md`, `references/design-detailing.md`). They had short ticks and dashes (the skill: "Draw long unbroken strokes, never dashes"), a second, thinner line weight (Keen uses one, 13 to 23 mm), a doubled outline on every cone panel (the skill: "Double a line only as an accent"; the doubles were copied from a reading of the AI concept sheet), lines that ended in mid-air, and far more line per face than Keen's 2 to 3 m per square metre on a lined face. The critic rounds had been briefed to ask for more density, which pushed the same way. The dense rounds (`f0` to `f2`) are deleted and were never committed.

**The rules now in the builders** (`decals.py`): one line weight, 16 mm (`SEAM_W`; `THIN_W` is the same value and stays only for the dropped versions' builders); corners turn in 22.5 degree facets starting 55 mm before the corner (`faceted`); a line that ends on another line ends in a point on that line's centre (`seam(..., tips=...)`); no ticks, no dashes, no doubles.

**Footplate** (`build_plate.py`): one border line 85 mm in from the deck's edge, ending on the dark channel's rim where the channel cuts it; two cross lines on the prow, each ending pointed on the border; two bolted hatches (ACCESS 01 on the prow, read from the nose; POWER 02 on the rear block, read from the rear), each one outline, four corner bolts and a 30 mm stencil; one outline on each prow side, diagonal and tail face of the skirt. The nose, the block sides and the side flats are plain. The slots, traverse scale, corner seams and the other labels are gone.

**Cone** (`panels.py`, `build_azimuth.py`): five panels (front, two sides, two rear quarters), each a single outline; the front one keeps AZIMUTH DRIVE and four corner bolts. The belt lines, the upright seams between panels, the TRAVERSE LOCK strip and the bolts beside the pit are gone. The cone's paint UVs now wrap round it (`revolved.wrap_uv`), so the paint no longer steps every 90 degrees.

**Model changes.** The two scope pods beside the radome, their clamps and lenses are deleted. The Artemis sensor pair (`Receiver_Sensor*` and `Receiver_ShinyHardware`) is moved from the right drum half's top to the same spot on the left one and doubled about its base centre (`move_sensor`; the change goes into the mesh data, so the objects keep unit scale): now 0.43 x 0.82 x 0.28 m at x +0.86, y 2.49, standing on z 0.98. The radome sits 0.35 m closer to the drum (`RADOME_INNER_X` -1.12, was -1.47; its outer side at 2.87 m from the centre line, was 3.22), which shortens the arm's visible length from 0.85 m to about 0.57 m. The mount's angle is now worked out from the radome's position (47 degrees forward of the gun's right, was 40). The arm is 0.34 m wide (was 0.40) and the base plate 0.52 m wide (was 0.62) and 0.56 m tall, so the plate stays clear of the channel between the drum halves, its bolts clear of the arm, and its top under the drum's top chamfer (it used to poke above the drum top).

**Checks** on the saved build: height 4.14 m; triangles base 6,140, azimuth 21,737, elevation 17,322. Sweep from -20 to +45 degrees in 2.5 degree steps at 8 real headings: all clear. `check_winding.py`: 59 closed parts, 0 inside out.

Renders: `renders/g1_sheet.png` (base and cone: top, side, front), `g1_persp.png`, `g1_deck.png`, `g1_rear.png`, `g1_pedestal.png`, `g1_ring.png`, `g1w_sheet.png` (whole turret: top, side, front), `g1w_persp.png`, `g1w_radome.png`, `g1w_low.png`, and close-ups `g1_closeup_sensor.png`, `g1_closeup_mount.png`, `g1_closeup_deck.png`, `g1_closeup_cone.png`.

**Deck corners (same day).** The owner marked the nose's and the rear block's corners on the old `f2_sheet.png`: "why are these upper corners so round while at the bottom they are chamfered? make them match better" and "the top is so round but it should be faced more like the 45 degree chamfer below it". Cause: the 45 degree corner cuts in the outline had about the same skirt width as their neighbours, so on the deck's edge they shrank to 5 cm (nose) and 18 cm (rear), and the 14 cm corner rounding swallowed what was left. Now the cuts' skirts are wider (`SKIRT_LEFT`: nose cut 0.43, was 0.34; rear cut 0.33, was 0.26) and their ends are no longer rounded (`FACETS`), only softened by the 4 cm edge bevel every fold gets. The cuts measure 0.29 m on the deck's edge against 0.37 m on the foot at the nose, and 0.32 m against 0.42 m at the rear. Base triangles 5,536. Sweep and winding checks repeated: all clear, 59 closed parts, 0 inside out. The `g1` renders show this state.

The owner on the simplified lines (2026-12-12): "well you kinda went oversimplified but at least that is a better starting point". Detail comes back from here inside the same rules (one weight, long strokes, ends on an edge or a line), with a preview first.

## 2026-12-12: Footplate laid out after the owner's drawing, hard edges, lines to the floor; cone foot wider, radome bracket rebuilt

The owner (2026-12-12), asked where the detail should come back: "I mocked up a drawing I'm going to attach. Green are panel lines (yes they deviate from the prior concept art some), red are bolt decals, blue are various vent/slot decals. This is just for the footplate, we'll address the cone pedestal after". The drawing is `refs/footplate-mockup-2026-12-12.png`; the owner: "note the mockup is not to scale". On the ring: "The ring is slightly too large, and the cone base is slightly too small, it should barely show any grey from the ring from the overhead image". On the turret body: "I want the radome bracket to attach to the back of the radome (right now where you have a round slab on its back) and have it attach to the side of the turret body, where that current long oval vent decal is (remove the decal). Also get rid of those pointless bolt things on the top that will be hidden by the gun body".

On the first build of it (`h1_sheet.png`, `h1_persp.png`): "Ok that is starting to look better. Some of the seams need to be adapted to follow the slopes of the footplate better. Why do all of the seams and stuff at the outer edges stop some arbitrary distance before the bottom? looks terrible like that", then: "most of the bends and edges are too soft. Even the bends in the major 3d footplate features are too soft with large smooth radius bends". The `h2` renders show the state after both.

**Footplate lines** (`build_plate.py`), each item on both sides unless it sits on the centre line:

- Border line 85 mm in from the deck's edge on the prow and round the rear block. A slot lies on the line at the nose (0.36 m), at the tail (0.40 m) and on each prow side (0.30 m); the line steps 7 cm inward round each slot.
- Seam across the neck, from the floor up the skirt, over the fold onto the deck, then back to the channel's rim. Seams at each end of the four corner cuts, likewise from the floor onto the deck. Bolts flank each seam near the fold and near the foot where a flat spot takes them.
- A strip panel along each prow side inside the border, with three bolts; a low bracket with a slot on each prow flank.
- Prow hatch with four slanted corner slots and ACCESS 01. The rear block's hatch (POWER 02) and the prow's cross lines are gone, as in the drawing.
- Two nested brackets, two slots and end bolts on each of the four diagonal faces; a line round each dark pad with two slots on its floor; brackets on the nose and tail faces.

Left out: the drawing's green circle (the channel's rim edge is already there, and a line beside an edge doubles it), and the two bolts at each pad's outer corners. One 16 mm weight, every end on an edge or pointed on another line, no bolt on a seam, nothing stacked.

**Lines follow the slopes and reach the floor.** A line down a skirt face now runs parallel to that face's nearer end edge (its hip), not square to the top fold (`Skirt.hip`, `Fall`), so seams beside a corner and the brackets' returns have the face's own slant. Every skirt line carries on over the skirt's bottom fold and down the upright lip to the top of the lip's 12 mm floor chamfer (`to_floor`); a decal on that chamfer would hang about 1 mm below the block, so the chamfer stays bare.

**Hard edges.** The footplate's corners are no longer rounded (they had a 14 cm radius in five steps), and its folds carry one flat 12 mm chamfer (was a 4 cm round in three steps), on the hips as well (`PLATE_BEVEL`, `PLATE_BEVEL_ANGLE`, `PLATE_SHARP`; `finalize` takes the bevel's angle limit). Keen chamfers a housing's outer corners 8 to 16 mm with one flat face (se-dev-blender `keen-style/edges-layers.md`). The cone's rim chamfer is one 10 mm face (was 12 mm in two steps). A seam's corner is now one straight 45 degree cut starting 40 mm before the corner (`decals.faceted`; it turned in 22.5 degree steps over 55 mm, which read as a round), and a turn under 35 degrees is a plain kink. That holds for the cone's panel outlines too.

**Decals set on the real mesh.** `plate_decals` builds a BVH tree of the evaluated footplate: lines are draped over it (`draped`, `Side.over_folds`), split where they cross a fold (`fold_crossing`, to 0.1 mm) and cut along the fold there (`seam(cuts=...)`), so a line crossing at a slant does not hang over the fold; bolts and slots are snapped to the nearest surface point and normal, and a bolt goes only where the surface round it is one flat piece of its own face (`Side.fits`, `Side.lies_on`). New tool `tools/check_decal_fit.py` reads the saved build and lists every decal face whose corners are not 1.5 mm (within 0.9 mm) off the surface.

**Cone and channel.** Cone foot radius 1.74 m (was 1.68), dark channel 1.78 m (was 1.82): 4 cm of channel shows from above. The toothed ring follows the cone (8 cm in under its foot).

**Radome bracket** (`build_radome_mount`). The old angled arm and base plate are gone. A dark foot plate (0.50 x 0.36 m, four bolts) sits on the right drum half 15 degrees forward of the gun's right, where the Artemis's long oval vent decal was; that decal, two panel bolts and the piece of the ring seam under the plate are deleted (`clear_decals_under`). A 0.24 m square beam runs straight out from the plate, turns forward through a cut elbow and ends on the round plate on the radome's back (four bolts). The drum's radius at that height is 1.245 m (the code had 1.12).

**Turning plate.** Its 16 top bolts are removed; the drum covers them.

**Checks** on the saved build: height 4.14 m; triangles base 4,434, azimuth 20,331, elevation 17,322. Sweep from -20 to +45 degrees in 2.5 degree steps at 8 real headings: all clear. `check_winding.py`: 47 closed parts, 0 inside out. `check_decal_fit.py`: 410 footplate decal faces, 0 off the surface.

Renders: `renders/h2_sheet.png` (base and cone: top, side, front), `h2_persp.png`, `h2_deck.png`, `h2_rear.png`, `h2_pedestal.png`, `h2_ring.png`, `h2_drive.png`, `h2w_sheet.png` (whole turret), `h2w_persp.png`, `h2w_radome.png`, `h2w_low.png`, close-ups `h2_closeup_neck.png`, `h2_closeup_nose.png`, `h2_closeup_rearblock.png`, `h2_closeup_diag.png`, `h2_closeup_pad.png`, and of the radome bracket `h1_closeup_mount.png`, `h1_closeup_mount_top.png`. `h1_sheet.png` and `h1_persp.png` are the first build the owner commented on (soft edges, lines short of the floor). The cone's lines wait for the owner's next drawing.

## 2026-12-12: Footplate with even 45 degree sides, full-width corner faces, sharp seam corners and boxed slots

The owner on the `h2` build (2026-12-12): "Some of those outer edge corners seem a bit forced at the wrong angles". Asked which lines (diagram `renders/h2_diagram_skirt_lines.png`): "none of those, but also all of those because they are all impacted by the 3d geometry of all of the corners angling in different directions and chamfers too wide". Shown a preview with every side at 45 degrees and 9 mm edge chamfers beside the `h2` state (`renders/h3_compare_h2.png`, `h3_*`), the owner picked the even slopes with the edge chamfers left as they were, and added: "but still I want some of the larger slope corner angles adjusted, see not-to-scale mark up. red lines are major edges, and green are seams. I don't want all of those 45 degree chamfer corners on the seams that you added. Also you routed some of the seams around the wrong sides of the vent decals." The markup is `refs/footplate-markup-2-2026-12-12.png`.

**Shape** (`build_plate.py`). Every skirt face is 0.34 m wide seen from above at the plate's full height (`SKIRT`), so every face slopes 45 degrees and every corner edge halves its corner; the nine different widths are gone. The two 45 degree corner cuts lie flatter (`CUT_SKIRT`: nose 0.45 m, rear 0.48 m, the skirt's width over the cosine of the corner's turn), so their side edges run square to the cut and the face keeps its width from the floor to the deck, as the markup's red lines show. The fold chamfers stay 12 mm back from the fold on each face (about 22 mm across a 45 degree fold).

**Seams.**

- Corners are sharp: no cut where a line turns (`decals.faceted` is no longer used on the footplate; the cone's panel outlines turn sharp too, `panels.CORNER` 0). The hatch keeps its four cut corners, which the first drawing shows with a slot across each.
- A slot on a border line now lies just inside the line, and the border runs straight past on the slot's outer side; a second line boxes the slot in on the deck's side, leaving the border at 45 degrees and coming back to it (`boxed_slot`). Before, the border itself stepped round the slot's inner side and left it open to the edge. Slots: 0.30 m on each prow side and at the nose, 0.40 m at the tail.
- The seams beside a corner face run parallel to its side edges on the skirt and bend on the deck to the border's corner (`cross_seam(corner=...)`), where they end pointed.
- Bracket legs: straight down the slope on the nose and tail faces; on each prow flank the nose end goes straight down and the neck end slants down toward the neck at 45 degrees, with the slot under it; on the four diagonal faces the legs stay parallel to the face's end edges.

**Checks** on the saved build: height 4.14 m; triangles base 4,346, azimuth 20,233, elevation 17,322. Sweep from -20 to +45 degrees in 2.5 degree steps at 8 real headings: all clear. `check_winding.py`: 47 closed parts, 0 inside out. `check_decal_fit.py`: 370 footplate decal faces, 0 off the surface.

Renders: `renders/h5_sheet.png`, `h5_persp.png`, `h5_deck.png`, `h5_rear.png`, `h5_pedestal.png`, `h5_ring.png`, `h5_drive.png`, `h5w_sheet.png`, `h5w_persp.png`, `h5w_radome.png`, `h5w_low.png`, close-ups `h5_closeup_neck.png`, `h5_closeup_nose.png`, `h5_closeup_rearblock.png`, `h5_closeup_diag.png`, `h5_closeup_pad.png`. `h4_*` is the same shape with border corners drawn too large (they crowded the nose slot's box); `h3_*` is the preview. Renders already shown to the owner are kept: deleting the first `h1` set mid-review blanked them in the chat, and five of its close-ups could not be restored.

## 2026-12-12: Footplate corrected against the owner's markup laid over the build; nose bevels tried turned forward, then put back

The owner on the `h5` build (2026-12-12): "you made literally everything worse", "the seams on the nose look all jacked up, you didn't do any of the angled faces I want, and you have misshapen lines everywhere", "I want those bevels on the nose to be more forward angled". The owner also could not see the pictures: the report listed file paths only. From this round on, renders are shown in the chat itself.

**What `h5` got wrong.** The markup's strokes were laid over a render from the same camera (`renders/h7_markup_overlay.png` shows the result on this round's build; the markup was drawn on `h3_persp.png`, scale 0.8525). That showed three misreadings in the entry above:

- The flatter corner faces (`CUT_SKIRT`) were not what the red lines asked for. They doubled the bevels' width on the deck and pushed every seam near them out of place. Removed: every skirt face, corner bevels included, slopes 45 degrees again.
- Every bracket in the markup is a trapezoid: its two returns spread apart toward the floor, about 20 degrees each. `h5` had returns parallel to the face's end edges (both leaning the same way on the diagonal faces), a straight and a 45 degree return on the prow's sides, and straight ones at the nose and tail. Now `SPLAY` 0.36 on all of them.
- The seam beside the nose bevel on the prow's long side stands 0.24 m back from the bevel (`FLANK_CUT_SEAM`), not 0.12 m, and ends on the border line. Seams beside the bevels no longer bend on the deck: each runs straight on, seen from above, and the border cuts its corner from where the nose's (or the tail's) seam ends, parallel to the bevel on the prow.

**Nose bevels.** Three previews of bevels turned to face more forward were shown beside the markup (`renders/h6_nose_options.png`); the owner picked "1 but turned even more forward". Built at 22 degrees off the nose's edge (`renders/h6_*`), and on seeing it: "I'm not loving the front nose bevels turned forward any more, lets put them back to 45 degrees". The outline is back as it was; `h7` is the current build.

**Checks** on the saved `h7` build: `check_decal_fit.py`: 368 footplate decal faces, 0 off the surface. Sweep from -20 to +45 degrees in 2.5 degree steps at 8 real headings: all clear. `check_winding.py`: 47 closed parts, 0 inside out.

Renders: `renders/h7_sheet.png`, `h7_persp.png`, `h7_deck.png`, `h7_rear.png`, `h7_pedestal.png`, `h7_ring.png`, `h7_drive.png`, `h7_markup_overlay.png`, `h7w_sheet.png`, `h7w_persp.png`, `h7w_radome.png`, `h7w_low.png`, close-ups `h7_closeup_neck.png`, `h7_closeup_nose.png`, `h7_closeup_rearblock.png`, `h7_closeup_diag.png`, `h7_closeup_pad.png`. `h6_*` is the turned-bevel build.

## 2026-12-12: Footplate's inside corners moved out; the wide middle centred on the turning axis

The owner on the `h7` build (2026-12-12), with a top-view markup (`refs/footplate-markup-3-2026-12-12.png`: a red outline, green arrows across the front and rear inside corners, yellow arrows at the tail's corners): "I want to move these corners outward a little to give the center of the turret base a wider look without changing the outermost dimensions", and "Also I want to ensure the widest portion of the foot plate is centered with the middle of the turret body which also must be centered on the block cell so that the conveyor port is straight underneath". After the first build to the red line: "my markup was not to scale btw".

**How far out.** The red line taken as drawn puts the inside corners (where the prow and the rear block join the wide middle) 1.52 m from the centre line. Since the markup is not to scale, two more amounts were built into scratch files and all three shown on one labelled sheet beside the `h7` outline (`renders/h9_outline_options.png`: 1 = 1.43 m, 2 = 1.52 m, 3 = 1.62 m). The owner picked 2.

**Outline** (`build_plate.py`, `PLATE_LEFT`; half-widths, the other side mirrors). The outermost size is unchanged: 4.46 m wide, 7.94 m long.

| Point | `h7` | `h8` |
| :--- | :--- | :--- |
| Front inside corner | 1.33 m out, y 0.55 | 1.52 m out, y 0.55 |
| Side flat | y 1.57 to 3.45 | y 1.56 to 3.44 |
| Rear inside corner | 1.42 m out, y 4.46 | 1.52 m out, y 4.45 |
| Rear block, tail end | 1.42 m out | 1.35 m out |
| Tail corner | 1.12 m out | 1.05 m out |

The wide middle is now the same ahead of the turning axis (y 2.50) as behind it: side flats 0.94 m each way, inside corners 1.95 m each way (it was 1 cm off). The rear block narrows 7 cm a side toward the tail; that is a reading of the yellow arrows, not something the owner said in words.

**Centring.** Read from the saved build: bounding box 3 x 5 x 2 large cells with the origin at the block's centre, so cell centres lie at y 0, 2.5 and 5. The turning axis is at (0, 2.50), a cell centre. `detector_conveyor_1` is at (0.000, 2.500, -2.385) and the port mesh spans x -0.68 to 0.68, y 1.82 to 3.18: straight under the axis. Nothing had to move.

**Seams that follow the outline.** The prow's strip panels keep their look on the wider neck (`STRIP_W`: 0.33 m wide at the neck, 0.21 m at the nose, measured in from the border, replacing fixed x positions). The rear block's border follows its slanted side. The channel rim's side runs stand at 0.65 m (0.55 m).

**Checks** on the saved `h8` build: height 4.14 m; triangles base 4,330, azimuth 20,233, elevation 17,322. `check_decal_fit.py`: 368 footplate decal faces, 0 off the surface. Sweep from -20 to +45 degrees in 2.5 degree steps at 8 real headings: all clear. `check_winding.py`: 47 closed parts, 0 inside out. The owner's red outline laid over the new top view coincides with the footplate's edge all the way round (`renders/h8_markup_overlay.png`; scale 1.095).

Renders: `renders/h8_sheet.png`, `h8_persp.png`, `h8_deck.png`, `h8_rear.png`, `h8_pedestal.png`, `h8_ring.png`, `h8_drive.png`, `h8_markup_overlay.png`, `h8w_sheet.png`, `h8w_persp.png`, `h8w_radome.png`, `h8w_low.png`, close-ups `h8_closeup_neck.png`, `h8_closeup_nose.png`, `h8_closeup_rearblock.png`, `h8_closeup_diag.png`, `h8_closeup_pad.png`; `h9_outline_options.png` is the three amounts.

## 2026-12-12: Footplate 20% thicker, cone that much shorter; dark trapezoid recess decals; bolts off

The owner on the `h8` build (2026-12-12): "I want the footplate to be 20%thicker, and shorten the cone pedestal the same amount to maintain the turret height. Then we need to fix all of the seam decals because most of them still dont follow my markup a while back", then "do bolts after I'm happy with the seams". With seven places circled on the `h8` render (`refs/footplate-markup-4-2026-12-12.png`): "all of these circled decals are supposed to be the dark metal trapezoid recess decall, butted up against the edge or seam, they aren't supposed to be trapezoid seams and/or long oval vents". Shown the candidate pieces (`renders/h10_recess_pieces.png`): "#36 and #8, but they may need to be stretched and/or cut so they combine nicely with the seam on their wider edge", and "number 8 is just a tad tall so thats why I was proposing it be cut shorter, and its wide end also fades out so its less of an even recess compared to 36".

**Thickness** (`common.py`, `build_plate.py`).

| | `h8` | `h10` |
| :--- | :--- | :--- |
| Plate thickness at the neck (`BASE_TOP`) | 0.40 m (-2.10) | 0.48 m (-2.02) |
| Plate thickness at the nose (`PROW_SLOPE`) | 0.30 m | 0.36 m |
| Upright lip under the skirt (`PLATE_BAND`) | 0.060 m | 0.072 m |
| Skirt width seen from above (`SKIRT`), every face still 45 degrees | 0.340 m | 0.408 m |
| Cone, foot to turning plate | 1.25 m | 1.17 m |
| Turret height | 4.14 m | 4.14 m |

The outline on the floor is unchanged, so the wider skirt takes 6.8 cm off the deck on every side. Beside the two side pads that leaves 4 cm of deck between the fold and the dark channel round the cone (11 cm before): no room there for the deck bolts when bolts come back. The pit the gun's rear end swings into is unchanged: the sweep's lowest point is -1.75, above the raised cone foot's limit of -1.89.

**Recess decals** (`decals.py` `RecessPiece`, `Decals.recess`; `build_plate.py` `seam_recess`, `edge_recess`). Both pieces are on `Atlas3_Darker`. Each lies with its wide edge against a seam's edge or against a skirt face's bottom edge, and the piece's own wide side is cut off so the seam or edge stands in for it. Only the middle of a piece stretches to length; the slanted ends keep their proportions.

- Atlas3 #36 (long bar, even floor): the wall on its wide side, 32 of 122 px, is cut off.
- Atlas3 #8 (wedge, floor ramping down from the wide side): the shallow 40% at the wide side is cut off, which also makes it shorter.

| Where | Was in `h8` | Now | Size |
| :--- | :--- | :--- | :--- |
| Prow border, each side, 0.70 m ahead of the neck | pill vent boxed by a seam | #36 against the border's inner edge | 0.50 x 0.095 m |
| Nose border | the same | #36 | 0.50 x 0.095 m |
| Tail border | the same | #36 | 0.60 x 0.095 m |
| Nose skirt | seam bracket | #8 against the bottom edge | 0.50 x 0.14 m |
| Tail skirt | seam bracket | #8 against the bottom edge | 0.70 x 0.16 m |
| Four diagonal skirt faces | inner of two seam brackets | #36 against the bottom edge; the outer bracket and its two slots stay | about 0.75 x 0.14 m |
| Prow skirt, each side | pill vent under the bracket's neck end | small #36 hanging from the bracket's long seam | 0.26 x 0.05 m |

Which piece goes where is the builder's choice, by proportion: #8 for the two short ones on the centre line, #36 for the rest. The tail's three were not in the circled view; they follow the nose's.

**Bolts** are switched off on the footplate (`BOLTS = False` in `build_plate.py`); their places are still worked out, so the switch brings them back. The cone's bolts are untouched.

**Seams.** The other lines were compared again with the owner's second markup laid half see-through over the `h7` render: border, strip panels, cross seams and the skirt brackets coincide with the green strokes. They are unchanged apart from following the new deck edge.

**Checks** on the saved `h10` build: height 4.14 m; triangles base 4,094, azimuth 20,237, elevation 17,322. `check_decal_fit.py`: 246 footplate decal faces, 0 off the surface. Sweep from -20 to +45 degrees in 2.5 degree steps at 8 real headings: all clear. `check_winding.py`: 47 closed parts, 0 inside out.

Renders: `renders/h10_sheet.png`, `h10_persp.png`, `h10_recess_labels.png` (which piece is where), `h10_deck.png`, `h10_rear.png`, `h10_pedestal.png`, `h10_ring.png`, `h10_drive.png`, `h10w_sheet.png`, `h10w_persp.png`, `h10w_radome.png`, `h10w_low.png`, close-ups `h10_closeup_neck.png`, `h10_closeup_nose.png`, `h10_closeup_rearblock.png`, `h10_closeup_diag.png`, `h10_closeup_pad.png`.

## 2026-12-12: Diagonal skirt faces: one whole #8 recess in place of the bracket, vents and #36

The owner on the `h10` build (2026-12-12), with the two visible diagonal faces circled on `h10_recess_labels.png` (`refs/footplate-markup-5-2026-12-12.png`): "uncut 36 looks good butted up against the seam decals, it doesn't look good cut and stretched though on the diagonal faces on the bottom edge. Can you replace that entire decal combo on those faces (seams, vents and # 36 decals circled in red) with the full #8, scaled to the same overall size?"

**Change** (`build_plate.py` `diagonal_decals`, `decals.py` `WHOLE_WEDGE`). On each of the four diagonal skirt faces the seam bracket, its two pill slots and the #36 recess are gone. One Atlas3 #8 on `Atlas3_Darker` takes their place: the whole piece, uncut, scaled as one (no stretched middle), its wide edge on the face's bottom edge between the points where the bracket's returns met it, reaching up to where the bracket's top line ran. That is about 0.88 m wide by 0.48 m up the face, against the piece's own 2.2 to 1, so it is stretched about a fifth in height.

The #36 recesses against the deck's border lines, the small one under each prow bracket and the cut #8 on the nose's and tail's skirt are as in `h10`. Footplate bolts are still off.

**Checks** on the saved `h11` build: height 4.14 m; triangles base 4,006, azimuth 20,237, elevation 17,322. `check_decal_fit.py`: 202 footplate decal faces, 0 off the surface. Sweep from -20 to +45 degrees in 2.5 degree steps at 8 real headings: all clear. `check_winding.py`: 47 closed parts, 0 inside out.

Renders: `renders/h11_sheet.png`, `h11_persp.png`, `h11_deck.png`, `h11_rear.png`, `h11_pedestal.png`, `h11_ring.png`, `h11_drive.png`, `h11w_sheet.png`, `h11w_persp.png`, `h11w_radome.png`, `h11w_low.png`, close-ups `h11_closeup_neck.png`, `h11_closeup_nose.png`, `h11_closeup_rearblock.png`, `h11_closeup_diag.png`, `h11_closeup_pad.png`.

## 2026-12-12: Every recess a whole, unstretched #36; skirt recesses wrapped to the bottom edge; #8 dropped

The owner on the `h11` build (2026-12-12), in order:

- "oh darn the resolution on that # 8 is too low, that needs to stay small"
- "it looks like you cut and/or stretched all of the # 36 decals and its apparent and ugly, can you just leave then vanilla length and only scale them if needed?"
- "don't bother using # 8 anywhere for the current features we're working on (we might a little bit later on when we move onto other style parts). Just use 36. Also it needs to wrap to the bottom edge on the angled faces, for some reason you keep putting everything above that flat edge around the entire perimeter"

**Change** (`decals.py` `RecessPiece`, `Decals.recess`, `Decals.recess_over`; `build_plate.py` `foot_recess`, `Side.recess_up`, `seam_recess`).

- Every dark recess on the footplate is now the whole Atlas3 #36 on `Atlas3_Darker` (988 x 122 px, 8.1 to 1), laid as one piece at its own proportions. The cut wide wall and the three-quad stretch of `h10` are gone, and so is #8 (`SHORT_RECESS`, `WHOLE_WEDGE`).
- One size, 1.00 m long by 124 mm deep (about 1 px per mm), smaller only where that has no room:

| Where | Count | Length | Depth |
|---|---|---|---|
| Deck, inner side of the prow border, mid strip | 2 | 1.00 m | 124 mm |
| Deck, inner side of the tail border | 1 | 1.00 m | 124 mm |
| Deck, inner side of the nose border (between the border's corners, 12 cm clear each end) | 1 | 0.56 m | 69 mm |
| Under each prow skirt bracket's long side, neck end (the band under it is 150 mm) | 2 | 0.60 m | 74 mm |
| Foot of each diagonal skirt face | 4 | 1.00 m | 124 mm |
| Foot of the tail skirt | 1 | 1.00 m | 124 mm |
| Foot of the nose skirt (between its corner seams, 12 cm clear each end) | 1 | 0.84 m | 104 mm |

- The six skirt recesses are wrapped round the foot of their face, centred on it: the wide edge lies along the plate's bottom edge (at the top of the lip's bottom chamfer, where the seams to the floor also end), and the piece runs up the 72 mm upright lip, over the fold's chamfer and onto the 45 degree face (a 1.00 m piece: 48 mm on the lip, 22 mm on the chamfer, 53 mm on the slope; the nose's: 33 mm on the slope). It is laid as one strip per flat face, each lifted along its own face's normal, with the piece's UV split at the same fractions of its depth. Each later strip starts 0.8 mm back over the fold (`FOLD_LAP`): without it the strips parted by a hair at the fold, which showed as a pale line in the close-up.
- On the four diagonal faces that wrapped #36 is the only decal; `h11`'s big #8 is gone and the bracket, vents and cut recess of `h10` are not back.

Not changed: seams, brackets, the side pads (their pockets still start above the lip), the hatch. Footplate bolts are still off.

**Checks** on the saved `h12` build: height 4.14 m; triangles base 3,982, azimuth 20,237, elevation 17,322. `check_decal_fit.py`: 190 footplate decal faces, 0 off the surface. `check_winding.py`: 47 closed parts, 0 inside out. Sweep from -20 to +45 degrees in 2.5 degree steps at 8 real headings: all clear.

Renders: `renders/h12_sheet.png`, `h12_persp.png`, `h12_deck.png`, `h12_rear.png`, `h12_pedestal.png`, `h12_ring.png`, `h12_drive.png`, `h12w_sheet.png`, `h12w_persp.png`, `h12w_radome.png`, `h12w_low.png`, close-ups `h12_closeup_neck.png`, `h12_closeup_nose.png`, `h12_closeup_rearblock.png`, `h12_closeup_diag.png`, `h12_closeup_pad.png`.

## 2026-12-12: Upright lip removed (slope runs to the floor); recesses laid to the seams' centre lines; prow deck recesses one size

The owner on the `h12` build (2026-12-12):

- "why is there a small vertical edge around the entire perimeter? can we get rid of that so the angled faces all the way around the foot plate go all the way to the bottom edge (plus the 22mm chamfer, if I recall the size correctly that you use elsewhere too)"
- "I want those # 36 bevels to move even close to the seam lines so they are on top, and the edge of the decal is at the center of the seam, not at the edge of the seam."
- "the three # 36 decals on the top face of the of the nose should all be the same size (the smaller size of the 3)."

**Why the lip was there.** The plate was first built as a 45 degree skirt on a 72 mm upright lip, so the slope did not end in a knife edge on the floor. Nothing needed it.

**Changes** (`build_plate.py`, `decals.py`).

- **Lip removed** (`OUTLINE_RISE`, `Plate.foot`, `build_plate_mesh`). Every skirt face now runs at 45 degrees from the deck to the floor. The deck, and everything drawn on it, is where it was: the slope is carried on down past the old outline, so the plate's foot stands 72 mm farther out all round (4.46 by 7.94 m before, 4.60 by 8.08 m now; the block is 7.5 by 12.5 m). Keeping the old footprint instead would have moved the deck's edge in by 72 mm, and at the side flats only 40 mm of deck lies between that edge and the dark channel round the cone.
- **Bottom edge chamfer.** The bottom edge gets the same chamfer as every other fold, 12 mm back on each face. Because the slope meets the floor at 45 degrees, that comes out 9 mm across there, against 22 mm on the deck's folds. It faces partly down, so no decal is laid on it: lines and recesses "to the floor" end where it begins (`UNDERSIDE`, `EDGE_GAP`).
- **Things on the skirt kept their place** relative to the deck: the side pads (their fractions of the face restated for the taller face: `PAD_FOOT`, `PAD_TOP`, `PAD_STEP`) and the prow brackets (long side now 0.25 m above the bottom edge, which is where it was). Seams, bracket returns and the pads' legs run straight on down the slope to the bottom edge.
- **Recesses on the seam's centre line** (`seam_recess`, `seam_past`, `Decals.half_seam`, `Cover`). Each #36 that lies against a seam (four on the deck's border lines, one under each prow bracket's long side) now has its wide edge on the seam's centre line, 8 mm closer than before. The game does not reliably draw the upper of two overlapping decals last (se-dev-blender `references/decals.md`: depth test without depth write), so the recess is not stacked on the seam: along the stretch it covers, the seam is drawn as its outer half only, and the recess takes the place of the inner half. In the render this reads as the recess lying over the line.
- **Prow deck recesses one size** (`prow_recess_length`): the two on the prow's long border lines are now 0.56 m by 69 mm, the size the nose's already had (what fits between the border's nose corners with 12 cm clear each end).
- The skirt recesses lie flat on the slope with their wide edge at the bottom edge; the strips over the lip and fold (`recess_over`, `FOLD_LAP`) are gone with the lip. The nose skirt's recess, scaled to fit between its corner seams, is 0.90 m (it was 0.84 m): the foot of that face is longer now.

| Where | Count | Length | Depth |
|---|---|---|---|
| Deck, prow border lines and nose border line | 3 | 0.56 m | 69 mm |
| Deck, tail border line | 1 | 1.00 m | 124 mm |
| Under each prow skirt bracket's long side | 2 | 0.60 m | 74 mm |
| Foot of each diagonal skirt face and of the tail skirt | 5 | 1.00 m | 124 mm |
| Foot of the nose skirt | 1 | 0.90 m | 111 mm |

Footplate bolts are still off.

**Checks** on the saved `h13` build: height 4.14 m; triangles base 3,746, azimuth 20,237, elevation 17,322. `check_decal_fit.py`: 136 footplate decal faces, 0 off the surface. `check_winding.py`: 47 closed parts, 0 inside out. Sweep from -20 to +45 degrees in 2.5 degree steps at 8 real headings: all clear.

Renders: `renders/h13_sheet.png`, `h13_persp.png`, `h13_deck.png`, `h13_rear.png`, `h13_pedestal.png`, `h13_ring.png`, `h13_drive.png`, `h13w_sheet.png`, `h13w_persp.png`, `h13w_radome.png`, `h13w_low.png`, close-ups `h13_closeup_neck.png`, `h13_closeup_nose.png`, `h13_closeup_rearblock.png`, `h13_closeup_diag.png`, `h13_closeup_pad.png`.

## 2026-12-12: Seams whole again under the recesses (overlap, not cut); top view for the owner's seam markup

The owner on the `h13` build (2026-12-12): "I can see you actually cut the seam in those areas where the 36 decal is supposed to overalp, and it looks bad, I can see white texture in between, just let it overlap." And: "now give me a top down orthographic view to mark up to fix all of your bad seams".

**Change** (`decals.py` `OVER_SEAM`, `Decals.recess`, `Decals.face`; `build_plate.py`). The seams run whole again; `h13`'s half-width stretches under the recesses (`half_seam`, `seam_past`, `Cover`) are gone. Each #36 still has its wide edge on the seam's centre line and now lies over the seam's inner half, 0.5 mm above the other decals (2.0 mm off the surface) so it covers the line. Every recess is lifted the same, those at the foot of the skirt included.

Open point for the first export: the game does not sort overlapping decals by height (se-dev-blender `references/decals.md`), so whether the recess or the seam shows on those 8 mm has to be looked at in game.

**Checks** on the saved `h14` build: height 4.14 m; triangles base 3,722. `check_decal_fit.py`: 124 footplate decal faces, 0 off the surface. `check_winding.py`: 47 closed parts, 0 inside out. The sweep was not rerun: no solid changed since `h13`.

Renders: `renders/h14_top.png` (straight down, orthographic, 320 px per metre, 1 m scale bar; nose to the left, the gun's left side at the bottom), `h14_sheet.png`, `h14_persp.png`, `h14_deck.png`, `h14_rear.png`, `h14_pedestal.png`, `h14_ring.png`, `h14_drive.png`, close-ups `h14_closeup_neck.png`, `h14_closeup_nose.png`, `h14_closeup_rearblock.png`, `h14_closeup_diag.png`, `h14_closeup_pad.png`.

## 2026-12-12: The prow's seams redrawn to the owner's red lines; skirt recesses to the blue marks

The owner, over a crop of `h14_top.png` with red and blue strokes (`refs/footplate-markup-6-2026-12-12.png`, 2026-12-12): "redraw the seams according to my redlines (not exactly to scale but very close to what I want), and move/resize the #36 decals according to the blue marks".

**Measuring.** The crop was registered to `h14_top.png` (1.095 times its scale, offset 24 x 309 px) and a line fitted through each stroke; the drawing's two sides agree to about 1 cm. Positions below are from the centre line (x) and along it (y; the turning axis is y 2.50, the nose's deck edge y -2.27).

**Change** (`build_plate.py` `prow_decals`, `skirt_seam`, `Skirt.fall_heading`, `plate_decals`). All on the prow; the rear block, the diagonal faces, the side pads and the hatch are as in `h14`.

- The three seams up the skirt run straight across the plate or straight ahead, seen from above. They used to run parallel to the faces' end edges.
- Neck seam: straight across at y 0.40 (0.32 m ahead of the deck's fold at the neck), from the bottom edge up the skirt, over the fold, through the border and 0.16 m on inside it, then a turn to the channel's rim 0.70 m from the centre line. The old slanted seam and the separate line back to the channel are gone.
- Seam behind the nose's corner bevel: straight across at y -2.03 (0.12 m behind the bevel's end), ending on the border's corner. The border cuts its corner parallel to the bevel from there, and the nose's seam runs straight ahead down the nose's skirt from the corner that cut ends on (0.45 m from the centre line).
- Border: on its old line; each end now stops on the neck seam.
- Strip panel: one line that leaves the border 1.84 m ahead of the neck seam, runs 0.07 m back on its way in to 0.55 m from the centre line, then straight back to the channel's rim. The old tapering strip is gone.
- Skirt bracket: its long side 0.15 m above the bottom edge (was 0.25 m), corners 0.47 m and 2.19 m along the face's top fold.
- #36 recesses: two of 0.38 m under the bracket's long side, one 45 mm from each corner, in place of one of 0.60 m (the blue marks measure 0.34 to 0.42 m; both built one size). The nose skirt's recess is 0.66 m (was 0.90 m): it keeps 0.12 m clear of each of the nose's seams, which is the blue mark's size. The three on the prow's deck carry no mark and stay 0.56 m.
- Bolts stay off (`BOLTS = False`); their places follow the new seams.

**Checks** on the saved `h15` build: height 4.14 m; triangles base 3,726. `check_decal_fit.py`: 126 footplate decal faces, 0 off the surface. `check_winding.py`: 47 closed parts, 0 inside out. The sweep was not rerun: no solid changed since `h13`. `renders/h15_top_markup_check.png` lays the owner's strokes over the new top view: every red stroke lies on a seam and every blue mark on a recess.

Renders: `renders/h15_top.png` (straight down, orthographic, 320 px per metre), `h15_top_markup_check.png`, `h15_sheet.png`, `h15_persp.png`, `h15_deck.png`, `h15_rear.png`, `h15_pedestal.png`, `h15_ring.png`, `h15_drive.png`, close-ups `h15_closeup_neck.png`, `h15_closeup_nose.png`, `h15_closeup_rearblock.png`, `h15_closeup_diag.png`, `h15_closeup_pad.png`.

## 2026-12-12: The tail's corner seams in the prow's style

The owner on the `h15` build (2026-12-12): "Wow you got it right the first time it's amazing"; "Ok now I want you to do the same style on the tail of the footplate".

**Reading.** The owner's first drawing (`refs/footplate-mockup-2026-12-12.png`) already has the tail's layout: a border across the tail that cuts each corner at 45 degrees, runs forward along the block's side, steps in and ends on the channel's rim, with one seam straight back from each cut corner and one straight across. The build had those two seams slanted, parallel to the faces' end edges, as the prow's were before the red lines. So the tail takes the prow's corner layout; the prow's neck seam, strip line and skirt bracket have no place in that drawing and no room on the block's 0.63 m side, and were not added.

**Change** (`build_plate.py` `rear_decals`, `CUT_SEAM`; `cross_seam`, `SEAM_FINISH` and `Skirt.fall` removed with their last user).

- Seam on the block's side: straight across the plate, 0.12 m ahead of the corner bevel's end (the prow's rule, mirrored), from the bottom edge up the skirt and over the fold to the border's corner.
- The border cuts its corner parallel to the bevel from that seam's end.
- Seam on the tail: straight back down the tail's skirt from the corner that cut ends on, 0.79 m from the centre line.
- The border's run to the channel's rim, the #36 on the tail's deck and the #36 at the foot of the tail's skirt are unchanged (both 1.00 m; the skirt's now follows the nose's rule, 0.12 m clear of each seam, which leaves room for the full 1.00 m).

**Checks** on the saved `h16` build: height 4.14 m; triangles base 3,726. `check_decal_fit.py`: 126 footplate decal faces, 0 off the surface. `check_winding.py`: 47 closed parts, 0 inside out. The sweep was not rerun: no solid changed since `h13`.

Renders: `renders/h16_top.png` (straight down, orthographic, 320 px per metre), `h16_sheet.png`, `h16_persp.png`, `h16_deck.png`, `h16_rear.png`, `h16_pedestal.png`, `h16_ring.png`, `h16_drive.png`, close-ups `h16_closeup_neck.png`, `h16_closeup_nose.png`, `h16_closeup_rearblock.png`, `h16_closeup_diag.png`, `h16_closeup_pad.png`.

## 2026-12-12: Dark corners and a dark panel on each of the six faces round the cone

The owner on the `h16` build (2026-12-12): "I want the 4 main footplate corners to be dark metal. I want the 6 angled sides to have a trapezoid panel on them that is filled in with dark metal, it should be the same style on all 6 faces".

**A wrong reading first (`h17`, rejected, never committed as code).** `h17` made the four big diagonal faces dark all over and put panels on the nose, the tail, the prow's two long sides and the two side flats. The owner: "you got that COMPLETELY WRONG". Its renders are kept as the record (`renders/h17_*.png`).

**The owner's marks** (`refs/footplate-markup-7-2026-12-12.png`, boxes drawn over the `h17` straight-down view): marks 1 to 4, "this corner", box the two corner bevels at the nose and the two at the tail. Marks 5 to 10 box the six skirt faces round the cone (the two side flats and the four diagonal faces): "I want a trapezoidal shape inside this face that is dark metal, not the ENTIRE face". On a preview with only each bevel's own face dark: "i want the dark to go to those seams that encompass the corners, not only on that single face".

**Change** (`build_plate.py`).

- Dark corners (`dark_corners`, `DarkCorner`, `SeamEnd`, `build_plate_mesh`): each corner is `PaintedMetal_VeryDark` inside the seams round it: the bevel's face, the skirt each side of it as far as the seam down that face, and the deck out to the border line's cut corner. The plate's mesh is split along those seams (skirt faces, deck and underside share the new vertices), so the dark ends under each seam's centre line. Chamfers inside a dark corner are dark; the 9 mm chamfer on the bottom edge stays the plate's colour.
- Six panels (`PANEL_FACES`, `ring_panel`, `Panel`): the side flats' pad, built the same way on the four diagonal faces: a line up each leg from the floor and along the top, legs leaning apart at `SPLAY`, a sunk dark floor, a step along its foot and two slots. Every leg meets the floor 0.148 m in from its face's bottom corner, which leaves the side flats' pads where they were. A diagonal face is shorter and one end draws in toward the floor, so its panel is 0.46 m along the top and 0.95 m at the floor, against the side flat's 1.14 m and 1.63 m; its slots are 0.12 m long, the side flat's 0.22 m.
- The four diagonal faces lose the one #36 each had at its foot: the panel stands there now. Everything else is as `h16`: the prow's brackets and their #36, the nose's and the tail's #36, every seam.
- Bolts stay off. Their places on these faces are now one rule (`PANEL_BOLT`): one on the deck above each leg of each panel, as the side flats had.
- Removed with their last users: `diagonal_decals`, `side_flat_bolts`, `Side.lies_on`, `Skirt.above`, `Plate.skirt`, `Plate.both_sides`.

**Checks** on the saved `h18` build: height 4.14 m; triangles base 4,126. `check_decal_fit.py`: 142 footplate decal faces, 0 off the surface. `check_winding.py`: 55 closed parts, 0 inside out. `sweep_check.py`: 27 angles clear, the one pair that touches at rest skipped, collisions only at +47.5 and +50.0 degrees, beyond the 45 degree limit.

**For the first export.** A seam now lies half on dark metal and half on light at each dark corner: check in game that the decal's edges do not show light on the dark side.

Renders: `renders/h18_top.png` (straight down, orthographic, 320 px per metre), `h18_sheet.png`, `h18_persp.png`, `h18_deck.png`, `h18_rear.png`, `h18_pedestal.png`, `h18_ring.png`, `h18_drive.png`, close-ups `h18_closeup_neck.png`, `h18_closeup_nose.png`, `h18_closeup_rearblock.png`, `h18_closeup_diag.png`, `h18_closeup_pad.png`. `renders/h16_top_numbered.png` is the `h16` view with the sixteen skirt faces numbered.

## 2026-12-12: The six panels flat dark grey out to their lines

The owner on the `h18` build (2026-12-12): "ok the grey corners are good. these faces look stupid af", circling a side flat's panel and the two diagonal faces' beside it. "The entire trapezoid should be dark grey".

**Change** (`build_plate.py`).

- Each of the six panels is one flat `PaintedMetal_VeryDark` face: everything inside its line (up each leg from the floor and along the top) down to the bottom edge. The skirt face is split along the line, as the corners are along their seams (`Panel.outline`, `build_plate_mesh`).
- Gone from all six, the side flats' included: the sunk pad, the lighter step along its foot, the two slots and the light gap between the line and the pad. The pad's cutter, floor and step objects went with them; `build_pockets` is `build_channel` and cuts only the channel round the cone (`Base_PlateChannel`, `Helper_ChannelCutter`).
- The lines, the panels' sizes and the dark corners are as `h18`.

**Checks** on the saved `h19` build: height 4.14 m; triangles base 3,742 (384 fewer). `check_decal_fit.py`: 130 footplate decal faces, 0 off the surface. `check_winding.py`: 43 closed parts, 0 inside out. `sweep_check.py`: 27 angles clear, the one pair that touches at rest skipped, collisions only at +47.5 and +50.0 degrees, beyond the 45 degree limit.

Renders: `renders/h19_top.png` (straight down, orthographic, 320 px per metre), `h19_sheet.png`, `h19_persp.png`, `h19_deck.png`, `h19_rear.png`, `h19_pedestal.png`, `h19_ring.png`, `h19_drive.png`, close-ups `h19_closeup_neck.png`, `h19_closeup_nose.png`, `h19_closeup_rearblock.png`, `h19_closeup_diag.png`, `h19_closeup_pad.png`.

## 2026-12-12: Longer diagonal faces, shorter side flats, same width

The owner on the `h19` build (2026-12-12), the two diagonal faces circled green and the side flat between them red: "can we adjust the angle of the faces to make the green faces a little longer and the red faces a little shorter, without changing the outermost width of the model?" On the preview: "oh yeah this is starting to look good".

**Change** (`build_plate.py` `PLATE_LEFT`): each side flat ends 0.15 m nearer its middle (outline points (2.23, 1.56) and (2.23, 3.44) are now (2.23, 1.71) and (2.23, 3.29)). The plate's greatest width, the inside corners and everything ahead of and behind them in the outline are where they were. The diagonal faces turn 3.6 degrees in plan.

| Face | Along the deck, was | now | Along the floor, was | now |
| --- | --- | --- | --- | --- |
| Side flat | 1.62 m | 1.35 m | 1.93 m | 1.62 m |
| Front diagonal | 1.19 m | 1.32 m | 1.24 m | 1.37 m |
| Rear diagonal | 1.18 m | 1.31 m | 1.24 m | 1.37 m |

The amount is my choice: 0.15 m makes the six faces about one length along the deck.

**What moved with it.** The dark panels follow their faces: about 0.84 m along the top on a side flat, 0.58 m on a diagonal. The deck's fold on a diagonal face is 1.91 m from the turning axis at its nearest (it was 1.96 m), still clear of the channel round the cone. The deck's corner at the neck moved 13 mm toward the nose, and the prow's lines measured from it (the neck's seam, the strip line) moved with it.

**Checks** on the saved `h20` build: height 4.14 m; triangles base 3,742. `check_decal_fit.py`: 130 footplate decal faces, 0 off the surface. `check_winding.py`: 43 closed parts, 0 inside out. `sweep_check.py`: 27 angles clear, the one pair that touches at rest skipped, collisions only at +47.5 and +50.0 degrees, beyond the 45 degree limit.

Renders: `renders/h20_top.png` (straight down, orthographic, 320 px per metre), `h20_sheet.png`, `h20_persp.png`, `h20_deck.png`, `h20_rear.png`, `h20_pedestal.png`, `h20_ring.png`, `h20_drive.png`, close-ups `h20_closeup_neck.png`, `h20_closeup_nose.png`, `h20_closeup_rearblock.png`, `h20_closeup_diag.png`, `h20_closeup_pad.png`.

## 2026-12-12: A #36 at the foot of each dark trapezoid

The owner on the `h20` build (2026-12-12): "I want a #36 decal on the bottom of those 6 dark trapezoids too".

**Change** (`build_plate.py` `panel_recess_length`, `plate_decals`): each of the six dark panels has the Atlas3 #36 recess at its foot, centred, its wide edge along the plate's bottom edge where that edge's chamfer ends, like the nose's and the tail's. All six are one size, 0.83 m: the size that keeps `RECESS_MARGIN` (0.12 m) clear of each leg on the narrowest panel, a diagonal face's, 1.07 m across at the floor. The side flats' panels would have had room for the whole 1.00 m piece; one size for the six is my choice, after the owner's rule for the prow's three ("should all be the same size (the smaller size of the 3)").

**Checks** on the saved `h21` build: height 4.14 m; triangles base 3,754. `check_decal_fit.py`: 136 footplate decal faces, 0 off the surface. `check_winding.py`: 43 closed parts, 0 inside out. The sweep was not rerun: no solid changed since `h20`.

Renders: `renders/h21_top.png` (straight down, orthographic, 320 px per metre), `h21_sheet.png`, `h21_persp.png`, `h21_deck.png`, `h21_rear.png`, `h21_pedestal.png`, `h21_ring.png`, `h21_drive.png`, close-ups `h21_closeup_neck.png`, `h21_closeup_nose.png`, `h21_closeup_rearblock.png`, `h21_closeup_diag.png`, `h21_closeup_pad.png`.

## 2026-12-12: A small chamfer on every seam corner of 45 degrees or more

The owner on the `h21` build (2026-12-12): "I want every decal seam that is 45 degrees or sharper that isn't an a join to have a small clean chamfer". This replaces the owner's earlier word that seam corners turn sharp.

**Reading.** A corner of a panel line that turns 45 degrees or more gets one straight cut across it. A corner another line ends on is a join and stays sharp, and so does a line's end on an edge or on another line. A gentler bend stays a plain kink.

**Size.** The cut starts 7.5 mm before the corner on each side, about half a line width. Previews at 30 mm ("that chamfer is too large, I want it even smaller") and 15 mm ("halve them again") came first; neither was kept as a build.

**Change.**

- `decals.py`: `SHARP_TURN` (44.5 degrees, half a degree of room for rounding; it was 35) and `CORNER_CUT` (0.0075 m); `faceted` uses the first for every line it cuts.
- `build_plate.py` `cut_corners`, used on: the top corners of the six dark panels' lines (the dark face is cut to match, `Panel.line`, `Panel.outline`); the two corners of each skirt bracket on the prow's long sides; the neck seam's turn for the channel; the strip line's corner; the two corners of the rear border's step.
- Left sharp, as joins: the four corners of the prow's border and of the rear block's border at the corner bevels, where a skirt seam ends on each.
- `panels.py` `CORNER`: the cone's three panel outlines take the same chamfer (they turned sharp since the owner's earlier word).
- The hatch keeps its larger cut (`HATCH_CUT`, 70 mm).

**Checks** on the saved `h24` build: height 4.14 m; triangles base 3,826, azimuth 20,327 (90 more, the cone's outlines). `check_decal_fit.py`: 160 footplate decal faces, 0 off the surface. `check_winding.py`: 43 closed parts, 0 inside out. `sweep_check.py`: 27 angles clear, the one pair that touches at rest skipped, collisions only at +47.5 and +50.0 degrees, beyond the 45 degree limit.

Renders: `renders/h24_top.png` (straight down, orthographic, 320 px per metre), `h24_sheet.png`, `h24_persp.png`, `h24_deck.png`, `h24_rear.png`, `h24_pedestal.png`, `h24_ring.png`, `h24_drive.png`, close-ups `h24_closeup_neck.png`, `h24_closeup_nose.png`, `h24_closeup_rearblock.png`, `h24_closeup_diag.png`, `h24_closeup_pad.png`.

## 2026-12-12: A #36 inside the hatch, the tail deck's #36 shrunk 30%

The owner on the `h24` straight-down view (2026-12-12, `refs/footplate-markup-8-2026-12-12.png`): "add a 36 decal at the blue marks, and that red cricled one should be shrunk like 30%".

**Reading.** The blue mark lies inside the hatch on the prow's deck, against the hatch's side nearest the cone. The red circle is round the #36 on the tail's deck, against the rear border. The drawing shows one blue mark, though the owner wrote "marks"; one recess was added.

**Change** (`build_plate.py`).

- `HATCH_RECESS` (0.48 m, the blue mark's length measured off the markup): `centre_decals` lays one Atlas3 #36 inside the hatch, centred on the plate's middle line, its wide edge on the hatch's line nearest the cone.
- `TAIL_RECESS` (0.70 m): the tail deck's #36 against the rear border, 1.00 m before. The #36 at the foot of the tail's skirt keeps 1.00 m (`RECESS_LENGTH`).

**Checks** on the saved `h25` build: height 4.14 m; triangles base 3,828 (2 more), azimuth 20,327, elevation 17,322. `check_decal_fit.py`: 161 footplate decal faces, 0 off the surface. `check_winding.py`: 43 closed parts, 0 inside out. `sweep_check.py` not rerun: only decals on the base changed, no solid.

Renders: `renders/h25_top.png` (straight down, orthographic, 320 px per metre), `h25_sheet.png`, `h25_persp.png`, `h25_deck.png`, `h25_rear.png`, `h25_pedestal.png`, `h25_ring.png`, `h25_drive.png`, close-ups `h25_closeup_neck.png`, `h25_closeup_nose.png`, `h25_closeup_rearblock.png`, `h25_closeup_diag.png`, `h25_closeup_pad.png`.

## 2026-12-12: Every #36 cut along its wide edge, so its slope there is hidden

The owner on the `h25` build (2026-12-12): "I think all of those #36 decals need to be cut along the long edge just enough so the slope is hidden". On the flat-on before and after preview: "YES YES".

**Reading.** Atlas3 #36 has a sloped wall all round its floor. The wall on its wide side, the side laid against a seam or the plate's bottom edge, showed as a lighter band between that line and the dark floor. That wall is cut off; the floor now runs out to the line. The other three walls stay.

**Change** (`decals.py`, `LONG_RECESS`). The piece is 988 x 122 px with its wide edge on the last row. The wall on that side is rows 92 to 121 (normal map tilted from row 92, the crease's darkest row); the piece now ends after row 91: 92 px deep, UV v from 0.2036. At the crease the piece is its full 988 px long, so every recess keeps its length. Nothing is stretched: a recess is 25% shallower than before (1.00 m long: 93 mm deep, 124 mm before).

This brings back the cut of round h10 without that round's stretched middle, which is what the owner had found "apparent and ugly".

Where the cut edge lies is unchanged: on the seam's centre line, over the seam's inner half, or where the bottom edge's chamfer ends.

**Checks** on the saved `h26` build: height 4.14 m; triangles base 3,828, azimuth 20,327, elevation 17,322 (all unchanged). `check_decal_fit.py`: 161 footplate decal faces, 0 off the surface. `check_winding.py`: 43 closed parts, 0 inside out. `sweep_check.py` not rerun: only decals on the base changed, no solid.

Renders: flat-on before and after, 1,000 px per metre, `renders/h26_flat_deck.png` (the hatch and a prow recess, straight down) and `h26_flat_side.png` (the side flat's dark panel, square on); `h26_top.png` (straight down, orthographic, 320 px per metre), `h26_sheet.png`, `h26_persp.png`, `h26_deck.png`, `h26_rear.png`, `h26_pedestal.png`, `h26_ring.png`, `h26_drive.png`, close-ups `h26_closeup_neck.png`, `h26_closeup_nose.png`, `h26_closeup_rearblock.png`, `h26_closeup_diag.png`, `h26_closeup_pad.png`.

## 2026-12-12: The dark ring is an eight-sided panel, the rear block's lines redrawn, the six panels shorter

The owner on the `h26` straight-down view (2026-12-12, `refs/footplate-markup-9-2026-12-12.png`): "I want to adjust the seams and grey ring below the pedestal to match the red and dark grey markups in this image. Also I want to shorten the 6 side face trapezoids to the mark up in green", "again, not precisely to scale".

**Measured.** The markup was matched to the `h26` top view on the hatch (227 px per metre) and its strokes read off in metres.

- Red, round the cone: eight sides. Two lie 0.06 m in from the side flats' folds and four 0.07 m in from the diagonal faces' folds. The other two run straight across the deck, 1.77 m ahead of the turning axis and 1.77 m behind it (the two beside the side flats are 1.76 m from it).
- Dark grey: everything inside the red, out from the pedestal.
- Red, rear block: the border leaves the ring 0.85 m from the centre line, runs back 0.22 m, steps square out to the line along the block's side and follows it round the corner as before. A new line each side, 0.66 m from the centre line, runs from the ring straight back to the tail's border.
- Green, three of the six panels: the top line 0.18 to 0.21 m below the fold (it was 0.075 m). The legs are where they were.

**Reading.** The ring is dark metal flush on the deck, bounded by a seam, like the dark corners and panels; it is not a sunk pocket. The lighter patch the owner painted in the middle stands for the pedestal, which stays as it is.

**Change.**

- `build_plate.py` `ring_outline`, `RING_INSET` (0.06 m): the ring's sides run 0.06 m in from the six folds; its front and rear sides run straight across, 1.762 m from the axis like the sides beside the flats. The main deck's mesh is split along it (the ring dark, a light strip to each fold, the rear block's deck). Its two corners at each end turn 58 degrees and take the small chamfer; the other four turn 31 degrees and stay kinks.
- `common.py` `FOOT_CHANNEL_R` 1.78 to 1.74 m: the sunk channel under the cone ends at the cone's foot. At 1.78 m its rim would cut through the ring's line beside each side flat (the line's inner edge is 1.754 m out).
- Prow: the neck's seam and the strip panel's line end on the ring's front side, where they ran on to the channel's rim (`NECK_RIM` 0.735 m keeps the neck seam's direction). Each closes in a point on the ring's line.
- Rear (`REAR_RUN_X` 0.85, `REAR_STEP` 0.22, `REAR_BOX_X` 0.66): as measured. The step is square (it was a 45 degree step 0.07 m out), its two corners chamfered.
- `PANEL_LINE_DROP` 0.075 to 0.19 m: the six panels' top line. A panel is 0.49 m up the face (0.60 before); between its top corners a diagonal's is 0.72 m and a side flat's 0.97 m.

**Checks** on the saved `h27` build: height 4.14 m; triangles base 3,882 (54 more), azimuth 20,327, elevation 17,322. `check_decal_fit.py`: 185 footplate decal faces, 0 off the surface. `check_winding.py`: 43 closed parts, 0 inside out. `sweep_check.py`: 27 angles clear, the one pair that touches at rest skipped, collisions only at +47.5 and +50.0 degrees, beyond the 45 degree limit.

Renders: `renders/h27_top.png` (straight down, orthographic, 320 px per metre), `h27_sheet.png`, `h27_persp.png`, `h27_deck.png`, `h27_rear.png`, `h27_pedestal.png`, `h27_ring.png`, `h27_drive.png`, close-ups `h27_closeup_neck.png`, `h27_closeup_nose.png`, `h27_closeup_rearblock.png`, `h27_closeup_diag.png`, `h27_closeup_pad.png`.

## 2026-12-12: Every dark face sunk 2 cm, its line cut off at the recess's edge

The owner (2026-12-12): "Can we make all of the dark metal panels and corners 3D recessed by like a 1cm?", and on the 1 cm preview (walls 10 mm inside each line's centre, the whole line left on the surface): "make it 2cm instead, can cut he seam decal at the center right on the edge of the recess".

**Change.**

- `build_plate.py` `SUNK` 0.02: the dark ring, the six trapezoid panels and the four corners (deck piece, bevel face, the skirt strip each side) are recesses 2 cm deep. A recess's wall stands on the centre of the line round its face, chamfered corners included; where two dark faces share a fold, or a dark face meets the plate's bottom edge, there is no wall and the recess runs through.
- How: `sunk_faces` lists each dark face with its walled edges; `build_recesses` cuts a slab per face out of `Base_Plate` with exact booleans (`SunkDark0` to `SunkDark3`, after the bevel; faces that share a fold go into different cutters). The cut faces take the cutters' dark material, flat shading and box UVs. `Base_Plate`'s own mesh is back to one colour and one face per skirt face, so no mesh edge lies under a wall.
- `decals.py` `Hole`: a recess's mouth. `Decals.face` cuts every decal face off at the edge of each hole, so the half of a line that would hang over a recess is gone and the outer 8 mm stays on the surface. Decals on a recess's floor (the #36 at each panel's foot, 2 cm down) are left alone. The lines are laid on the plate as it is before the recesses are cut, since a line's centre now runs along the top of a wall.
- The #36 at the foot of each panel sits on the sunk floor, 3 mm above the floor's bottom edge (the floor meets the plate's underside 2 cm farther up the slope than the face did).
- Version B: the round channel pocket under the cone and its dark floor slab (`Base_PlateChannel`) are gone; the ring's recess takes their place at the same depth, and the toothed ring stands on its floor (`build_base.footprint`, `foot_ring`).

**As built.** A fold between two sunk faces is sharp (the cut removes the 12 mm chamfer); folds between light faces keep it. Beside a fold the walls of the two cutters differ by up to 3 mm at the recess's floor (each wall is square to its own face); nothing shows at the surface.

**Checks** on the saved `h29` build: height 4.14 m; triangles base 3,111 (771 fewer: no channel pocket or slab, the plate's mesh unsplit), azimuth 20,327, elevation 17,322. Evaluated `Base_Plate`: 536 triangles, 15.91 m2 dark (all flat shaded), 0 open or non-manifold edges. `check_decal_fit.py`: 234 footplate decal faces, 0 off the surface. `check_winding.py`: 42 closed parts, 0 inside out. `sweep_check.py`: 27 angles clear, the one pair that touches at rest skipped, collisions only at +47.5 and +50.0 degrees, beyond the 45 degree limit.

**For the first export.** A recess's rim now carries half a line (8 mm, its dark core on the rim): check in game that it still reads as a line round the recess.

Renders: `renders/h29_top.png` (straight down, orthographic, 320 px per metre), `h29_sheet.png`, `h29_persp.png`, `h29_deck.png`, `h29_rear.png`, `h29_pedestal.png`, `h29_ring.png`, `h29_drive.png`, close-ups `h29_closeup_neck.png`, `h29_closeup_nose.png`, `h29_closeup_rearblock.png`, `h29_closeup_diag.png`, `h29_closeup_pad.png`.

## 2026-12-12: Experiment, the panels and corners raised 4 cm (the ring stays sunk)

The owner, on the sunk build `h29` (2026-12-12): "I like it, but I kinda want to experiment with a version that has those 2cm faces actually raised 4cm above the surface rather than sunk down", and on the first raised preview, which raised the ring too: "I didn't want the area underneath the cone pedestal raised too, I want that to stay recessed".

**A switch, not a replacement.** `ANUBIS_DARK_RAISE=0.04` builds this version; unset, the build is `h29`'s, every dark face sunk 2 cm (checked: the default rebuilds to the same 3,111 base triangles and 234 decal faces, 0 off the surface). The raised build is saved apart, as `AnubisTurret_raised.blend` in the reference folder; `AnubisTurret.blend` stays the sunk `h29` build.

**Change.**

- `build_plate.py` `RAISE`, `build_pads`: the six panels and the four corners stand 4 cm proud of the plate on the same outlines, with an 8 mm chamfer across the top edge of each side that stands on a line (`PAD_CHAMFER`). The dark ring under the cone stays sunk 2 cm, and the toothed ring stands on its floor as before.
- Each corner's four faces (deck piece, bevel face, the skirt strip each side) are one pad, so the pads meet on the folds' bisectors without seams of their own. A pad is convex (the plate is convex under each patch), so it is built as the meet of half-spaces (`HalfSpace`, `add_convex`): its faces' planes lifted 4 cm, its walls, the chamfers and the floor. The first raised preview built each face as its own pad; where four met at a corner they shared faces and left 110 open or over-shared edges.
- A panel's sides stand square to its face; a corner's stand upright, because each seam runs up the skirt and on over the deck in one upright plane.
- `decals.py` `Hole.upright`: the lines round a raised corner are cut off along the same upright walls (square-to-face cuts left four pieces at the nose's seams 0.5 to 1 mm off the wall).
- The #36 at each panel's foot sits on the pad's top, 3 mm above where that top meets the floor's plane.

**Checks** on the saved raised `h30` build: height 4.14 m; triangles base 3,395, azimuth 20,327, elevation 17,322. Evaluated `Base_Plate`: 824 triangles, 0 open or non-manifold edges. Decal fit: 233 footplate decal faces; 114 are lines that end against a pad's wall (`check_decal_fit.py` reads 0 mm at those corners, as a corner touching the wall should; checked apart against the plate without the pads, where they sit at the 1.5 mm stand-off), 0 off the surface. `check_winding.py`: 42 closed parts, 0 inside out. `sweep_check.py`: 27 angles clear, the one pair that touches at rest skipped, collisions only at +47.5 and +50.0 degrees, beyond the 45 degree limit.

Renders: `renders/h30_top.png` (straight down, orthographic, 320 px per metre), `h30_sheet.png`, `h30_persp.png`, `h30_deck.png`, `h30_rear.png`, `h30_pedestal.png`, `h30_ring.png`, `h30_drive.png`, close-ups `h30_closeup_neck.png`, `h30_closeup_nose.png`, `h30_closeup_rearblock.png`, `h30_closeup_diag.png`, `h30_closeup_pad.png`.

## 2026-12-12: Raised pads only, bigger chamfers, a line on the ring's floor, the rear seam redrawn, vents on the panels

The owner, on the raised build `h30` (2026-12-12): "yeah I like that more. The raised dark metal pads need larger chamfers though all around, plus the outer corners are missing chamfers entirely. I still want a circle decal ring inside the recessed grey area just outside of the azimuth gear ring. I want to adjust the seams to follow the redlines on the attached image too" (`refs/footplate-markup-10-2026-12-12.png`), and "I want to add the oval vent decals where these cyan marks are located. They should be at 45 degree angles on the face" (`refs/footplate-markup-11-2026-12-12.png`).

**Change.**

- Raised is the only version: the `ANUBIS_DARK_RAISE` switch is gone, and `AnubisTurret.blend` is now this build. The six panels and four corners stand 4 cm proud; the ring under the cone stays sunk 2 cm.
- `PAD_CHAMFER` 8 mm to 16 mm, on every edge of a pad's top: along each wall, along each fold between two of a corner's four faces (the deck piece, the bevel face, the skirt strip each side; these had none), and along a corner pad's foot on the floor. The #36 at each panel's foot sits 3 mm above where the chamfer ends (`PAD_EDGE_GAP`).
- A closed line (128 segments) on the ring's sunk floor round the turning axis, 3 cm outside the toothed ring (radius 1.69 m; `Footprint.floor_line`, `FLOOR_LINE_GAP`).
- The rear block's seams, measured off markup 10 (matched to a top view, 350 px per metre): the seam across each side of the block now runs 0.28 m behind where the block's side begins (`REAR_SEAM`), inboard 0.105 m past the block-side border (`REAR_PAST`), then on a slant to the ring's rear side at 0.80 m out (`REAR_RIM`). The border along the block's side starts at that seam; the old run and step out from the ring are gone. The box lines at 0.66 m and the corner cut are unchanged.
- Two oval vents (Atlas3 #15, `PILL_SLOT`, 0.12 m long at its own proportions) on each panel's top face, 0.10 m in from each top corner and pointing at it, at 45 degrees across the face (`VENT_LENGTH`, `VENT_INSET`).
- `add_convex` drops each spare vertex once (the bigger chamfers made the convex hull list one vertex as both interior and unused, which `bmesh.ops.delete` refuses).

**Checks** on the saved `h31` build: height 4.14 m; triangles base 3,853, azimuth 20,327, elevation 17,322. Evaluated `Base_Plate`: 992 triangles, 0 open or non-manifold edges. Decal fit: 379 footplate decal faces; 114 are lines that end against a pad's wall (checked against the plate without the pads), 0 off the surface. `check_winding.py`: 42 closed parts, 0 inside out. `sweep_check.py`: 27 angles clear, the one pair that touches at rest skipped, collisions only at +47.5 and +50.0 degrees, beyond the 45 degree limit.

Renders: `renders/h31_top.png` (straight down, orthographic, 320 px per metre), `h31_sheet.png`, `h31_persp.png`, `h31_deck.png`, `h31_rear.png`, `h31_pedestal.png`, `h31_ring.png`, `h31_drive.png`, close-ups `h31_closeup_neck.png`, `h31_closeup_nose.png`, `h31_closeup_rearblock.png`, `h31_closeup_diag.png`, `h31_closeup_pad.png`.

## 2026-12-12: Footplate bolts back on, at 45 mm, after the owner's drawing

The owner, after a proposal of my own (bolts only on the dark pads) that they rejected outright: "what you proposed was god awful trash. I still need bolts dude", and "where are my bolts?". Their bolts are the red dots on `refs/footplate-mockup-2026-12-12.png`, laid out in `h1` and switched off in `h10` ("do bolts after I'm happy with the seams"). Head size: the owner chose 45 mm over the cone's 30 mm.

**Change.**

- The `BOLTS` switch is gone; the footplate's bolts are always built. Every head is Atlas3 #14 at 45 mm (`FOOT_BOLT`).
- A bolt is placed over the plain surface as before, then seated on the plate as built (`Side.seat`: a ray straight in from 6 cm out). Where it lies over a raised pad it sits on the pad's top with a dark head (`Atlas3_Darker`); a head that would not lie flat (over a chamfer, a pad's wall or an edge) is left out.
- The places are the drawing's: a pair across each seam near the deck's fold and near the floor (the neck seam, the rear seam and the seams each side of the four dark corners; on a corner's side the head is on the corner's top), a pair beside each seam's end at the dark ring and one at its border corner, one inside each corner of the prow and rear block borders, one at the prow strip panel's inner corner.
- New: a bolt on the skirt outside each side panel's leg near the floor, the drawing's dots at those faces' bottom corners (left out in `h1`), at the same height as the seams' foot pairs (`FOOT_RISES`).
- Gone: the bolt on the deck above each side panel's end (`PANEL_BOLT`). The dark ring's line now runs 6 cm in from those folds, so no 45 mm head fits between them.

80 bolts in all. The rear seam (moved back in `h31`) and the seam beside the tail's dark corner are 0.20 m apart on the block's skirt, so their pairs make an even row of four at 0.10 m.

**Checks** on the saved `h32` build: height 4.14 m; triangles base 4,005, azimuth 20,327, elevation 17,322. Evaluated `Base_Plate`: 0 open or non-manifold edges. Decal fit: 459 footplate decal faces; 114 are lines that end against a pad's wall (checked against the plate without the pads), 0 off the surface. `check_winding.py`: 42 closed parts, 0 inside out. `sweep_check.py`: 27 angles clear, the one pair that touches at rest skipped, collisions only at +47.5 and +50.0 degrees, beyond the 45 degree limit.

Renders: `renders/h32_top.png` (straight down, orthographic, 320 px per metre), `h32_sheet.png`, `h32_persp.png`, `h32_deck.png`, `h32_rear.png`, `h32_pedestal.png`, `h32_ring.png`, `h32_drive.png`, close-ups `h32_closeup_neck.png`, `h32_closeup_nose.png`, `h32_closeup_rearblock.png`, `h32_closeup_diag.png`, `h32_closeup_pad.png`.

## 2026-12-12: Rear block bolts thinned where two seams' pairs crowded one panel

The owner on `h32`: "ok I like it, at the back side on the white paint you have a few bolts too close to each other though inside a panel".

**Change** (`rear_decals`, `skirt_seam`, `skirt_bolts`):

- The rear seam (moved back in `h31`) and the seam beside the tail's dark corner are 0.20 m apart on the block's skirt, so each row (near the fold, near the floor) had two bolts 0.10 m apart in the white strip between them. Each row now has one bolt centred in the strip; the rear seam keeps its bolt on the other side, and the corner's seam its bolt on the dark corner.
- The deck bolt just behind the rear seam's end on the border is gone: it was 0.12 m from the corner's bolt in the same small deck panel.
- `skirt_seam` takes which sides of the seam get bolts (`flanks`); `skirt_bolts` lays a fold-and-foot pair of rows on any lines down a skirt face.

74 bolts in all (80 before).

**Checks** on the saved `h33` build: height 4.14 m; triangles base 3,999, azimuth 20,327, elevation 17,322. Evaluated `Base_Plate`: 0 open or non-manifold edges. Decal fit: 453 footplate decal faces; 114 are lines that end against a pad's wall (checked against the plate without the pads), 0 off the surface. `check_winding.py`: 42 closed parts, 0 inside out. `sweep_check.py`: 27 angles clear, the one pair that touches at rest skipped, collisions only at +47.5 and +50.0 degrees, beyond the 45 degree limit.

Renders: `renders/h33_top.png` (straight down, orthographic, 320 px per metre), `h33_sheet.png`, `h33_persp.png`, `h33_deck.png`, `h33_rear.png`, `h33_pedestal.png`, `h33_ring.png`, `h33_drive.png`, close-ups `h33_closeup_neck.png`, `h33_closeup_nose.png`, `h33_closeup_rearblock.png`, `h33_closeup_diag.png`, `h33_closeup_pad.png`.

## 2026-12-13: Footplate markings: axis pointers, a caution sign and two stencil codes

The owner: "now lets do the other decals on the footplate". From the 24-piece sheet (`renders/h34_decal_candidates.png`) they ruled out "4, 14, 17, or 18" (the yellow and black stripes, the TYPE A barcode label, the perforated plate and the louvre). A rough preview of three marking groups followed; the owner kept all three.

**Change** (`marking_decals` in `build_plate.py`; four Atlas2 boxes in `decals.py`, which links `Atlas2` with the other decal materials):

- **Axis pointers:** two white triangles (Atlas2 #7), 0.10 m across the base, on the centre line 0.13 m ahead of and 0.13 m behind the ring's line, each pointing at the turning axis.
- **Caution sign:** one CAUTION MOVING PARTS sign (Atlas2 #17), 0.21 m wide, on the rear deck 0.35 m to the gun's right of the centre line and 0.36 m behind the ring's line, read from behind the turret.
- **Stencil codes:** white codes 28 mm tall, centred under the top line of two dark side panels and set on the raised pad's face: MXS-2859-B (Atlas2 #41) on the front panel on the gun's left, the serial (Atlas2 #49) on the rear panel on the gun's right. Each reads upright from outside.

**Checks** on the saved `h34` build: height 4.14 m; triangles base 4,007, azimuth 20,327, elevation 17,322. Evaluated `Base_Plate`: 0 open or non-manifold edges. Decal fit: 458 footplate decal faces; 114 are lines that end against a pad's wall, 0 off the surface. `check_winding.py`: 42 closed parts, 0 inside out. `sweep_check.py`: 27 angles clear from -20 to +45 degrees, the one pair that touches at rest skipped.

Renders: `renders/h34_top.png` (straight down, orthographic, 320 px per metre), `h34_top_markings.png` (its crop around the ring), `h34_sheet.png`, `h34_persp.png`, `h34_deck.png`, `h34_rear.png`, `h34_pedestal.png`, `h34_ring.png`, `h34_drive.png`, `h34_front.png`, `h34_side.png`, close-ups `h34_closeup_neck.png`, `h34_closeup_nose.png`, `h34_closeup_rearblock.png`, `h34_closeup_diag.png`, `h34_closeup_pad.png`.

## 2026-12-13: Cone seams follow the drum; a lip with a hazard stripe

The owner: "I want the seam style to kinda follow the seams on the barrel body of the gun rather than 5 arbitrary mismatched panels. Come up with something interesting but not too crazy, and have critic review it while I step away from my PC. I want to do a small lip at the bottom edge of the cone with a hazard stripe decal too. I do like the multi-panel kind of look with the #36 decals on the sides that look like pull points to open them." The "barrel body" is the gun's round white drum, which stands on the dark turning plate right above the cone.

**The drum's seams**, read from its decal mesh (`Decals_DrumSeams_Az`): a belt seam 0.115 m above its foot and one near its top; upright seams at 29.7 and 150.3 degrees each way from the front, beside its central channel; bolts just inside the belts, about 8 cm from the upright seams; four slanted slot vents low on each side.

**Change** (`build_azimuth.py`: `cone_surfaces`, `cone_shell`, `cone_decals`, `corner_bolts`, `side_vent`, `hazard_stripe`; `Revolved.recess` in `revolved.py`; the stripe piece in `decals.py`):

- **Facets:** the cone has 90 facets of 4 degrees (64 before), so every upright seam, bolt and vent slot below lies on a facet's middle.
- **Belts:** a belt seam 0.115 m below the cone's top, mirroring the drum's across the dark plate, and one 0.15 m above the lip.
- **Upright seams:** at 30 and 150 degrees each way, continuing the drum's, and at 70 and 110 between. That makes one wide front panel, the drive's access cover stencilled AZIMUTH DRIVE (50 mm letters), and three equal panels each side. The belts stop at the 150-degree seams beside the breech pit and turn into them with the usual 7.5 mm corner chamfer.
- **Bolts:** a 45 mm bolt in each panel corner, 8 cm from the upright seam on both rows and 4.5 cm inside the belt.
- **Pull recesses:** one #36 recess, 0.45 m long, at mid-height on the front side of every upright seam, its wide edge on the seam as on the footplate. The front panel has one at each edge; each side panel has one at its rear edge.
- **Vents:** three of the drum's slanted slots (Atlas3 #15, 68 by 160 mm, tilted 24 degrees with the top toward the front), centred low on each side's middle panel.
- **Lip:** 7 cm tall and 1.5 cm proud of the cone's foot, with a 12 mm chamfer and a flat ledge in to the cone. The yellow and black stripe (Atlas2 #66) is 4 cm tall and laid half as long again as the piece's own 45 degrees. It runs one quad per facet, its pattern carried on unbroken, round the front to 5 mm short of the line under each wall of the breech pit's slot (the owner: "run the stripe right to the slot"). The slot ends about 0.2 m above the lip, so the lip runs on unbroken behind it.

**Critic rounds** (fresh Fable critics, shown the old cone, the drum's close views, the footplate and the owner's words):
- **c1:** "ready to show the owner". The critic asked for single recesses beside the seams instead of back-to-back pairs, which read as one latch. It also asked for bolts at a constant distance from the seams, the foot belt raised (three lines crowded the lip), a larger stencil, and the drum's vent echoed on the cone.
- **c2:** the vents nearly lined up with the drum's, which looked like a mistake, so they were centred on their own panel. The recesses were lengthened from 0.30 to 0.45 m. The stripe was made coarser (it read as a dotted line) and ended under the 150-degree seams.
- **c3:** no real problems.
- **Not taken:** more detail on the front panel. A bolt on its centre line would lie across two facets.

The owner on c3: "go, run the stripe right to the slot".

**Checks** on the saved `h35` build: height 4.14 m; triangles base 4,011, azimuth 21,815, elevation 17,322. Cone decal fit: 301 faces, every corner its stand-off above the evaluated `Az_Cone`. `Az_Cone`: 0 open or non-manifold edges. Evaluated `Base_Plate`: 0. Footplate decal fit: 458 faces, 114 lines ending against a pad's wall, 0 off. `check_winding.py`: 42 closed parts, 0 inside out. `sweep_check.py`: 27 angles clear from -20 to +45 degrees, the one pair that touches at rest skipped.

Renders: `renders/h35_cone_frontleft.png`, `h35_cone_left.png`, `h35_cone_rearleft.png`, `h35_cone_front.png`, `h35_cone_lip.png`, `h35_cone_seam.png`, `h35_cone_slot.png` (with the gun), `h35_top.png` (straight down, 320 px per metre), `h35_sheet.png`, `h35_persp.png`, `h35_pedestal.png`, `h35_deck.png`, `h35_rear.png`, `h35_ring.png`, `h35_drive.png`, `h35_front.png`, `h35_side.png`; the c3 preview the owner approved, `h35_preview_cone_*.png`.

## 2026-12-13: Footplate and cone seams drawn the way the gun's drum draws its own

The owner on `h35`: "The seams don't match between the gun body and the cone pedestal and the rest of the footplate".

**Cause.** Every seam is the same piece, Atlas4 #3 (34 px across), laid 16 mm wide. The Artemis drum maps all 34 px across those 16 mm: a thin dark core between lighter edges. The footplate and the cone mapped only the middle 15 px (since base round 3, when a critic called the seams faint), so their dark core was about twice as wide and the lines read heavier and darker.

**Change** (`decals.PANEL_LINE`): the footplate and the cone map all 34 px, as the drum does. Positions and widths are unchanged. The owner saw the before and after (`renders/h36_preview_seams_cone.png`, `h36_preview_seams_deck.png`) and said "Go".

`design.md` is brought up to date on two points. The panel lines are decals, no longer slabs. The built version is clear from -20 to +45 degrees of elevation, no longer +20.

**Checks** on the saved `h36` build: height 4.14 m; triangles base 4,005, azimuth 21,815, elevation 17,322. Cone decal fit: 301 faces, 0 off. `Az_Cone` and the evaluated `Base_Plate`: 0 open or non-manifold edges. Footplate decal fit: 458 faces, 114 lines ending against a pad's wall, 0 off. `check_winding.py`: 42 closed parts, 0 inside out. `sweep_check.py`: 27 angles clear from -20 to +45 degrees.

Renders: `renders/h36_cone_frontleft.png`, `h36_cone_left.png`, `h36_cone_rearleft.png`, `h36_cone_front.png`, `h36_cone_lip.png`, `h36_cone_seam.png` (with the gun), `h36_top.png` (straight down, 320 px per metre), `h36_sheet.png`, `h36_persp.png`, `h36_pedestal.png`, `h36_deck.png`, `h36_rear.png`, `h36_ring.png`, `h36_drive.png`, `h36_front.png`, `h36_side.png`, close-ups `h36_closeup_neck.png`, `h36_closeup_nose.png`, `h36_closeup_rearblock.png`, `h36_closeup_diag.png`, `h36_closeup_pad.png`.

## 2026-12-13: Radome detail as decals, a slab nose, the arm at the radome's middle

The owner, choosing what comes next: "Radome look pass: give the radome and its arm seams, bolts and decals in the same style as the cone and footplate". On paint they kept the shell fixed white, with seams in the dark decal variant, "so they read as darker, heavier lines than the gun body's".

**Change** (`build_azimuth.build_radome`, `radome_decals`, `hatch`, `over_edge`, `mount_decals`):
- **Decals, not geometry.** The 3D seam strips, rim bolts, port rings, slot, belts and mount bolts are gone. Seams are Atlas4_Darker and bolts, ports, slots and pulls are Atlas3_Darker on the white shell, as the owner picked. On the paintable arm they are the Colorable variants.
- **Four seams**, at 45 and 135 degrees each way from the top. They start at a belt on the cone, 0.14 m up from the nose, cross the cone's bevelled edge onto the drum (a short run lies on the bevel) and run to a belt 0.10 m ahead of the drum's rear end. There were eight at first; the owner: "way too many radial seam lines on that radome". The drum also had a front belt at first, which cut each line in two at the edge; the owner: "they STILL don't connect with the barrel portion of the radome".
- **Bolts:** a 45 mm bolt in each panel's four corners: at the cone's belt and at the drum's rear belt, one facet in from the seams.
- **Hatch:** the outboard panel. It has two round ports (Atlas3 #10, 0.13 m), the gun drum's three slanted slots at 75%, and a #36 pull, 0.32 m long, on each of its two seams, reaching into it.
- **Nose:** a solid grey slab, 0.93 m across and 3.5 cm thick. On its face are a seam ring 5 cm in from the edge, the four seams carried in from the ring, and a round slotted grille 0.40 m across (Atlas3 #2). It replaces the dark bolted bezel round a recessed face. The owner: "the front should be more of a slab rather than a clamp plate". A first slab, 7 cm thick and plain, drew "too thick and needs details".
- **Rear face:** a round cover, a seam ring at 0.60 m with eight bolts inside it.
- **Arm:** the owner: "the arm is too low, I want it level with the middle height of the radome". The gun body's wall stands upright only to z 0.86, then turns in to its top chamfer, so a 24 cm beam at the old radome height left no room for a flat foot plate above it. Three ways were drawn to scale (`h37_foot_options.png`): a foot block reaching over the chamfer, a beam 14 cm tall, or the radome 6 cm lower. The owner picked "C": the radome is 6 cm lower (centre 0.27 m above the bore) and the arm 6 cm higher, so they meet. The foot is a flat plate 0.30 m tall with a bolt in each corner beside the beam. The elbow is a bolted corner piece, with a seam round each leg 3 cm beyond the inner corner and two bolts on the cut-off face. The back plate has four bolts either side of the beam.
- `Revolved` gained a frame (a surface about another axis, the radome's), a phase (facet middles at the top and sides), `wrapped` (a piece split over facets), and one mitred run per plane on a flat ring.

**Critic rounds** (one Fable critic, kept across rounds, shown the cone pedestal's renders, the Aryx turret radome and the owner's words):
- **r2:** the pulls were too short and the slots too big for the panel. Facet joins showed as ticks on the curved seams. The rear face's spokes floated. The arm's single mitre line read as a stray line. All fixed.
- **r3:** "ready to show the owner". The owner then changed the seams, nose and arm as above.
- **r7:** "ready for the owner's final round". The front corner bolts floated mid-panel once the drum's front belt went, so they moved to the cone's belt. The hatch's ports and slots moved 4.5 cm forward to centre them on the panel.
- **Not taken:** bolts round the slab's rim, which is the clamp plate the owner turned down. A stencil code on the top panel was not taken either.
- **Open for the owner:** the critic thought the slab's four seams round the round grille could read as a loudspeaker. The alternative is to stop them short as tabs, so the grille sits on an unbroken disc.

**Checks** on the saved `h37` build:
- Height 4.07 m (the radome top was the highest point). Triangles: base 3,999, azimuth 20,079, elevation 17,322.
- Radome decal fit: 264 faces, every corner its stand-off above the evaluated `Az_Radome*` parts.
- Cone decal fit: 301 faces, 0 off. `Az_Cone` and the evaluated `Base_Plate`: 0 open or non-manifold edges.
- Footplate decal fit: 458 faces, 114 lines ending against a pad's wall, 0 off.
- `check_winding.py`: 11 closed parts, 0 inside out. It was 42; the 3D radome bolts, strips and rings were closed parts.
- `sweep_check.py`: 27 angles clear from -20 to +45 degrees.

`design.md`: the radome paragraph, the radome top's height (4.08 m) and the materials list are brought up to date. Bolts are decals now, so the Anubis's own parts no longer use `Metal_Dull`.

Renders:
- Radome: `renders/h37_radome_right.png`, `h37_radome_frontright.png`, `h37_radome_rearright.png`, `h37_radome_front.png`, `h37_radome_top.png`, `h37_radome_mount.png`, `h37_radome_sheet.png`.
- Base set: `h37_top.png` (straight down, 320 px per metre), `h37_sheet.png`, `h37_persp.png`, `h37_pedestal.png`, `h37_deck.png`, `h37_rear.png`, `h37_ring.png`, `h37_drive.png`, `h37_front.png`, `h37_side.png`.
- Previews the owner saw: `h37_preview_radome_*` (four seams, thick slab), `h37_preview2_radome_*` (thin slab, raised arm on a deep foot block), `h37_preview3_radome_*` (seams over the edge).
- `../h37_foot_options.png`: the foot choice.

## 2026-12-13: Radome slab as on the Aryx turret, an edge belt, a rectangular vent, lighter seams

The owner, on the h37 radome: "the radome front slab still needs more work, it still doesn't match the game screenshots", then "the slab is too large, too thick, and needs the 4 notches around it", "I want a seam centered on that edge between the barrel and the cone transition", "remove the 3 angled pill vents, I want a rectangular looking vent hole", "get the inner black rect opening of #1, cut out the outline", "move it left so it is butted up against the seam", and on the seams "they look too contrasted right now", "go with Keen's classic seam".

**Change** (`build_azimuth.build_radome`, `slab_outline`, `slab_loops`, `radome_decals`, `edge_belt`, `mitred_lift`, `hatch`; `decals.line_piece`):
- **Slab:** 0.72 m across (was 0.88 m, flush with the cone's front edge), so an 8 cm white margin of the cone's front face shows round it, as on the Aryx turret's front screenshot. It stands 1.6 cm proud (was 3 cm) with an 8 mm chamfer on its front edge. Four notches, one 7.5 degree facet wide and 2.5 cm deep, are cut straight into its rim at the top, the bottom and both sides, between the four seams. The slab is one lofted outline: back ring 1 cm inside the cone, side, chamfered front. Its round grille and the four seams across it are gone (the r8 preview); a dark seam ring sits 6 cm in from its edge, clear of the notches.
- **Edge belt:** a belt centred on the cone's edge onto the drum, folded over the shell's 6 mm bevel there: per facet a strip on the cone, one on the bevel and one on the drum, sharing the line's width (and its V across) by their length across it. The folds are mitred (`mitred_lift`), so the strips meet without a crack. The four lengthwise seams cross it.
- **Hatch vent:** the three slanted pill slots are replaced by one rectangular vent hole: only the black opening inside Atlas3 #38 with its inner wall (uv 0.6543, 0.1543 to 0.8457, 0.2207, 392 x 136 px), the rounded frame cut off. It is 0.22 m long and 0.076 m tall, lying along the drum on the hatch's middle facet, its rear end butted against the rear belt's front edge (worked out from the belt, so it follows it). A sheet of seven rectangular vent pieces is `renders/h38_vent_candidates.png`; the owner took #1 (Atlas3 #38).
- **Lighter seams:** every seam on the white shell (the cone belt, the edge belt, the four lengthwise seams, the drum's rear belt and the rear face's ring) is now Keen's classic panel seam, `Decals_Atlas_A_01` #58, on the plain `Decals` material: a groove with one bevelled side in a fixed mid grey, its colour independent of paint. Atlas4 #3 in its Darker variant read too dark on the white. The ring on the dark slab keeps Atlas4_Darker, matching the slab. `decals.LINE_PIECES` maps a material to its line piece; `Decals.seam` and `edge_belt` take their V box from it. The options rendered on the radome: `renders/h38_seam_options.png` (1 the old seams, 2 #58, the pick, 3 Decals #52, 4 Atlas4 #3 Colorable).

**Checks** on the saved `h38` build:
- Height 4.07 m. Triangles: base 4,001, azimuth 20,769, elevation 17,322.
- Radome decal fit: 401 faces, 0 off the evaluated `Az_Radome*` parts.
- Cone decal fit: 301 faces, 0 off. `Az_Cone` and the evaluated `Base_Plate`: 0 open or non-manifold edges.
- Footplate decal fit: 458 faces, 114 lines ending against a pad's wall, 0 off.
- `check_winding.py`: 11 closed parts, 0 inside out.
- `sweep_check.py`: 27 angles clear from -20 to +45 degrees.

**Critic** (Fable, round r8): ready. The notches, the even white margin, the concentric ring and the edge belt's folds read cleanly, and the lengthwise seams cross the belt unbroken. Its notes: the vent's rear end touches the rear belt (it abuts by construction, the vent ending at the belt's front edge, so the two decals do not overlap); the bolts and the hatch's pulls, still the dark variant, are now the darkest marks on the white shell (left to the owner); and `h38_persp.png` matches `h36_persp.png` because the base set's perspective view shows only the fixed base, which has not changed since h36.

`design.md`: the radome's slab, its decal scheme and the panel line paragraph (the radome's classic seams) are brought up to date.

Renders:
- Radome: `renders/h38_radome_right.png`, `h38_radome_frontright.png`, `h38_radome_rearright.png`, `h38_radome_front.png`, `h38_radome_top.png`, `h38_radome_mount.png`, `h38_radome_sheet.png`.
- Base set: `h38_top.png` (straight down, 320 px per metre), `h38_sheet.png`, `h38_persp.png`, `h38_pedestal.png`, `h38_deck.png`, `h38_rear.png`, `h38_ring.png`, `h38_drive.png`, `h38_front.png`, `h38_side.png`.
- Previews the owner saw: `h38_preview_slab_*` (flush 3 cm slab), `h38_preview2_slab_*` (the 0.72 m notched slab and the edge belt, with the Aryx turret compared), `h38_preview3_vent_*` (#38 whole), `h38_preview4_vent_*` (its opening only), `h38_preview5_vent_*` (butted against the rear belt), `h38_vent_candidates.png`, `h38_seam_options.png`.

## 2026-12-13: Light radome bolts to match the seams

The owner, after h38's lighter seams: "make the bolts lighter to match the seams", then "number 1" from a sheet of the eleven bolt heads on `Decals_Atlas_A_01`.

**Change** (`decals.LIGHT_DETAILS`, `CLASSIC_BOLT`, `BOLT_PIECES`, `Decals.bolt`; `build_azimuth.radome_decals`): the bolts on the radome's white shell (two in each panel's corners by the cone's belt and by the drum's rear belt, and eight round the rear cover) are bolt head #1, a round head with two opposed notches in light bare metal (uv 0.0034, 0.9712 to 0.0278, 0.9971, 50 x 53 px), on the plain `Decals` material with the seams. They were Atlas3 #14 in its Darker variant. `Decals.bolt` takes its head from `BOLT_PIECES` by material. The ports, the vent, the hatch's pulls and the arm's bolts on its dark plates stay dark. The preview first showed head #3 (a dome in a recessed ring); the first sheet numbered its tiles apart from Keen's numbers, and the owner asked "if I say 11 how do you know which 11?", so it was remade with Keen's numbers only (`renders/h39_bolt_heads_numbered.png`).

**Checks** on the saved `h39` build:
- Height 4.07 m. Triangles: base 3,999, azimuth 20,769, elevation 17,322.
- Radome decal fit: 401 faces, 0 off. Cone decal fit: 301 faces, 0 off. `Az_Cone` and the evaluated `Base_Plate`: 0 open or non-manifold edges. Footplate decal fit: 458 faces, 114 lines ending against a pad's wall, 0 off.
- `check_winding.py`: 11 closed parts, 0 inside out. `sweep_check.py`: 27 angles clear from -20 to +45 degrees.

**Critic** (Fable, round r9): ready. Every head sits flat on its facet, clear of the seams; the heads now sit at or below the seams' contrast, so the ports, vent and pulls are the only dark accents. To expect in game: PlasticWhite is brighter than the renders' stand-in white, so the light heads will be fainter there.

`design.md`: the radome's bolts.

Renders:
- Radome: `renders/h39_radome_right.png`, `h39_radome_frontright.png`, `h39_radome_rearright.png`, `h39_radome_front.png`, `h39_radome_top.png`, `h39_radome_mount.png`, `h39_radome_sheet.png`, `h39_radome_bolts_zoom.png`.
- Base set: `h39_top.png`, `h39_sheet.png`, `h39_persp.png`, `h39_pedestal.png`, `h39_deck.png`, `h39_rear.png`, `h39_ring.png`, `h39_drive.png`, `h39_front.png`, `h39_side.png`.
- Previews the owner saw: `h39_preview_bolts_*` (head #3), `h39_bolt_heads.png` (two numbers per tile), `h39_bolt_heads_numbered.png`.

## 2026-12-13: Steel radome ports, arm rings and conduits, a lined gun pit, a dull metal foot band, matched hatches, 45 mm bolts, a closed floor under the gun

Round h40, built up over fourteen previews the owner steered.

**Radome and arm** (`build_azimuth.py`):
- The hatch's two round ports and the two #36 pulls on its seams are the decals' brushed steel variant, the light bolts' family (the owner: "What are you gonna do about the still dark bits?"). The vent stays black: its black is the hole.
- The arm's seams are four whole rings wrapping all four sides over the rounded edges, in the paintable variant: one on each leg 3 cm past the elbow's inner corner, one 4.4 cm from each end (the owner: "dumbass random seams on the radome arm, looks bad, incomplete"). A pair of bolts sits beside each ring on the top and both sides, on the long panel's side (`ARM_BOLT_IN`; "put the bolts in more logical places next to the seams").
- Under the beam a 6.4 cm power conduit runs between two 3.6 cm data cables from the drum to the radome's back plate, round the elbow on a 15 cm bend, held by three clamps, with a flange and hex gland nut at each end (`CONDUITS`, `build_conduits`; "power conduit running underneath the arm so it looks like data and electrical connections to the radome"). The foot plate reaches 12 cm lower so the fittings have somewhere to land. About 2,400 triangles.

**Cone pedestal** (`build_azimuth.py`, `build_base.py`). The owner tried an armoured front (one plate and two cheeks bolted on, then a fully plated pedestal) and kept the round cone: "I like the cone style more".
- The flared lip is gone. A separate band of `Metal_Dull` wraps the cone's foot, 1.2 cm proud and parallel to it, the cone's edge hidden inside it ("I think that ring should look like a separate", then "maybe chrome or a brighter metallic texture", then "metal dull" from a sheet of Chrome, Metal_Shiny and Metal_Dull). The hazard stripe runs all the way round it with no break; the pit's floor stays 10 cm above it.
- Five panels: upright seams at 30 and 90 degrees each way, and lines 6 cm outside the breech pit's walls, parallel to them, meeting the drum's seams at the top, so the belts close into a frame round the pit. The belts sit 5 cm from the cone's top edge and 5 cm above the foot band ("they need to reach closer to the top and bottom edges of the cone (and be evenly spaced from top to bottom too)"). A bolt in each panel corner.
- The front panel carries an ACCESS 02 hatch under the AZIMUTH DRIVE stencil, matched to the footplate's ACCESS 01 (0.88 x 0.64 m, cut corners, four corner slots, a recess along its top; both take their sizes from `decals.ACCESS_HATCH`), with two hinge pockets over each hatch's bottom seam ("Make that access 2 panel match the access 1 panel in size and decals", "put them centered on the bottom of both of those panels, over the seam decal"). The panels beside it have four slanted vent slots like the drum above; the rear panels two steel round ports and a #36 pull.

**Gun pit** (`breech_pit.py`, `build_azimuth.py`):
- Lined with `PaintedMetal_Darker` (BlackMetal read as a hole: "too dark, looks odd").
- The faces the pit cuts into the cone, turning plate and saddle had no texture mapping (one pixel of the material each); the cutter now carries UVs ("you have missing textures here ... I can see inside surfaces").
- Decals redone so every line closes or runs edge to edge ("lines just arbitrarily end, they're all the same and its boring"): a seam at each join, a bolt row on the turning plate's band, two hazard bands with a CAUTION MOVING PARTS sign between them, a drain grate on the lower floor, a bolted plate with an access panel on each wall.
- Under the gun: the open strip the owner marked ("BRO FIX THIS STUPID GAP I CAN SEE THROUGH THE GUN") was the Artemis's floor between the drum halves, a thin open shell 9 cm above the turning plate, cut open by the pit, plus a ring left from its old saddle post with its top deleted. Both are removed; a closed slab at the same height, paint and rounded front edge replaces them (`CHANNEL_FLOOR`, `Az_ChannelFloor`), and the pit cuts a lined edge into it. A cradle and a belly block added on the way were the wrong reading of the mark and are deleted with the saddle ("what the hell is ALL OF THIS", "make this part go away, I never asked for that either"). From the front you now see under the drum to the back of the turret: open air.

**Every turret** (`decals.py`, `import_gun.py`, `build_plate.py`):
- Every bolt head on the paintable white is 45 mm (`decals.BOLT`): footplate, cone, arm, and the Anubis's copy of the gun's drum, whose bolts were 26 mm; their rows moved off the seams to the cone's spacing (`BOLT_CLEAR`). The gun's dark trim bolts stay 26 mm: a 45 mm head would overhang the booms' strips by 6 mm ("I want all of those rivets on same paintable textures to be similar in size").
- Every seam corner of 45 degrees or more gets the 7.5 mm chamfer: the hatches' cut corners (they were missed) and the gun's seams, 32 corners on the rear boom panels and 22 on the drum (`_chamfer_seams`; "were all 45 degree angles excluded before", "Can you add the small chamfers on those seams on the gun body too?"). Four corners on the footplate's nose and tail border lines stay square: a seam ends at each.

**Skill checks** (the owner: "check the /se-dev-blender skill for checks on seams and decals and texture UV maps", "don't use fable"):
- Two zero-area seam pieces on the footplate: the empty-piece filter measured area in a way that lost precision 4 to 5 m from the origin. Fixed in `decals.area`.
- Footplate shading: the skirt's 12 and 14 degree folds shaded as one soft gradient, and the booleans' faces came flat with unmarked seams, so the pads and ring walls read as faceted curves. `PLATE_SHARP` is 10 degrees and `smooth_by_angle` marks folds on the finished mesh. The look is unchanged (0.14% of pixels differ).
- The gun's armour trim had one soft 6 degree fold from the Artemis: now hard.

No Fable critic: the owner, "don't use fable its a giant waste".

Renders:
- Hero shot: `renders/h40_hero_front_left.png` (2400 x 1350, barrel level: "not with the barrel up in the air like that").
- Previews the owner saw: `h40_preview_steel_*`, `h40_preview_arm_*`, `h40_preview2_arm_*`, `h40_preview2_conduit_zoom.png`, `h40_concept_pedestal.png`, `h40_cone_options.png`, `h40_preview3_cone_*`, `h40_preview4_armour_*`, `h40_preview5_cheek_options.png`, `h40_preview6_armour_*`, `h40_pedestal_compare.png`, `h40_preview7_*`, `h40_preview8_*`, `h40_preview9_*`, `h40_preview10_*`, `h40_preview11_*`, `h40_preview12_gun_chamfers.png`, `h40_preview12b_belly.png`, `h40_preview13_under_gun.png`, `h40_preview14_floor.png`, `h40_check_skirt_before_after.png`, `h40_check_barrel_preview.png`.

## 2026-12-13: Skill check faults fixed: sharp barrel folds, decals draped over folds, Artemis decal art squared

The owner, on the skill check report: "thats a dumbass excuse, why would you assume a block that isn't even done yet is correct? how about you ask me?", "all the fixes, not just that one, don't assume anything on another block overrides the skill, ask me", then "do the fixes". Round h41.

**Change:**
- **Barrel blades** (`import_gun.SOFT_FOLD_PARTS`): their 69 soft folds (up to 11 degrees) are hard edges, as the armour trim's in h40. The look barely changes.
- **Decals over folds** (`builders/drape.py`, new, run last in `build_all.py`): a flat decal face laid across a fold in its surface, or tilted off it, is cut at the fold and each part laid 1.5 mm off its own face, mitred where they meet. Panel line parts stay welded so their strokes run unbroken; other parts stay separate. Cuts that would leave a strip under 0.3 mm are skipped. 615 faces draped across nine decal objects, most on the Artemis's own panel lines, ports and bolts (some were bent round a curve that is not the surface's).
- **Stretched Artemis art** (`import_gun.SQUARE_TEXELS`): pieces whose art the Artemis stretched more than 5% are squared in the Anubis's copy: the drum's pill slots and the rear access panel shrink, the MXS-2859-B and OB40-E stencils grow (to 36 and 40 mm tall), and the breech's tall slots narrow as whole slots.
- **The Anubis's own decals** (`decals.py`, `build_azimuth.py`): bolt heads take their piece's proportions, the hatch slots are 42.3 mm wide (were 40, stretched 6%), and the cone's vent slots 144.7 mm long (were 160) to match the drum's.

**Checks** on the saved h41 build:
- Height 4.07 m. Triangles: base 4,017 to 4,029 (the footplate's exact booleans vary by a few faces from build to build, as in earlier rounds), azimuth 24,020, elevation 17,612.
- `shading_check`: PASS, 0 faults (the barrel was the last). `scene_checks`: PASS.
- `keen_check`: 38 PASS, 9 WARN, 5 INFO. Decals inside their face: PASS (94% in h40). Decal art unstretched: 47%, PASS (band 43 to 93). Panel line strokes: median 0.96 m, PASS.
- `check_winding.py`: 29 closed parts, 0 inside out. `sweep_check.py`: 27 angles clear from -20 to +45 degrees on 8 headings. Pit decal fit: 69 faces, 0 off.

**Still stretched, waiting on the owner's pick** (each changes the look; `renders/h41_options_vents_stripe_gear.png`):
- The cowl vents: 12 slatted vents (Atlas3 #24) on the flat tops of the two cowls round the drum, each run of 314 mm stretched 3 times and the short ones 1.3 times. keen counted their 60 decal pieces. `import_gun.COWL_VENTS` holds "fill" (three whole vents per run) and "one" (one whole vent per run); it stays "stretched".
- The foot band's hazard stripe, stretched 1.5 times.
- The toothed ring under the cone: its gear band squeezed 3 times.

The remaining WARNs (3-facet rounds, smooth edges under 35 degrees, plain big faces, sign size and inset, Yellow density, VeryDark as shadow fill, plain Emissive) are style calls for the owner; decal snapping is a stage 2 step.

Renders: `renders/h41_vents_where.png`, `h41_fixes_barrel.png`, `h41_fixes_breech_drum.png`, `h41_fixes_stencils_panel.png`, `h41_options_vents_stripe_gear.png`.

## 2026-12-13: Cowl vents as the catwalk grille, a 60 mm hazard stripe, gear blocks at their own spacing

The owner, on `renders/h41_options_vents_stripe_gear.png`: of the cowl vents, "Can you make these cowl vents just use the grated catwalk texture thats already right there?"; of the 60 mm stripe, "This looks better"; of the gear blocks 16 cm apart, "This also looks better". Round h42.

**Change:**
- **Cowl vents** (`import_gun._relay_vents`, `_grille_box`): the "grated catwalk texture" is the vent grille (`Decals_Atlas_A_01` #30, a grid of pill slots 57.5 x 23 px apart) the Artemis lays round the cowls' inner curve at 0.81 mm per px. Each of the 12 vent pockets on the cowl tops now holds that grille instead of the slatted vent: whole slots along the pocket from mid gap to mid gap and as many whole rows across as fit, centred, so the 314 mm pockets carry 7 x 3 slots and the 136 mm ones 3 x 3, at 0.78 to 0.79 mm per px. The grille faces take the `Decals` material from `Decals_WarningsAndLugBolts`, as the catwalk does. The fill and one-vent options are gone.
- **Hazard stripe** (`build_azimuth.STRIPE_H`, `hazard_band`): 60 mm tall at the piece's own 45 degrees. `STRIPE_STRETCH` is gone, so the breech pit's two hazard bands are at their own 45 degrees too.
- **Gear band** (`build_base.TOOTH_ASPECT`, `build_gear`): the blocks round the toothed ring under the cone are spaced at their own proportion to the band's height, a whole number round the ring (65, about 16 cm apart); they were squeezed 3 times (200, 5 cm apart).

**Checks** on the saved h42 build:
- Height 4.07 m. Triangles: base 4,019 to 4,025, azimuth 24,024, elevation 17,612.
- `shading_check`: PASS. `scene_checks`: PASS. `keen_check`: 38 PASS, 9 WARN, 5 INFO, the same rules as h41; decal art unstretched 51% (47% in h41). Stretched decal faces: 21 (176 in h41), all thin strips of the drum's draped pill slots and one bolt sliver, 5 to 8% off.
- `check_winding.py`: 29 closed parts, 0 inside out. `sweep_check.py`: 27 angles clear from -20 to +45 degrees on 8 headings. Pit decal fit: 71 faces, 0 off.

`design.md`: the cowl vents, the stripe's height.

Renders: `renders/h42_vents_grille.png`, `h42_vents_grille_zoom.png`, `h42_hazard_60mm.png`, `h42_gear_blocks.png`.

## 2026-12-13: Bevels over 20 mm as 3-facet rounds

The skill's `keen_check` warned that Keen rounds bevels over about 20 mm with 3 facets (on about half its large-grid blocks) while every Anubis bevel in that range was one flat facet. The owner, going through the style warnings one at a time, asked for a preview, then picked "All three" from `renders/h43_preview_rounds.png`. Round h43.

**Change:**
- **Footplate folds** (`build_plate.ROUND_SEGS`, `PLATE_SMOOTH`, `harden_soft_folds`): the 12 mm bevel on every fold sharper than 20 degrees is a 3-facet round of the same size. The plate shades smooth under 35 degrees (Keen's figure) so a round reads as one curve; the folds too shallow to bevel but sharper than 10 degrees (the skirt's 12 and 14 degree folds) are marked hard, so the shading check's soft-fold fault stays fixed.
- **Dark pads** (`HalfSpace.rounded`, `pad_bounds`): every edge of a pad's top is rounded in 3 facets, 16 mm back on each face, in place of one chamfer plane: each facet is a chord of the arc tangent to both faces there.
- **Radome arm elbow** (`build_azimuth.ELBOW_ROUND`, `round_corner`, `rounded_outline`): both corners of the elbow's cut-off are rounded in plan in 3 facets, 35 mm back along each face (the size the beam's bevel came out there), so the cut-off and its corners read as one curved bend. The rings beside the elbow keep their 3 cm from where the round starts.

**Checks** on the saved h43 build:
- Height 4.07 m. Triangles: base about 5,020 to 5,040 (about 1,000 more; the footplate's exact booleans vary by a few faces from build to build), azimuth 24,064, elevation 17,612.
- `shading_check`: PASS. `scene_checks`: PASS. `keen_check`: 39 PASS, 8 WARN, 5 INFO; "Above about 20 mm, round the edge with 3 facets" PASS at 92% (0% in h42).
- `check_winding.py`: 29 closed parts, 0 inside out. `sweep_check.py`: 27 angles clear from -20 to +45 degrees on 8 headings.
- Decal fit: pit 71 faces, 0 off; radome and arm 554 faces, 0 off; footplate 538 faces, 161 off, all of the expected kind (lines ending against a pad's wall, and hip seams whose side corners touch the next skirt face; those now run 4 mm on over the bottom edge's round, 30 more pieces).

`design.md`: the rounds, the elbow.

Renders: `renders/h43_preview_rounds.png` (the preview the owner picked from).

## 2026-12-13: Edges under 35 degrees shaded smooth, as Keen's are

The skill's `keen_check` warned that Keen's blocks shade about 93% of their edges under 35 degrees smooth (PASS band 83 to 99%) while the Anubis shaded 70% so. Most of the gap was two faults: a bevel copies the sharp mark of the fold it replaces onto every edge it makes, so h43's 3-facet rounds (footplate, pads, pedestal, bull gear) and every 1-segment chamfer were shaded hard; and the dark pads' boolean pieces came flat shaded, which hardened all their edges. The rounds fix is part of the owner's h43 pick ("shaded smooth, as Keen's are"); for the chamfers, a scratch copy shaded by Keen's 35 degree rule passed both checks and doesn't show at normal viewing distance, and the owner picked "Shade by Keen's rule". Round h44.

**Change:**
- **Every built part** (`common.finalize`, `KEEN_SMOOTH`, `mark_unbevelled_sharp`, `add_smooth_by_angle`): edges under 35 degrees shade smooth by default (was 30). Before a bevel, only the folds it leaves alone and that pass the part's angle are marked hard; Blender's Smooth by Angle modifier then marks the finished mesh by angle, ahead of the weighted normals, so rounds and chamfers shade by their own angles. The radome shell and slab drop their 25 degree setting (from round 0).
- **Footplate** (`build_plate`): its booleans go ahead of that modifier, so the plate's own Smooth by Angle step and `harden_soft_folds` are gone; `finalize` marks its unbevelled 10 to 20 degree folds hard (`PLATE_SHARP`). The boolean pieces are shaded smooth (`cut_from_plate`).
- **Imported gun parts** (`import_gun._keen_shading`): the Artemis's hard marks on bevelled edges and on folds under 35 degrees are cleared and the same modifier added, on every part except the barrel blades and the armour trim, which keep the folds made hard in h41 for the shading check.

**Checks** on the saved h44 build:
- Height 4.07 m. Triangles unchanged: base about 5,020 to 5,040, azimuth 24,064, elevation 17,612.
- `shading_check`: PASS. `scene_checks`: PASS. `keen_check`: 39 PASS, 7 WARN, 5 INFO; "Edges under 35 degrees (shaded smooth)" PASS at 90% (70% in h43). The barrel blades are most of what stays hard (184 m of 197 m).
- `check_winding.py`: 29 closed parts, 0 inside out. `sweep_check.py`: 27 angles clear from -20 to +45 degrees on 8 headings.
- Decal fit: pit 71 faces, 0 off; radome and arm 554 faces, 0 off; footplate 538 faces, 161 off, all of the expected kind (as in h43).

`design.md`: the shading rule.

## 2026-12-13: Plain big faces kept as they are; the rear deck's caution sign removed

Style warnings 3 and 4 of `keen_check`, put to the owner one at a time. Round h45.

- **Plain big faces** (warning 3): Keen leaves about half its big faces with no decal detail (53%; PASS from 31%); the Anubis leaves 19 of 79 (24%), nearly every other one carrying bolts, rivet rows, stencils or short seam pieces. Shown a map of them (`renders/h45_bigfaces_map.png`) and offered a preview stripping the Artemis detail off the gun's rear boxes (8 faces, which would pass), the owner picked "Keep the detail". The warning stays.
- **Warning signs** (warning 4): the two CAUTION MOVING PARTS signs (Atlas2 #17) were 210 mm (rear deck) and 300 mm (gun pit floor) across and about 280 mm from a face edge; Keen's are about 150 mm and 10 to 40 mm from a panel edge. The owner saw a preview of both at 150 mm, tucked 20 mm inside their lines (`renders/h45_preview_signs.png`), and answered "Keep the old gun pit sign, remove the one on the foot". The pit sign stays as it was; the rear deck's sign is gone (`build_plate.marking_decals`, `CAUTION_SIGN` removed). With one 300 mm sign left, both sign warnings stay.

**Checks** on the saved h45 build:
- Height 4.07 m. Triangles: base about 5,020 to 5,045, azimuth 24,064, elevation 17,612.
- `shading_check`: PASS. `scene_checks`: PASS. `keen_check`: 39 PASS, 7 WARN, 5 INFO (warnings 3 and 4 kept as the owner chose).
- `check_winding.py`: 29 closed parts, 0 inside out. `sweep_check.py`: 27 angles clear from -20 to +45 degrees on 8 headings.
- Decal fit: pit 71 faces, 0 off; radome and arm 554 faces, 0 off; footplate 537 faces (the sign's one gone), 161 off, all of the expected kind (as in h43).

Renders: `renders/h45_bigfaces_map.png`, `renders/h45_preview_signs.png`.

## 2026-12-13: The conveyor port frame's yellow mapped at Keen's density

Style warning 5 of `keen_check`: the only yellow on the model is the conveyor port frame on the block's bottom (the Artemis's remapped vanilla `Pl_Port_D`, from a Hurricane platform file), mapped at 0.83 UV per metre against Keen's 0.52 to 0.72. The owner picked "Rescale to Keen's" (no preview: plain yellow paint on the underside, no visible change). Round h46.

**Change** (`import_gun._rescale_port_yellow`, `PORT_YELLOW_UPM`): the frame's yellow UVs are scaled about their centre so their area-weighted median density is 0.70 UV per metre.

**Checks** on the saved h46 build:
- Height 4.07 m. Triangles: base about 5,020 to 5,045, azimuth 24,064, elevation 17,612.
- `shading_check`: PASS. `scene_checks`: PASS. `keen_check`: 40 PASS, 6 WARN, 5 INFO; "Map Yellow port frames denser" PASS at 0.700 UV per metre.

## 2026-12-13: VeryDark and the glowing core kept; the style warnings done

Style warnings 6 and 7 of `keen_check`, the last two, put to the owner one at a time. No model change. Round h47.

- **VeryDark as shadow fill** (warning 6): `PaintedMetal_VeryDark` covers 40% of the model's faces (the gun's rear boxes, barrel blades and yoke shaft, the bull gear, the footplate's dark pads, the turning plate); Keen uses it mostly as recess shadow (2.2%, PASS to 13%). Shown those parts in `PaintedMetal_Darker` (`renders/h47_preview_darker.png`), the owner picked "Keep VeryDark". The warning stays.
- **Plain Emissive** (warning 7): the barrel's glowing core tube is 6.5 m2 of `Emissive3` (2.5%); Keen keeps plain Emissive to small flat panels (0.1%, PASS to 0.6%), which would mean dimming about three quarters of the visible glow. The owner picked "Keep the glow". The warning stays.

Of the seven style warnings: 3-facet rounds (h43), smooth shading under 35 degrees (h44) and Yellow mapping (h46) fixed; plain big faces, sign size and inset, VeryDark and plain Emissive kept as the owner chose (h45, h47), the deck's caution sign removed on the way. `keen_check` on the h46 build: 40 PASS, 6 WARN, 5 INFO; the sixth WARN is decal snapping, a stage 2 task.

`design.md`: the material list (the footplate's dark pads and ring, the rear boxes and barrel blades are VeryDark, not Darker).

Renders: `renders/h47_preview_darker.png`.

## 2026-12-13: An upright band all round the footplate's foot

The owner: "I want to add that vertical edge all the way around the foot again. Lets make it so the top of that vertical edge is just above all of the number 36 decals around the perimeter so they all sit on a vertical face. They grey panels should protrude out the same distance on that vertical face too." The upright lip the owner had taken off on 2026-12-12 (7.2 cm) comes back taller. Round h48.

**Change** (`build_plate.py`):
- `BAND_H` 12.5 cm: the tallest #36 round the foot (the tail's, 93 mm deep from 14 mm up) clears the 12 mm round on the band's top fold by 6 mm. The deck stays where it was, so the 45 degree slope ends on the band's top and the foot stands 5.3 cm inside the drawn outline (12.5 cm in from where it was). The plate is now 4.35 m wide and 7.83 m long on the floor.
- The six dark panels and the four dark corners run on down the band, 4 cm proud on it as on the slope, their legs and seams straight down it. A corner's wall on the band stands in its seam's upright plane (`DarkFace.seam_heading`), so it is one flat wall from the deck to the floor.
- Every #36 round the foot sits on the band, its wide edge along the bottom edge (`band_recess`): the six panels', the nose's, the tail's, and the prow bracket's two, which hung from the bracket's long side and now sit on the band under the same ends.
- Every line that ran to the floor runs down the band to it. The bolts near the slope's foot stay that distance above its new foot, as the owner drew them.
- Every fold over 10 degrees has the 12 mm round (`PLATE_BEVEL_ANGLE` 20 to 10, `PLATE_SHARP` gone). The skirt's valleys at the four inside corners (12 and 14 degrees) and the band's inside corners (17 and 20) were left hard, and with the band in, a hard crease ran on soft through the rounds at its ends (`shading_check`: 4 faces, then 2). Not visible at this size.

**Checks** on the saved h48 build:
- Height 4.07 m. Triangles: base about 6,325 to 6,345, azimuth 24,064, elevation 17,612.
- `shading_check`: PASS. `scene_checks`: PASS. `keen_check`: 40 PASS, 6 WARN, 5 INFO (the same six).
- `check_winding.py`: 29 closed parts, 0 inside out. `sweep_check.py`: 27 angles clear from -20 to +45 degrees on 8 headings.
- Decal fit: pit 71 faces, 0 off; radome and arm 554 faces, 0 off; footplate 666 faces, 222 off, all of the expected kind: 152 line halves against a pad's wall, 70 on a round, none floating (h45: 108 and 53).

The nose next: the owner, "Then I want to look at doing something about the footplate nose, it looks kinda unsubstantial". Options shown from scratch builds: thicker toward the nose (0.42 m), full height to the nose (0.48 m), a nose 24 cm wider a side, and the last two together.

Renders: `renders/h48_band.png`, `renders/h48_nose_options.png`.

## 2026-12-13: The nose kept; the bracket's recesses put back

Shown the nose options (`renders/h48_nose_options.png`), the owner picked "1 NOW": the nose stays as it is. Of the prow bracket's two #36 recesses, which h48 moved down onto the band: "why did you relocate these #36 decals!?!? those were not on the bottom before, put them back!" They hang from the ends of the bracket's long side again, on the slope; the bracket stays where h48 put it, 15 cm up the slope from the band's top. Round h49.

**Checks** on the saved h49 build: `shading_check` PASS, `scene_checks` PASS, `keen_check` 40 PASS, 6 WARN, 5 INFO (the same six); footplate decal fit 666 faces, 222 off, all of the expected kind (as in h48).

Renders: `renders/h49_bracket_recesses.png`.

## 2026-12-13: An 8-sided footplate previewed, 12 sides kept

The owner drew straight lines over the hero shot (`refs/footplate-markup-12-2026-12-13.png`): "I'm curious how it would look if we straighten out some lines like my markup in red. Essentially turning the entire footplate into primarily an 8 sided body rather than a 12 sided one". A scratch build moved the four inside corners onto the straight line between their neighbours (the prow's long side and the shoulder one face, the rear diagonal and the block's side one face). That filled the inside corners in and turned the dark ring's diagonal sides with the new folds. Shown the preview (`renders/h50_preview_8_sides.png`, `renders/h50_preview_8_sides_top_rear.png`), the owner picked "Keep 12 sides". No model change. Round h50.

## 2026-12-13: Raised VeryDark panels on the prow and the front and rear edges

The owner marked sections in red on two views (`refs/footplate-markup-13-2026-12-13.png`, `refs/footplate-markup-14-2026-12-13.png`): "I want to change these sections marked up in red to raised verydark metal panels just like the others around the footplate", and "part of the end result is the entire front and back edges of the footplate are the raised verydark panel". Each marked section is now a dark pad 4 cm proud, like the six round the cone:

- the nose's face between its corners, from the deck's border line down the slope and the band (the whole front edge is dark pads now), and the tail's the same (the whole rear edge);
- the bracket on each side of the prow's skirt, its long side 15 cm up the slope, its two #36 recesses on its top where they hung before;
- the strip on each side of the prow's deck, from the border in to the strip line and back to the dark ring, with its notch where the neck's seam turns. The prow's recess against the border sits on it.

The nose's and the tail's pads meet their corners' at the corner seams, with a seam groove between and a 1 mm slit at its bottom: pads whose walls touched broke the boolean that joins them to the plate. The strip's outline is not convex, so its pad is a prism with its top edges bevelled rather than two overlapping convex pieces, which left the plate with open edges. The nose's and the tail's #36 recesses on the band sit on the pads' faces. Round h51.

**Checks** on the saved h51 build: `shading_check` PASS, `scene_checks` PASS, `keen_check` 40 PASS, 6 WARN, 5 INFO (the same six), winding 29 closed parts, 0 inside out, sweep 27 clear; decal fit: pit 71 and radome 554 faces, none off; footplate 687 faces, 301 off, all of the expected kind (245 a line half against a pad's wall, 56 on a round, none above 2.4 mm). The plate mesh is closed (0 open edges).

Renders: `renders/h51_raised_panels.png`, `renders/h51_notch.png`.

## 2026-12-13: The deck strips turned down

Of h51: "I like most of it, but not the deck strips, we'll figure out something different there". The two strips on the prow's deck are plain deck again with their line, as before h51, and the prow's recess against the border is back on the deck. The nose's, the tail's and the brackets' raised panels stay. Round h52.

**Checks** on the saved h52 build: `shading_check` PASS, `scene_checks` PASS, `keen_check` 40 PASS, 6 WARN, 5 INFO (the same six), winding 29 closed parts, 0 inside out, sweep 27 clear; decal fit: pit 71 and radome 554 faces, none off; footplate 677 faces, 267 off, all of the expected kind (211 a line half against a pad's wall, 56 on a round, none above 2.4 mm). The plate mesh is closed.

Renders: `renders/h52_strips_plain.png`.

## 2026-12-14: Industrial clamps round the cone

The owner, with an AI concept sheet (`refs/cone-clamps-concept-2026-12-13.png`, not to scale): "I want to do some more industrial clamps/brackets/braces like this concept art around the cone pedestal". Twelve rounds, the owner's calls in order: one clamp style top and bottom, the same on every upright seam; the foot clamps fastened to something ("air is so good at structural rigidity"); the panels overhanging a ledge on the foot band for the foot clamps to stand on, and no soft rounded edges ("too soft and marshmallow"); then the owner's markup (`refs/cone-clamp-markup-2026-12-14.png`): an undercut with an upright wall under the panels, a U-shaped bracket with sloped sides, an upright recessed face inside it. After that: the bracket leaning with the cone, its recess "much further in", the band's face upright, the bracket prouder and deeper, in the band's worn metal with no side feet, "bolted using the large bolt inside", its bottom chamfer gone, a gap in the panels round it, the foot belt line back, no wide rounds on the panel lines, the top clamps narrower and one width top to bottom. Round h53.

**Change** (`cone_clamps.py`, new; `build_azimuth.py`; `build_all.py` calls it for version B):
- The foot band (`Az_ConeRing`, `Metal_Dull`): its face upright, 4.6 cm out from the cone's at the band's top; its back 12 cm in, deep enough to floor the clamps' pockets. The panels stop 1.2 cm under where the first foot belt ran and overhang a 4 cm undercut: an upright `PaintedMetal_Darker` wall (`Az_ConeUndercut`) standing on the band, so the band's top is a ledge.
- A U clamp on each of the four upright seams (`Az_ConeFootClamps`, `Metal_Dull`, 8 mm chamfers): 38 cm across its foot, 27 cm across its top, 24 cm tall, legs 5.5 cm and bar 4.5 cm, its face leaning with the cone 2.5 cm proud, its feet sunk 1 cm into the band so their chamfers are buried. Inside it a pocket is cut into the cone to an upright `PaintedMetal_Darker` face (`Az_ConeClampRecesses`) 6 cm behind the frame under the bar and about 14.5 cm at the foot, with a large bolt on it (`Az_ConeClampBolts`). The panels are cut back 2 cm round the frame. Two hidden cutters do the cutting, as the breech pit's does: `Helper_ConeClampGaps` on the cone, `Helper_ConeClampPockets` on the undercut's wall.
- A box clamp on each upright seam at the top (`Az_ConeTopClamps`, paintable, 12 mm rolled edges): one 17 cm wide solid from a bolted tab up over the cone's top edge onto the turning plate, 6 cm proud with its top ramped back, the block's underside sloping out from the tab over 2.5 cm (a flat step would have clamped every bevel on the part).
- The cone's foot belt is back, 5 cm above the panels' foot edge as the top belt is under the top edge, closing the frame round the breech pit again. The hatch, vents and ports stay where they were (their offsets now count from the new belt); the #36 pulls stay centred between the belts.
- The panel lines step round each clamp 5 cm off it, from the belt, with the panels' 7.5 mm cut corners. The belts and seams inside a step are cut away, the panels' corner bolts inside it deleted, and two corner bolts set by each step. The decals each clamp covers are cut along its sides and deleted under it.

**Checks** on the saved h53 build:
- Triangles: base 7,020, azimuth 30,590, elevation 17,612.
- `shading_check`: PASS. `scene_checks`: PASS. `keen_check`: 39 PASS, 7 WARN, 5 INFO: the same six, plus the bolt heads' inset from their face's edge (median 0.62 heads, the pass band starting at 0.64; the build before, at the same 0.62, passed).
- `check_winding.py`: 53 closed parts, 0 inside out. `sweep_check.py`: 27 angles clear from -20 to +45 degrees on 8 headings.
- Decal fit: clamps 159 faces, cone 387, pit 71 and radome 554, none off; footplate 677 faces, 267 off, as in h52.

Renders, in order: `renders/h53_preview_cone_clamps.png`, `renders/h53_cone_clamps_vs_concept.png`, `renders/h53_cone_clamps_round5_vs_concept.png`, `renders/h53_round5_matched_view.png`, `renders/h53_cone_clamps_round6_vs_concept.png`, `renders/h53_round6_front.png`, `renders/h53_cone_clamps_round7_vs_markup.png`, `renders/h53_cone_clamps_round8_vs_markup.png`, `renders/h53_cone_clamps_round9_vs_markup.png`, `renders/h53_cone_clamps_round10_vs_markup.png`, `renders/h53_cone_clamps_round11.png`, `renders/h53_cone_clamps_round12.png`.

## 2026-12-14: The top clamps in worn metal, square to their faces

The owner, of the h53 top clamps: "make those top clamps worn metal too, and they look too curved on the outer front face. The bottom of that top clamp doesn't look orthagonal to the front face with the bolts, it looks like it slopes level with the ground (bad)". A flat strap with no step was turned down ("I told you I want to keep the step, It just looked like the corners were too rounded before"), then a 2 cm square step: "make the step down a little deeper and more slope on the step". Round h54.

**Change** (`cone_clamps.py`):
- The top clamps (`Az_ConeTopClamps`) are `Metal_Dull` with 8 mm chamfers, as the foot clamps are, in place of paint and 12 mm rolled edges; their two tab bolts are chrome (`Atlas3_Chrome`), and so is the bore on each foot clamp's large bolt.
- Each is run out along the cone's normal, not level from the turning axis, so its foot and its sides stand square to its faces.
- The block stays 6 cm proud; the tab is 3 cm (from 4), and the block's underside slopes down to it at 45 degrees over 3 cm.

**Checks** on the saved h54 build:
- Triangles: base 7,016, azimuth 29,752, elevation 17,612.
- `shading_check`: PASS. `scene_checks`: PASS. `keen_check`: 40 PASS, 6 WARN, 5 INFO, as before h53.
- `check_winding.py`: 53 closed parts, 0 inside out. `sweep_check.py`: 27 angles clear from -20 to +45 degrees on 8 headings.
- Decal fit: clamps 148 faces, cone 387, pit 71 and radome 554, none off; footplate 677 faces, 267 off, as in h52.

Renders: `renders/h54_top_clamps_round13b.png` (the 2 cm square step), `renders/h54_top_clamps_round13c.png` (as built).

## 2026-12-14: Rear clamps by the gun pit, every line 5 cm from its edge

The owner: "we should put the same clamps on the back side next to the gun pit too", then "the lower foot clamp needs to be aligned with the top clamp above it", "do a vertical seam line at that new clamp location too", "I dont like those two extra warning hazard stripes inside the gun pit", "fix the warning stripe around the cone foot, its broken up, it needs to be continuous", "I want those seam lines on the cone and on the gun to have the same distance from edges and features (except where a line needs to visually appear to pass under something like the radome mount)" (5 cm, as the cone), and of breaks round the clamp steps: "fix the broken missing seams on the drum too you caused" (their markup circled the cone). Round h55.

**Change:**
- `cone_clamps.py`: a U clamp and a box clamp on one seam each side of the breech pit (about 144 degrees), the box clamp's side a step's width off the pit line where it is nearest, so its step opens onto that line; an upright seam from step to step. A corner bolt that would crowd the pit-side panel bolt is left out.
- The foot band's stripe was cut wherever a clamp's step lay a clamp's width across: the step's test used the frame's radial distance, not the true radius. Measured by the true radius, it then also matched the cone's far side, so each step cut the lines and bolts opposite it (beside the front clamps, opposite the rear ones, and the reverse): the test now takes only the step's own side.
- 5 cm everywhere: the steps round the foot clamps stand 5 cm off the panels' 2 cm gap, the steps' heights 5 cm along the slope; the pit lines 4.5 cm out from the pit walls (5 cm along the face, 4.8 at the foot; `PIT_FRAME`); the cone's front seams at 28 degrees (from 30), under the drum's; the side vents stay on their facets.
- `import_gun.py`: the drum halves' frame lines move from the Artemis's 8.5 cm to 5 cm from the drum's edges (top and bottom 3.5 cm, uprights to 28 and 152 degrees, 5.04 cm from the canyon's corners) before the corner chamfers, the bolts within 10 cm inside a line with it. The canyon walls' lines stay on their material border; the right top line still passes under the radome mount.
- `build_azimuth.py`: the pit's two hazard bands removed; its CAUTION MOVING PARTS sign kept.

**Checks** on the saved h55 build:
- Triangles: base 7,024, azimuth 31,778, elevation 17,612.
- `shading_check`: PASS. `scene_checks`: PASS. `keen_check`: 40 PASS, 6 WARN, 5 INFO, as before.
- `check_winding.py`: 65 closed parts, 0 inside out. `sweep_check.py`: 27 angles clear from -20 to +45 degrees on 8 headings.
- Decal fit: clamps 183 faces, cone 373, pit 65 and radome 554, none off; footplate 677 faces, 267 off, as in h52.
- Line spacing, measured from the nearest sharp edge: the drum's frame 11.2 m of line at 5.0 cm (8.5 before), the clamp steps 5.0 cm, the pit lines 4.5 to 5.5 cm. The cone's lines are mirror-symmetric face for face.

Renders: `renders/h55_rear_clamps_round1.png`, `renders/h55_rear_clamps_round2.png`, `renders/h55_seams_5cm_round1.png` (as built).

## 2026-12-14: Keen's classic seam on every painted face

The owner: "can we look at using the keen seam on all of the painted surfaces? I want to see what that looks like". From a preview of three (Atlas4 #3 at 16 mm as built, Keen's seam at 16 mm, Keen's seam at 37 mm), the pick: "Keen seam, 37 mm: a bevelled groove at Keen's classic width; it stays readable on light paint. Lines keep their 5 cm spacing; bolts and corner cuts are re-spaced for the wider line." Round h56.

**Change:**
- `decals.py`: painted faces' lines are `Decals_Atlas_A_01` #58 on `PanelingColorable` (the atlas's paintable variant; on plain `Decals` it is a fixed grey that ignores paint), 37 mm (`SEAM_W`). Each line material keeps its own width: the dark faces' Atlas4 #3 and the radome shell's #58 on `Decals` stay 16 mm (`THIN_W`). A line's corner chamfer is about half its width: 17.5 mm (`CORNER_CUT`; at 7.5 mm a 37 mm line's inner edge folds over itself on a square corner), 7.5 mm on the 16 mm lines.
- Bolts keep their old clearance from the wider line: the cone's corner bolts and the radome arm's ring bolts 5.55 cm from a line's middle (4.5 before), the footplate's 6.05 cm (5.0 before); the gun's drum bolts slide clear by the same 14.5 mm (`decals.BOLT_CLEAR`).
- `import_gun.py`: the Artemis drum's painted lines (Atlas4 #3, 17 mm) are redrawn on the same centre lines as the Anubis's, before their corners are chamfered; all 502 faces, the tips' halves widened about the line's middle in their texture. Its dark lines stay.
- `drape.py` finds a line by its material's line piece.

**Checks** on the saved h56 build:
- Triangles: base 7,006, azimuth 31,824, elevation 17,612.
- `shading_check`: PASS. `scene_checks`: PASS. `keen_check`: 40 PASS, 6 WARN, 5 INFO, as before.
- `check_winding.py`: 65 closed parts, 0 inside out. `sweep_check.py`: 27 angles clear from -20 to +45 degrees on 8 headings.
- Decal fit: clamps 191 faces, cone 380, pit 65 and radome 554, none off; footplate 678 faces, 267 off, as in h52.
- Line spacing, measured from the nearest sharp edge: unchanged, the drum's frame 11.0 m of line at 5.0 cm, the clamp steps and the cone's pit lines at 5.0 cm.

Review sheets (outside the repo): `C:\Users\blayl\source\reference\GVK_Weapons\anubis-turret\renders\` `h56_preview_keen_seams.png` (the three options), `h56_keen_seams_cone.png` and `h56_keen_seams_drum.png` (before and after, as built).

## 2026-12-14: Keen's seam mitred, run one way, off its scratches

The owner: "you have some broken miters and missing 45 degree chamfers. Also the Access panels corners are too close to the chamfers so they look too round overall in the corners now"; for the hatches, "B: 10 mm small chamfers". Round h57.

**Change:**
- `grooves.py` (new), run after the drape: every face of Keen's seam (#58) is made right-handed, turned so each line's one-sided groove runs one way along it (neighbours found by shared corners), and laid in the strip's clean run, u 0.15 to 0.74 (`decals.CLASSIC_CLEAN_U`): the strip has light scratch marks at u 0.13, 0.14 and 0.96, fainter from 0.75 to 0.86.
- `revolved.py`: on the cone a line's pieces meet along the facet folds (no square ends leaving a light hairline); a line is not split at a fold within 4 cm of a corner (`SHORT_PIECE`) or crossed at under 45 degrees (`SHALLOW`), where the drape lays it over the fold. Open paths take end tips.
- `cone_clamps.py`: a clamp step's line takes over the foot belt from the first fold 3 cm out beyond its corner (`RUN_IN`), so the belt corners are chamfered like any other; the rear upright seam ends in a point on the step line's middle.
- `decals.py`, `build_azimuth.py`, `build_plate.py`: the access hatches' 7 cm corner cuts get 10 mm chamfers of their own (`HATCH_CHAMFER`); their slots 9.25 cm in (8.5 before).

**Checks** on the h57 build:
- Classic seams: 1,904 faces, 347 mirrored, 183 turned, 1,304 moved off the scratches.
- Triangles: base 7,020, azimuth 31,618, elevation 17,612.
- `shading_check`: PASS. `scene_checks`: PASS. `keen_check`: 40 PASS, 6 WARN, 5 INFO, as before.
- `check_winding.py`: 65 closed parts, 0 inside out. `sweep_check.py`: 27 angles clear from -20 to +45 degrees on 8 headings.
- Decal fit: clamps 227 faces, pit 65, radome 457 and rotor 344, none off; footplate 678 faces, 267 off, as in h52.
- Groove direction: 5 faces against their neighbour (7 before), all at the footplate's prow and tail 45-degree joints; none mirrored (16 before).
- Mitres: outside the footplate and the box panels' outlines, one broken corner left, the gun pit's dark outline (as before).

Left for the footplate round: the 5 groove flips at the prow and tail joints, and a light streak across a line at the footplate's deck fold.

Review sheets (outside the repo): `C:\Users\blayl\source\reference\GVK_Weapons\anubis-turret\renders\` `h57_hatch_corner_options.png`, `h57_line_candidates.png`, `h57_seam_fixes_before_after.png`; markup views `h57_persp.png`, `h57_front.png`, `h57_side.png` and the base-only `h57base_front.png`, `h57base_side.png`, `h57base_top.png`.

## 2026-12-14: Lines cut away under every point that ends on them

The owner, of a cone stem in the h57 renders: "at H57 this seams is not correctly mitered". Its point lay over the clamp step's line at the same height, in another decal object: on one facet the step's line drew over it and that half ended square, on the next the point showed. A scan for decal faces lying over others found the same at every T-join, between objects and inside them. Round h58.

**Change:**
- `joins.py` (new), run after the drape: every line face that narrows to a point on its band's middle (a line's end tip, at most 45 mm across) cuts away whatever line face lies under it, so no line lies over another. 281 tips, 98 lines cut, 201 cuts.
- `cone_clamps.py`: by the gun pit, the clamp step's line runs 3 cm on along the pit line past its corner's chamfer, as along the belt, and ends level where the pit line is cut level (it ended on the chamfer, square to it, and the pit line's level cut met it askew). The level cuts across the upright seams and the pit line are made at the decals' height, 1.5 mm off the sloping face, 0.6 mm above the face's own (`CUT_LIFT`): they overlapped or parted by that much.
- `revolved.py`: a cone path's end can be cut level (`level`).

**Checks** on the h58 build:
- Triangles: base 7,098, azimuth 32,016, elevation 17,806.
- `shading_check`: PASS. `scene_checks`: PASS. `keen_check`: 40 PASS, 6 WARN, 5 INFO, as before.
- `check_winding.py`: 65 closed parts, 0 inside out. `sweep_check.py`: 27 angles clear from -20 to +45 degrees on 8 headings.
- Decal fit: clamps 253 faces, rotor 342, pit 65 and radome 457, none off; footplate 725 faces, 271 off (the h52 faces, some now cut in two).
- Decal faces lying over others, 1 mm² or more: 165 pairs (365 in h57). Between the clamps' and the cone's lines, 3 under 10 mm² (16 up to 342 mm² before). Left: the radome's crossing lines, dark decals laid over lines on the cone, the footplate and the radome, the gun box's dark lines, the pit outline.
- Groove direction (se-dev-blender `seam_grooves.py`, proposed): none mirrored, none on the scratches, 4 joints running apart: the footplate's prow and tail, and one on a rear step's belt line that renders as in h57.
- Mitres: 1,586 joints; broken as before (box panel outlines, footplate, the pit outline's corner), plus the drum's ring line meeting itself at a point between two tips.

Review sheet (outside the repo): `C:\Users\blayl\source\reference\GVK_Weapons\anubis-turret\renders\h58_line_joins_before_after.png`.

## 2026-12-15: Nose shroud

The owner drew an armour shroud over the h57 side and front views ("It sits on top of the current front nose surface"; `refs/footplate-markup-15-2026-12-14.png`, `-16-`) with an AI concept (`refs/shroud-concept-2026-12-14.png`), keeping "the verydark metal front toe plate" and the plate's sides. Previews h59pre to h59pre5: a flat top ("you have some extra fold down the center"), sides at the skirt's 45 degrees from the border line ("the front hangs over the edges, and the back is too far in" until the sides were made parallel to the skirt faces), no lip at the nose, and a top of one width ("I don't like how it narrows at the top"). Those leave two shapes; the owner picked A: 45 degree sides, the back 0.41 m high in place of the drawn 0.58 m. Then: "transfer and integrate all of the details that were underneath it to the surface ... The back side of the cowl should look like a mechanical vent of sorts with some simple structural bits". Round h59.

**Change:**
- `shroud.py` (new): the shroud's planes and its rounded convex hull, joined to the plate by a boolean before the plain surface is taken, so lines drape over it; the vent (a 6 cm dark pocket, seven louvres, two straps, each set its own boolean); its decals: the neck's seam over it, a second seam where the strip line left the border, bolts by the neck's seam on the side faces, a #36 recess at each side's foot, the hatch centred on the top between the two seams, the axis triangle ahead of the neck's seam, top corner bolts, the nose's #36 against the top's front edge, two bolts on each strap.
- `footplate.py` (new): builds the plate, the shroud and its vent, the dark faces and the decals in that order; `build_base.py` calls it in place of `build_plate.build_plate`.
- `build_plate.py`: what lay on the prow's deck inside the border (the neck seam's run to the ring, the strip panel's line, their bolts, the two deck recesses, the hatch, the front triangle, the nose recess) is gone from it; `cut_from_plate` takes the material the cutter adds and the boolean it goes after; `Side.over_folds` takes the cut at an end that stops on a fold; `concave_trim` gives where a line stops on each side of a concave fold, so its two halves, each 1.5 mm off their faces, meet (the shroud's foot).
- `decals.py`: a bolt can be laid square to a direction, turned whole quarter turns, on a strap too narrow for its corners at any angle.

**Checks** on the h59 build:
- Triangles: base 7,763 (7,098 in h58), azimuth 32,016, elevation 17,806.
- `shading_check`: PASS. `scene_checks`: PASS. `keen_check`: 40 PASS, 6 WARN, 5 INFO, as before.
- `check_winding.py`: 65 closed parts, 0 inside out. `sweep_check.py`: 27 angles clear from -20 to +45 degrees on 8 headings.
- Decal fit: clamps, rotor, pit and radome none off; footplate 717 faces, 270 off, none on the shroud (the first build had 16 there: lines laid across its foot, the strip seam's end on the deck, and strap bolts whose corners hung off the straps at a slant).
- Decal faces lying over others, 1 mm² or more: 158 pairs (165 in h58).
- Groove direction: none mirrored, none on the scratches, 5 joints running apart: h58's 4 and the right nose corner's border, where three lines meet as at the left one.
- Mitres: 1,588 joints, broken 34 and sharp 16, as in h58.

Renders (outside the repo): `C:\Users\blayl\source\reference\GVK_Weapons\anubis-turret\renders\h59_*.png`.

## 2026-12-15: Shrouds at full width, the tail's shroud, seams along the old fold, terminal panel

The owner, of h59's nose shroud: "What if you widen the shroud so it matches the footplate edges and continues those slopes?" (preview h60pre_wide: "I like that"), then "I want to do the same for the tail end" (h60pre_tail), then "Yes keep it and detail it. I want the top of the verydark metal foot slabs to integrate better with the sloped top surfaces now, because like at the back the new ramp cuts through it". Then, on h60: "I want more interesting seam lines on the front like we used to have. I also want seam lines where along where the top of the plate used to be located running along the sides longways on the shroud. Also we need a terminal access panel on the back" (picked: the tail shroud's top, a flush screen; then "Why isn't putting it over the seam an option?"). Rounds h60 and h61.

**Change:**
- `shroud.py`: both shrouds from one rule: their sides, corners and end are the plate's own skirt planes, the top holds the end's edge and the side's level-across direction (so its edges run at one width), the vent face leans back off the cone. Prow 1.32 m wide, tail 1.91 m. The deck's lines and details are carried up onto them (`Shroud.lifted`); the dark slabs' deck pieces lie on the tops (`capped`). The prow's strip lines come up from the bracket's line, over the top's edge, in at 45 degrees to 0.55 m off the centre line and back to the neck's seam (h61); a line along each side where the deck's fold ran (`fold_line`), in pieces ending in points on the seams it meets; bolts under the fold line as on the skirts, and under the top's edge where the side is tall enough. The prow's vent has 8 louvres, lifted so the lowest clears the pocket's floor by 6 mm (touching it sealed a void, which `check_winding` found); the tail's has one.
- `terminal.py` (new): Keen's Terminal keypad screen (146 x 250 mm) in an 18 mm recess with 45 degree walls over the tail's rear seam; the recess's mouth cuts the lines off; `TerminalScreen_section_1` and `detector_terminal_1` (SEUT's unit box, display size 0.5: the game reads a detector as a unit box under its matrix, `MyUseObjectsComponent`; scene_checks caught a box built at display size 1.0). The tail's triangle moves between the terminal and the tail's recess.
- `build_plate.py`: the prow's and the rear deck's decals move to `shroud.py`; `bracket_decals` keeps the bracket's line and recesses. `footplate.py` adds the tail shroud, the terminal and its hole. `build_all.py` links the `Terminal` material.

**Checks** on the h61 build:
- Triangles: base 8,203 (7,763 in h59), azimuth 32,016, elevation 17,806.
- `shading_check`: PASS. `scene_checks`: PASS. `keen_check`: 40 PASS, 6 WARN, 5 INFO, as before.
- `check_winding.py`: 64 closed parts, 0 inside out. `sweep_check.py`: clear at every angle from -20 to +45 degrees on 8 headings.
- Decal fit: clamps, rotor, pit and radome none off; footplate 766 faces, 263 off (270 in h59), none floating: lines against the dark slabs' walls and the corner seams under the slabs' edges, as before.
- Decal faces lying over others, 1 mm2 or more: 171 pairs (158 in h59). The new ones are line over line, 3 to 38 mm2, under the points where the fold lines and the strip lines end on the seams they meet; close renders show the joins clean.
- Groove direction: one joint running apart, on the cone, as before. Mitres: 1,558 joints, broken 30 and sharp 16 (34 and 16 in h59), none new.

Renders (outside the repo): `C:\Users\blayl\source\reference\GVK_Weapons\anubis-turret\renders\h60*.png`, `h61*.png`.

## 2026-12-15: The tail brought down to the nose's height

The owner, of h61: "Something about the back verydark foot looks off. It's too tall and large or something, can we shrink the back height down so the top of those feet at the front and near are the same height? Maybe that will extend the back shroud a little further down and back and possibly increase its slope angle, I don't want to extend the outer footprint back further back though." Previews h62pre (one slope) and h62fold (a fold across the tail's top at the rear slab's front seam, the slab on the deck's own slope behind it, its top level with the nose slab's to the millimetre); the owner picked the single slope ("1"). Round h62.

**Change:**
- `build_plate.py`: the rear block's deck slopes down from where its sides begin (`Plate.tail_slope`, 9.3 degrees, solved so the tail's edge stands at the nose's height, -2.157); the skirts keep their 45 degrees, so the deck's tail edge moves 14 cm back over the same floor outline. `deck_z`, `nrm`, `rear_corner` and `block_border` follow the slope.
- `shroud.py`: the tail's top runs from the top of its vent face, kept 0.176 m tall (`TAIL_FACE`), down to the lowered edge, 21 degrees; it widens from 1.89 m to 2.13 m (`Shroud.half_at`), as its sides stay on the skirt planes. Keeping one width would have left the top about 5 cm over the deck at the vent, no room for the vent or the terminal.
- The rear slab's highest point comes down from -1.926 to -2.002 (the nose slab's -2.070); its outer end is level with the nose slab's.

**Checks** on the h62 build:
- Triangles: base 8,265 (8,203 in h61), azimuth 32,016, elevation 17,806.
- `shading_check`: PASS. `scene_checks`: PASS. `keen_check`: 40 PASS, 6 WARN, 5 INFO, as before.
- `check_winding.py`: 65 closed parts, 0 inside out. `sweep_check.py`: clear at every angle.
- Decal fit: clamps, rotor, pit and radome none off; footplate 794 faces, 263 off, none floating, the same kinds as h61.
- Decal faces lying over others, 1 mm2 or more: 178 pairs (171 in h61), the new ones line over line under the points where the tail's lines end on its seams.
- Groove direction: one joint running apart, on the cone, as before. Mitres: 1,560 joints, broken 30 and sharp 16, as in h61.

Renders (outside the repo): `C:\Users\blayl\source\reference\GVK_Weapons\anubis-turret\renders\h62pre_*.png`, `h62fold_*.png`, `h62pick_tail_side.png`.

## 2026-12-15: The slabs' borders laid from the shrouds' tops

The owner, of h62, marking the tail slab's front corner: "this upper corner on the rear tail cover piece needs to evenly cover the corner better". Round h63.

**Cause:** each dark slab's border was laid on the deck (`prow_corner`, `rear_corner`: BORDER_INSET in from the deck's edge at the slab's seam, then parallel to the corner bevel) and carried straight up onto the shroud. The shrouds' sides carry the 45 degree skirts on up, so a top's edges stand in from the deck's by its height over the deck: at the tail slab's seam (6.8 cm up) the slab's top was 1.4 cm wide, at the nose slab's (3.8 cm up) 4.7 cm, widening to 13 cm round the corner. The nose had the same fault, smaller.

**Change:**
- `shroud.top_border`: each slab's border corners laid from its top's own edges, as the deck's were: BORDER_INSET in from the top's side edge at the seam, then parallel to the top's corner edge to the end's border line. Both slabs' tops now keep 8.5 cm at the seam and 12.8 cm (tail) and 13.4 cm (nose) along the corner, even. The seam at each slab's end moves 2 to 3 mm; the corner bolts follow the border.
- `build_plate.Borders` carries the four corners; `dark_patches`, `plate_decals`, the corner seams and the shrouds' decals take them in place of laying their own from the deck (`shroud.slab_borders`, `footplate.py`).

**Checks** on the h63 build:
- Triangles: base 8,249 (8,265 in h62), azimuth 32,016, elevation 17,806.
- `shading_check`: PASS. `scene_checks`: PASS. `keen_check`: 40 PASS, 6 WARN, 5 INFO, as before.
- `check_winding.py`: 65 closed parts, 0 inside out. `sweep_check.py`: clear at every angle.
- Decal fit: clamps, rotor, pit and radome none off; footplate 794 faces, 266 off (263 in h62), none floating, the same kinds (lines against the slabs' walls).
- Decal faces lying over others, 1 mm2 or more: 178 pairs, as in h62. Groove direction: one joint running apart, on the cone, as before. Mitres: 1,560 joints, broken 30 and sharp 16, the same joints as h62.

Renders (outside the repo): `C:\Users\blayl\source\reference\GVK_Weapons\anubis-turret\renders\h63_*.png`.

## 2026-12-15: The prow's seams to the owner's markup

The owner, of a top-down shot of h63 marked in red and blue: "redraw seams with the attached reference in red, and move the two #36 vents to the blue marks (markups not exact)". Round h64.

**Change** (`shroud.prow_decals`):
- The strip line on each side now comes up from the floor midway between the prow bracket's end and the nose slab's seam (0.16 m behind that seam, 0.41 m nearer the nose than the old line), over the top's edge, in at 45 degrees to 0.55 m from the centre line (STRIP_X), back along the top to 0.29 m ahead of the neck's seam (INNER_START), then out at 45 degrees and on beside the top's edge to the neck's seam. A line across the top joins the two strip lines' corners there, closing a panel round the hatch. The run beside the edge keeps 3.5 cm in from the top's edge (STRIP_RUN): a line can't lie on the round.
- The two #36 recesses moved from under the top's edges to against the fold line on each side, at their old place along the length (the middle of the strip panel of h63, DETAIL_PANEL), the recess's wide edge on the line as the nose's and tail's sit on theirs (`fold_recess`).
- ACCESS 01 stays where it stood (DETAIL_PANEL), 0.31 m toward the neck from the new panel's middle.
- The bolt under the top's edge ahead of the old strip line went: the new line ran into the slab's bolt there.

**Checks** on the h64 build:
- Triangles: base 8,295 (8,249 in h63), azimuth 32,016, elevation 17,806.
- `shading_check`: PASS. `scene_checks`: PASS. `keen_check`: 40 PASS, 6 WARN, 5 INFO, as before.
- `check_winding.py`: 65 closed parts, 0 inside out. `sweep_check.py`: clear at every angle.
- Decal fit: footplate 813 faces, 260 off (266 in h63), none floating, max gap 2.0 mm.
- Decal faces lying over others, 1 mm2 or more: 181 pairs (178 in h63): the two recesses over the fold line, as the nose's and tail's lie over theirs, and line-over-line slivers of 8 to 15 mm2 where the strip lines meet the fold and cross lines. Groove direction: one joint running apart, on the cone, as before. Mitres: 1,564 joints, broken 30 and sharp 16, the same joints as h63.

Renders (outside the repo): `C:\Users\blayl\source\reference\GVK_Weapons\anubis-turret\renders\h64_*.png`.

## 2026-12-15: The hatch centred, one line across the neck's end, every corner alike

The owner, of h64: "center the hatch in the new panel. Also you have an inconsistent mix of faceted seam corners and non-faceted. Make it consistent. Lastly, this miter has an incorrect angle on this seam intersection" (a crop of the prow's left neck-end corner, a red line through the corner between the line across and the 45 degree turn out). Round h65.

**Change:**
- ACCESS 01 is centred in the panel the strip lines bound, between the line across and the panel's front corners (`shroud.prow_decals`).
- The line across the neck's end and its two 45 degree turns out are one line now, and the strip lines end in its corners, so the mitre between the line across and the turn out lies on their bisector, as the owner drew it. In h64 the strip line ran on into the turn out and the line across ended on it.
- The wrong angle itself: a line ending on another cuts that line's face under its point, and `grooves.tidy_classic_seams` moved each piece's U on its own (0.15 against 0.74), so the groove jumped along the cut and read as a joint at a slant. The pieces of one laid face now turn and move as one (`grooves._laid_faces`: faces that share corners carrying the same UV and the same U direction).
- Corners: every line corner of 45 degrees or more that is no join is chamfered now. Two kinds were not:
  - The gun drum frame's lower corners (the Artemis's lines, 64 mm 45 degree cuts): both ends' chamfers took 45% of the short cut, leaving four short steps that read as round beside the large cuts above. A chamfer now reaches at most 17.5% of either run (`import_gun.CHAMFER_SHARE`).
  - The prow panel's two front corners: a 45 degree corner on the sloping top turns 44.4 degrees, under the 44.5 the chamfer started at; it starts at 44 now (`decals.SHARP_TURN`). No other corner lies between.
  - The two corners where a line ends (the strip lines in the line across) stay sharp, as every join does.
- The cone's upright seams' points on the top clamps' steps (at 28 and 90 degrees each side): four faced into the cone, so they would not show in game. `cone_clamps.add_tip` tested the new triangle's normal before Blender had worked it out; it now winds each from its stem's edge. Found by the groove check once the pieces were grouped.

**Checks** on the h65 build:
- Triangles: base 8,281 (8,295 in h64), azimuth 32,038, elevation 17,806.
- `shading_check`: PASS. `scene_checks`: PASS. `keen_check`: 40 PASS, 6 WARN, 5 INFO, as before.
- `check_winding.py`: 65 closed parts, 0 inside out. `sweep_check.py`: clear at every angle.
- Decal fit: footplate 813 faces, 258 off (260 in h64).
- Groove direction: 2,113 faces, none mirrored; one joint running apart, on the cone, as before. Mitres: 1,564 joints, broken 30 and sharp 16, as h64. Overlaps of 1 mm2 or more: 179 pairs (181).
- Corner scan (scratch): no stepped corner left on any line; the only sharp corners of 44 degrees or more are joins and halves of chamfers that cross a fold. Decals facing into their surface: none but four folded slivers of 2 to 3 mm2 at the tail slab's border corners, there since h63.

Renders (outside the repo): `C:\Users\blayl\source\reference\GVK_Weapons\anubis-turret\renders\h65_*.png`.

## 2026-12-15: The neck-end line on the round of the top's edge

The owner, of h65: "this panel seam edge needs to be on the edge of the shroud bend, move it outward" (a crop of h65_prow_neck_end: one red line on the run 3.5 cm in from the top's edge, one on the round between the prow shroud's top and its side). Round h66.

**Change:**
- Each side's run from the 45 degree turn out to the neck's seam lies on the round of the top's edge, its middle on the sharp edge the round replaces (`shroud.prow_decals`).
- How it is laid (`shroud.over_edges`, `shroud.Round`): flat in the top's plane, as if the sides were folded up into it. What lies past the round's first fold is cut on each fold and carried onto its facet (three, the 12 mm bevel) and down the side, a piece flat on each, mitred on the folds, with the round's width unrolled so the band keeps its width. The drape could not do it: it folds a face only on the surface folds it finds under it, and the point split across them stood over the neck's seam. Moved to the nearest point of the round, as a line crossing an edge is, the band would bunch up on the round.
- Near the neck's seam the run's points keep their place along the plate (`shroud.END_REACH`), so its end lies straight across like the seam it ends on. Square to the edge, it leaned off that seam by the side's slope and ran 3 mm past its near edge on the side.
- A point split across folds is still one point: `joins.tip_faces` gathers every piece of a point (pieces beside it that share corners and UVs and reach no farther back), and the seam under it is cut under all of them. Before, only the apex's own piece counted, and the neck's seam showed through the rest (8 overlaps of 48 to 77 mm2 on the first try).
- A cut that leaves a strip narrower than 0.3 mm drops it (`joins.THIN`). The neck's seam folds 0.1 mm off the run's fold, and the point's side cut a 0.1 by 30 mm strip off it. The rule also took six such strips (0.06 to 0.26 mm wide) beside points on the cone's clamps, among them the joint on the cone the groove check had reported running apart.
- `decals.seam` returns the faces it makes.

**Checks** on the h66 build:
- Triangles: base 8,351 (8,281 in h65), azimuth 32,030 (32,038: the cone's strips), elevation 17,806.
- `shading_check`: PASS. `scene_checks`: PASS. `keen_check`: 40 PASS, 6 WARN, 5 INFO, as before.
- `check_winding.py`: 65 closed parts, 0 inside out. `sweep_check.py`: clear at every angle.
- Decal fit: footplate 842 faces, 258 off (813 and 258 in h65).
- Groove direction: 2,136 faces, none mirrored, no joint running apart (one in h65).
- Mitres: 1,563 joints, 26 broken and 16 sharp, the same joints as h65. The mitre check (scratch) had paired the two ends of a piece shorter than its 3 mm grid as a joint, four in h65 and two wedges of the neck's seam beside the new points; it skips them now, which brings h65 to 26 as well.
- Overlaps of 1 mm2 or more: 174 pairs (179 in h65), none at the neck.
- Corner scan (scratch): the same as h65. Decals facing into their surface: none but two folded slivers at the tail slab's border corners, there since h63.

Renders (outside the repo): `C:\Users\blayl\source\reference\GVK_Weapons\anubis-turret\renders\h66_*.png`.

## 2026-12-15: Lines down to the floor laid flat over the skirt's foot

The owner asked to clear the checks' older faults. Sorted on the h66 build: the 258 decal faces "off the surface" are all corners touching a wall square to them (0 of 1,959 faces lie off their own face, measured back along each face's normal), and 19 of the 26 broken mitres were real: every line running down the footplate's skirt to the floor, beside the brackets and the slabs, bent where it crossed the round at the skirt's foot, its pieces' corners missing each other by up to 4 mm and the line narrowing there. Round h67.

**Change:**
- A line's run to the floor (`build_plate.to_floor`) is laid by `Side.floor_run`: from 6 cm up the skirt it is laid flat in the skirt's plane, the band unfolded into it, then cut on each of the round's folds and carried onto its facets and down the band, a piece flat on each (`build_plate.Round.wrap`). The round is measured on the mesh (`Round.measured`), as its Bevel modifier turns its facets by unequal angles (10, 13, 13 and 10 degrees). The run ends square 6 mm over the floor (`FLOOR_END`), on the floor round's first facet, where the drape lays it: ended at the floor, the last piece's middle lay on the round's next fold and the drape left it flat, a corner 3 mm into the plate.
- Where the surface is not flat a line's width each side (the nose's and the tail's corner seams run down a corner of the skirt and the band), the run is draped as before (`Side.flat_beside`).
- `Round` and `meet3` moved from `shroud.py` to `build_plate.py`, which both use; a sharp edge (one fold) has one offset.
- The flat run is made uncut (`Decals.uncut`) and cut at the holes once wrapped, where it lies (`Decals.cut_holes`). Cut where it was made, it lay full width over the brackets' pads on the band; cut while flat as well, the skirt's side of a pad took a slanting strip off its run down the band.

**Checks** on the h67 build:
- Triangles: base 8,418 (8,351 in h66), azimuth 32,030, elevation 17,806.
- `shading_check`: PASS. `scene_checks`: PASS. `keen_check`: 40 PASS, 6 WARN, 5 INFO, as before.
- `check_winding.py`: 65 closed parts, 0 inside out. `sweep_check.py`: clear at every angle.
- Decal fit, measured back along each face's normal to its own face (scratch): footplate 861 faces, none off.
- Groove direction: 2,159 faces, none mirrored, no joint running apart.
- Mitres: 1,512 joints, 7 broken (26 in h66; none on the footplate) and 16 sharp, as before.
- Overlaps of 1 mm2 or more: 176 pairs (174), 42 of them on the footplate, as before.
- Decals facing into their surface: two or three folded slivers at the tail slab's border corners, as since h63 (the count moves between builds).

Renders (outside the repo): `C:\Users\blayl\source\reference\GVK_Weapons\anubis-turret\renders\h67_*.png`.

## 2026-12-15: Crossing lines cut, the pit's joint seam one line, folded slivers dropped

The owner picked "Fix the rest": the gun's jogs, the pit's corners and the tail's slivers, then the crossing lines on the gun, the drum and the radome cut so none lies over another. Sorted on the h67 build: the gun's 5 broken mitres are the check's own (a fold crosses a box line at a slant and cuts it into two short pieces with slanted ends; the check skips faces with more than two U values and pairs the pieces beside them, 4.5 mm apart, though the faces share corners); the pit's 2 were real (the floor seam square across, the wall seams at 46 degrees, 3.3 mm apart); the tail's slivers were parts of the slab border's corner that the mitre folded over, facing into their surface; 63 of the overlaps were the gun's points, uncut, as the overlap test measured a 1.87 m box line's tilt at its far end (3.5 mm off).

**Change:**
- `joins.overlap` tests that two faces lie together at the point's corners, not at the other line's.
- After the cuts under points, `joins.crossings` cuts the smaller whole line away under the larger wherever two still overlap (an end with no point, two points on one spot, a sharp corner). A line is its faces joined through shared corner positions (`line_ranks`); a line's last face before its point ranks over the line the point ends on, so a stem stays whole (ranked by line alone, the drum's stems were cut back under their ring, apart from their points). The points are the ones the lines were built with, known by their outlines (a line's notch under a point leaves a small piece narrowing to its middle, read as a point). A cut that would only shave a strip under 0.3 mm off a face is skipped (`splits`; a belt's end lay 0.2 mm inside a radome seam's edge and cut 0.3 mm strips off it along its length), a corner within 0.1 mm of a cut lies on it (`ON_CUT`; a stem's side passed 0.035 mm from the ring's corner), and only slivers beside the cover go with it.
- The radome's four seams close in a point on the edge belt's centre line from each side, as the drum's seams meet, each run lying on its face up to 2 mm short of its point (`build_azimuth.over_edge`). Cut under the belt, a seam stopped at the belt's band edge, short of its groove, and showed a light slit.
- The pit's joint seam, across the floor at the turning plate's foot and up both walls to the rim, is one line laid flat in the floor's plane and folded up the walls (`build_azimuth.joint_seam`, `build_plate.Round.sharp` with an inside corner).
- A draped part that its mitre folds over, so it faces into its surface, is dropped (`drape._folded`).

**Checks** on the h68 build:
- Triangles: base 8,375, azimuth 32,184, elevation 17,835.
- `shading_check`: PASS. `scene_checks`: PASS. `keen_check`: 40 PASS, 6 WARN, 5 INFO, as before; no decal within 0.3 mm of its surface.
- `check_winding.py`: 65 closed parts, 0 inside out. `sweep_check.py`: clear at every angle.
- Decal fit to its own face (scratch): footplate 846, pit 77, radome 528, gun box lines 1,563, drum seams 691 faces, none off.
- Groove direction (the skill's `seam_grooves.py` as of today): 1,773 faces, none mirrored, reversed, on scratches or split.
- Mitres: 1,447 joints, 7 broken (5 the gun's check noise above; 2 on the radome, pairs with a 0.3 mm strip of the edge belt that the drape cuts at the bevel, there in h67; rendered clean) and 12 sharp, as before.
- Overlaps of 1 mm2 or more: 33 pairs (176 in h67): 19 the owner's (recesses, hinges and plates over lines on the rotor and the footplate), 2 the radome mount's chrome over its belt (the line passes under the mount), 6 the gun's box lines end to end at 0.1 degrees (3 mm2), 6 strips under 0.3 mm wide (1 to 2.6 mm2) on the footplate and the cone clamps.
- Decals facing into their surface: none.
- Left: the tail slab's border corner, where it turns over the round of the tail top's corner, still shows a light wedge across the line, as in h67.

Renders (outside the repo): `C:\Users\blayl\source\reference\GVK_Weapons\anubis-turret\renders\h68_*.png`.

## 2026-12-15: Lines over the shrouds' top edges wrapped, not draped

Rendering h68's check spots showed a light wedge across the tail's rear seam where it turns from the shroud's side onto its top, there since the tail shroud was built. Every line that runs up a shroud's side and over its top's edge was draped piece by piece over the edge's round; where the top slopes, a line straight across the plate crosses that round at a slant, so its pieces on the round's facets skewed. Five lines do it, each on both sides: the nose slab's and the tail slab's outlines, the neck's and the rear seams, and the prow's strip lines. The prow's showed light slashes across the band too.

**Change:** `shroud.up_and_over` lays such a line from the floor up the side to 6 cm below the top's edge as before (`Side.over_folds`, with its run to the floor), and from there on over the edge and along the top flat in the top's plane, the side unfolded into it, then wraps it over the round (`over_edges`, as the prow's neck-end line), so the band keeps its width over the round. `over_top` and `slab_outline` now return the gun's left half.

**Checks** on the h69 build:
- Triangles: base 8,387, azimuth 32,184, elevation 17,835.
- `shading_check`: PASS. `scene_checks`: PASS. `keen_check`: 40 PASS, 6 WARN, 5 INFO; no decal within 0.3 mm of its surface.
- `check_winding.py`: 65 closed parts, 0 inside out. `sweep_check.py`: clear at every angle.
- Decal fit to its own face (scratch): footplate 848 faces, none off.
- Groove direction: 1,774 faces, none mirrored, reversed, on scratches or split.
- Mitres: 1,441 joints, 7 broken, 12 sharp, the same as h68 (the gun's 5 and the radome's 2 are the check's own).
- Overlaps of 1 mm2 or more: 32 pairs (33): the owner's 19, the radome mount's 2, the gun's 6 end-to-end joints, 5 strips under 0.3 mm wide.
- Decals facing into their surface: none.

Renders (outside the repo): `C:\Users\blayl\source\reference\GVK_Weapons\anubis-turret\renders\h69_*.png`.

## 2026-12-15: Gaps between plates on the hatches and the shroud splits

The owner found Keen's classic seam reads as a bead roll pressed into one sheet, not as a gap between two plates, and wanted a different line in a few spots. A sheet of the prow, the tail and the cone with every painted line as the classic seam, Atlas4 #3 at 16 mm and `Decals_Atlas_A_01` #49 at 29 mm (`h70_seam_pick_now_3_49.png`) led to: "I want the access hatches to be 49. I want the horizontal lines that split the raised shrouds from the footplate to be 49 too." The cone's lines are to be redrawn next, as square panels between the clamps, kept as classic seams.

**Change:** `Decals.gaps()` makes the lines drawn inside it on `PanelingColorable` #49 (a groove with near-symmetric walls, 2048 x 27 px, even along U and transparent round its box, read from the atlas's alpha mask and colour map) at 29 mm, the classic seam's texel size. Both access hatches' outlines (`shroud.hatch`, `build_azimuth.front_hatch`) and the lines along the shrouds' sides where the deck's fold ran (`shroud.fold_line`) are drawn inside it. `Decals.seam(onto=)` starts a point at the edge of the line it ends on: the fold lines' points on the 37 mm seams crossing them start 18.5 mm from that seam's middle, so no bare strip shows beside them. `joins` and `drape` know #49's band as a line's.

**Checks** on the h70 build:
- Triangles: base 8,363, azimuth 32,180, elevation 17,835.
- `shading_check`: PASS. `scene_checks`: PASS. `keen_check`: 40 PASS, 6 WARN, 5 INFO; no decal within 0.3 mm of its surface.
- `check_winding.py`: 65 closed parts, 0 inside out. `sweep_check.py`: clear at every angle.
- Decal fit to its own face (scratch): footplate 829 faces, cone 342, none off.
- Groove direction: 1,673 faces (the #49 lines are left out: their groove reads the same both ways), none mirrored, reversed, on scratches or split.
- Mitres (scratch, now reading #49 too): 1,441 joints, 7 broken, 12 sharp, the same as h69.
- Overlaps of 1 mm2 or more: 32 pairs, as h69.
- Decals facing into their surface: none.

Renders (outside the repo): `C:\Users\blayl\source\reference\GVK_Weapons\anubis-turret\renders\h70_*.png`.

## 2026-12-15: The cone's panels between the clamps

The owner: "I want to redraw the seam lines on the cone pedestal to be more like square panels between the clamps rather than closely following the edges of the clamps, and those should stay as keen seams." A rough preview (`h70_cone_panels_preview.png`: one panel per bay, sides straight up the cone 24 cm from the clamp columns, tops and feet at the old belts) led to: "I like the previewed, but lets make the bottom of the panel follow the slope of the bottom clamp until it is passed the clamp, then it goes up the cone."

**Change:** `cone_clamps.cone_panels` draws one panel between each two clamp columns (28, 90 and the rear clamps beside the breech pit, each way), from the old foot belt to the old top belt, Keen's classic seam with its corners cut as every panel's. Each side (`panel_side`) runs from the foot belt 5 cm off the panels' 2 cm gap round the U clamp's sloping leg, as the old step did, to 5 cm over the gap's top, then straight up the cone to the top. A bolt sits BOLT_IN in from each corner; the #36 pulls move from the 90 degree seams onto the rear panels' front sides (`rear_pulls`). `build_azimuth.cone_decals` keeps the lines beside the breech pit, now from the panels' foot to their top, and no longer draws the belts, the upright seams, the corner bolts or the pulls. The steps round the clamps, their cuts and points, the rear clamps' upright seam and the steps' corner bolts are gone (`Notch`, `cut_lines`, `stem_tip`, `corner_bolts`).

**Checks** on the h71 build:
- Triangles: base 8,353, azimuth 31,871, elevation 17,835.
- `shading_check`: PASS. `scene_checks`: PASS. `keen_check`: 40 PASS, 6 WARN, 5 INFO; no decal within 0.3 mm of its surface.
- `check_winding.py`: 65 closed parts, 0 inside out. `sweep_check.py`: clear at every angle.
- Decal fit (`check_decal_fit.py`): cone 224 faces and clamps' decals 221, none off.
- Groove direction: 1,562 faces, none mirrored, reversed, on scratches or split.
- Mitres: 1,410 joints, 7 broken (the check's own, as h70), 6 sharp (12: the 6 on the cone's steps are gone).
- Overlaps of 1 mm2 or more: 32 pairs, as h70.
- Decals facing into their surface: none.

Renders (outside the repo): `C:\Users\blayl\source\reference\GVK_Weapons\anubis-turret\renders\h71_*.png`.

## 2026-12-15: Painted recesses on the seams, larger hinges, arrows to the front

The owner: "these #36 decals feel misplaced now if they are on a keen seam, is there a paintable version you can swap them with in those locations?. Also I want the hinge decals on the access panels 50% larger", then "I want the little white arrows pointing to the front of the gun too".

**Change:** the #36 recesses over Keen's classic seam use the piece's paintable variant, `Atlas3_Colorable` (`DETAILS`), in place of `Atlas3_Darker`: the prow's nose recess and the tail's (`build_plate.seam_recess` and `Side.recess` take a material) and the cone's two rear pulls (`cone_clamps.rear_pulls`). Those on gap lines (the hatches' recesses, the prow's fold recesses) and on the dark pads and band stay dark; the radome's stay brushed steel. `decals.HINGE` grows 50%: 7.5 x 17 cm, from 5 x 11.3 cm, on both hatches. `shroud.axis_arrow` points both shrouds' triangles to the gun's front (-Y); until now each pointed at the turning axis, so the prow's pointed back.

**Checks** on the h72 build:
- Triangles: base 8,369, azimuth 31,871, elevation 17,835.
- `shading_check`: PASS. `scene_checks`: PASS. `keen_check`: 40 PASS, 6 WARN, 5 INFO.
- `check_winding.py`: 65 closed parts, 0 inside out. `sweep_check.py`: clear at every angle.
- Decal fit (`check_decal_fit.py`): cone and clamps none off; the plate's own fit 829 faces, none off.
- Groove direction: 1,565 faces, none mirrored, reversed, on scratches or split.
- Mitres: 1,410 joints, 7 broken (the check's own, as h71), 6 sharp.
- Overlaps of 1 mm2 or more: 32 pairs, as h71.
- Decals facing into their surface: none.

Renders (outside the repo): `C:\Users\blayl\source\reference\GVK_Weapons\anubis-turret\renders\h72_*.png`.

## 2026-12-16: True 45 degree cuts on the cone, the last slivers cut

The owner picked "Fix last faults": the four sharp cone panel corners by the 90 degree clamps and the sliver overlaps at line joins.

**Change:** `ConePatch.loop` cuts each corner in true metres there (`decals.faceted(stretch=)`): the patch measures its width at the cone's mid height (1.47 m radius), so a 45 degree cut came out 49.5 and 40.5 degrees at the top (1.26 m) and 41 and 49 at the foot (1.67 m), on every panel and the cone hatch; the check saw the four where no fold split the joint. `joins` cut the slivers: `overlap` takes two faces as lying together when either's corners are within 3 mm of the other's plane (the gun's 1.4 m box line faces stood off the short piece beside them at their far end); `cut_under` moves a corner reaching under a cover by less than 0.3 mm out to the side it lies inside (`snap_to_sides`), and cuts across a line, or under a piece of the same line, down to 0.01 mm (`thin_for`), where it skipped anything under 0.3 mm; cuts along a line under another line keep the 0.3 mm floor (h68).

**Checks** on the h73 build:
- Triangles: base 8,351, azimuth 31,876, elevation 17,853 (the gun's wedge cuts).
- `shading_check`: PASS. `scene_checks`: PASS. `keen_check`: 40 PASS, 6 WARN, 5 INFO.
- `check_winding.py`: 65 closed parts, 0 inside out. `sweep_check.py`: clear at every angle.
- Decal fit: cone and clamps none off; the plate's own fit 828 faces, none off.
- Groove direction: 1,562 faces, none mirrored, reversed, on scratches or split.
- Mitres: 1,405 joints, 7 broken and 2 sharp, all the check's own (the gun's slanted fold cuts, the radome's line ends); the 4 sharp cone corners are gone.
- Overlaps of 1 mm2 or more: 21 pairs, all details laid over seams on purpose (recesses, hinges, pulls); the 11 slivers of 1 to 3 mm2 (gun 6, cone 3, skirt 2) are gone.
- Decals facing into their surface: none.

Renders (outside the repo): `C:\Users\blayl\source\reference\GVK_Weapons\anubis-turret\renders\h73_*.png`.

## 2026-12-16: More gaps from the seam picks

The owner asked for one sheet of the remaining spots where a #49 gap could replace Keen's classic seam (`h73_seam_picks.png`: each spot as it is and as a gap, swapped in a copy of the h73 build) and picked five: the prow's side brackets, the six dark panels round the cone, the ring round the cone's foot, the outer edge of the dark ring, and the gun drum's frames. The prow's and the tail's top panels, the breech's rings in the channel, the radome's seams and its arm rings stay Keen's. The lines by the toe slabs were left off the sheet: they lie almost wholly under the slabs (a swap changed 252 pixels of a close view), so they wait for the buried-faces pass.

**Change:** `build_plate.panel_line` draws inside `Decals.gaps`, so the outlines of the six skirt panels and the two brackets are gaps; so are the dark ring's outline (`ring_line`) and the circle on its floor. `import_gun._keen_lines` redraws the drum's painted lines outside the channel (the `_Az` half: both round sides' frames, the channel walls' outlines and the short uprights by the side ports) as the gap at 29 mm instead of the classic seam at 37 mm; the breech's lines in the channel stay Keen's. `_lines` reads the gap's band, so the chamfers on the drum's frame corners stay.

**Checks** on the h74 build:
- Triangles: base 8,348, azimuth 31,872, elevation 17,853.
- `shading_check`: PASS. `scene_checks`: PASS. `keen_check`: 40 PASS, 6 WARN, 5 INFO.
- `check_winding.py`: 65 closed parts, 0 inside out. `sweep_check.py`: clear at every angle.
- Decal fit: cone and clamps none off; the plate's own fit 827 faces, none off.
- Groove direction: 1,041 classic seam faces (the gaps have no one-sided groove), none mirrored, reversed, on scratches or split.
- Mitres: 1,406 joints, 7 broken and 2 sharp, the same as h73, all the check's own.
- Overlaps of 1 mm2 or more: 21 pairs, the same as h73, all details laid over seams on purpose.
- Decals facing into their surface: none.

Renders (outside the repo): `C:\Users\blayl\source\reference\GVK_Weapons\anubis-turret\renders\h73_seam_picks.png`, `h74_*.png`.

## 2026-12-16: The h74 gaps back to Keen's seam

Of the h74 comparison (`h74_gaps_h73_vs_h74.png`), the owner: "1-5 should be keen seams then". All five spots built as gaps in h74 (the prow's side brackets, the six dark skirt panels, the ring round the cone's foot, the dark ring's outer edge, the gun drum's frames) are Keen's classic seam again: `build_plate.py`, `decals.py` and `import_gun.py` are back to h73 as they were, so the model is the h73 build and its checks stand.

## 2026-12-16: Hidden faces cut, z-fighting fixed

The owner picked "Hidden faces first": the buried-face cull and the whole-model z-fight scan (se-dev-blender pipeline stages 10 and 11), with no look change.

**Change:**
- `builders/cull.py` is the build's last step (`build_all.py`). It applies every Main mesh's modifiers, then cuts each face whose corners, centre and side and fan-triangle middles, nudged 0.5 mm out, all lie inside another closed solid of the same moving part. A decal face goes only when wholly inside one. Screens and the interaction highlight meshes (`*_section_*`) are never cut, since the game outlines the whole mesh: the first build cut 694 of the conveyor port's 750 faces. The builders stay the source of truth; nothing is frozen.
- It cut 7,471 triangles. The most: the cone's clamp bolts (1,128), the breech's yoke shaft (784), the cone's undercut (694), the radome's conduit fittings (546), the cone's top clamps (540) and the breech's dorsal core (522); all 104 of the sensor aperture's. At the toe slabs, the 2 line faces wholly under a slab went; 6 more lie 60 to 70% under one and still show a sliver, so they stay (cutting them would add triangles).
- Z-fighting fixes: the radome arm's three conduit fittings overlap, so the two side conduits' flanges and nuts are 4 mm shorter than the middle one's (`build_azimuth.FITTING_SIDE_SHORT`). The terminal screen stands 3.5 mm off its panel, 1.5 mm plus the game's 2 mm position step plus 0.5 mm (`terminal.SCREEN_LIFT`; it was 1.5 mm). The drum's first facet behind each boom's tangent line lay under 1.5 mm off the boom's flat side over 7 cm: where the side covers it, it is sunk 3 mm into the boom over a 4 mm slope and the cull takes it (`import_gun._sink_drum_under_booms`). A first try moved the booms' sides' front edges 86 mm back instead, which showed 86 mm more white drum beside each boom: dropped.
- Tools: `tools/zfight_scan.py` (the Avenger's scan for this model; a face on a decal atlas material counts as a decal, so the Artemis's painted ammo hatch 1.5 mm off its cowl is no find; `--packed` rounds as the game does) and `tools/check_buried.py` (the cull's test again on a built file).

**Checks** on the h76 build:
- Triangles: base 8,265, azimuth 26,653, elevation 15,747 (h73: 8,351, 31,876, 17,853).
- `zfight_scan.py`: one pair left, the conveyor port (below); no flush pairs. Packed: the same, plus 12 decals on their surfaces that the export's decal snap moves.
- `check_buried.py`: 0 faces.
- `shading_check`: PASS. `scene_checks`: PASS. `keen_check`: 40 PASS, 6 WARN, 5 INFO, as h73.
- `check_winding.py`: 4 closed parts, 0 inside out; the cull opens the others (h73: 65, 0 inside out). `sweep_check.py`: clear at every angle.
- Decal fit: cone and clamps none off; the plate's own fit 826 faces, none off. Groove direction: 1,562 faces, none mirrored, reversed, on scratches or split.
- Mitres: 1,405 joints, 7 broken and 2 sharp, as h73. Overlaps: 21 pairs, as h73. Decals facing into their surface: none.
- 24 views rendered before and after: only the terminal screen (2 mm higher) and the side conduits' caps (4 mm shorter) differ.

**Left:** the plate's bottom covers the slimmed conveyor port, and two 11 mm strips of its frame lie level with the bottom and flicker yellow through it (opened in h77).

## 2026-12-16: The conveyor port opened from below

Of a rough preview (`h76_port_now_vs_open.png`: the plate as it was, and with a box cut under the port), the owner picked "Open the plate": the base's bottom conveyor port shows from below as a vanilla port and the Artemis's do.

**Change:** `build_plate.build_port_pocket` cuts a pocket of the port's outline (the convex hull of its corners seen from below, the eight-sided frame) from 5 cm under the plate's bottom up to the port's top, 23 cm up, before the shrouds and the decals (`footplate.py`). Its walls and roof lie on the port's sides and top, facing them, so nothing flickers; the strip of wall under the frame, 13 to 23 mm, is dark metal, as the plate's other cuts are.

**Checks** on the h77 build:
- Triangles: base 8,333, azimuth 26,653, elevation 15,747.
- `zfight_scan.py`: no same or flush pairs; the port and the pocket touch back to back. Packed: only the 12 decals on their surfaces that the export's decal snap moves. `check_buried.py`: 0.
- `shading_check`: PASS. `scene_checks`: PASS. `keen_check`: 40 PASS, 7 WARN, 4 INFO: paintable white is 39% of the visible surface, 1 point under the band, as the port's yellow and dark hatch take part of the bottom; yellow with no decals moved from INFO to PASS.
- `check_winding.py`: 4 closed parts, 0 inside out. `sweep_check.py`: clear at every angle.
- Decal fit: cone and clamps none off; the plate's own fit 825 faces, none off. Groove direction: 1,561 faces, none mirrored, reversed, on scratches or split. Mitres: 1,404 joints, 7 broken and 2 sharp. Overlaps: 21 pairs. Decals facing into their surface: none. (The line tips and the plate's decal counts move by one or two from build to build with no change to their code.)

Renders (outside the repo): `C:\Users\blayl\source\reference\GVK_Weapons\anubis-turret\renders\h76_port_now_vs_open.png`, `h77_port_pocket.png`.

## 2026-12-16: The underside

The owner: "the entire bottom of the turret needs some panels and details. Use a critic to come up with something simple and clean but interesting for the rare times players see underneath it". A critic proposed "keel and wings": four bays sunk inside a flat rim, two ribs and a keel. Of a rough preview lit from below (`h78_underside_preview.png`), the owner picked "Build, fill the nose bay": the same, plus a mirrored pair of paintable #36 recesses along the nose bay's rear wall, the largest bay and nearly empty.

**Change:** new `builders/underside.py`, called from `footplate.py` after the port's pocket. The bays come from the plate's own outline, not the critic's hand points: inset 0.20 m, clipped by the ribs centred on the waists' corners (y 0.57 and 4.43, 0.20 m wide) and by the keel (x within 0.95), each corner of 90 degrees or less cut 10 cm along each side. One boolean cuts all four in the paint's material; the cutter's section carries the mouth round's first facet 2 mm below the bottom face, so it crosses the face rather than touching it. The decals go into the plate's decal meshes last, so no earlier bolt's random turn moves. `Decals.x_panel` lays the Avenger's split X (Atlas3 #42), right-handed; `shroud.axis_arrow` now takes the face's normal, for the arrows under the plate.

**Checks** on the h78 build:
- Triangles: base 8,921 (588 more), azimuth 26,653, elevation 15,747.
- `zfight_scan.py`: no same or flush pairs. Packed: the same 12 decals on their surfaces as h77. `check_buried.py`: 0.
- `shading_check`: PASS. `scene_checks`: PASS. `keen_check`: 40 PASS, 7 WARN, 4 INFO, as h77.
- `check_winding.py`: 4 closed parts, 0 inside out. `sweep_check.py`: clear at every angle.
- Decal fit: cone, clamps, pit, radome and rotor none off; the plate's own fit 847 faces, none off. Groove direction: 1,563 faces, none mirrored, reversed, on scratches or split. Mitres: 1,405 joints, 7 broken and 2 sharp. Overlaps: 21 pairs. Decals facing into their surface: none.

Renders (outside the repo): `C:\Users\blayl\source\reference\GVK_Weapons\anubis-turret\renders\h78_underside_preview.png`, `h78_underside_below.png`, `h78_underside_low.png`, `h78_underside_wing.png`, `h78_underside_nose.png`.

## 2026-12-16: The underside as seams

The owner, of h78: "those X panel decals look misplaced". Of a sheet of the wing bays (`h79_wing_options.png`: as built, plain, a #36 on the outer wall, two #33 hatches, a #22 grille) they picked the #36, adding: "I don't think they need to be 3D mesh features, I think you can just use keen seam decals for those shapes instead".

**Change:** `underside.py` draws the four bay outlines, the same shapes, as closed Keen classic seams (`faceted`, `CORNER_CUT`) and puts a painted #36 on each wing's outer seam, over the seam's inner half as on the prow; the nose's pair sits on its rear seam. The sunk bays and their rounds are gone. Decals 1.5 mm off a flat bottom would stand past the mounting face, so the field inside a 5 cm rim is sunk 4 mm (one boolean, `Helper_UnderField`), the skill's recipe for a bottom face. `Decals.x_panel` is gone with the X panels (`decals.py` as at h77).

**Checks** on the h79 build:
- Triangles: base 8,383 (h77 8,333; h78 8,921), azimuth 26,653, elevation 15,747. Lowest point of every mesh: -2.500 m, the decals -2.4975 m.
- `zfight_scan.py`: no same or flush pairs. Packed: the same 12 decals on their surfaces as h77, none on the field. `check_buried.py`: 0.
- `shading_check`: PASS. `scene_checks`: PASS. `keen_check`: 40 PASS, 7 WARN, 4 INFO, as h77; decals rounding onto their surface in the game's packing still 132, none new.
- `check_winding.py`: 4 closed parts, 0 inside out. `sweep_check.py`: clear at every angle.
- Decal fit: cone, clamps, pit, radome and rotor none off; the plate's own fit 886 faces, none off. Groove direction: 1,615 faces, none mirrored, reversed, on scratches or split. Mitres: 1,458 joints, 7 broken and 2 sharp, as before. Overlaps: 25 pairs, the 4 new #36 over their seams on purpose. Decals facing into their surface: none.

Renders (outside the repo): `C:\Users\blayl\source\reference\GVK_Weapons\anubis-turret\renders\h79_wing_options.png`, `h79_underside_mid.png`, `h79_underside_wing.png`, `h79_underside_nose.png`, `h79_underside_low.png`.

## 2026-12-16: More underside details

The owner: "add some more details to the bottom, continue to keep it clean". Of a labelled sheet of five candidates on the h79 underside (`h80_more_details.png`), they picked #14 (a bolt in each panel corner), #36 (a pair on the tail panel's front seam, mirroring the nose's), #58 (a Keen seam plate round the conveyor port) and #10 (four jack points on the ribs), and left out #31 (two hinged lids on the nose panel).

**Change:** `underside.py`: `_corner_bolts` sets a bolt BOLT_INSET (60.5 mm) from both seams' centre lines at each panel corner, clear of the seam's chamfer there; a run of corners nearer each other than 25 cm shares one bolt midway (`_merged`): 16 bolts. `_port_plate` takes the port's frame outline seen from below (as `build_port_pocket` does), drops its collinear points and draws a closed seam 10 cm outside it. `_tail_decals` adds the tail's #36 pair (`_seam_pair`, shared with the nose). The jack points are Atlas3 #10, 10 cm, on each rib's centre line 1.10 m each side.

**Checks** on the h80 build:
- Triangles: base 8,459 (76 more), azimuth 26,653, elevation 15,747. Lowest point of every mesh -2.500 m, the decals -2.498 m.
- `zfight_scan.py`: no same or flush pairs. Packed: the same 12 decals on their surfaces, none on the underside. `check_buried.py`: 0.
- `shading_check`: PASS. `scene_checks`: PASS. `keen_check`: 40 PASS, 7 WARN, 4 INFO, as h79; decals rounding onto their surface in the game's packing still 132.
- `check_winding.py`: 4 closed parts, 0 inside out. `sweep_check.py`: clear at every angle.
- Decal fit: cone, clamps, pit, radome and rotor none off; the plate's own fit 924 faces, none off. Groove direction: 1,631 faces, none mirrored, reversed, on scratches or split. Mitres: 1,474 joints, 7 broken and 2 sharp, as before. Overlaps: 27 pairs, the tail's two #36 over their seam on purpose. Decals facing into their surface: none.

Renders (outside the repo): `C:\Users\blayl\source\reference\GVK_Weapons\anubis-turret\renders\h80_more_details.png`, `h80_underside_mid.png`, `h80_underside_nose.png`, `h80_underside_keel.png`, `h80_underside_tail.png`.

## 2026-12-16: Dark panels under the plate

The owner: "how about adding some verydark metal panels under there too to match the style?". Of a rough sheet (`h81_dark_options.png`: the port's plate, the tail panel, the wings, or the frame round the panels dark), they picked "wings tail nose port": every panel and the port's plate dark, the keel, ribs and rim paint.

**Change:** the field's cutter (`underside.build_field`) now has a split top: each panel and the port's plate is one face on the plate's dark index, up to its seam's centre line, and the paint round them is filled (`tessellate_polygon`, checked against the areas) and merged flat (`_cap`). `build_plate.cut_from_plate` takes `material=None` to keep each cutter face's own index. The corner bolts and the #36 recesses, which lie on the dark side of their seams, are `Atlas3_Darker` as on the top's dark pads; the jack points on the ribs stay painted. `footplate.py` makes the panels once for the field and the decals.

**Checks** on the h81 build:
- Triangles: base 8,549 (90 more), azimuth 26,653, elevation 15,747. The field: 13.19 m2 dark, 8.51 m2 paint. Lowest point of every mesh -2.500 m, the decals -2.498 m.
- `zfight_scan.py`: no same or flush pairs. Packed: the same 12 decals on their surfaces, none on the underside. `check_buried.py`: 0.
- `shading_check`: PASS. `scene_checks`: PASS. `keen_check`: 40 PASS, 7 WARN, 4 INFO, as h80. Moved: Colorable share 39% to 30% (WARN, band 40-81), VeryDark outside shadow fill 40% to 45% (WARN), lines whose variant matches the paint under them 97% to 81% (PASS, band 79-100: the classic seams on the joins lie half on dark), decal variants matching 89% to 87% (PASS).
- `check_winding.py`: 4 closed parts, 0 inside out. `sweep_check.py`: clear at every angle.
- Decal fit: cone, clamps, pit, radome and rotor none off; the plate's own fit 924 faces, none off. Groove direction: 1,632 faces, none mirrored, reversed, on scratches or split. Mitres: 1,474 joints, 7 broken and 2 sharp, as before. Overlaps: 27 pairs. Decals facing into their surface: none.

Renders (outside the repo): `C:\Users\blayl\source\reference\GVK_Weapons\anubis-turret\renders\h81_dark_options.png`, `h81_underside_mid.png`, `h81_underside_low.png`, `h81_underside_wing.png`, `h81_underside_tail.png`.

## 2026-12-16: Dark lines round the dark panels

The owner, of h81: "those verydark panels should use the dark metal seam instead too, plus the #36 decals should be on the dark metal side of the seam rather than the painted". The #36s did lie on the dark side of the join (read from the mesh: the wing's from x 1.925 to 1.977, the join at 1.977), but Keen's classic seam, paintable and centred on the join, painted a light strip 18.5 mm onto the dark metal, and the #36s covered that half, so they read as on the paint.

**Change** (`underside.py`): the line round each panel and the port's plate is the dark metal's own seam (`Atlas4_Darker`, Atlas4 #3, 16 mm, 7.5 mm chamfers), as on the pit's plates, wholly on the dark metal: its centre line 8 mm inside the panel's outline (`_dark_line`), and the dark metal's edge follows its outer edge, chamfers included (`_join`). Each #36's wide edge lies on that centre line, over the line's inner half. The corner bolts sit 45 mm from the line's centre line (`DARK_BOLT_IN`, as `build_azimuth.PIT_BOLT_IN`), 7.5 mm nearer the edge than before.

**Checks** on the h82 build:
- Triangles: base 8,593 (44 more, the joins' chamfers), azimuth 26,653, elevation 15,747. The field: 13.19 m2 dark, 8.51 m2 paint, as h81. Lowest point of every mesh -2.500 m, the decals -2.498 m.
- `zfight_scan.py`: no same or flush pairs; packed, the same 12 as h81, none on the underside. `check_buried.py`: 0.
- `shading_check`: PASS. `scene_checks`: PASS. `keen_check`: 40 PASS, 7 WARN, 4 INFO. Lines whose variant matches the paint under them 81% to 97% (PASS); decal variants matching 87% to 89%; Darker against paint decal density 1.28x to 1.49x; median line width 20.1 to 18.5 mm (all PASS). Colorable share still 30% (WARN).
- `check_winding.py`: 4 closed parts, 0 inside out. `sweep_check.py`: clear at every angle.
- Decal fit: cone, clamps, pit, radome and rotor none off; the plate's own fit 925 faces, none off. Groove direction: 1,564 faces, none mirrored, reversed, on scratches or split. Mitres: 1,474 joints, 7 broken and 2 sharp, as before. Overlaps: 27 pairs. Decals facing into their surface: none.

Renders (outside the repo): `C:\Users\blayl\source\reference\GVK_Weapons\anubis-turret\renders\h82_underside_mid.png`, `h82_underside_wing.png`, `h82_underside_tail.png`, `h82_wing36.png`, `h82_tail36.png`.

## 2026-12-16: Defect sweep before the wrap-up

The owner picked "Defect sweep first": look over every part up close with the skill's rules and fix what turns up, then wrap stage 1 up.

**Looked at** (h82 build, 40 close renders): the prow, the side decks and their dark pads, the tail shroud and keypad, the plate's band, the four sides of the cone, the gun pit with the gun hidden, the turning plate and hazard ring, the drum halves, the radome front and back with its arm, the gun's barrel rails, breech, prongs and sensor, and the underside's nose, port and rim. All checks were clean, and so was the style check apart from the owner's accepted warnings.

**A line-end scan** (a scratch script): every open end of a panel line, and how far it stops from the nearest other part. 30 ends stop 4 to 50 mm from a part. One group was a fault; the rest were not:
- The drum's top seam stopped 9 mm short of the radome arm's foot plate behind it and 11 mm short in front. `build_azimuth.clear_decals_under` deleted whole line pieces whose middles lay under the plate, so the line stopped where a piece ended. The owner had asked that lines "visually appear to pass under something like the radome mount". The line decals are now cut along the plate's four sides first (`_cut_at_foot`), and the line meets the plate at both ends (the front end's 5 mm is the flat plate's corner standing off the round drum, behind the line's end).
- The keypad's seam (31 mm from its screen) and the cone's line by the breech pit (28 mm) end at the keypad's bezel and at the panels' foot edge.
- The gun's lines by the yoke (4 to 8 mm, under its edge), the port on the drum (17 mm, at its rim), and the drum seams 8 to 20 mm from the prongs' dark slabs. The slabs pitch with the gun, so that gap moves through about 13 cm and cannot be closed.

**The build was not repeatable**: two builds of the same code made the plate 4,692 and 4,688 triangles (the conveyor port entry, h77, had seen counts "move by one or two from build to build"). Sets of BMesh elements iterate in memory order, and `dissolve_limit` (the plate's hull and the underside's cap) and `remove_doubles` (the line joins) merge differently in a different order. `common.unique` gives each such set a fixed order, in `breech_pit`, `build_plate`, `cone_clamps`, `grooves`, `import_gun`, `joins`, `underside` and `build_azimuth`. Two builds now match object for object.

Left as found:
- The barrel's glowing rails show dim patches in the render. Measured, the rails stand 2.3 to 6.4 mm in front of the blades' chrome with nothing in front of them, so the patches are the texture.
- The drums' rusty inner walls remain an open stage 2 decision.

**Checks** on the h83 build:
- Triangles: base 8,591, azimuth 26,655, elevation 15,747.
- `zfight_scan.py`: no same or flush pairs; packed, the same 12 as h82. `check_buried.py`: 0.
- `shading_check`: PASS. `scene_checks`: PASS. `keen_check`: 40 PASS, 7 WARN, 4 INFO, as h82.
- `check_winding.py`: 4 closed parts, 0 inside out. `sweep_check.py`: clear at every angle.
- Decal fit: cone, clamps, pit, radome and rotor none off; the plate's own fit 925 faces, none off. Groove direction: 1,565 faces, none mirrored, reversed, on scratches or split. Mitres: 1,475 joints, 7 broken and 2 sharp, the check's own as before. Overlaps: 27 pairs. Decals facing into their surface: none.

Renders (outside the repo): `C:\Users\blayl\source\reference\GVK_Weapons\anubis-turret\renders\h83_foot_seam_before.png`, `h83_foot_seam_rear.png`, `h83_foot_seam_front.png`.

## 2026-12-16: Stage 1 wrap-up

The owner picked the wrap-up after the defect sweep.

- `stage1-report.md` rewritten for the h83 model, with the decisions left for stage 2.
- Hero shots on the blue backdrop of h72, build h83: `hero_front.png`, `hero_rear.png` and `hero_top.png` in this folder.
- The 747 work renders, the 11 contact sheets and `h37_foot_options.png` (about 1.2 GB) moved to the reference folder outside git (the note at the top of this log). `tools/run_round.py` writes there now (`ANUBIS_RENDERS` changes it).
- `design.md`: its status, the version B pedestal and ring rows of the measured table, and where the renders live.

## 2026-12-16: Gemini critic, two drum lines and the lock (h84)

Asked whether to lock the model, the owner asked for a "critic with gemini" first. A Gemini worker (Orca, read-only) looked over 51 close-ups of the h83 build and the three hero shots against the skill's rules and this folder's design doc, and reported two findings:

1. The tail vent's straps stand above the shroud's top. Not so: measured on the mesh, their tops are 4 mm under the shroud's edge at the tail and 5 mm at the prow; from straight above (`t02`) their ends show at the rim because they stop 15 mm short of it.
2. A drum line ends square short of the dark slab above it (`v6`). Right: the two lines behind the breech, on the drum's rear wall, ended 9.5 mm under the slabs that pitch with the gun (`Prongs_Hull`), leaving a strip of paint between the line and the slab. The line-end scan of the h83 sweep had listed them with the two on the drum's sides and left all four as found, as the slabs move. The side pair stays: there the slab lies flush with the drum and the line ends on the seam between them; the scan's 8.5 mm runs to the slab's rounded front edge, which curves in away from the drum.

The owner: "Close gaps, then lock". `build_azimuth.meet_prongs` runs each free end of a seam that a ray along the line meets a slab within 2 cm of on to the slab, 0.5 mm short of it, its texture stretched to match: the two rear ends, 9.5 mm each. They cannot run on beneath the slab, which lies on the drum; with the gun at rest they meet it, and as it lifts the slab moves off them.

**Checks** on the h84 build: the same as h83 throughout (triangles base 8,591, azimuth 26,655, elevation 15,747; `zfight_scan.py` 0 same and 0 flush, packed the same 12; `check_buried.py` 0; shading, scene, winding, sweep, decal fit, grooves, mitres 1,475/7/2, overlaps 27; `keen_check` rows unchanged). The line-end scan lists only the side pair.

The owner locked the model's look. Renders: `C:\Users\blayl\source\reference\GVK_Weapons\anubis-turret\renders\h84_rear_end_before.png`, `h84_rear_end_after.png`; the critic's pictures in that folder's `critic-h83\`.

## 2026-12-16: Look test in game (h85)

The owner: "I want to see a test block in-game before freezing the model", and picked the look test: the whole model at rest as one fixed block in a small local test mod.

- `tools/look_test.py` turns a build into the test scene: every mesh parented under `Base_Plate`, its world matrix kept; the empties and helpers dropped; two box collisions (the plate, the turret); subtype `GVK_ApolloLookTest`, large grid, exported to `%APPDATA%\SpaceEngineers\Mods\GVK_ApolloTest\Models\GVK_ApolloLookTest`. SEUT's pop-ups crash a background Blender, so it reports them as text. Its .blend is in the reference folder's `look-test\`. The mod's block (a plain `CubeBlock`, 3 × 2 × 5, a mount point on the whole bottom, category "GVK Anubis Test") and its icon (the front hero shot) are in the mod folder only.
- The skill's export (`export_scenes.py`) stopped before writing anything, twice:
  1. Its decal snap left zero-area faces in five decal meshes after its degenerate-face drop had run (lesson filed). The look test ran the export with that drop again after the snap.
  2. Snap faults it could not clear: a 1 mm strip of the paintable line under each of the four slits between the nose's and the tail's middle slab and its corner slabs (`PAD_SLIT`), buried between the slabs' walls. A dark face now names its slit edges (`DarkFace.slits`), and its mouth reaches over the slit to the corner slab's wall, so the line is cut off across it (95 triangles fewer, all 1 mm wide). Two big line triangles on the prow at (±0.56, -2.02, -2.10) stayed 0.1 mm over the game-rounded surface after the snap's 4 passes; the look test ran a further lifting snap of 10 passes, which cleared them and stood none of the plate's lines more than 2.9 mm off it.
- Removing the strips changed the faces' order, and one end piece of the deck line at y 0.38 then ran against its line, its groove reversed (the skill's groove check: 1 reversed joint). `grooves._one_way` walks each run from its first face, and a face it reaches first across a square mitre, where either way agrees, keeps its way. `grooves._mend` now turns the faces running against the larger area of their straight run (10 in this build). Compared face by face with h84, every line is laid the same (only a few faces start from another corner).

**Checks** on h85: triangles base 8,494, azimuth 26,655, elevation 15,747; `zfight_scan.py` 0 same and 0 flush, packed 12; `check_buried.py` 0; shading, scene, winding, sweep and decal facing as h84; grooves 1,517 faces, 0 reversed; mitres 1,454/7/2 (21 joints were the strips'); overlaps 27; plate decal faces off their surface 230 of 897 (the strips were 48); `keen_check` rows unchanged. Export: 0 missing faces; the MWM's box is 5.09 × 4.07 × 12.45 m, inside the block but for 2 mm of the rear booms' bevel. `setk lint` on the mod: PASS (2 definitions, 1 model).

## 2026-12-17: Look test findings (h86)

The owner, of the h85 block in game: "overall the model looks great, but some of the decals look like the wrong type, and the hinges on the access panels hinge decals are underneath the seams instead of on top of them like I wanted".

- The game draws decals in a fixed order, whatever their height: the 0.5 mm lift (`OVER_SEAM`) put the hinges and recesses on top only in Blender. `builders/overlays.py` cuts each line away under every decal laid over it (27 in all: hinges, #36 recesses, the cone's clamp bolts, the radome's pulls, the underside's dark #36s), under what the game draws of it: the convex hull of its texels at least half opaque, one texel off its rounded ends, clipped to the line faces it meets. Line area left under them 0.44 mm² (109,257 mm² in h85); cutting along the decals' quads instead left 1,400 more triangles.
- #49 drew in game as a wide doubled line, a dark rim each side of a light middle, where Blender shows a thin dark gap. The owner picked both in game: `ANUBIS_GAP_LINE` builds the gap lines as Keen's thin panel line (`thin`, Atlas4 #3 on `Atlas4_Colorable`, 16 mm; the default), #49 (`gap`) or the classic seam (anything else).
- Decal variants follow the metal under them, the three the owner picked: the #36 recesses on the hatches' outlines and the fold lines are paintable (`seam_recess` and the hatch recesses default to `DETAILS`); the vent slots on the dark skirt pads are the dark piece; the gun's Artemis decals are matched to the faces under them after the buried-face cull (`import_gun.match_hosts`: dark pieces on paint to `Atlas3_Colorable`, dark lines on the barrel's steel to `Atlas4_Chrome`; matched before the cull, hidden steel faces under the barrel blades gave 36 wrong picks). Left as they were: the dark deck ring's classic seam (h74, h75), the drum seams' four run-ons on to the dark slabs (h84), the cone's 12 steel bores, and the four jack points, which lie on paint (`keen_check` names the larger region's material, dark there).
- `tools/look_test.py --subtype` names the block, so A and B go side by side in the test mod with h85.

**Checks** on h86 A (B where it differs): triangles base 8,546 (8,644), azimuth 26,722 (26,729), elevation 15,747; `zfight_scan.py` 0 same, 0 flush, packed 12; `check_buried.py` 0; shading, scene, winding, sweep, decal facing and own-surface fit as h85; grooves 1,526 (1,635) faces, 0 reversed; mitres 1,433 (1,431)/7/2; plate decal faces off their surface 236 of 904 (966); overlaps 78 (86), all 1 to 117 mm² of line under decals' clear corners; `keen_check` 40 PASS, 7 WARN, 4 INFO, decal variant match 94% (89% in h85), line variant 90%, its region host misreading the barrel blades' steel. Export: both 0 missing faces. `setk lint` on the mod: PASS (2 definitions, 3 models).

## 2026-12-17: Thin lines everywhere, look test C (h87)

The owner, of the h86 look test: "now the seam on the access panels looks more like a rounded bead roll, and the keen seams look more like a hard V shape groove, but not really separate panels. A the access panel seams look thinner but cleaner and more like a panel split (I like them). B, is just looks like all keen seams", then "I kinda just want to use them everywhere, can you do a version with all those and also use the verydark metal #36 decals?"

- `ANUBIS_PAINT_LINE=thin` (decals.py; default `classic`, the current look) lays every painted line as Keen's thin panel line, Atlas4 #3 on `Atlas4_Colorable`, 16 mm: `SEAMS` and `SEAM_W` follow it, so the chamfers (`CORNER_CUT`, 7.5 mm), the bolts beside a line (`BOLT_IN`, `BOLT_INSET`, now worked out from `SEAM_W`) and the gun's lines (`import_gun._keen_lines`, kept on the Artemis's own material at 16 mm) go with it. `grooves` lays only the classic seam's faces. The radome's fixed white keeps its 16 mm classic seam: Atlas4 #3 has no fixed light variant (Darker there was "too contrasted", 2026-12-13).
- The #36 recesses laid on lines (`LINE_RECESS`: the hatches', the fold lines', the prow's and tail's middle ones, the cone's rear pulls) are `Atlas3_Darker`, Atlas3's darkest, with the thin line, and paintable with the classic seam.
- `overlays.clear_left_under`: on the first C build a 4 mm wedge of line (2,242 mm²) stayed under the prow's middle #36, where the thin line's edge lay on the recess's wide edge and the cut's snap left a piece; every line face whose middle still lies under a decal after the cuts is now deleted (1 in C, 0 in A).
- Look test C, `GVK_ApolloLookTestC` ("Apollo Look Test C (thin lines everywhere)"), is in `Mods\GVK_ApolloTest` beside h85, A and B.

**Checks** on h87 C: triangles base 8,504, azimuth 26,682, elevation 15,667; `zfight_scan.py` 0 same, 0 flush, packed 11; `check_buried.py` 0; shading, scene, winding, sweep, decal facing and own-surface fit clean; grooves 231 faces (the radome's), 0 reversed; mitres 1,444/7/2; plate decal faces off their surface 234 of 884; overlaps 70, line area under what the game draws of the decals 0.40 mm²; `keen_check` 39 PASS, 8 WARN, 4 INFO (new: two line corners by the tail's slabs at (±0.66, 5.04) 0.12 mm off the surface). Export: 0 missing faces, 411 decal faces snapped, none left. The default build (A) is unchanged: 8,546 / 26,722 / 15,747. `setk lint` on the mod: PASS (2 definitions, 4 models).

## 2026-12-17: Paintable #36s, the thin line by default, a wider footprint (h88)

The owner, of look test C: "I like C, but the verydark #36 decals just don't fit in with the seams on paintable textures. Are there non-paintable seam decals available? if not then lets swap the #36 decals to paintable ones when on a paintable texture", and "I want to see a variant that widens the footprint proportionally 20% (the point where it connects to the gun body cylinder should not change, and it should scale down to the footplate that is 20% larger".

- Non-paintable lines exist (Keen's thin line in Darker, VeryDark, Chrome and Yellow; the classic seam in plain light grey and Darker). Of a sheet of C as built, C with paintable #36s and C with every painted line in Darker or VeryDark (render `h88_seam_options.png`), the owner picked paintable #36s. `LINE_RECESS` is `Atlas3_Colorable` with either line, and `ANUBIS_PAINT_LINE` defaults to `thin`: the default build is C with paintable #36s (look test D).
- The wider footprint is a rough scale of the built D (`widen.py`, kept with the look-test files in the reference folder's `look-test\`, not in the builders): every vertex of the fixed base scaled 1.2 in plan about the azimuth axis; on the azimuth part the cone's surface moves out by 0.2 of its foot radius at its foot and not at all at its top, linearly between, points inside or outside it in proportion to their radius, so its slopes stay straight and its facets flat (scaling each height by its own factor bowed the slopes by up to 25 mm and stopped the export on 113 decal faces off their surface). The breech pit's dark details would not lie flat on its reshaped walls and are left out of E. Render `h88_footprint_20.png` (the first, bowed scale). The owner picked a rough look test in game over a real build.
- Look tests D and E are in `Mods\GVK_ApolloTest`.

**Checks** on h88 D (the default build): as h87 C, the #36s' material only: triangles base 8,504, azimuth 26,682, elevation 15,667; `zfight_scan.py` 0 same, 0 flush, packed 11; `check_buried.py` 0; shading, scene, winding, sweep, fits clean; grooves 231 faces, 0 reversed; mitres 1,444/7/2; overlaps 70, line under decals 0.40 mm²; `keen_check` 39 PASS, 8 WARN, 4 INFO. E (scaled): sweep clear from -20 to +42.5, the breech on the cone at +45. Export: D and E 0 missing faces. `setk lint` on the mod: PASS (2 definitions, 6 models).

## 2026-12-17: The wider footprint built, the radome's chrome line (h89)

The owner, of look test E: "I like this larger base version, all of the seams and decals and stuff need to be re-adjusted accordingly. For example the round bolts in the cone bottom clamps are stretched out wide now", "the lower clamps might need to be re-scaled so they are a consistent thickness too on the sides and top. The control panel might need to be re-scaled to keep its proportions and size too", "you probably need to re-scale the conveyor port to match vanilla size after the base re-sizing"; and "the seam lines on the radome disappear when i pull back only a few meters".

- `common.FOOTPRINT` (env `ANUBIS_FOOTPRINT`, default 1.2) and `common.wide()`: the plate outline, the cone's foot radius and the plan positions laid along them (the prow's slope, the neck and cut seams, the brackets, the shrouds' panels, strips, seams and straps, the underside's arrows and jack points) move out 1.2 about the axis; heights, line widths, bolts, decals, chamfers and skirt insets keep their size. The prow shroud's top rises 11 cm at its vent (0.54 m over the deck), its sides kept at 45 degrees. The conveyor port (1.36 m) and the terminal screen (146 x 250 mm) were already their true size in the builders; the screen moved back with the tail.
- The breech pit: the swept floor rose again behind its lowest point, which the old cone had cut off, and the wall plates' tips stood off the walls (12 decal faults); `breech_pit.held_level` keeps the floor level from its lowest point to the foot, and `wall_plate` follows every floor fold. The new level plate is too short for the drain grate, which overlapped it; `grate_plate` puts the grate on the lowest plate with room.
- Cone clamps: sized along the cone's face (`RISE`), the U clamp's bar as thick as its legs (it had been 58 mm on 54 mm legs, the clamp 14% taller along the face) and the box clamp's outline drawn in face units, so its round corners stay round.
- Radome lines: the game drops decal pixels under half alpha (`Pixel.hlsl`); the classic seam's alpha mask has 12 mip levels and at 16 mm its band fades under half from the sixth, while Atlas3's and Atlas4's masks stop at the fifth. Of a sheet of the classic seam at 37 mm and the thin line in Darker and Chrome (render `h89_radome_lines.png`), the owner picked Chrome: `ANUBIS_RADOME_LINE` defaults to `chrome` (`Atlas4_Chrome`); the radome's bolts stay on `Decals`.
- Renders `h89_footprint_E_vs_F.png`, `h89_details_F.png`. Look test F (`GVK_ApolloLookTestF`) is in `Mods\GVK_ApolloTest`.

**Checks** on h89 (the default build): triangles base 8,716, azimuth 26,767, elevation 15,667; shading, scene PASS; winding 0; `check_buried.py` 0; sweep clear from -20 to +45; decal fit ConeClamps 247/0, Pit 91/0, Radome 549/0, Rotor 209/0, plate 895/255 generic (its own fit 892/0); grooves 0 faces (no classic seam left); mitres 1,462/9/4 (the two beyond h88 are 3 mm turns where the radome's lines cross, clean X crossings in a render); overlaps 71; `zfight_scan.py` 0 same, 0 flush, 9 back, packed 15; line area under decals 0.86 mm²; `keen_check` 39 PASS, 8 WARN, 4 INFO. Export: decals 429 snapped, 0 design faults, 0 missing faces (the old F's "4 design faults" came from the skill's second snap pass recounting snapped geometry). `setk lint` on the mod: PASS (2 definition files, 7 models).

## 2026-12-17: The radome's classic seam back, the gear gap, a wider cone foot (h90)

The owner, of look test F: "F looks great, but I don't like the color of the chrome seams on the radome, lets put that back to the classic seam" (of 16 mm or Keen's 37 mm: "Classic, 16 mm (as before)"), then "I want the outer radius of the bottom of the cone pedestal to reach out a littler further (maintain proportions still). also the azimuth gear underneath has a visible air gap above it and the underside of the conde pedestal".

- `ANUBIS_RADOME_LINE` defaults to `classic` again: the 16 mm classic seam on `Decals`, which fades a few metres off in game.
- The toothed ring stood 1 cm under the cone's foot band (`FOOT_RING_GAP`, a clearance the turning part does not need). `FOOT_RING_SINK` puts its top 1 cm up inside the band, past its 8 mm bevel; its teeth keep their height and count (`FOOT_TEETH_CLEAR`). Render `h90_gear_gap.png`.
- `common.CONE_FOOT_OUT` (env `ANUBIS_CONE_FOOT`) adds to the foot's radius; of +6, +12 and +18 cm (render `h90_cone_foot.png`), the owner picked +6. The foot is 4.10 m across (4.26 m over its band), the toothed ring 4.14 m, the side 38 degrees from upright; the gun clears from -20 to +45 at each width.
- On the steeper cone the foot clamps' sharp outlines (their feet sunk into the ring, bevelled 3.5 mm inside its face) came within the trim's 1 mm of the hazard stripe, and `trim_covered_decals` cut its top edge into slivers and deleted pieces of it at each foot clamp (Atlas2 180 to 661 triangles). Each foot clamp piece and cutter now has a floor at the ring's top (`Prism.floor`): nothing on the ring's face lies under a clamp. The stripe is back to its 90 faces; F builds as before.
- Look test G (`GVK_ApolloLookTestG`) in `Mods\GVK_ApolloTest`; hero `h90_hero_G.png`.

**Checks** on h90 (the default build): triangles base 8,716, azimuth 26,755, elevation 15,667; shading, scene PASS; winding 0; `check_buried.py` 0; sweep clear from -20 to +45; decal fit ConeClamps 248/0, Pit 91/0, Radome 542/0, Rotor 209/0, plate 895/255 generic (its own fit 892/0); grooves 231 faces, 0 reversed; mitres 1,480/7/2; overlaps 76 (the five beyond h89 are the clamps' recesses over their lines, which are cut away under them); `zfight_scan.py` 0 same, 0 flush, 9 back; line area under decals 0.67 mm²; `keen_check` 39 PASS, 8 WARN, 4 INFO. Export: decals 421 snapped, 0 design faults, 0 missing faces. `setk lint` on the mod: PASS (2 definition files, 8 models).

# 2026-12-18: Hidden caps, the base views refitted, the doc's sizes (h91)

The owner, before the lock ("What else can you fix before locking the model?"), picked all three of a sweep's findings: trim the faces that lie flat against another part, refit the base-only review views to the wider footplate, and put the built model's numbers in the design doc in place of the sizes from before h89.

- `cull.drop_caps` deletes, after the buried-face cull, three flat ends that another part covers whole at every turn (`build_all.covered_caps`): the toothed ring's foot on the sunk floor and its top inside the cone's foot band, and the cone's top under the turning plate; 196 and 79 triangles. The cull keeps them, as each closes its own solid and its rim lies on the other's edge (or the other is on another part). Of the scan's other back-to-back pairs, the conveyor port's sides lie wholly on its pocket's walls but are a highlight mesh, which the cull never cuts; two faces on the prongs' hull lie on each other with open air in front, a thin wall seen from both sides; the rest only partly overlap. Renders into the pit, from low at the rear and along the gap under the band show nothing open.
- `tools/render_views.py --base` fits its top, side and front views to the base's bounds with 25 cm round them (they were framed for the old footplate and cropped both ends) and moves its close-ups out with the footprint (`common.FOOTPRINT`).
- design.md: the prow's top 1.67 m wide (1.32), the tail's 2.51 to 2.64 m (1.89 to 2.13) at 17 degrees (21), the rear deck's slope 7.6 degrees (9.3), the strip lines 0.66 m from the centre line and 0.35 m ahead of the neck's seam, the underside's ribs at y 0.18 and 4.82 and its jack points 1.32 m out; the "scale them by 1.2" note is gone.

**Checks** on h91 (the default build): triangles base 8,520, azimuth 26,676, elevation 15,667; shading, scene PASS; winding 0 (3 closed parts checked); `check_buried.py` 0; sweep clear from -20 to +45; decal fit ConeClamps 248/0, Pit 91/0, Radome 542/0, Rotor 209/0, plate 895/255 generic (its own fit 892/0); grooves 231 faces, 0 reversed; mitres 1,480/7/2; overlaps 76; `zfight_scan.py` 0 same, 0 flush, 5 back (9 in h90); line area under decals 0.67 mm²; `keen_check` 39 PASS, 8 WARN, 4 INFO.

# 2026-12-18: The radome's lines in paint and mitred, seams run on to their ends (h92)

The owner, of look test H in game: "this seam at the top behind the radome mount stops too early on the left", "this seam stops before the corner so it looks bad (front and back on the sides of the shrouds" and "The radome has seams that are not properly mitered, and they disappear like they sink inside the model when I move away. Is there a lighter seam we could use that is the same thickness on the radome?". Of a sheet of the radome in Keen's thin line in paint, chrome and Darker, the owner picked paint.

- `decals.RADOME_LINE` defaults to `paint`: the radome's lines (`LIGHT_BANDS`) are Keen's thin panel line (Atlas4 #3) on `Atlas4_Colorable`, 16 mm, and take the block's paint. Atlas4's mask stops at mip 4, so the line holds at any distance; the classic seam (#58 on `Decals_Atlas_A_01`, all 12 mips) fades under the game's half-alpha clip, and no fixed light grey line of 16 mm holds. `ANUBIS_RADOME_LINE` still takes classic, wide, darker and chrome. No classic seam faces are left on the model.
- `build_azimuth.over_edge` closes each belt's far ends in points, a knee over the facet's edge; the front and rear belts ended square under the cross lines. `joins.line_ranks` counts a face a stem of a point only when its line runs within 37 degrees of the point's (`runs_on`, `STEM_ALIGN`): a belt's strips touching a point's corner tied with its stem and the larger face won, leaving a slit at the 45 and 135 degree crossings. All 12 junctions mitre in render.
- The drum's top seam behind the radome mount runs on 11.5 mm on both sides, to where the prongs' hull lies straight under it (`build_azimuth._gap_to`).
- `shroud.fold_line` lays its pieces with points at both ends and `wrap_end` carries the line round the vent face's round to the shroud's corner, front and rear. `shroud.level` keeps the wrapped half at deck height: `Round.wrap` keeps the coordinate along the round's axis, and on the leaning round a level line sank up to 2.4 mm under the deck (6 design faults in the first export).
- `drape.lines_under` projects a fold onto the decal's plane along the fold's mitred normal. Along the decal's normal it cut 0.36 mm strips beside the mitred fold points, which stood as double-sided slivers at the rounds (the export stopped, 4 left after the lift pass).
- `joins.cut_under` drops cut pieces under 0.01 mm² (`NEEDLE`): merging a cut's corners left a triangle of no area on the gun-left prow fold line's edge, facing into the shroud.
- Look test I (`GVK_ApolloLookTestI`) exported to `Mods\GVK_ApolloTest`. Renders `h92_fixes.png`, `h92_radome_junctions.png`, `h92_radome_I.png`; the pick sheets `h92_radome_lines.png` and `h92_radome_lines_close.png`.

**Checks** on h92 (the default build): triangles base 8,546, azimuth 26,627, elevation 15,644; shading, scene PASS; winding 0 (3 closed parts checked); `check_buried.py` 0; 0 faces facing inward; sweep clear from -20 to +45; decal fit ConeClamps 241/0, Pit 91/0, Radome 530/0, Rotor 209/0, plate 910/260 generic (its own fit 907/0); grooves 0 faces; mitres 1,502/4/0 (the 4 on the gun's box panel lines at 9 to 11 degree turns); overlaps 74; `zfight_scan.py` 0 same, 0 flush, 5 back; line area under decals 0.80 mm²; `keen_check` 39 PASS, 8 WARN, 4 INFO. Export: decals 418 snapped, 0 design faults, 0 missing faces. `setk lint` on the mod: PASS (2 definition files, 10 models).

# 2026-12-18: A second bottom conveyor port under the centre cell (h93)

The owner: "I want to add a 2nd conveyor hub on the bottom of the turret, this one will in front of the current one, on the centermost cell of the gun. This will allow the gun to be backwards compatible with old Apollo install swaps". The Aryx turret (`LG_ARYXRailgunTurret_Base.mwm`, also 3 x 2 x 5 cells) has its one port's `detector_conveyor_2` at `(0, 0, -2.41)`: the bottom face's centre cell, 2.50 m ahead of the new turret's port under the axis. The port fits in the plate there (0.23 m tall in a plate 0.36 to 0.48 m thick); the underside's front rib, the nose panel's rear and the keel's front lay over the spot. Of a mock-up of two layouts the owner picked "Keel runs on".

- `import_gun._second_port` copies the port and its detector 2.50 m ahead (`common.PORT_YS`, `common.PORTS`) as `ConveyorPort_Bottom_section_2` and `detector_conveyor_2`, the detector's `highlight` key and SEUT list naming its own frame; `build_plate.build_port_pocket` pockets both.
- `underside.under_panels`: the keel runs on from the rear rib to a third rib at y -1.05, its back edge 0.95 m ahead of the forward port's centre, as far as the keel's sides are out from it; a dark cheek each side of the keel between that rib and the front one. The nose panel ends at the third rib and keeps its arrow, code and #36 pair on its rear seam; the front rib, its jack points, the wings and the tail stay. Each port has its dark plate and line (`_port_plates`); 10 more corner bolts on the cheeks.
- Look test J (`GVK_ApolloLookTestJ`) exported to `Mods\GVK_ApolloTest`. The look test drops the detectors, so its ports are only a picture. Renders `h93_bottom_J.png`, `h93_port2_close.png`; the pick sheet `h93_second_port_options.png`.

**Checks** on h93 (the default build): triangles base 9,560 (the second port's frame 750 faces), azimuth 26,627, elevation 15,644; shading, scene PASS; winding 0 (3 closed parts checked); `check_buried.py` 0; 0 faces facing inward; sweep clear from -20 to +45; decal fit ConeClamps 241/0, Pit 91/0, Radome 530/0, Rotor 209/0, plate 960/260 generic (its own fit 957/0); grooves 0 faces; mitres 1,546/4/0; overlaps 74; `zfight_scan.py` 0 same, 0 flush, 7 back (the two new: the second port's sides on its pocket's walls, as the first's); line area under decals 0.80 mm²; `keen_check` 39 PASS, 8 WARN, 4 INFO. Both detectors on the base, 1.39 x 1.39 x 0.29 m, 0.115 m inside the bottom face, each linked to its own frame. Export: decals 418 snapped, 0 design faults, 0 missing faces. `setk lint` on the mod: PASS (2 definition files, 11 models).

# 2026-12-18: Stage 2 decisions settled, the turning plate's flagged faces, the Artemis issue (h93)

The owner asked what was left before the freeze, then picked: check the 4 faces every look test flags on the turning plate, go through the six stage 2 decisions, and file a hub issue for bringing the Anubis's gun back to the Artemis ("I want to update the Artemis gun to use the latest from this model"; after the freeze, once, from the finished gun).

- The 4 faces are no fault: line pieces at the rear of the turning plate (x +-0.59, y 4.36 to 4.40) that the export's snap moves onto the game's grid. As the game stores them they stand 1.02 to 1.06 mm off their surface; only Blender's unrounded copy has them 0.06 to 0.09 mm off. In the real block the turning plate is a subpart with its own origin and a finer grid.
- Decisions (stage1-report.md): elevation -15 to +45; the radome shell fixed white; the drum's inner walls kept (the owner: "it isn't rusty, it is heat tempering or bluing"); mount points on the whole plate; new subtypes with the old one a hidden legacy block in this pack and only the new ones in the public mod; an inventory detector on the prow's ACCESS 01 hatch.
- Hub GVK-Settings#883: the Artemis takes the Anubis's gun after the Anubis's freeze; GVK-Weapons-Pack#65 (the Artemis model) is still open.
- Look test J in game, the owner: "J looks fabulous" (I's fixes and the second port).

# 2026-12-18: Seam view distance audit (h94)

The owner updated se-dev-blender with an in-game width test (`references/decals.md`, "Thin pieces fade with distance": Keen's classic seam holds about 1 m per mm of width, Atlas4 #3 50 to 85 m across 8 to 37 mm) and asked to check every seam against it, the radome's in Atlas4.

- Every line on h93 is Atlas4 #3, its V inside the piece's box (0.4834 to 0.5166): `Atlas4_Colorable` on the plate (658 faces), cone clamps (192), radome (419), rotor (56) and the gun's drum seams (648); `Atlas4_Darker` on the plate (138), pit (56), radome (48) and the gun's box lines (1,061); `Atlas4_Chrome` on the barrel's box lines (165). Widths 13 to 22 mm: each holds past 60 m.
- Full-mip atlases carry no line: `Atlas2` (109 faces) stencil codes, serials and signs; `Decals` (137) the warning bands, lug bolts and port bolts; `TextAtlasDark` (33) lettering.
- Nothing to change; no rebuild.

# 2026-12-18: The radome hatch's pulls paintable (h94)

The owner: "if we are going to use paintable seams on the radome, then the #36 decals should also be the paintable versions". The radome hatch's two #36 pulls, on the seams either side of it, move from `Atlas3_Chrome` to `Atlas3_Colorable` (`build_azimuth.hatch`, `LINE_RECESS`); the two ports stay steel, the bolts light bare metal. Renders `h94_radome_pulls_before.png`, `h94_radome_pulls_after.png` (yellow paint).

**Checks** on h94: triangles 9,560 / 26,627 / 15,644; every check as h93 (shading, scene PASS; winding 0; buried 0; facing 0; sweep clear; fit as h93; grooves 0; mitres 1,546/4/0; overlaps 74; zscan 0/0/7; shown overlap 0.80 mm²; keen 39/8/4).

# 2026-12-18: The top sensor pod (h95)

The owner, of look test J in game: "I want to give a little more attention to the twin sensor pod on the top of the gun. I want it's bracket evenly distributed ... I want the round sensor to have a glass front face, and the boxed one should have a slightly larger emissive, and I want that emissive to use the regular keen block status ... and not the other emissive that will have the blue glow on charge up from weaponcore animations."

- `builders/sensor_pod.py`, run after `move_sensor`: the bracket's base plate, bridge and bolts slide 45 mm toward the box pod (`BRACKET_SHIFT`). Centred on the pods' outer edges first (9 mm: the base 9 and 11 mm past their collars), the owner: "Er no you didn't move it over far enough"; of a sheet of 9, 21, 33 and 45 mm (`h95_bracket_shift_options_b.png`) the owner picked 45. The round pod's riser hangs 27 mm past the bridge's end.
- The round pod's lens: its bezel's front face inset 5 mm, the edge set 1.5 mm back, then three inset rings rising 3.0, 1.2 and 0.4 mm (crown 3.1 mm proud of the rim), on `CameraLens` with the lens on the texture's glossy middle (UV span 0.5). A first build sunk flat 3 mm behind an 8 mm rim read as an open tube; a texture span of 0.7 showed the texture's rough ring round the lens's edge.
- The box pod's light grows from 100 x 12 mm to 130 x 16 mm about its middle; it was already `Emissive` (the status material, set on subparts too), while the WeaponCore animations drive `Emissive3`.
- Renders (red paint, under a sky so the lens has something to reflect): `h95_pod_front_before.png`, `h95_pod_front_after.png`, `h95_pod_angle_before.png`, `h95_pod_angle_after.png` (the bracket at 9 mm), `h95_pod_front_final.png`, `h95_pod_angle_final.png` (at 45 mm).

**Checks** on h95: triangles base 9,560, azimuth 26,827 (+192: the lens's rings and rim wall; +8: the round pod's riser's end, no longer buried in the bridge), elevation 15,644; every other check as h93 (shading, scene PASS; winding 0; buried 0; facing 0; sweep clear; fit as h93; grooves 0; mitres 1,546/4/0; overlaps 74; zscan 0/0/7; shown overlap 0.80 mm²; keen 39/8/4).

# 2026-12-19: Look test K (h95)

The owner picked look test K before the freeze, then the Artemis work (hub #883, which also takes this pod, twice the Artemis's own size).

- Look test K (`GVK_ApolloLookTestK`) exported to `Mods\GVK_ApolloTest` from the h95 build: J with the reworked top sensor pod and h94's paintable radome pulls. A look test block has no status, so the light shows no status colour.

**Checks:** export 0 missing faces, names OK; `setk lint` on the mod: PASS (2 definition files, 12 models).

# 2026-12-19: The dark pads without their half lines, their #36s whole (h96)

The owner: "I believe we have half hidden seams around the verydark trapezoid plates on the footer, I think those are worth omitting. Also the #36 decal on those same plates should be adjusted so they are uncut". Shown the six panels done, they kept it and had the prow's two brackets done the same way.

- The line round each of the six dark skirt panels and each prow bracket is gone (`build_plate.panel_decals`, `bracket_decals`; `panel_line` removed). Each pad's wall stood on its line's centre, so only the outer half could show; in Blender the pad's rounded foot hid even that. 138 line pieces came off the six panels.
- Their #36s are the whole piece (`decals.WHOLE_RECESS`, wall all round). The panels' are 0.59 m long as before, so 73 mm deep instead of 55, centred up the pad's band (`pad_foot_recess`). The brackets' are 0.38 m long, 18 mm clear of the rounded edge under the long side (`WHOLE_AIR`), so they still hang from it.
- Bolts and vents stay where they were.
- Renders: `h96_pads_before_after.png`, `h96_pads_before_after_b.png` (cropped), `h96_prow_bracket.png`, `h96_bracket_before_after.png`.

**Checks** on h96: triangles base 9,214 (-346: the lines round the six panels and the two brackets), azimuth 26,827, elevation 15,644; plate decal fit 785/106 generic (its own fit 782/0); every other check as h95 (shading, scene PASS; winding 0; buried 0; facing 0; sweep clear; fit ConeClamps 241/0, Pit 91/0, Radome 530/0, Rotor 209/0; grooves 0; mitres 1,546/4/0; overlaps 74; zscan 0/0/7 on 24,849 faces; shown overlap 0.80 mm²; keen 39/8/4).

- Look test L (`GVK_ApolloLookTestL`) exported to `Mods\GVK_ApolloTest` from the h96 build: K with the dark pads' half lines gone and their #36s whole. Export 0 missing faces, names OK; `setk lint` on the mod: PASS (2 definition files, 13 models).

# 2026-12-19: The brackets' #36s back up under the long side (h97)

The owner: "You moved the decals too low in H96". h96 set each prow bracket's two whole #36s 34 mm under its long side (the 16 mm rounded edge and 18 mm clear). They now start 19 mm under it (`PAD_EDGE_GAP`), just past the rounded edge, where the cut ones began: as high as a whole piece goes and still lies on the flat face. `WHOLE_AIR` removed. The six pads' centred #36s stay as h96.

- Render: `h97_bracket_recess_height.png` (h95, h96, h97).

**Checks** on h97: every check as h96 (triangles 9,214 / 26,827 / 15,644; shading, scene PASS; winding 0; buried 0; facing 0; sweep clear; fit ConeClamps 241/0, Pit 91/0, Radome 530/0, Rotor 209/0, plate 785/106 generic, its own 782/0; grooves 0; mitres 1,546/4/0; overlaps 74; zscan 0/0/7 on 24,849 faces; shown overlap 0.80 mm²; keen 39/8/4). Look test M (`GVK_ApolloLookTestM`) exported to `Mods\GVK_ApolloTest` from this build: export 0 missing faces, names OK; `setk lint` on the mod: PASS (2 definition files, 14 models).

- Look test M in game, the owner: "looks great". The test mod now holds only M: the 13 older look test blocks (`GVK_ApolloLookTest`, A to L) were removed with their models and icons (57 MB to 4.1 MB); `setk lint` on the mod: PASS (1 model).
- Under Keen's Neon Colorable Surface skin the hatch hinges (#27) and the paintable #36s vanish: that skin's `Atlas3_Neon` textures are blank there. Fixes weighed: a renamed material (loses the other skins' finishes), a load script, or a mod copy of the skin with a remade atlas. The owner: "lets just drop the issue". Render: `neon_skin_hatch_preview.png`.

# 2026-12-19: A working test turret (h97)

The owner, before the freeze: "what if we run into issues with the emissives or dummy positions?", then "build the test block first". `tools/function_test.py` splits a build into the three scenes of a vanilla `LargeMissileTurret`, as the Aryx turret (`ARYXRailgunTurret`) is built: `GVK_ApolloTestTurret` (the fixed base, 12 meshes), `GVK_ApolloTestTurret_Azimuth` (`MissileTurretBase1`, 54) and `GVK_ApolloTestTurret_Elevation` (`MissileTurretBarrels`, 15). Each part's pivot goes to its scene's origin, turned 180 degrees about Z, and the azimuth empty turns 180 degrees back (se-dev-blender, splitting a turret into subpart scenes). Dummies: `muzzle_projectile_1` (also WeaponCore's scope) at the barrel's tip, 8.45 m ahead of the trunnion axis; `camera` 0.35 m ahead of the drum and 0.12 m over the gun's top; `detector_inventory_1` (0.92 x 0.68 m) over the prow's ACCESS 01 hatch, no outline yet. The conveyor and terminal detectors and the look test's two collision boxes stay on the base.

- Assembly check: the three scenes put back together match the build to 0.002 mm on all 81 meshes.
- Export (the look tests' exporter, subparts first): every decal snapped, 0 design faults, 0 degenerate faces after the lift, 0 missing faces, names OK. Read back from the `.mwm` files: the muzzle and camera face forward on the pitching part, `subpart_MissileTurretBarrels` 1.22 m over the turning part's origin, `subpart_MissileTurretBase1` on the axis 0.79 m under the block's centre.
- Test mod `Mods\GVK_ApolloTest`: the block `GVK_ApolloTestTurret` (LargeMissileTurret, 3x2x5, whole-plate bottom mount, M's icon) beside M, and `Data/Scripts/CoreParts` with a copy of the Aryx turret's WeaponCore definition (rates, -15 to +45, Small Railgun Ammo, sounds; `PartName` "Anubis Test Turret") and the Artemis's charge glow (`ArtemisRailgunAnims`) on the pitching part's `Emissive3`. `setk lint`: PASS (3 definition files, 4 models); `setk check`: scripts PASS; `audit_coreparts.py`: 0 errors, 0 warnings.
- In game, the owner (2026-12-19): "everything works" (placement facing, turning and pitch, ports and use points, firing from the tip with the charge glow, camera, collision). Its `.blend`: `C:\Users\blayl\source\reference\GVK_Weapons\anubis-turret\look-test\GVK_ApolloTestTurret_h97.blend`.
- Except the sensor's status light, the owner: "its always white". The test block's SBC had no `EmissiveColorPreset`, so the game never sets the status colours (`MyCubeBlock.cs:810`, `UsesEmissivePreset`) and `Emissive` stays at its unset white; the Aryx turret's SBC has none either. Added `<EmissiveColorPreset>Default</EmissiveColorPreset>` (the game sets it on every subpart, `MyEntity.SetEmissivePartsForSubparts`). `setk lint`: PASS.

# 2026-12-19: Frozen at h97

The owner: "status light works now, go freeze it". The h97 build is saved as `C:\Users\blayl\source\reference\GVK_Weapons\anubis-turret\AnubisTurret_before_freeze.blend` (Blender's save remaps the material library path to the new folder; it reopens with both libraries found, 0 missing materials, 104 objects). From now on that `.blend` is the model's source, edited by hand; the builders in `Source/AnubisTurret/builders/` are retired and kept for the record (a run rebuilds h97). Stage 2 makes the subpart scenes from it with `tools/function_test.py`, given the block's SubtypeId. `AnubisTurret.blend` beside it is an older build (2026-12-15).

# 2026-12-19: The Artemis takes the Anubis's gun (hub GVK-Settings#883)

The owner: "bring just about everything over from the apollo's main gun from above the cone pedestal including the top body vents and textures, literally everything except for the radome and its arm and fixings", the pod where the Anubis has it ("keep it in the anubis spot"). The retired builders get one switch for it, `ANUBIS_ARTEMIS_GUN=1` (`common.ARTEMIS_GUN`): no radome, so no line is cut under its mount, and no buried-face cull or cap drop; a run without it still rebuilds h97. `tools/artemis_from_anubis.py` keeps that build's gun (the turning and pitching parts less the cone, the turning plate and their decals, plus the drum's closed channel floor), lowers it by `Z_BORE`, joins each decal part's two halves, and puts it on the Artemis's own bottom bracket, keypad, ammo hatch, bottom port and dummies; the breech saddle post's bolts go, as on the Anubis, and the whole block is culled as one part (4,345 triangles). Saved as `C:\Users\blayl\source\reference\GVK_Weapons\artemis-railgun\ArtemisRailgun_v2_before_freeze.blend`: 36 meshes, 31,679 triangles.

The first assembly joined no decals: `dst.objects = names` handed the load the same list, which it fills with the loaded objects, so every name lookup missed, and `not mesh.polygons` is never true for a mesh (use `len(...) == 0`). Five Artemis decal objects were left empty beside `.001` copies (scene check W013). The load now gets a copy of the list, and `join()` updates the view layer, selects the parts and checks the joined face count. In game the channel floor stood 0.43 m up in the open channel (the owner: "why is this big plate floating in the middle here?"): `Az_ChannelFloor`, built in the Anubis's coordinates, is the one gun part whose drop sat in its object transform, and an appended object's `matrix_world` reads identity until evaluated, so the assembly reset it to its Anubis height. The assembly now reads `matrix_basis` (the gun build leaves no parents), and the floor lies on the Artemis's base. After the cull the pedestal trim's 8 bottom faces, 1 mm inside the base's bottom (a flush pair since the first Artemis), are dropped; the cull runs first, as it needs the trim closed.

`check_buried.py`, `zfight_scan.py` and `check_winding.py` read the scene's `subtypeId` instead of the Anubis's name (`check_winding.py -- --all` checks every Main mesh but the decals, as the Artemis's names carry no prefix). On v2: shading and scene checks pass, buried 0, z-fight 0 same and 0 flush (packed: 5 decal pairs on the barrel tip and rear cap, in the first Artemis too, cleared by the export's snap), 44 closed parts with 0 inside out, overlaps 0, `seam_joints` 0 broken and 6 sharp 53-degree turns on the receiver's front outline, the same six as the frozen Anubis. Finalize, export and the test block `GVK_ArtemisTestRailgun` are logged on the Artemis branch (`docs/design/artemis-railgun/build-log.md`, fe0480a).
