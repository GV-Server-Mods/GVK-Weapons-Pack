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
		
		private TargetingDef Missiles_Missile_Targeting_Large => new TargetingDef 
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
			MinimumDiameter = 0,
			MaximumDiameter = 0,
			MaxTargetDistance = 2300,
			MinTargetDistance = 0,
			TopTargets = 4,
			TopBlocks = 4,
			StopTrackingSpeed = 1000,
			UniqueTargetPerWeapon = false,
			MaxTrackingTime = 0,
			ShootBlanks = false,
			FocusOnly = false,
			EvictUniqueTargets = false,
		};

		private TargetingDef Missiles_Missile_Targeting_Small => new TargetingDef 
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
			MinimumDiameter = 0,
			MaximumDiameter = 0,
			MaxTargetDistance = 2000,
			MinTargetDistance = 0,
			TopTargets = 2,
			TopBlocks = 2,
			StopTrackingSpeed = 1000,
			UniqueTargetPerWeapon = false,
			MaxTrackingTime = 0,
			ShootBlanks = false,
			FocusOnly = false,
			EvictUniqueTargets = false,
		};

		private HardwareDef Missiles_Missile_Hardpoint_HardWare_Large = new HardwareDef
		{
			InventorySize = 16.5f,
			Type = BlockWeapon,
			IdlePower = 0.001f,
		};

		private HardwareDef Missiles_Missile_Hardpoint_HardWare_Small = new HardwareDef
		{
			InventorySize = 0.88f,
			Type = BlockWeapon,
			IdlePower = 0.001f,
		};

		private LoadingDef Missiles_Missile_Hardpoint_Loading_Small = new LoadingDef
		{
			RateOfFire = 240, // 240 Pre Rebalance 
			BarrelsPerShot = 1, 
			TrajectilesPerBarrel = 1,
			ReloadTime = 480, // 3600
			MagsToLoad = 4,
			MaxActiveProjectiles = 0,
		};

		private HardPointAudioDef Missiles_Missile_Hardpoint_Audio => new HardPointAudioDef 
		{
			PreFiringSound = "",
			FiringSound = "MXA_Archer_Fire",
			FiringSoundPerShot = true,
			ReloadSound = "",
			NoAmmoSound = "ArcWepShipGatlingNoAmmo",
			HardPointRotationSound = "WepTurretGatlingRotate",
			BarrelRotationSound = "",
			FireSoundEndDelay = 0,
		};


        WeaponDefinition GVK_GriffinMissileTurret => new WeaponDefinition
        {
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[] 
				{
                    new MountPointDef 
					{
                        SubtypeId = "GVK_GriffinMissileTurret",
                        SpinPartId = "None",
                        MuzzlePartId = "MissileTurretBarrels",
                        AzimuthPartId = "MissileTurretBase1",
                        ElevationPartId = "MissileTurretBarrels",
                        DurabilityMod = 0.5f,
                        IconName = ""
                    },
                    new MountPointDef 
					{
                        SubtypeId = "GVK_GriffinMissileTurret_NPC",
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
                    "muzzle_missile_2",
                    "muzzle_missile_3",
                    "muzzle_missile_4",
                    "muzzle_missile_5",
                    "muzzle_missile_6",
                    "muzzle_missile_7",
                    "muzzle_missile_8",
                    "muzzle_missile_9",
                    "muzzle_missile_10",
                    "muzzle_missile_11",
                    "muzzle_missile_12",
                    "muzzle_missile_13",
                    "muzzle_missile_14",
                    "muzzle_missile_15",
                    "muzzle_missile_16",
                    "muzzle_missile_17",
                    "muzzle_missile_18",
                    "muzzle_missile_19",
                    "muzzle_missile_20",
                    "muzzle_missile_21",
                    "muzzle_missile_22",
                    "muzzle_missile_23",
                    "muzzle_missile_24",
                    "muzzle_missile_25",
                    "muzzle_missile_26",
                    "muzzle_missile_27",
                    "muzzle_missile_28",
                    "muzzle_missile_29",
                    "muzzle_missile_30",
                    "muzzle_missile_31",
                    "muzzle_missile_32",
                    "muzzle_missile_33",
                    "muzzle_missile_34",
                    "muzzle_missile_35",
                    "muzzle_missile_36",
                },
                Ejector = "",
                Scope = "scope",
            },
            Targeting = Missiles_Missile_Targeting_Large,
            HardPoint = new HardPointDef
            {
                PartName = "Griffin Turret",
                DeviateShotAngle = 0.2f,
                AimingTolerance = 60,
                AimLeadingPrediction = Off,
                AddToleranceToTracking = false,
                NpcSafe = true,
                Ui = Common_Weapons_Hardpoint_Ui_ROFOnly,
                Ai = Common_Weapons_Hardpoint_Ai_BasicTurret,
                HardWare = new HardwareDef
                {
                    RotateRate = 0.01f,
                    ElevateRate = 0.0f,
                    MinAzimuth = -180,
                    MaxAzimuth = 180,
                    MinElevation = -60,
                    MaxElevation = 60,
                    HomeAzimuth = 0,
                    HomeElevation = 0,
                    InventorySize = 7.92f,
                    IdlePower = 0.01f,
                    Offset = Vector(x: 0, y: 0, z: 0),
                    Type = BlockWeapon,
                },
				Other = Common_Weapons_Hardpoint_Other_NoRestrictionOrLosCheck,
                Loading = new LoadingDef
                {
                    RateOfFire = 480, // 240
                    BarrelsPerShot = 1,
                    TrajectilesPerBarrel = 1,
                    SkipBarrels = 0,
					ReloadTime = 410,
                    MagsToLoad = 36,
                    DelayUntilFire = 0,
                    ShotsInBurst = 9, // 5
                    DelayAfterBurst = 380, // 160
					FireFull = false,
                    GiveUpAfter = false,
					GoHomeToReload = false,
					DropTargetUntilLoaded = false,
                },
				Audio = Missiles_Missile_Hardpoint_Audio,
                Graphics = new HardPointParticleDef
                {
                    Effect1 = new ParticleDef
                    {
                        Name = "MD_GriffinLaunchSmoke",
                        Offset = Vector(x: 0, y: 0, z: -0.5f),
                        DisableCameraCulling = false,
                        Extras = new ParticleOptionDef
                        {
                            Loop = false,
                            Restart = false,
                            MaxDistance = 2000,
                            MaxDuration = 0,
                            Scale = 1f,
                        },
                    },
                },
            },
            Ammos = new[] 
			{
                Missiles_Missile,
                Missiles_Missile_Straight,
            },
            Animations = Missiles_LightMissile_Animation,
        };

        WeaponDefinition GVK_GriffinMissileLauncher => new WeaponDefinition 
		{
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[] 
				{
                    new MountPointDef 
					{
                        SubtypeId = "GVK_GriffinMissileLauncher",
                        SpinPartId = "Boomsticks",
                        MuzzlePartId = "None",
                        AzimuthPartId = "None",
                        ElevationPartId = "None",
                        DurabilityMod = 0.5f,
                        IconName = ""
                    },
                    new MountPointDef 
					{
                        // NPC grids use this mountpoint - no separate NPC weapon def needed (MES spawns reference this SubtypeId)
                        SubtypeId = "GVK_GriffinMissileLauncher_NPC",
                        SpinPartId = "Boomsticks",
                        MuzzlePartId = "None",
                        AzimuthPartId = "None",
                        ElevationPartId = "None",
                        DurabilityMod = 0.5f,
                        IconName = ""
                    },
                },
                Muzzles = new[] 
				{
                    "muzzle_missile_1", "muzzle_missile_2", "muzzle_missile_3", "muzzle_missile_4", "muzzle_missile_5",
                    "muzzle_missile_6", "muzzle_missile_7", "muzzle_missile_8", "muzzle_missile_9", "muzzle_missile_10",
                    "muzzle_missile_11", "muzzle_missile_12", "muzzle_missile_13", "muzzle_missile_14", "muzzle_missile_15",
                    "muzzle_missile_16", "muzzle_missile_17", "muzzle_missile_18", "muzzle_missile_19", "muzzle_missile_20",
                    "muzzle_missile_21", "muzzle_missile_22", "muzzle_missile_23", "muzzle_missile_24", "muzzle_missile_25",
                    "muzzle_missile_26", "muzzle_missile_27", "muzzle_missile_28", "muzzle_missile_29", "muzzle_missile_30",
                    "muzzle_missile_31", "muzzle_missile_32", "muzzle_missile_33", "muzzle_missile_34", "muzzle_missile_35",
                    "muzzle_missile_36", "muzzle_missile_37", "muzzle_missile_38", "muzzle_missile_39", "muzzle_missile_40",
                    "muzzle_missile_41", "muzzle_missile_42", "muzzle_missile_43", "muzzle_missile_44", "muzzle_missile_45",
                    "muzzle_missile_46", "muzzle_missile_47", "muzzle_missile_48", "muzzle_missile_49", "muzzle_missile_50",
                    "muzzle_missile_51", "muzzle_missile_52", "muzzle_missile_53", "muzzle_missile_54",
                },
                Ejector = "",
                Scope = "muzzle_missile_15",
            },
            Targeting = Missiles_Missile_Targeting_Large,
            HardPoint = new HardPointDef
            {
                PartName = "Griffin Launcher",
                DeviateShotAngle = 1f,
                AimingTolerance = 180f,
                AimLeadingPrediction = Off,
                DelayCeaseFire = 1,
                AddToleranceToTracking = true,
				NpcSafe = true,
                Ui = Common_Weapons_Hardpoint_Ui_ROFOnly,
                Ai = Common_Weapons_Hardpoint_Ai_BasicFixed_Tracking,                
                HardWare = Missiles_Missile_Hardpoint_HardWare_Large,
				Other = Common_Weapons_Hardpoint_Other_NoRestrictionOrLosCheck,
                Loading = new LoadingDef
                {
                    RateOfFire = 480, // 240
                    BarrelsPerShot = 1,
                    TrajectilesPerBarrel = 1,
                    SkipBarrels = 0,
					ReloadTime = 900,
                    MagsToLoad = 54,
                    DelayUntilFire = 0,
                    ShotsInBurst = 9, // 5
                    DelayAfterBurst = 380, // 160
					FireFull = false,
                    GiveUpAfter = false,
					GoHomeToReload = false,
					DropTargetUntilLoaded = false,
                },
				Audio = Missiles_Missile_Hardpoint_Audio,
                Graphics = new HardPointParticleDef
                {
                    Effect1 = new ParticleDef
                    {
                        Name = "MD_GriffinLaunchSmoke",
                        Offset = Vector(x: 0, y: 0, z: -2.0f),
                        DisableCameraCulling = false,
                        Extras = new ParticleOptionDef
                        {
                            Loop = false,
                            Restart = false,
                            MaxDistance = 2000,
                            MaxDuration = 0,
                            Scale = 1f,
                        },
                    },
                },
            },
            Ammos = new[] 
			{
				Missiles_Missile,
				Missiles_Missile_Straight,
            },
            Animations = GVK_GriffinMissileLauncher_Animation,
        };

        WeaponDefinition SmallRocketLauncherReload => new WeaponDefinition 
		{
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[]
                {
                    new MountPointDef
                    {
                        SubtypeId = "SmallRocketLauncherReload",
                        SpinPartId = "Boomsticks",
                        MuzzlePartId = "None",
                        ElevationPartId = "None",
                        AzimuthPartId = "None",
                        DurabilityMod = 0.5f,
                        IconName = "",
                    },
                    new MountPointDef
                    {
                        SubtypeId = "SmallRocketLauncherReload_NPC",
                        SpinPartId = "Boomsticks",
                        MuzzlePartId = "None",
                        ElevationPartId = "None",
                        AzimuthPartId = "None",
                        DurabilityMod = 0.5f,
                        IconName = "",
                    },
                },
                Muzzles = new []
                {
                    "muzzle_missile_001",
					"muzzle_missile_002",
					"muzzle_missile_003",
					"muzzle_missile_004",
                },
                Ejector = "",
                Scope = "muzzle_missile_002",
            },
            Targeting = Missiles_Missile_Targeting_Small,
            HardPoint = new HardPointDef
            {
                PartName = "Griffin Launcher",
                DeviateShotAngle = 1f,
                AimingTolerance = 180f,
                AimLeadingPrediction = Off,
                DelayCeaseFire = 1,
                AddToleranceToTracking = true,
				NpcSafe = true,
                Ui = Common_Weapons_Hardpoint_Ui_ROFOnly,
                Ai = Common_Weapons_Hardpoint_Ai_BasicFixed_Tracking,                
                HardWare = Missiles_Missile_Hardpoint_HardWare_Small,
				Other = Common_Weapons_Hardpoint_Other_NoRestrictionOrLosCheck,
                Loading = Missiles_Missile_Hardpoint_Loading_Small,
                Audio = Missiles_Missile_Hardpoint_Audio,
            },
			Ammos = new[] 
			{
				Missiles_Missile,
				Missiles_Missile_Straight,
            },
        };

        WeaponDefinition SmallGriffinLauncherWarfare2 => new WeaponDefinition 
		{
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[]
                {
                    new MountPointDef
                    {
                        SubtypeId = "SmallGriffinLauncherWarfare2_NPC",
                        SpinPartId = "Boomsticks",
                        MuzzlePartId = "None",
                        AzimuthPartId = "None",
                        ElevationPartId = "None",
                        DurabilityMod = 0.5f,
                        IconName = "",
                    },
                },
                Muzzles = new []
                {
                    "muzzle_missile_001",
					"muzzle_missile_002",
					"muzzle_missile_003",
					"muzzle_missile_004",
                },
            },
			Targeting = Common_Weapons_Targeting_Fixed_NoTargeting,
            HardPoint = new HardPointDef
            {
                PartName = "NPC Griffin Launcher",
                DeviateShotAngle = 1f,
                AimingTolerance = 180f,
                AimLeadingPrediction = Off,
                DelayCeaseFire = 1,
                AddToleranceToTracking = true,
				NpcSafe = true,
                Ui = Common_Weapons_Hardpoint_Ui_ROFOnly,
                Ai = Common_Weapons_Hardpoint_Ai_BasicFixed_Tracking,                
                HardWare = Missiles_Missile_Hardpoint_HardWare_Small,
				Other = Common_Weapons_Hardpoint_Other_NoRestrictionOrLosCheck,
                Loading = Missiles_Missile_Hardpoint_Loading_Small,
                Audio = Missiles_Missile_Hardpoint_Audio,
            },
			Ammos = new[] 
			{
                Missiles_Missile,
            },
        };
    }
}