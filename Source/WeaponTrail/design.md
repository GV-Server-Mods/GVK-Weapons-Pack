# WeaponTrail texture

`Content/Textures/Particles/WeaponTrail.dds`, material `WeaponTrail` in `Content/Data/TransparentMaterials.sbc`: the white trail texture behind every WeaponCore trail in the mod (cannons, MAC, railgun, plasma, rockets, missiles, torpedo, warheads; `Color` tints it). WeaponCore and vanilla SE ship no material by that name, so the mod needs it.

- **Cross-section:** the same along the whole texture. Coverage (alpha) is a cos² bell and light (RGB) a slightly wider cos^1.5 bell, both 1 at the centre and 0 from 75 % of the half-height out, with no slope at the edge and no kink at the centre.
- **Why RGB fades too:** SE adds a billboard's RGB × `Color` as light whatever the alpha (see `../GriffinPlume/design.md`, "How SE blends them"). The old texture faded only alpha, linearly, and kept RGB full white to the edge, so each trail showed a hard, blocky edge in game (owner, 2026-12-20). The trails' centre brightness is unchanged; their edges are now soft, so they read a little thinner.
- **Depends on it:** the Griffin and Harpoon smoke lead-in (`MD_GriffinSmokeLeadIn`) copies this cross-section; regenerate it with `../GriffinPlume/tools/make_plume.py` after changing this texture.
- 64×64 RGBA, BC7 with mipmaps. Generator: `tools/make_trail.py <out_dir>`, then `texconv -f BC7_UNORM` and rename to lowercase `.dds`.

## Trails that fade in at the gun

Every round that draws a trail fades it in from nothing where it leaves the gun; before, each trail began as a full-width band cut off square (owner, 2026-12-24, on the bay's drone, then "do them all", hub GVK-Settings#921). Beams keep the plain trail.

- **How:** WeaponCore can't fade a trail in, but a piece of an advanced trail (`AdvancedLines.AdvTrails`) keeps the picture it was made with (`RunAv.cs`: `Materials[lifetime / (delay + 1) % count]`). So the first pieces take the `MD_TrailStart_*` pictures, which are fainter and narrower towards their old end, and the rest take `WeaponTrail`. The list has to outlast the flight, or WeaponCore starts it over in mid-air. `FadeIn` and `SoftTrail` in `CoreParts/_Common_Ammo_Defs.cs` build all this; `tests/GVKWeapons.Tests/SoftTrails.cs` holds each round to it.
- **Pictures** (`tools/make_trail_start.py`, no mipmaps, the same cross-section as `WeaponTrail`):

  | Start | Pictures | For |
  |---|---|---|
  | `SlowStart` | `_0` to `_5`, a sixth of the fade each | Rounds that cover little ground per piece: missiles, plasma, fireworks |
  | `FastStart` | `_Whole`, all of it in one piece | Shells, the Hydra and the Longsword's warheads: one piece is 17 to 40 m long |
  | `RailStart` | `_Half`: nothing in the older half, the whole fade in the newer | Railguns, whose first piece begins behind the gun |

- **Why nine files:** the game drops `UVOffset` and `UVSize` from a materials file (`MyTransparentMaterialDefinition.Init` never copies them, and `MyTransparentMaterial` always starts at 0 and 1), so a material can't show a slice of a shared picture. The bay's drone uses the same files.
- **Front end:** a trail's newest piece also ends square. The 480mm and 155mm shells and the Longsword (missile and warheads) have a tracer or flame to hide it, so up close (under 150 m) their trail is about as thin as that, in between to 400 m, and full width beyond. The others keep their width at every distance.
- **Far away:** WeaponCore never draws a plain trail thinner than about 0.0007 of the distance; an advanced trail has no such floor. So `SoftTrail` adds wider copies from 1,400 times the trail's width out, each for its own distance band.
- **At the hit:** an advanced trail runs on to where the round would have been at the end of that tick, up to 50 m past the hit at railgun speed. Railgun trails start half a tick back (25 m; the Ares 17 m), so they end within 25 m either side of it. The plain trail stopped at the hit.
- **Slower NPC versions:** the NPC 155mm and Osiris split into a fragment two ticks after the shot, which carries on from one tick out. The round's own trail stays blank for those ticks (`MD_TrailStart_Blank`) and the fragment's fades in.
- **What else changed:** an advanced trail narrows as it fades, not just dims, and has no `WidthVariance`, so the 155mm, plasma and warhead trails no longer flicker in width. Colors and fade times are the old ones. The Longsword, 155 HE, Harbinger and fireworks trails used vanilla's `WeaponLaser`; they now match the rest.
- **Griffin, Hydra, Harpoon:** already on advanced trails, they gained only the fade-in (`../GriffinPlume/design.md`).
