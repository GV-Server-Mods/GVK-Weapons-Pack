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
		
        private AmmoDef FireworkBaseWC => new AmmoDef
        {
			AmmoMagazine = "FlareBox",
			AmmoRound = "FireworkRandom",
			TerminalName = "Fireworks (Random)",
			BaseDamage = 1f,
			Mass = 20f,
			Health = 1,
			BackKickForce = 10f,
			HardPointUsable = true,
            NpcSafe = false,
            NoGridOrArmorScaling = true,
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
            Pattern = new PatternDef
            {
                Patterns = new[] {
                    "FireworkYellow",
                    "FireworkBlue",
                    "FireworkGreen",
                    "FireworkRed",
                    "FireworkPink",
                    "FireworkRainbow"
                },
                Mode = Weapon,
                TriggerChance = 1f,
                Random = true,
                RandomMin = 1, 
                RandomMax = 2,
                SkipParent = true,
                PatternSteps = 1,
            },
            AreaOfDamage = new AreaOfDamageDef 
			{
                EndOfLife = new EndOfLifeDef
                {
                    Enable = true,
                    Radius = 1f,
                    Damage = 1f,
                    Depth = 1f,
                    MaxAbsorb = 1f,
                    Falloff = Pooled,
                    ArmOnlyOnHit = false,
                    MinArmingTime = 1,
                    NoVisuals = false,
                    NoSound = false,
                    ParticleScale = 2,
                    CustomParticle = "None",
                    CustomSound = "MD_FireworkExplosion",
                    Shape = Diamond,
                },
            },
			Trajectory = new TrajectoryDef 
			{
				Guidance = None,
				TargetLossDegree = 0f,
				TargetLossTime = 0,
				MaxLifeTime = 240,
				AccelPerSec = 0f,
				DesiredSpeed = 100,
				MaxTrajectory = 300f,
				SpeedVariance = Random(start: 0, end: 10),
				RangeVariance = Random(start: 0, end: 20),
			},
			AmmoGraphics = new GraphicDef 
			{
				ModelName = "",
				VisualProbability = 1f,
				Particles = new AmmoParticleDef
				{
                    Ammo = new ParticleDef
                    {
                        Name = "", //Archer_MissileSmokeTrail
                        Color = Color(red: 1, green: 1, blue: 1, alpha: 1),
                        Offset = Vector(x: 0, y: 0, z: 0f),
                        Extras = new ParticleOptionDef
                        {
                            Loop = true,
                            Restart = false,
                            MaxDistance = 2000,
                            MaxDuration = 0,
                            Scale = 1f,
                        },
                    },
				},
				Lines = new LineDef
				{
                    ColorVariance = Random(start: 0f, end: 2f),
                    WidthVariance = Random(start: -0.1f, end: 0.1f),
					DropParentVelocity = true,
                    Tracer = new TracerBaseDef
                    {
                        Enable = true,
                        Length = 2f,
                        Width = 0.1f,
                        Color = Color(red: 15f, green: 2f, blue: 7f, alpha: 1f),
                        Textures = new[] {"ProjectileTrailLine",},
                    },
					Trail = new TrailDef
					{
						Enable = true,
						Textures = new[] {"WeaponLaser",},
						DecayTime = 50,
						Color = Color(red: 0.2f, green: 0.2f, blue: 0.2f, alpha: 1f),
						Back = false,
						CustomWidth = 0.2f,
						UseWidthVariance = false,
						UseColorFade = true,
					},
				},
			},
			AmmoAudio = new AmmoAudioDef 
			{
                TravelSound = "ArcFlareFlightSound",
				HitSound = "",
                ShotSound = "",
                ShieldHitSound = "",
                PlayerHitSound = "",
                VoxelHitSound = "",
                FloatingHitSound = "",
                HitPlayChance = 1f,
                HitPlayShield = true,
			},
        };

        private AmmoDef FireworkRainbowWC
        {
            get
            {
                var ammo = FireworkBaseWC;
                ammo.AmmoRound = "FireworkRainbow";
                ammo.TerminalName = "Fireworks (Rainbow)";
				ammo.Pattern.Mode = Never;
                ammo.AreaOfDamage.EndOfLife.CustomParticle = "Explosion_Firework_Rainbow";
				ammo.AmmoAudio.ShotSound = "MD_FireworkLaunch";
				ammo.AmmoGraphics.Lines.Tracer.Color = Color(red: 10f, green: 10f, blue: 10f, alpha: 1f);
                return ammo;
            }
        }

        private AmmoDef FireworkGreenWC
        {
            get
            {
                var ammo = FireworkBaseWC;
                ammo.AmmoRound = "FireworkGreen";
                ammo.TerminalName = "Fireworks (Green)";
				ammo.Pattern.Mode = Never;
                ammo.AreaOfDamage.EndOfLife.CustomParticle = "Explosion_Firework_Green";
				ammo.AmmoAudio.ShotSound = "MD_FireworkLaunch";
				ammo.AmmoGraphics.Lines.Tracer.Color = Color(red: 1f, green: 10f, blue: 2f, alpha: 1f);
                return ammo;
            }
        }

        private AmmoDef FireworkRedWC
        {
            get
            {
                var ammo = FireworkBaseWC;
                ammo.AmmoRound = "FireworkRed";
                ammo.TerminalName = "Fireworks (Red)";
				ammo.Pattern.Mode = Never;
                ammo.AreaOfDamage.EndOfLife.CustomParticle = "Explosion_Firework_Red";
				ammo.AmmoAudio.ShotSound = "MD_FireworkLaunch";
				ammo.AmmoGraphics.Lines.Tracer.Color = Color(red: 10f, green: 1f, blue: 1f, alpha: 1f);
                return ammo;
            }
        }

        private AmmoDef FireworkPinkWC
        {
            get
            {
                var ammo = FireworkBaseWC;
                ammo.AmmoRound = "FireworkPink";
                ammo.TerminalName = "Fireworks (Pink)";
				ammo.Pattern.Mode = Never;
                ammo.AreaOfDamage.EndOfLife.CustomParticle = "Explosion_Firework_Pink";
				ammo.AmmoAudio.ShotSound = "MD_FireworkLaunch";
				ammo.AmmoGraphics.Lines.Tracer.Color = Color(red: 10f, green: 3f, blue: 7f, alpha: 1f);
                return ammo;
            }
        }

        private AmmoDef FireworkYellowWC
        {
            get
            {
                var ammo = FireworkBaseWC;
                ammo.AmmoRound = "FireworkYellow";
                ammo.TerminalName = "Fireworks (Yellow)";
				ammo.Pattern.Mode = Never;
                ammo.AreaOfDamage.EndOfLife.CustomParticle = "Explosion_Firework_Yellow";
				ammo.AmmoAudio.ShotSound = "MD_FireworkLaunch";
				ammo.AmmoGraphics.Lines.Tracer.Color = Color(red: 10f, green: 9f, blue: 1f, alpha: 1f);
                return ammo;
            }
        }

        private AmmoDef FireworkBlueWC
        {
            get
            {
                var ammo = FireworkBaseWC;
                ammo.AmmoRound = "FireworkBlue";
                ammo.TerminalName = "Fireworks (Blue)";
				ammo.Pattern.Mode = Never;
                ammo.AreaOfDamage.EndOfLife.CustomParticle = "Explosion_Firework_Blue";
				ammo.AmmoAudio.ShotSound = "MD_FireworkLaunch";
				ammo.AmmoGraphics.Lines.Tracer.Color = Color(red: 1f, green: 2f, blue: 10f, alpha: 1f);
                return ammo;
            }
        }

        private AmmoDef FlareWC => new AmmoDef
        {
            AmmoMagazine = "FlareClip",
            AmmoRound = "Flare",
            BaseDamage = 1f,
            Mass = 50f,
            Health = 1,
            BackKickForce = 10f,
            HardPointUsable = true,
            IgnoreVoxels = false,
            NpcSafe = false,
            NoGridOrArmorScaling = true,
            Shape = new ShapeDef
            {
                Shape = LineShape,
                Diameter = 1,
            },
            DamageScales = new DamageScaleDef
            {
                MaxIntegrity = 0f,
                DamageVoxels = false,
                HealthHitModifier = 1,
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
                    AreaEffect = Energy,
                    Detonation = Energy,
                    Shield = Energy,
                },
            },
            Ewar = new EwarDef
            {
                Enable = true,
                Type = AntiSmartv2,
                Mode = Field,
                Strength = 99f,
                Radius = 700f,
                Duration = 1000,
                StackDuration = true,
                Depletable = false,
                MaxStacks = 1,
                NoHitParticle = true,
                Force = new PushPullDef
                {
                    ForceFrom = ProjectileLastPosition,
                    ForceTo = HitPosition,
                    Position = TargetCenterOfMass,
                    DisableRelativeMass = false,
                    TractorRange = 0,
                    ShooterFeelsForce = false,
                },
                Field = new FieldDef
                {
                    Interval = 30,
                    PulseChance = 5,
                    GrowTime = 60,
                    HideModel = true,
                    ShowParticle = true,
                    TriggerRange = 1000f,
                    Particle = new ParticleDef
                    {
                        Name = "",
                        Extras = new ParticleOptionDef
                        {
                            Scale = 1,
                        },
                    },
                },
            },
            Trajectory = new TrajectoryDef
            {
                Guidance = None,
                TargetLossDegree = 0f,
                TargetLossTime = 0,
                MaxLifeTime = 1200,
                DesiredSpeed = 50,
                MaxTrajectory = 1500f,
                GravityMultiplier = 0.75f,
                SpeedVariance = Random(start: 0, end: 10),
            },
            AmmoGraphics = new GraphicDef
            {
                ModelName = "",
                VisualProbability = 1f,
                ShieldHitDraw = false,
                Particles = new AmmoParticleDef
                {
                    Ammo = new ParticleDef
                    {
                        Name = "", //Smoke_Flare this seemed to stop working correctly on ewar
                        Offset = Vector(x: 0, y: 0, z: 0),
                        DisableCameraCulling = false,
                        Extras = new ParticleOptionDef
                        {
                            Scale = 1,
                        },
                    },
                    Hit = new ParticleDef
                    {
                        Name = "Explosion_Flare", //Explosion_Flare
                        ApplyToShield = false,
                        Color = Color(red: 1, green: 1, blue: 1, alpha: 1),
                        Offset = Vector(x: 0, y: 0, z: 0),
                        Extras = new ParticleOptionDef
                        {
                            Loop = false,
                            Restart = false,
                            MaxDistance = 2000,
                            MaxDuration = 0,
                            Scale = 1f,
                            HitPlayChance = 1f,
                        },
                    },
                },
                Lines = new LineDef
                {
                    ColorVariance = Random(start: -1f, end: 1f),
                    WidthVariance = Random(start: -0.2f, end: 0.2f),
                    DropParentVelocity = false,

                    Tracer = new TracerBaseDef
                    {
                        Enable = true,
                        Length = 1f,
                        Width = 0.5f,
                        Color = Color(red: 100, green: 20, blue: 10f, alpha: 1),
                        FactionColor = DontUse,
                        VisualFadeStart = 0,
                        VisualFadeEnd = 0,
                        AlwaysDraw = true,
                        Textures = new[] {
                            "ProjectileTrailLine",
                        },
                        TextureMode = Normal,
                     },
                },
            },
            AmmoAudio = new AmmoAudioDef
            {
                TravelSound = "ArcFlareFlightSound",
                HitSound = "",
                ShotSound = "MD_FireworkLaunch",
                ShieldHitSound = "",
                PlayerHitSound = "",
                VoxelHitSound = "",
                FloatingHitSound = "",
                HitPlayChance = 1f,
                HitPlayShield = true,
            },
        };

        // WeaponCore only auto-fires a fixed weapon at a projectile when its own ammo is Smart (SessionUpdate.cs AiShooting).
        // NoSteering keeps the flare flying straight; IgnoreAntiSmarts stops other flares decoying it.
        // FlareWC stays dumb for the handheld flare gun.
        private AmmoDef FlareWC_Smart
        {
            get
            {
                var ammo = FlareWC;
                ammo.AmmoRound = "Smart Flare";
                ammo.Trajectory.Guidance = Smart;
                ammo.Trajectory.Smarts = new SmartsDef
                {
                    NoSteering = true,
                    KeepAliveAfterTargetLoss = true,
                    IgnoreAntiSmarts = true,
                };
                return ammo;
            }
        }

        // Player and NPC launchers fire it from Keen's Countermeasure Flares box (FlareBox); NPC launchers also take FlareClip (FlareWC_Smart).
        private AmmoDef FlareBoxWC
        {
            get
            {
                var ammo = FlareWC_Smart;
                ammo.AmmoMagazine = "FlareBox";
                ammo.AmmoRound = "Box Flare";
                ammo.TerminalName = "Flares";
                return ammo;
            }
        }

    }
}

