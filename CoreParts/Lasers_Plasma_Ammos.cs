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
        private AmmoDef Lasers_Plasma => new AmmoDef
        {
            AmmoMagazine = "Lasers_Plasma",
            AmmoRound = "Lasers_Plasma",
            TerminalName = "Plasma Charge",
            HybridRound = true,
            EnergyCost = 5865f,
            BaseDamage = 1f,
            Mass = 100f,
            Health = 0,
            HardPointUsable = true,
            NpcSafe = false,
            Shape = new ShapeDef
            {
                Shape = LineShape,
                Diameter = -1f,
            },
            NoGridOrArmorScaling = false,
            DamageScales = new DamageScaleDef 
			{
                MaxIntegrity = 0f,
                DamageVoxels = false,
                HealthHitModifier = 1,
                Characters = -1f,
                Grids = new GridSizeDef
                {
                    Large = -1f,
                    Small = 0.75f,
                },
                Armor = new ArmorDef
                {
                    Armor = -1f,
                    Light = 0.75f,
                    Heavy = -1f,
                    NonArmor = 0.20f,
                },
                DamageType = new DamageTypes
                {
                    Base = Energy,
                    AreaEffect = Energy,
                    Detonation = Energy,
                    Shield = Energy,
                },
				Custom = BlockScales(CockpitNerf),
            },
            AreaOfDamage = new AreaOfDamageDef 
			{
                EndOfLife = new EndOfLifeDef
                {
                    Enable = true,
                    Radius = 7f,
                    Damage = 80000f,
                    Depth = 0f,
                    MaxAbsorb = 5000f,
                    Falloff = Pooled,
                    ArmOnlyOnHit = false,
                    MinArmingTime = 0,
                    NoVisuals = false,
                    NoSound = false,
                    ParticleScale = 1f,
                    CustomParticle = "none",
                    CustomSound = "none",
                    Shape = Round,
                }, 
            },
            Trajectory = new TrajectoryDef 
			{
                Guidance = None,
                TargetLossDegree = 0f,
                TargetLossTime = 0,
                MaxLifeTime = 900,
                AccelPerSec = 0f,
                DesiredSpeed = 500,
                MaxTrajectory = 3000f,
			},
            AmmoGraphics = new GraphicDef 
			{
                ModelName = "",
                VisualProbability = 1f,
                ShieldHitDraw = false,
                Particles = new AmmoParticleDef
                {
                    Ammo = new ParticleDef
                    {
                        Name = "MD_PlasmaBall", //ShipWelderArc   RailGunTrail
                        Offset = Vector(x: 0, y: 0, z: 0),
                        Extras = new ParticleOptionDef
                        {
                            Scale = 1f,
                            HitPlayChance = 1f,
                            MaxDistance = 4000,
                        },
                    },
                    Hit = new ParticleDef
                    {
                        Name = "MD_PlasmaExplosion", //Explosion_AmmunitionLarge  Collision_Sparks  Explosion_Warhead_50 PlasmaLauncher_Hit
                        ApplyToShield = false,
                        Offset = Vector(x: double.MaxValue, y: double.MaxValue, z: double.MaxValue),
                        Extras = new ParticleOptionDef
                        {
                            Scale = 1,
                            HitPlayChance = 1f,
                            MaxDistance = 4000,
                        },
					},
                },
                Lines = new LineDef
                {
                    //ColorVariance = Random(start: -0.1f, end: 0.1f), // multiply the color by random values within range.
                    WidthVariance = Random(start: -0.5f, end: 0.5f),
					DropParentVelocity = true,
                    Tracer = new TracerBaseDef
                    {
                        Enable = true,
                        Length = 3f,
                        Width = 3f,
                        Color = Color(red: 20, green: 30, blue: 20f, alpha: 1),
                        Textures = new[] {"ProjectileTrailLine",},
                    },
                    Trail = new TrailDef
                    {
                        Enable = true,
						Textures = new[] {"WeaponTrail",},
                        DecayTime = 20,
                        Color = Color(red: 2f, green: 3f, blue: 2f, alpha: 0.5f),
                        Back = false,
                        CustomWidth = 1.5f,
                        UseWidthVariance = true,
                        UseColorFade = true,
                    },
                },
            },
            AmmoAudio = new AmmoAudioDef 
			{
                TravelSound = "",
                HitSound = "PlasmaLauncher_Hit",
                ShotSound = "",
                ShieldHitSound = "",
                PlayerHitSound = "",
                VoxelHitSound = "",
                FloatingHitSound = "",
                HitPlayChance = 1f,
                HitPlayShield = true,
            },
        };

    }
}
