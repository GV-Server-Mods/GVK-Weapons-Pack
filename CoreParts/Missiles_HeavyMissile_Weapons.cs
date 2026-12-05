using VRageMath;
using System.Collections.Generic;
using static Scripts.Structure;
using static Scripts.Structure.WeaponDefinition;
using static Scripts.Structure.WeaponDefinition.ModelAssignmentsDef;
using static Scripts.Structure.WeaponDefinition.HardPointDef;
using static Scripts.Structure.WeaponDefinition.HardPointDef.Prediction;
using static Scripts.Structure.WeaponDefinition.TargetingDef.BlockTypes;
using static Scripts.Structure.WeaponDefinition.TargetingDef.Threat;
using static Scripts.Structure.WeaponDefinition.TargetingDef;
using static Scripts.Structure.WeaponDefinition.TargetingDef.CommunicationDef.Comms;
using static Scripts.Structure.WeaponDefinition.TargetingDef.CommunicationDef.SecurityMode;
using static Scripts.Structure.WeaponDefinition.HardPointDef.HardwareDef;
using static Scripts.Structure.WeaponDefinition.HardPointDef.HardwareDef.HardwareType;

namespace Scripts
{
    partial class Parts
    {
        WeaponDefinition tukkaLauncher01 => new WeaponDefinition
        {
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[] 
				{
                    new MountPointDef 
					{
                        SubtypeId = "missileBattery01",
                        SpinPartId = "None",
                        MuzzlePartId = "MissileTurretBarrels",
                        AzimuthPartId = "MissileTurretBase1",
                        ElevationPartId = "MissileTurretBarrels",
                        DurabilityMod = 0.5f,
                        IconName = ""
                    },
                    new MountPointDef 
					{
                        SubtypeId = "missileBattery01_NPC",
                        SpinPartId = "None",
                        MuzzlePartId = "MissileTurretBarrels",
                        AzimuthPartId = "MissileTurretBase1",
                        ElevationPartId = "MissileTurretBarrels",
                        DurabilityMod = 0.5f,
                        IconName = ""
                    },
                },
                Muzzles = new[] 
				{
                    "muzzle_projectile_1",
                    "muzzle_projectile_2",
                    "muzzle_projectile_3",
                    "muzzle_projectile_4",
                    "muzzle_projectile_5",
                    "muzzle_projectile_6",
                    "muzzle_projectile_7",
                    "muzzle_projectile_8",
                    "muzzle_projectile_9",
                    "muzzle_projectile_10",
                    "muzzle_projectile_11",
                    "muzzle_projectile_12",
                    "muzzle_projectile_13",
                    "muzzle_projectile_14",
                    "muzzle_projectile_15",
                    "muzzle_projectile_16",
                    "muzzle_projectile_17",
                    "muzzle_projectile_18",
                    "muzzle_projectile_19",
                },
                Ejector = "",
                Scope = "scope",
            },
            Targeting = new TargetingDef
            {
                Threats = new[] 
				{
                    Grids,
                },
                SubSystems = new[] 
				{
                   Offense, Jumping, Utility, Power, Thrust, Production,
                },
                ClosestFirst = false,
                IgnoreDumbProjectiles = false,
                LockedSmartOnly = false,
                MinTargetDistance = 0,
                MaxTargetDistance = 3000,
                TopTargets = 1,
                TopBlocks = 0,
                StopTrackingSpeed = 1000,
            },
            HardPoint = new HardPointDef
            {
                PartName = "Tuukka MLRS",
                DeviateShotAngle = 1f,
                AimingTolerance = 2,
                AimLeadingPrediction = Off,
                NpcSafe = true,
                Ui = Common_Weapons_Hardpoint_Ui_ROFOnly,
                Ai = Common_Weapons_Hardpoint_Ai_BasicTurret,
                HardWare = new HardwareDef
                {
                    RotateRate = 0.01f,
                    ElevateRate = 0.01f,
                    MinAzimuth = -180,
                    MaxAzimuth = 180,
                    MinElevation = -15,
                    MaxElevation = 50,
                    HomeAzimuth = 0,
                    HomeElevation = 15,
                    InventorySize = 7.22f,
                    IdlePower = 0.01f,
                    Offset = Vector(x: 0, y: 0, z: 0),
                    Type = BlockWeapon,
                },
				Other = Common_Weapons_Hardpoint_Other_NoRestrictionOrLosCheck,
                Loading = new LoadingDef
                {
                    RateOfFire = 60, // 240
                    BarrelsPerShot = 1,
                    TrajectilesPerBarrel = 1,
                    SkipBarrels = 0,
					ReloadTime = 1000,
                    MagsToLoad = 19,
                    DelayUntilFire = 60,
                    ShotsInBurst = 0, // 5
                    DelayAfterBurst = 0, // 160
					FireFull = false,
                    GiveUpAfter = false,
					GoHomeToReload = false,
					DropTargetUntilLoaded = false,
                },
                Audio = new HardPointAudioDef
                {
                    PreFiringSound = "",
                    FiringSound = "LongswordMissile_Fire",
                    FiringSoundPerShot = true,
                    ReloadSound = "",
                    NoAmmoSound = "",
                    HardPointRotationSound = "WepTurretGatlingRotate",
                    BarrelRotationSound = "",
                    FireSoundEndDelay = 0,
                },
                Graphics = new HardPointParticleDef
                {
                    Effect1 = new ParticleDef
                    {
                        Name = "", // MD_MissileBackblast
                        Offset = Vector(x: 0, y: 0, z: 4),
                        DisableCameraCulling = false,
                        Extras = new ParticleOptionDef
                        {
                            Loop = false,
                            Restart = false,
                            MaxDistance = 2000,
                            MaxDuration = 0,
                            Scale = 2f,
                        },
                    },
                },
            },
            Ammos = new[] 
			{
				Missiles_HeavyMissile,
            },
            Animations = missileBattery01anim,
        };
    }
}
