using static Scripts.Structure.WeaponDefinition;
using static Scripts.Structure.WeaponDefinition.AmmoDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.EjectionDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.EjectionDef.SpawnType;
using static Scripts.Structure.WeaponDefinition.AmmoDef.ShapeDef.Shapes;
using static Scripts.Structure.WeaponDefinition.AmmoDef.DamageScaleDef.CustomScalesDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.DamageScaleDef.CustomScalesDef.SkipMode;
using static Scripts.Structure.WeaponDefinition.AmmoDef.GraphicDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.FragmentDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.PatternDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.PatternDef.PatternModes;
using static Scripts.Structure.WeaponDefinition.AmmoDef.FragmentDef.TimedSpawnDef.PointTypes;
using static Scripts.Structure.WeaponDefinition.AmmoDef.TrajectoryDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.TrajectoryDef.GuidanceType;
using static Scripts.Structure.WeaponDefinition.AmmoDef.DamageScaleDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.DamageScaleDef.ShieldDef.ShieldType;
using static Scripts.Structure.WeaponDefinition.AmmoDef.DamageScaleDef.DeformDef.DeformTypes;
using static Scripts.Structure.WeaponDefinition.AmmoDef.AreaOfDamageDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.AreaOfDamageDef.Falloff;
using static Scripts.Structure.WeaponDefinition.AmmoDef.AreaOfDamageDef.AoeShape;
using static Scripts.Structure.WeaponDefinition.AmmoDef.EwarDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.EwarDef.EwarMode;
using static Scripts.Structure.WeaponDefinition.AmmoDef.EwarDef.EwarType;
using static Scripts.Structure.WeaponDefinition.AmmoDef.EwarDef.PushPullDef.Force;
using static Scripts.Structure.WeaponDefinition.AmmoDef.GraphicDef.LineDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.GraphicDef.LineDef.TracerBaseDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.GraphicDef.LineDef.Texture;
using static Scripts.Structure.WeaponDefinition.AmmoDef.GraphicDef.DecalDef;

using static Scripts.Structure.WeaponDefinition.AmmoDef.DamageScaleDef.DamageTypes.Damage;

namespace Scripts
{
    partial class Parts
    {
        private AmmoDef ElitePistol_Ammo => new AmmoDef
        {
            AmmoMagazine = "ElitePistolMagazine",
            AmmoRound = "Pistol",
            BaseDamage = 30,
            Mass = 0f,
            Health = 0,
            HardPointUsable = true,
            EnergyMagazineSize = 1,
			NpcSafe = true,
            Shape = new ShapeDef
            {
                Shape = LineShape,
                Diameter = .1,
            },
            Pattern = new PatternDef
            {
                Patterns = new[] {
                    "",
                },
                Mode = Fragment,
                TriggerChance = 1f,
                Random = false,
                RandomMin = 1, 
                RandomMax = 1,
                SkipParent = false,
                PatternSteps = 1,
            },
            DamageScales = new DamageScaleDef
            {
                MaxIntegrity = 0f,
                DamageVoxels = false,
                SelfDamage = false,
                HealthHitModifier = 0,
                VoxelHitModifier = 1,
                Characters = -1f,
                FallOff = new FallOffDef
                {
                    Distance = 100f,
                    MinMultipler = 0.1f,
                },
                Grids = new GridSizeDef
                {
                    Large = 0.5f,
                    Small = 0.5f,
                },
                Armor = new ArmorDef
                {
                    Armor = -1f,
                    Light = -1f,
                    Heavy = -1f,
                    NonArmor = -1f,
                },
                Shields = new ShieldDef
                {
                    Modifier = 1f,
                    Type = Default,
                    BypassModifier = -1f,
                },
                DamageType = new DamageTypes
                {
                    Base = Kinetic,
                    AreaEffect = Energy,
                    Detonation = Energy,
                    Shield = Energy,
                },
                Deform = new DeformDef
                {
                    DeformType = NoDeform,
                    DeformDelay = 30,
                },
            },

            Trajectory = new TrajectoryDef
            {
                Guidance = None,
                MaxLifeTime = 60,
                AccelPerSec = 0f,
                DesiredSpeed = 400,
                MaxTrajectory = 400f,
                SpeedVariance = Random(start: 0, end: 0),
                RangeVariance = Random(start: 0, end: 0),
            },
            AmmoGraphics = new GraphicDef
            {
                ModelName = "",
                VisualProbability = 1f,
                ShieldHitDraw = true,
                Decals = new DecalDef
                {
                    MaxAge = 3600,
                    Map = new[]
                    {
                        new TextureMapDef
                        {
                            HitMaterial = "Metal",
                            DecalMaterial = "RifleBullet",
                        },
                        new TextureMapDef
                        {
                            HitMaterial = "Glass",
                            DecalMaterial = "RifleBullet",
                        },
						new TextureMapDef
                        {
                            HitMaterial = "Soil",
                            DecalMaterial = "RifleBullet",
                        },
						new TextureMapDef
                        {
                            HitMaterial = "Wood",
                            DecalMaterial = "RifleBullet",
                        },
						new TextureMapDef
                        {
                            HitMaterial = "GlassOpaque",
                            DecalMaterial = "RifleBullet",
                        },
						new TextureMapDef
                        {
                            HitMaterial = "Stone",
                            DecalMaterial = "RifleBullet",
                        },
						new TextureMapDef
						{
                            HitMaterial = "Rock",
                            DecalMaterial = "RifleBullet",
                        },
						new TextureMapDef
						{
                            HitMaterial = "Ice",
                            DecalMaterial = "RifleBullet",
                        },
						new TextureMapDef
						{
                            HitMaterial = "Soil",
                            DecalMaterial = "RifleBullet",
                        },
                    },
                },
                Particles = new AmmoParticleDef
                {
                    Ammo = new ParticleDef
                    {
                        Name = "MD_TracerSparksPistol", // sparks along the front 4 m of the streak, no light; DistanceMax 200 keeps it near the camera
                        Offset = Vector(x: 0, y: 0, z: 0),
                        Extras = new ParticleOptionDef
                        {
                            Scale = 1,
                        },
                    },
                    Hit = new ParticleDef
                    {
                        Name = "MD_Pistol_Hit", // a small amber copy of MD_25_Hit; its speeds are 0.3x the round's, as on the 25 mm
                        ApplyToShield = false,
                        Offset = Vector(x: double.MaxValue, y: double.MaxValue, z: double.MaxValue),
                        Extras = new ParticleOptionDef
                        {
                            Scale = 0.5f,
                            HitPlayChance = 0.75f,
                            MaxDistance = 2000, // unset = WeaponCore culls hit particles past 600 m; matches MD_Pistol_Hit DistanceMax (owner, 2026-12-22)
                        },
                    },
                    Eject = new ParticleDef
                    {
                        Name = "Shell_Casings",
                        ApplyToShield = false,
                        Offset = Vector(x: double.MaxValue, y: double.MaxValue, z: double.MaxValue),
                        Extras = new ParticleOptionDef
                        {
                            Scale = 1,
                            HitPlayChance = 1f,
                        },
                    },
                },
                Lines = new LineDef
                {
                    ColorVariance = Random(start: 0.75f, end: 1.25f), // re-rolled every tick: the burning flicker
                    WidthVariance = Random(start: -0.006f, end: 0.006f),
                    Tracer = new TracerBaseDef
                    {
                        Enable = true,
                        Length = 10f, // 1.5 frames of travel, as on the gatling (hub GVK-Settings#903)
                        Width = 0.08f, // half the strip's height; the shared frames' core is about an eighth of it
                        Color = Color(red: 21.16f, green: 15.88f, blue: 5.34f, alpha: 1), // the handheld yellow-orange at 6x the light of (10, 7.5, 2.5): too dim by day (owner, 2026-12-22)
                        VisualFadeStart = 0,
                        VisualFadeEnd = 0,
                        Textures = new[] { "GVK_Tracer_0", "GVK_Tracer_1", "GVK_Tracer_2", "GVK_Tracer_3", "GVK_Tracer_4", "GVK_Tracer_5", "GVK_Tracer_6", "GVK_Tracer_7", "GVK_Tracer_8", "GVK_Tracer_9", "GVK_Tracer_10", "GVK_Tracer_11", "GVK_Tracer_12", "GVK_Tracer_13", "GVK_Tracer_14", "GVK_Tracer_15", },
                        TextureMode = Chaos, // random spiral frame each tick, as on the gatling
                    },

                    OffsetEffect = new OffsetEffectDef
                    {
                        MaxOffset = 0,
                        MinLength = 0.2f,
                        MaxLength = 3,
                    },
                },
            },
            AmmoAudio = new AmmoAudioDef
            {
                TravelSound = "",
                HitSound = "WepPlayRifleImpMetal",
                ShotSound = "",
                ShieldHitSound = "WepPlayRifleImpRock",
                PlayerHitSound = "",
                VoxelHitSound = "WepPlayRifleImpSoilDry",
                FloatingHitSound = "",
                HitPlayChance = 1f,
                HitPlayShield = true,
            },
            Ejection = new EjectionDef
            {
                Type = Particle,
                Speed = 1f,
                SpawnChance = 1f,
                CompDef = new ComponentDef
                {
                    ItemName = "",
                    ItemLifeTime = 0,
                    Delay = 0,
                }
            },
        };     
    }
}

