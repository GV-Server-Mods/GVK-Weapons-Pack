# Particle atlas

`Content/Textures/Particles/Atlas_D_Greyscaled_01.dds`: the greyscale cell sheet that the mod's GPU particles draw from (hub GVK-Settings#894). One 8192 × 8192 BC7 file, 14 mips, 89,478,660 bytes.

## It can't be made smaller

GitHub warns about the file (over 50 MB), and the owner asked whether half of it could go (2026-12-21). It can't, and it can't grow either.

- Every texture a GPU particle uses goes into one shared texture array. The array takes its width, height, mip count and format from its first file, and a texture that doesn't match is replaced by a placeholder (the game logs "can't fit to file array"). Read in the game's `MyGPUEmitters.CheckConsistency` and `MyFileArrayTexture.AddSlice`.
- The game's own atlases (`Atlas_D_01_ca.dds` and the E, F and G sheets) are all 8192 × 8192 with 14 mips, and `MD_HeavyMissileSmoke` uses `Atlas_D_01` too. So this file must match them: repacking cells, dropping the top mip or using smaller cells would break the array, and the file's size doesn't depend on what is drawn in it.
- Only 140 of the 256 cells are used by a particle, so even a free-size texture would barely get under 50 MB.
- Decision (2026-12-21): keep the file in git and accept the warning. Git history keeps every older 89 MB version of it.

## How particles pick a cell

`TransparentMaterials.sbc` defines `Atlas_D_Greyscaled_01` as the whole texture (`UseAtlas` false); its `UVOffset` and `UVSize` aren't used. Each particle generation sets `Array size` (columns × rows), `Array offset` (first cell) and `Array modulo` (how many frames play; 0 or 1 = one still frame). Cells count along rows. With 16 × 16 the cells are 512 px and cell `n` is row `n / 16`, column `n % 16`. The lens flares use a 4 × 8 grid, so their cell is 2048 × 1024 px: index 28 is cells 224–227 and 240–243 of the 16 × 16 grid.

## Cell map

A blank cell (fully transparent) is free: new art can go there without stepping on a particle. Check `python tools/atlas_cells.py used` before drawing into one.

```
        0 1 2 3 4 5 6 7 8 9 A B C D E F
  0-15  A A A A A A A A A A A A A A A A
 16-31  A A A A A A A A A A A A A A A A
 32-47  B B B B B B B B B B B B B B B B
 48-63  B B B B B B B B B B B B B B B B
 64-79  P P P P P P P P P P P P P P P P
 80-95  P P P P P P P P P P P P P P P P
 96-111 P P P P P P P P P P P P P P P P
112-127 P P P P P P P P P P P P P P P P
128-143 . . . . . . . . . . . . . . . .
144-159 S S S S S S S S S S S S S S S S
160-175 S S S S S S S S S S S S S S S S
176-191 S S S S S S S S S S S S S S S S
192-207 S S S S S S S S S S S S S S S S
208-223 D D D D . . . . . . . . . . . .
224-239 L L L L . . . . . . . . . . . .
240-255 L L L L . . . . . . . . . . . .
```

| Mark | Cells | Used by |
| --- | --- | --- |
| A | 0–31 | `MD_Muzzle_Flash_Vulcan`, `MD_PlasmaExplosion` Bloom, `RailgunHitBlue`; cell 5 also the plasma and torpedo sparks |
| B | 32–63 | `MD_155HE_Hit`, `MD_PlasmaExplosion` GreenExplosion, `MD_TorpedoSlowBlast` BlueExplosion, `RailgunHitRed`; cell 33 also the laser hit sparks and melting (`Lasers_Laser_BlueHit`, `Lasers_Laser_RedHit`) |
| P | 64–127 | the billow block: Tuukka smoke puff sets B (64–95) and A (96–127), used by no particle; the owner keeps them (`../TuukkaPlume/tools/make_smoke_frames.py`) |
| S | 144–207 | Tuukka trail streak smoke sets A (144–175) and B (176–207), `MD_HeavyMissileSmoke` (`../TuukkaPlume/tools/make_smoke_frames.py`) |
| D | 208–211 | flame discs of the Griffin, Hydra, Harpoon and Tuukka (`../GriffinPlume/tools/make_plume_disc.py`) |
| L | 224–227, 240–243 | lens flares of `MD_InstallationExplosion` and `MD_TorpedoSlowBlast` (one 4 × 8 grid cell, index 28) |
| . | 128–143, 212–223, 228–239, 244–255 (52 cells) | blank, free |

## What changed on 2026-12-21 (hub #894)

- **Lens flare restored.** PR #84 (hub #893) drew the billow sets at cells 64–127, which covered the lens flares' ring art at 68–71 and 84–87, so both explosions showed smoke puffs where their lens flare belongs. The ring art came back from the file as it was before PR #84 (commit `069832b`), and it now sits at 224–227 and 240–243 (`Array offset` 9 became 28 in both particles), so the billow block stays in one piece at 64–127 and the generators are unchanged.
- **Unused cells blanked.** The 52 cells that no particle uses and that aren't part of the billow block (128–143, 212–223, 228–239, 244–255) now hold nothing, so an empty cell means free. The old art in them was leftover from the first sheet.
- **Torpedo sparks use the game's spark sprite.** The slow blast's second Sparks layer drew a solid white square at cell 137 (a copy of the game's own `Atlas_D_01` cell 137). It now uses `Atlas_E_01` cell 112, the soft white glow Keen uses for most of its streaked sparks, so no cell of this sheet is spent on it and cell 137 is blank. Any particle may name a game atlas as its `Material`: all the game's atlases are in the same texture array at the same size, so nothing is added to ship. `atlas_cells.py` reads only layers whose material is this sheet.
- **Nothing else moved.** The change was made on the BC7 blocks themselves, not by decoding and re-encoding the sheet, so every kept cell is bit for bit what it was. The file as it stood before PR #84 can't be that reference: PR #84 re-encoded the whole sheet, which moved most cells by a few levels.
- **Proof.** `python tools/atlas_cells.py compare NEW.dds BASELINE.dds --keep 64-127 --check 224-227=ORIG.dds:68-71 --check 240-243=ORIG.dds:84-87` decodes with texconv and compared every used cell and the billow block (196 cells) with the file before the change at mips 0–7, the lens cells with the pre-PR-84 file, and that all 52 blanked cells are zero at every mip: 0 differences. Mips 8 and 9 (a cell is 2 px or 1 px) share BC7 blocks with neighbouring cells, so blocks next to a changed cell were re-encoded: at most 15 of 255 off, and only visible when a cell is drawn at a few pixels.

## Tools

- `tools/atlas_cells.py used`: the cells the particle `.sbc` files use, and the unused ones. It stops if a file names the atlas more often than it has generations using it.
- `tools/atlas_cells.py compare`: cell-by-cell compare of two atlases (see its docstring).
- The generators write into a PNG of the atlas, so the sheet is decoded and re-encoded each time they run (`texconv`, see `../GriffinPlume/design.md`). That shifts every cell slightly, so after a generator run compare the result with the old file.
