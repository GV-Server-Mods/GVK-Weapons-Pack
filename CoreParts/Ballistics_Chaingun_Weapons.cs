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

		
		private TargetingDef Ballistics_Chaingun_Targeting_Large => new TargetingDef 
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
			MaxTargetDistance = 1800,
			MinTargetDistance = 0,
			TopTargets = 1,
			TopBlocks = 0,
			StopTrackingSpeed = 1000,
		};
		private HardwareDef Ballistics_Chaingun_Hardpoint_Hardware = new HardwareDef 
		{
			RotateRate = 0.025f,
			ElevateRate = 0.025f,
			MinAzimuth = -180,
			MaxAzimuth = 180,
			MinElevation = -20,
			MaxElevation = 90,
			HomeAzimuth = 0,
			HomeElevation = 0,
			InventorySize = 0.5f,
			IdlePower = 0.01f,
			//Offset = new Vector3D(0f,0f,0f), // XYZ Offsets the aiming/firing line of the weapon, in metres.
			Type = BlockWeapon,
		};
		
		private LoadingDef Ballistics_Chaingun_Hardpoint_Loading_T1 = new LoadingDef 
		{
			RateOfFire = 120,
			BarrelsPerShot = 1,
			TrajectilesPerBarrel = 1,
			ReloadTime = 30,
			MagsToLoad = 2,
			GiveUpAfter = false,
		};

		private LoadingDef Ballistics_Chaingun_Hardpoint_Loading_T2 = new LoadingDef 
		{
			RateOfFire = 360,
			BarrelsPerShot = 1,
			TrajectilesPerBarrel = 1,
			ReloadTime = 90,
			MagsToLoad = 1,
			GiveUpAfter = false,
		};
		
		private HardPointAudioDef Ballistics_Chaingun_Hardpoint_Audio = new HardPointAudioDef 
		{
			PreFiringSound = "",
			FiringSound = "AutocannonFire", // WepShipAutocannonShot
			FiringSoundPerShot = true,
			ReloadSound = "AutocannonReload",
			NoAmmoSound = "WepShipGatlingNoAmmo",
			HardPointRotationSound = "WepTurretGatlingRotate",
			BarrelRotationSound = "",
			FireSoundEndDelay = 0,
			FireSoundNoBurst = false,
		};

		private HardPointParticleDef Ballistics_Chaingun_Hardpoint_Graphics = new HardPointParticleDef 
		{
			Effect1 = new ParticleDef
			{
                Name = "MD_Muzzle_Flash_Autocannon",
				Color = new Vector4(1f,1f,1f,1f),
				Offset = new Vector3D(0f,0f,0f),
				Extras = new ParticleOptionDef
				{
					Loop = true,
					Restart = false,
					MaxDistance = 1000,
					Scale = 1f,
				}
			},
			Effect2 = new ParticleDef
			{
                Name = "Smoke_Autocannon",
				Color = new Vector4(1f,1f,1f,1f),
				Offset = new Vector3D(0f,0f,0f),
				Extras = new ParticleOptionDef
				{
					Loop = false,
					Restart = false,
					MaxDistance = 1000,
					Scale = 1.0f,
				}
			},
		};

        WeaponDefinition LargeAutoCannonTurret => new WeaponDefinition
        {
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[] 
				{
                    new MountPointDef 
					{
                        SubtypeId = "LargeAutoCannonTurret",
                        SpinPartId = "None",
                        MuzzlePartId = "GatlingBarrel",
                        AzimuthPartId = "GatlingTurretBase1",
                        ElevationPartId = "GatlingBarrel",
                        DurabilityMod = 0.5f,
                        IconName = ""
                    },
                    new MountPointDef 
					{
                        SubtypeId = "LargeAutoCannonTurret_NPC",
                        SpinPartId = "None",
                        MuzzlePartId = "GatlingBarrel",
                        AzimuthPartId = "GatlingTurretBase1",
                        ElevationPartId = "GatlingBarrel",
                        DurabilityMod = 0.5f,
                        IconName = ""
                    },
                 },
                Muzzles = new[] 
				{
                    "muzzle_projectile",
                },
                Ejector = "",
                Scope = "muzzle_projectile",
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
				MaxTargetDistance = 1600,
				MinTargetDistance = 0,
				TopTargets = 1,
				TopBlocks = 0,
				StopTrackingSpeed = 1000,
			},
            HardPoint = new HardPointDef
            {
                PartName = "Autocannon Turret",
                DeviateShotAngle = 0.075f,
                AimingTolerance = 2f,
                AimLeadingPrediction = Advanced,
				NpcSafe = true,
                Ai = Common_Weapons_Hardpoint_Ai_BasicTurret,
                HardWare = Ballistics_Chaingun_Hardpoint_Hardware,
                Other = Common_Weapons_Hardpoint_Other_NoRestrictionRadius,
                Loading = Ballistics_Chaingun_Hardpoint_Loading_T1,
                Audio = Ballistics_Chaingun_Hardpoint_Audio,
                Graphics = Ballistics_Chaingun_Hardpoint_Graphics,
            },
            Ammos = new[] 
			{
                AutocannonClip,
            },
        };

		WeaponDefinition KhopeshTurret => new WeaponDefinition 
		{
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[]
                {
                    new MountPointDef
                    {
                        SubtypeId = "KhopeshTurret",
                        MuzzlePartId = "MissileTurretBarrels",
                        AzimuthPartId = "MissileTurretBase1",
                        ElevationPartId = "MissileTurretBarrels",
                        DurabilityMod = 0.5f,
                        IconName = "None",
                    },
                    new MountPointDef
                    {
                        SubtypeId = "KhopeshTurret_NPC",
                        MuzzlePartId = "MissileTurretBarrels",
                        AzimuthPartId = "MissileTurretBase1",
                        ElevationPartId = "MissileTurretBarrels",
                        DurabilityMod = 0.5f,
                        IconName = "None",
                    },
                },
                Muzzles = new []
                {
					"muzzle_missile_1",
                },
            },
            Targeting = Ballistics_Chaingun_Targeting_Large,
            HardPoint = new HardPointDef
            {
                PartName = "Khopesh Turret",
                DeviateShotAngle = 0.075f,
                AimingTolerance = 2f,
                AimLeadingPrediction = Advanced,
				NpcSafe = true,
                Ui = Common_Weapons_Hardpoint_Ui_FullDisable,
                Ai = Common_Weapons_Hardpoint_Ai_BasicTurret,
                HardWare = Ballistics_Chaingun_Hardpoint_Hardware,
                Other = Common_Weapons_Hardpoint_Other_NoRestrictionRadius,
                Loading = Ballistics_Chaingun_Hardpoint_Loading_T2,
                Audio = Ballistics_Chaingun_Hardpoint_Audio,
                Graphics = Ballistics_Chaingun_Hardpoint_Graphics,
            },
			Ammos = new [] 
			{
                AutocannonClip,
            },
            Animations = KhopeshTurret_Recoil
        };

        WeaponDefinition AutoCannonTurret => new WeaponDefinition
        {
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[] 
				{
                    new MountPointDef 
					{
                        SubtypeId = "AutoCannonTurret",
                        SpinPartId = "None",
                        MuzzlePartId = "MissileTurretBarrels",
                        AzimuthPartId = "MissileTurretBase1",
                        ElevationPartId = "MissileTurretBarrels",
                        DurabilityMod = 0.5f,
                        IconName = ""
                    },
                    new MountPointDef 
					{
                        SubtypeId = "AutoCannonTurret_NPC",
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
                    "muzzle_missile_01",
                },
                Ejector = "",
                Scope = "",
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
				MaxTargetDistance = 1600,
				TopTargets = 1,
				TopBlocks = 0,
				StopTrackingSpeed = 1000,
            },
            HardPoint = new HardPointDef
            {
                PartName = "Autocannon Turret",
                DeviateShotAngle = 0.075f,
                AimingTolerance = 2f,
                AimLeadingPrediction = Advanced,
				NpcSafe = true,
                Ui = Common_Weapons_Hardpoint_Ui_FullDisable,
                Ai = Common_Weapons_Hardpoint_Ai_BasicTurret,
                HardWare = Ballistics_Chaingun_Hardpoint_Hardware,
                Other = Common_Weapons_Hardpoint_Other_NoRestrictionRadius,
                Loading = Ballistics_Chaingun_Hardpoint_Loading_T1,
                Audio = Ballistics_Chaingun_Hardpoint_Audio,
                Graphics = Ballistics_Chaingun_Hardpoint_Graphics,
            },
            Ammos = new[] 
			{
                AutocannonClip,
            },
        };

		// Type II uses Keen's model and subpart names; the Type I runs GVK's converted model (Content/Models AutocannonTurret_Base.mwm)
		WeaponDefinition AutoCannonTurretType2
		{
			get
			{
				var weapon = AutoCannonTurret;
				weapon.Assignments.MountPoints = new[]
				{
					new MountPointDef
					{
						SubtypeId = "AutoCannonTurretType2",
						SpinPartId = "None",
						MuzzlePartId = "AutocannonTurret_Barrel",
						AzimuthPartId = "AutocannonTurret_Base1",
						ElevationPartId = "AutocannonTurret_Barrel",
						DurabilityMod = 0.5f,
						IconName = "",
					},
					new MountPointDef
					{
						SubtypeId = "AutoCannonTurretType2_NPC",
						SpinPartId = "None",
						MuzzlePartId = "AutocannonTurret_Barrel",
						AzimuthPartId = "AutocannonTurret_Base1",
						ElevationPartId = "AutocannonTurret_Barrel",
						DurabilityMod = 0.5f,
						IconName = "",
					},
				};
				weapon.Assignments.Muzzles = new[] { "muzzle_projectile" };
				return weapon;
			}
		}

        WeaponDefinition SmallBlockAutocannon => new WeaponDefinition
        {
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[] 
				{
                    new MountPointDef 
					{
                        SubtypeId = "SmallBlockAutocannon",
                        SpinPartId = "None",
                        MuzzlePartId = "None",
                        AzimuthPartId = "None",
                        ElevationPartId = "None",
                        DurabilityMod = 0.5f,
                        IconName = ""
                    },
                    new MountPointDef 
					{
                        SubtypeId = "SmallBlockAutocannonType2",
                        SpinPartId = "None",
                        MuzzlePartId = "None",
                        AzimuthPartId = "None",
                        ElevationPartId = "None",
                        DurabilityMod = 0.5f,
                        IconName = ""
                    },
                    new MountPointDef 
					{
                        SubtypeId = "SmallBlockAutocannon_NPC",
                        SpinPartId = "None",
                        MuzzlePartId = "None",
                        AzimuthPartId = "None",
                        ElevationPartId = "None",
                        DurabilityMod = 0.5f,
                        IconName = ""
                    },
                    new MountPointDef 
					{
                        SubtypeId = "SmallBlockAutocannonType2_NPC",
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
                    "muzzle_projectile",
                },
                Ejector = "",
                Scope = "muzzle_projectile",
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
				TopTargets = 1,
				TopBlocks = 0,
				StopTrackingSpeed = 1000,
            },
            HardPoint = new HardPointDef
            {
                PartName = "Autocannon",
                DeviateShotAngle = 0.075f,
                AimingTolerance = 30f,
                AimLeadingPrediction = Accurate,
				NpcSafe = true,
                Ui = Common_Weapons_Hardpoint_Ui_FullDisable,
                Ai = Common_Weapons_Hardpoint_Ai_FullDisable,
                HardWare = new HardwareDef
                {
                    InventorySize = 0.25f,
                    IdlePower = 0.001f,
                    Offset = Vector(x: 0, y: 0, z: 0),
                    Type = BlockWeapon,
                },
				Other = Common_Weapons_Hardpoint_Other_NoRestrictionOrLosCheck,
                Loading = Ballistics_Chaingun_Hardpoint_Loading_T1,
                Audio = Ballistics_Chaingun_Hardpoint_Audio,
                Graphics = Ballistics_Chaingun_Hardpoint_Graphics,
            },
            Ammos = new[] 
			{
                AutocannonClip,
            },
        };

        WeaponDefinition ThrasherTurret => new WeaponDefinition
        {
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[] 
				{
                    new MountPointDef 
					{
                        SubtypeId = "ARYXHeavyFlakTurret",
                        SpinPartId = "None",
                        MuzzlePartId = "MissileTurretBarrels",
                        AzimuthPartId = "MissileTurretBase1",
                        ElevationPartId = "MissileTurretBarrels",
                        DurabilityMod = 0.5f,
                    },
                    new MountPointDef 
					{
                        SubtypeId = "ARYXHeavyFlakTurret_NPC",
                        SpinPartId = "None",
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
				MaxTargetDistance = 1900,
				TopTargets = 1,
				TopBlocks = 0,
				StopTrackingSpeed = 1000,
            },
            HardPoint = new HardPointDef
            {
                PartName = "Thrasher Turret",
                DeviateShotAngle = 0.075f,
                AimingTolerance = 2f,
                AimLeadingPrediction = Advanced,
				NpcSafe = true,
                Ui = Common_Weapons_Hardpoint_Ui_FullDisable,
                Ai = Common_Weapons_Hardpoint_Ai_BasicTurret,
                HardWare = new HardwareDef
                {
                    RotateRate = 0.0125f,
                    ElevateRate = 0.0125f,
                    MinAzimuth = -180,
                    MaxAzimuth = 180,
                    MinElevation = -6,
                    MaxElevation = 80,
                    InventorySize = 1f,
                    Offset = Vector(x: 0, y: 0, z: 0),
                    Type = BlockWeapon,
                },
                Other = Common_Weapons_Hardpoint_Other_NoRestrictionRadius,
                Loading = new LoadingDef
                {
                    RateOfFire = 480,
                    BarrelsPerShot = 1,
                    TrajectilesPerBarrel = 1,
                    ReloadTime = 70,
                    GiveUpAfter = false,
					MagsToLoad = 2,
                },
                Audio = Ballistics_Chaingun_Hardpoint_Audio,
                Graphics = Ballistics_Chaingun_Hardpoint_Graphics,
            },
            Ammos = new[] 
			{
                AutocannonClip,
            },
        };
    }
}
