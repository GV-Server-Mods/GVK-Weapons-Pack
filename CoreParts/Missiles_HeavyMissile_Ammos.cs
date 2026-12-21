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
        private AmmoDef Missiles_HeavyMissile => new AmmoDef
        {
            AmmoMagazine = "Missiles_HeavyMissile",
            AmmoRound = "Missiles_HeavyMissile",
            TerminalName = "Tuukka HE",
            BaseDamage = 1f,
            Mass = 400f,
            Health = 15,
            HardPointUsable = true,
            NpcSafe = true,
            NoGridOrArmorScaling = false,
            Shape = new ShapeDef
            {
                Shape = LineShape,
                Diameter = 5,
            },
            DamageScales = new DamageScaleDef 
			{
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
                    Radius = 6f,
                    Damage = 30000f,
                    Depth = 5f,
                    MaxAbsorb = 0f,
                    Falloff = Pooled,
                    ArmOnlyOnHit = false,
                    MinArmingTime = 60,
                    NoVisuals = false,
                    NoSound = false,
                    ParticleScale = 1,
                    CustomParticle = "Explosion_AmmunitionMedium",
                    CustomSound = "DOK_MissileExplosion",
                    Shape = Diamond,
                }, 
            },
            /*Trajectory = new TrajectoryDef 
			{
                Guidance = None, // None, TravelTo, Smart, DetectTravelTo, DetectSmart, DetectFixed
                MaxLifeTime = 900, // 0 is disabled, Measured in game ticks (6 = 100ms, 60 = 1 seconds, etc..). time begins at 0 and time must EXCEED this value to trigger "time > maxValue". Please have a value for this, It stops Bad things.
                AccelPerSec = 0, // Meters Per Second. This is the spawning Speed of the Projectile, and used by turning.
                DesiredSpeed = 270, // voxel phasing if you go above 5100
                MaxTrajectory = 4000f, // Max Distance the projectile or beam can Travel.
                GravityMultiplier = 0.75f, // Gravity multiplier, influences the trajectory of the projectile, value greater than 0 to enable. Natural Gravity Only.
                SpeedVariance = Random(start: 0, end: 0), // subtracts value from DesiredSpeed. Be warned, you can make your projectile go backwards.
                RangeVariance = Random(start: 0, end: 0), // subtracts value from MaxTrajectory, !!!!Doesnt work if start and end are equal!!!
				Smarts = new SmartsDef
                {
                    ScanRange = 1500, // 0 disables projectile screening, the max range that this projectile will be seen at by defending grids (adds this projectile to defenders lookup database). 
                    NoSteering = true, // this disables target follow and instead travel straight ahead (but will respect offsets).
				},
			},*/
            Trajectory = new TrajectoryDef 
			{
                Guidance = Smart,
                TargetLossDegree = 100f,
                TargetLossTime = 3,
				MaxLifeTime = 3600,
                AccelPerSec = 200f, // 30
                DesiredSpeed = 250, // 300
                MaxTrajectory = 4000f,
				TotalAcceleration = 0,
                Smarts = new SmartsDef
                {
                    SteeringLimit = 90, // advanced steering: the nose follows the flight path (WC edc89ad); 90 keeps the full turn
                    Inaccuracy = 5f,
                    Aggressiveness = 2f,
                    MaxLateralThrust = 0.15f, // not read while SteeringLimit > 0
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
                    OffsetRatio = 0.1f,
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
                ModelName = "\\Models\\Cubes\\Large\\missileBattery01\\mediumMissile01_model.mwm",
                VisualProbability = 1f,
                Decals = new DecalDef
                {
                    MaxAge = 7200,
                    Map = new[]
                    {
                        new TextureMapDef
                        {
                            HitMaterial = "Metal",
                            DecalMaterial = "Missile",
                        },
                        new TextureMapDef
                        {
                            HitMaterial = "Glass",
                            DecalMaterial = "Missile",
                        },
						new TextureMapDef
                        {
                            HitMaterial = "Soil",
                            DecalMaterial = "Missile",
                        },
						new TextureMapDef
                        {
                            HitMaterial = "Wood",
                            DecalMaterial = "Missile",
                        },
						new TextureMapDef
                        {
                            HitMaterial = "GlassOpaque",
                            DecalMaterial = "Missile",
                        },
						new TextureMapDef
                        {
                            HitMaterial = "Stone",
                            DecalMaterial = "Missile",
                        },
						new TextureMapDef
						{
                            HitMaterial = "Rock",
                            DecalMaterial = "Missile",
                        },
						new TextureMapDef
						{
                            HitMaterial = "Ice",
                            DecalMaterial = "Missile",
                        },
						new TextureMapDef
						{
                            HitMaterial = "Soil",
                            DecalMaterial = "Missile",
                        },
                    },
                },
                Particles = new AmmoParticleDef
                {
                    Ammo = new ParticleDef
                    {
                        Name = "MD_HeavyMissileSmoke", //MD_BulletGlowMedRed
                        Offset = Vector(x: 0, y: 0, z: 0f),
                        DisableCameraCulling = true, // keep playing off screen: WeaponCore otherwise stops the effect when the missile leaves view, wiping the smoke already drawn (AvShot.cs 352-357)
                        Extras = new ParticleOptionDef
                        {
                            Scale = 0.5f,
                        },
                    },
                },
                Lines = new LineDef
                {
                    ColorVariance = Random(start: 0.5f, end: 2f),
                    WidthVariance = Random(start: -0.02f, end: 0.02f),
					DropParentVelocity = true,
                    Tracer = new TracerBaseDef
                    {
                        Enable = false,
                        Length = 10f,
                        Width = 0.2f,
                        Color = Color(red: 10, green: 9, blue: 7f, alpha: 0.5f),
						AlwaysDraw = true,
                        Textures = new[] {"MD_MissileThrustFlame",},
                    },
                    Trail = new TrailDef
                    {
                        Enable = false,
						AlwaysDraw = true, 
						Textures = new[] {"WeaponTrail",},
                        DecayTime = 150,
                        Color = Color(red: 1.75f, green: 1.75f, blue: 1.75f, alpha: 1f),
                        Back = false,
                        CustomWidth = 0.5f,
                        UseWidthVariance = false,
                        UseColorFade = true,
                    },
                },
                AdvancedLines = new AdvBillboardsDef // flame from the nozzle; the model runs -2.48 to +2.53 m (+Z = back). The particle keeps the launch smoke, trail smoke and light; its trail puffs no longer glow as flame
                {
                    Enable = true,
                    UseModelRotation = true,
                    AdvLines = new[]
                    {
                        new Line // smoke: 14 m of churning smoke peeling off the flame's sides and spreading behind it, where the particle's puffs take over; it stays out of the flame's body, so draw order doesn't matter. Color is fixed light: darker than the sky by day, a faint warm glow at night
                        {
                            P0 = Vector(x: 0f, y: 0f, z: 2.55f),
                            P1 = Vector(x: 0f, y: 0f, z: 16.55f),
                            Color = Color(red: 8f, green: 7f, blue: 6f, alpha: 1f),
                            FactionColor = DontUse,
                            BlendType = Standard,
                            Materials = new[] { "MD_TuukkaSmoke_0", "MD_TuukkaSmoke_1", "MD_TuukkaSmoke_2", "MD_TuukkaSmoke_3", "MD_TuukkaSmoke_4", "MD_TuukkaSmoke_5", "MD_TuukkaSmoke_6", "MD_TuukkaSmoke_7", "MD_TuukkaSmoke_8", "MD_TuukkaSmoke_9", "MD_TuukkaSmoke_10", "MD_TuukkaSmoke_11", "MD_TuukkaSmoke_12", "MD_TuukkaSmoke_13", "MD_TuukkaSmoke_14", "MD_TuukkaSmoke_15", },
                            Width = 1.6f,
                            TimeRendered = 1,
                            AccelerationSizeMultiplier = 1f,
                        },
                        new Line // outer flame: 10 m peach plume that widens and billows; 16 frames, one per tick, with billows flowing back
                        {
                            P0 = Vector(x: 0f, y: 0f, z: 2.55f),
                            P1 = Vector(x: 0f, y: 0f, z: 12.55f),
                            Color = Color(red: 20f, green: 10f, blue: 4.5f, alpha: 1f),
                            FactionColor = DontUse,
                            BlendType = Standard,
                            Materials = new[] { "MD_TuukkaPlume_0", "MD_TuukkaPlume_1", "MD_TuukkaPlume_2", "MD_TuukkaPlume_3", "MD_TuukkaPlume_4", "MD_TuukkaPlume_5", "MD_TuukkaPlume_6", "MD_TuukkaPlume_7", "MD_TuukkaPlume_8", "MD_TuukkaPlume_9", "MD_TuukkaPlume_10", "MD_TuukkaPlume_11", "MD_TuukkaPlume_12", "MD_TuukkaPlume_13", "MD_TuukkaPlume_14", "MD_TuukkaPlume_15", },
                            Width = 1.1f, // half-width of the strip; the plume fills 0.22 of it at the nozzle and 0.9 at its widest (about 2 m)
                            TimeRendered = 1,
                            AccelerationSizeMultiplier = 1f,
                        },
                        new Line // core: white-hot centre, same frames, three quarters the length and half the width
                        {
                            P0 = Vector(x: 0f, y: 0f, z: 2.55f),
                            P1 = Vector(x: 0f, y: 0f, z: 10.05f),
                            Color = Color(red: 40f, green: 34f, blue: 26f, alpha: 1f),
                            FactionColor = DontUse,
                            BlendType = Standard,
                            Materials = new[] { "MD_TuukkaPlume_0", "MD_TuukkaPlume_1", "MD_TuukkaPlume_2", "MD_TuukkaPlume_3", "MD_TuukkaPlume_4", "MD_TuukkaPlume_5", "MD_TuukkaPlume_6", "MD_TuukkaPlume_7", "MD_TuukkaPlume_8", "MD_TuukkaPlume_9", "MD_TuukkaPlume_10", "MD_TuukkaPlume_11", "MD_TuukkaPlume_12", "MD_TuukkaPlume_13", "MD_TuukkaPlume_14", "MD_TuukkaPlume_15", },
                            Width = 0.55f,
                            TimeRendered = 1,
                            AccelerationSizeMultiplier = 1f,
                        },
                    },
                },
            },
            AmmoAudio = new AmmoAudioDef 
			{
                TravelSound = "MXA_Archer_Travel",
                HitSound = "DOK_MissileExplosion",
                ShotSound = "",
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