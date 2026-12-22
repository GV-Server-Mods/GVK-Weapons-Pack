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
	    WeaponDefinition RapidFireAutomaticRifleGun => new WeaponDefinition
        {
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[] 
				{
                    new MountPointDef 
					{
                        SubtypeId = "RapidFireAutomaticRifleItem",
                        SpinPartId = "None",
                        MuzzlePartId = "None",
                        AzimuthPartId = "None",
                        ElevationPartId = "None",
                        IconName = ""
                    },                   
                 },
                Muzzles = new[] 
				{
                    "muzzle_projectile",

                },
                Ejector = "Shell_Casings",
                Scope = "",
            },
            Targeting = Common_Weapons_Targeting_Fixed_NoTargeting,
            HardPoint = new HardPointDef
            {
                PartName = "Basic Rifle",
                DeviateShotAngle = 1.5f, // halved (owner, 2026-12-22)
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
                    RateOfFire = 650,
                    BarrelsPerShot = 1,
                    TrajectilesPerBarrel = 1,
                    ReloadTime = 216,
                    MagsToLoad = 1,
                    DelayAfterBurst = 0,
                },
                Audio = new HardPointAudioDef
                {
                    PreFiringSound = "",
                    FiringSound = "WepRifleShot",
                    FiringSoundPerShot = true,
                    ReloadSound = "WepRifleReload",
                    NoAmmoSound = "WepPlayRifleNoAmmo",
                    FireSoundEndDelay = 120,
                    FireSoundNoBurst = true,
                },
                Graphics = new HardPointParticleDef
                {
                    Effect1 = new ParticleDef
                    {
                        Name = "Muzzle_Flash",
                        Offset = Vector(x: 0, y: 0, z: 0),
                        Extras = new ParticleOptionDef
                        {
                            Loop = true,
                            Restart = true,
                            MaxDistance = 1800,
                            MaxDuration = 0,
                            Scale = 1.5f,
                        },
                    },
                },
            },
            Ammos = new[] 
			{
                Ballistics_Interior,
            },
        };
	   	WeaponDefinition UltimateAutomaticRifleGun => new WeaponDefinition
        {
            Assignments = new ModelAssignmentsDef
            {
                MountPoints = new[] 
				{
                    new MountPointDef 
					{
                        SubtypeId = "UltimateAutomaticRifleItem",
                        SpinPartId = "None",
                        MuzzlePartId = "None",
                        AzimuthPartId = "None",
                        ElevationPartId = "None",
                        IconName = ""
                    },                   
                 },
                Muzzles = new[] 
				{
                    "muzzle_projectile",

                },
                Ejector = "Shell_Casings",
                Scope = "",
            },
            Targeting = Common_Weapons_Targeting_Fixed_NoTargeting,
            HardPoint = new HardPointDef
            {
                PartName = "Basic Rifle",
                DeviateShotAngle = 0.75f, // halved (owner, 2026-12-22)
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
                    RateOfFire = 500,
                    BarrelsPerShot = 1,
                    TrajectilesPerBarrel = 1,
                    ReloadTime = 144,
                    MagsToLoad = 1,
                    DelayAfterBurst = 20,
                    ShotsInBurst = 3,
                    FireFull = true,
                },
                Audio = new HardPointAudioDef
                {
                    PreFiringSound = "",
                    FiringSound = "WepRifleShot",
                    FiringSoundPerShot = true,
                    ReloadSound = "WepRifleReload",
                    NoAmmoSound = "WepPlayRifleNoAmmo",
                    FireSoundEndDelay = 120,
                    FireSoundNoBurst = true,
                },
                Graphics = new HardPointParticleDef
                {
                    Effect1 = new ParticleDef
                    {
                        Name = "Muzzle_Flash",
                        Offset = Vector(x: 0, y: 0, z: 0),
                        Extras = new ParticleOptionDef
                        {
                            Loop = true,
                            Restart = true,
                            MaxDistance = 1800,
                            MaxDuration = 0,
                            Scale = 1.5f,
                        },
                    },
                },
            },
            Ammos = new[] 
			{
                UltimateAutomaticRifleGun_Ammo,
            },
        };
	   
    }
}
