using static Scripts.Structure.WeaponDefinition;
using static Scripts.Structure.WeaponDefinition.AmmoDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.AreaOfDamageDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.AreaOfDamageDef.AoeShape;
using static Scripts.Structure.WeaponDefinition.AmmoDef.AreaOfDamageDef.Falloff;
using static Scripts.Structure.WeaponDefinition.AmmoDef.DamageScaleDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.DamageScaleDef.CustomScalesDef.SkipMode;
using static Scripts.Structure.WeaponDefinition.AmmoDef.DamageScaleDef.DamageTypes.Damage;
using static Scripts.Structure.WeaponDefinition.AmmoDef.DamageScaleDef.DeformDef.DeformTypes;
using static Scripts.Structure.WeaponDefinition.AmmoDef.DamageScaleDef.ShieldDef.ShieldType;
using static Scripts.Structure.WeaponDefinition.AmmoDef.EjectionDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.EjectionDef.SpawnType;
using static Scripts.Structure.WeaponDefinition.AmmoDef.EwarDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.EwarDef.EwarMode;
using static Scripts.Structure.WeaponDefinition.AmmoDef.EwarDef.EwarType;
using static Scripts.Structure.WeaponDefinition.AmmoDef.EwarDef.PushPullDef.Force;
using static Scripts.Structure.WeaponDefinition.AmmoDef.FragmentDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.FragmentDef.TimedSpawnDef.PointTypes;
using static Scripts.Structure.WeaponDefinition.AmmoDef.GraphicDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.GraphicDef.AdvBillboardsDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.GraphicDef.DecalDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.GraphicDef.LineDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.GraphicDef.LineDef.FactionColor;
using static Scripts.Structure.WeaponDefinition.AmmoDef.GraphicDef.LineDef.Texture;
using static Scripts.Structure.WeaponDefinition.AmmoDef.GraphicDef.LineDef.TracerBaseDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.PatternDef.PatternModes;
using static Scripts.Structure.WeaponDefinition.AmmoDef.ShapeDef.Shapes;
using static Scripts.Structure.WeaponDefinition.AmmoDef.TrajectoryDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.TrajectoryDef.ApproachDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.TrajectoryDef.ApproachDef.ConditionOperators;
using static Scripts.Structure.WeaponDefinition.AmmoDef.TrajectoryDef.ApproachDef.Conditions;
using static Scripts.Structure.WeaponDefinition.AmmoDef.TrajectoryDef.ApproachDef.FwdRelativeTo;
using static Scripts.Structure.WeaponDefinition.AmmoDef.TrajectoryDef.ApproachDef.ReInitCondition;
using static Scripts.Structure.WeaponDefinition.AmmoDef.TrajectoryDef.ApproachDef.RelativeTo;
using static Scripts.Structure.WeaponDefinition.AmmoDef.TrajectoryDef.ApproachDef.StageEvents;
using static Scripts.Structure.WeaponDefinition.AmmoDef.TrajectoryDef.ApproachDef.UpRelativeTo;
using static Scripts.Structure.WeaponDefinition.AmmoDef.TrajectoryDef.ApproachDef.ModelRelativeTo;
using static Scripts.Structure.WeaponDefinition.AmmoDef.TrajectoryDef.GuidanceType;
using static VRageRender.MyBillboard.BlendTypeEnum;

namespace Scripts
{
    partial class Parts
    {
		private AmmoDef NATO_25x184mm => new AmmoDef 
		{
            AmmoMagazine = "NATO_25x184mm",
            AmmoRound = "NATO_25x184mm",
			TerminalName = "NATO 25mm",
            BaseDamage = 100f,
            Mass = 1f,
            BackKickForce = 100f,
            HardPointUsable = true,
			NpcSafe = true,
            NoGridOrArmorScaling = false,
            Shape = new ShapeDef
            {
                Shape = LineShape,
                Diameter = 1,
            },
            DamageScales = new DamageScaleDef 
			{
                DamageVoxels = false,
                HealthHitModifier = 1.2, 
                Characters = 0.2f,
                Grids = new GridSizeDef
                {
                    Large = 1f,
                    Small = 1f,
                },
                Armor = new ArmorDef
                {
                    Armor = -1f,
                    Light = -1f,
                    Heavy = -1f,
                    NonArmor = -1f,
                },
                Deform = new DeformDef
                {
                    DeformType = NoDeform, //HitBlock, AllDamagedBlocks, NoDeform
                    DeformDelay = 30,
                },
            },
            Trajectory = new TrajectoryDef 
			{
                MaxLifeTime = 3600,
                DesiredSpeed = 1000,
                MaxTrajectory = 1700f,
                SpeedVariance = Random(start: 0, end: 50),
                RangeVariance = Random(start: 0, end: 300),
            },
            AmmoGraphics = new GraphicDef 
			{
                VisualProbability = 0.7f,
				Decals = Common_Ammos_Decals_GunBullet,
                Particles = new AmmoParticleDef
                {
                    Hit = new ParticleDef
                    {
                        Name = "MD_25_Hit", // its Ricochet sparks fly on along the round's path: seen on grazing hits, hidden inside the target head-on
                        ApplyToShield = false,
                        Offset = Vector(x: double.MaxValue, y: double.MaxValue, z: double.MaxValue), // MaxValue aims the particle along the round's flight
                        DisableCameraCulling = false,
                        Extras = new ParticleOptionDef
                        {
                            Scale = 1f,
                            HitPlayChance = 0.4f,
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
                        Length = 16.67f, // DesiredSpeed / 60: one frame of travel (owner's rule, hub GVK-Settings#903)
                        Width = 0.2f, // half the strip's height; the weave and glow sit inside it
                        FactionColor = DontUse,
                        Color = Color(red: 16f, green: 6f, blue: 3f, alpha: 1),
                        Textures = new[] { "GVK_Tracer25_0", "GVK_Tracer25_1", "GVK_Tracer25_2", "GVK_Tracer25_3", "GVK_Tracer25_4", "GVK_Tracer25_5", "GVK_Tracer25_6", "GVK_Tracer25_7", "GVK_Tracer25_8", "GVK_Tracer25_9", "GVK_Tracer25_10", "GVK_Tracer25_11", "GVK_Tracer25_12", "GVK_Tracer25_13", "GVK_Tracer25_14", "GVK_Tracer25_15", },
                        TextureMode = Chaos, // random spiral frame each tick, as real spin outruns 60 fps; Cycle tied the frame to range and froze the stream
                    },
                    Trail = new TrailDef
                    {
                        Enable = true,
                        Textures = new[] { "GVK_TracerWisp", },
                        TextureMode = Normal,
                        DecayTime = 4,
                        Color = Color(red: 8f, green: 2.4f, blue: 1.2f, alpha: 0.8f),
                        Back = false, // starts under the tracer's head, so frames lit shorter than Length leave no gap
                        CustomWidth = 0.2f,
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
                            P0RandomOffset = 0.2f,
                            P1RandomOffset = 0.8f,
                            VelocityInheritence = 0.1f,
                            Color = Color(red: 6f, green: 2f, blue: 0.8f, alpha: 1f),
                            FactionColor = DontUse,
                            BlendType = Standard,
                            Materials = new[] { "GVK_TracerSpark", },
                            Width = 0.06f,
                            WidthFade = true,
                            ColorFade = true,
                            TimeRendered = 8,
                            DelayBetweenSpawns = 2,
                            MaxViewDistance = 300f, // not drawn further out: too thin to see
                            AccelerationSizeMultiplier = 1f,
                        },
                    },
                },
            },
            AmmoAudio = new AmmoAudioDef 
			{
                HitSound = "MD_BulletHit",
                HitPlayChance = 0.15f,
			},
        };

		private AmmoDef NATO_25x184mm_Dual
		{
			get
			{
				var ammo = NATO_25x184mm;
				ammo.AmmoRound = "NATO_25x184mm_Dual";
				ammo.Fragment = new FragmentDef
				{
					AmmoRound = "NATO_25x184mm_Dual_Fragment",
					Fragments = 1,
					Degrees = .15f,
					Reverse = false,
					DropVelocity = true,
					Offset = 0f,
					Radial = 0f,
					MaxChildren = 1,
					IgnoreArming = true,
					ArmWhenHit = false,
					AdvOffset = Vector(x: 0, y: 0, z: 0),
					TimedSpawns = new TimedSpawnDef
					{
						Enable = true,
						Interval = 0,
						StartTime = 0,
						MaxSpawns = 1,
						Proximity = 1700,
						ParentDies = true,
						PointAtTarget = true,
						PointType = Lead,
						DirectAimCone = 5f,
						GroupSize = 1,
						GroupDelay = 1,
					},
				};
				ammo.Trajectory.Guidance = Smart;
				ammo.Trajectory.TargetLossDegree = 0f;
				ammo.Trajectory.TargetLossTime = 0;
				ammo.Trajectory.SpeedVariance = Random(start: 0, end: 0);
				ammo.Trajectory.RangeVariance = Random(start: 0, end: 0);
				ammo.Trajectory.Smarts = new SmartsDef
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
				};
				ammo.AmmoGraphics.VisualProbability = 0.6f;
				ammo.AmmoGraphics.Particles.Hit.Name = "MaterialHit_Metal_GatlingGun";
				ammo.AmmoGraphics.Particles.Hit.DisableCameraCulling = true;
				ammo.AmmoGraphics.Particles.Hit.Extras.Scale = 0.75f;
				ammo.AmmoGraphics.Particles.Hit.Extras.HitPlayChance = 0.2f;
				ammo.AmmoGraphics.Lines.ColorVariance = Random(start: 0f, end: 0f);
				ammo.AmmoGraphics.Lines.WidthVariance = Random(start: -0.05f, end: 0.05f);
				ammo.AmmoGraphics.Lines.Tracer.Length = 25f;
				ammo.AmmoGraphics.Lines.Tracer.Width = 0.10f;
				ammo.AmmoGraphics.Lines.Tracer.Color = Color(red: 33f, green: 15f, blue: 15f, alpha: 1);
				ammo.AmmoGraphics.Lines.Tracer.Textures = new[] { "ProjectileTrailLine" };
				ammo.AmmoGraphics.Lines.OffsetEffect = new OffsetEffectDef();
				return ammo;
			}
		}

		private AmmoDef NATO_25x184mm_Dual_Fragment
        {
            get
            {
                var ammo = NATO_25x184mm;
                ammo.AmmoRound = "NATO_25x184mm_Dual_Fragment";
				ammo.AmmoMagazine = "Energy";
				ammo.HardPointUsable = false;
                return ammo;
            }
        }

		private AmmoDef NATO_25x184mm_CenterAim
        {
            get
            {
                var ammo = NATO_25x184mm;
                ammo.AmmoRound = "NATO_25x184mm_CenterAim";
                ammo.BaseDamage = 0.001f;
                ammo.BackKickForce = 0f;
                ammo.AmmoGraphics.VisualProbability = 0f;
                ammo.AmmoGraphics.Lines.Tracer.Enable = false;
                ammo.AmmoGraphics.AdvancedLines.Enable = false;
                ammo.AmmoAudio.HitSound = "";
                return ammo;
            }
        }
    }
}