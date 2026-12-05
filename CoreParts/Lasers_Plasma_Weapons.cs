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
        WeaponDefinition lokiCannon1_def => new WeaponDefinition
        {
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[] 
				{
                    new MountPointDef 
					{
                        SubtypeId = "lokiCannon1",
                        SpinPartId = "None",
                        MuzzlePartId = "MissileTurretBarrels",
                        AzimuthPartId = "MissileTurretBase1",
                        ElevationPartId = "MissileTurretBarrels",
                        DurabilityMod = 0.5f,
                        IconName = ""
                    },
                    new MountPointDef 
					{
                        SubtypeId = "lokiCannon1_NPC",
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
                    "muzzle_missile_1",
                },
                Ejector = "",
                Scope = "camera",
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
                IgnoreDumbProjectiles = true,
                LockedSmartOnly = false,
                MaxTargetDistance = 2500,
                TopTargets = 1,
                TopBlocks = 0,
                StopTrackingSpeed = 1000,
            },
            HardPoint = new HardPointDef
            {
                PartName = "Loki Turret",
                DeviateShotAngle = 0.1f,
				AimingTolerance = 5f,
                AimLeadingPrediction = Advanced,
                NpcSafe = true,
                Ui = Common_Weapons_Hardpoint_Ui_FullDisable,
                Ai = Common_Weapons_Hardpoint_Ai_BasicTurret,
                HardWare = new HardwareDef
                {
                    RotateRate = 0.005f,
                    ElevateRate = 0.005f,
                    MinAzimuth = -180,
                    MaxAzimuth = 180,
                    MinElevation = -15,
                    MaxElevation = 40,
                    HomeAzimuth = 0,
                    HomeElevation = 0,
                    InventorySize = 2.24f,
                    IdlePower = 0.01f,
                    Offset = Vector(x: 0, y: 0, z: 0),
                    Type = BlockWeapon,
                },
                Other = Common_Weapons_Hardpoint_Other_NoRestrictionRadius,
                Loading = new LoadingDef
                {
                    RateOfFire = 120,
                    BarrelsPerShot = 1,
                    TrajectilesPerBarrel = 1,
                    SkipBarrels = 0,
                    ReloadTime = 750,
                    MagsToLoad = 1,
                    DelayUntilFire = 120,
                    ShotsInBurst = 0,
                    DelayAfterBurst = 0,
                    FireFull = true,
                    StayCharged = false,
                    MaxActiveProjectiles = 0,
                },
                Audio = new HardPointAudioDef
                {
                    PreFiringSound = "PlasmaLauncher_Windup",
                    FiringSound = "PlasmaLauncher_Fire",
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
                        Name = "MD_PlasmaLaunch",
                        Offset = Vector(x: 0, y: 0, z: 0),
                        DisableCameraCulling = false,
                        Extras = new ParticleOptionDef
                        {
                            Loop = false,
                            Restart = false,
                            MaxDistance = 3000,
                            MaxDuration = 1120,
                            Scale = 0.8f,
                        },
                    },
                },
			},
            Ammos = new[] 
			{
                Lasers_Plasma,
            },
            //Animations = Lasers_Plasma_Animations_Loki,
        };
    }
}