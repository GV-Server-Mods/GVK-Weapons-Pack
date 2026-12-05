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

		
		private TargetingDef Lasers_Laser_Targeting_Turret_Small => new TargetingDef {
			Threats = new[]
			{
                Projectiles, Characters, Grids,
			},
			SubSystems = new[]
			{
				Offense, Jumping, Utility, Power, Thrust, Production,
			},
			ClosestFirst = false,
			IgnoreDumbProjectiles = true,
			LockedSmartOnly = false,
			MaxTargetDistance = 1100,
			TopTargets = 1,
			TopBlocks = 0,
			StopTrackingSpeed = 1000,
			AllowSwitchTargetPriority = true,
			AllowFireDistribution = true,
			AdvancedFireDistribution = true,
		};

		private LoadingDef Lasers_Laser_Loading_Small => new LoadingDef {
			RateOfFire = 3600,
			BarrelsPerShot = 1,
			TrajectilesPerBarrel = 1,
			DelayUntilFire = 0,
			ReloadTime = 240,
			MagsToLoad = 0,
			ShotsInBurst = 0,
			DelayAfterBurst = 0,
			FireFull = false,
			StayCharged = true,
		};
		
		private HardPointAudioDef Lasers_Laser_Audio_Small => new HardPointAudioDef {
			PreFiringSound = "",
			FiringSound = "MD_SmallLaserFire",
			FiringSoundPerShot = false,
			ReloadSound = "",
			NoAmmoSound = "ArcWepShipGatlingNoAmmo",
			HardPointRotationSound = "WepTurretGatlingRotate",
			BarrelRotationSound = "WepShipGatlingRotation",
			FireSoundEndDelay = 0,
		};


		WeaponDefinition ReceptorCoilGun => new WeaponDefinition 
		{
            Assignments = new ModelAssignmentsDef 
            {
                MountPoints = new[] 
				{
                    new MountPointDef 
					{
                        SubtypeId = "ReceptorCoilGun",
                        MuzzlePartId = "None",
                        AzimuthPartId = "None",
                        ElevationPartId = "None",
                        DurabilityMod = 0.5f,
                        IconName = "filter_energy.dds"
                    },
                    new MountPointDef 
					{
                        SubtypeId = "ReceptorCoilGun_NPC",
                        MuzzlePartId = "None",
                        AzimuthPartId = "None",
                        ElevationPartId = "None",
                        DurabilityMod = 0.5f,
                        IconName = "filter_energy.dds"
                    },
                },
                Muzzles = new [] 
				{
					"muzzle_1",
                },
                Ejector = "",
                Scope = "",
            },
            Targeting = Common_Weapons_Targeting_Fixed_NoTargeting,
            HardPoint = new HardPointDef 
            {
                PartName = "Light XFEL Gun",
                AimingTolerance = 30f,
                AimLeadingPrediction = Off,
                DelayCeaseFire = 30,
				NpcSafe = true,
                Ui = Common_Weapons_Hardpoint_Ui_FullDisable,
                Ai = Common_Weapons_Hardpoint_Ai_FullDisable,
                HardWare = new HardwareDef 
				{
					InventorySize = 0f,
					Offset = Vector(x: 0, y: 0, z: 0),
					Type = BlockWeapon,
					IdlePower = 0.005f,
				},
                Other = Common_Weapons_Hardpoint_Other_NoRestrictionRadius,
                Loading = Lasers_Laser_Loading_Small,
                Audio = Lasers_Laser_Audio_Small,
            },
            Ammos = new[] 
			{
                Lasers_Laser_Light_SG,
            },
        };

		WeaponDefinition ReceptorTurret => new WeaponDefinition 
		{
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[]
                {
                    new MountPointDef
                    {
                        SubtypeId = "ReceptorTurret",
                        SpinPartId = "Boomsticks",
                        MuzzlePartId = "MissileTurretBarrels",
                        AzimuthPartId = "MissileTurretBase1",
                        ElevationPartId = "MissileTurretBarrels",
                        DurabilityMod = 0.5f,
                        IconName = "filter_energy.dds"
                    },
                    new MountPointDef
                    {
                        SubtypeId = "ReceptorTurret_NPC",
                        SpinPartId = "Boomsticks",
                        MuzzlePartId = "MissileTurretBarrels",
                        AzimuthPartId = "MissileTurretBase1",
                        ElevationPartId = "MissileTurretBarrels",
                        DurabilityMod = 0.5f,
                        IconName = "filter_energy.dds"
                    },
                },
                Muzzles = new []
                {
					"muzzle_missile_001",
                },
            },
            Targeting = Lasers_Laser_Targeting_Turret_Small,
            HardPoint = new HardPointDef
            {
                PartName = "Light XFEL Turret",
                AimingTolerance = 10f,
                AimLeadingPrediction = Off,
                DelayCeaseFire = 30,
				NpcSafe = true,
                Ui = Common_Weapons_Hardpoint_Ui_FullDisable,
                Ai = Common_Weapons_Hardpoint_Ai_BasicTurret,
                HardWare = new HardwareDef 
				{
                    RotateRate = 0.02f,
                    ElevateRate = 0.02f,
                    MinAzimuth = -180,
                    MaxAzimuth = 180,
                    MinElevation = -18,
                    MaxElevation = 60,
                    InventorySize = 0f,
                    Offset = Vector(x: 0, y: 0, z:0),
					Type = BlockWeapon,
					IdlePower = 0.01f,
                },
                Other = Common_Weapons_Hardpoint_Other_NoRestrictionRadius,
                Loading = Lasers_Laser_Loading_Small,
                Audio = Lasers_Laser_Audio_Small,
            },
            Ammos = new[] 
			{
                Lasers_Laser_Light_SG,
            },
        };

		WeaponDefinition MA_PDX => new WeaponDefinition 
		{
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[]
                {
                    new MountPointDef
                    {
                        SubtypeId = "MA_PDX",
                        SpinPartId = "",
                        MuzzlePartId = "MissileTurretBarrels",
                        AzimuthPartId = "MissileTurretBase1",
                        ElevationPartId = "MissileTurretBarrels",
                        DurabilityMod = 0.5f,
                        IconName = "filter_energy.dds"
                    },
                    new MountPointDef
                    {
                        SubtypeId = "MA_PDX_NPC",
                        SpinPartId = "",
                        MuzzlePartId = "MissileTurretBarrels",
                        AzimuthPartId = "MissileTurretBase1",
                        ElevationPartId = "MissileTurretBarrels",
                        DurabilityMod = 0.5f,
                        IconName = "filter_energy.dds"
                    },
                },
                Muzzles = new []
                {
					"muzzle_projectile_001",
                },
                Scope = "scope",
            },
            Targeting = Lasers_Laser_Targeting_Turret_Small,
            HardPoint = new HardPointDef
            {
                PartName = "Light XFEL Turret",
                AimingTolerance = 10f,
                AimLeadingPrediction = Off,
                DelayCeaseFire = 30,
				NpcSafe = true,
                Ui = Common_Weapons_Hardpoint_Ui_FullDisable,
                Ai = Common_Weapons_Hardpoint_Ai_BasicTurret,
                HardWare = new HardwareDef 
				{
                    RotateRate = 0.015f,
                    ElevateRate = 0.015f,
                    MinAzimuth = -180,
                    MaxAzimuth = 180,
                    MinElevation = -18,
                    MaxElevation = 85,
                    InventorySize = 0f,
                    Offset = Vector(x: 0, y: 0, z:0),
					Type = BlockWeapon,
					IdlePower = 0.01f,
                },
                Other = Common_Weapons_Hardpoint_Other_NoRestrictionRadius,
                Loading = Lasers_Laser_Loading_Small,
                Audio = Lasers_Laser_Audio_Small,
            },
            Ammos = new[] 
			{
                Lasers_Laser_Light_LG,
            },
        };
    }
}