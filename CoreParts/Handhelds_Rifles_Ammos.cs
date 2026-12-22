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

		// Automatic Rifle
        // The MR-50 fires the Interior Turret's 5.56 round; this copy gives only the rifle the handheld tracer, sparks and ricochet (hub GVK-Settings#903)
        private AmmoDef RapidFireAutomaticRifleGun_Ammo
        {
            get
            {
                var ammo = Ballistics_Interior;
                ammo.AmmoRound = "RapidFireRifleTrace";
                ammo.AmmoGraphics.Particles.Ammo.Name = "MD_TracerSparksRifle556"; // sparks along the front 19 m of the streak
                ammo.AmmoGraphics.Particles.Hit.Name = "MD_Handgun_Hit";
                ammo.AmmoGraphics.Lines.ColorVariance = Random(start: 0.75f, end: 1.25f);
                ammo.AmmoGraphics.Lines.WidthVariance = Random(start: -0.007f, end: 0.007f);
                ammo.AmmoGraphics.Lines.Tracer.Length = 23.75f; // 1.5 frames of travel at 950 m/s
                ammo.AmmoGraphics.Lines.Tracer.Width = 0.09f;
                ammo.AmmoGraphics.Lines.Tracer.Color = Color(red: 10f, green: 7.5f, blue: 2.5f, alpha: 1);
                ammo.AmmoGraphics.Lines.Tracer.Textures = new[] { "GVK_Tracer_0", "GVK_Tracer_1", "GVK_Tracer_2", "GVK_Tracer_3", "GVK_Tracer_4", "GVK_Tracer_5", "GVK_Tracer_6", "GVK_Tracer_7", "GVK_Tracer_8", "GVK_Tracer_9", "GVK_Tracer_10", "GVK_Tracer_11", "GVK_Tracer_12", "GVK_Tracer_13", "GVK_Tracer_14", "GVK_Tracer_15", };
                ammo.AmmoGraphics.Lines.Tracer.TextureMode = Chaos;
                return ammo;
            }
        }

        private AmmoDef UltimateAutomaticRifleGun_Ammo => new AmmoDef
        {
            AmmoMagazine = "UltimateAutomaticRifleGun_Mag_30rd",
            AmmoRound = "RifleTrace",
            TerminalName = "7.62mm FMJ",
            BaseDamage = 40,
            Mass = 0.25f,
            Health = 0,
            BackKickForce = 2f,
            HardPointUsable = true,
			NpcSafe = true,
            DamageScales = new DamageScaleDef
            {
                MaxIntegrity = 0f,
                DamageVoxels = false,
                SelfDamage = true,
                HealthHitModifier = 0,
                VoxelHitModifier = 1,
                Characters = 1f,
                Grids = new GridSizeDef
                {
                    Large = 1f,
                    Small = 1f,
                },
                Armor = new ArmorDef
                {
                    Armor = 1f,
                    Light = 1f,
                    Heavy = 1f,
                    NonArmor = 2f,
                },
                DamageType = new DamageTypes
                {
                    Base = Kinetic,
                    AreaEffect = Energy,
                    Detonation = Energy,
                    Shield = Energy,
                },
            },
            Trajectory = new TrajectoryDef 
			{
                Guidance = None,
                DesiredSpeed = 800,
                MaxTrajectory = 800f,
                SpeedVariance = Random(start: 0, end: 20),
                RangeVariance = Random(start: 0, end: 50),
            },
            AmmoGraphics = new GraphicDef
            {
                ModelName = "",
                VisualProbability = 1f,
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
                        Name = "MD_TracerSparksRifle762", // sparks along the front 16 m of the streak, no light; DistanceMax 200 keeps it near the camera
                        Offset = Vector(x: 0, y: 0, z: 0),
                        Extras = new ParticleOptionDef
                        {
                            Scale = 1,
                        },
                    },
                    Hit = new ParticleDef
                    {
                        Name = "MD_Handgun_Hit", // vanilla Hit_BasicAmmoSmall plus an amber ricochet along the round's path
                        ApplyToShield = true,
                        Offset = Vector(x: double.MaxValue, y: double.MaxValue, z: double.MaxValue),
                        Extras = new ParticleOptionDef
                        {
                            Scale = 1f,
                            HitPlayChance = 0.75f,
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
                    WidthVariance = Random(start: -0.008f, end: 0.008f),
					DropParentVelocity = false,
                    Tracer = new TracerBaseDef
                    {
                        Enable = true,
                        Length = 20f, // 1.5 frames of travel, as on the gatling (hub GVK-Settings#903)
                        Width = 0.1f, // half the strip's height; the shared frames' core is about an eighth of it
                        Color = Color(red: 10f, green: 7.5f, blue: 2.5f, alpha: 1), // yellow-orange for handguns (owner, 2026-12-21)
                        Textures = new[] { "GVK_Tracer_0", "GVK_Tracer_1", "GVK_Tracer_2", "GVK_Tracer_3", "GVK_Tracer_4", "GVK_Tracer_5", "GVK_Tracer_6", "GVK_Tracer_7", "GVK_Tracer_8", "GVK_Tracer_9", "GVK_Tracer_10", "GVK_Tracer_11", "GVK_Tracer_12", "GVK_Tracer_13", "GVK_Tracer_14", "GVK_Tracer_15", },
                        TextureMode = Chaos, // random spiral frame each tick, as on the gatling
                    },
                },
            },
            AmmoAudio = new AmmoAudioDef
            {
                TravelSound = "",
                HitSound = "WepPlayRifleImpMetal",
                ShotSound = "WepRifleShot",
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

