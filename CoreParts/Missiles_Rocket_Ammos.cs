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
        private AmmoDef Missiles_Rocket => new AmmoDef
        {
			AmmoMagazine = "Missile200mm",
			AmmoRound = "Missiles_Rocket",
			TerminalName = "Hydra HE",
			BaseDamage = 1f,
			Mass = 200f,
			Health = 1,
			BackKickForce = 100f,
			HardPointUsable = true,
            NpcSafe = true,
            Shape = new ShapeDef
            {
                Shape = LineShape,
                Diameter = 4f,
            },
            Sync = new SynchronizeDef
            {
                Full = false,
                PointDefense = false,
                OnHitDeath = false,
            },
			DamageScales = new DamageScaleDef {
				MaxIntegrity = 0f,
				DamageVoxels = false,
				HealthHitModifier = 1,
				Characters = -1f,
				Grids = new GridSizeDef
				{
					Large = 1f,
                    Small = 0.75f,
				},
				Armor = new ArmorDef
				{
					Armor = -1f,
					Light = 0.75f,
					Heavy = 1.2f,
					NonArmor = 0.8f,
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
                    Radius = 7f,
                    Damage = 15000f,
                    Depth = 7f,
                    MaxAbsorb = 0f,
                    Falloff = Pooled,
                    ArmOnlyOnHit = true,
                    MinArmingTime = 0,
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
				Guidance = None,
				TargetLossDegree = 1f,
				TargetLossTime = 1,
				MaxLifeTime = 900,
				AccelPerSec = 0,
				DesiredSpeed = 1000,
				MaxTrajectory = 1200f,
				SpeedVariance = Random(start: 0, end: 100),
				RangeVariance = Random(start: 0, end: 50),
			},
			AmmoGraphics = new GraphicDef 
			{
				ModelName = "\\Models\\AWE_Ammo\\AryxFlechetteMissile.mwm",
				VisualProbability = 1f,
                Decals = new DecalDef
                {
                    MaxAge = 3600,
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
                        Name = "MD_BulletGlowMedYellow", //Archer_MissileSmokeTrail
						DisableCameraCulling = false,
                        Offset = Vector(x: 0, y: 0, z: 0f),
                        Extras = new ParticleOptionDef
                        {
                            Scale = 1f,
                        },
                    },
                    Hit = new ParticleDef
                    {
                        Name = "MD_HydraRocketExplosion", //MD_HydraRocketExplosion MD_InstallationExplosion
						DisableCameraCulling = false,
                        Offset = Vector(x: double.MaxValue, y: double.MaxValue, z: double.MaxValue),
                        Extras = new ParticleOptionDef
                        {
                            Scale = 1f,
                            HitPlayChance = 1f,
                            MaxDistance = 3000, // unset = WC culls hit particles past 600 m
                        },
                    },
				},
				Lines = new LineDef
				{
                    ColorVariance = Random(start: 0f, end: 2f),
                    WidthVariance = Random(start: -0.2f, end: 0.2f),
					DropParentVelocity = true,
                    Tracer = new TracerBaseDef
                    {
                        Enable = false, // replaced by AdvancedLines: a tracer starts at the model's origin and runs through the body
                        Length = 10f,
                        Width = 0.3f,
                        Color = Color(red: 30f, green: 25f, blue: 1.5f, alpha: 1f),
                        Textures = new[] {"MD_MissileThrustFlame",},
                    },
					Trail = new TrailDef
					{
						Enable = false, // replaced by AdvancedLines
						Textures = new[] {"WeaponTrail",},
						DecayTime = 30,
						Color = Color(red: 1, green: 1, blue: 1, alpha: 0.75f),
						Back = false,
						CustomWidth = 1f,
						UseWidthVariance = true,
						UseColorFade = true,
					},
				},
                AdvancedLines = new AdvBillboardsDef // the Griffin's flame (owner, 2026-12-21): flame and smoke start at the nozzle; the model runs -0.965 to +0.95 m (+Z = back), nozzle radius 0.1 m like the Griffin's
                {
                    Enable = true,
                    UseModelRotation = true,
                    AdvLines = new[]
                    {
                        new Line // outer flame: orange plume that tapers to a point; Materials steps one entry per tick, so 4 frames at 2 ticks each
                        {
                            P0 = Vector(x: 0f, y: 0f, z: 0.96f),
                            P1 = Vector(x: 0f, y: 0f, z: 6.96f), // 6 m (was 3.6 m; owner, 2026-12-21: "could be longer and/or bigger")
                            P1RandomOffset = 0f, // no tip wobble (owner, 2026-12-21)
                            Color = Color(red: 16f, green: 10f, blue: 0.8f, alpha: 1f), // yellow (owner, 2026-12-21); the old tracer's 30/25/1.5 was "a bit blown out"; kept below the core so the diamonds stand out
                            FactionColor = DontUse,
                            BlendType = Standard,
                            Materials = new[] { "MD_GriffinPlume_0", "MD_GriffinPlume_0", "MD_GriffinPlume_1", "MD_GriffinPlume_1", "MD_GriffinPlume_2", "MD_GriffinPlume_2", "MD_GriffinPlume_3", "MD_GriffinPlume_3", },
                            Width = 0.4f, // half the plume's widest point; the nozzle end is a third of it
                            TimeRendered = 1,
                            AccelerationSizeMultiplier = 1f,
                        },
                        new Line // core: white-hot shock diamonds; no tip jitter so the diamonds stay put
                        {
                            P0 = Vector(x: 0f, y: 0f, z: 0.96f),
                            P1 = Vector(x: 0f, y: 0f, z: 4.96f), // 4 m (was 2.5 m)
                            Color = Color(red: 28f, green: 24f, blue: 8f, alpha: 1f), // whiter than the yellow flame so the diamonds still show
                            FactionColor = DontUse,
                            BlendType = Standard,
                            Materials = new[] { "MD_GriffinShockCore_0", "MD_GriffinShockCore_0", "MD_GriffinShockCore_1", "MD_GriffinShockCore_1", "MD_GriffinShockCore_2", "MD_GriffinShockCore_2", "MD_GriffinShockCore_3", "MD_GriffinShockCore_3", },
                            Width = 0.3f,
                            TimeRendered = 1,
                            AccelerationSizeMultiplier = 1f,
                        },
                        new Line // smoke lead-in: fades in and widens from the nozzle to the trail's start, hiding the trail's hard square end; Color and Width match the trail
                        {
                            P0 = Vector(x: 0f, y: 0f, z: 3.51f), // moved back with the flame, so the white smoke doesn't wash over it
                            P1 = Vector(x: 0f, y: 0f, z: 6.01f),
                            Color = Color(red: 1f, green: 1f, blue: 1f, alpha: 0.75f),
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
                        new Trail // smoke, starting where the lead-in reaches full width; the Hydra's own smoke: white, Width 1, 30 ticks
                        {
                            P0 = Vector(x: 0f, y: 0f, z: 6.01f),
                            Color = Color(red: 1f, green: 1f, blue: 1f, alpha: 0.75f),
                            FactionColor = DontUse,
                            BlendType = Standard,
                            Materials = FadeIn(start: FastStart, every: 2, flight: 90),
                            Width = 1f,
                            WidthFade = false,
                            ColorFade = true,
                            DelayBetweenSpawns = 1,
                            TimeRendered = 30,
                        },
                    },
                },
			},
			AmmoAudio = new AmmoAudioDef 
			{
				TravelSound = "MXA_Archer_Travel",
				HitSound = "HWR_LargeExplosion",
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