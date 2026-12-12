# Apollo Railgun Turret Build Log

Each round: rebuild with `python Source/ApolloTurret/tools/run_round.py rNN`, renders in `renders/rNN_*` (`_sheet` = top, side and front laid out like the concept sheet; `_persp`; `_radome` = the radome side). Critics are fresh subagents given only the three reference images, the round's renders and the owner's words.

## 2026-12-11: Round 0, first complete build

- Appended the Artemis pre-freeze gun 1:1 and split it: barrel, rails and the whole breech pitch on the Artemis trunnion axles (`Y 2.50`, bore height); the drum halves, booms, bearing housings and top sensor turn. Dropped the Artemis pedestal, the breech saddle post, the keypad and the inventory detector.
- New: base plate (elongated octagon with a forward prow, 45° chamfered edge, dark pads, top seams), octagonal frustum pedestal with panel seams, 120-tooth bull gear, bearing race, turning plate with bolts, conical radome on the gun's right with a stub arm, collar and gusset.
- Footprint 3 × 2 × 5; reasoning in `design.md`.
- Sweep: clear from -20° to +20°; the breech reaches the turning plate at +25° (`design.md`, "Elevation range").
- Renders: `renders/r00_sheet.png`, `r00_persp.png`, `r00_radome.png`.

## 2026-12-11: Round 1 (critic on round 0)

The owner called round 0 "something, but it needs a lot of work". From here Fable owns the model. The concept sheet was measured in pixels first (`design.md`, "Measured targets").

Critic's findings, most important first, and what was done:

1. Radome built backwards (a horn flaring forward). **Rebuilt** as on the old Apollo: a drum at the rear, a cone narrowing forward to a flat grey face half the diameter, with a centre emitter.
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
9. Radome size and station. **Changed** to 1.65 m, face 0.55 m ahead of the drum front (two critics measured the old Apollo's at 1.65 to 1.8 m).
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

Found by the new `tools/check_winding.py` (signed volume of every closed part): the mount arm and base plate came out inside out, because `recalc_face_normals` reads stale normals after `bm.transform`. The recalc is now off for every Apollo mesh; `loft_loops` sets the winding from the shell's signed volume. 212 closed parts, none inside out. Sweep clear from -20 to +20 degrees.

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

The critic measured nine proportions (plate length and width, muzzle overhang, shoulder positions, total height, pedestal height, gear size, prow taper) within 3% of the sheet and the radome's shape and placement matching the old Apollo. It named three real differences and marked the rest as nitpicks.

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

The critic measured plate length, width and thickness, the axis position, bore height, drum base height and pedestal height within 1% of the sheet, every break point of the plate outline within 1%, and the radome's station, offset, face size and height matching the old Apollo. One real difference; the rest marked as nitpicks.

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
- **Pedestal** (`builders/build_base.py`): one eight-sided frustum, foot 3.45 m long by 3.20 m wide, top 2.62 m by 2.60 m, flanks 15.5 degrees at the sides and 21 degrees front and back (the sheet: 16.8 and 22.7). Its only other geometry is four latch wedges. The foot is one setting: `APOLLO_PEDESTAL` (`common.PEDESTAL`), a key of `build_base.PEDESTALS`.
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
