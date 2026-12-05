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
        WeaponDefinition LargeTorpedoLauncher => new WeaponDefinition
        {
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[]
				{
                    new MountPointDef
					{
                        SubtypeId = "LargeBlockTorpedoLauncher",
                        SpinPartId = "None",
                        MuzzlePartId = "None",
                        AzimuthPartId = "None",
                        ElevationPartId = "None",
                        DurabilityMod = 0.5f,
                        IconName = ""
                    },
                    new MountPointDef
					{
                        SubtypeId = "LargeBlockTorpedoLauncher_NPC",
                        SpinPartId = "None",
                        MuzzlePartId = "None",
                        AzimuthPartId = "None",
                        ElevationPartId = "None",
                        DurabilityMod = 0.5f,
                        IconName = ""
                    },
                },
                Muzzles = new []
				{
					"muzzle_missile_001",
                },
                Ejector = "",
                Scope = "muzzle_missile_001",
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
                TopTargets = 1,
                TopBlocks = 0,
                StopTrackingSpeed = 1000,
            },
            HardPoint = new HardPointDef
            {
                PartName = "Large Heavy Torpedo Launcher", // Unique so MES restocks _NPC launchers from this def, not WC's built-in (Keen's other torpedoes); WC renames the vanilla mount back to its built-in name.
                DeviateShotAngle = 0.1f,
                AimingTolerance = 180f,
                AimLeadingPrediction = Off,
                DelayCeaseFire = 1,
                AddToleranceToTracking = true,
				NpcSafe = true,
                Ui = Common_Weapons_Hardpoint_Ui_GuidanceOnly,
                Ai = Common_Weapons_Hardpoint_Ai_BasicFixed_Tracking,
                HardWare = new HardwareDef
                {
                    InventorySize = 5.500f,
					Type = BlockWeapon,
					IdlePower = 0.001f,
                },
                Other = Common_Weapons_Hardpoint_Other_NoRestrictionOrLosCheck,
                Loading = new LoadingDef
                {
                    RateOfFire = 60,
                    BarrelsPerShot = 1,
                    TrajectilesPerBarrel = 1,
                    ReloadTime = 3300,
                    MagsToLoad = 1,
                    MaxActiveProjectiles = 1,
                },
                Audio = new HardPointAudioDef
                {
                    PreFiringSound = "",
                    FiringSound = "Torpedo_launch",
                    FiringSoundPerShot = true,
                    ReloadSound = "Torpedo_reload",
                    NoAmmoSound = "",
                    HardPointRotationSound = "", //WepTurretGatlingRotate
                    BarrelRotationSound = "", //WepShipGatlingRotation
                    FireSoundEndDelay = 0,
                },
            },
            Ammos = new[]
			{
				Torpedo_Heavy,
                Missiles_Torpedo_Fragment,
            },
        };

		WeaponDefinition SmallTorpedoLauncher => new WeaponDefinition
        {
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[]
				{
                    new MountPointDef
					{
                        SubtypeId = "SmallBlockTorpedoLauncher",
                        SpinPartId = "None",
                        MuzzlePartId = "None",
                        AzimuthPartId = "None",
                        ElevationPartId = "None",
                        DurabilityMod = 0.5f,
                        IconName = ""
                    },
                    new MountPointDef
					{
                        SubtypeId = "SmallBlockTorpedoLauncher_NPC",
                        SpinPartId = "None",
                        MuzzlePartId = "None",
                        AzimuthPartId = "None",
                        ElevationPartId = "None",
                        DurabilityMod = 0.5f,
                        IconName = ""
                    },
                },
                Muzzles = new []
				{
					"muzzle_missile_001",
                },
                Ejector = "",
                Scope = "muzzle_missile_001",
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
                MinimumDiameter = 0,
                MaximumDiameter = 0,
                MaxTargetDistance = 3000,
                MinTargetDistance = 0,
                TopTargets = 1,
                TopBlocks = 0,
                StopTrackingSpeed = 1000,
            },
            HardPoint = new HardPointDef
            {
                PartName = "Small Heavy Torpedo Launcher", // Unique so MES restocks _NPC launchers from this def, not WC's built-in (Keen's other torpedoes); WC renames the vanilla mount back to its built-in name.
                DeviateShotAngle = 0f,
                AimingTolerance = 180f,
                AimLeadingPrediction = Off,
                DelayCeaseFire = 1,
                AddToleranceToTracking = true,
				NpcSafe = true,
                Ui = Common_Weapons_Hardpoint_Ui_GuidanceOnly,
                Ai = Common_Weapons_Hardpoint_Ai_BasicFixed_Tracking,
                HardWare = new HardwareDef
                {
                    InventorySize = 5.500f,
					Type = BlockWeapon,
					IdlePower = 0.001f,
                },
                Other = Common_Weapons_Hardpoint_Other_NoRestrictionOrLosCheck,
                Loading = new LoadingDef
                {
                    RateOfFire = 60,
                    BarrelsPerShot = 1,
                    TrajectilesPerBarrel = 1,
                    ReloadTime = 3300,
					MagsToLoad = 1,
                    MaxActiveProjectiles = 1,
                },
                Audio = new HardPointAudioDef
                {
                    PreFiringSound = "",
                    FiringSound = "Torpedo_launch",
                    FiringSoundPerShot = true,
                    ReloadSound = "Torpedo_reload",
                    NoAmmoSound = "",
                    HardPointRotationSound = "", //WepTurretGatlingRotate
                    BarrelRotationSound = "", //WepShipGatlingRotation
                    FireSoundEndDelay = 0,
                },
            },
            Ammos = new[] {
				Torpedo_Heavy,
                Missiles_Torpedo_Fragment,
            },
        };
    }
}
