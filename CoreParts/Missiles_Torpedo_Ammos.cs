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
using static Scripts.Structure.WeaponDefinition.AmmoDef.GraphicDef.AdvBillboardsDef;
using static VRageRender.MyBillboard.BlendTypeEnum;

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
                    SteeringLimit = 90, // advanced steering: the nose follows the flight path (WC 4da52ab); 90 keeps the full turn
                    Inaccuracy = 0f,
                    Aggressiveness = 3f,
                    MaxLateralThrust = 0.5f, // not read while SteeringLimit > 0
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
                    MinTurnSpeed = 50, // m/s; at 50 m/s² thrust the path bends at most about 1 degree a tick here, so no launch jerk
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
                        Name = "MD_HarpoonFlameLight", // blue copy of the Griffin's flame light; plays while the torpedo is on screen
                        Offset = Vector(x: 0, y: 0, z: 3f), // just behind the nozzle (Keen's Torpedo_Heavy runs z -2.4 to +2.4, +Z = back)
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
                        Enable = false, // replaced by AdvancedLines: a tracer starts at the model's centre and runs through the body
                        Length = 20f,
                        Width = 0.6f,
                        Color = Color(red: 9f, green: 21f, blue: 30f, alpha: 1f),
                        FactionColor = DontUse,
						AlwaysDraw = false,
                        Textures = new[] {"MD_MissileThrustFlame",},
                    },
                    Trail = new TrailDef
                    {
                        Enable = false, // replaced by AdvancedLines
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
                AdvancedLines = new AdvBillboardsDef // the Griffin's flame and smoke (Source/GriffinPlume), flame about 2.2x the Griffin's for the torpedo and colored blue; the nozzle is at z 2.4 (+Z = back)
                {
                    Enable = true,
                    UseModelRotation = true,
                    AdvLines = new[]
                    {
                        new Line // outer flame: blue plume that tapers to a point; Materials steps one entry per tick, so 4 frames at 2 ticks each
                        {
                            P0 = Vector(x: 0f, y: 0f, z: 2.45f),
                            P1 = Vector(x: 0f, y: 0f, z: 11.05f),
                            P1RandomOffset = 0f, // no tip wobble (owner, 2026-12-21)
                            Color = Color(red: 7f, green: 16f, blue: 24f, alpha: 1f), // kept below the core so the diamonds stand out
                            FactionColor = DontUse,
                            BlendType = Standard,
                            Materials = new[] { "MD_GriffinPlume_0", "MD_GriffinPlume_0", "MD_GriffinPlume_1", "MD_GriffinPlume_1", "MD_GriffinPlume_2", "MD_GriffinPlume_2", "MD_GriffinPlume_3", "MD_GriffinPlume_3", },
                            Width = 0.65f, // half the plume's widest point; the nozzle end is a third of it
                            TimeRendered = 1,
                            AccelerationSizeMultiplier = 1f,
                        },
                        new Line // core: white-cyan shock diamonds; no tip jitter so the diamonds stay put
                        {
                            P0 = Vector(x: 0f, y: 0f, z: 2.45f),
                            P1 = Vector(x: 0f, y: 0f, z: 8.05f),
                            Color = Color(red: 24f, green: 34f, blue: 40f, alpha: 1f),
                            FactionColor = DontUse,
                            BlendType = Standard,
                            Materials = new[] { "MD_GriffinShockCore_0", "MD_GriffinShockCore_0", "MD_GriffinShockCore_1", "MD_GriffinShockCore_1", "MD_GriffinShockCore_2", "MD_GriffinShockCore_2", "MD_GriffinShockCore_3", "MD_GriffinShockCore_3", },
                            Width = 0.47f,
                            TimeRendered = 1,
                            AccelerationSizeMultiplier = 1f,
                        },
                        new Line // smoke lead-in: fades in and widens from the nozzle to the trail's start, hiding the trail's hard square end; Color and Width match the trail. WeaponCore has no age gate for lines, so at launch it draws behind the launcher too: kept short (4 m) for that
                        {
                            P0 = Vector(x: 0f, y: 0f, z: 2.6f),
                            P1 = Vector(x: 0f, y: 0f, z: 6.6f),
                            Color = Color(red: 0.2f, green: 0.5f, blue: 1f, alpha: 0.6f), // blue glow, the trail's colour. RGB is fixed light, so it reads dark by day and bright by night (eye adaptation); alpha 0.6 lets the sky through by day
                            FactionColor = DontUse,
                            BlendType = Standard,
                            Materials = new[] { "MD_GriffinSmokeLeadIn", },
                            Width = 1f,
                            TimeRendered = 1,
                            AccelerationSizeMultiplier = 1f,
                        },
                    },
                    AdvTrails = new[]
                    {
                        new Trail // glowing blue smoke (5 s, fades), starting where the lead-in reaches full width; RGB above 1 glows
                        {
                            P0 = Vector(x: 0f, y: 0f, z: 6.6f),
                            Color = Color(red: 0.2f, green: 0.5f, blue: 1f, alpha: 0.6f),
                            FactionColor = DontUse,
                            BlendType = Standard,
                            Materials = FadeIn(start: SlowStart, every: 4, flight: 3600),
                            Width = 1f,
                            WidthFade = false,
                            ColorFade = true,
                            DelayBetweenSpawns = 3, // it leaves slowly: at 1 the fade-in would be only 1 m long
                            TimeRendered = 300,
                        },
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
	}
}
