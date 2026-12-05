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
        private AmmoDef Torpedo_Heavy => new AmmoDef
        {
            AmmoMagazine = "Torpedo_Heavy",
            AmmoRound = "Torpedo_Heavy",
            TerminalName = "Harpoon HE",
            BaseDamage = 100f,
            Mass = 200f,
            Health = 150,
            HardPointUsable = true,
			NpcSafe = true,
			NoGridOrArmorScaling = false,
			Sync = Common_Ammos_Synchronize_Full,
            DamageScales = new DamageScaleDef 
			{
                DamageVoxels = false,
                HealthHitModifier = 10,
                Grids = new GridSizeDef
                {
                    Large = -1f,
                    Small = -1f,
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
                    Radius = 25f,
                    Damage = 1500000f, //150000f
                    Depth = 25f,
                    MaxAbsorb = 0f,
                    Falloff = Pooled,
                    ArmOnlyOnHit = false,
                    MinArmingTime = 120,
                    NoVisuals = false,
                    NoSound = false,
                    ParticleScale = 1,
                    CustomParticle = "",
                    CustomSound = "",
                    Shape = Diamond,
                }, 
            },
            Trajectory = new TrajectoryDef 
			{
                Guidance = Smart,
                TargetLossDegree = 100f,
                TargetLossTime = 3,
				MaxLifeTime = 3600,
                AccelPerSec = 50f, // 30
                DesiredSpeed = 200, // 300
                MaxTrajectory = 3500f,
				TotalAcceleration = 0,
                Smarts = new SmartsDef
                {
                    SteeringLimit = 0,
                    Inaccuracy = 0f,
                    Aggressiveness = 3f,
                    MaxLateralThrust = 0.5f,
                    NavAcceleration = 3f,
                    TrackingDelay = 100, // 200
                    AccelClearance = false,
                    OverideTarget = false,
                    CheckFutureIntersection = false,
                    FutureIntersectionRange = 0,
                    MaxTargets = 3,
                    NoTargetExpire = false,
                    Roam = true,
                    KeepAliveAfterTargetLoss = true,
                    ScanRange = 2000,
                    NoSteering = false,
                    MinTurnSpeed = 50,
                    AltNavigation = false,
                },
				Approaches = new []
                {
                    new ApproachDef
                    {
                        RestartCondition = Wait,
                        Operators = StartAnd_EndOr,
                        CanExpireOnceStarted = true,
                        ForceRestart = false,

                        StartCondition1 = DesiredElevation,
                        StartCondition2 = Ignore, 
                        EndCondition1 = DistanceFromPositionC, // Might need a restart list so it doesnt keep looping in this approach
                        EndCondition2 = DistanceToPositionB,
                        EndCondition3 = Ignore,
                        Start1Value = 100,
                        Start2Value = 0,
                        End1Value = 600, 
                        End2Value = 100,
                        End3Value = 100, 
                        StartEvent = DoNothing, 
                        EndEvent = DoNothing,  
                        

                        Forward = ForwardTargetDirection,
                        Up = UpRelativeToGravity,
                        PositionB = Surface,
                        PositionC = Target, 
                        Elevation = Surface, 
                        
                        AdjustForward = true,
                        AdjustUp = true,
                        AdjustPositionB = true,
                        AdjustPositionC = true,
                        LeadRotateElevatePositionB = true,
                        LeadRotateElevatePositionC = false,
                        TrajectoryRelativeToB = true,
                        ElevationRelativeToC = false,
                        AngleOffset = 0,
                        AngleVariance = Random(0, 0),
                        ElevationTolerance = 100,
                        TrackingDistance = 0,
                        DesiredElevation = 200,
                        StoredStartId = 0,
                        StoredEndId = 0,
                        StoredStartType = PositionA,
                        StoredEndType = Target,
                        LeadDistance = 50,
                        PushLeadByTravelDistance = false,

                        AccelMulti = 1f,
                        DeAccelMulti = 0,
                        TotalAccelMulti = 0,
                        SpeedCapMulti = 1,

                        Orbit = false,
                        OrbitRadius = 0,
                        OffsetMinRadius = 0,
                        OffsetMaxRadius = 0,
                        OffsetTime = 0,
                        
                        NoTimedSpawns = false,
                        DisableAvoidance = false,
                        IgnoreAntiSmart = false,
                        HeatRefund = 0,
                        ReloadRefund = false,
                        ToggleIngoreVoxels = false,
                        SelfAvoidance = false,
                        TargetAvoidance = false,
                        SelfPhasing = false,
                        SwapNavigationType = false,
                        AlternateParticle = new ParticleDef
                        {
                            Name = "", 
                            Offset = Vector(x: 0, y: 0, z: 0),
                            DisableCameraCulling = true,
                            Extras = new ParticleOptionDef
                            {
                                Scale = 1,
                            },
                        },
                        StartParticle = new ParticleDef
                        {
                            Name = "",
                            Offset = Vector(x: 0, y: 0, z: 0),
                            DisableCameraCulling = true,
                            Extras = new ParticleOptionDef
                            {
                                Scale = 1,
                            },
                        },
                        AlternateModel = "",
                        AlternateSound = "",
                        ModelRotateTime = 0,
                    },

                },
			},
            AmmoGraphics = new GraphicDef 
			{
                ModelName = "Models\\Weapons\\Torpedo_Heavy.mwm", // No leading backslash: WeaponCore loads Keen's model from the game content.
                VisualProbability = 1f,
                ShieldHitDraw = false,
                Particles = new AmmoParticleDef
                {
                    Ammo = new ParticleDef
                    {
                        Name = "MD_BulletGlowBigBlue",
                        Offset = Vector(x: 0, y: 0, z: 0),
                        Extras = new ParticleOptionDef
                        {
                            Scale = 1,
                        },
                    },
                    Hit = new ParticleDef
                    {
                        Name = "MD_TorpedoSlowBlast",
                        ApplyToShield = false,
                        Offset = Vector(x: 0, y: 0, z: 0),
                        Extras = new ParticleOptionDef
                        {
                            Scale = 1,
                            HitPlayChance = 1f,
                            MaxDistance = 3000, // unset = WC culls hit particles past 600 m
                        },
                    },
                },
                Lines = new LineDef
                {
                    WidthVariance = Random(start: -0.4f, end: 0.2f),
					DropParentVelocity = true,
                    Tracer = new TracerBaseDef
                    {
                        Enable = true,
                        Length = 20f,
                        Width = 0.6f,
                        Color = Color(red: 9f, green: 21f, blue: 30f, alpha: 1f),
                        FactionColor = DontUse,
						AlwaysDraw = false,
                        Textures = new[] {"MD_MissileThrustFlame",},
                    },
                    Trail = new TrailDef
                    {
                        Enable = true,
						AlwaysDraw = true,
						Textures = new[] {"WeaponTrail",},
                        DecayTime = 300,
                        Color = Color(red: 1, green: 1, blue: 1, alpha: 1f),
                        Back = false,
                        CustomWidth = 1,
                        UseWidthVariance = false,
                        UseColorFade = true,
                    },
                },
            },
            AmmoAudio = new AmmoAudioDef 
			{
                TravelSound = "MXA_Archer_Travel",
                HitSound = "HWR_FireyExplosion",
                ShotSound = "",
                ShieldHitSound = "",
                PlayerHitSound = "",
                VoxelHitSound = "",
                FloatingHitSound = "",
                HitPlayChance = 1f,
                HitPlayShield = true,
            },
        };

        private AmmoDef Missiles_Torpedo_Fragment => new AmmoDef
        {
            AmmoMagazine = "Energy",
            AmmoRound = "Missiles_Torpedo_Fragment",
            HybridRound = false,
            EnergyCost = 0.1f,
            BaseDamage = 1f,
            Mass = 1f,
            Health = 0,
            HardPointUsable = false,
            EnergyMagazineSize = 1,
            IgnoreVoxels = true,
			NpcSafe = true,
            NoGridOrArmorScaling = true,
            Sync = new SynchronizeDef
            {
                Full = false,
                PointDefense = false,
                OnHitDeath = false,
            },            						
            Ewar = new EwarDef
            {
                Enable = true,
                Type = Offense,
                Mode = Effect,
                Strength = 100000f,
                Radius = 100f,
                Duration = 2400,
                StackDuration = false,
                Depletable = false,
                MaxStacks = 0,
                NoHitParticle = false,
                Force = new PushPullDef
                {
                    ForceFrom = ProjectileLastPosition,
                    ForceTo = HitPosition,
                    Position = TargetCenterOfMass,
                    DisableRelativeMass = false,
                    TractorRange = 0,
                    ShooterFeelsForce = false,
                },
                Field = new FieldDef
                {
                    Interval = 0,
                    PulseChance = 0,
                    GrowTime = 0,
                    HideModel = false,
                    ShowParticle = true,
                    TriggerRange = 250f,
                    Particle = new ParticleDef
                    {
                        Name = "",
                        Extras = new ParticleOptionDef
                        {
                            Scale = 10,
                        },
                    },
                },
            },
            Beams = new BeamDef
            {
                Enable = true,
                VirtualBeams = false,
                ConvergeBeams = false,
                RotateRealBeam = false,
                OneParticle = true,
				FakeVoxelHitTicks = 0,
            },
            Trajectory = new TrajectoryDef
            {
                Guidance = None,
                MaxLifeTime = 900,
                DesiredSpeed = 500,
                MaxTrajectory = 200f,
            },
            AmmoGraphics = new GraphicDef
            {
                ModelName = "",
                VisualProbability = 1f,
                Particles = new AmmoParticleDef
                {
                    Ammo = new ParticleDef
                    {
                        Name = "EMP_Field_Lightning",
                        Offset = Vector(x: 0, y: 0, z: 0),
                        Extras = new ParticleOptionDef
                        {
                            Scale = 10,
                        },
                    },
                    Hit = new ParticleDef
                    {
                        Name = "EMP_Field_Lightning",
                        ApplyToShield = false,
                        Offset = Vector(x: 0, y: 0, z: 0),
                        Extras = new ParticleOptionDef
                        {
                            Scale = 10,
                            HitPlayChance = 1f,
                            MaxDistance = 3000, // unset = WC culls hit particles past 600 m
                        },
                    },
                },
                Lines = new LineDef
                {
                    Tracer = new TracerBaseDef
                    {
                        Enable = true,
                        Length = 5f,
                        Width = 0.01f,
                        Color = Color(red: 1, green: 1, blue: 1f, alpha: 0.01f),
                        Textures = new[] {"WeaponLaser",},
                    },
                },
            },
        };
	}
}
