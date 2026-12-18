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
        private AmmoDef Ballistics_HeavyCannon => new AmmoDef
        {
            AmmoMagazine = "Ballistics_HeavyCannon",
            AmmoRound = "Ballistics_HeavyCannon",
            TerminalName = "305mm APHE",
            BaseDamage = 10000f,
            Mass = 2000f,
            BackKickForce = 1500000f,
            HardPointUsable = true,
            NpcSafe = true,
            NoGridOrArmorScaling = false,
            Sync = new SynchronizeDef
            {
                Full = false,
                PointDefense = false,
                OnHitDeath = false,
            },
            DamageScales = new DamageScaleDef 
			{
                DamageVoxels = false,
                HealthHitModifier = 5,
				Characters = 0.0000001f,
                Grids = new GridSizeDef
                {
                    Large = -1f,
                    Small = 0.75f,
                },
                Armor = new ArmorDef
                {
                    Armor = -1f,
                    Light = -1f,
                    Heavy = 2f,
                    NonArmor = -1f,
                },
                DamageType = new DamageTypes
                {
                    Base = Kinetic,
                    AreaEffect = Kinetic,
                    Detonation = Kinetic,
                    Shield = Kinetic,
                },
                Custom = BlockScales(CockpitNerf),
            },
            AreaOfDamage = new AreaOfDamageDef
            {
                EndOfLife = new EndOfLifeDef 
                {
                    Enable = true,
                    Radius = 5f,
                    Damage = 70000f,
                    Depth = 5f,
                    MaxAbsorb = 0f,
                    Falloff = Pooled,
                    ArmOnlyOnHit = true,
                    MinArmingTime = 0,
                    NoVisuals = false,
                    NoSound = false,
                    ParticleScale = 1,
                    CustomParticle = "none",
                    CustomSound = "none",
                    Shape = Diamond,
                }, 
            },
            Trajectory = new TrajectoryDef 
			{
                MaxLifeTime = 3600,
                DesiredSpeed = 600f,
                MaxTrajectory = 3300f,
                SpeedVariance = Random(start: 0, end: 20),
                RangeVariance = Random(start: 0, end: 100),
            },
			AmmoGraphics = new GraphicDef
			{
                ModelName = "\\Models\\GVK_Ammo\\GVK_HeavyCannonProjectile.mwm", // the shell without its cartridge
                VisualProbability = 1f,
                Particles = new AmmoParticleDef
                {
                    Ammo = new ParticleDef
                    {
                        Name = "MD_BulletGlowMedRed",
                        Offset = Vector(x: 0, y: 0, z: 0),
                        Extras = new ParticleOptionDef
                        {
                            Scale = 2,
                        },
                    },
                    Hit = new ParticleDef
                    {
                        Name = "MD_480_Hit", //Explosion_AmmunitionLarge  Collision_Sparks  Explosion_Warhead_50
                        Offset = Vector(x: double.MaxValue, y: double.MaxValue, z: double.MaxValue),
                        Extras = new ParticleOptionDef
                        {
                            Scale = 2f,
                            HitPlayChance = 1f,
                            MaxDistance = 3000, // unset = WC culls hit particles past 600 m
                        },
                    },
                },
                Lines = new LineDef
                {
                    ColorVariance = Random(start: 0f, end: 2f),
                    DropParentVelocity = true,
                    Tracer = new TracerBaseDef
                    {
                        Enable = true,
                        Length = 30f,
                        Width = 0.5f,
                        Color = Color(red: 60, green: 10, blue: 12, alpha: 1),
                        Textures = new[] {"MD_BallisticTracer",},
                    },
                    Trail = new TrailDef
                    {
                        Enable = true,
						Textures = new[] {"WeaponTrail",},
                        DecayTime = 120,
                        Color = Color(red: 1, green: 1, blue: 1, alpha: 1),
						CustomWidth = 1.5f,
                        UseColorFade = true,
                    },
                },
            },
			AmmoAudio = new AmmoAudioDef 
			{
                TravelSound = "MD_Artillary_shell_fly",
                HitSound = "HWR_LargeExplosion",
                PlayerHitSound = "HWR_LargeExplosion",
                VoxelHitSound = "HWR_LargeExplosion",
                FloatingHitSound = "",
                HitPlayChance = 1f,
                HitPlayShield = true,
            },
        };

        private AmmoDef Ballistics_HeavyCannon_Odin
        {
            get
            {
                var missile = Ballistics_HeavyCannon;
                missile.AmmoRound = "Ballistics_HeavyCannon_Odin";
                missile.Trajectory.MaxTrajectory = 4300f;
                return missile;
            }
        }
    }
}