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
using static Scripts.Structure.WeaponDefinition.AmmoDef.TrajectoryDef.ApproachDef.ModelRelativeTo;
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
using static Scripts.Structure.WeaponDefinition.AmmoDef.GraphicDef.AdvBillboardsDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.GraphicDef.LineDef.FactionColor;
using static Scripts.Structure.WeaponDefinition.AmmoDef.GraphicDef.LineDef.TracerBaseDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.GraphicDef.LineDef.Texture;
using static Scripts.Structure.WeaponDefinition.AmmoDef.GraphicDef.DecalDef;
using static Scripts.Structure.WeaponDefinition.AmmoDef.DamageScaleDef.DamageTypes.Damage;

namespace Scripts
{
    partial class Parts
    {
		const int MarmotTrailTicks = 4; // a new piece of trail this often

		// Near, the trail is thin enough for its square front end to hide inside the drone's tail; further off it has to be wider to be seen.
		private AdvBillboardsDef MarmotSmoke => new AdvBillboardsDef
		{
			Enable = true,
			UseModelRotation = true,
			AdvTrails = new[] { MarmotTrail(0.48f, 0, 150), MarmotTrail(0.85f, 150, 400), MarmotTrail(1.5f, 400, 0) },
		};

		private Trail MarmotTrail(float width, float from, float to)
		{
			// Each piece keeps the picture it was made with, so the first six fade the trail in. The list has to outlast the flight, or it starts over.
			var pictures = new string[21600 / MarmotTrailTicks + 100];
			for (var i = 0; i < pictures.Length; i++) pictures[i] = i < 6 ? "MD_TrailStart_" + i : "WeaponTrail";
			return new Trail
			{
				P0 = Vector(x: 0f, y: 0.12f, z: 1.6f),
				Color = Color(red: 1.01f, green: 1.10f, blue: 1.3f, alpha: 1f),
				FactionColor = DontUse,
				Materials = from == 0 ? pictures : new[] { "WeaponTrail" },
				Width = width,
				ColorFade = true,
				DelayBetweenSpawns = MarmotTrailTicks - 1,
				TimeRendered = 150,
				MinViewDistance = from,
				MaxViewDistance = to,
			};
		}

		private AmmoDef Others_Drone_Offense_Advanced => new AmmoDef
		{
			AmmoMagazine = "Others_Drone_Falcon",
			AmmoRound = "Offense Marmot V2",
			BaseDamage = 1f,
			Mass = 500f,
			Health = 200f,
			BackKickForce = 5f,
			HardPointUsable = true,
			NpcSafe = true,
			NoGridOrArmorScaling = true,
			Sync = Common_Ammos_Synchronize_Full,
			Fragment = new FragmentDef
			{
				AmmoRound = "AutocannonClip_Drone",
				Fragments = 1,
				Degrees = 1f, // up to 0.5 degrees off aim: WeaponCore halves this one
				Reverse = false,
				DropVelocity = false,
				Offset = 1.645f, // the muzzle
				Radial = 0f,
				MaxChildren = 0,
				IgnoreArming = true,
				ArmWhenHit = false,
				TimedSpawns = new TimedSpawnDef
				{
					Enable = true,
					Interval = 2,
					StartTime = 0,
					MaxSpawns = 650,
					Proximity = 1000,
					ParentDies = false,
					PointAtTarget = true,
					PointType = Lead,
					DirectAimCone = 180f,
					GroupSize = 20,
					GroupDelay = 171,
				},
			},
			AreaOfDamage = new AreaOfDamageDef
			{
				EndOfLife = new EndOfLifeDef
				{
					Enable = true,
					Radius = 5f,
					Damage = 20000f,
					Depth = 5f,
					MaxAbsorb = 0f,
					Falloff = Pooled,
					ArmOnlyOnHit = false,
					MinArmingTime = 0,
					NoVisuals = false,
					NoSound = false,
					ParticleScale = 1.5f,
					CustomParticle = "MD_FlakExplosion",
					CustomSound = "HWR_SmallExplosion",
					Shape = Diamond,
				},
			},
			Trajectory = new TrajectoryDef
			{
				Guidance = Smart,
				MaxLifeTime = 10800,
				AccelPerSec = 300f, // starts a drone at a 60th of this, 5 m/s; less, and it drops behind the slide out of the bay
				DesiredSpeed = 150,
				MaxTrajectory = 30000f,
				GravityMultiplier = 0.001f, // makes ModelUp count gravity; the drone itself falls 1 cm/s² at most
				SpeedVariance = Random(start: 0, end: 0),
				Smarts = new SmartsDef
				{
					SteeringLimit = 150,
					Inaccuracy = 0f,
					Aggressiveness = 2.5f,
					MaxLateralThrust = 0.8f,
					NavAcceleration = -1f, // <0 truly disables twitchy proportional snap (0 defaulted to 1/2 aggressiveness)
					TrackingDelay = 20, // metres past the slide; sooner, and it slides sideways through its first turn
					AccelClearance = false,
					MaxChaseTime = 0,
					OverideTarget = true,
					CheckFutureIntersection = true,
					FutureIntersectionRange = 0,
					MaxTargets = 0,
					NoTargetExpire = true,
					Roam = true,
					KeepAliveAfterTargetLoss = false,
					OffsetRatio = 0.05f,
					OffsetTime = 90,
					OffsetMinRange = 0,
					FocusOnly = false,
					FocusEviction = false,
					ScanRange = 3000,
					NoSteering = false,
					MinTurnSpeed = 50,
					NoTargetApproach = false, // Skips approach until target is acquired (prevents Frame-1 zero-target leash trips)
					AltNavigation = false,
					IgnoreAntiSmarts = false,
				},
				Approaches = new[]
				{
					new ApproachDef
					{
						RestartCondition = MoveToNext,
						Operators = StartAnd_EndOr,
						CanExpireOnceStarted = true,
						ForceRestart = false,

						StartCondition1 = Spawn,
						StartCondition2 = Ignore,
						EndCondition1 = RelativeSpawns,
						EndCondition2 = DistanceToTarget,
						EndCondition3 = EnemyTargetLoss,
						EndCondition4 = Ignore,
						EndCondition5 = Ignore,

						Start1Value = 1,
						Start2Value = 0,
						End1Value = 640, // whole bursts, or it dives in the middle of one
						End2Value = 3500,
						End3Value = 720,
						End4Value = 0,
						End5Value = 0,

						StartEvent = DoNothing,
						EndEvent = DoNothing,

						Forward = ForwardTargetDirection,
						Up = UpRelativeToGravity,
						PositionB = Surface,
						PositionC = Target,
						Elevation = Target,

						AdjustForward = true,
						AdjustUp = true,
						AdjustPositionB = true,
						AdjustPositionC = true,
						LeadRotateElevatePositionB = false, // Must be false; Forward points radially inward, not tangential
						LeadRotateElevatePositionC = false,
						TrajectoryRelativeToB = false, // Orbits Target (PositionC); true causes self-orbit figure-8s
						ElevationRelativeToC = false,

						AlternateModelForwardUp = true, // Banks into its turns; else the drone keeps the bay's up all flight
						ModelForwards = ModelNone,
						ModelUp = ModelAcceleration,
						ModelMaximumAngleToRotate = 60, // slower and it slides sideways through quick turns, faster rolls it over on dunes

						AngleOffset = 0,
						ElevationTolerance = 0,
						TrackingDistance = 0,
						DesiredElevation = 200,

						LeadDistance = 0, // Must be 0; radial lead pulls orbit center down into valleys/basins
						PushLeadByTravelDistance = false,

						AccelMulti = 0.6667f, // turns at 200 m/s²; the 300 is for the launch
						DeAccelMulti = 0,
						TotalAccelMulti = 0,
						SpeedCapMulti = 1f,

						Orbit = true,
						OrbitRadius = 600,
						OffsetMinRadius = 4, // shifts the circle's middle; the drone steers only 100 m ahead, so 10 already makes it swerve
						OffsetMaxRadius = 4,
						OffsetTime = 180,

						NoTimedSpawns = false,
						DisableAvoidance = false,
						IgnoreAntiSmart = true,
						HeatRefund = 0,
						ReloadRefund = false,
						ToggleIngoreVoxels = false,
						SelfAvoidance = true,
						TargetAvoidance = true,
						SelfPhasing = false,
						SwapNavigationType = false,
						DockOnEnd = false,
					},
					new ApproachDef // the last dive: plain flight at the target, at the circle's turning, still banking
					{
						RestartCondition = MoveToNext,
						Operators = StartAnd_EndOr,
						CanExpireOnceStarted = true,
						ForceRestart = false,

						StartCondition1 = ReaquiredTarget, // 0 = only with a target; else it would dive at the last place it saw one
						StartCondition2 = Ignore,
						EndCondition1 = Ignore,
						EndCondition2 = Ignore,
						EndCondition3 = Ignore,
						EndCondition4 = Ignore,
						EndCondition5 = Ignore,

						Start1Value = 0,
						Start2Value = 0,

						StartEvent = DoNothing,
						EndEvent = DoNothing,

						Forward = ForwardTargetDirection,
						Up = UpRelativeToGravity,
						PositionB = Target,
						PositionC = Target,
						Elevation = Nothing,

						AdjustForward = true,
						AdjustUp = true,
						AdjustPositionB = true,
						AdjustPositionC = true,

						AlternateModelForwardUp = true,
						ModelForwards = ModelNone,
						ModelUp = ModelAcceleration,
						ModelMaximumAngleToRotate = 90, // the pull into the dive turns up to 97 degrees a second

						AccelMulti = 0.6667f,
						SpeedCapMulti = 1f,

						Orbit = false,
						NoTimedSpawns = false,
						DisableAvoidance = false,
						IgnoreAntiSmart = false,
						ToggleIngoreVoxels = false,
						SelfAvoidance = false,
						TargetAvoidance = false,
						SelfPhasing = false,
						SwapNavigationType = false,
						DockOnEnd = false,
					},
				},
			},
			AmmoGraphics = new GraphicDef
			{
				ModelName = "\\Models\\GVK_MarmotDrone\\GVK_MarmotDrone.mwm",
				VisualProbability = 1f,
				ShieldHitDraw = true,
				Particles = new AmmoParticleDef
				{
					Ammo = new ParticleDef
					{
						Name = "MDB_Drone_Thruster",
						Color = Color(red: 25, green: 25, blue: 25, alpha: 1),
						Offset = Vector(x: 0, y: 0.42f, z: 2.43f),
						Extras = new ParticleOptionDef
						{
							Scale = 1f,
						},
					},
					Hit = new ParticleDef
					{
						Name = "MD_FlakExplosion",
						Color = Color(red: 1, green: 1, blue: 1, alpha: 1),
						Offset = Vector(x: 0, y: 0, z: 0),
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
					Tracer = new TracerBaseDef
					{
						Enable = true,
						Length = 15f,
						Width = 0.5f,
						Color = Color(red: 1f, green: 1f, blue: 1f, alpha: 0f),
						Textures = new[] { "MD_MissileThrustFlame" },
					},
				},
				AdvancedLines = MarmotSmoke,
			},
			AmmoAudio = new AmmoAudioDef
			{
				TravelSound = "MD_MarmotEngine",
				HitSound = "HWR_SmallExplosion",
				ShotSound = "",
				ShieldHitSound = "",
				PlayerHitSound = "",
				VoxelHitSound = "",
				FloatingHitSound = "",
				HitPlayChance = 1f,
				HitPlayShield = true,
			},
		};

		private AmmoDef Others_Drone_Defense_Main => new AmmoDef
		{
			AmmoMagazine = "Others_Drone_Falcon",
			AmmoRound = "Defense Marmot Mode", 
			BaseDamage = 1f,
			Mass = 500f,
			Health = 200f,
			BackKickForce = 5f,
			HardPointUsable = true,
			NpcSafe = true,
			NoGridOrArmorScaling = true,
			Sync = Common_Ammos_Synchronize_Full,
			Fragment = new FragmentDef
			{
				AmmoRound = "AutocannonClip_Drone",
				Fragments = 1,
				Degrees = 1f, // up to 0.5 degrees off aim: WeaponCore halves this one
				Reverse = false,
				DropVelocity = false,
				Offset = 1.645f, // the muzzle
				Radial = 0f,
				MaxChildren = 0,
				IgnoreArming = true,
				ArmWhenHit = false,
				TimedSpawns = new TimedSpawnDef
				{
					Enable = true,
					Interval = 2,
					StartTime = 0,
					MaxSpawns = 1300, // twice Offense's, about 3 minutes of fire
					Proximity = 2000, // as far as the round flies
					ParentDies = true, // an empty drone still in the air would keep the bay from launching a new one
					PointAtTarget = true,
					PointType = Lead,
					DirectAimCone = 180f,
					GroupSize = 20,
					GroupDelay = 111,
				},
			},
			AreaOfDamage = new AreaOfDamageDef
			{
				EndOfLife = new EndOfLifeDef
				{
					Enable = true,
					Radius = 5f,
					Damage = 20000f,
					Depth = 5f,
					MaxAbsorb = 0f,
					Falloff = Pooled,
					ArmOnlyOnHit = false,
					MinArmingTime = 0,
					NoVisuals = false,
					NoSound = false,
					ParticleScale = 1.5f,
					CustomParticle = "MD_FlakExplosion",
					CustomSound = "HWR_SmallExplosion",
					Shape = Diamond,
				},
			},
			Trajectory = new TrajectoryDef
			{
				Guidance = Smart,
				MaxLifeTime = 21600,
				AccelPerSec = 300f, // starts a drone at a 60th of this, 5 m/s; less, and it drops behind the slide out of the bay
				DesiredSpeed = 150,
				MaxTrajectory = 30000f,
				GravityMultiplier = 0.001f, // makes ModelUp count gravity; the drone itself falls 1 cm/s² at most
				SpeedVariance = Random(start: 0, end: 0),
				Smarts = new SmartsDef
				{
					SteeringLimit = 150,
					Inaccuracy = 0f,
					Aggressiveness = 2.5f,
					MaxLateralThrust = 0.8f,
					NavAcceleration = -1f, // <0 truly disables twitchy proportional snap
					TrackingDelay = 20, // metres past the slide; sooner, and it slides sideways through its first turn
					AccelClearance = false,
					MaxChaseTime = 180,
					OverideTarget = true,
					CheckFutureIntersection = true,
					FutureIntersectionRange = 0,
					MaxTargets = 0,
					NoTargetExpire = false,
					Roam = true,
					KeepAliveAfterTargetLoss = true,
					OffsetRatio = 0.05f,
					OffsetTime = 90,
					OffsetMinRange = 0,
					FocusOnly = false,
					FocusEviction = false,
					ScanRange = 3000,
					NoSteering = false,
					MinTurnSpeed = 50,
					NoTargetApproach = true,
					AltNavigation = false,
					IgnoreAntiSmarts = false,
				},
				Approaches = new[]
				{
					new ApproachDef
					{
						RestartCondition = MoveToNext,
						Operators = StartAnd_EndOr,
						CanExpireOnceStarted = true,
						ForceRestart = false,

						StartCondition1 = Spawn,
						StartCondition2 = Ignore,
						EndCondition1 = Lifetime,
						EndCondition2 = Ignore,
						EndCondition3 = Ignore,
						EndCondition4 = Ignore,
						EndCondition5 = Ignore,

						Start1Value = 1,
						Start2Value = 0,
						End1Value = 21600,
						End2Value = 0,
						End3Value = 0,
						End4Value = 0,
						End5Value = 0,

						StartEvent = DoNothing,
						EndEvent = EndProjectile,

						Forward = ForwardRelativeToShooter,
						Up = UpRelativeToGravity,
						PositionB = Surface,
						PositionC = Shooter,
						Elevation = Target,

						AdjustForward = true,
						AdjustUp = true,
						AdjustPositionB = true,
						AdjustPositionC = true,
						LeadRotateElevatePositionB = false,
						LeadRotateElevatePositionC = false,
						TrajectoryRelativeToB = false,
						ElevationRelativeToC = false,

						AlternateModelForwardUp = true, // Banks into its turns; else the drone keeps the bay's up all flight
						ModelForwards = ModelNone,
						ModelUp = ModelAcceleration,
						ModelMaximumAngleToRotate = 60, // slower and it slides sideways through quick turns, faster rolls it over on dunes

						AngleOffset = 0,
						ElevationTolerance = 0,
						TrackingDistance = 0,
						DesiredElevation = 150,

						LeadDistance = 0,
						PushLeadByTravelDistance = false,

						AccelMulti = 0.6667f, // turns at 200 m/s²; the 300 is for the launch
						DeAccelMulti = 0,
						TotalAccelMulti = 0,
						SpeedCapMulti = 1f,

						Orbit = true,
						OrbitRadius = 300,
						OffsetMinRadius = 4, // shifts the circle's middle; the drone steers only 50 m ahead, so 10 already makes it swerve
						OffsetMaxRadius = 4,
						OffsetTime = 180,

						NoTimedSpawns = false,
						DisableAvoidance = false,
						IgnoreAntiSmart = true,
						HeatRefund = 0,
						ReloadRefund = false,
						ToggleIngoreVoxels = false,
						SelfAvoidance = true,
						TargetAvoidance = true,
						SelfPhasing = false,
						SwapNavigationType = false,
						DockOnEnd = false,
					},
				},
			},
			AmmoGraphics = new GraphicDef
			{
				ModelName = "\\Models\\GVK_MarmotDrone\\GVK_MarmotDrone.mwm",
				VisualProbability = 1f,
				ShieldHitDraw = true,
				Particles = new AmmoParticleDef
				{
					Ammo = new ParticleDef
					{
						Name = "MDB_Drone_Thruster",
						Color = Color(red: 25, green: 25, blue: 25, alpha: 1),
						Offset = Vector(x: 0, y: 0.42f, z: 2.43f),
						Extras = new ParticleOptionDef
						{
							Scale = 1f,
						},
					},
					Hit = new ParticleDef
					{
						Name = "MD_FlakExplosion",
						Color = Color(red: 1, green: 1, blue: 1, alpha: 1),
						Offset = Vector(x: 0, y: 0, z: 0),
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
					Tracer = new TracerBaseDef
					{
						Enable = true,
						Length = 15f,
						Width = 0.5f,
						Color = Color(red: 1f, green: 1f, blue: 1f, alpha: 0f),
						Textures = new[] { "MD_MissileThrustFlame" },
					},
				},
				AdvancedLines = MarmotSmoke,
			},
			AmmoAudio = new AmmoAudioDef
			{
				TravelSound = "MD_MarmotEngine",
				HitSound = "HWR_SmallExplosion",
				ShotSound = "",
				ShieldHitSound = "",
				PlayerHitSound = "",
				VoxelHitSound = "",
				FloatingHitSound = "",
				HitPlayChance = 1f,
				HitPlayShield = true,
			},
		};

        private AmmoDef Others_Drone_Gunship => new AmmoDef
        {
            AmmoMagazine = "Energy",
            AmmoRound = "Others_Drone_Gunship",
            BaseDamage = 2500f,
            Mass = 20f,
            Health = 0,
            BackKickForce = 0f,
            HardPointUsable = false,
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
                    Enable = false,
                    Radius = 4f,
                    Damage = 2500f,
                    Depth = 4f,
                    MaxAbsorb = 0f,
                    Falloff = Pooled,
                    ArmOnlyOnHit = true,
                    MinArmingTime = 0,
                    NoVisuals = false,
                    NoSound = false,
                    ParticleScale = 1,
                    CustomParticle = "none",
                    CustomSound = "soundName",
                    Shape = Diamond,
                },
            },
            Trajectory = new TrajectoryDef 
			{
                Guidance = None,
                MaxLifeTime = 420,
                DesiredSpeed = 500,
                MaxTrajectory = 1500f,
                SpeedVariance = Random(start: 0, end: 50),
                RangeVariance = Random(start: 0, end: 50),
            },
            AmmoGraphics = new GraphicDef 
			{
                ModelName = "",
                VisualProbability = 1f,
                Decals = new DecalDef
                {
                    MaxAge = 3600,
                    Map = new[]
                    {
                        new TextureMapDef
                        {
                            HitMaterial = "Metal",
                            DecalMaterial = "GunBullet",
                        },
                        new TextureMapDef
                        {
                            HitMaterial = "Glass",
                            DecalMaterial = "GunBullet",
                        },
						new TextureMapDef
                        {
                            HitMaterial = "Soil",
                            DecalMaterial = "GunBullet",
                        },
						new TextureMapDef
                        {
                            HitMaterial = "Wood",
                            DecalMaterial = "GunBullet",
                        },
						new TextureMapDef
                        {
                            HitMaterial = "GlassOpaque",
                            DecalMaterial = "GunBullet",
                        },
						new TextureMapDef
                        {
                            HitMaterial = "Stone",
                            DecalMaterial = "GunBullet",
                        },
						new TextureMapDef
						{
                            HitMaterial = "Rock",
                            DecalMaterial = "GunBullet",
                        },
						new TextureMapDef
						{
                            HitMaterial = "Ice",
                            DecalMaterial = "GunBullet",
                        },
						new TextureMapDef
						{
                            HitMaterial = "Soil",
                            DecalMaterial = "GunBullet",
                        },
                    },
                },
                Particles = new AmmoParticleDef
                {
                    Hit = new ParticleDef
                    {
                        Name = "MD_GunshipExplosion",  //MaterialHit_Metal_GatlingGun
                        ApplyToShield = false,
                        Offset = Vector(x: 0, y: 0, z: 0),
                        Extras = new ParticleOptionDef
                        {
                            Scale = 1,
                            HitPlayChance = 0.5f,
                            MaxDistance = 1500, // unset = WC culls hit particles past 600 m
                        },
                    },
                },
                Lines = new LineDef
                {
                    ColorVariance = Random(start: 0f, end: 10f),
                    WidthVariance = Random(start: -0.05f, end: 0.05f),
                    DropParentVelocity = false,
                    Tracer = new TracerBaseDef
                    {
                        Enable = true,
                        Length = 10f,
                        Width = 0.5f,
                        Color = Color(red: 30f, green: 20, blue: 10f, alpha: 1),
                        VisualFadeStart = 0,
                        VisualFadeEnd = 0,
                        Textures = new[] {"ProjectileTrailLine",},
                    },
                },
            },
            AmmoAudio = new AmmoAudioDef 
			{
                TravelSound = "",
                HitSound = "DOK_GunshipExplosion", // AutocannonExplosion
                ShotSound = "MD_GatlingBlisterFire",
                ShieldHitSound = "",
                PlayerHitSound = "DOK_GunshipExplosion",
                VoxelHitSound = "DOK_GunshipExplosion",
                FloatingHitSound = "",
                HitPlayChance = 1f,
                HitPlayShield = true,
            },
        };

    }
}
