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

		
		private TargetingDef Lasers_Laser_Targeting_Turret_Large => new TargetingDef {
			Threats = new[]
			{
				Grids, Characters,
			},
			SubSystems = new[]
			{
				Offense, Jumping, Utility, Power, Thrust, Production,
			},
			ClosestFirst = false,
			IgnoreDumbProjectiles = true,
			LockedSmartOnly = false,
			MaxTargetDistance = 1600,
			TopTargets = 1,
			TopBlocks = 0,
			StopTrackingSpeed = 1000,
		};

		private LoadingDef Lasers_Laser_Loading_Large => new LoadingDef {
			RateOfFire = 3600,
			BarrelsPerShot = 1,
			TrajectilesPerBarrel = 1,
			ReloadTime = 241, // 241 offsets the 239-tick burst for an even 480-tick cycle (30 shots/s).
			MagsToLoad = 0,
			ShotsInBurst = 0,
			DelayAfterBurst = 0,
			FireFull = false,
			StayCharged = true,
		};
			
		private HardPointAudioDef Lasers_Laser_Audio_Large => new HardPointAudioDef {
			PreFiringSound = "", //MediumLaserPreFiring
			FiringSound = "HWR_MediumLaserLoop",
			FiringSoundPerShot = false,
			ReloadSound = "",
			NoAmmoSound = "",
			HardPointRotationSound = "WepTurretGatlingRotate",
			BarrelRotationSound = "",
		};


        WeaponDefinition MA_PDX_T2 => new WeaponDefinition 
		{	
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[]
                {
                    new MountPointDef 
					{
                        SubtypeId = "MA_T2PDX",
                        SpinPartId = "Boomsticks",
                        MuzzlePartId = "MissileTurretBarrels",
                        AzimuthPartId = "MissileTurretBase1",
                        ElevationPartId = "MissileTurretBarrels",
						DurabilityMod = .5f,
                        IconName = "filter_energy.dds"
                    },
                    new MountPointDef 
					{
                        SubtypeId = "MA_T2PDX_NPC",
                        SpinPartId = "Boomsticks",
                        MuzzlePartId = "MissileTurretBarrels",
                        AzimuthPartId = "MissileTurretBase1",
                        ElevationPartId = "MissileTurretBarrels",
						DurabilityMod = .5f,
                        IconName = "filter_energy.dds"
                    },
                },				
                Muzzles = new []
                {
                    "muzzle_projectile_001",
                },
				Scope = "T2scope",
            },
            Targeting = Lasers_Laser_Targeting_Turret_Large,
            HardPoint = new HardPointDef
            {
                PartName = "XFEL Turret",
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
                    MinElevation = -20,
                    MaxElevation = 90,
                    InventorySize = 0f,
                    Offset = Vector(x: 0, y: 0, z: 0),
					Type = BlockWeapon,
					IdlePower = 0.01f,
                },
                Other = Common_Weapons_Hardpoint_Other_NoRestrictionRadius,
                Loading = Lasers_Laser_Loading_Large,
                Audio = Lasers_Laser_Audio_Large,
            },
			Ammos = new[] 
			{
                Lasers_Laser_Large,
            },
        };

        WeaponDefinition MA_Fixed_T2 => new WeaponDefinition 
		{

            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[]
                {
                    new MountPointDef 
					{
                        SubtypeId = "MA_Fixed_T2",
                        SpinPartId = "Boomsticks",
                        MuzzlePartId = "T2_EL",
                        AzimuthPartId = "T2_AZ1",
                        ElevationPartId = "T2_EL",
						DurabilityMod = 0.5f,
                        IconName = "filter_energy.dds"
                    },
                    new MountPointDef 
					{
                        SubtypeId = "MA_Fixed_T2_NPC",
                        SpinPartId = "Boomsticks",
                        MuzzlePartId = "T2_EL",
                        AzimuthPartId = "T2_AZ1",
                        ElevationPartId = "T2_EL",
						DurabilityMod = 0.5f,
                        IconName = "filter_energy.dds"
                    },
                },				
                Muzzles = new []
                {
                    "T2_muzzle",
                },
				Scope = "T2scope",
            },
            Targeting = Lasers_Laser_Targeting_Turret_Large,
            HardPoint = new HardPointDef
            {
                PartName = "XFEL Gimbal",
                AimingTolerance = 10f,
                AimLeadingPrediction = Off,
                DelayCeaseFire = 30,
				NpcSafe = true,
                Ui = Common_Weapons_Hardpoint_Ui_FullDisable,
                Ai = Common_Weapons_Hardpoint_Ai_BasicTurret,
                HardWare = new HardwareDef 
				{
					RotateRate = 0.01f,
					ElevateRate = 0.01f,
					MinAzimuth = -15,
					MaxAzimuth = 15,
					MinElevation = -15,
					MaxElevation = 15,
					InventorySize = 0f,
					Offset = Vector(x: 0, y: 0, z: 0),
					Type = BlockWeapon,
					IdlePower = 0.005f,
				},
                Other = Common_Weapons_Hardpoint_Other_NoRestrictionRadius,
                Loading = Lasers_Laser_Loading_Large,
                Audio = Lasers_Laser_Audio_Large,
            },
            Ammos = new[] 
			{
                Lasers_Laser_Large,
            },
        };

        WeaponDefinition AryxSpartanTurret => new WeaponDefinition
        {
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[] 
				{
                    new MountPointDef 
					{
                        SubtypeId = "ARYXSpartanTurret",
                        SpinPartId = "",
                        MuzzlePartId = "MissileTurretBarrels",
                        AzimuthPartId = "MissileTurretBase1",
                        ElevationPartId = "MissileTurretBarrels",
                        DurabilityMod = 0.5f,
                    },
                    new MountPointDef 
					{
                        SubtypeId = "ARYXSpartanTurret_NPC",
                        SpinPartId = "",
                        MuzzlePartId = "MissileTurretBarrels",
                        AzimuthPartId = "MissileTurretBase1",
                        ElevationPartId = "MissileTurretBarrels",
                        DurabilityMod = 0.5f,
                    },
                },
                Muzzles = new[] 
				{
                    "muzzle_projectile_1",
                    "muzzle_projectile_2",
                },
                Ejector = "",
                Scope = "scope",
            },
            Targeting = Lasers_Laser_Targeting_Turret_Large,
            HardPoint = new HardPointDef
            {
                PartName = "Spartan Turret",
                AimingTolerance = 10f,
                AimLeadingPrediction = Off,
                DelayCeaseFire = 30,
				NpcSafe = true,
                Ui = Common_Weapons_Hardpoint_Ui_FullDisable,
                Ai = Common_Weapons_Hardpoint_Ai_BasicTurret,
                HardWare = new HardwareDef
                {
                    RotateRate = 0.0075f,
                    ElevateRate = 0.0075f,
                    MinAzimuth = -180,
                    MaxAzimuth = 180,
                    MinElevation = -10,
                    MaxElevation = 80,
                    InventorySize = 0f,
                    Offset = Vector(x: 0, y: 0, z: 0),
					Type = BlockWeapon,
					IdlePower = 0.01f,
                },
                Other = Common_Weapons_Hardpoint_Other_NoRestrictionRadius,
                Loading = new LoadingDef
                {
                    RateOfFire = 3600,
                    BarrelsPerShot = 2,
                    TrajectilesPerBarrel = 1,
					ReloadTime = 241, // Matches Heavy Laser cycle; 2 barrels = 2x DPS.
					MagsToLoad = 0,
					ShotsInBurst = 0,
					DelayAfterBurst = 0,
					FireFull = false,
					StayCharged = true,
                },
                Audio = Lasers_Laser_Audio_Large,
            },
            Ammos = new[] 
			{
                Lasers_Laser_Dual,
            },
        };
    }
}