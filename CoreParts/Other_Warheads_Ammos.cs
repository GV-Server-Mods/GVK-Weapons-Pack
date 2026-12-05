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

        private AmmoDef Other_Warheads_RegularWarhead_LG_Ammo => new AmmoDef
        {
            AmmoMagazine = "Energy",
            AmmoRound = "Large HE",
            TerminalName = "",
            EnergyCost = 1f,
            BaseDamage = 1,
            HardPointUsable = true,
            EnergyMagazineSize = 1,
            IgnoreVoxels = false,
            IgnoreGrids = false,
            NpcSafe = true,
            NoGridOrArmorScaling = true,
            Fragment = new FragmentDef
            {
                AmmoRound = "Large HE Fragment",
                Fragments = 100,
                Degrees = 360,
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
                    Enable = false,
                    Interval = 0,
                    StartTime = 0,
                    MaxSpawns = 1,
                    Proximity = 1000,
                    ParentDies = true,
                    PointAtTarget = true,
                    PointType = Predict,
                    DirectAimCone = 0f,
                    GroupSize = 1,
                    GroupDelay = 0,
                },
            },
            Pattern = new PatternDef
            {
                Patterns = new[] {
                    "Large HE Particle",
                },
                Mode = Weapon,
                TriggerChance = 1f,
                Random = false,
                RandomMin = 1, 
                RandomMax = 1,
                SkipParent = false,
                PatternSteps = 2,
            },
            Beams = new BeamDef
            {
                Enable = true,
                VirtualBeams = false,
                ConvergeBeams = false,
                RotateRealBeam = false,
                OneParticle = false,
                FakeVoxelHitTicks = 0,
            },
            Trajectory = new TrajectoryDef
            {
                MaxLifeTime = 1,
                DesiredSpeed = 1,
                MaxTrajectory = 1,
            },
        };

        private AmmoDef Other_Warheads_RegularWarhead_LG_Ammo_Particle => new AmmoDef
        {
            AmmoMagazine = "Energy",
            AmmoRound = "Large HE Particle",
            TerminalName = "",
            EnergyCost = 1f,
            BaseDamage = 1,
            HardPointUsable = false,
            EnergyMagazineSize = 1,
            IgnoreVoxels = true,
            IgnoreGrids = true,
            NpcSafe = true,
            NoGridOrArmorScaling = true,
            Trajectory = new TrajectoryDef
            {
                MaxLifeTime = 30,
                DesiredSpeed = 1,
                MaxTrajectory = 1,
            },
            AmmoGraphics = new GraphicDef
            {
                ModelName = "",
                VisualProbability = 1f,
                Particles = new AmmoParticleDef
                {
                    Ammo = new ParticleDef
                    {
                        Name = "Explosion_Warhead_15",
                        Offset = Vector(x: 0, y: 0, z: 0),
                        DisableCameraCulling = false,
                        Extras = new ParticleOptionDef
                        {
                            Scale = 1.5f,
                        },
                    },
                },
            },
            AmmoAudio = new AmmoAudioDef
            {
                TravelSound = "HWR_LargeExplosion",
                HitPlayChance = 1f,
            },
        };

        private AmmoDef Other_Warheads_RegularWarhead_LG_Ammo_Fragment => new AmmoDef
        {
            AmmoMagazine = "Energy",
            AmmoRound = "Large HE Fragment",
            TerminalName = "",
            HybridRound = false,
            EnergyCost = 1f,
            BaseDamage = 2000,
            BaseDamageCutoff = 0,
            HardPointUsable = false,
            EnergyMagazineSize = 1,
            IgnoreWater = false,
            IgnoreVoxels = false,
            IgnoreGrids = false,
            NpcSafe = true,
            NoGridOrArmorScaling = true,
            Sync = new SynchronizeDef
            {
                Full = false,
                PointDefense = false,
                OnHitDeath = false,
            },
            Shape = new ShapeDef
            {
                Shape = LineShape,
                Diameter = -1f,
            },
            ObjectsHit = new ObjectsHitDef
            {
                MaxObjectsHit = 0,
                CountBlocks = false,
                SkipBlocksForAOE = false,
            },
            Beams = new BeamDef
            {
                Enable = true,
                VirtualBeams = false,
                ConvergeBeams = false,
                RotateRealBeam = false,
                OneParticle = false,
                FakeVoxelHitTicks = 0,
            },
            Trajectory = new TrajectoryDef
            {
                MaxLifeTime = 5,
                DesiredSpeed = 1,
                MaxTrajectory = 20f,
                //RangeVariance = Random(start: 0, end: 3), // subtracts value from MaxTrajectory
            },
            AmmoGraphics = new GraphicDef
            {
                VisualProbability = 0.3f,
                Lines = new LineDef
                {
                    ColorVariance = Random(start: 0.5f, end: 1.5f),
                    WidthVariance = Random(start: -0.1f, end: 0.1f),
                    DropParentVelocity = true,
                    Tracer = new TracerBaseDef
                    {
                        Enable = true,
                        Length = 5f,
                        Width = 0.1f,
                        Color = Color(red: 10, green: 5, blue: 2, alpha: 1),
                        FactionColor = DontUse,
                        VisualFadeStart = 0,
                        VisualFadeEnd = 0,
                        AlwaysDraw = false,
                        Textures = new[] {
                            "WeaponLaser",
                        },
                        TextureMode = Normal,
                    },
                    Trail = new TrailDef
                    {
                        Enable = true,
                        AlwaysDraw = false,
                        Textures = new[] {
                            "WeaponTrail",
                        },
                        TextureMode = Normal,
                        DecayTime = 30,
                        Color = Color(red: 10, green: 5, blue: 2, alpha: 1),
                        FactionColor = DontUse,
                        Back = false,
                        CustomWidth = 0,
                        UseWidthVariance = false,
                        UseColorFade = true,
                    },
                },
            },
        };

        private AmmoDef Other_Warheads_RegularWarhead_SG_Ammo
        {
            get
            {
                var ammo = Other_Warheads_RegularWarhead_LG_Ammo;
                ammo.AmmoRound = "Small HE";
				ammo.Fragment.AmmoRound = "Small HE Fragment";
				ammo.Fragment.Fragments = 50;
				ammo.Pattern.Patterns[0] = "Small HE Particle";
                return ammo;
            }
        }


        private AmmoDef Other_Warheads_RegularWarhead_SG_Ammo_Particle
        {
            get
            {
                var ammo = Other_Warheads_RegularWarhead_LG_Ammo_Particle;
                ammo.AmmoRound = "Small HE Particle";
				ammo.AmmoGraphics.Particles.Ammo.Name = "Explosion_Warhead_02";
				ammo.AmmoAudio.TravelSound = "HWR_LargeExplosion";
                return ammo;
            }
        }
		
        private AmmoDef Other_Warheads_RegularWarhead_SG_Ammo_Fragment
        {
            get
            {
                var ammo = Other_Warheads_RegularWarhead_LG_Ammo_Fragment;
                ammo.AmmoRound = "Small HE Fragment";
				ammo.BaseDamage = 1000f;
				ammo.Trajectory.MaxTrajectory = 7.5f;
                return ammo;
            }
        }
    }
}
