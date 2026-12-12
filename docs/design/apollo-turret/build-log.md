# Apollo Railgun Turret Build Log

Each round: rebuild with `python Source/ApolloTurret/tools/run_round.py rNN`, renders in `renders/rNN_*` (`_sheet` = top, side and front laid out like the concept sheet; `_persp`; `_radome` = the radome side). Critics are fresh subagents given only the three reference images, the round's renders and the owner's words.

## 2026-12-11: Round 0, first complete build

- Appended the Artemis pre-freeze gun 1:1 and split it: barrel, rails and the whole breech pitch on the Artemis trunnion axles (`Y 2.50`, bore height); the drum halves, booms, bearing housings and top sensor turn. Dropped the Artemis pedestal, the breech saddle post, the keypad and the inventory detector.
- New: base plate (elongated octagon with a forward prow, 45° chamfered edge, dark pads, top seams), octagonal frustum pedestal with panel seams, 120-tooth bull gear, bearing race, turning plate with bolts, conical radome on the gun's right with a stub arm, collar and gusset.
- Footprint 3 × 2 × 5; reasoning in `design.md`.
- Sweep: clear from -20° to +20°; the breech reaches the turning plate at +25° (`design.md`, "Elevation range").
- Renders: `renders/r00_sheet.png`, `r00_persp.png`, `r00_radome.png`.
