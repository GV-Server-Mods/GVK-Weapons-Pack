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
        private AmmoDef Missiles_Siege => new AmmoDef
        {
            AmmoMagazine = "Missiles_Siege",
            AmmoRound = "Missiles_Siege",
            TerminalName = "Longsword MIRV",
            BaseDamage = 1f,
            Mass = 500f,
            Health = 100,
            BackKickForce = 100f,
            HardPointUsable = true,
            NpcSafe = true,
            NoGridOrArmorScaling = false,
            Shape = new ShapeDef
            {
                Shape = LineShape,
                Diameter = 3 ,
            },
			Fragment = new FragmentDef 
			{
                AmmoRound = "Missiles_Siege_Fragment",
                Fragments = 10,
                Degrees = 20,
                Reverse = false,
                DropVelocity = true,
                Offset = 0f,
                Radial = 0f,
                MaxChildren = 10,
                IgnoreArming = true,
                FireSound = false,
                AdvOffset = Vector(x: 0, y: 0, z: 0),
                TimedSpawns = new TimedSpawnDef
                {
                    Enable = true,
                    Interval = 0,
                    StartTime = 0,
                    MaxSpawns = 1,
                    Proximity = 150,
                    ParentDies = true,
                    PointAtTarget = true,
                    PointType = Lead,
                    DirectAimCone = 0f,
                    GroupSize = 1,
                    GroupDelay = 1,
                },
            },
            DamageScales = new DamageScaleDef 
			{
                DamageVoxels = false,
                HealthHitModifier = 2,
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
                DamageType = new DamageTypes
                {
                    Base = Kinetic,
                    AreaEffect = Kinetic,
                    Detonation = Kinetic,
                    Shield = Kinetic,
                },
            },
            /*Trajectory = new TrajectoryDef 
			{
                Guidance = Smart, // None, Remote, TravelTo, Smart, DetectTravelTo, DetectSmart, DetectFixed
                MaxLifeTime = 2400, // 0 is disabled, Measured in game ticks (6 = 100ms, 60 = 1 seconds, etc..). time begins at 0 and time must EXCEED this value to trigger "time > maxValue". Please have a value for this, It stops Bad things.
                DesiredSpeed = 300, // voxel phasing if you go above 5100
                MaxTrajectory = 6000f, // Max Distance the projectile or beam can Travel.
                GravityMultiplier = 2f, // Gravity multiplier, influences the trajectory of the projectile, value greater than 0 to enable. Natural Gravity Only.
                SpeedVariance = Random(start: 20, end: 0), // subtracts value from DesiredSpeed. Be warned, you can make your projectile go backwards.
                RangeVariance = Random(start: 0, end: 0), // subtracts value from MaxTrajectory
                Smarts = new SmartsDef
                {
                    OverideTarget = false, // when set to true ammo picks its own target, does not use hardpoint's.
                    MaxTargets = 4, // Number of targets allowed before ending, 0 = unlimited
                    ScanRange = 1500, // 0 disables projectile screening, the max range that this projectile will be seen at by defending grids (adds this projectile to defenders lookup database). 
                    NoSteering = true, // this disables target follow and instead travel straight ahead (but will respect offsets).
                },
            },*/
            Trajectory = new TrajectoryDef 
			{
                Guidance = Smart,
                TargetLossDegree = 100f,
                TargetLossTime = 10,
				MaxLifeTime = 3600,
                AccelPerSec = 200f, // 30
                DesiredSpeed = 300, // 300
                MaxTrajectory = 6000f,
				TotalAcceleration = 0,
                Smarts = new SmartsDef
                {
                    SteeringLimit = 90, // advanced steering: the nose follows the flight path (WC 4da52ab); 90 keeps the full turn
                    Inaccuracy = 5f,
                    Aggressiveness = 2f,
                    MaxLateralThrust = 1f, // not read while SteeringLimit > 0; 1 = the season's unlimited turn
                    NavAcceleration = 0f,
                    TrackingDelay = 5, // 200
                    AccelClearance = false,
                    OverideTarget = false,
                    CheckFutureIntersection = false,
                    FutureIntersectionRange = 0,
                    MaxTargets = 3,
                    NoTargetExpire = false,
                    Roam = false,
                    KeepAliveAfterTargetLoss = true,
                    OffsetRatio = 0.05f,
                    OffsetTime = 120,
                    OffsetMinRange = 0,
                    ScanRange = 2000,
                    NoSteering = false,
                    MinTurnSpeed = 80, // m/s; steering from a standstill jerks the nose up to 40 degrees a tick
                    AltNavigation = true,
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
                ModelName = "\\Models\\AWE_Ammo\\AryxSabreMissile.mwm",
                VisualProbability = 1f,
                ShieldHitDraw = true,
                Particles = new AmmoParticleDef
                {
                    Ammo = new ParticleDef
                    {
                        Name = "Sabre_MissileSmokeTrail", //ShipWelderArc  Smoke_Missile  Archer_MissileSmokeTrail
                        Offset = Vector(x: 0, y: 0, z: 0f),
                        Extras = new ParticleOptionDef
                        {
                            Scale = 0.5f,
                        },
                    },
                    Hit = new ParticleDef
                    {
                        Name = "MD_HydraRocketExplosion", //MD_HydraRocketExplosion MD_InstallationExplosion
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
                    ColorVariance = Random(start: 0.8f, end: 1.2f),
					DropParentVelocity = true,
                    Tracer = new TracerBaseDef
                    {
                        Enable = true,
                        Length = 10f,
                        Width = 1f,
                        Color = Color(red: 50f, green: 50f, blue: 100, alpha: 1), 
                        Textures = new[] {"MD_MissileThrustFlame",},
                    },
                    Trail = new TrailDef
                    {
                        Enable = true,
                        Textures = new[] {"WeaponLaser",},
                        DecayTime = 120,
                        Color = Color(red: 1, green: 1, blue: 1, alpha: 1),
                        Back = false,
                        CustomWidth = 0,
                        UseWidthVariance = true,
                        UseColorFade = true,
                    },
                },
            },
            AmmoAudio = new AmmoAudioDef 
			{
				TravelSound = "MXA_Archer_Travel",
				HitSound = "HWR_LargeExplosion",
                ShotSound = "",
                ShieldHitSound = "",
                PlayerHitSound = "HWR_LargeExplosion",
                VoxelHitSound = "HWR_LargeExplosion",
                FloatingHitSound = "",
                HitPlayChance = 0.5f,
                HitPlayShield = true,
            },
        };	  

        private AmmoDef Missiles_Siege_Fragment => new AmmoDef
        {
            AmmoMagazine = "Energy",
            AmmoRound = "Missiles_Siege_Fragment",
            BaseDamage = 1f,
			EnergyCost = 0.1f,
			EnergyMagazineSize = 1,
            Mass = 200,
            Health = 10,
            HardPointUsable = false,
            NpcSafe = true,
            NoGridOrArmorScaling = true,
            HybridRound = false,
            BackKickForce = 0f,
            DecayPerShot = 0f,
            IgnoreWater = true,
            IgnoreVoxels = false,
            Shape = new ShapeDef
            {
                Shape = LineShape,
                Diameter = 2,
            },
            AreaOfDamage = new AreaOfDamageDef 
			{
                EndOfLife = new EndOfLifeDef
                {
                    Enable = true,
                    Radius = 5f,
                    Damage = 17000f,
                    Depth = 5f,
                    MaxAbsorb = 0f,
                    Falloff = Pooled,
                    ArmOnlyOnHit = false,
                    MinArmingTime = 0,
                    NoVisuals = false,
                    NoSound = true,
                    ParticleScale = 1,
                    CustomParticle = "MD_Explosion_AmmunitionSmall",
                    CustomSound = "DOK_MissileExplosion",
                    Shape = Diamond,
                }, 
            },
            Trajectory = new TrajectoryDef 
			{
                Guidance = None,
                MaxLifeTime = 240,
                AccelPerSec = 0,
                DesiredSpeed = 300,
                MaxTrajectory = 500f,
                SpeedVariance = Random(start: 50, end: 0),
                RangeVariance = Random(start: 50, end: 0),
			},
            AmmoGraphics = new GraphicDef 
			{
                ModelName = "",
                VisualProbability = 1f,
                ShieldHitDraw = true,
                Particles = new AmmoParticleDef
                {
                    Ammo = new ParticleDef
                    {
                        Name = "MD_BulletGlowBigBlue",
                        Offset = Vector(x: 0, y: 0, z: 0),
                        Extras = new ParticleOptionDef
                        {
                            Scale = 0.5f,
                        },
                    },
                },
                Lines = new LineDef
                {
                    ColorVariance = Random(start: 0f, end: 5f),
                    WidthVariance = Random(start: 0f, end: -0.25f),
					DropParentVelocity = true,
                    Tracer = new TracerBaseDef
                    {
                        Enable = true,
                        Length = 4f,
                        Width = 0.5f,
                        Color = Color(red: 50f, green: 50f, blue: 100, alpha: 1), 
                        Textures = new[] {"ProjectileTrailLine",},
                    },
                    Trail = new TrailDef
                    {
                        Enable = true,
                        Textures = new[] {
                            "WeaponLaser",
                        },
                        DecayTime = 40,
                        Color = Color(red: 1, green: 1, blue: 1, alpha: 1),
                        Back = false,
                        CustomWidth = 0,
                        UseWidthVariance = true,
                        UseColorFade = true,
                    },
                },
            },
            AmmoAudio = new AmmoAudioDef 
			{
                TravelSound = "",
				HitSound = "DOK_MissileExplosion",
                ShieldHitSound = "",
                PlayerHitSound = "DOK_MissileExplosion",
                VoxelHitSound = "DOK_MissileExplosion",
                FloatingHitSound = "",
                HitPlayChance = 1f,
                HitPlayShield = true,
            },
        };
    }
}