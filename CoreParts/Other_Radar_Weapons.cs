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
		private TargetingDef Other_Radar_Targeting => new TargetingDef 
		{
			Threats = new[] {
				Grids,
			},
			SubSystems = new[] {
				Offense, Jumping, Utility, Power, Thrust, Production,
			},
			ClosestFirst = false,
			IgnoreDumbProjectiles = true,
			LockedSmartOnly = false,
			MinimumDiameter = 0,
			MaximumDiameter = 0,
			MaxTargetDistance = 5000,
			MinTargetDistance = 0,
			TopTargets = 1,
			TopBlocks = 0,
			StopTrackingSpeed = 0,
			ShootBlanks = true,
			FocusOnly = true,
		};

		private UiDef Other_Radar_Hardpoint_Ui = new UiDef 
		{
			RateOfFire = false,
			RateOfFireMin = 0.0f,
			DamageModifier = false,
			ToggleGuidance = false,
			EnableOverload = false,
			AlternateUi = false,
			DisableStatus = false,
		};

		private AiDef Other_Radar_HardPoint_Ai => new AiDef
		{
			TrackTargets = true,
			TurretAttached = true,
			TurretController = true,
			PrimaryTracking = true,
			LockOnFocus = false,
			SuppressFire = false,
			OverrideLeads = false,
			DefaultLeadGroup = 0,
			TargetGridCenter = false,
		};

		private OtherDef Other_Radar_HardPoint_Other => new OtherDef
		{
			ConstructPartCap = 0,
			RotateBarrelAxis = 0,
			EnergyPriority = 0,
			DisableLosCheck = true,
			NoVoxelLosCheck = true,
			Debug = false,
			RestrictionRadius = 0,
			CheckInflatedBox = false,
			CheckForAnyWeapon = false,
		};

		private LoadingDef Other_Radar_HardPoint_Loading = new LoadingDef
		{
			RateOfFire = 5,
			BarrelsPerShot = 1,
			TrajectilesPerBarrel = 1,
			ReloadTime = 0,
			MagsToLoad = 1,
		};
				
        WeaponDefinition Other_Radar_Large => new WeaponDefinition
        {
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[] {
                    new MountPointDef {
                        SubtypeId = "OKIDesignator",
                        SpinPartId = "None",
                        MuzzlePartId = "MissileTurretBarrels",
                        AzimuthPartId = "MissileTurretBase1",
                        ElevationPartId = "MissileTurretBarrels",
                        DurabilityMod = 0.5f,
                        IconName = "filter_energy.dds"
                    },
                },
                Muzzles = new[] {
                    "muzzle_missile_1",
                },
                Ejector = "",
                Scope = "camera",
            },
            Targeting = Other_Radar_Targeting,
            HardPoint = new HardPointDef
            {
                PartName = "Radar",
                DeviateShotAngle = 0,
                AimingTolerance = 180f,
                AimLeadingPrediction = Off,
                DelayCeaseFire = 0,
                AddToleranceToTracking = false,
                CanShootSubmerged = false,
                Ui = Other_Radar_Hardpoint_Ui,
                Ai = Other_Radar_HardPoint_Ai,
                HardWare = new HardwareDef
                {
                    RotateRate = 0.02f,
                    ElevateRate = 0.02f,
                    MinAzimuth = -180,
                    MaxAzimuth = 180,
                    MinElevation = -15,
                    MaxElevation = 90,
                    HomeAzimuth = 0,
                    HomeElevation = 0,
                    InventorySize = 0f,
                    IdlePower = 0.25f,
                    Offset = Vector(x: 0, y: 0, z: 0),
                    Type = BlockWeapon,
                },
                Other = Other_Radar_HardPoint_Other,
                Loading = Other_Radar_HardPoint_Loading,
            },
            Ammos = new[] 
			{
                designatorBeam1,
            },
            //Animations = Honir_Spin,
            //Upgrades = UpgradeModules,
        };

        WeaponDefinition AryxRadar => new WeaponDefinition {

            Assignments = new ModelAssignmentsDef 
            {
                MountPoints = new[] {
                    new MountPointDef {
                        SubtypeId = "ARYXSmallRadar",
                        MuzzlePartId = "None",
                        AzimuthPartId = "None",
                        ElevationPartId = "None",
                        DurabilityMod = 0.5f,
                        IconName = "filter_energy.dds"
                    },
                    new MountPointDef {
                        SubtypeId = "SmallBlockRadioAntenna_WCRadar",
                        MuzzlePartId = "None",
                        AzimuthPartId = "None",
                        ElevationPartId = "None",
                         DurabilityMod = 0.5f,
                        IconName = "filter_energy.dds"
                   },
                    new MountPointDef {
                        SubtypeId = "SmallBlockCompactRadioAntennaReskin_WCRadar",
                        MuzzlePartId = "None",
                        AzimuthPartId = "None",
                        ElevationPartId = "None",
                        DurabilityMod = 0.5f,
                        IconName = "filter_energy.dds"
                    },
                },
                Muzzles = new[]{
                    "muzzle_projectile_1",
                },
                Ejector = "",
                Scope = "muzzle_projectile_1",
            },
            Targeting = new TargetingDef
            {
                Threats = new[] {
                    Grids,
                },
                SubSystems = new[] {
                   Offense, Jumping, Utility, Power, Thrust, Production,
                },
                ClosestFirst = false,
                IgnoreDumbProjectiles = true,
                LockedSmartOnly = false,
                MinimumDiameter = 0,
                MaximumDiameter = 0,
                MaxTargetDistance = 5000,
                MinTargetDistance = 0,
                TopTargets = 1,
                TopBlocks = 0,
                StopTrackingSpeed = 0,
				ShootBlanks = true,
                FocusOnly = false,
            },
            HardPoint = new HardPointDef 
            {
                PartName = "Radar",
                DeviateShotAngle = 0,
				NpcSafe = true,
                Ui = Other_Radar_Hardpoint_Ui,
                Ai = Other_Radar_HardPoint_Ai,
                HardWare = new HardwareDef 
				{
                    MinAzimuth = -180,
                    MaxAzimuth = 180,
                    MinElevation = -15,
                    MaxElevation = 90,
                    InventorySize = 0.0f,
                    Offset = Vector(x: 0, y: 0, z: 0),
                    Type = BlockWeapon,
					IdlePower = 0.001f,
                },
                Other = Other_Radar_HardPoint_Other,
                Loading = Other_Radar_HardPoint_Loading,
            },
            Ammos = new [] 
			{
                designatorBeam1,
            },
            //Animations = AdvancedAnimation,
        };
    }
}