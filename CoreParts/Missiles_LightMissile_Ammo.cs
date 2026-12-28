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
using static Scripts.Structure.WeaponDefinition.AmmoDef.GraphicDef.AdvBillboardsDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.DamageScaleDef.DamageTypes.Damage;
using static VRageRender.MyBillboard.BlendTypeEnum;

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
                TargetLossDegree = 90f, // never triggers: WeaponCore reads 90 or more as off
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
                    SteeringLimit = 90, // advanced steering: the nose follows the flight path (WC 4da52ab); below 90 the weave eats the turn
                    Inaccuracy = 15f,
                    Aggressiveness = 3f,
                    MaxLateralThrust = 0.5, // not read while SteeringLimit > 0; the season's value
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
                Approaches = Missiles_Missile_OnePass,
            },
            AmmoGraphics = new GraphicDef 
			{
                ModelName = "\\Models\\Cubes\\Large\\HWK_QuadMissileLauncher_Projectile.mwm",
                VisualProbability = 1f,
                Particles = new AmmoParticleDef
                {
					Ammo = new ParticleDef
                    {
                        Name = "MD_GriffinFlameLight", // flickering orange point light only; plays while the missile is on screen
                        Offset = Vector(x: 0, y: 0, z: 3f), // just behind the nozzle (model runs 0 to 2.44 m behind its origin, +Z = back)
						DisableCameraCulling = false,
                        Extras = new ParticleOptionDef
                        {
                            Scale = 1f,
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
                        Enable = false, // replaced by AdvancedLines: a tracer starts at the model's nose and runs through the body
                        Length = 10f,
                        Width = 0.3f,
                        Color = Color(red: 30f, green: 6f, blue: 1.5f, alpha: 1f),
						AlwaysDraw = false,
                        Textures = new[] {"MD_MissileThrustFlame",},
                    },
                    Trail = new TrailDef
                    {
                        Enable = false, // replaced by AdvancedLines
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
                AdvancedLines = new AdvBillboardsDef // flame and smoke start at the nozzle; the model runs 0 to 2.44 m behind its origin (+Z = back)
                {
                    Enable = true,
                    UseModelRotation = true,
                    AdvLines = new[]
                    {
                        new Line // outer flame: orange plume that tapers to a point; Materials steps one entry per tick, so 4 frames at 2 ticks each
                        {
                            P0 = Vector(x: 0f, y: 0f, z: 2.45f),
                            P1 = Vector(x: 0f, y: 0f, z: 6.05f),
                            P1RandomOffset = 0f, // no tip wobble (owner, 2026-12-21)
                            Color = Color(red: 24f, green: 8f, blue: 1.2f, alpha: 1f), // kept below the core so the diamonds stand out
                            FactionColor = DontUse,
                            BlendType = Standard,
                            Materials = new[] { "MD_GriffinPlume_0", "MD_GriffinPlume_0", "MD_GriffinPlume_1", "MD_GriffinPlume_1", "MD_GriffinPlume_2", "MD_GriffinPlume_2", "MD_GriffinPlume_3", "MD_GriffinPlume_3", },
                            Width = 0.3f, // half the plume's widest point; the nozzle end is a third of it
                            TimeRendered = 1,
                            AccelerationSizeMultiplier = 1f,
                        },
                        new Line // core: white-hot shock diamonds; no tip jitter so the diamonds stay put
                        {
                            P0 = Vector(x: 0f, y: 0f, z: 2.45f),
                            P1 = Vector(x: 0f, y: 0f, z: 4.95f),
                            Color = Color(red: 40f, green: 32f, blue: 10f, alpha: 1f), // little blue: where it overlaps the orange flame, more blue glows pink
                            FactionColor = DontUse,
                            BlendType = Standard,
                            Materials = new[] { "MD_GriffinShockCore_0", "MD_GriffinShockCore_0", "MD_GriffinShockCore_1", "MD_GriffinShockCore_1", "MD_GriffinShockCore_2", "MD_GriffinShockCore_2", "MD_GriffinShockCore_3", "MD_GriffinShockCore_3", },
                            Width = 0.22f,
                            TimeRendered = 1,
                            AccelerationSizeMultiplier = 1f,
                        },
                        new Line // smoke lead-in: fades in and widens from the nozzle to the trail's start, hiding the trail's hard square end; Color and Width match the trail. WeaponCore has no age gate for lines, so at launch it draws behind the launcher too: kept short (2.5 m) for that
                        {
                            P0 = Vector(x: 0f, y: 0f, z: 2.6f),
                            P1 = Vector(x: 0f, y: 0f, z: 5.1f),
                            Color = Color(red: 0.1f, green: 0.075f, blue: 0.075f, alpha: 0.75f),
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
                        new Trail // smoke, starting where the lead-in reaches full width; thinner and longer (owner, 2026-12-20): Width 1.5 to 1, 60 to 120 ticks
                        {
                            P0 = Vector(x: 0f, y: 0f, z: 5.1f),
                            Color = Color(red: 0.1f, green: 0.075f, blue: 0.075f, alpha: 0.75f),
                            FactionColor = DontUse,
                            BlendType = Standard,
                            Materials = FadeIn(start: SlowStart, every: 2, flight: 1200),
                            Width = 1f,
                            WidthFade = false,
                            ColorFade = true,
                            DelayBetweenSpawns = 1,
                            TimeRendered = 120,
                        },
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
                missile.Trajectory.Smarts.MaxLateralThrust = 1; // not read: SteeringLimit 90 comes from Griffin HE
                missile.Trajectory.Smarts.OffsetRatio = 0f;
                missile.Trajectory.Smarts.OffsetTime = 0;
                missile.Trajectory.Smarts.OffsetMinRange = 0;
                missile.Trajectory.Approaches = null; // Straight keeps chasing after a miss
                return missile;
            }
        }

        // The Drunk Griffin gets one pass, then drops its target and flies on (hub GVK-Settings#953). Neither stage changes the steering.
        private ApproachDef[] Missiles_Missile_OnePass => new[]
        {
            new ApproachDef // on the way in: never starts, ends near the target
            {
                Operators = StartOr_EndAnd,
                StartCondition1 = Ignore, // with "or", Ignore is never true
                StartCondition2 = Ignore,
                EndCondition1 = DistanceFromTarget,
                End1Value = 200,
                EndCondition2 = Lifetime, // a launch away from a close target gets time to turn round
                End2Value = 60,
                RestartCondition = MoveToNext,
                EndEvent = DoNothing,
                PositionB = Target,
                PositionC = Target,
                Elevation = Nothing,
                AdjustPositionB = true,
                AdjustPositionC = true,
                AccelMulti = 1,
                SpeedCapMulti = 1,
            },
            new ApproachDef // the pass: homes as usual until it has missed
            {
                Operators = StartEnd_Or,
                StartCondition1 = Spawn,
                StartCondition2 = Ignore,
                EndCondition1 = DistanceToTarget,
                End1Value = 300,
                EndCondition2 = RelativeLifetime, // a slow missile can circle inside 300 m
                End2Value = 120,
                RestartCondition = Wait,
                StartEvent = DoNothing,
                EndEvent = ForceRetarget, // MaxTargets 1: the second pick drops the target instead
                PositionB = Target,
                PositionC = Target,
                Elevation = Nothing,
                AdjustPositionB = true,
                AdjustPositionC = true,
                AccelMulti = 1,
                SpeedCapMulti = 1,
            },
        };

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