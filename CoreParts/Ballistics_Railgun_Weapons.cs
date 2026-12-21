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

namespace Scripts {   
    partial class Parts {
        // The Anubis (hub GVK-Settings#866). It mounts the player block, the NPC block and the hidden legacy
        // ARYXRailgunTurret that Kharak grids placed before the new model; the old ARYXRailgunTurret_NPC is gone (owner,
        // 2026-12-19: NPC grids use KharakArsenal_AnubisTurret_NPC). The legacy block's old model has no scope dummy, so
        // WeaponCore aims it from its muzzle.
        WeaponDefinition AnubisTurret => new WeaponDefinition 
		{
            Assignments = new ModelAssignmentsDef 
            {
                MountPoints = new[] 
				{
                    new MountPointDef 
					{
                        SubtypeId = "KharakArsenal_AnubisTurret",
                        SpinPartId = "None",
                        MuzzlePartId = "MissileTurretBarrels",
                        AzimuthPartId = "MissileTurretBase1",
                        ElevationPartId = "MissileTurretBarrels",
                        DurabilityMod = 0.5f,
                    },
                    new MountPointDef 
					{
                        SubtypeId = "KharakArsenal_AnubisTurret_NPC",
                        SpinPartId = "None",
                        MuzzlePartId = "MissileTurretBarrels",
                        AzimuthPartId = "MissileTurretBase1",
                        ElevationPartId = "MissileTurretBarrels",
                        DurabilityMod = 0.5f,
                    },
                    new MountPointDef 
					{
                        SubtypeId = "ARYXRailgunTurret",
                        SpinPartId = "Boomsticks",
                        MuzzlePartId = "MissileTurretBarrels",
                        AzimuthPartId = "MissileTurretBase1",
                        ElevationPartId = "MissileTurretBarrels",
                        DurabilityMod = 0.5f,
                    },
                },
                Muzzles = new [] 
				{
                    "muzzle_projectile_1",          // at the launch ring inside the barrel
                },
                Ejector = "",
                Scope = "scope",                    // the barrel tip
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
                MaxTargetDistance = 3000,
                MinTargetDistance = 50,
                TopTargets = 1,
                TopBlocks = 0,
                StopTrackingSpeed = 1000,
            },
            HardPoint = new HardPointDef 
            {
                PartName = "Anubis Turret",
                DeviateShotAngle = 0.01f,
                AimingTolerance = 1f,
                AimLeadingPrediction = Advanced,
                DelayCeaseFire = 120,
                AddToleranceToTracking = false,
				NpcSafe = true,
                Ui = Common_Weapons_Hardpoint_Ui_FullDisable,				
                Ai = Common_Weapons_Hardpoint_Ai_BasicTurret,
                HardWare = new HardwareDef 
				{
                    RotateRate = 0.004f,
                    ElevateRate = 0.004f,
                    MinAzimuth = -180,
                    MaxAzimuth =180,
                    MinElevation = -15,
                    MaxElevation = 45,
                    InventorySize = 2.7f,
                    Offset = Vector(x: 0, y: 0, z: 0),
					Type = BlockWeapon,
					IdlePower = 0.001f,
                },
                Other = Common_Weapons_Hardpoint_Other_NoRestrictionRadius,
                Loading = new LoadingDef 
				{
                    RateOfFire = 72,
                    BarrelsPerShot = 1,
                    TrajectilesPerBarrel = 1,
                    ReloadTime = 500,
                    DelayUntilFire = 120,
                    GiveUpAfter = false,
					MagsToLoad = 1,
					StayCharged = false,
                },
                Audio = new HardPointAudioDef 
				{
                    PreFiringSound = "Railgun_Charge",
                    FiringSound = "DOK_RailgunFire",
                    FiringSoundPerShot = true,
                    ReloadSound = "",
                    NoAmmoSound = "",
                    HardPointRotationSound = "",
                    BarrelRotationSound = "",
                    FireSoundEndDelay = 300,
                },
            },
            Ammos = new[] 
			{
                SmallRailgunAmmo,
            },
            Animations = AnubisTurretAnims,
        };

        // The Osiris (hub GVK-Settings#849). It mounts the player block and the hidden legacy ARYXRailgun
        // that Kharak grids placed before the rename; the NPC block has its own definition below (NPC ammo), and the old
        // ARYXRailgun_NPC is gone (NPC grids use KharakArsenal_OsirisRailgun_NPC).
        WeaponDefinition OsirisRailgun => new WeaponDefinition
		{
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[]
				{
                    new MountPointDef
					{
                        SubtypeId = "KharakArsenal_OsirisRailgun",
                        SpinPartId = "Boomsticks",
                        MuzzlePartId = "None",
                        AzimuthPartId = "None",
                        ElevationPartId = "None",
                        DurabilityMod = 0.5f,
                    },
                    new MountPointDef
					{
                        SubtypeId = "ARYXRailgun",
                        SpinPartId = "Boomsticks",
                        MuzzlePartId = "None",
                        AzimuthPartId = "None",
                        ElevationPartId = "None",
                        DurabilityMod = 0.5f,
                    },
                },
                Muzzles = new [] 
				{
                    "muzzle_projectile_1",
                },
                Ejector = "",
                Scope = "scope",                    // 3 cm past the barrel tip; the muzzle is at the launch ring
            },
            Targeting = Common_Weapons_Targeting_Fixed_NoTargeting,
            HardPoint = new HardPointDef 
            {
                PartName = "Osiris Railgun",
                DeviateShotAngle = 0.01f,
                AimingTolerance = 30f,
                AimLeadingPrediction = Accurate,
                //DelayCeaseFire = 120, // Measured in game ticks (6 = 100ms, 60 = 1 seconds, etc..).
                Ui = Common_Weapons_Hardpoint_Ui_FullDisable,
                Ai = Common_Weapons_Hardpoint_Ai_FullDisable,
                HardWare = new HardwareDef 
				{
                    RotateRate = 0f,
                    ElevateRate = 0f,
                    MinAzimuth = 0,
                    MaxAzimuth = 0,
                    MinElevation = 0,
                    MaxElevation = 0,
                    FixedOffset = false,
                    InventorySize = 2.7f,
                    Offset = Vector(x: 0, y: 0, z: 0),
					Type = BlockWeapon,
					IdlePower = 0.001f,
                },
                Other = Common_Weapons_Hardpoint_Other_NoRestrictionRadius,
                Loading = new LoadingDef 
				{
                    RateOfFire = 60,
                    BarrelsPerShot = 1,
                    TrajectilesPerBarrel = 1,
                    ReloadTime = 600,
                    DelayUntilFire = 120,
					MagsToLoad = 1,
					StayCharged = false,
                },
                Audio = new HardPointAudioDef 
				{
                    PreFiringSound = "Railgun_Charge",
                    FiringSound = "DOK_RailgunFire",
                    FiringSoundPerShot = true,
                    ReloadSound = "",
                    NoAmmoSound = "",
                    HardPointRotationSound = "",
                    BarrelRotationSound = "",
                    FireSoundEndDelay = 300,
                },
            },
            Ammos = new[] 
			{
                SmallRailgunAmmo,
            },
            Animations = OsirisRailgunAnims,
        };

        WeaponDefinition SmallBlockRailgun => new WeaponDefinition
        {
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[] 
				{
                    new MountPointDef 
					{
                        SubtypeId = "SmallRailgun",
                        SpinPartId = "None",
                        MuzzlePartId = "None",
                        AzimuthPartId = "None",
                        ElevationPartId = "None",
                        DurabilityMod = 0.5f,
                        IconName = ""
                    },
                    new MountPointDef 
					{
                        SubtypeId = "SmallRailgun_NPC",
                        SpinPartId = "None",
                        MuzzlePartId = "None",
                        AzimuthPartId = "None",
                        ElevationPartId = "None",
                        DurabilityMod = 0.5f,
                        IconName = ""
                    },
                 },
                Muzzles = new[] 
				{
                    "barrel_001",
                },
                Ejector = "",
                Scope = "barrel_001",
            },
            Targeting = Common_Weapons_Targeting_Fixed_NoTargeting,
            HardPoint = new HardPointDef
            {
                PartName = "Ares Railgun",
                DeviateShotAngle = 0.01f,
				NpcSafe = true,
                Ui = Common_Weapons_Hardpoint_Ui_FullDisable,
                Ai = Common_Weapons_Hardpoint_Ai_FullDisable,
                HardWare = new HardwareDef
                {
                    InventorySize = 0.6f,
                    IdlePower = 0.001f,
                    Offset = Vector(x: 0, y: 0, z: 0),
                    Type = BlockWeapon,
                },
                Other = Common_Weapons_Hardpoint_Other_NoRestrictionRadius,
                Loading = new LoadingDef
                {
                    RateOfFire = 60,
                    BarrelsPerShot = 1,
                    TrajectilesPerBarrel = 1,
                    ReloadTime = 600,
                    MagsToLoad = 1,
                    DelayUntilFire = 30,
                    StayCharged = false,
                },
                Audio = new HardPointAudioDef
                {
                    PreFiringSound = "Railgun_Charge",
                    FiringSound = "HWR_SmallRailgunFire",
                    FiringSoundPerShot = true,
                    ReloadSound = "",
                    NoAmmoSound = "WepShipGatlingNoAmmo",
                    HardPointRotationSound = "",
                    BarrelRotationSound = "",
                    FireSoundEndDelay = 0,
                    FireSoundNoBurst = true,
                },
            },
            Ammos = new[] 
			{
                SmallRailgunAmmo_Ares,
            },
            Animations = SmallRailgunAnimation,
        };

		//NPC Weapons with auto-aim
		WeaponDefinition OsirisRailgun_NPC
        {
            get
            {
                var weapon = OsirisRailgun;
                // The NPC block alone: the legacy block stays on OsirisRailgun
                weapon.Assignments.MountPoints = new[]
                {
                    new MountPointDef
                    {
                        SubtypeId = "KharakArsenal_OsirisRailgun_NPC",
                        SpinPartId = "Boomsticks",
                        MuzzlePartId = "None",
                        AzimuthPartId = "None",
                        ElevationPartId = "None",
                        DurabilityMod = 0.5f,
                    },
                };
                weapon.Ammos = new[]
                {
                    SmallRailgunAmmo_NPC,
                    SmallRailgunAmmo_NPC_Fragment1,
                };
                return weapon;
            }
        }

    }
}