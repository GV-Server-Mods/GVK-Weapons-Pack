using static Scripts.Structure.WeaponDefinition;
using static Scripts.Structure.WeaponDefinition.AmmoDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.EjectionDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.EjectionDef.SpawnType;
using static Scripts.Structure.WeaponDefinition.AmmoDef.ShapeDef.Shapes;
using static Scripts.Structure.WeaponDefinition.AmmoDef.DamageScaleDef.CustomScalesDef.SkipMode;
using static Scripts.Structure.WeaponDefinition.AmmoDef.GraphicDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.FragmentDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.PatternDef.PatternModes;
using static Scripts.Structure.WeaponDefinition.AmmoDef.FragmentDef.TimedSpawnDef.PointTypes;
using static Scripts.Structure.WeaponDefinition.AmmoDef.TrajectoryDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.TrajectoryDef.ApproachDef.Conditions;
using static Scripts.Structure.WeaponDefinition.AmmoDef.TrajectoryDef.ApproachDef.UpRelativeTo;
using static Scripts.Structure.WeaponDefinition.AmmoDef.TrajectoryDef.ApproachDef.FwdRelativeTo;
using static Scripts.Structure.WeaponDefinition.AmmoDef.TrajectoryDef.ApproachDef.ReInitCondition;
using static Scripts.Structure.WeaponDefinition.AmmoDef.TrajectoryDef.ApproachDef.RelativeTo;
using static Scripts.Structure.WeaponDefinition.AmmoDef.TrajectoryDef.ApproachDef.ConditionOperators;
using static Scripts.Structure.WeaponDefinition.AmmoDef.TrajectoryDef.ApproachDef.StageEvents;
using static Scripts.Structure.WeaponDefinition.AmmoDef.TrajectoryDef.ApproachDef;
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
using static Scripts.Structure.WeaponDefinition.AmmoDef.GraphicDef.LineDef.FactionColor;
using static Scripts.Structure.WeaponDefinition.AmmoDef.GraphicDef.LineDef.TracerBaseDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.GraphicDef.LineDef.Texture;
using static Scripts.Structure.WeaponDefinition.AmmoDef.GraphicDef.DecalDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.DamageScaleDef.DamageTypes.Damage;

namespace Scripts
{
    partial class Parts
    {
        private AmmoDef Ballistics_Interior => new AmmoDef 
		{
            AmmoMagazine = "NATO_5p56x45mm",
            AmmoRound = "Ballistics_Interior",
            TerminalName = "5.56mm KE",
            BaseDamage = 25f,
            Mass = 0.25f,
            Health = 0,
            BackKickForce = 1f, // halved with the handheld aim recoil (owner, 2026-12-22)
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
                DesiredSpeed = 950,
                MaxTrajectory = 900f,
                SpeedVariance = Random(start: 0, end: 20),
                RangeVariance = Random(start: 0, end: 50),
            },
            AmmoGraphics = new GraphicDef 
			{
                ModelName = "",
                VisualProbability = 1f,
				Decals = Common_Ammos_Decals_RifleBullet,
                Particles = new AmmoParticleDef
                {
                    Ammo = new ParticleDef
                    {
                        Name = "MD_TracerSparksRifle556", // sparks along the front 9.5 m of the streak, no light; DistanceMax 200 keeps it near the camera
                        Offset = Vector(x: 0, y: 0, z: 0),
                        Extras = new ParticleOptionDef
                        {
                            Scale = 1,
                        },
                    },
                    Hit = new ParticleDef
                    {
                        Name = "MD_556_Hit", // a small amber copy of MD_25_Hit; its speeds are 0.3x the round's, as on the 25 mm
                        ApplyToShield = true,
                        Offset = Vector(x: double.MaxValue, y: double.MaxValue, z: double.MaxValue),
                        Extras = new ParticleOptionDef
                        {
                            Scale = 1f,
                            HitPlayChance = 0.75f,
                            MaxDistance = 2000, // unset = WeaponCore culls hit particles past 600 m; matches MD_556_Hit DistanceMax (owner, 2026-12-22)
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
                    WidthVariance = Random(start: -0.007f, end: 0.007f),
					DropParentVelocity = false,
                    Tracer = new TracerBaseDef
                    {
                        Enable = true,
                        Length = 23.75f, // 1.5 frames of travel at 950 m/s, as on the gatling (hub GVK-Settings#903)
                        Width = 0.09f,
                        Color = Color(red: 21.16f, green: 15.88f, blue: 5.34f, alpha: 1), // the handheld yellow-orange at 6x the light of (10, 7.5, 2.5): too dim by day (owner, 2026-12-22)
                        Textures = new[] { "GVK_Tracer_0", "GVK_Tracer_1", "GVK_Tracer_2", "GVK_Tracer_3", "GVK_Tracer_4", "GVK_Tracer_5", "GVK_Tracer_6", "GVK_Tracer_7", "GVK_Tracer_8", "GVK_Tracer_9", "GVK_Tracer_10", "GVK_Tracer_11", "GVK_Tracer_12", "GVK_Tracer_13", "GVK_Tracer_14", "GVK_Tracer_15", },
                        TextureMode = Chaos, // random spiral frame each tick, as on the gatling
                    },
                },
            },
            AmmoAudio = new AmmoAudioDef 
			{
                TravelSound = "",
                HitSound = "ArcImpMetalMetalCat0",
                ShieldHitSound = "",
                PlayerHitSound = "",
                VoxelHitSound = "",
                FloatingHitSound = "",
                HitPlayChance = 0.1f,
                HitPlayShield = true,
            },
        };

        // The same round from the Interior Turret's 200-round box.
        private AmmoDef Ballistics_Interior_Box
        {
            get
            {
                var ammo = Ballistics_Interior;
                ammo.AmmoMagazine = "AntiPersonnelTurret_Mag";
                ammo.AmmoRound = "Ballistics_Interior_Box";
                ammo.TerminalName = "5.56mm KE Box";
                return ammo;
            }
        }
    }
}