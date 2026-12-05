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
        private AmmoDef LargeRailgunSabot => new AmmoDef
        {
            AmmoMagazine = "LargeRailgunAmmo",
            AmmoRound = "200mm DU",
            HybridRound = true,
            EnergyCost = 0.01071f,
            BaseDamage = 2000000f,
            BaseDamageCutoff = 20000f,
            Mass = 20000f,
            Health = 0,
            BackKickForce = 30000000f,
            HardPointUsable = true,
            Sync = new SynchronizeDef
            {
                Full = false,
                PointDefense = false,
                OnHitDeath = false,
            },			
            Shape = new ShapeDef
            {
                Shape = LineShape,
                Diameter = -1,
            },
            ObjectsHit = new ObjectsHitDef 
			{
                MaxObjectsHit = 0,
                CountBlocks = false,
            },						
            Fragment = new FragmentDef
            {
                AmmoRound = "", // LargeRailgunSabot_NPC_Fragment
                Fragments = 0,
                Degrees = 0.05f,
                Reverse = false,
                DropVelocity = true,
                Offset = 0f,
                Radial = 0f,
                MaxChildren = 0,
                IgnoreArming = true,
                ArmWhenHit = false,
                AdvOffset = Vector(x: 0, y: 0, z: 0),
                TimedSpawns = new TimedSpawnDef
                {
                    Enable = true,
                    Interval = 0,
                    StartTime = 0,
                    MaxSpawns = 1,
                    Proximity = 2600,
                    ParentDies = true,
                    PointAtTarget = true,
                    PointType = Direct,
                    DirectAimCone = 15f,
                    GroupSize = 1,
                    GroupDelay = 1,
                },
            },
            DamageScales = new DamageScaleDef 
			{
                DamageVoxels = false,
                HealthHitModifier = 1000,
                FallOff = new FallOffDef
                {
                    Distance = 1000f,
                    MinMultipler = 0f,
                },
                Grids = new GridSizeDef
                {
                    Large = 1f,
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
                    AreaEffect = Kinetic,
                    Detonation = Kinetic,
                    Shield = Kinetic,
                },
                Custom = BlockScales(CockpitNerf),
            },
			AreaOfDamage = new AreaOfDamageDef 
			{
                ByBlockHit = new ByBlockHitDef
                {
                    Enable = false,
                    Radius = 5f,
                    Damage = 20000f, 
                    Depth = 5,
                    MaxAbsorb = 0f,
                    Falloff = NoFalloff ,
                    Shape = Diamond,
                },
                EndOfLife = new EndOfLifeDef
                {
                    Enable = true,
                    Radius = 1f,
                    Damage = 1f,
                    Depth = 1f,
                    MaxAbsorb = 0f,
                    Falloff = Linear,
                    ArmOnlyOnHit = true,
                    MinArmingTime = 0,
                    NoVisuals = false,
                    NoSound = false,
                    ParticleScale = 1,
                    CustomParticle = "MD_InstallationExplosion",
                    CustomSound = "HWR_FireyExplosion",
                    Shape = Diamond,
                },
            },
            Beams = new BeamDef 
			{
                Enable = true,
                VirtualBeams = false,
                ConvergeBeams = false,
                RotateRealBeam = false,
                OneParticle = true,
				FakeVoxelHitTicks = 30,
            },
			Trajectory = new TrajectoryDef 
			{
                Guidance = None,
                MaxLifeTime = 300,
                AccelPerSec = 0f,
                DesiredSpeed = 4100,
                MaxTrajectory = 3000f,
                RangeVariance = Random(start: 0, end: 200),
                Smarts = new SmartsDef
                {
                    SteeringLimit = 0,
                    Inaccuracy = 0f,
                    Aggressiveness = 0f,
                    MaxLateralThrust = 0,
                    NavAcceleration = 0,
                    TrackingDelay = 0,
                    AccelClearance = false,
                    MaxChaseTime = 0,
                    OverideTarget = false,
                    CheckFutureIntersection = false,
                    FutureIntersectionRange = 0,
                    MaxTargets = 0,
                    NoTargetExpire = false,
                    Roam = false,
                    KeepAliveAfterTargetLoss = true,
                    OffsetRatio = 0f,
                    OffsetTime = 0,
                    OffsetMinRange = 0,
                    FocusOnly = false,
                    FocusEviction = false,
                    ScanRange = 0,
                    NoSteering = true,
                    MinTurnSpeed = 0,
                    NoTargetApproach = false,
                    AltNavigation = false,
                },
            },
			AmmoGraphics = new GraphicDef 
			{
                ModelName = "",
                VisualProbability = 1f,
                ShieldHitDraw = false,
                Particles = new AmmoParticleDef
                {
                    Hit = new ParticleDef
                    {
                        Name = "", //MD_InstallationExplosion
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
                    ColorVariance = Random(start: 0.75f, end: 2f),
                    WidthVariance = Random(start: 0f, end: 0f),
                    DropParentVelocity = true,
                    Tracer = new TracerBaseDef
                    {
                        Enable = true,
                        Length = 75f,
                        Width = .5f,
                        Color = Color(red: 60f, green: 60f, blue: 60f, alpha: 1f),
                        Textures = new[] {"WeaponLaser",},
                    },
                    Trail = new TrailDef
                    {
                        Enable = true,
						Textures = new[] {"WeaponTrail",},
                        DecayTime = 120,
                        Color = Color(red: 45f, green: 37.5f, blue: 34.5f, alpha: 1),
                        Back = false,
                        CustomWidth = .7f,
                        UseWidthVariance = false,
                        UseColorFade = true,
                    },
                },
            },
            AmmoAudio = new AmmoAudioDef
            {
                TravelSound = "",
                HitSound = "", //HWR_FireyExplosion
                ShieldHitSound = "",
                PlayerHitSound = "",
                VoxelHitSound = "", //HWR_FireyExplosion
                FloatingHitSound = "",
                HitPlayChance = 1f,
                HitPlayShield = true,
            },
        };

        private AmmoDef LargeRailgunSabot_NPC
        {
            get
            {
                var ammo = LargeRailgunSabot;
                ammo.AmmoRound = "LargeRailgunSabot_NPC";
				ammo.HybridRound = false;
				ammo.AmmoMagazine = "Energy";
				ammo.EnergyCost = 0.0001f;
				ammo.EnergyMagazineSize = 1;
				ammo.Fragment.AmmoRound = "LargeRailgunSabot_NPC_Fragment";
				ammo.Fragment.Fragments = 1;
				//ammo.Trajectory.Guidance = Smart;
                return ammo;
            }
        }

        private AmmoDef LargeRailgunSabot_NPC_Fragment
        {
            get
            {
                var ammo = LargeRailgunSabot;
                ammo.AmmoRound = "LargeRailgunSabot_NPC_Fragment";
				ammo.HybridRound = false;
				ammo.AmmoMagazine = "Energy";
				ammo.HardPointUsable = false;
                return ammo;
            }
        }
	}
}