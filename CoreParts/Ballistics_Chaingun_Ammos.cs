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
        private AmmoDef AutocannonClip => new AmmoDef
        {
            AmmoMagazine = "AutocannonClip",
            AmmoRound = "AutocannonClip",
            TerminalName = "30mm API",
            BaseDamage = 1000f,
            Mass = 10f,
            Health = 0,
            BackKickForce = 1000f,
            HardPointUsable = true,
            DamageScales = new DamageScaleDef 
			{
                MaxIntegrity = 0f,
                DamageVoxels = false,
                HealthHitModifier = 2,
                Characters = 0.1f,
                Grids = new GridSizeDef
                {
                    Large = -1f,
                    Small = 0.75f,
                },
                Armor = new ArmorDef
                {
                    Armor = 1.5f,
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
            Trajectory = new TrajectoryDef 
			{
                Guidance = None,
                MaxLifeTime = 420,
                DesiredSpeed = 900,
                MaxTrajectory = 2000f,
                SpeedVariance = Random(start: 0, end: 20),
                RangeVariance = Random(start: 0, end: 50),
            },
            AmmoGraphics = new GraphicDef 
			{
                ModelName = "",
                VisualProbability = 1f,
				Decals = Common_Ammos_Decals_GunBullet,
                Particles = new AmmoParticleDef
                {
                    Hit = new ParticleDef
                    {
                        Name = "MD_30_Hit", // its Ricochet sparks fly on along the round's path: seen on grazing hits, hidden inside the target head-on
                        ApplyToShield = false,
                        Offset = Vector(x: double.MaxValue, y: double.MaxValue, z: double.MaxValue), // MaxValue aims the particle along the round's flight
                        Extras = new ParticleOptionDef
                        {
                            Scale = 1,
                            HitPlayChance = 0.5f,
                        },
                    },
                },
                Lines = new LineDef
                {
                    ColorVariance = Random(start: 0.75f, end: 1.25f), // re-rolled every tick: the burning flicker
                    WidthVariance = Random(start: -0.02f, end: 0.02f),
                    DropParentVelocity = true,
                    Tracer = new TracerBaseDef
                    {
                        Enable = true,
                        Length = 15f, // DesiredSpeed / 60: one frame of travel (owner's rule, hub GVK-Settings#903)
                        Width = 0.24f, // half the strip's height; the weave and glow sit inside it
                        Color = Color(red: 6f, green: 15f, blue: 4.5f, alpha: 1),
                        Textures = new[] { "GVK_Tracer30_0", "GVK_Tracer30_1", "GVK_Tracer30_2", "GVK_Tracer30_3", "GVK_Tracer30_4", "GVK_Tracer30_5", "GVK_Tracer30_6", "GVK_Tracer30_7", "GVK_Tracer30_8", "GVK_Tracer30_9", "GVK_Tracer30_10", "GVK_Tracer30_11", "GVK_Tracer30_12", "GVK_Tracer30_13", "GVK_Tracer30_14", "GVK_Tracer30_15", },
                        TextureMode = Chaos, // random spiral frame each tick, as real spin outruns 60 fps; Cycle tied the frame to range and froze the stream
                    },
                    Trail = new TrailDef
                    {
                        Enable = true,
                        Textures = new[] { "GVK_TracerWisp", },
                        TextureMode = Normal,
                        DecayTime = 8, // longer than the gatling's: the autocannon fires few rounds, so each can cost more
                        Color = Color(red: 2.4f, green: 8f, blue: 1.6f, alpha: 0.8f),
                        Back = false, // starts under the tracer's head, so frames lit shorter than Length leave no gap
                        CustomWidth = 0.24f,
                        UseWidthVariance = false,
                        UseColorFade = true,
                    },
                },
                AdvancedLines = new AdvBillboardsDef
                {
                    Enable = true,
                    AdvLines = new[]
                    {
                        new Line // sparks shed in flight: left behind where they fall off, so they trail the round
                        {
                            P1 = Vector(x: 0f, y: 0f, z: 1.5f),
                            P0RandomOffset = 0.25f,
                            P1RandomOffset = 0.9f,
                            VelocityInheritence = 0.1f,
                            Color = Color(red: 2.4f, green: 6f, blue: 1.2f, alpha: 1f),
                            FactionColor = DontUse,
                            BlendType = Standard,
                            Materials = new[] { "GVK_TracerSpark", },
                            Width = 0.07f,
                            WidthFade = true,
                            ColorFade = true,
                            TimeRendered = 10,
                            DelayBetweenSpawns = 1,
                            MaxViewDistance = 300f, // not drawn further out: too thin to see
                            AccelerationSizeMultiplier = 1f,
                        },
                    },
                },
            },
            AmmoAudio = new AmmoAudioDef 
			{
                TravelSound = "",
                HitSound = "AutocannonExplosion", // AutocannonExplosion
                ShotSound = "",
                ShieldHitSound = "",
                PlayerHitSound = "AutocannonExplosion",
                VoxelHitSound = "AutocannonExplosion",
                FloatingHitSound = "",
                HitPlayChance = 1f,
                HitPlayShield = true,
            },
        };

        private AmmoDef AutocannonClip_Drone
        {
            get
            {
                var bullet = AutocannonClip;
                bullet.AmmoRound = "AutocannonClip_Drone";
                bullet.AmmoAudio.ShotSound = "AutocannonFire";
                return bullet;
            }
        }

	}
}

