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
