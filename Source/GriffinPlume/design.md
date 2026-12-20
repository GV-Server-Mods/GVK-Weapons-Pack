# Griffin missile plume

The rocket flame on the Griffin missiles (Griffin HE and Griffin Straight, `CoreParts/Missiles_LightMissile_Ammo.cs`). It's modelled on air-to-air missiles like the Sidewinder: an orange plume that tapers to a point, with a white-hot core of shock diamonds (hub GVK-Settings#893).

## How it is drawn

- **Two WeaponCore advanced lines** (`AmmoGraphics.AdvancedLines`, `UseModelRotation`) are drawn from the nozzle, z 2.45 m. The missile model's origin is at its nose and the body runs 0 to 2.44 m behind it (+Z = back).
  - **Outer flame:** `MD_GriffinPlume_0..3`, 3.6 m long, `Width` 0.3, colored orange by `Color`. Its tip jitters by up to 0.25 m (`P1RandomOffset`).
  - **Core:** `MD_GriffinShockCore_0..3`, 2.5 m long, `Width` 0.22, colored white-yellow. It has no tip jitter, so the diamonds stay put.
- A line is a camera-facing strip, and its texture runs along it: texture x=0 is at `P0`. `Width` is half the strip's width.
- **Flicker:** each line's `Materials` lists its four frames twice in a row. WeaponCore steps one entry per tick, so each frame shows for 2 ticks. Don't use `DelayBetweenSpawns` for this: it skips drawing the line on those ticks.
- **Smoke:** a separate `AdvTrails` entry (`WeaponTrail`) starting at z 2.6 m.
- **Why not a tracer:** a WeaponCore tracer starts at the projectile's origin, which is this model's nose, so it ran through the body. A tracer also stretches with speed.

## Textures

- 512×64 RGBA, BC7, in `Content/Textures/Particles`. The shape is in alpha and RGB stays near white, so `Color` sets the hue and the glow (values above 1 bloom).
- **Envelope:** a third of the strip wide at the nozzle. It swells to 62 % at 18 % of its length, then tapers to a point at the end.
- **Core:** pinches from nozzle width to a first node, then five diamonds. Each diamond is 12 % longer and 12 % narrower than the one before, and 18 % dimmer.

To regenerate (from the repo root):

```
python Source/GriffinPlume/tools/make_plume.py <tmp>
texconv -nologo -f BC7_UNORM -y -o Content/Textures/Particles <tmp>/MD_Griffin*.png
```

`texconv` ships with the SE Mod SDK (`Tools/TexturePacking/Tools`). It writes `.DDS`: rename the files to lower-case `.dds` to match the materials. The materials are in `Content/Data/TransparentMaterials.sbc`.

## Tuning

- **Length:** the lines' `P1` z.
- **Thickness:** `Width`.
- **Hue and brightness:** `Color`.
- **Diamond count, spacing and size:** `CELLS` and the factors in `shock_core()`. Then regenerate.
