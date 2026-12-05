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
        private AmmoDef SmallRailgunAmmo => new AmmoDef
        {
            AmmoMagazine = "SmallRailgunAmmo",
            AmmoRound = "SmallRailgunAmmo",
            TerminalName = "50mm FeW",
            HybridRound = true,
            EnergyCost = 0.1202255639f,
            BaseDamage = 66500f,
            BaseDamageCutoff = 8000f,
			Mass = 2000,
            Health = 0,
            BackKickForce = 400000f,
            HardPointUsable = true,
            NpcSafe = true,
            Shape = new ShapeDef
            {
                Shape = LineShape,
                Diameter = -1,
            },
            DamageScales = new DamageScaleDef 
			{
                DamageVoxels = false,
                HealthHitModifier = 500,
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
                Custom = BlockScales(CockpitNerf, PowerBuster),
            },
            Trajectory = new TrajectoryDef 
			{
                Guidance = None,
                MaxLifeTime = 300,
                DesiredSpeed = 3000, //1500
                MaxTrajectory = 3300,
                SpeedVariance = Random(start: 0, end: 50),
                RangeVariance = Random(start: 0, end: 0),
            },
            AmmoGraphics = new GraphicDef 
			{
                ModelName = "",
                VisualProbability = 1f,
                Particles = new AmmoParticleDef
                {
                    Ammo = new ParticleDef
                    {
                        Name = "MD_BulletGlowBigBlue",
                        Color = Color(red: 1, green: 1, blue: 1, alpha: 1),
                        Offset = Vector(x: 0, y: 0, z: 0),
                        Extras = new ParticleOptionDef
                        {
                            Scale = 1,
                        },
                    },
                    Hit = new ParticleDef
                    {
                        Name = "RailgunHitBlue",
                        ApplyToShield = false,
                        Color = Color(red: 1f, green: 1f, blue: 1f, alpha: 1),
                        Offset = Vector(x: double.MaxValue, y: double.MaxValue, z: double.MaxValue),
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
                    ColorVariance = Random(start: 0f, end: 0f),
                    WidthVariance = Random(start: 0f, end: 0f),
					DropParentVelocity = true,
                    Tracer = new TracerBaseDef
                    {
                        Enable = true,
                        Length = 100f,
                        Width = 0.01f,
                        Color = Color(red: 22, green: 32, blue: 50, alpha: 1),
                        Textures = new[] {"WeaponLaser",},
                    },
                    Trail = new TrailDef
                    {
                        Enable = true,
						Textures = new[] {"WeaponTrail",},
                        DecayTime = 50,
                        Color = Color(red: 22, green: 32, blue: 50, alpha: 1),
                        Back = false,
                        CustomWidth = 0.25f,
                        UseWidthVariance = true,
                        UseColorFade = true,
                    },
                },
            },
			AmmoAudio = new AmmoAudioDef 
			{
                TravelSound = "",
                HitSound = "HWR_LargeExplosion",
                ShieldHitSound = "",
                PlayerHitSound = "",
                VoxelHitSound = "",
                FloatingHitSound = "",
                HitPlayChance = 1,
                HitPlayShield = true,
            },
        };

        private AmmoDef SmallRailgunAmmo_NPC => new AmmoDef
        {
            AmmoMagazine = "SmallRailgunAmmo",
            AmmoRound = "SmallRailgunAmmo",
            TerminalName = "50mm FeW",
            HybridRound = true,
            EnergyCost = 0.1202255639f,
            BaseDamage = 66500f,
            BaseDamageCutoff = 8000f,
			Mass = 2000,
            Health = 0,
            BackKickForce = 400000f,
            HardPointUsable = true,
            NpcSafe = true,
            Shape = new ShapeDef
            {
                Shape = LineShape,
                Diameter = -1,
            },
            Fragment = new FragmentDef
            {
                AmmoRound = "SmallRailgunAmmo_NPC_Fragment1",
                Fragments = 1,
                Degrees = 0.01f,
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
                    Proximity = 3300,
                    ParentDies = true,
                    PointAtTarget = true,
                    PointType = Direct,
                    DirectAimCone = 10f,
                    GroupSize = 1,
                    GroupDelay = 1,
                },
            },
            DamageScales = new DamageScaleDef 
			{
                DamageVoxels = false,
                HealthHitModifier = 500,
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
                Custom = BlockScales(CockpitNerf, PowerBuster),
            },
            Trajectory = new TrajectoryDef 
			{
				Guidance = Smart,
                MaxLifeTime = 3000,
                DesiredSpeed = 3000, // DO NOT SET HIGHER THAN 4100
                MaxTrajectory = 3300,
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
                Particles = new AmmoParticleDef
                {
                    Ammo = new ParticleDef
                    {
                        Name = "MD_BulletGlowBigBlue",
                        Color = Color(red: 1, green: 1, blue: 1, alpha: 1),
                        Offset = Vector(x: 0, y: 0, z: 0),
                        Extras = new ParticleOptionDef
                        {
                            Scale = 1,
                        },
                    },
                    Hit = new ParticleDef
                    {
                        Name = "RailgunHitBlue",
                        ApplyToShield = false,
                        Color = Color(red: 1f, green: 1f, blue: 1f, alpha: 1),
                        Offset = Vector(x: double.MaxValue, y: double.MaxValue, z: double.MaxValue),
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
                    ColorVariance = Random(start: 0f, end: 0f),
                    WidthVariance = Random(start: 0f, end: 0f),
					DropParentVelocity = true,
                    Tracer = new TracerBaseDef
                    {
                        Enable = true,
                        Length = 100f,
                        Width = 0.01f,
                        Color = Color(red: 22, green: 32, blue: 50, alpha: 1),
                        Textures = new[] {"WeaponLaser",},
                    },
                    Trail = new TrailDef
                    {
                        Enable = true,
                        Textures = new[] {"WeaponLaser",},
                        DecayTime = 50,
                        Color = Color(red: 22, green: 32, blue: 50, alpha: 1),
                        Back = false,
                        CustomWidth = 0.25f,
                        UseWidthVariance = true,
                        UseColorFade = true,
                    },
                },
            },
			AmmoAudio = new AmmoAudioDef 
			{
                TravelSound = "",
                HitSound = "HWR_LargeExplosion",
                ShieldHitSound = "",
                PlayerHitSound = "",
                VoxelHitSound = "",
                FloatingHitSound = "",
                HitPlayChance = 1,
                HitPlayShield = true,
            },
        };

        private AmmoDef SmallRailgunAmmo_NPC_Fragment1
        {
            get
            {
                var ammo = SmallRailgunAmmo;
                ammo.AmmoRound = "SmallRailgunAmmo_NPC_Fragment1";
				ammo.AmmoMagazine = "Energy";
				ammo.HardPointUsable = false;
                return ammo;
            }
        }

        private AmmoDef SmallRailgunAmmo_Ares => new AmmoDef
        {
            AmmoMagazine = "SmallRailgunAmmo",
            AmmoRound = "SmallRailgunAmmo",
            TerminalName = "50mm FeW",
            HybridRound = true,
            EnergyCost = 0.05413533835f,
            BaseDamage = 33250f,
            BaseDamageCutoff = 6000f,
            Mass = 1000,
            Health = 0,
            BackKickForce = 200000f,
            EnergyMagazineSize = 0,
            HardPointUsable = true,
            NpcSafe = true,
            Shape = new ShapeDef
            {
                Shape = LineShape,
                Diameter = -1,
            },
            DamageScales = new DamageScaleDef 
			{
                MaxIntegrity = 0f,
                DamageVoxels = false,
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
                Custom = BlockScales(CockpitNerf, PowerBuster),
            },
            Trajectory = new TrajectoryDef 
			{
                Guidance = None,
                DesiredSpeed = 2000, //1500
                MaxTrajectory = 3300,
                SpeedVariance = Random(start: 0, end: 50),
                RangeVariance = Random(start: 0, end: 0),
            },
            AmmoGraphics = new GraphicDef 
			{
                ModelName = "",
                VisualProbability = 1f,
                Particles = new AmmoParticleDef
                {
                    Ammo = new ParticleDef
                    {
                        Name = "MD_BulletGlowBigBlue",
                        Color = Color(red: 1, green: 1, blue: 1, alpha: 1),
                        Offset = Vector(x: 0, y: 0, z: 0),
                        Extras = new ParticleOptionDef
                        {
                            Scale = 1,
                        },
                    },
                    Hit = new ParticleDef
                    {
                        Name = "RailgunHitBlue",
                        ApplyToShield = false,
                        Color = Color(red: 1f, green: 1f, blue: 1f, alpha: 1),
                        Offset = Vector(x: double.MaxValue, y: double.MaxValue, z: double.MaxValue),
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
                    ColorVariance = Random(start: 0f, end: 0f),
                    WidthVariance = Random(start: 0f, end: 0f),
					DropParentVelocity = true,
                    Tracer = new TracerBaseDef
                    {
                        Enable = true,
                        Length = 50f,
                        Width = 0.01f,
                        Color = Color(red: 11, green: 16, blue: 25, alpha: 1),
                        VisualFadeStart = 0,
                        VisualFadeEnd = 0,
                        Textures = new[] {"WeaponLaser",},
                    },
                    Trail = new TrailDef
                    {
                        Enable = true,
                        Textures = new[] {"WeaponLaser",},
                        DecayTime = 50,
                        Color = Color(red: 11, green: 16, blue: 25, alpha: 1),
                        Back = false,
                        CustomWidth = 0.25f,
                        UseWidthVariance = true,
                        UseColorFade = true,
                    },
                },
            },
            AmmoAudio = new AmmoAudioDef 
			{
                TravelSound = "",
                HitSound = "HWR_LargeExplosion",
                ShieldHitSound = "",
                PlayerHitSound = "",
                VoxelHitSound = "",
                FloatingHitSound = "",
                HitPlayChance = 1,
                HitPlayShield = true,
            },
        };
    }
}