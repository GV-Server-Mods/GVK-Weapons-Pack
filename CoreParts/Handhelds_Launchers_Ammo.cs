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
        private AmmoDef Basic_Rocket => new AmmoDef
        {
            AmmoMagazine = "Missile200mm",
            AmmoRound = "Basic_Rocket",
            HybridRound = false,
            EnergyCost = 0.1f,
            BaseDamage = 1f,
            Health = 5,
            HardPointUsable = true,
            EnergyMagazineSize = 1,
            HeatModifier = -1f,
            Fragment = new FragmentDef
            {
                AmmoRound = "Rocket_Frag",
                Fragments = 30,
                Degrees = 90,
                DropVelocity = true,
            },
            DamageScales = new DamageScaleDef
            {
                MaxIntegrity = 0f,
                DamageVoxels = false,
                SelfDamage = false,
                HealthHitModifier = 0.5,
                VoxelHitModifier = 1,
                Characters = -1f,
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
                Shields = new ShieldDef
                {
                    Modifier = 1f,
                    Type = Default,
                    BypassModifier = -1f,
                },
                Deform = new DeformDef
                {
                    DeformType = HitBlock,
                    DeformDelay = 30,
                },
            },
            AreaOfDamage = new AreaOfDamageDef
            {
                EndOfLife = new EndOfLifeDef
                {
                    Enable = true,
                    Radius = 5f,
                    Damage = 500f,
                    Depth = 1f,
                    MaxAbsorb = 0f,
                    Falloff = Linear,
                    ArmOnlyOnHit = false,
                    MinArmingTime = 0,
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
                Guidance = None,
                TargetLossDegree = 180f,
                TargetLossTime = 0,
                MaxLifeTime = 1000,
                AccelPerSec = 2500,
                DesiredSpeed = 250,
                MaxTrajectory = 3000f,
            },
            AmmoGraphics = new GraphicDef
            {
                ModelName = "Models\\Weapons\\Projectile_Missile.mwm",
                VisualProbability = 1f,
                ShieldHitDraw = true,
                Particles = new AmmoParticleDef
                {
                    Ammo = new ParticleDef
                    {
                        Name = "Smoke_Missile",
                        Offset = Vector(x: 0, y: 0, z: 0),
                        Extras = new ParticleOptionDef
                        {
                            Scale = 1,
                        },
                    },
                },
                Lines = new LineDef
                {
                    ColorVariance = Random(start: 0.8f, end: 1.2f),
                    WidthVariance = Random(start: 0f, end: 0f),
                    Tracer = new TracerBaseDef
                    {
                        Enable = true,
                        Length = 0.01f,
                        Width = 0.01f,
                        Color = Color(red: 3, green: 2, blue: 1f, alpha: 1),
                        VisualFadeStart = 0,
                        VisualFadeEnd = 0,
                        Textures = new[] {
                            "WeaponLaser",
                        },
                        TextureMode = Normal,
                    },
                },
            },
            AmmoAudio = new AmmoAudioDef
            {
                TravelSound = "MissileFlightSound",
            },
        };
  
        private AmmoDef Advanced_Rocket_Launch => new AmmoDef
        {
            AmmoMagazine = "Missile200mm",
            AmmoRound = "Advanced_Rocket_Launch",
            EnergyCost = 0.1f,
            BaseDamage = 1f,
            Health = 5,
            BackKickForce = 0f,
            HardPointUsable = true,
            EnergyMagazineSize = 1,
			NoGridOrArmorScaling = true,
            Fragment = new FragmentDef
            {
                AmmoRound = "Advanced_Rocket",
                Fragments = 1,
                IgnoreArming = true,
            },

            Trajectory = new TrajectoryDef
            {
                Guidance = Smart,
                TargetLossDegree = 40f,
                TargetLossTime = 20,
                MaxLifeTime = 35,
                AccelPerSec = 60f,
                DesiredSpeed = 500,
                MaxTrajectory = 4000f,
                DeaccelTime = 0,
                GravityMultiplier = 0.5f,
                SpeedVariance = Random(start: 0, end: 0),
                RangeVariance = Random(start: 0, end: 0),
                MaxTrajectoryTime = 0,
                Smarts = new SmartsDef
                {
                    Inaccuracy = 0f,
                    Aggressiveness = 0f,
                    MaxLateralThrust = 0,
                    TrackingDelay = 30,
                    MaxChaseTime = 0,
                    OverideTarget = false,
                    CheckFutureIntersection = false,
                    MaxTargets = 1,
                    NoTargetExpire = false,
                    Roam = false,
                    KeepAliveAfterTargetLoss = true,
                    OffsetRatio = 0.05f,
                    OffsetTime = 60,
                },
            },
            AmmoGraphics = new GraphicDef
            {
                ModelName = "Models\\Weapons\\Projectile_Missile.mwm",
                VisualProbability = 1f,
                ShieldHitDraw = true,
                Lines = new LineDef
                {
                    ColorVariance = Random(start: 0.8f, end: 1.2f),
                    WidthVariance = Random(start: 0f, end: 0f),
                    Tracer = new TracerBaseDef
                    {
                        Enable = true,
                        Length = 0.01f,
                        Width = 0.01f,
                        Color = Color(red: 3, green: 2, blue: 1f, alpha: 1),
                        VisualFadeStart = 0,
                        VisualFadeEnd = 0,
                        Textures = new[] {
                            "WeaponLaser",
                        },
                        TextureMode = Normal,
                        Segmentation = new SegmentDef
                        {
                            Enable = false,
                            Textures = new[] {
                                "",
                            },
                            SegmentLength = 0f,
                            SegmentGap = 0f,
                            Speed = 1f,
                            Color = Color(red: 1, green: 2, blue: 2.5f, alpha: 1),
                            WidthMultiplier = 1f,
                            Reverse = false, 
                            UseLineVariance = true,
                            WidthVariance = Random(start: 0f, end: 0f),
                            ColorVariance = Random(start: 0f, end: 0f)
                        }
                    },
                },
            },
        };
      
        private AmmoDef Advanced_Rocket => new AmmoDef
        {
            AmmoMagazine = "Energy",
            AmmoRound = "Advanced_Rocket",
            EnergyCost = 0.1f,
            BaseDamage = 1f,
            Mass = 50f,
            Health = 5,
            EnergyMagazineSize = 1,
            Fragment = new FragmentDef
            {
                AmmoRound = "Rocket_Frag",
                Fragments = 30,
                Degrees = 270,
            },
            DamageScales = new DamageScaleDef
            {
                Characters = 1f,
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
                Shields = new ShieldDef
                {
                    Modifier = 1f,
                    Type = Default,
                    BypassModifier = -1f,
                },
                Deform = new DeformDef
                {
                    DeformType = HitBlock,
                    DeformDelay = 30,
                },
            },
            AreaOfDamage = new AreaOfDamageDef
            {
                EndOfLife = new EndOfLifeDef
                {
                    Enable = true,
                    Radius = 5f,
                    Damage = 500f,
                    Depth = 1f,
                    MaxAbsorb = 0f,
                    Falloff = Linear,
                    ArmOnlyOnHit = false,
                    MinArmingTime = 0,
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
                TargetLossDegree = 20f,
                TargetLossTime = 20,
                MaxLifeTime = 720,
                AccelPerSec = 100f,
                DesiredSpeed = 500,
                MaxTrajectory = 4000f,
                DeaccelTime = 0,
                GravityMultiplier = 0f,
                SpeedVariance = Random(start: 0, end: 0),
                RangeVariance = Random(start: 0, end: 0),
                MaxTrajectoryTime = 0,
                Smarts = new SmartsDef
                {
                    Inaccuracy = 0f,
                    Aggressiveness = 1f,
                    MaxLateralThrust = 1,
                    TrackingDelay = 15,
                    MaxChaseTime = 0,
                    OverideTarget = false,
                    CheckFutureIntersection = false,
                    MaxTargets = 1,
                    NoTargetExpire = false,
                    Roam = false,
                    KeepAliveAfterTargetLoss = true,
                    OffsetRatio = 0.5f,
                    OffsetTime = 30,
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
                        Start1Value = 250,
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
                        LeadRotateElevatePositionC = true,
                        TrajectoryRelativeToB = true,
                        ElevationRelativeToC = false,
                        AngleOffset = 0,
                        AngleVariance = Random(0, 0),
                        ElevationTolerance = 250,
                        TrackingDistance = 0,
                        DesiredElevation = 500,
                        StoredStartId = 0,
                        StoredEndId = 0,
                        StoredStartType = PositionA,
                        StoredEndType = Target,
                        LeadDistance = 100,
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
                ModelName = "Models\\Weapons\\Projectile_Missile.mwm",
                VisualProbability = 1f,
                ShieldHitDraw = true,
                Particles = new AmmoParticleDef
                {
                    Ammo = new ParticleDef
                    {
                        Name = "Smoke_Missile",
                        Offset = Vector(x: 0, y: 0, z: 0),
                        Extras = new ParticleOptionDef
                        {
                            Scale = 0.5f,
                        },
                    },
                },
                Lines = new LineDef
                {
                    ColorVariance = Random(start: 0.8f, end: 1.2f),
                    WidthVariance = Random(start: 0f, end: 0f),
                    Tracer = new TracerBaseDef
                    {
                        Enable = true,
                        Length = 0.01f,
                        Width = 0.01f,
                        Color = Color(red: 3, green: 2, blue: 1f, alpha: 1),
                        VisualFadeStart = 0,
                        VisualFadeEnd = 0,
                        Textures = new[] {
                            "WeaponLaser",
                        },
                        TextureMode = Normal,
                    },
                },
            },
			AmmoAudio = new AmmoAudioDef
            {
                TravelSound = "MissileFlightSound",
                ShotSound = "WepRocketLaunchShot",
            },
        };            

	    private AmmoDef Rocket_Frag => new AmmoDef
        {
            AmmoMagazine = "Energy",
            AmmoRound = "Rocket_Frag",
            BaseDamage = 100,
            EnergyMagazineSize = 1,
            Shape = new ShapeDef
            {
                Shape = LineShape,
                Diameter = .1,
            },
            DamageScales = new DamageScaleDef
            {
                Characters = 1f,
                FallOff = new FallOffDef
                {
                    Distance = 100f,
                    MinMultipler = 0.1f,
                },
                Grids = new GridSizeDef
                {
                    Large = 1f,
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
                Deform = new DeformDef
                {
                    DeformType = HitBlock,
                    DeformDelay = 30,
                },
            },

            Trajectory = new TrajectoryDef
            {
                Guidance = None,
                MaxLifeTime = 2,
                DesiredSpeed = 5000,
                MaxTrajectory = 15f,
            },
            AmmoGraphics = new GraphicDef
            {
                ModelName = "",
                VisualProbability = 1f,
                ShieldHitDraw = true,
                Particles = new AmmoParticleDef
                {
                    Hit = new ParticleDef
                    {
                        Name = "Hit_BasicAmmoSmall",
                        ApplyToShield = false,
                        Offset = Vector(x: double.MaxValue, y: double.MaxValue, z: double.MaxValue),
                        Extras = new ParticleOptionDef
                        {
                            Scale = 0.5f,
                            HitPlayChance = 0.5f,
                        },
                    },

                },
            },
        }; 
	}
}

