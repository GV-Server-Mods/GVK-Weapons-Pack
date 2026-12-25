# Bullet tracer handoff

How to put this repo's tracers, in-flight sparks, hit effects and ricochets on another server's WeaponCore weapons. Written for a Claude agent that has only this file and the repo: https://github.com/GV-Server-Mods/GVK-Weapons-Pack

## Prompt to paste

> Clone https://github.com/GV-Server-Mods/GVK-Weapons-Pack and read `docs/design/tracers/HANDOFF.md` in full. Apply its tracers, in-flight sparks and hit effects to these weapons in my mod: [weapon or ammo names, with the colour you want for each]. My mod is at [path]. Use the prefix [ABC] for every copied id. Copy only the files the document lists, change only the graphics fields of my ammo (never damage, speed or range), and tell me about any file whose origin needs checking. Show me the values you chose for each ammo before you edit.

## Rules for the agent

- Paths are relative to the repo root. `Content/` is the mod's root folder once built: `Content/Data/...` ships as `Data/...`, `Content/Textures/...` as `Textures/...`.
- Take only what the inventory lists. The repo holds other authors' work too (see [Asset origins](#asset-origins)).
- Never copy a whole ammo definition. Its damage, magazine and audio belong to this pack. Copy only the `AmmoGraphics` parts shown here.
- Comments in the copied files mention "owner", "hub" and issue numbers. They are this repo's notes; ignore them.
- WeaponCore references such as `AudioVisual/RunAv.cs:190` are files under `Data/Scripts/CoreSystems/` in https://github.com/Ash-LikeSnow/WeaponCore at commit `6e01748`. References marked "game" are classes in the decompiled game, version 1.211.019.

## What the look is

| Part | What you see | What makes it |
| --- | --- | --- |
| Streak | A glowing line, hottest at the front, that thins and breaks up toward its tail | One WeaponCore tracer line per round |
| Spiral weave | A faint corkscrew that changes every tick | 16 textures with the corkscrew painted in; WeaponCore shows a random one each tick |
| Flicker | Brightness and width jitter | `ColorVariance`, `WidthVariance` |
| In-flight sparks | Sparks shed along the streak | A looping particle on `Particles.Ammo` |
| Hit | Sparks, flash, smoke, debris | A particle on `Particles.Hit` |
| Ricochet | One bright streak that skips on along the surface on a grazing hit | A part named `Ricochet` inside the hit particle |

**Colour rules:** 25 mm red, 30 mm yellow-green, handguns (pistol and rifles) yellow-orange. The textures are near white, so the ammo's `Color` sets the colour.

**Length rule:** one frame of travel is `DesiredSpeed / 60` metres. The finished tracers are 1.5 frames long, so streaks overlap a little at a high rate of fire:

`Length = DesiredSpeed / 60 × 1.5 = DesiredSpeed / 40`

**No wisp trail.** An early version drew a soft trail behind each round. It read as a continuous laser beam and was removed. Leave `Lines.Trail` off.

## Inventory

### Textures

`Content/Textures/Particles/GVK_Tracer_0.dds` to `Content/Textures/Particles/GVK_Tracer_15.dds`: 16 files, 512×128, BC7, 1.4 MB in all. Every tracer shares them. They are drawn by `Source/Tracers/tools/make_tracers.py`.

The particles need no texture files. They use two vanilla materials, `Atlas_E_01` and `Atlas_D_01`, which every game install has.

### Materials

`Content/Data/TransparentMaterials.sbc`: the 16 entries with SubtypeId `GVK_Tracer_0` to `GVK_Tracer_15`, at the end of the file. Copy only those; the rest of the file belongs to other weapons.

### Particles

| Effect | File | Used by | Draw distance |
| --- | --- | --- | --- |
| `MD_TracerSparks25` | `Content/Data/Particles/MD_TracerSparks25.sbc` | 25 mm, in flight | 500 m |
| `MD_TracerSparks30` | `Content/Data/Particles/MD_TracerSparks30.sbc` | 30 mm, in flight | 800 m |
| `MD_TracerSparksPistol` | `Content/Data/Particles/MD_TracerSparksPistol.sbc` | pistol, in flight | 200 m |
| `MD_TracerSparksRifle556` | `Content/Data/Particles/MD_TracerSparksRifle556.sbc` | 5.56 rifle and interior turret, in flight | 200 m |
| `MD_TracerSparksRifle762` | `Content/Data/Particles/MD_TracerSparksRifle762.sbc` | 7.62 rifle, in flight | 200 m |
| `MD_25_Hit` | `Content/Data/Particles/MD_25_Hit.sbc` | 25 mm hits | 3,000 m |
| `MD_30_Hit` | `Content/Data/Particles/MD_30_Hit.sbc` | 30 mm hits | 3,000 m |
| `MD_Pistol_Hit` | `Content/Data/Particles/MD_Pistol_Hit.sbc` | pistol hits | 2,000 m |
| `MD_556_Hit` | `Content/Data/Particles/MD_556_Hit.sbc` | 5.56 hits | 2,000 m |
| `MD_762_Hit` | `Content/Data/Particles/MD_762_Hit.sbc` | 7.62 hits | 2,000 m |

### Ammo definitions to read

| Round | Definition | File |
| --- | --- | --- |
| 25 mm gatling | `NATO_25x184mm` | `CoreParts/Ballistics_Gatling_Ammos.cs` |
| 30 mm autocannon | `AutocannonClip` | `CoreParts/Ballistics_Chaingun_Ammos.cs` |
| Pistol | `ElitePistol_Ammo` | `CoreParts/Handhelds_Pistols_Ammos.cs` |
| 7.62 rifle | `UltimateAutomaticRifleGun_Ammo` | `CoreParts/Handhelds_Rifles_Ammos.cs` |
| 5.56 rifle and interior turret | `Ballistics_Interior` | `CoreParts/Ballistics_Interior_Ammos.cs` |

### Tools and design notes

- `Source/Tracers/tools/make_tracers.py`: draws the 16 textures as PNG.
- `Source/Tracers/tools/build_handheld_hits.py`: builds the three handgun hit effects from `MD_25_Hit`.
- `Source/Tracers/design.md`: the design record, with what was tried and dropped.

### What depends on what

- Ammo `Tracer.Textures` → material SubtypeIds `GVK_Tracer_0..15`.
- Each material's `<Texture>` → `Textures\Particles\GVK_Tracer_N.dds`.
- Ammo `Particles.Ammo.Name` and `Particles.Hit.Name` → the particle's `Subtype`. WeaponCore finds particles by this name, not by `ParticleId`.
- `Hit.Extras.MaxDistance` in the ammo and `<DistanceMax>` in the hit particle should match; the smaller one wins past 600 m.

Miss a link and that part is wrong or missing in game.

## Step 1: copy and rename

If this pack and your mod both load with the same ids, the one loaded last replaces the other: materials and particles are both stored by name (game: `MyTransparentMaterials.AddMaterial`, `MyParticleEffectsLibrary.Add`). Give every id your own prefix:

- material SubtypeIds: `GVK_Tracer_N` → `ABC_Tracer_N`
- particle `Subtype`: `MD_25_Hit` → `ABC_25_Hit`, and so on
- `<ParticleId>`: a new unique number for each. Loading a second effect with a taken number replaces the first in the game's lookup by number (game: `MyParticleEffectsLibrary.Add`). `MD_30_Hit` uses 484560501; until hub #907 it used 801, the id of vanilla `Collision_Sparks`.

Texture file names can stay. The game looks for a material's texture in the mod that defines it first (game: `MyDefinitionManager.ProcessContentFilePath`).

This script does the whole step:

```python
"""Usage: python import_tracers.py <clone of GVK-Weapons-Pack> <your mod's root folder> <PREFIX>"""
import re
import shutil
import sys
import zlib
from pathlib import Path

repo, mod, prefix = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
EFFECTS = ["TracerSparks25", "TracerSparks30", "TracerSparksPistol", "TracerSparksRifle556",
           "TracerSparksRifle762", "25_Hit", "30_Hit", "Pistol_Hit", "556_Hit", "762_Hit"]

textures = mod / "Textures/Particles"
particles = mod / "Data/Particles"
textures.mkdir(parents=True, exist_ok=True)
particles.mkdir(parents=True, exist_ok=True)

for n in range(16):
    shutil.copy2(repo / f"Content/Textures/Particles/GVK_Tracer_{n}.dds", textures)

source = (repo / "Content/Data/TransparentMaterials.sbc").read_text(encoding="utf-8-sig")
blocks = [b for b in re.findall(r"<TransparentMaterial>.*?</TransparentMaterial>", source, re.S)
          if "<SubtypeId>GVK_Tracer_" in b]
assert len(blocks) == 16, len(blocks)
body = "\n".join(b.replace("<SubtypeId>GVK_Tracer_", f"<SubtypeId>{prefix}_Tracer_") for b in blocks)
(mod / f"Data/TransparentMaterials_{prefix}_Tracers.sbc").write_text(
    '<?xml version="1.0" encoding="utf-8"?>\n<Definitions xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">\n'
    f"<TransparentMaterials>\n{body}\n</TransparentMaterials>\n</Definitions>\n", encoding="utf-8")

for name in EFFECTS:
    text = (repo / f"Content/Data/Particles/MD_{name}.sbc").read_text(encoding="utf-8-sig")
    new = f"{prefix}_{name}"
    text, renamed = re.subn(rf'Subtype="MD_{name}"', f'Subtype="{new}"', text)
    number = zlib.crc32(new.encode()) & 0x7FFFFFFF
    text, renumbered = re.subn(r"<ParticleId>-?\d+</ParticleId>", f"<ParticleId>{number}</ParticleId>", text)
    assert renamed == 1 and renumbered == 1, name
    (particles / f"{new}.sbc").write_text(text, encoding="utf-8")
    print(new, number)
```

Drop from `EFFECTS` any you won't use. If your mod builds from a `Content` folder, as this one does, give that folder as the mod's root.

## Step 2: the tracer on a new ammo

Set these in the ammo's `AmmoGraphics`. Values shown are the 25 mm's.

```csharp
AmmoGraphics = new GraphicDef
{
    VisualProbability = 0.7f, // share of rounds drawn at all; 1f for slow guns and handguns
    Particles = new AmmoParticleDef
    {
        Ammo = new ParticleDef // sparks in flight
        {
            Name = "ABC_TracerSparks25",
            Offset = Vector(x: 0, y: 0, z: 0),
            Extras = new ParticleOptionDef { Scale = 1f, },
        },
        Hit = new ParticleDef // hit effect with the ricochet
        {
            Name = "ABC_25_Hit",
            ApplyToShield = false,
            Offset = Vector(x: double.MaxValue, y: double.MaxValue, z: double.MaxValue), // aim along the flight
            Extras = new ParticleOptionDef { Scale = 1f, HitPlayChance = 0.4f, MaxDistance = 3000, },
        },
    },
    Lines = new LineDef
    {
        ColorVariance = Random(start: 0.75f, end: 1.25f),
        WidthVariance = Random(start: -0.02f, end: 0.02f), // about 8% of Width
        DropParentVelocity = true,
        Tracer = new TracerBaseDef
        {
            Enable = true,
            Length = 25f, // DesiredSpeed / 40
            Width = 0.25f, // half the strip's height; the bright core is about an eighth of it
            FactionColor = DontUse,
            Color = Color(red: 33.79f, green: 10.76f, blue: 4.95f, alpha: 1),
            Textures = new[] { "ABC_Tracer_0", "ABC_Tracer_1", "ABC_Tracer_2", "ABC_Tracer_3",
                "ABC_Tracer_4", "ABC_Tracer_5", "ABC_Tracer_6", "ABC_Tracer_7",
                "ABC_Tracer_8", "ABC_Tracer_9", "ABC_Tracer_10", "ABC_Tracer_11",
                "ABC_Tracer_12", "ABC_Tracer_13", "ABC_Tracer_14", "ABC_Tracer_15", },
            TextureMode = Chaos, // a random frame each tick
        },
    },
},
```

Keep your ammo's own `Decals`, `Eject` and any other fields. Remove any old `Trail`, `Segmentation` or `OffsetEffect` settings: a working `OffsetEffect` replaces the tracer (`AudioVisual/RunAv.cs:748`).

### Values per round

| Round | `DesiredSpeed` | `Length` | `Width` | `WidthVariance` ± | `Color` (r, g, b) | `VisualProbability` | `HitPlayChance` |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 25 mm | 1000 | 25 | 0.25 | 0.02 | 33.79, 10.76, 4.95 | 0.7 | 0.4 |
| 30 mm | 900 | 22.5 | 0.3 | 0.02 | 15.69, 31.67, 7.7 | 1 | 0.5 |
| Pistol | 400 | 10 | 0.08 | 0.006 | 21.16, 15.88, 5.34 | 1 | 0.75 |
| 5.56 rifle | 950 | 23.75 | 0.09 | 0.007 | 21.16, 15.88, 5.34 | 1 | 0.75 |
| 7.62 rifle | 800 | 20 | 0.1 | 0.008 | 21.16, 15.88, 5.34 | 1 | 0.75 |

### Choosing a colour

WeaponCore converts `Color` to linear light, roughly the 2.4th power (`Definitions/SerializedConfigs/AmmoConstants.cs:898`). Two results:

- Multiplying `Color` by 1.58 gives three times the light. These values were raised twice because the first ones looked dim by day, so check yours at noon and at night.
- The weaker channels fade far more than their numbers suggest. (33.79, 10.76, 4.95) is a deep red, not orange.

`ColorVariance` changes brightness only. The slight hue shift from frame to frame comes from the textures' tints.

### Choosing the weave

No gun has a weave cycle, and none should. `TextureMode = Cycle` steps from each round's first tick (`AudioVisual/AvShot.cs:125`, `:641-669`), so every round shows the same frame at the same distance. On a gatling the stream looked frozen. `Chaos` picks a random frame each tick (`:670-671`) and fixed it.

To give one gun a different weave, change which frames it lists. The corkscrew's half-swing, in core half-widths:

| Weave | Frames |
| --- | --- |
| Nearly straight (under 0.1) | 0, 14 |
| Subtle (0.35 to 0.65) | 1, 3, 8, 9, 10, 13 |
| Larger (1.1 to 1.8) | 2, 4, 5, 6, 7, 11, 12, 15 (6 and 15 the largest) |

Keep at least eight frames, or repeats show. Frames 3, 4, 5, 10, 11, 12 and 14 light more than 80% of the strip; the others leave part of it dark so that the stream does not read as an even chain.

For a new weave, edit `SWING_KINDS`, `TURNS`, `LENGTH` and `SEED` in `make_tracers.py`, change the output file name, then convert with the SE Mod SDK's `texconv -f BC7_UNORM`. The painted turns stretch with `Length`: 5 to 8 turns along a full strip.

## Handgun tracers

Handguns use the same 16 textures and the same fields. The pistol, the 7.62 rifle and the 5.56 rifle all have it; the 5.56 round is shared with the interior turret, so both change together.

For a new handgun ammo:

1. Take the pistol or rifle row above. Set `Length` from your own `DesiredSpeed`.
2. Set `Particles.Ammo.Name` to the nearest handgun spark effect and `Particles.Hit.Name` to the nearest handgun hit effect.
3. In the hit effect's `Extras`, set `MaxDistance = 2000` and `HitPlayChance = 0.75f`. The pistol also uses `Scale = 0.5f`; the rifles use `1f`.
4. Set `VisualProbability = 1f` and `DropParentVelocity = false`.

What is different about handguns:

- **Sparks must start in front of the player.** The spark emitter reaches back from the round's head. At 0.8 of the tracer length, the gatling's ratio, sparks appeared behind the character. Handguns use 0.4: pistol 4 m, 5.56 9.5 m, 7.62 8 m.
- **Thin lines stop shrinking with distance.** WeaponCore holds a minimum width of `0.1 × tan(FOV / 2) × distance / 100` (`AudioVisual/AvShot.cs:754`). At a 70° field of view the pistol's 0.08 reaches it at about 115 m, the 25 mm's 0.25 at about 360 m. Widths below 0.08 make little difference beyond close range.
- **Sparks draw only within 200 m,** and handgun sparks have no light.
- **The weapon must already run on WeaponCore.** These fields do nothing for a vanilla handheld gun.

## In-flight sparks

**Files:** the five `MD_TracerSparks*` files in the inventory. **Texture:** vanilla `Atlas_E_01` only. **Hook:** `Particles.Ammo`, with `Offset` at zero.

WeaponCore starts one looping effect per drawn round and moves it with the round's head each tick (`AudioVisual/AvShot.cs:1086-1107`, `AudioVisual/RunAv.cs:273-276`). The effect holds one part, `Sparks`: thin streaks that start anywhere along the emitter, fly forward in a 15° cone at about 30 m/s, keep a quarter of the round's motion and live about 0.1 s. Its rate is 40 sparks a second until 0.02 s into the effect, then 10 a second. Key times are in seconds, so the faster rate lasts about one frame.

| Effect | `Emitter size` Z | `Radius` | First colour | Second colour | Light | `DistanceMax` |
| --- | --- | --- | --- | --- | --- | --- |
| `MD_TracerSparks25` | -20 | 0.015 | 1, 0.35, 0.15 | 0.6, 0.1, 0.05 | none | 500 m |
| `MD_TracerSparks30` | -18 | 0.02 | 0.53, 1, 0.3 | 0.22, 0.5, 0.08 | yes, 10 m | 800 m |
| `MD_TracerSparksPistol` | -4 | 0.008 | 1, 0.7, 0.2 | 0.6, 0.3, 0.05 | none | 200 m |
| `MD_TracerSparksRifle556` | -9.5 | 0.008 | 1, 0.7, 0.2 | 0.6, 0.3, 0.05 | none | 200 m |
| `MD_TracerSparksRifle762` | -8 | 0.008 | 1, 0.7, 0.2 | 0.6, 0.3, 0.05 | none | 200 m |

**The range limit is `<DistanceMax>` in the particle file.** (An earlier version drew sparks as lines within 300 m; it was dropped because the lines looked repetitive.) Past `DistanceMax` from the camera the game stops the emitter (game: `MyGPUEmitter`).

**To reuse on a new ammo:**

1. Copy the nearest file and give it a new `Subtype` and `ParticleId`.
2. Set `Emitter size` Z to -0.8 × `Length` for a turret, -0.4 × `Length` for a handgun.
3. Set the two `Color` keys to your tracer's hue, the second darker.
4. Set `<DistanceMax>` lower for faster guns.
5. Keep `Distance scaling factor` at 0.001. Larger values make streaks grow absurdly long at range.

**Cost:** one emitter place per drawn round near the camera. The 25 mm, listed at 1,500 rounds a minute, fires 30 a second: WeaponCore fires on whole ticks, one round every 2 (`EntityComp/Parts/Weapon/WeaponController.cs:372`). With `VisualProbability` 0.7 and 1,000 m/s it holds about 13 places for rounds within 500 m, counting the 0.1 s the sparks outlive each round. The light on the 30 mm costs more than its sparks, because each light shades every pixel it reaches; the gatling's was removed for that reason. Don't add lights to fast guns.

## Hit particles and ricochet

**Files:** the five `*_Hit` files in the inventory. **Textures:** vanilla `Atlas_E_01` (sparks, ricochet, flash, smoke) and `Atlas_D_01` (debris, and the 30 mm's ash and flame).

| Effect | Parts | Size against 25 mm | `Ricochet` speed | `Ricochet` colour (at `Color intensity`) |
| --- | --- | --- | --- | --- |
| `MD_25_Hit` | Sparks, Ricochet, CentralSpark, Smoke, Chunks | 1 | 300 ± 300 m/s | 10, 0.647, 0.102 (2000) |
| `MD_30_Hit` | the same, plus Ash, Flame and a light | 1.2 | 270 ± 270 | 1.862, 10, 0.34 (1713) |
| `MD_Pistol_Hit` | as 25 mm | 0.35 | 120 ± 120 | 10, 5.036, 0.373 (652.2) |
| `MD_556_Hit` | as 25 mm | 0.4 | 285 ± 285 | 10, 5.036, 0.373 (652.2) |
| `MD_762_Hit` | as 25 mm | 0.45 | 240 ± 240 | 10, 5.036, 0.373 (652.2) |

### The ricochet

`Ricochet` emits one colliding streak per hit, in a 45° cone along the round's flight, lasting about 1 s under double gravity. On a grazing hit it skips on along the surface. On a head-on hit it flies into the target and is hidden. So it looks like a ricochet only at shallow angles, with no angle check.

### How the ammo hooks it

- **`Hit.Name`:** the effect's `Subtype`.
- **`Hit.Offset` = `double.MaxValue` on all three axes:** a switch, not an offset. WeaponCore then points the effect along the round's flight (`AudioVisual/RunAv.cs:190-191`). Without it the ricochet points in a fixed world direction.
- **`Extras.MaxDistance`:** set it. WeaponCore always allows hit effects within 600 m; beyond that only up to `MaxDistance` (`AudioVisual/AvShot.cs:982`, `:992`), so unset means nothing past 600 m.
- **`Extras.HitPlayChance`:** rolled once per round when it is fired (`Projectiles/Projectile.cs:330-331`).
- **`Extras.Scale`:** scales the whole effect.
- **`ApplyToShield`:** `true` also plays it on shields.
- **`VoxelHit`, `ShieldHit`, `WaterHit`:** leave their names empty and `Hit` plays on terrain too. Don't put a ricochet on `VoxelHit`: WeaponCore aims that one by gravity, not by the shot (`AudioVisual/RunAv.cs:181-211`).

**It plays only on real hits.** A round that runs out of range makes no hit effect. One exception: ammo with an `EndOfLife` explosion also plays it when it explodes at maximum range (`Projectiles/Projectiles.cs:468-487`), unless `EndOfLife.ArmOnlyOnHit` is on and the round has hit nothing.

### To reuse on a new ammo

1. Copy the nearest file and give it a new `Subtype` and `ParticleId`. For a different size, multiply every part's `Radius`; `build_handheld_hits.py` shows which properties to scale.
2. Set `Ricochet` `Velocity` and `Velocity var` each to 0.3 × `DesiredSpeed`.
3. Match the colour to your tracer with this, which reproduces the values above:

```python
def linear(c): return ((c + 0.055) / 1.055) ** 2.4

def match(r, g, b):
    light = [linear(c) for c in (r, g, b)]
    peak = max(light)
    hue = [c / peak for c in light]
    ricochet = 2000 * peak / linear(33.79)
    print("Ricochet Color", [round(10 * c, 3) for c in hue], "Color intensity", round(ricochet, 1))
    print("Sparks Color", [round(c, 4) for c in hue], "Color intensity", round(1.869 * ricochet, 1))

match(33.79, 10.76, 4.95)  # your Tracer.Color
```

4. Keep `Light` false on `Ricochet` and `Sparks`. A lit particle changes with day and night; the tracer does not.
5. Set `<DistanceMax>` and the ammo's `MaxDistance` to the same value.
6. Keep every `Distance scaling factor` at 0.001 or less.

Tune looks in Digi's Particle Editor mod rather than by guessing numbers.

### Limits

- **WeaponCore has no ricochet.** Its source has no ricochet, deflection or impact-angle setting. The round itself never bounces; this is only a picture.
- **`VisualProbability` drops the hit effect too.** A round that loses that roll draws nothing: no tracer, sparks, hit effect or hit sound (`Projectiles/Projectile.cs:131`, `:323-333`). With 0.7 and a `HitPlayChance` of 0.4, 28% of gatling hits show.
- **Cost at gatling rates.** Each part of an effect holds one of the game's 1,024 emitter places for the effect's `DurationMin`, then for that part's particle `Life` (game: `MyGPUEmitter.TryRemove`). A 25 mm gun with every round on target plays 8.4 effects a second (30 × 0.7 × 0.4). See [Limits and costs](#limits-and-costs).
- **Keep `DurationMin` short.** It, not `Length`, sets how long a one-shot effect holds its places; its particles all start in the first frame and then live on their own `Life`. All five hit effects use 0.4 (they used 3): long enough for the largest `Life var` (0.3 s on the 30 mm, 0.2 s on the others) and the 30 mm light's 0.25 s fade, since the game keeps each part for its `Life` after the effect ends. Never set 0: the effect would never end.

## Why not fragments?

WeaponCore can spawn fragments when a round dies, and a fragment would fly a real tracer for hundreds of metres. It was considered for the ricochet and rejected. The reasons come from the source, not from a side-by-side test:

- **It can't bounce.** A fragment leaves in a random cone around the round's own path, or straight back with `Reverse` (`Projectiles/ProjectileTypes.cs:595-606`). Nothing reads the surface it hit.
- **It is a real projectile.** Each one is taken from the projectile pool, given its own damage and added to the active list (`Projectiles/ProjectileTypes.cs:631`, `:660`, `:705`), so it runs its own hit checks on the server as well as on every client. It can hit someone. Damage can't be zero: WeaponCore raises it to at least 0.000001 (`Definitions/SerializedConfigs/AmmoConstants.cs:1514`). A particle exists only on each player's screen.
- **It costs up to one more projectile per hit:** up to 30 a second for one 25 mm gun.
- **It can add network traffic.** If the fragment ammo uses full sync (`Sync.Full`), the server sends clients a spawn packet for each fragment (`Projectiles/ProjectileTypes.cs:676-700`). Without it, each machine simulates its own copy.
- **It appears in empty air.** By default fragments spawn whenever the round dies, which includes running out of range (`Projectiles/Projectile.cs:446-451`).

### Rounds that over-penetrate

A round keeps flying after a hit while it has damage left. `ObjectsHit.MaxObjectsHit` unset means no limit (`Session/SessionDamageMgr.cs:59-73`, `:116-118`; `Definitions/SerializedConfigs/AmmoConstants.cs:500`). None of the tracer rounds here set it, so they can pass through weak blocks and hit something else.

**Fragments on such a round go wrong.** The usual fix for mid-air fragments is an `EndOfLife` effect with `ArmOnlyOnHit = true` and `Fragment.IgnoreArming = false`. That only checks whether the round has ever hit anything (`AmmoConstants.cs:1061`, `Projectile.cs:447`). A round that pierces one plate, flies on and runs out of range still passes the check, and its fragment appears in mid-air at maximum range, because WeaponCore moves the spawn point there (`Projectiles/Projectiles.cs:493`, `Projectile.cs:3401`). Nothing spawns at the plate, because fragments wait for the round to die.

**The hit particle handles it better, with limits.** This is from the source; it was not tested as a separate case:

- **One effect per tick, at the first thing hit** (`Projectiles/ProjectileHits.cs:826-872`), however many blocks or grids the round crosses in that tick.
- **A pause between effects.** A second effect needs more than 4 ticks since the last tick with a hit (`AudioVisual/AvShot.cs:375-377`, `:977`). At 1,000 m/s that is at least 83 m of flight. Hits closer together show only the first.
- **One roll for the whole flight.** A round that lost its `VisualProbability` or `HitPlayChance` roll shows nothing on any of its hits.
- **No exit effect.** The effect marks where the round went in. Nothing marks where it came out.
- **The ricochet still plays.** WeaponCore does not tell the effect whether the round stopped, bounced or went through. On a penetrating hit the streak starts at the entry point and flies the same way as the round, so you can see both a ricochet and the tracer carrying on.

If that looks wrong on one of your rounds, `ObjectsHit = new ObjectsHitDef { MaxObjectsHit = 1, CountBlocks = true }` ends the round on its first block. If the round has a blast, add `SkipBlocksForAOE = true`: without it the blast's own blocks count toward the limit and the blast stops after one (`Session/SessionDamageMgr.cs:1149`, WeaponCore Workshop fork `a379304`). This repo does that on its 155 mm explosive shell (`CoreParts/Ballistics_Cannon_Ammos.cs`). It changes damage, so ask your server's owner first.

## Limits and costs

All of this is drawn on each player's PC. A dedicated server draws none of it (`Projectiles/Projectile.cs:131`).

| Budget | Game limit | What the tracers use |
| --- | --- | --- |
| Billboards (quads) | 32,768 drawn at once (game: `MyBillboardRenderer`) | 1 per drawn round on screen. A 25 mm gun (30 rounds a second) with 1,700 m range and `VisualProbability` 0.7: about 36 |
| Emitter places | 1,024 (game: `MyGPUEmitters.MAX_LIVE_EMITTERS`) | 1 per round in flight near the camera; 5 per hit effect (30 mm: 7) for `DurationMin` plus the part's `Life`; 5 per firing 25 mm muzzle for its flash (`MD_Muzzle_Flash_Vulcan`) |
| Particles | 409,600 (game: `MyGPUEmitters.MAX_PARTICLES`) | Small: about 27 per 25 mm hit; the 30 mm hit adds 80 ash |
| Point lights | 256 / 512 / 2,048 / 4,096 on low / normal / high / extreme (game: `MyRender11Constants`) | 1 per 30 mm round in flight and per 30 mm hit |

The usage figures are worked out from these files and the game's code, not measured. **Emitter places run out first.** The limit decides which effects show, not the frame rate: past it the places go to the effects nearest the camera, and a hit effect with no place in its first frame shows nothing.

One 25 mm gatling at 30 rounds a second, every shown round hitting, camera within 500 m:

| Emitter places held | Hits at `DurationMin` 3 | Hits at 0.4 (now) |
| --- | --- | --- |
| Hit effects | 144 | 35 |
| In-flight sparks | 13 | 13 |
| Muzzle flash | 5 | 5 |
| Total | 162 | 53 |
| Gatlings that fit in 1,024 | 6 | 19 |

The Avenger fires 40 rounds a second from two muzzles: 219 places with 3 s hits, 74 now, so 13 fit. If you need more room, `HitPlayChance` and `VisualProbability` lower the hit effects' share.

Handheld weapons, hit effects only, every round hitting, `HitPlayChance` 0.75, at the full fire rate with no reload or burst pauses (so a ceiling):

| Weapon (hit effect) | Rounds a second | Places at `DurationMin` 3 | Places at 0.4 (now) |
| --- | --- | --- | --- |
| S-10E pistol (`MD_Pistol_Hit`) | 3.3 | 43 | 11 |
| MR-30E burst rifle (`MD_762_Hit`) | 8.6 | 111 | 27 |
| MR-50 rifle (`MD_556_Hit`) | 12 | 155 | 38 |
| Interior Turret (`MD_556_Hit`) | 10 | 129 | 32 |

Rounds a second are what WeaponCore really fires: it rounds the wait between shots down to whole ticks (`EntityComp/Parts/Weapon/WeaponController.cs:372`). Each round in flight within 200 m of the camera holds one more place for its sparks.

**Muzzle smoke** costs drawing, not places. The `Smoke` part of `MD_Muzzle_Flash_Vulcan` (every 25 mm gun) holds one place whatever its settings, but its large see-through puffs paint far more screen than the rest of the gatling's effects. It makes 20 puffs a second that live 2 s and grow to 10 m: 40 alive per firing gun. At 30 puffs, 3 s and 15 m it was 90 alive and about five times the area. These are worked out, not timed.

Other limits:

- **`RotateSpeed` can't weave a gatling.** On advanced lines and trails, WeaponCore works out one rotation per `RotateSpeed` value each frame, from the first round it draws, and rounds are drawn newest first (`AudioVisual/RunAv.cs:351`, `:403-406`). On a fast gun the newest round is 0 or 1 tick old, so the spin stands still for every round. That is why the weave is painted into the textures. It would work on slow ammo such as missiles.
- **`OffsetEffect` is no corkscrew.** It makes a new random zigzag every tick (`AudioVisual/AvShot.cs:779-833`).
- **No fade with range exists,** here or in WeaponCore. A tracer keeps full brightness to the end of its range, then vanishes. `VisualFadeStart` and `VisualFadeEnd` fade by the number of shots fired, not by distance (`EntityComp/Parts/Weapon/WeaponShoot.cs:274-292`). `Trajectory.RangeVariance` (0 to 300 m on the 25 mm) spreads out where rounds vanish, but it also changes range.
- **WeaponCore version.** Built against the WeaponCore definitions this repo synced on 2026-11-17 (`CoreParts/script/Structure.cs`) and checked against source commit `6e01748`. The Steam Workshop build of 2026-12-21 comes from a fork, https://github.com/BDCarrillo/WeaponCore (commit `4da52ab`), whose changes since then add a second kind of shield hit but leave the rest of the tracer, hit-effect and fragment behaviour described here alone. Keep your own mod's `Structure.cs`; don't copy this one. If your WeaponCore is newer, recheck the line references.

## Asset origins

The repo has no licence file, and its README says "No re-uploads". Your permission is the owner's own offer of these tracer assets, so keep to the files below.

| Files | Origin | Evidence |
| --- | --- | --- |
| `GVK_Tracer_0..15.dds` | The repo owner's own work | Drawn from scratch by `make_tracers.py`, added 2026-12-22. Rerunning the script gives the same pictures (three frames compared) |
| The 16 `GVK_Tracer_N` materials | The repo owner's own work | Added with the textures |
| `MD_TracerSparks25`, `30`, `Pistol`, `Rifle556`, `Rifle762` | The repo owner's own work, tuned in a particle editor | Added 2026-12-22. Two curve times also occur in vanilla effects. The 30 mm's light is a smaller copy of this pack's `MD_BulletGlowMedRed`, in the repo since its first commit (2021-12-12) with no outside source recorded; it holds only a light's settings |
| `MD_30_Hit` | Vanilla Space Engineers (Keen), reworked by the repo owner | Added 2024-01-09. It still has vanilla `Collision_Sparks`' id, 801, and its first version matched 44 of 55 `Sparks` settings of that effect and 45 of 55 `CentralSpark` settings of `Collision_Sparks_LargeGrid_Close` |
| `MD_25_Hit` | Vanilla base as above, reworked by the repo owner | Added 2026-02-13, reworked 2026-12-22 |
| `MD_Pistol_Hit`, `MD_556_Hit`, `MD_762_Hit` | Made from `MD_25_Hit` | Rerunning `build_handheld_hits.py` gives identical files |
| `Atlas_E_01`, `Atlas_D_01` | Vanilla Space Engineers (Keen) | In the game's own `TransparentMaterials.sbc`; not copied |
| The ammo fields | The repo owner's values in WeaponCore's CoreParts format | Your mod already has the format |

Nothing on the list was traced to another mod author. The hit effects' unusual curve values were searched for in the particle files of the Workshop mods on one PC, including most of those this pack credits; matches led back to vanilla effects or to this pack. Three credited mods were not installed and could not be compared: UNSC Weapons by MajorXAce (Workshop 2286546132), Oki Reskin Weapons by Chipstix and Ash Like Snow (2481720426), and AutoGatling by Takeshi (1381114389).

**Do not copy these.** They sit near the tracers but are not part of them:

- `Content/Textures/Particles/ballistic_tracer.dds` and its material `AryxBallisticTracer`: from **AWE Weapons by Camina** (Workshop 2530716039), whose mod has the same material and texture path. Check permission with its author.
- `Content/Textures/Particles/MD_BallisticTracer.dds`: an older tracer, in the repo since its first commit. No origin recorded; ask the repo's owner.
- `Content/Audio/MD/Bullet_Ricochet_1.xwm` to `Content/Audio/MD/Bullet_Ricochet_8.xwm`, used by the 25 mm's hit sound `MD_BulletHit`: added 2022-07-13, no origin recorded. Ask the repo's owner, or keep your own hit sounds.
- Any other model, icon, texture or sound in the repo. Its README credits ten outside sources.

## Check your work

1. Every name in `Tracer.Textures`, `Particles.Ammo.Name` and `Particles.Hit.Name` exists as an id in your mod's `.sbc` files, spelled the same.
2. Every `ParticleId` in your mod is unique.
3. The world loads with no errors about your files in the game's log or WeaponCore's.
4. In game, by day and by night: fire a long burst and look for a streak that flickers without freezing; fire along a hull at a shallow angle and look for ricochets; fire at something beyond 600 m and check that hits still show.
5. For handguns, fire in third person and check that no sparks start behind the character.
