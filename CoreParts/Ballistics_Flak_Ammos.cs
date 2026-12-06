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
        private AmmoDef Ballistics_Flak => new AmmoDef
        {
            AmmoMagazine = "MediumCalibreAmmo",
            AmmoRound = "Proximity Flak",
            BaseDamage = 1000f,
            Mass = 100,
            Health = 0,
            BackKickForce = 1000f,
            HardPointUsable = true,
            Shape = new ShapeDef
            {
                Shape = LineShape,
                Diameter = 10,
            },
            Fragment = new FragmentDef 
			{
                AmmoRound = "Ballistics_Flak_Fragment",
                Fragments = 30,
                Degrees = 45,
                Reverse = false,
                DropVelocity = false,
                Offset = 0f,
                Radial = 0f,
                MaxChildren = 0,
                IgnoreArming = false,
                AdvOffset = Vector(x: 0, y: 0, z: 0),
                TimedSpawns = new TimedSpawnDef
                {
                    Enable = true,
                    Interval = 0,
                    StartTime = 0,
                    MaxSpawns = 1,
                    Proximity = 100,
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
                MaxIntegrity = 0f,
                DamageVoxels = false,
                HealthHitModifier = 15,
                Characters = 0.1f,
                Grids = new GridSizeDef
                {
                    Large = 0f,
                    Small = 0f,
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
            AreaOfDamage = new AreaOfDamageDef
			{
                EndOfLife = new EndOfLifeDef
                {
                    Enable = true,
                    Radius = 101f,
                    Damage = 1f,
                    Depth = 1f, // Changed from 0f (which iterated the entire 101m radius of grid blocks) to 1f. Massively optimizes sim speed by capping penetration.
                    MaxAbsorb = 0f,
                    Falloff = NoFalloff,
                    ArmOnlyOnHit = false,
                    MinArmingTime = 20,
                    NoVisuals = false,
                    NoSound = false,
                    ParticleScale = 1,
                    CustomParticle = "MD_FlakExplosion",
                    CustomSound = "HWR_FlakExplosion",
                },
            },
            Trajectory = new TrajectoryDef 
			{
                Guidance = Smart,
                TargetLossDegree = 0f,
                TargetLossTime = 0,
                MaxLifeTime = 900,
                DesiredSpeed = 900,
                MaxTrajectory = 2200f,
                SpeedVariance = Random(start: -0f, end: 0),
                RangeVariance = Random(start: 0f, end: 0f),
                Smarts = new SmartsDef
                {
                    MaxTargets = 0,
					OverideTarget = false,
                    ScanRange = 0,
                    NoSteering = true,
					KeepAliveAfterTargetLoss = false,
                },
            },
            AmmoGraphics = new GraphicDef 
			{
                ModelName = "",
                VisualProbability = 1f,
                Lines = new LineDef
                {
                    WidthVariance = Random(start: -0.05f, end: 0.05f),
                    DropParentVelocity = true,
                    Tracer = new TracerBaseDef
                    {
                        Enable = true,
                        Length = 12f,
                        Width = 0.15f,
                        Color = Color(red: 80, green: 40, blue: 8, alpha: 1),
                        Textures = new[] {"MD_BallisticTracer",},
                        TextureMode = Normal,
                    },
                },
            },
            AmmoAudio = new AmmoAudioDef 
			{
                TravelSound = "",
                HitSound = "",  //MXA_ImpactExplosion
                ShieldHitSound = "",
                PlayerHitSound = "",
                VoxelHitSound = "",
                FloatingHitSound = "",
                HitPlayChance = 1f,
                HitPlayShield = true,
            },
        };

        private AmmoDef Ballistics_Flak_Fragment => new AmmoDef
        {
            AmmoMagazine = "Energy",
            AmmoRound = "Ballistics_Flak_Fragment",
            HybridRound = false,
            EnergyCost = 0f,
            BaseDamage = 300f, // 400 x 0.751 for the 20-shell clip, which fires about a third more shells a minute (hub #845)
            Mass = 50,
            Health = 0,
            HardPointUsable = false,
            DamageScales = new DamageScaleDef
            {
                DamageVoxels = false,
                HealthHitModifier = 10,
                Characters = 0.1f,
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
                    NonArmor = 1f,
                },
				DamageType = new DamageTypes
				{
					Base = Kinetic,
					AreaEffect = Kinetic,
					Detonation = Kinetic,
					Shield = Kinetic,
                },
            },
            AreaOfDamage = new AreaOfDamageDef
            {
                EndOfLife = new EndOfLifeDef
                {
                    Enable = true,
                    Radius = 0f,
                    Damage = 0f,
                    Depth = 0f,
                    MaxAbsorb = 0f,
                    Falloff = NoFalloff,
                    ArmOnlyOnHit = false,
                    MinArmingTime = 0,
                    NoVisuals = false,
                    NoSound = true,
                    ParticleScale = 1,
                    CustomParticle = "MD_FlakExplosion",
                    CustomSound = "",
                    Shape = Round,
                }, 
            },
            Trajectory = new TrajectoryDef
            {
                Guidance = None,
                MaxLifeTime = 120,
                DesiredSpeed = 1200,
                MaxTrajectory = 240f,
                SpeedVariance = Random(start: 400, end: 0),
                RangeVariance = Random(start: 80, end: 0),
			},
            AmmoGraphics = new GraphicDef
            {
                ModelName = "",
                VisualProbability = 0.25f,
                Lines = new LineDef
                {
                    ColorVariance = Random(start: 0f, end: 5f),
                    WidthVariance = Random(start: 0f, end: -0.25f),
                    DropParentVelocity = true,
                    Tracer = new TracerBaseDef
                    {
                        Enable = true,
                        Length = 5f,
                        Width = 0.25f,
                        Color = Color(red: 80, green: 40, blue: 8, alpha: 1),
                        Textures = new[] {"WeaponLaser",},
                    },
                },
            },
            AmmoAudio = new AmmoAudioDef
            {
                TravelSound = "",
                HitSound = "",
                ShieldHitSound = "",
                PlayerHitSound = "",
                VoxelHitSound = "",
                FloatingHitSound = "",
                HitPlayChance = 1f,
                HitPlayShield = true,
            },
        };

        private AmmoDef Ballistics_Flak_HE => new AmmoDef
        {
            AmmoMagazine = "MediumCalibreAmmo",
            AmmoRound = "Impact Flak",
            BaseDamage = 751f, // 1,000 x 0.751, with the 20-shell clip (hub #845)
            Mass = 100,
            Health = 0,
            BackKickForce = 1000f,
            HardPointUsable = true,
            Shape = new ShapeDef
            {
                Shape = LineShape,
                Diameter = 1,
            },
            DamageScales = new DamageScaleDef 
			{
                MaxIntegrity = 0f,
                DamageVoxels = false,
                HealthHitModifier = -1,
                Characters = 0.1f,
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
            AreaOfDamage = new AreaOfDamageDef
			{
                EndOfLife = new EndOfLifeDef
                {
                    Enable = true,
                    Radius = 2f,
                    Damage = 2254f, // 3,000 x 0.751, with the 20-shell clip (hub #845)
                    Depth = 2f,
                    MaxAbsorb = 0f,
                    Falloff = Pooled,
                    ArmOnlyOnHit = true,
                    MinArmingTime = 0,
                    NoVisuals = false,
                    NoSound = false,
                    ParticleScale = 1.5f,
                    CustomParticle = "MD_FlakExplosion",
                    CustomSound = "HWR_FlakExplosion",
                },
            },
            Trajectory = new TrajectoryDef 
			{
                Guidance = None,
                TargetLossDegree = 0f,
                TargetLossTime = 0,
                MaxLifeTime = 900,
                DesiredSpeed = 900,
                MaxTrajectory = 2200f,
                SpeedVariance = Random(start: -0f, end: 0),
                RangeVariance = Random(start: 0f, end: 0f),
            },
            AmmoGraphics = new GraphicDef 
			{
                ModelName = "",
                VisualProbability = 1f,
                Lines = new LineDef
                {
                    WidthVariance = Random(start: -0.05f, end: 0.05f),
                    DropParentVelocity = true,
                    Tracer = new TracerBaseDef
                    {
                        Enable = true,
                        Length = 12f,
                        Width = 0.15f,
                        Color = Color(red: 40, green: 20, blue: 4, alpha: 1),
                        Textures = new[] {"MD_BallisticTracer",},
                        TextureMode = Normal,
                    },
                },
            },
            AmmoAudio = new AmmoAudioDef 
			{
                TravelSound = "",
                HitSound = "",  //MXA_ImpactExplosion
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