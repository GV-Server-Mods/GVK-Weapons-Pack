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
                    Ammo = new ParticleDef
                    {
                        Name = "MD_TracerSparks30", // sparks shed in flight plus a glow light; its DistanceMax 800 keeps it near the camera
                        Offset = Vector(x: 0, y: 0, z: 0),
                        DisableCameraCulling = false,
                        Extras = new ParticleOptionDef
                        {
                            Scale = 1f,
                        },
                    },
                    Hit = new ParticleDef
                    {
                        Name = "MD_30_Hit", // its Ricochet sparks fly on along the round's path: seen on grazing hits, hidden inside the target head-on
                        ApplyToShield = false,
                        Offset = Vector(x: double.MaxValue, y: double.MaxValue, z: double.MaxValue), // MaxValue aims the particle along the round's flight
                        Extras = new ParticleOptionDef
                        {
                            Scale = 1,
                            HitPlayChance = 0.5f,
                            MaxDistance = 3000, // unset = WeaponCore culls hit particles past 600 m; matches MD_30_Hit DistanceMax (owner, 2026-12-22)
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
                        Length = 22.5f, // 1.5 frames of travel, so streaks overlap a little at high rate of fire (owner, 2026-12-21, hub GVK-Settings#903)
                        Width = 0.3f, // half the strip's height; the weave and glow sit inside it
                        Color = Color(red: 15.69f, green: 31.67f, blue: 7.7f, alpha: 1), // yellow-green, 3x the light of 9.91/20.02/4.85 for daylight (owner, 2026-12-22); MD_30_Hit's Ricochet and Sparks match it
                        Textures = new[] { "GVK_Tracer_0", "GVK_Tracer_1", "GVK_Tracer_2", "GVK_Tracer_3", "GVK_Tracer_4", "GVK_Tracer_5", "GVK_Tracer_6", "GVK_Tracer_7", "GVK_Tracer_8", "GVK_Tracer_9", "GVK_Tracer_10", "GVK_Tracer_11", "GVK_Tracer_12", "GVK_Tracer_13", "GVK_Tracer_14", "GVK_Tracer_15", },
                        TextureMode = Chaos, // random spiral frame each tick, as real spin outruns 60 fps; Cycle tied the frame to range and froze the stream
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
                bullet.AmmoMagazine = "Energy";
                bullet.AmmoRound = "AutocannonClip_Drone";
                bullet.BackKickForce = 0f;
                bullet.HardPointUsable = false;
                bullet.Fragment = new FragmentDef { AdvOffset = Vector(x: 0, y: -0.126f, z: 0) }; // down to the Marmot's muzzle
                bullet.AmmoGraphics.Lines.Tracer.Color = Color(red: 22.02f, green: 30.74f, blue: 7.47f, alpha: 1); // yellower than the guns' round, just as bright (owner, 2026-12-24)
                bullet.AmmoAudio.ShotSound = "MD_GatlingBlisterFire";
                return bullet;
            }
        }

	}
}

