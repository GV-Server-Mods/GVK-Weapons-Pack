using VRageMath;
using System.Collections.Generic;
using static Scripts.Structure;
using static Scripts.Structure.WeaponDefinition;
using static Scripts.Structure.WeaponDefinition.ModelAssignmentsDef;
using static Scripts.Structure.WeaponDefinition.HardPointDef;
using static Scripts.Structure.WeaponDefinition.HardPointDef.Prediction;
using static Scripts.Structure.WeaponDefinition.TargetingDef.BlockTypes;
using static Scripts.Structure.WeaponDefinition.TargetingDef.Threat;
using static Scripts.Structure.WeaponDefinition.HardPointDef.HardwareDef;
using static Scripts.Structure.WeaponDefinition.HardPointDef.HardwareDef.HardwareType;

namespace Scripts 
{   
    partial class Parts 
	{
        WeaponDefinition BasicHandHeldLauncherGun => new WeaponDefinition
        {
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[] 
				{
                    new MountPointDef 
					{
                        SubtypeId = "BasicHandHeldLauncherItem",
                        SpinPartId = "None",
                        MuzzlePartId = "None",
                        AzimuthPartId = "None",
                        ElevationPartId = "None",
                        //DurabilityMod = 1f, // GeneralDamageMultiplier, 0.25f = 25% damage taken.
                        IconName = ""
                    },
                 },
                Muzzles = new[] 
				{
                    "",
                },
                Ejector = "",
                Scope = "",
            },
            Targeting = Common_Weapons_Targeting_Fixed_NoTargeting,
            HardPoint = new HardPointDef
            {
                PartName = "Hydra Launcher",
                DeviateShotAngle = 1f,
                Ui = Common_Weapons_Hardpoint_Ui_FullDisable,
                Ai = Common_Weapons_Hardpoint_Ai_FullDisable,
                HardWare = new HardwareDef
                {
                    InventorySize = 1f,
                    Offset = Vector(x: 0, y: 0, z: 0),
                    Type = HandWeapon,
                },
                Other = Common_Weapons_Hardpoint_Other_Handhelds,
                Loading = new LoadingDef
                {
                    RateOfFire = 60,
                    BarrelsPerShot = 1,
                    TrajectilesPerBarrel = 1,
                    ReloadTime = 245,
                    MagsToLoad = 1,
                },
                Audio = new HardPointAudioDef
                {
                    PreFiringSound = "",
                    FiringSound = "WepRocketLaunchShot",
                    FiringSoundPerShot = true,
                    ReloadSound = "WepRocketLaunchReload",
                    NoAmmoSound = "WepRocketLaunchNoAmmo",
                    HardPointRotationSound = "",
                    BarrelRotationSound = "",
                    FireSoundEndDelay = 120,
                    FireSoundNoBurst = true,
                },
            },
            Ammos = new[] 
			{
                Missiles_Rocket,
            },
            //Animations = Weapon75_Animation,
            //Upgrades = UpgradeModules,
        };
		
		WeaponDefinition AdvancedHandHeldLauncherGun => new WeaponDefinition
        {
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[] 
				{
                    new MountPointDef 
					{
                        SubtypeId = "AdvancedHandHeldLauncherItem",
                        SpinPartId = "None",
                        MuzzlePartId = "None",
                        AzimuthPartId = "None",
                        ElevationPartId = "None",
                        //DurabilityMod = 1f, // GeneralDamageMultiplier, 0.25f = 25% damage taken.
                        IconName = ""
                    },
                 },
                Muzzles = new[] 
				{
                    "",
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
                MaxTargetDistance = 2500,
                MinTargetDistance = 0,
                TopTargets = 1,
                TopBlocks = 0,
                StopTrackingSpeed = 1000,
            },
            HardPoint = new HardPointDef
            {
                PartName = "Griffin Launcher",
                DeviateShotAngle = 2f,
                Ui = Common_Weapons_Hardpoint_Ui_FullDisable,
                Ai = Common_Weapons_Hardpoint_Ai_FullDisable,
                HardWare = new HardwareDef
                {
                    InventorySize = 1f,
                    Offset = Vector(x: 0, y: 0, z: 0),
                    Type = HandWeapon,
                },
                Other = Common_Weapons_Hardpoint_Other_Handhelds,
                Loading = new LoadingDef
                {
                    RateOfFire = 60,
                    BarrelsPerShot = 1,
                    TrajectilesPerBarrel = 1,
                    ReloadTime = 365,
                    MagsToLoad = 1,
                },
                Audio = new HardPointAudioDef
                {
                    PreFiringSound = "",
                    FiringSound = "WepShipAutocannonShot",
                    FiringSoundPerShot = true,
                    ReloadSound = "WepRocketLaunchReload",
                    NoAmmoSound = "WepRocketLaunchNoAmmo",
                    HardPointRotationSound = "",
                    BarrelRotationSound = "",
                    FireSoundEndDelay = 120,
                    FireSoundNoBurst = true,
                },
            },
            Ammos = new[] 
			{
                Missiles_Missile_Handheld,
            },
        };
    }
}
