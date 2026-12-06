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

		private TargetingDef Ballistics_Flak_Targeting = new TargetingDef 
		{
			Threats = new[] 
			{
				Projectiles, Characters, Grids, 
			},
			SubSystems = new[] 
			{
				Offense, Jumping, Utility, Power, Thrust, Production,
			},
			ClosestFirst = true,
			IgnoreDumbProjectiles = true,
			LockedSmartOnly = false,
			MinimumDiameter = 0,
			MaximumDiameter = 0,
			MaxTargetDistance = 2000,
			MinTargetDistance = 0,
			TopTargets = 4,
			CycleTargets = 0,
			TopBlocks = 8,
			CycleBlocks = 0,
			StopTrackingSpeed = 2000,
			AllowSwitchTargetPriority = true,
			AllowFireDistribution = true,
			AdvancedFireDistribution = true,
		};

		private HardPointAudioDef Ballistics_Flak_Hardpoint_Audio = new HardPointAudioDef 
		{
			PreFiringSound = "",
			FiringSound = "MD_Cannon_Fire",
			FiringSoundPerShot = true,
			ReloadSound = "MD_Cannon_Reload",
			NoAmmoSound = "ArcWepShipGatlingNoAmmo",
			HardPointRotationSound = "WepTurretGatlingRotate",
			BarrelRotationSound = "",
		};

		private HardPointParticleDef Ballistics_Flak_Hardpoint_Graphics = new HardPointParticleDef 
		{
			Effect1 = new ParticleDef
			{
				Name = "MD_CannonMuzzleFlash",
				Color = new Vector4(1f,1f,1f,1f),
				Offset = new Vector3D(0f,0f,0f),
				Extras = new ParticleOptionDef
				{
					Loop = false,
					Restart = false,
					MaxDistance = 800,
					MaxDuration = 0,
					Scale = 1f,
				},
			},
		};

        WeaponDefinition LargeBlockAssaultCannonTurret => new WeaponDefinition
        {
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[] 
				{
                    new MountPointDef 
					{
                        SubtypeId = "LargeBlockMediumCalibreTurret",
                        SpinPartId = "None",
                        MuzzlePartId = "MissileTurretBarrels",
                        AzimuthPartId = "MissileTurretBase1",
                        ElevationPartId = "MissileTurretBarrels",
                        DurabilityMod = 0.5f,
                        IconName = ""
                    },
                    new MountPointDef 
					{
                        SubtypeId = "LargeBlockMediumCalibreTurretType2",
                        SpinPartId = "None",
                        MuzzlePartId = "MissileTurretBarrels",
                        AzimuthPartId = "MissileTurretBase1",
                        ElevationPartId = "MissileTurretBarrels",
                        DurabilityMod = 0.5f,
                        IconName = ""
                    },
                    new MountPointDef 
					{
                        SubtypeId = "LargeBlockMediumCalibreTurret_NPC",
                        SpinPartId = "None",
                        MuzzlePartId = "MissileTurretBarrels",
                        AzimuthPartId = "MissileTurretBase1",
                        ElevationPartId = "MissileTurretBarrels",
                        DurabilityMod = 0.5f,
                        IconName = ""
                    },
                    new MountPointDef 
					{
                        SubtypeId = "LargeBlockMediumCalibreTurretType2_NPC",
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
                    "Muzzle_Missile_Left",
                    "Muzzle_Missile_Right",
                },
                Ejector = "",
                Scope = "Muzzle_Missile_Left",
            },
            Targeting = Ballistics_Flak_Targeting,
            HardPoint = new HardPointDef
            {
                PartName = "Flak Turret",
                DeviateShotAngle = 0.3f,
                AimingTolerance = 2f,
                AimLeadingPrediction = Advanced,
				NpcSafe = true,
                Ui = Common_Weapons_Hardpoint_Ui_FullDisable,
                Ai = Common_Weapons_Hardpoint_Ai_BasicTurret,
                HardWare = new HardwareDef
                {
                    RotateRate = 0.03f,
                    ElevateRate = 0.03f,
                    MinAzimuth = -180,
                    MaxAzimuth = 180,
                    MinElevation = -20,
                    MaxElevation = 90,
                    HomeAzimuth = 0,
                    HomeElevation = 0,
                    InventorySize = 0.96f,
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
                    ReloadTime = 200,
                    GiveUpAfter = false,
					MagsToLoad = 20, // 8 -> 20 with the same reload: stops a 19-Tuukka load; grid damage per shell cut to match (hub #845)
					DelayUntilFire = 30,
                },
				Audio = Ballistics_Flak_Hardpoint_Audio,
                Graphics = Ballistics_Flak_Hardpoint_Graphics,
            },
            Ammos = new[] 
			{
                Ballistics_Flak,
				Ballistics_Flak_Fragment,
				Ballistics_Flak_HE,
            },
        };

        WeaponDefinition SmallBlockAssaultCannonTurret => new WeaponDefinition
        {
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[] 
				{
                    new MountPointDef 
					{
                        SubtypeId = "SmallBlockMediumCalibreTurret",
                        SpinPartId = "None",
                        MuzzlePartId = "MissileTurretBarrels",
                        AzimuthPartId = "MissileTurretBase1",
                        ElevationPartId = "MissileTurretBarrels",
                        DurabilityMod = 0.5f,
                        IconName = ""
                    },
                    new MountPointDef 
					{
                        SubtypeId = "SmallBlockMediumCalibreTurretType2",
                        SpinPartId = "None",
                        MuzzlePartId = "MissileTurretBarrels",
                        AzimuthPartId = "MissileTurretBase1",
                        ElevationPartId = "MissileTurretBarrels",
                        DurabilityMod = 0.5f,
                        IconName = ""
                    },
                    new MountPointDef 
					{
                        SubtypeId = "SmallBlockMediumCalibreTurret_NPC",
                        SpinPartId = "None",
                        MuzzlePartId = "MissileTurretBarrels",
                        AzimuthPartId = "MissileTurretBase1",
                        ElevationPartId = "MissileTurretBarrels",
                        DurabilityMod = 0.5f,
                        IconName = ""
                    },
                    new MountPointDef 
					{
                        SubtypeId = "SmallBlockMediumCalibreTurretType2_NPC",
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
                    "Muzzle_Missile",
                },
                Ejector = "",
                Scope = "Muzzle_Missile",
            },
            Targeting = Ballistics_Flak_Targeting,
            HardPoint = new HardPointDef
            {
                PartName = "Flak Turret",
                DeviateShotAngle = 0.3f,
                AimingTolerance = 2f,
                AimLeadingPrediction = Advanced,
				NpcSafe = true,
                Ui = Common_Weapons_Hardpoint_Ui_FullDisable,
                Ai = Common_Weapons_Hardpoint_Ai_BasicTurret,
                HardWare = new HardwareDef
                {
                    RotateRate = 0.03f,
                    ElevateRate = 0.03f,
                    MinAzimuth = -180,
                    MaxAzimuth = 180,
                    MinElevation = -10,
                    MaxElevation = 90,
                    HomeAzimuth = 0,
                    HomeElevation = 0,
                    InventorySize = 1.0f, // 0.6 -> 1.0: room for 2.2 of the 10-shell clips (hub #845)
                    IdlePower = 0.01f,
                    Offset = Vector(x: 0, y: 0, z: 0),
                    Type = BlockWeapon,
                },
				Other = Common_Weapons_Hardpoint_Other_NoRestrictionRadius,
                Loading = new LoadingDef
                {
                    RateOfFire = 71, // 60 -> 71 with the 10-shell clip: same grid damage per minute at 0.751 damage per shell (hub #845)
                    BarrelsPerShot = 1,
                    TrajectilesPerBarrel = 1,
                    ReloadTime = 180,
                    GiveUpAfter = false,
					MagsToLoad = 10, // 5 -> 10, same reload (hub #845)
                },
                Audio = Ballistics_Flak_Hardpoint_Audio,
                Graphics = Ballistics_Flak_Hardpoint_Graphics,
            },
            Ammos = new[] 
			{
                Ballistics_Flak,
				Ballistics_Flak_Fragment,
				Ballistics_Flak_HE,
            },
        };

        WeaponDefinition SmallBlockAssaultCannon => new WeaponDefinition
        {
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[] 
				{
                    new MountPointDef 
					{
                        SubtypeId = "SmallBlockMediumCalibreGun",
                        SpinPartId = "None",
                        MuzzlePartId = "None",
                        AzimuthPartId = "None",
                        ElevationPartId = "None",
                        DurabilityMod = 0.5f,
                        IconName = ""
                    },
                    new MountPointDef 
					{
                        SubtypeId = "SmallBlockMediumCalibreGunType2",
                        SpinPartId = "None",
                        MuzzlePartId = "None",
                        AzimuthPartId = "None",
                        ElevationPartId = "None",
                        DurabilityMod = 0.5f,
                        IconName = ""
                    },
                    new MountPointDef 
					{
                        SubtypeId = "SmallBlockMediumCalibreGun_NPC",
                        SpinPartId = "None",
                        MuzzlePartId = "None",
                        AzimuthPartId = "None",
                        ElevationPartId = "None",
                        DurabilityMod = 0.5f,
                        IconName = ""
                    },
                    new MountPointDef 
					{
                        SubtypeId = "SmallBlockMediumCalibreGunType2_NPC",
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
                    "Muzzle_Missile",
                },
                Ejector = "",
                Scope = "Muzzle_Missile",
            },
            Targeting = new TargetingDef
            {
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
                TopTargets = 1,
                TopBlocks = 0,
                StopTrackingSpeed = 1000,
            },
            HardPoint = new HardPointDef
            {
                PartName = "Flak Cannon",
                DeviateShotAngle = 0.3f,
                AimingTolerance = 30f,
                AimLeadingPrediction = Accurate,
				NpcSafe = true,
                Ui = Common_Weapons_Hardpoint_Ui_FullDisable,
                Ai = Common_Weapons_Hardpoint_Ai_FullDisable,
                HardWare = new HardwareDef
                {
                    InventorySize = 1.0f, // 0.6 -> 1.0: room for 2.2 of the 10-shell clips (hub #845)
                    IdlePower = 0.001f,
                    Offset = Vector(x: 0, y: 0, z: 0),
                    Type = BlockWeapon,
                },
				Other = Common_Weapons_Hardpoint_Other_NoRestrictionOrLosCheck,
                Loading = new LoadingDef
                {
                    RateOfFire = 71, // 60 -> 71 with the 10-shell clip: same grid damage per minute at 0.751 damage per shell (hub #845)
                    BarrelsPerShot = 1,
                    TrajectilesPerBarrel = 1,
                    ReloadTime = 180,
					MagsToLoad = 10, // 5 -> 10, same reload (hub #845)
                },
                Audio = Ballistics_Flak_Hardpoint_Audio,
                Graphics = Ballistics_Flak_Hardpoint_Graphics,
            },
            Ammos = new[] 
			{
                Ballistics_Flak,
				Ballistics_Flak_Fragment,
				Ballistics_Flak_HE,
            },
        };
    }
}