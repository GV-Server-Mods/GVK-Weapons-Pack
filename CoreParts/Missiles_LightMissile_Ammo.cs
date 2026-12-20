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
        private AmmoDef Missiles_Missile => new AmmoDef
        {
            AmmoMagazine = "Missiles_Missile",
            AmmoRound = "Griffin HE",
            TerminalName = "Griffin HE (Drunk)",
            BaseDamage = 1f,
            Mass = 200f,
            Health = 1.25f,
            BackKickForce = 50f,
            HardPointUsable = true,
            NpcSafe = true,
            NoGridOrArmorScaling = false,
            Shape = new ShapeDef
            {
                Shape = LineShape,
                Diameter = 2f,
            },
			DamageScales = new DamageScaleDef 
			{
                DamageVoxels = false,
                HealthHitModifier = 0.5,
                Characters = -1f,
                Grids = new GridSizeDef
                {
                    Large = -1f,
                    Small = 0.75f,
                },
                Armor = new ArmorDef
                {
                    Armor = -1f,
                    Light = -1f,
                    Heavy = -1f,
                    NonArmor = -1f,
                },
				DamageType = new DamageTypes
				{
					Base = Kinetic,
					AreaEffect = Energy,
					Detonation = Energy,
					Shield = Energy,
                },
            },
            AreaOfDamage = new AreaOfDamageDef 
			{
                EndOfLife = new EndOfLifeDef
                {
                    Enable = true,
                    Radius = 4f,
                    Damage = 12000f,
                    Depth = 4f,
                    MaxAbsorb = 0f,
                    Falloff = Pooled,
                    ArmOnlyOnHit = true,
                    MinArmingTime = 30,
                    NoVisuals = false,
                    NoSound = false,
                    ParticleScale = 1,
                    CustomParticle = "particleName",
                    CustomSound = "soundName",
                    Shape = Diamond,
                },
            },
            Trajectory = new TrajectoryDef 
			{
                Guidance = Smart,
                TargetLossDegree = 90f,
                TargetLossTime = 30,
                MaxLifeTime = 1200,
                AccelPerSec = 300f,
                DesiredSpeed = 450,
                MaxTrajectory = 2800f,
                SpeedVariance = Random(start: 0, end: 20),
                RangeVariance = Random(start: 0, end: 100),
				TotalAcceleration = 0,
				Smarts = new SmartsDef
                {
                    SteeringLimit = 90, // advanced steering: the nose follows the flight path (WC edc89ad); below 90 the weave eats the turn
                    Inaccuracy = 15f,
                    Aggressiveness = 3f,
                    MaxLateralThrust = 0.08, // not read while SteeringLimit > 0
                    NavAcceleration = 0,
                    TrackingDelay = 20,
                    AccelClearance = false,
                    MaxChaseTime = 0,
                    OverideTarget = false,
                    CheckFutureIntersection = false,
                    FutureIntersectionRange = 0,
                    MaxTargets = 1,
                    NoTargetExpire = false,
                    Roam = false,
                    KeepAliveAfterTargetLoss = true,
                    OffsetRatio = 0.75f,
                    OffsetTime = 20,
                    OffsetMinRange = 350,
                    FocusOnly = false,
                    FocusEviction = false,
                    ScanRange = 2000,
                    NoSteering = false,
                    MinTurnSpeed = 100,
                    NoTargetApproach = false,
                    AltNavigation = true,
                },
            },
            AmmoGraphics = new GraphicDef 
			{
                ModelName = "\\Models\\Cubes\\Large\\HWK_QuadMissileLauncher_Projectile.mwm",
                VisualProbability = 1f,
                Particles = new AmmoParticleDef
                {
					Ammo = new ParticleDef
                    {
                        Name = "", // MD_GriffinTrailSmoke
                        Offset = Vector(x: 0, y: 0, z: 0f),
						DisableCameraCulling = false,
                        Extras = new ParticleOptionDef
                        {
                            Scale = 0.5f,
                        },
                    },
                    Hit = new ParticleDef
                    {
                        Name = "MD_ArcherExplosion", //MXA_MissileExplosion
                        Offset = Vector(x: double.MaxValue, y: double.MaxValue, z: double.MaxValue),
						DisableCameraCulling = false,
                        Extras = new ParticleOptionDef
                        {
                            Scale = 1f,
                            HitPlayChance = 1f,
                            MaxDistance = 1500, // unset = WC culls hit particles past 600 m
                        },
                    },
                },
                Lines = new LineDef
                {
                    ColorVariance = Random(start: 0f, end: 5f),
                    WidthVariance = Random(start: -0.1f, end: 0.1f),
					DropParentVelocity = true,
                    Tracer = new TracerBaseDef
                    {
                        Enable = true,
                        Length = 10f,
                        Width = 0.3f,
                        Color = Color(red: 30f, green: 6f, blue: 1.5f, alpha: 1f),
						AlwaysDraw = false,
                        Textures = new[] {"MD_MissileThrustFlame",},
                    },
                    Trail = new TrailDef
                    {
                        Enable = true,
						AlwaysDraw = false,
						Textures = new[] {"WeaponTrail",},
                        DecayTime = 60,
                        Color = Color(red: 0.1f, green: 0.075f, blue: 0.075f, alpha: 0.75f),
                        Back = false,
                        CustomWidth = 1.5f,
                        UseWidthVariance = false,
                        UseColorFade = true,
                    },
                },
            },
            AmmoAudio = new AmmoAudioDef 
			{
                TravelSound = "MXA_Archer_Travel",
                HitSound = "HWR_SmallExplosion",
                ShieldHitSound = "",
                PlayerHitSound = "",
                VoxelHitSound = "",
                FloatingHitSound = "",
                HitPlayChance = 1f,
                HitPlayShield = true,
            },			
        };

        private AmmoDef Missiles_Missile_Straight
        {
            get
            {
                var missile = Missiles_Missile;
                missile.AmmoRound = "Griffin HE Straight";
                missile.TerminalName = "Griffin HE (Straight)";
                missile.Health = 1f;
                missile.Trajectory.AccelPerSec = 225f;
                missile.Trajectory.Smarts.Inaccuracy = 2f;
                missile.Trajectory.Smarts.Aggressiveness = 4f;
                missile.Trajectory.Smarts.MaxLateralThrust = 0.05;
                missile.Trajectory.Smarts.OffsetRatio = 0f;
                missile.Trajectory.Smarts.OffsetTime = 0;
                missile.Trajectory.Smarts.OffsetMinRange = 0;
                return missile;
            }
        }

        /*private AmmoDef Missiles_Missile_NPC
        {
            get
            {
                var missile = Missiles_Missile;
                missile.AmmoRound = "Missiles_Missile_NPC";
                missile.Trajectory.Smarts.OverideTarget = true;
                return missile;
            }
        }*/
    }
}