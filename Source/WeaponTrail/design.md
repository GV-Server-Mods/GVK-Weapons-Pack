# WeaponTrail texture

`Content/Textures/Particles/WeaponTrail.dds`, material `WeaponTrail` in `Content/Data/TransparentMaterials.sbc`: the white trail texture behind every WeaponCore trail in the mod (cannons, MAC, railgun, plasma, rockets, missiles, torpedo, warheads; `Color` tints it). WeaponCore and vanilla SE ship no material by that name, so the mod needs it.

- **Cross-section:** the same along the whole texture. Coverage (alpha) is a cos² bell and light (RGB) a slightly wider cos^1.5 bell, both 1 at the centre and 0 from 75 % of the half-height out, with no slope at the edge and no kink at the centre.
- **Why RGB fades too:** SE adds a billboard's RGB × `Color` as light whatever the alpha (see `../GriffinPlume/design.md`, "How SE blends them"). The old texture faded only alpha, linearly, and kept RGB full white to the edge, so each trail showed a hard, blocky edge in game (owner, 2026-12-20). The trails' centre brightness is unchanged; their edges are now soft, so they read a little thinner.
- **Depends on it:** the Griffin and Harpoon smoke lead-in (`MD_GriffinSmokeLeadIn`) copies this cross-section; regenerate it with `../GriffinPlume/tools/make_plume.py` after changing this texture.
- 64×64 RGBA, BC7 with mipmaps. Generator: `tools/make_trail.py <out_dir>`, then `texconv -f BC7_UNORM` and rename to lowercase `.dds`.